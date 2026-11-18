#!/usr/bin/env python3
"""Create an isolated routing trial that forbids tracks on B.Cu."""

import argparse
from pathlib import Path

import pcbnew


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("dsn", type=Path)
    args = parser.parse_args()

    board = pcbnew.LoadBoard(str(args.source.resolve()))
    outline = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in ((0.30, 0.30), (29.70, 0.30), (29.70, 29.70), (0.30, 29.70)):
        outline.Append(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    outline.SetClosed(True)

    area = pcbnew.ZONE(board)
    area.SetLayer(pcbnew.B_Cu)
    area.SetIsRuleArea(True)
    area.SetZoneName("routing_trial_no_signal_tracks_on_BCu")
    area.SetDoNotAllowTracks(True)
    area.SetDoNotAllowVias(False)
    area.SetDoNotAllowPads(False)
    area.SetDoNotAllowFootprints(False)
    area.SetDoNotAllowZoneFills(False)
    area.AddPolygon(outline)
    board.Add(area)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.dsn.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(args.output.resolve()), board)
    if not pcbnew.ExportSpecctraDSN(board, str(args.dsn.resolve())):
        raise SystemExit("ExportSpecctraDSN returned false")


if __name__ == "__main__":
    main()
