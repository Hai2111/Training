#!/usr/bin/env python3
"""Restore only conflicting widened power segments to a 0.2 mm neck-down."""

import argparse
import json
from pathlib import Path

import pcbnew


POWER_NETS = {"/+5V", "/LED_R", "/LED_G", "/LED_B"}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("drc", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    report = json.loads(args.drc.read_text(encoding="utf-8"))
    conflicting = set()
    for violation in report.get("violations", []):
        if violation.get("type") not in {"clearance", "tracks_crossing", "shorting_items"}:
            continue
        for item in violation.get("items", []):
            if item.get("description", "").startswith("Track ["):
                conflicting.add(item.get("uuid"))

    board = pcbnew.LoadBoard(str(args.source.resolve()))
    relaxed = []
    for item in board.GetTracks():
        if isinstance(item, pcbnew.PCB_VIA):
            continue
        uuid = str(item.m_Uuid.AsString())
        if uuid in conflicting and item.GetNetname() in POWER_NETS:
            item.SetWidth(pcbnew.FromMM(0.2))
            relaxed.append(uuid)

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(args.output.resolve()), board)
    print(f"relaxed_power_segments={len(relaxed)}")


if __name__ == "__main__":
    main()
