#!/usr/bin/env python3
"""Normalize an imported finish-only SES for native KiCad verification."""

import argparse
from pathlib import Path

import pcbnew


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    board = pcbnew.LoadBoard(str(args.source.resolve()))
    tracks = 0
    vias = 0
    for item in board.GetTracks():
        item.SetLocked(False)
        if isinstance(item, pcbnew.PCB_VIA):
            # Freerouting's imported vias can otherwise retain a 0.1 mm hole.
            item.SetWidth(pcbnew.FromMM(0.6))
            item.SetDrill(pcbnew.FromMM(0.3))
            vias += 1
        else:
            item.SetWidth(pcbnew.FromMM(0.2))
            tracks += 1

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(args.output.resolve()), board)
    print(f"normalized_tracks={tracks} normalized_vias={vias}")


if __name__ == "__main__":
    main()
