#!/usr/bin/env python3
"""Tự kiểm của pcbops.

    python tests/selftest.py --pure                 hình học thuần, không cần KiCad (vài giây)
    run.cmd-python tests/selftest.py --examples     4 ví dụ trong examples/ với kết quả mong đợi (~30 s)
    run.cmd-python tests/selftest.py --corpus       50 board trong tests/corpus/ (~5 phút), ghi tests/corpus_report.json
    (không tham số = cả ba)

"run.cmd-python" = Python của KiCad với PYTHONPATH trỏ vào thư mục kit; cách gọn nhất: tests\\run_selftest.cmd [tham số].

Tiêu chí corpus (mỗi board):
  stitch  bỏ zone và via GND, chạy planes + stitch            -> DRC 0 lỗi, 0 chưa nối
  power   bỏ zone, chạy planes + power (dòng cả net) + stitch -> DRC 0 lỗi, 0 chưa nối (pour bị thắt được BÁO, không tính trượt)
  match   board gốc, bù lệch từng cặp vi sai (dung sai 0.05)   -> DRC 0 lỗi; cặp đạt hoặc được hoàn lại nguyên vẹn
"""
import argparse
import json
import os
import shutil
import sys
import tempfile
import time

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KIT)
from pcbops import geom  # noqa: E402
from pcbops import checks  # noqa: E402

FAILS = []


def expect(condition, message):
    print(("ok   " if condition else "FAIL ") + message, flush=True)
    if not condition:
        FAILS.append(message)


# ---------------------------------------------------------------------------------------------------------------------------
def pure():
    for delta in (0.05, 0.3, 1.0, 2.5):
        built = geom.meander((0, 0), (12, 0), delta, 1.0, 0.75)
        expect(built is not None, f"meander thêm {delta} mm trên đoạn 12 mm")
        if built:
            points, _ = built
            expect(abs(geom.length(points) - 12 - delta) < 2e-3, f"  dài thêm đúng {delta} mm (được {geom.length(points) - 12:.4f})")
            expect(all(geom.is_45(a, b) for a, b in zip(points, points[1:])), "  mọi đoạn theo bội số 45°")
    diagonal = geom.meander((0, 0), (6, 6), 0.4, 0.8, 0.75, side=-1)
    expect(diagonal is not None and all(geom.is_45(a, b) for a, b in zip(diagonal[0], diagonal[0][1:])), "meander trên đoạn chéo giữ bội số 45°")
    expect(geom.meander((0, 0), (1.0, 0), 1.0, 1.0, 0.75) is None, "đoạn quá ngắn: meander trả None")
    expect(geom.chamfer_corners([(0, 0), (5, 0), (5, 5)], 0.75) == [(0, 0), (4.25, 0.0), (5.0, 0.75), (5, 5)], "vát góc 90° thành hai góc 45°")
    try:
        geom.chamfer_corners([(0, 0), (5, 0), (0, 1)], 0.5)
        expect(False, "đường tâm gập quá 90° phải báo lỗi")
    except ValueError:
        expect(True, "đường tâm gập quá 90° báo lỗi")
    try:
        geom.chamfer_corners([(0, 0), (5, 2)], 0.5)
        expect(False, "đoạn không theo bội số 45° phải báo lỗi")
    except ValueError:
        expect(True, "đoạn không theo bội số 45° báo lỗi")
    leg = geom.dogleg((0, 0), (3, 1))
    expect(leg[0] == (0, 0) and leg[-1] == (3, 1) and all(geom.is_45(a, b) for a, b in zip(leg, leg[1:])), "dogleg thẳng-chéo-thẳng")
    expect(geom.ipc_width(1.0) < geom.ipc_width(2.0) < geom.ipc_width(3.0), "IPC-2221: dòng lớn hơn thì rộng hơn")
    expect(abs(geom.ipc_width(3.0) - 1.37) < 0.1, f"IPC-2221 3 A ~ 1.37 mm (được {geom.ipc_width(3.0):.2f})")
    expect(geom.round_up(0.501) == 0.55 and geom.round_up(0.5) == 0.5, "làm tròn lên bước 0.05")
    suggestion = geom.suggest_pair(90, 0.2, 4.3)
    expect(abs(suggestion["zdiff"] - 90) < 3, f"gợi ý cặp 90 ohm trên điện môi 0.2 mm: {suggestion}")
    expect(abs(geom.zdiff_microstrip(0.25, 0.25, 1.5, 4.5) - 154) < 2, "Zdiff 0.25/0.25 trên 1.5 mm ~ 154 ohm")
    short = checks.pair_impedance({"width": 0.25, "gap": 0.25, "zdiff": 90, "rise_ns": 4}, {"height": 1.5, "er": 4.5}, [16.0, 16.0])
    expect(short.get("needs_control") is False and "note" in short and "warning" not in short, "USB FS 16 mm: không cần kiểm soát trở kháng")
    long = checks.pair_impedance({"width": 0.25, "gap": 0.25, "zdiff": 90, "rise_ns": 0.5}, {"height": 1.5, "er": 4.5}, [80.0, 80.0])
    expect(long.get("needs_control") is True and "warning" in long, "sườn 0.5 ns, 80 mm: cảnh báo lệch trở kháng kèm gợi ý")


