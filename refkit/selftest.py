#!/usr/bin/env python3
"""Tự kiểm bộ công cụ refkit (Python thuần; chạy được trong CI không cần KiCad).

    python -m refkit.selftest

Phép thử đột biến: lấy một thiết kế tham chiếu đang PASS, làm hỏng có chủ ý từng kiểu một
(refkit/mutate.py) và kiểm rằng refkit/score.py bắt được ĐÚNG lỗi đó. Một bộ chấm chỉ biết
cho điểm cao thiết kế đúng mà không hạ được thiết kế sai thì chưa chứng minh được gì.
"""
import copy
import glob
import json
import os
import shutil
import sys
import tempfile

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as board_model, geometry, mutate, route_lang, score as scoring, sexpr

ROOT = scoring.ROOT
DESIGN = os.path.join(ROOT, "refdesigns", "T10_ldo_ap2112k")
CASES = [
    # (tên, kiểu đột biến, tham số, các check phải xuất hiện, trạng thái phải có)
    ("tụ vào dời xa 6 mm", "far_satellite", {"ref": "C1"}, {"P_SAT_GAP", "G_UNROUTED", "G_DRC_STALE"}, "FAIL"),
    ("tụ vào xoay 180°", "flipped_satellite", {"ref": "C1"}, {"P_SAT_ORIENT", "G_UNROUTED"}, "FAIL"),
    ("tụ ra đặt chồng lên IC", "overlap", {"ref": "C2", "onto": "U1"}, {"G_OVERLAP"}, "FAIL"),
    ("xoá track của +3V3", "drop_net_tracks", {"net": "+3V3"}, {"G_UNROUTED"}, "FAIL"),
    ("track +5V còn 0.12 mm", "thin_track", {"net": "+5V"}, {"G_WIDTH"}, "FAIL"),
    ("đổi net hai pad của C1", "swap_pad_nets", {"ref": "C1"}, {"G_NET"}, "FAIL"),
    ("xoá C2", "remove_part", {"ref": "C2"}, {"G_REF_MISSING"}, "FAIL"),
    ("xoá zone GND", "remove_zones", {}, {"R_GND_ZONE", "G_UNROUTED"}, "FAIL"),
    ("dời một điểm gập của +5V 0.18 mm", "skew_vertex", {"net": "+5V"}, {"R_OFF_ANGLE"}, "FAIL"),
]


def checks_of(report):
    return {item["check"] for item in report["gates"] + report["findings"]}


