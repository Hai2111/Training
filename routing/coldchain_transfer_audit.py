#!/usr/bin/env python3
"""Read-only ColdChain->Training layout-rule evidence auditor.

Inputs: exact Training .kicad_pcb + .kicad_pro + reference rule JSON.
Observations are NOT native KiCad DRC, filled-zone connectivity, signal
integrity, thermal analysis, or a recommendation to overwrite owner edits.
All distances are Euclidean pin-center/segment-center geometric measures.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
from geometry_gate import SEGMENT, analyze as geometry_audit

NUM = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)"
REF = re.compile(r'\(property "Reference" "([^"]+)"')
PLACE = re.compile(r'\(at (' + NUM + r') (' + NUM + r')(?: (' + NUM + r'))?\)')
PAD_HEAD = re.compile(r'^\(pad "([^"]+)"\s+(\w+)\s+(\w+)')
NET = re.compile(r'\(net "([^"]+)"\)')


def blocks(text, tag):
    """Yield balanced KiCad sexpr blocks at any nesting level; respect strings."""
    start = re.compile(r'\(' + re.escape(tag) + r'(?=\s|\))')
    i = 0
    while m := start.search(text, i):
        depth = 0
        quote = False
        escape = False
        end = m.start()
        for end in range(m.start(), len(text)):
            c = text[end]
            if quote:
                if escape:
                    escape = False
                elif c == "\\":
                    escape = True
                elif c == '"':
                    quote = False
            elif c == '"':
                quote = True
            elif c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    end += 1
                    break
        else:
            raise ValueError(f"Unclosed ({tag} at offset {m.start()}")
        yield text[m.start():end]
        i = end


def place_pad(fp_at, local_xy):
    """KiCad positive text-board angles rotate counterclockwise in Y-up."""
    x, y, theta = fp_at
    px, py = local_xy
    a = math.radians(theta)
    return [x + px * math.cos(a) + py * math.sin(a),
            y - px * math.sin(a) + py * math.cos(a)]


def footprints(text):
    result = {}
    for blk in blocks(text, "footprint"):
        ref = REF.search(blk)
        at = PLACE.search(blk)
        if not ref or not at:
            continue
        pose = [float(at[1]), float(at[2]), float(at[3] or 0)]
        ps = []
        for pb in blocks(blk, "pad"):
            header = PAD_HEAD.search(pb)
            pxy = PLACE.search(pb)
            n = NET.search(pb)
            if not header or not pxy or not n:
                continue
            ps.append({"number": header[1], "kind": header[2],
                       "net": n[1], "xy": place_pad(pose, (float(pxy[1]), float(pxy[2])))})
        result[ref[1]] = {"ref": ref[1], "xy": pose[:2], "orientation": pose[2], "pads": ps}
    return result


def pad_for(fp, net):
    return [p for p in fp["pads"] if p["net"] == net]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def pad_dist(fps, ref_a, ref_b, net):
    if ref_a not in fps or ref_b not in fps:
        return None
    a, b = pad_for(fps[ref_a], net), pad_for(fps[ref_b], net)
    if not a or not b:
        return None
    return round(min(dist(p["xy"], q["xy"]) for p in a for q in b), 4)


def point_segment(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    if dx == dy == 0:
        return dist(p, a), 0.0
    t = max(0.0, min(1.0, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy)))
    return dist(p, (a[0]+t*dx, a[1]+t*dy)), t


def inspect(board, rules_file):
    board = Path(board)
    root = json.loads(Path(rules_file).read_text(encoding="utf-8"))
    required = {n for names in root["net_domains"].values() for n in names}
    if len(required) != root["net_coverage_count"] or len(root["rules"]) != 18:
        raise ValueError("Rule pack count/coverage mismatch")
    raw = board.read_bytes()
    board_txt = raw.decode("utf-8")
    fps = footprints(board_txt)
    project_file = board.with_suffix(".kicad_pro")
    project = json.loads(project_file.read_text(encoding="utf-8"))
    width_min = float(project["board"]["design_settings"]["rules"]["min_track_width"])
    segments = []
    by_net = defaultdict(lambda: {"length_mm": 0.0, "segments": 0,
                                  "min_width_mm": None, "below_min_segments": 0})
    for m in SEGMENT.finditer(board_txt):
        x1,y1,x2,y2,w = (float(m[k]) for k in range(1,6))
        layer, net = m[6],m[7]
        s = {"a": [x1,y1], "b": [x2,y2], "w": w, "layer": layer, "net": net}
        segments.append(s)
        d = by_net[net]
        d["segments"] += 1
        d["length_mm"] += dist(s["a"], s["b"])
        d["min_width_mm"] = min(w, d["min_width_mm"]) if d["min_width_mm"] is not None else w
        d["below_min_segments"] += int(w + 1e-9 < width_min)
    via_by_net = Counter()
    for v in blocks(board_txt, "via"):
        n = NET.search(v)
        if n:
            via_by_net[n[1]] += 1
    for net, v in by_net.items():
        v["length_mm"] = round(v["length_mm"], 3)
        v["vias"] = via_by_net[net]

    groups = {}
    for ch, q, series, pulldown in [("R","Q1","R4","R7"),
                                    ("G","Q2","R5","R8"),
                                    ("B","Q3","R6","R9")]:
        groups[ch] = {
            "mcu_to_series_r_mm": pad_dist(fps, "U1", series, f"/PWM_{ch}"),
            "series_r_to_gate_mm": pad_dist(fps, series, q, f"/GATE_{ch}"),
            "pulldown_to_gate_mm": pad_dist(fps, pulldown, q, f"/GATE_{ch}"),
            "mosfet_to_connector_mm": pad_dist(fps, q, "J2", f"/LED_{ch}"),
        }
    local_supply = {
        "U1_VCAP_C4_mm": pad_dist(fps, "U1", "C4", "/VCAP"),
        "U2_V3_C2_mm": pad_dist(fps, "U2", "C2", "/V3")
    }
    passive_corridor = []
    for ref in ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9",
                "C1", "C2", "C3", "C4", "C5"]:
        if ref not in fps:
            continue
        f = fps[ref]
        if len(f["pads"]) != 2:
            continue
        padnets = set(p["net"] for p in f["pads"])
        for s in segments:
            if s["layer"] != "F.Cu" or s["net"] in padnets:
                continue
            d, t = point_segment(f["xy"], s["a"], s["b"])
            if d <= 0.2 + 1e-8 and 0.02 < t < 0.98:
                passive_corridor.append({
                    "ref": ref, "net": s["net"], "centerline_to_fp_center_mm": round(d,4),
                    "trace_width_mm": s["w"], "from": s["a"], "to": s["b"],
                    "status": "ADVISORY_NOT_DRC"
                })
    # Does not infer zone connectivity or whether its copper is actually filled.
    zones = []
    for z in blocks(board_txt, "zone"):
        n = NET.search(z)
        if n:
            zones.append(n[1])
    routed_nets = set(by_net)
    geometry = geometry_audit(board, width_min)
    return {
        "source_board": str(board),
        "board_sha256": hashlib.sha256(raw).hexdigest(),
        "rulepack_schema": root["schema"],
        "checks_executed": ["SOURCE_GEOMETRY", "PROJECT_WIDTH", "PAD_CENTER_GROUPS",
                            "UNRELATED_SMD_GAP_CANDIDATES", "NET_INVENTORY", "VIA_COUNTS"],
        "checks_not_executed": ["KICAD_NATIVE_DRC_ERC_PARITY", "FILLED_ZONE_CONNECTIVITY",
                                "POWER_THERMAL", "USB_IMPEDANCE", "ELECTRICAL_FUNCTION"],
        "reference_evidence": "PRIOR_COLDCHAIN_STATIC_EXTRACTION_NOT_RERUN",
        "all_routed_net_count": len(routed_nets),
        "net_coverage": {
            "expected": len(required), "missing_from_routed": sorted(required-routed_nets),
            "unexpected_routed": sorted(routed_nets-required)
        },
        "footprint_count": len(fps), "segment_count": len(segments),
        "via_count": sum(via_by_net.values()), "gnd_zone_defined": "/GND" in zones,
        "gnd_zone_filled_checked": False,
        "minimum_track_width_mm_from_project": width_min,
        "under_min_segments": geometry["underwidth_count"],
        "owner_no_90_degree_policy_elbows": geometry["right_angle_elbow_count"],
        "rgb_chain_pad_distance": groups,
        "local_supply_pad_distance": local_supply,
        "passive_corridor_advisories": passive_corridor,
        "net_stats": dict(sorted(by_net.items())),
        "activated_static_rule_ids": [
            "CLT-01","CLT-02","CLT-04","CLT-06","CLT-15","CLT-16","CLT-17"
        ],
        "inactive_applicability_rules": ["CLT-09","CLT-12","CLT-13","CLT-14"],
        "rule_disposition": "STATIC_EVIDENCE_ONLY_NO_PASS",
        "owner_input_mutated": False,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pcb", type=Path)
    p.add_argument("--rules", type=Path, default=Path(__file__).resolve().parent.parent /
                   "reference/coldchain/COLDCHAIN_TO_TRAINING_RULES.json")
    p.add_argument("--json-out", type=Path)
    args = p.parse_args()
    report = inspect(args.pcb, args.rules)
    output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(output, encoding="utf-8")
    print(output)

if __name__ == "__main__":
    main()
