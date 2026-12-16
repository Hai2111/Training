#!/usr/bin/env python3
"""Tự kiểm cho refkit.ops.

    python -m refkit.ops_selftest --pure                                      hình học thuần (CI, không cần KiCad)
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -m refkit.ops_selftest   thêm 5 kịch bản trên board Training thật (~1 phút)

Kịch bản board (đầu vào dựng từ refdesigns_rulebook/, chạy trong thư mục tạm):
  power   T01 bỏ zone và via GND -> planes + power (dòng nhánh, lối vào pad) + stitch: DRC 0/0, pour không thắt
  pair    T24 bỏ cặp USB -> pair từ một đường tâm + match: ghi được, lệch <= dung sai, DRC 0/0
  clash   T24 với đường tâm cắt qua chân CH340C: pair KHÔNG ghi, báo chỗ xung đột
  stitch  T50 bỏ zone và via GND -> planes + stitch: DRC 0 lỗi, 0 chưa nối, có via lưới và via cạnh pad
  revert  T50 nhóm SD không đủ chỗ bù: match hoàn lại, chiều dài không đổi
"""
import argparse
import math
import os
import shutil
import sys
import tempfile

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import opsgeom as geo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def expect(condition, message):
    print(("ok   " if condition else "FAIL ") + message)
    if not condition:
        FAILS.append(message)


def pure():
    for delta in (0.05, 0.3, 1.0, 2.5):
        built = geo.meander((0, 0), (12, 0), delta, 1.0, 0.75)
        expect(built is not None, f"meander thêm {delta} mm trên đoạn 12 mm")
        if built:
            points, _ = built
            expect(abs(geo.length(points) - 12 - delta) < 2e-3, f"  dài thêm đúng {delta} mm (được {geo.length(points) - 12:.4f})")
            expect(all(geo.is_45(a, b) for a, b in zip(points, points[1:])), "  mọi đoạn theo bội số 45°")
    diagonal = geo.meander((0, 0), (6, 6), 0.4, 0.8, 0.75, side=-1)
    expect(diagonal is not None and all(geo.is_45(a, b) for a, b in zip(diagonal[0], diagonal[0][1:])), "meander trên đoạn chéo giữ bội số 45°")
    expect(geo.meander((0, 0), (1.0, 0), 1.0, 1.0, 0.75) is None, "đoạn quá ngắn: meander trả None")
    corners = geo.chamfer_corners([(0, 0), (5, 0), (5, 5)], 0.75)
    expect(corners == [(0, 0), (4.25, 0.0), (5.0, 0.75), (5, 5)], "vát góc 90° thành hai góc 45°")
    try:
        geo.chamfer_corners([(0, 0), (5, 0), (0, 1)], 0.5)
        expect(False, "đường tâm gập quá 90° phải báo lỗi")
    except ValueError:
        expect(True, "đường tâm gập quá 90° báo lỗi")
    leg = geo.dogleg((0, 0), (3, 1))
    expect(leg[0] == (0, 0) and leg[-1] == (3, 1) and all(geo.is_45(a, b) for a, b in zip(leg, leg[1:])), "dogleg thẳng-chéo-thẳng")
    expect(geo.ipc_width(1.0) < geo.ipc_width(2.0) < geo.ipc_width(3.0), "IPC-2221: dòng lớn hơn thì rộng hơn")
    expect(abs(geo.ipc_width(3.0) - 1.37) < 0.1, f"IPC-2221 3 A, 35 um, +10 °C ~ 1.37 mm (được {geo.ipc_width(3.0):.2f})")
    suggestion = geo.suggest_pair(90, 0.2, 4.3)
    expect(abs(suggestion["zdiff"] - 90) < 3, f"gợi ý cặp 90 ohm trên điện môi 0.2 mm: {suggestion}")