def main():
    failures = []

    def expect(name, condition, detail=""):
        print(f"  {'ok  ' if condition else 'FAIL'} {name} {detail}")
        if not condition:
            failures.append(name)

    print("route_lang")
    pads = {"R1.1": [(2.0, 5.0)], "U1.3": [(6.0, 8.0)], "J1.SH": [(0.0, 0.0), (9.0, 0.0)]}
    tracks, vias = route_lang.expand(["R1.1", "d:U1.3", "via", "s 1.0"], pads, "F.Cu", 0.25)
    expect("d: chéo trước rồi thẳng", tracks[0]["points"] == [(2.0, 5.0), (5.0, 8.0), (6.0, 8.0)], str(tracks[0]["points"]))
    expect("via đổi lớp", vias == [(6.0, 8.0)] and tracks[1]["layer"] == "B.Cu" and tracks[1]["points"][-1] == (6.0, 9.0))
    tracks, _ = route_lang.expand(["R1.1", "s:U1.3"], pads)
    expect("s: thẳng trước rồi chéo", tracks[0]["points"] == [(2.0, 5.0), (3.0, 5.0), (6.0, 8.0)], str(tracks[0]["points"]))
    tracks, _ = route_lang.expand(["R1.1", "x=U1.3", "w=0.5", "y=8.0"], pads)
    expect("x=/y= và đổi bề rộng", [t["width"] for t in tracks] == [0.25, 0.5] and tracks[1]["points"] == [(6.0, 5.0), (6.0, 8.0)])
    try:
        route_lang.expand(["J1.SH", "s 1"], pads)
        expect("pad trùng số phải ghi #n", False)
    except route_lang.RouteError:
        expect("pad trùng số phải ghi #n", True)
    expect("pad thứ hai cùng số", route_lang.expand(["J1.SH#2", "s 1"], pads)[0][0]["points"][0] == (9.0, 0.0))
    pads = {"U1.2": [(5.0, 5.6)], "C1.2": [(2.0, 5.0)], "C9.1": [(4.0, 5.0)]}
    boxes = {"U1.2": [(4.3, 5.3, 5.7, 5.9)], "C1.2": [(1.55, 4.525, 2.45, 5.475)], "C9.1": [(3.55, 4.525, 4.45, 5.475)]}
    tracks, _ = route_lang.expand(["U1.2", "z:C1.2"], pads, "F.Cu", 0.4, boxes=boxes)
    expect("z: thẳng - chéo - thẳng, đoạn chéo nằm giữa khe hai mép pad",
           tracks[0]["points"] == [(5.0, 5.6), (3.675, 5.6), (3.075, 5.0), (2.0, 5.0)], str(tracks[0]["points"]))
    for name, path, sizes in (("z: khe không đủ chỗ cho đoạn chéo -> lỗi", ["U1.2", "z:C9.1"], boxes), ("z: thiếu kích thước pad -> lỗi", ["U1.2", "z:C1.2"], None)):
        try:
            route_lang.expand(path, pads, "F.Cu", 0.4, boxes=sizes)
            expect(name, False)
        except route_lang.RouteError:
            expect(name, True)

    print("sexpr")
    board = os.path.join(DESIGN, "board.kicad_pcb")
    expect("ghi lại rồi đọc lại không đổi", sexpr.parse(sexpr.dump(sexpr.load(board))) == sexpr.load(board))

    print("geometry: kiểm hình học từng net")
    clean = geometry.audit(board_model.Board(board))
    expect("thiết kế tham chiếu T10 không có lỗi hình học chặn", geometry.blocking(clean) == 0, str(geometry.summary(clean)))
    work = tempfile.mkdtemp(prefix="refkit-selftest-")
    try:
        skewed = os.path.join(work, "skewed.kicad_pcb")
        mutate.mutate(board, skewed, "skew_vertex", net="+5V")
        found = geometry.audit(board_model.Board(skewed))
        expect("dời điểm gập 0.18 mm -> off_angle", len(found["off_angle"]) >= 1, str(geometry.summary(found)))
        tree = sexpr.load(board)
        segment = next(node for node in sexpr.children(tree, "segment") if mutate._net_name(node) == "+3V3")
        tree.append(copy.deepcopy(segment))
        doubled = os.path.join(work, "doubled.kicad_pcb")
        sexpr.save(tree, doubled)
        found = geometry.audit(board_model.Board(doubled))
        expect("vẽ đè một đoạn lên chính nó -> retrace", len(found["retrace"]) >= 1, str(geometry.summary(found)))
        stats = geometry.entry_stats(board_model.Board(board), clean)
        expect("T10: mọi chỗ track cắt mép pad đều vuông góc và đúng trục", stats["crossings"] > 0 and stats["clean_pct"] == 100.0, str(stats))
        for name, kind, how in (("vào pad bằng đoạn chéo 45° -> pad_entry diagonal", "diagonal_entry", "diagonal"),
                                ("dời đoạn vào pad sang ngang 0.15 mm -> pad_entry off_axis", "off_axis_entry", "off_axis"),
                                ("chỗ gập cách mép pad 0.05 mm -> pad_entry grazes", "bend_at_pad", "grazes")):
            broken = os.path.join(work, kind + ".kicad_pcb")
            mutate.mutate(board, broken, kind, net="+5V")
            found = geometry.audit(board_model.Board(broken))
            kinds = sorted({item["how"] for item in found["pad_entry"]})
            expect(name, how in kinds and not found["off_angle"] and not found["acute_bend"], f"{kinds} {geometry.summary(found)}")
        stats = geometry.entry_stats(board_model.Board(os.path.join(work, "diagonal_entry.kicad_pcb")))
        expect("đoạn chéo vào pad làm tỉ lệ vào pad đạt tụt dưới 100 %", stats["clean_pct"] < 100.0, str(stats))
        close = os.path.join(work, "via_at_pad.kicad_pcb")
        mutate.mutate(board, close, "via_at_pad", net="+5V")
        found = geometry.audit(board_model.Board(close))
        expect("via cách mép pad 0.04 mm -> via_on_pad", len(found["via_on_pad"]) == 1 and found["via_on_pad"][0]["gap_mm"] == 0.04, str(found["via_on_pad"]))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    dirty = [os.path.basename(folder) for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*")))
             if os.path.exists(os.path.join(folder, "board.kicad_pcb"))
             and geometry.blocking(geometry.audit(board_model.Board(os.path.join(folder, "board.kicad_pcb"))))]
    expect("mọi thiết kế tham chiếu sạch lỗi hình học chặn", not dirty, str(dirty))

    print("score: thiết kế tham chiếu")
    drc = os.path.join(DESIGN, "drc.json")
    report = scoring.score_file("T10", board, drc)
    expect("có DRC đúng file -> PASS", report["status"] == "PASS", report["status"])
    report = scoring.score_file("T10", board, None)
    expect("không có DRC -> ROUTED_UNVERIFIED", report["status"] == "ROUTED_UNVERIFIED", report["status"])
    report = scoring.score_file("T09", board, drc)
    expect("chấm nhầm topology -> FAIL", report["status"] == "FAIL" and "G_FOOTPRINT" in checks_of(report), report["status"])

    print("score: đột biến")
    work = tempfile.mkdtemp(prefix="refkit-selftest-")
    try:
        for name, kind, arguments, wanted, status in CASES:
            broken = os.path.join(work, kind + ".kicad_pcb")
            mutate.mutate(board, broken, kind, **arguments)
            for extension in (".json", ".meta.json"):
                shutil.copy(os.path.join(DESIGN, "drc" + extension), os.path.join(work, kind + "-drc" + extension))
            report = scoring.score_file("T10", broken, os.path.join(work, kind + "-drc.json"))
            found = checks_of(report)
            expect(name, wanted <= found and report["status"] == status and "G_DRC_STALE" in found,
                   f"-> {report['status']} total={report['score']['total']} {sorted(found)}")
        tree = sexpr.load(board)
        tree[:] = [node for node in tree if not (isinstance(node, list) and node and node[0] in ("segment", "via", "zone"))]
        placed = os.path.join(work, "placed.kicad_pcb")
        sexpr.save(tree, placed)
        report = scoring.score_file("T10", placed, None)
        expect("chỉ bố trí, chưa đi dây -> PLACED", report["status"] == "PLACED" and report["score"]["routing"] is None, report["status"])
    finally:
        shutil.rmtree(work, ignore_errors=True)

    print(json.dumps({"failed": failures}, ensure_ascii=False))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
