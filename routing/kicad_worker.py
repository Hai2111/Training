#!/usr/bin/env python3
"""KiCad 10 pcbnew backend for staged, scoped Specctra autorouting.

Requires a Python interpreter that can import KiCad's matching pcbnew module.
No imported dependency when only using --help. Never writes the source board.
"""
import argparse
import json
from pathlib import Path
import sys


def load_api():
    try:
        import pcbnew  # type: ignore
        return pcbnew
    except ImportError as e:
        raise SystemExit("KiCad pcbnew Python binding unavailable. Run with KiCad 10's Python: " + str(e))


def tracks(board, pcbnew):
    result = {}
    for item in board.GetTracks():
        net = str(item.GetNetname())
        start, end = item.GetStart(), item.GetEnd()
        layer = int(item.GetLayer())
        is_via = isinstance(item, pcbnew.PCB_VIA)
        token = ["V" if is_via else "S", layer, int(start.x), int(start.y),
                 int(end.x), int(end.y), int(item.GetWidth())]
        if is_via:
            token.append(int(item.GetDrillValue()))
        result.setdefault(net, []).append(token)
    return {n: sorted(v, key=str) for n, v in sorted(result.items())}


def footprints(board):
    result = []
    for fp in board.GetFootprints():
        pos = fp.GetPosition()
        pads = sorted([(str(p.GetNumber()), str(p.GetNetname())) for p in fp.Pads()])
        result.append([str(fp.GetReference()), int(pos.x), int(pos.y),
                       round(float(fp.GetOrientationDegrees()), 4), pads])
    return sorted(result, key=str)


def zones(board):
    result = []
    for z in board.Zones():
        result.append((str(z.GetNetname()), int(z.GetLayer())))
    return sorted(result)


def manifest(board, pcbnew):
    return {"footprints": footprints(board), "zones": zones(board),
            "tracks_by_net": tracks(board, pcbnew)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=("prepare", "import", "snapshot"))
    p.add_argument("--board", required=True, type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--dsn", type=Path)
    p.add_argument("--ses", type=Path)
    p.add_argument("--nets", nargs="*", default=[])
    p.add_argument("--manifest", required=True, type=Path)
    a = p.parse_args()
    pcbnew = load_api()
    board = pcbnew.LoadBoard(str(a.board.resolve()))
    if board is None:
        raise SystemExit("Cannot open KiCad board")
    before = manifest(board, pcbnew)
    if a.command == "prepare":
        if not a.out or not a.dsn or not a.nets:
            p.error("prepare requires --out --dsn and --nets")
        available = set(before["tracks_by_net"])
        bad = sorted(set(a.nets) - available)
        if bad:
            raise SystemExit(f"Unroutable/unknown selected net names: {bad}")
        for item in list(board.GetTracks()):
            if str(item.GetNetname()) in a.nets:
                board.Remove(item)
        a.out.parent.mkdir(parents=True, exist_ok=True)
        pcbnew.SaveBoard(str(a.out.resolve()), board)
        if not pcbnew.ExportSpecctraDSN(board, str(a.dsn.resolve())):
            raise SystemExit("ExportSpecctraDSN returned false")
        # KiCad 10's ExportSpecctraDSN/SaveBoard can invalidate SWIG wrappers
        # kept from the mutable BOARD. Reload *the saved candidate copy* to
        # ensure fresh native ownership before snapshotting its footprints.
        reloaded = pcbnew.LoadBoard(str(a.out.resolve()))
        if reloaded is None:
            raise SystemExit("Prepared board failed to reload for post-export manifest")
        report = {"command": "prepare", "removed_nets": a.nets,
                  "before": before, "after": manifest(reloaded, pcbnew)}
    elif a.command == "import":
        if not a.out or not a.ses or not a.ses.is_file():
            p.error("import requires --out and existing --ses")
        if not pcbnew.ImportSpecctraSES(board, str(a.ses.resolve())):
            raise SystemExit("ImportSpecctraSES returned false")
        a.out.parent.mkdir(parents=True, exist_ok=True)
        pcbnew.SaveBoard(str(a.out.resolve()), board)
        reloaded = pcbnew.LoadBoard(str(a.out.resolve()))
        if reloaded is None:
            raise SystemExit("SES candidate failed to reload for post-import manifest")
        report = {"command": "import", "before": before,
                  "after": manifest(reloaded, pcbnew)}
    else:
        report = {"command": "snapshot", "after": before}
    a.manifest.parent.mkdir(parents=True, exist_ok=True)
    a.manifest.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[kicad-worker] {a.command}: {a.manifest}")


if __name__ == "__main__":
    main()
