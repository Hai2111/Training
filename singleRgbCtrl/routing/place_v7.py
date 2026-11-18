#!/usr/bin/env python3
"""Build an isolated V7 placement candidate and remove all routed copper."""

import argparse
import json
import math
from pathlib import Path

import pcbnew


PLACEMENT = {
    # Keep the two ICs and mechanically viable MOSFET arrangement. Re-pack their
    # satellites to open routing corridors instead of forcing an impossible row.
    "U2": (8.00, 15.0, 180.0),
    "C1": (2.50, 19.20, 180.0),
    "C2": (13.50, 15.25, 0.0),
    # Shift the MCU toward U2 and the left-side power stage as one system.  This
    # shortens UART, PWM_B, and PWM_G without entering either connector courtyard.
    "U1": (20.00, 18.00, 0.0),
    "R3": (13.50, 12.00, 0.0),
    "C4": (14.50, 19.75, 180.0),
    "C3": (14.50, 21.75, 180.0),
    # Move bulk input capacitance to the protected VBUS side and leave the
    # J1-to-U2 D+/D- corridor free of unrelated parts.
    "R2": (16.50, 10.75, -90.0),
    "R1": (22.00, 10.75, -90.0),
    "D1": (23.50, 10.00, -90.0),
    "C5": (26.00, 11.00, -90.0),
    # Mechanical connector clearances force the MOSFET groups to the two sides.
    "Q3": (8.00, 22.50, -90.0),
    "Q2": (8.00, 27.50, 0.0),
    "Q1": (23.50, 26.00, -90.0),
    "R6": (11.30, 21.50, 180.0),
    "R5": (4.70, 24.50, 0.0),
    "R4": (23.25, 22.75, 0.0),
    "R9": (5.45, 22.00, -90.0),
    "R8": (5.00, 27.00, -90.0),
    "R7": (26.25, 26.00, -90.0),
}


def add_passive_body_keepouts(board):
    """Block F.Cu tracks/vias through the gap between two SMD pads."""
    count = 0
    for fp in board.GetFootprints():
        pads = list(fp.Pads())
        if len(pads) != 2 or not all(p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD for p in pads):
            continue
        p1, p2 = pads
        x1, y1 = pcbnew.ToMM(p1.GetPosition().x), pcbnew.ToMM(p1.GetPosition().y)
        x2, y2 = pcbnew.ToMM(p2.GetPosition().x), pcbnew.ToMM(p2.GetPosition().y)
        dx, dy = x2-x1, y2-y1
        distance = math.hypot(dx, dy)
        if distance < 0.3:
            continue
        ux, uy = dx/distance, dy/distance
        vx, vy = -uy, ux
        cx, cy = (x1+x2)/2, (y1+y2)/2
        length = max(0.20, distance-1.0)
        width = 0.55 if distance < 1.2 else 0.70
        hl, hw = length/2, width/2
        corners = [
            (cx-ux*hl-vx*hw, cy-uy*hl-vy*hw),
            (cx+ux*hl-vx*hw, cy+uy*hl-vy*hw),
            (cx+ux*hl+vx*hw, cy+uy*hl+vy*hw),
            (cx-ux*hl+vx*hw, cy-uy*hl+vy*hw),
        ]
        outline = pcbnew.SHAPE_LINE_CHAIN()
        for x, y in corners:
            outline.Append(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        outline.SetClosed(True)
        zone = pcbnew.ZONE(board)
        zone.SetLayer(pcbnew.F_Cu)
        zone.SetIsRuleArea(True)
        zone.SetDoNotAllowTracks(True)
        zone.SetDoNotAllowVias(True)
        zone.SetDoNotAllowPads(False)
        zone.SetDoNotAllowFootprints(False)
        zone.SetDoNotAllowZoneFills(False)
        zone.SetZoneName(f"no_track_under_{fp.GetReference()}")
        zone.AddPolygon(outline)
        board.Add(zone)
        count += 1
    return count


def footprint_state(board):
    return {
        fp.GetReference(): {
            "x_mm": round(pcbnew.ToMM(fp.GetPosition().x), 4),
            "y_mm": round(pcbnew.ToMM(fp.GetPosition().y), 4),
            "rotation_deg": round(fp.GetOrientationDegrees(), 4),
            "pads": sorted((str(p.GetNumber()), str(p.GetNetname())) for p in fp.Pads()),
        }
        for fp in board.GetFootprints()
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    board = pcbnew.LoadBoard(str(args.source.resolve()))
    before = footprint_state(board)
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    missing = sorted(set(PLACEMENT) - set(footprints))
    if missing:
        raise SystemExit(f"Missing footprints: {missing}")

    for item in list(board.GetTracks()):
        board.RemoveNative(item)

    for ref, (x, y, rotation) in PLACEMENT.items():
        fp = footprints[ref]
        fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        fp.SetOrientationDegrees(rotation)

    keepout_count = add_passive_body_keepouts(board)

    after = footprint_state(board)
    anchors = ["J1", "J2", "J3", "J4"]
    report = {
        "source": str(args.source),
        "output": str(args.output),
        "anchors_unchanged": all(before[r] == after[r] for r in anchors),
        "pad_maps_unchanged": all(before[r]["pads"] == after[r]["pads"] for r in before),
        "moved": {r: {"before": before[r], "after": after[r]} for r in PLACEMENT},
        "removed_track_and_via_count": len(list(pcbnew.LoadBoard(str(args.source.resolve())).GetTracks())),
        "passive_body_keepout_count": keepout_count,
    }
    if not report["anchors_unchanged"] or not report["pad_maps_unchanged"]:
        raise SystemExit("Anchor or pad/net invariant failed")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(args.output.resolve()), board)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