def board_tests():
    import json
    import pcbnew
    from refkit import ops

    work = tempfile.mkdtemp(prefix="ops_selftest_")

    def prepare(topo, name, strip_zones=False, strip_gnd_vias=False, strip_nets=()):
        source = next(os.path.join(ROOT, "refdesigns_rulebook", d) for d in os.listdir(os.path.join(ROOT, "refdesigns_rulebook"))
                      if d.startswith(topo + "_"))
        folder = os.path.join(work, name)
        os.makedirs(folder)
        board = pcbnew.LoadBoard(os.path.join(source, "board.kicad_pcb"))
        if strip_zones:
            for zone in list(board.Zones()):
                board.Delete(zone)
        for item in list(board.GetTracks()):
            if (strip_gnd_vias and item.GetClass() == "PCB_VIA" and item.GetNetname() == "GND") or item.GetNetname() in strip_nets:
                board.Delete(item)
        path = os.path.join(folder, "in.kicad_pcb")
        pcbnew.SaveBoard(path, board, True)
        shutil.copyfile(os.path.join(source, "board.kicad_pro"), os.path.join(folder, "in.kicad_pro"))
        with open(os.path.join(folder, "in.kicad_dru"), "w", encoding="utf-8") as handle:
            handle.write("(version 1)\n")
        return path

    # power
    pcb = prepare("T01", "power", strip_zones=True, strip_gnd_vias=True)
    spec = {"planes": {}, "stitch": {},
            "power": {"nets": {"VBUS": 3.0},
                      "branches": [{"net": "VBUS", "box": [3.5, 7.0, 4.6, 14.01], "amps": 1.5},
                                   {"net": "VBUS", "box": [6.8, 7.0, 9.5, 14.01], "amps": 1.5}],
                      "entries": {"J1.A9": 1.405, "J1.A4": 1.405}}}
    result = ops.run(spec, pcb, pcb.replace("in.", "out."))
    check = result["check"]
    expect(check["drc"]["errors"] == 0 and check["drc"]["unconnected"] == 0, f"power: DRC {check['drc']['errors']}/{check['drc']['unconnected']}")
    expect(not check["pours_pinched"], "power: pour không bị thắt")
    expect(sorted(n["w"] for n in result["power"]["nets"]) == [0.55, 0.55, 1.4], f"power: w = {[n['w'] for n in result['power']['nets']]}")
    expect(result["stitch"]["added"]["grid"] > 0 and result["stitch"]["added"]["fence"] > 0, f"power: via {result['stitch']['added']}")

    # pair
    pcb = prepare("T24", "pair")
    pair = {"p": "USB_DP", "n": "USB_DN", "from": ["J1.B6", "J1.A7"], "to": ["U1.5", "U1.6"],
            "path": [[7.35, 9.5], [7.35, 18.97], [6.6, 18.97]], "clear_box": [4.8, 7.6, 7.8, 20.0]}
    result = ops.run({"pairs": [pair], "match": [{"nets": ["USB_DP", "USB_DN"], "tolerance": 0.05}]}, pcb, pcb.replace("in.", "out."))
    expect(result["pairs"][0]["written"], "pair: cặp được ghi")
    expect(result["match"][0]["ok"], f"pair: lệch sau match {result['match'][0]['spread_mm']} mm")
    check = result["check"]
    expect(check["drc"]["errors"] == 0 and check["drc"]["unconnected"] == 0, f"pair: DRC {check['drc']['errors']}/{check['drc']['unconnected']}")

    # clash
    pcb = prepare("T24", "clash")
    bad = dict(pair, path=[[7.35, 9.5], [7.35, 15.5], [4.0, 15.5]], to=["U1.5", "U1.6"])
    result = ops.run({"pairs": [bad], "check": False}, pcb, pcb.replace("in.", "out."))
    expect(not result["pairs"][0]["written"] and result["pairs"][0].get("problems"), "clash: đường tâm cắt chân IC thì không ghi và có báo chỗ")

    # stitch
    pcb = prepare("T50", "stitch", strip_zones=True, strip_gnd_vias=True)
    result = ops.run({"planes": {}, "stitch": {"grid": 2.4, "fence_nets": ["RS485_A", "RS485_B"]}}, pcb, pcb.replace("in.", "out."))
    check = result["check"]
    expect(check["drc"]["errors"] == 0 and check["drc"]["unconnected"] == 0, f"stitch: DRC {check['drc']['errors']}/{check['drc']['unconnected']}")
    expect(result["stitch"]["added"]["grid"] > 50 and result["stitch"]["added"]["pad"] > 10, f"stitch: via {result['stitch']['added']}")

    # revert
    pcb = prepare("T50", "revert")
    before = {net: ops.Ctx(pcb, {}).net_length(net) for net in ("SD_CLK", "SD_CMD", "SD_D0")}
    result = ops.run({"match": [{"nets": ["SD_CLK", "SD_CMD", "SD_D0"], "tolerance": 0.5}], "check": False}, pcb, pcb.replace("in.", "out."))
    group = result["match"][0]
    expect(not group["ok"] and group.get("reverted"), "revert: nhóm không đạt được hoàn lại")
    expect(all(abs(group["after_mm"][net] - before[net]) < 1e-3 for net in before), "revert: chiều dài không đổi")
    print("thư mục thử:", work)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pure", action="store_true")
    args = parser.parse_args()
    pure()
    if not args.pure:
        board_tests()
    print(f"\n{len(FAILS)} lỗi" if FAILS else "\n0 lỗi")
    sys.stdout.flush()
    os._exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
