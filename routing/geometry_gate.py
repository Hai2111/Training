#!/usr/bin/env python3
"""KiCad text-board geometry regression: track width and 90-degree track bends.

Checks source geometry only; it does NOT replace native KiCad ERC/DRC/parity or
electrical/thermal/return-path review. Intended to be a strict local policy gate.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

NUMBER = r"([-+]?(?:\d+(?:\.\d*)?|\.\d+))"
SEGMENT = re.compile(
    r"\(segment\s+\(start\s+" + NUMBER + r"\s+" + NUMBER +
    r"\)\s+\(end\s+" + NUMBER + r"\s+" + NUMBER +
    r"\)\s+\(width\s+" + NUMBER +
    r"\)\s+\(layer\s+\"([^\"]+)\"\)\s+\(net\s+\"([^\"]+)\"\)",
    re.MULTILINE,
)


def analyze(board_path, min_width_mm=0.2):
    board_path = Path(board_path)
    raw = board_path.read_bytes()
    text = raw.decode("utf-8")
    vertices = defaultdict(list)
    width_errors = []
    segments = 0
    all_nets = set()
    for match in SEGMENT.finditer(text):
        x1, y1, x2, y2, width = map(float, match.group(1, 2, 3, 4, 5))
        layer, net = match.group(6, 7)
        if x1 == x2 and y1 == y2:
            continue
        segments += 1
        all_nets.add(net)
        if width + 1e-9 < min_width_mm:
            width_errors.append({"net": net, "layer": layer,
                                 "width_mm": width, "start": [x1, y1],
                                 "end": [x2, y2]})
        for x, y in ((x1, y1), (x2, y2)):
            vertices[(net, layer, round(x, 6), round(y, 6))].append(
                (x2 - x1, y2 - y1)
            )
    elbows = []
    complex_junctions = []
    for (net, layer, x, y), vecs in vertices.items():
        perpendicular = 0
        for i, (ax, ay) in enumerate(vecs):
            for bx, by in vecs[i + 1:]:
                norm = (ax * ax + ay * ay) * (bx * bx + by * by)
                if norm > 0 and (ax * bx + ay * by) ** 2 < norm * 1e-12:
                    perpendicular += 1
        if perpendicular:
            record = {"net": net, "layer": layer, "at": [x, y],
                      "incident_segments": len(vecs)}
            if len(vecs) == 2:
                elbows.append(record)
            else:
                complex_junctions.append(record)
    elbows.sort(key=lambda r: (r["net"], r["layer"], r["at"]))
    complex_junctions.sort(key=lambda r: (r["net"], r["layer"], r["at"]))
    return {
        "board": str(board_path), "sha256": hashlib.sha256(raw).hexdigest(),
        "segments": segments, "nets_with_segments": len(all_nets),
        "min_width_mm": min_width_mm,
        "underwidth_count": len(width_errors),
        "underwidth_by_net": dict(sorted(Counter(x["net"] for x in width_errors).items())),
        "right_angle_elbow_count": len(elbows),
        "right_angle_elbows": elbows,
        "perpendicular_complex_junctions_review": complex_junctions,
        "native_drc_run": False,
        "limitations": [
            "Text-only segment endpoint checks; not KiCad DRC or pad-aware copper geometry",
            "Right-angle elbows are 2-segment same-layer/same-net shared endpoints",
            "Perpendicular T-junctions are REVIEW, not automatic trace-bend failures",
            "Return currents, copper zone fill and pad connectivity are not checked",
        ],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("board", type=Path)
    ap.add_argument("--min-width", type=float, default=0.2)
    ap.add_argument("--json-out", type=Path)
    ap.add_argument("--no-fail", action="store_true",
                    help="Audit-only; do not exit nonzero")
    a = ap.parse_args()
    if a.min_width <= 0:
        ap.error("--min-width must be >0")
    report = analyze(a.board, a.min_width)
    payload = json.dumps(report, indent=2, ensure_ascii=False)
    print(payload)
    if a.json_out:
        a.json_out.parent.mkdir(parents=True, exist_ok=True)
        a.json_out.write_text(payload + "\n", encoding="utf-8")
    if not a.no_fail and (report["underwidth_count"] or report["right_angle_elbow_count"]):
        sys.exit("GEOMETRY GATE FAIL: trace width or 90-degree elbow. NOT KiCad DRC.")


if __name__ == "__main__":
    main()
