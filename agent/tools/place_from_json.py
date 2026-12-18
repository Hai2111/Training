#!/usr/bin/env python3
"""Đặt footprint theo một file JSON trên BẢN SAO của board. Chạy bằng Python của KiCad (cần pcbnew):

    "C:\Program Files\KiCad\10.0\bin\python.exe" agent/tools/place_from_json.py in.kicad_pcb placement.json out.kicad_pcb

placement.json (toạ độ tâm footprint, mm; góc độ; mặt F hoặc B):
    {"U1": {"at": [12.0, 8.5], "rot": 90},
     "C1": {"at": [10.2, 8.5], "rot": 0, "side": "F"},
     "_why": "ghi chú bắt đầu bằng _ được bỏ qua"}

Không đi dây, không đổ đồng, không ghi đè in.kicad_pcb (out phải khác in). In JSON: footprint đã đặt, footprint chưa có
trong file (chưa đặt), ref không có trên board, footprint lòi ra ngoài Edge.Cuts. Mã thoát 1 nếu có ref sai hoặc out trùng in.
Sau bước này chạy DRC (courtyard chồng nhau) và `python -m refkit.gaps out.kicad_pcb --lanes --png lanes.png`.
"""
import json
import os
import sys

import pcbnew


def flip(footprint):
    position = footprint.GetPosition()
    try:
        footprint.Flip(position, pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    except (AttributeError, TypeError):
        footprint.Flip(position, False)


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        return 1
    source, placement_path, out = sys.argv[1:4]
    if os.path.abspath(source) == os.path.abspath(out):
        print(json.dumps({"error": "out trùng in: làm trên bản sao"}, ensure_ascii=False))
        return 1
    board = pcbnew.LoadBoard(source)
    with open(placement_path, encoding="utf-8") as handle:
        placement = {key: value for key, value in json.load(handle).items() if not key.startswith("_")}
    placed, unknown = [], []
    for ref, item in placement.items():
        footprint = board.FindFootprintByReference(ref)
        if footprint is None:
            unknown.append(ref)
            continue
        want_back = item.get("side", "F").upper() == "B"
        if want_back != footprint.IsFlipped():
            flip(footprint)
        x, y = item["at"]
        footprint.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
        footprint.SetOrientationDegrees(float(item.get("rot", 0)))
        placed.append(ref)
    edges = board.GetBoardEdgesBoundingBox()
    outside = []
    for footprint in board.GetFootprints():
        box = footprint.GetBoundingBox(False)
        if edges.GetWidth() and not edges.Contains(box):
            outside.append(footprint.GetReference())
    missing = sorted(fp.GetReference() for fp in board.GetFootprints() if fp.GetReference() not in placement)
    pcbnew.SaveBoard(out, board, True)
    project = os.path.splitext(source)[0] + ".kicad_pro"
    if os.path.exists(project):
        import shutil
        shutil.copyfile(project, os.path.splitext(out)[0] + ".kicad_pro")
    print(json.dumps({"out": out, "placed": len(placed), "not_in_json": missing, "unknown_refs": unknown,
                      "outside_edge_cuts": sorted(outside)}, ensure_ascii=False))
    return 1 if unknown else 0


if __name__ == "__main__":
    sys.exit(main())
