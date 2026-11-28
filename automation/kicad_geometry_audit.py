"""Read-only, machine-readable geometry export for a native KiCad PCB."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import pcbnew


def mm(value):
    return round(pcbnew.ToMM(value), 5)


def point(value):
    return {"x_mm": mm(value.x), "y_mm": mm(value.y)}


def sha(path):
    raw = Path(path).read_bytes()
    normalized = raw.replace(b"\r\n", b"\n") if Path(path).suffix.lower() == ".kicad_pcb" else raw
    return hashlib.sha256(normalized).hexdigest()


def audit(board_path):
    board_path = Path(board_path).resolve()
    board = pcbnew.LoadBoard(str(board_path))
    footprints = []
    for footprint in sorted(board.GetFootprints(), key=lambda item: item.GetReference()):
        pads = []
        for pad in footprint.Pads():
            pads.append({
                "number": str(pad.GetNumber()),
                "net": str(pad.GetNetname()),
                "position": point(pad.GetPosition()),
                "size_mm": {"x": mm(pad.GetSize().x), "y": mm(pad.GetSize().y)},
                "shape": str(pad.GetShape()),
                "layers": [str(board.GetLayerName(layer)) for layer in pad.GetLayerSet().Seq()],
                "drill_mm": mm(pad.GetDrillSize().x) if pad.GetDrillSize().x else 0,
            })
        fpid = footprint.GetFPID()
        footprints.append({
            "reference": str(footprint.GetReference()),
            "value": str(footprint.GetValue()),
            "footprint": str(fpid.GetLibItemName()),
            "position": point(footprint.GetPosition()),
            "rotation_deg": round(footprint.GetOrientationDegrees(), 4),
            "pads": pads,
        })

    tracks, vias = [], []
    for item in board.GetTracks():
        if type(item).__name__ == "PCB_VIA":
            vias.append({
                "net": str(item.GetNetname()),
                "position": point(item.GetPosition()),
                "diameter_mm": mm(item.GetWidth(pcbnew.F_Cu)),
                "drill_mm": mm(item.GetDrill()),
                "top_layer": str(board.GetLayerName(item.TopLayer())),
                "bottom_layer": str(board.GetLayerName(item.BottomLayer())),
            })
        else:
            start, end = item.GetStart(), item.GetEnd()
            p1, p2 = point(start), point(end)
            length = math.hypot(p2["x_mm"] - p1["x_mm"], p2["y_mm"] - p1["y_mm"])
            tracks.append({
                "net": str(item.GetNetname()),
                "layer": str(item.GetLayerName()),
                "start": p1,
                "end": p2,
                "width_mm": mm(item.GetWidth()),
                "length_mm": round(length, 5),
            })

    zones = []
    for zone in board.Zones():
        layers = [str(board.GetLayerName(layer)) for layer in zone.GetLayerSet().Seq()]
        polygon_set = zone.Outline()
        boundaries = []
        for outline_index in range(polygon_set.OutlineCount()):
            outline = polygon_set.Outline(outline_index)
            boundaries.append([point(outline.CPoint(index)) for index in range(outline.PointCount())])
        zones.append({
            "net": str(zone.GetNetname()),
            "layers": layers,
            "priority": zone.GetAssignedPriority(),
            "clearance_mm": mm(zone.GetLocalClearance()),
            "thermal_gap_mm": mm(zone.GetThermalReliefGap()),
            "thermal_spoke_width_mm": mm(zone.GetThermalReliefSpokeWidth()),
            "is_rule_area": bool(zone.GetIsRuleArea()),
            "outline_polygons": boundaries,
        })

    edge_box = board.GetBoardEdgesBoundingBox()
    return {
        "schema_version": 1,
        "board": str(board_path),
        "sha256_normalized_lf": sha(board_path),
        "kicad": pcbnew.GetBuildVersion(),
        "copper_layers": [str(board.GetLayerName(layer)) for layer in board.GetEnabledLayers().Seq()
                          if layer in (pcbnew.F_Cu, pcbnew.B_Cu)],
        "edge_bbox_mm": {
            "x_min": mm(edge_box.GetX()), "y_min": mm(edge_box.GetY()),
            "x_max": mm(edge_box.GetRight()), "y_max": mm(edge_box.GetBottom()),
            "width": mm(edge_box.GetWidth()), "height": mm(edge_box.GetHeight()),
        },
        "footprints": footprints,
        "track_segments": tracks,
        "vias": vias,
        "zones": zones,
        "counts": {"footprints": len(footprints), "pads": sum(len(fp["pads"]) for fp in footprints),
                   "track_segments": len(tracks), "vias": len(vias), "zones": len(zones)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = audit(args.board)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"output": str(args.output), "sha256": result["sha256_normalized_lf"],
                      "counts": result["counts"]}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
