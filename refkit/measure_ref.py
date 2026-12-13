#!/usr/bin/env python3
"""Đo hình học layout trên một board KiCad BẤT KỲ (thiết kế tham chiếu bên ngoài).

    python -m refkit.measure_ref board.kicad_pcb [--out measure.json] [--focus U3,J1]

Đo cùng những đại lượng mà score.py dùng để chấm, để ngưỡng chấm có căn cứ từ
CAD thật chứ không từ cảm tính:

  satellites   mỗi pad của linh kiện 2 chân (R/C/L/FB/D) -> pad cùng net gần nhất
               của linh kiện chính (U/Q/J...): khe hở đồng–đồng, khoảng cách tâm,
               chiều dài đường đồng thật (nếu nối bằng track).
  widths       bề rộng track theo nhóm net (power / gnd / signal), có trọng số chiều dài.
  vias         kích thước via, số via theo net.
  ground       zone GND ở lớp nào, số via GND.
  pairs        cặp vi sai nhận ra theo tên (…_P/_N, D+/D-, DP/DM, A/B): chiều dài hai net.

Không sửa file nguồn. Không cần cài KiCad.
"""
import argparse
import collections
import json
import math
import re
import statistics
import sys
import os

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model

PASSIVE = re.compile(r"^(R|C|L|FB|D|RN|TVS|LED)\d", re.I)
MAIN = re.compile(r"^(U|IC|Q|T|J|P|CN|CON|USB|X|Y|SW|K|M|MOD)[A-Z_\-]*\d", re.I)
GROUND = re.compile(r"(^|/)(A|D|P)?(GND|VSS|0V|EARTH)(\b|_|$)", re.I)
POWER = re.compile(r"(^|/)(\+?\d+(\.\d+)?V\d*|\+?\d+V\d+|V(CC|DD|BUS|USB|BAT|IN|OUT|SYS|PP)\w*|PWR\w*|\+\w+)$", re.I)


def net_class(name):
    if GROUND.search(name):
        return "gnd"
    if POWER.search(name):
        return "power"
    return "signal"


def quantiles(values):
    values = sorted(values)
    if not values:
        return None

    def at(q):
        position = q * (len(values) - 1)
        low = int(math.floor(position))
        high = min(low + 1, len(values) - 1)
        return round(values[low] + (values[high] - values[low]) * (position - low), 2)

    return {"n": len(values), "min": round(values[0], 2), "median": at(0.5), "p75": at(0.75), "p90": at(0.9), "max": round(values[-1], 2)}


def satellites(board, focus=None):
    by_net = collections.defaultdict(list)
    for pad in board.pads():
        if pad.net:
            by_net[pad.net].append(pad)
    copper_cache = {}
    records = []
    for footprint in board.footprints.values():
        if not PASSIVE.match(footprint.ref) or len(footprint.pads) != 2:
            continue
        for pad in footprint.pads:
            if not pad.net or net_class(pad.net) == "gnd":
                continue
            other = next(item for item in footprint.pads if item is not pad)
            targets = [item for item in by_net[pad.net] if MAIN.match(item.ref) and item.ref != footprint.ref]
            if focus:
                targets = [item for item in targets if item.ref in focus]
            if not targets:
                continue
            target = min(targets, key=lambda item: pad.gap_to(item))
            if pad.net not in copper_cache:
                copper_cache[pad.net] = model.Copper(board, pad.net, zones_connect=False)
            copper = copper_cache[pad.net]
            path = copper.path_length(pad, target)
            target_fp = board.footprints[target.ref]
            role = "decoupling" if footprint.ref[0].upper() == "C" and net_class(other.net or "") == "gnd" and net_class(pad.net) != "signal" else \
                   "cap_signal" if footprint.ref[0].upper() == "C" else \
                   "resistor" if footprint.ref[0].upper() == "R" else "other"
            records.append({"part": footprint.ref, "value": footprint.value, "package": footprint.lib_id.split(":")[-1],
                            "net": pad.net, "other_net": other.net, "role": role,
                            "target": target.name, "target_value": target_fp.value, "target_package": target_fp.lib_id.split(":")[-1],
                            "gap_mm": round(pad.gap_to(target), 2), "centre_mm": round(math.dist(pad.at, target.at), 2),
                            "copper_path_mm": None if path is None else round(path, 2),
                            "same_side": footprint.layer == target_fp.layer})
    return records


def link(board, ref_a, ref_b):
    """Hai linh kiện chính (ví dụ IC bảo vệ ESD và connector): với mỗi net chung, khe hở và đường đồng giữa hai pad gần nhất."""
    out = []
    a, b = board.footprints[ref_a], board.footprints[ref_b]
    for net in sorted({pad.net for pad in a.pads if pad.net} & {pad.net for pad in b.pads if pad.net}):
        if net_class(net) == "gnd":
            continue
        pad_a, pad_b = min(((pa, pb) for pa in a.pads if pa.net == net for pb in b.pads if pb.net == net), key=lambda pair: pair[0].gap_to(pair[1]))
        path = model.Copper(board, net, zones_connect=False).path_length(pad_a, pad_b)
        out.append({"net": net, "from": pad_a.name, "to": pad_b.name, "gap_mm": round(pad_a.gap_to(pad_b), 2),
                    "centre_mm": round(math.dist(pad_a.at, pad_b.at), 2), "copper_path_mm": None if path is None else round(path, 2)})
    return out


