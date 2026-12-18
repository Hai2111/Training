#!/usr/bin/env python3
"""In toạ độ pad để viết đường tâm (toạ độ tuyệt đối của KiCad, mm; trùng toạ độ mà pcbops và cú pháp đường tâm dùng).
Chạy bằng Python của KiCad (cần pcbnew):

    "C:\Program Files\KiCad\10.0\bin\python.exe" agent/tools/pads.py board.kicad_pcb            mọi pad
    "C:\Program Files\KiCad\10.0\bin\python.exe" agent/tools/pads.py board.kicad_pcb U1 C3      chỉ các linh kiện này
    ... --json                                                                                   dạng JSON

Mỗi dòng: REF.PAD  net  x  y  rộng x cao  lớp  | dòng đầu mỗi linh kiện: tâm, góc, mặt. Pad trùng số in kèm #k (REF.PAD#k).
"""
import json
import sys

import pcbnew


def mm(value):
    return round(pcbnew.ToMM(value), 4)


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    as_json = "--json" in sys.argv
    if not args:
        print(__doc__)
        return 1
    board = pcbnew.LoadBoard(args[0])
    wanted = set(args[1:])
    rows = []
    for footprint in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
        ref = footprint.GetReference()
        if wanted and ref not in wanted:
            continue
        seen = {}
        pads = []
        for pad in footprint.Pads():
            number = pad.GetNumber()
            seen[number] = seen.get(number, 0) + 1
            name = f"{ref}.{number}" + (f"#{seen[number]}" if seen[number] > 1 else "")
            size = pad.GetSize(pcbnew.F_Cu) if hasattr(pad, "GetSize") else pad.GetSize()
            layers = "THT" if pad.HasHole() else ("F" if pad.IsOnLayer(pcbnew.F_Cu) else "B")
            pads.append({"pad": name, "net": pad.GetNetname(), "x": mm(pad.GetPosition().x), "y": mm(pad.GetPosition().y),
                         "w": mm(size.x), "h": mm(size.y), "layer": layers})
        rows.append({"ref": ref, "value": footprint.GetValue(), "x": mm(footprint.GetPosition().x), "y": mm(footprint.GetPosition().y),
                     "rot": footprint.GetOrientationDegrees(), "side": "B" if footprint.IsFlipped() else "F", "pads": pads})
    if as_json:
        print(json.dumps(rows, ensure_ascii=False))
        return 0
    for row in rows:
        print(f"{row['ref']} ({row['value']})  tâm {row['x']}, {row['y']}  góc {row['rot']:g}  mặt {row['side']}")
        for pad in row["pads"]:
            print(f"  {pad['pad']:10} {pad['net'] or '-':12} {pad['x']:9.4f} {pad['y']:9.4f}  {pad['w']:g}x{pad['h']:g}  {pad['layer']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