# ---------------------------------------------------------------------------------------------------------------------------
def run_example(name):
    from pcbops import ops
    folder = os.path.join(KIT, "examples", name)
    spec = ops.load_spec(os.path.join(folder, "spec.json"))
    work = tempfile.mkdtemp(prefix=f"pcbops_{name}_")
    spec["out"] = os.path.join(work, "board.kicad_pcb")
    started = time.time()
    result = ops.run(spec, spec["pcb"], spec["out"])
    return result, time.time() - started


def examples():
    from pcbops import ops
    result, seconds = run_example("01_power_T01")
    check = result["check"]
    expect(check["drc"]["errors"] == 0 and check["drc"]["unconnected"] == 0 and not check["pours_pinched"], f"01: DRC 0/0, pour không thắt ({seconds:.0f} s)")
    expect(sorted(n["w"] for n in result["power"]["nets"]) == [0.55, 0.55, 1.4], "01: w trục 1.4, nhánh 0.55 / 0.55")
    expect(ops.problems_count(result) == 0, "01: không còn việc")
    result, seconds = run_example("02_pair_T24")
    expect(result["pairs"][0]["written"] and result["match"][0]["ok"], f"02: cặp được ghi, lệch {result['match'][0]['spread_mm']} mm ({seconds:.0f} s)")
    impedance = result["check"]["impedance"]["USB_DP/USB_DN"]
    expect(impedance["needs_control"] is False, "02: USB FS ngắn -> không cần kiểm soát trở kháng")
    expect(result["check"]["drc"]["errors"] == 0 and result["check"]["drc"]["unconnected"] == 0, "02: DRC 0/0")
    result, seconds = run_example("03_stitch_T50")
    expect(result["check"]["drc"]["errors"] == 0 and result["check"]["drc"]["unconnected"] == 0, f"03: DRC 0/0 ({seconds:.0f} s)")
    expect(result["stitch"]["added"]["grid"] > 50 and result["stitch"]["added"]["pad"] >= 20, f"03: via {result['stitch']['added']}")
    result, seconds = run_example("04_match_T50")
    first, second = result["match"]
    expect(not first["ok"] and first.get("reverted") and abs(first["after_mm"]["SD_D0"] - first["before_mm"]["SD_D0"]) < 1e-3,
           f"04: nhóm 3 net không đủ chỗ -> hoàn lại ({seconds:.0f} s)")
    expect(second["ok"], "04: nhóm 2 net đạt")
    expect(ops.problems_count(result) > 0, "04: mã thoát sẽ là 2 (còn việc)")
    # cặp vi sai cắt qua chân IC: không ghi
    spec = ops.load_spec(os.path.join(KIT, "examples", "02_pair_T24", "spec.json"))
    spec["pairs"][0]["path"] = [[7.35, 9.5], [7.35, 15.5], [4.0, 15.5]]
    spec.pop("stitch")
    out = os.path.join(tempfile.mkdtemp(prefix="pcbops_clash_"), "board.kicad_pcb")
    result = ops.run(spec, spec["pcb"], out)
    expect(not result["pairs"][0]["written"] and result["pairs"][0]["problems"], "clash: đường tâm cắt chân IC -> không ghi, có chỗ xung đột")
    expect(result["pairs"][0].get("restored", 0) > 0 and result["check"]["drc"]["unconnected"] == 0,
           f"clash: track cũ trong clear_box được hoàn lại ({result['pairs'][0].get('restored')}), board vẫn 0 chưa nối")
    expect(result.get("match_skipped") and not result.get("match"), "clash: match của cặp chưa ghi bị bỏ qua, không chạy trên board dở")
    # board 4 lớp: 90 ohm cần 0.34/0.34, đuôi tự hẹp lại qua hàng pad USB-C bước 0.5 mm
    spec = ops.load_spec(os.path.join(KIT, "examples", "02_pair_T24", "spec.json"))
    spec.pop("stitch")
    spec["stackup"] = {"height": 0.2, "er": 4.3}
    spec["pairs"][0].update({"width": 0.34, "gap": 0.34, "path": [[7.35, 9.8], [7.35, 18.97], [6.7, 18.97]], "rise_ns": 0.5})
    out = os.path.join(tempfile.mkdtemp(prefix="pcbops_z90_"), "board.kicad_pcb")
    result = ops.run(spec, spec["pcb"], out)
    pair = result["pairs"][0]
    impedance = result["check"]["impedance"]["USB_DP/USB_DN"]
    expect(pair["written"] and pair["tail_width"]["USB_DP"][0] == 0.3 and abs(impedance["deviation"]) <= 0.1 and result["match"][0]["ok"]
           and result["check"]["drc"]["errors"] == 0 and result["check"]["drc"]["unconnected"] == 0,
           f"z90: cặp 0.34/0.34 ghi được, đuôi hẹp {pair.get('tail_width')}, Zdiff {impedance['zdiff_est_ohm']} ohm, DRC 0/0")
    # spec sai: pad không tồn tại -> lỗi rõ ràng
    spec["pairs"][0]["from"] = ["J9.1", "J9.2"]
    try:
        ops.run(spec, spec["pcb"], out)
        expect(False, "spec sai pad phải báo lỗi")
    except SystemExit as error:
        expect("không có pad J9.1" in str(error.code), f"spec sai pad: {error.code}")