def widths(board):
    out = {}
    for group in ("power", "gnd", "signal"):
        lengths = collections.Counter()
        for segment in board.segments:
            if net_class(segment["net"]) == group and segment["net"]:
                lengths[round(segment["w"], 3)] += math.dist(segment["a"], segment["b"])
        total = sum(lengths.values())
        if not total:
            continue
        ordered = sorted(lengths.items())
        running, median = 0.0, ordered[-1][0]
        for width, length in ordered:
            running += length
            if running >= total / 2:
                median = width
                break
        out[group] = {"total_mm": round(total, 1), "min_mm": ordered[0][0], "median_by_length_mm": median, "max_mm": ordered[-1][0],
                      "by_width_mm": {str(width): round(length, 1) for width, length in ordered}}
    return out


def pairs(board):
    names = sorted({segment["net"] for segment in board.segments if segment["net"]})
    found = []
    for name in names:
        for plus, minus in (("_P", "_N"), ("+", "-"), ("DP", "DM"), ("DP", "DN"), ("_A", "_B"), ("D+", "D-")):
            if name.endswith(plus) and (name[: -len(plus)] + minus) in names:
                found.append((name, name[: -len(plus)] + minus))
    out = []
    for a, b in found:
        entry = {"nets": [a, b]}
        for key, net in (("a", a), ("b", b)):
            segments = [segment for segment in board.segments if segment["net"] == net]
            entry[key] = {"track_mm": round(sum(math.dist(s["a"], s["b"]) for s in segments), 2),
                          "widths_mm": sorted({s["w"] for s in segments}), "vias": sum(1 for via in board.vias if via["net"] == net),
                          "layers": sorted({s["layer"] for s in segments})}
        entry["mismatch_mm"] = round(abs(entry["a"]["track_mm"] - entry["b"]["track_mm"]), 2)
        out.append(entry)
    return out


def measure(path, focus=None, links=()):
    board = model.Board(path)
    records = satellites(board, focus)
    via_sizes = collections.Counter((via["size"], via["drill"]) for via in board.vias)
    ground_nets = sorted({pad.net for pad in board.pads() if pad.net and net_class(pad.net) == "gnd"})
    copper_layers = sorted({segment["layer"] for segment in board.segments} | {layer for zone in board.zones for layer in zone["layers"] if layer.endswith(".Cu")})
    summary = {}
    for role in ("decoupling", "resistor", "cap_signal", "other"):
        chosen = [record for record in records if record["role"] == role]
        if chosen:
            summary[role] = {"gap_mm": quantiles([record["gap_mm"] for record in chosen]),
                             "centre_mm": quantiles([record["centre_mm"] for record in chosen]),
                             "copper_path_mm": quantiles([record["copper_path_mm"] for record in chosen if record["copper_path_mm"] is not None])}
    outline = board.outline
    return {"file": os.path.basename(str(path)), "sha256": board.sha256, "kicad_file_version": board.version,
            "board_mm": None if not outline else [round(outline[2] - outline[0], 2), round(outline[3] - outline[1], 2)],
            "copper_layers": copper_layers, "footprints": len(board.footprints), "tracks": len(board.segments), "vias": len(board.vias),
            "ground": {"nets": ground_nets,
                       "zones": [{"net": zone["net"], "layers": zone["layers"]} for zone in board.zones if not zone["keepout"] and net_class(zone["net"] or "") == "gnd"],
                       "vias_on_ground": sum(1 for via in board.vias if net_class(via["net"]) == "gnd")},
            "via_sizes_mm": [{"diameter": size, "drill": drill, "count": count} for (size, drill), count in via_sizes.most_common()],
            "widths": widths(board), "pairs": pairs(board), "satellite_summary": summary,
            "links": {f"{a}:{b}": link(board, a, b) for a, b in links}, "satellites": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb")
    parser.add_argument("--out")
    parser.add_argument("--focus", help="chỉ đo vệ tinh của các linh kiện chính này, ví dụ U3,J1")
    parser.add_argument("--link", action="append", default=[], help="đo hai linh kiện chính trên các net chung, ví dụ U1:J1 (lặp lại được)")
    args = parser.parse_args()
    result = measure(args.pcb, set(args.focus.split(",")) if args.focus else None, [tuple(item.split(":")) for item in args.link])
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=1, ensure_ascii=False)
    brief = {key: result[key] for key in ("file", "board_mm", "copper_layers", "footprints", "tracks", "vias", "ground", "satellite_summary")}
    brief["widths"] = {group: {k: v for k, v in data.items() if k != "by_width_mm"} for group, data in result["widths"].items()}
    brief["pairs"] = result["pairs"]
    brief["links"] = result["links"]
    print(json.dumps(brief, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
