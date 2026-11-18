#!/usr/bin/env python3
"""Prepare a finish-only routing trial from a reviewed front-heavy board.

The existing F.Cu routing is locked so the finishing pass may only add the
remaining connections.  The temporary full-board B.Cu track prohibition used
for the first pass is removed; passive-body keepouts are retained.
"""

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
    removed = 0
    for zone in list(board.Zones()):
        if zone.GetZoneName() == "routing_trial_no_signal_tracks_on_BCu":
            board.RemoveNative(zone)
            removed += 1

    locked = 0
    for item in board.GetTracks():
        item.SetLocked(True)
        locked += 1

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.dsn.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(args.output.resolve()), board)
    if not pcbnew.ExportSpecctraDSN(board, str(args.dsn.resolve())):
        raise SystemExit("ExportSpecctraDSN returned false")
    print(f"removed_trial_keepouts={removed} locked_items={locked}")


if __name__ == "__main__":
    main()