# ---------------------------------------------------------------------------------------------------------------------------
def corpus(only=None):
    import pcbnew
    from pcbops import ops
    root = os.path.join(KIT, "tests", "corpus")
    index = json.load(open(os.path.join(root, "corpus.json"), encoding="utf-8"))
    work = tempfile.mkdtemp(prefix="pcbops_corpus_")
    rows = []

    def prepare(name, tag, strip_zones, strip_gnd_vias):
        board = pcbnew.LoadBoard(os.path.join(root, name, "board.kicad_pcb"))
        if strip_zones:
            for zone in list(board.Zones()):
                if not zone.GetIsRuleArea():
                    board.Delete(zone)
        if strip_gnd_vias:
            for item in list(board.GetTracks()):
                if item.GetClass() == "PCB_VIA" and item.GetNetname() == "GND":
                    board.Delete(item)
        folder = os.path.join(work, name, tag)
        os.makedirs(folder)
        path = os.path.join(folder, "in.kicad_pcb")
        pcbnew.SaveBoard(path, board, True)
        shutil.copyfile(os.path.join(root, name, "board.kicad_pro"), os.path.join(folder, "in.kicad_pro"))
        with open(os.path.join(folder, "in.kicad_dru"), "w", encoding="utf-8") as handle:
            handle.write("(version 1)\n")
        return path

    for name, info in index.items():
        if only and info["topology"] not in only:
            continue
        row = {"board": name}
        try:
            started = time.time()
            pcb = prepare(name, "stitch", True, True)
            result = ops.run({"planes": info.get("planes", {}), "stitch": {"grid": 2.4, "fence_nets": [n for p in info["pairs"] for n in p]}}, pcb, pcb.replace("in.", "out."))
            drc = result["check"]["drc"]
            row["stitch"] = {"errors": drc["errors"], "unconnected": drc["unconnected"], "vias": result["stitch"]["added"],
                             "pads_without_via": len(result["stitch"]["gnd_pads_without_via"]), "s": round(time.time() - started, 1)}
            if drc["errors"]:
                row["stitch"]["first"] = drc["first_errors"][:2]
            expect(drc["errors"] == 0 and drc["unconnected"] == 0, f"{name} stitch: DRC {drc['errors']}/{drc['unconnected']}, via {result['stitch']['added']}")
            if info["currents"]:
                started = time.time()
                pcb = prepare(name, "power", True, False)
                result = ops.run({"planes": info.get("planes", {}), "power": {"nets": info["currents"]}, "stitch": {"grid": 2.4}}, pcb, pcb.replace("in.", "out."))
                drc = result["check"]["drc"]
                row["power"] = {"errors": drc["errors"], "unconnected": drc["unconnected"], "pinched": len(result["check"]["pours_pinched"]),
                                "w": {n["net"]: n["w"] for n in result["power"]["nets"]}, "s": round(time.time() - started, 1)}
                if drc["errors"]:
                    row["power"]["first"] = drc["first_errors"][:2]
                expect(drc["errors"] == 0 and drc["unconnected"] == 0,
                       f"{name} power: DRC {drc['errors']}/{drc['unconnected']}, pour thắt {len(result['check']['pours_pinched'])} (báo, không tính trượt)")
                pcb = prepare(name, "power_relocate", True, False)
                result = ops.run({"planes": info.get("planes", {}), "power": {"nets": info["currents"], "relocate_gnd_vias": True}, "stitch": {"grid": 2.4}},
                                 pcb, pcb.replace("in.", "out."))
                drc = result["check"]["drc"]
                row["power_relocate"] = {"errors": drc["errors"], "unconnected": drc["unconnected"], "pinched": len(result["check"]["pours_pinched"]),
                                         "vias_moved": len(result["power"]["gnd_vias_removed_from_w_gap"])}
                expect(drc["errors"] == 0 and drc["unconnected"] == 0,
                       f"{name} power+relocate: DRC {drc['errors']}/{drc['unconnected']}, pour thắt {len(result['check']['pours_pinched'])}, "
                       f"dời {len(result['power']['gnd_vias_removed_from_w_gap'])} via GND")
            if info.get("smps"):
                started = time.time()
                pcb = prepare(name, "smps", False, False)
                result = ops.run({"smps": info["smps"]}, pcb, pcb.replace("in.", "out."))
                drc = result["check"]["drc"]
                items = result["smps"]
                row["smps"] = {"errors": drc["errors"], "unconnected": drc["unconnected"], "ok": [item["ok"] for item in items],
                               "loop_mm2": [item["hot_loop"]["area_mm2"] for item in items], "s": round(time.time() - started, 1)}
                expect(drc["errors"] == 0 and all(item["ok"] for item in items),
                       f"{name} smps: DRC {drc['errors']}, " + "; ".join(p for item in items for p in item["problems"]))
            for p, n in info["pairs"]:
                started = time.time()
                pcb = prepare(name, f"match_{p}", False, False)
                measurer = ops.Ctx(pcb, {})
                before = {net: measurer.path_length(net)[0] for net in (p, n)}
                result = ops.run({"match": [{"nets": [p, n], "tolerance": 0.05}]}, pcb, pcb.replace("in.", "out."))
                group = result["match"][0]
                drc = result["check"]["drc"]
                intact = group["ok"] or all(abs(group["after_mm"][net] - before[net]) < 1e-3 for net in before)
                row.setdefault("match", []).append({"pair": [p, n], "before_spread": round(abs(before[p] - before[n]), 3),
                                                    "after_spread": group["spread_mm"], "ok": group["ok"], "reverted": bool(group.get("reverted")),
                                                    "errors": drc["errors"], "s": round(time.time() - started, 1)})
                expect(drc["errors"] == 0 and intact, f"{name} match {p}/{n}: lệch {abs(before[p] - before[n]):.3f} -> {group['spread_mm']} mm, "
                       f"{'đạt' if group['ok'] else 'hoàn lại'}, DRC {drc['errors']}")
        except Exception as error:                       # một board lỗi không dừng cả corpus
            row["exception"] = f"{type(error).__name__}: {error}"
            expect(False, f"{name}: ngoại lệ {row['exception']}")
        rows.append(row)
    report = os.path.join(KIT, "tests", "corpus_report.json")
    with open(report, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=1)
    print("báo cáo corpus:", report)


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pure", action="store_true")
    parser.add_argument("--examples", action="store_true")
    parser.add_argument("--corpus", action="store_true")
    parser.add_argument("--only", help="corpus: chỉ các bài này, ví dụ T01,T24")
    args = parser.parse_args()
    everything = not (args.pure or args.examples or args.corpus)
    if args.pure or everything:
        pure()
    if args.examples or everything:
        examples()
    if args.corpus or everything:
        corpus(set(args.only.split(",")) if args.only else None)
    print(f"\n{len(FAILS)} lỗi" if FAILS else "\n0 lỗi", flush=True)
    for message in FAILS:
        print("  -", message)
    sys.stdout.flush()
    os._exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
