#!/usr/bin/env python3
"""Apply candidate minimum widths after SES import; never edits source in place."""

import argparse
from pathlib import Path

import pcbnew


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    board = pcbnew.LoadBoard(str(args.source.resolve()))
    changed = 0
    power = {"/+5V", "/LED_R", "/LED_G", "/LED_B"}
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            continue
        target = 0.3 if item.GetNetname() in power else 0.2
        if pcbnew.ToMM(item.GetWidth()) + 1e-9 < target:
            item.SetWidth(pcbnew.FromMM(target))
            changed += 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(args.output.resolve()), board)
    print(f"widened_segments={changed}")


if __name__ == "__main__":
    main()
