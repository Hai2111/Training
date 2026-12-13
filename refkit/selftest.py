#!/usr/bin/env python3
"""Tự kiểm bộ công cụ refkit (Python thuần; chạy được trong CI không cần KiCad).

    python -m refkit.selftest

Phép thử đột biến: lấy một thiết kế tham chiếu đang PASS, làm hỏng có chủ ý từng kiểu một
(refkit/mutate.py) và kiểm rằng refkit/score.py bắt được ĐÚNG lỗi đó. Một bộ chấm chỉ biết
cho điểm cao thiết kế đúng mà không hạ được thiết kế sai thì chưa chứng minh được gì.
"""
import collections
import copy
import glob
import json
import math
import os
import shutil
import sys
import tempfile
import types

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as board_model, diffpair, flow, gaps as pad_gaps, geometry, ground, mutate, pick as picker, plan as planning, room, route_lang, score as scoring, sexpr, stitch

ROOT = scoring.ROOT
DESIGN = os.path.join(ROOT, "refdesigns", "T10_ldo_ap2112k")
PAIRED = os.path.join(ROOT, "refdesigns", "T24_ch340c_usb_uart")
SQUEEZED = os.path.join(ROOT, "refdesigns", "T27_ch340c_esp32_autoprog")
SOCKET = os.path.join(ROOT, "refdesigns", "T43_microsd_spi")
GUARDED = os.path.join(ROOT, "refdesigns", "T02_usbc_sink_tvs")
SHIELDED = os.path.join(ROOT, "refdesigns", "T03_usbc_sink_tvs_esd_data")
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

    pads = {"C1.2": [(4.7, 4.1)], "U1.7": [(7.538, 7.075)], "SW1.2": [(1.0, 9.0), (7.3, 9.0)]}
    expect("via_at: via nằm ở điểm cuối của lời chỉ chỗ, không sinh track", route_lang.via_spot(["C1.2", "s 1.05"], pads) == (4.7, 5.15)
           and route_lang.via_spot(["U1.7", [6.2, 6.9]], pads) == (6.2, 6.9) and route_lang.via_spot(["SW1.2#2", "n 1.1"], pads) == (7.3, 7.9))
    for name, path in (("via_at không nhận 'via'", ["C1.2", "via", "s 1.0"]), ("via_at không nhận đổi bề rộng", ["C1.2", "s 0.5", "w=0.5", "s 0.5"])):
        try:
            route_lang.via_spot(path, pads)
            expect(name, False)
        except route_lang.RouteError:
            expect(name, True)

    print("route_lang: cặp vi sai viết bằng một đường tâm")
    pads = {"J1.A": [(5.0, 2.0)], "J1.B": [(5.5, 2.0)], "J1.C": [(5.75, 2.0)], "J1.D": [(5.0, 2.5)], "U1.5": [(13.0, 8.635)], "U1.6": [(13.0, 7.365)]}
    route = {"pair": ["P", "N"], "from": ["J1.A", "J1.B"], "path": ["y=6.0", "se 2.0", "x=12.0"],
             "tails": [["se 0.385", "U1.5"], ["ne 0.385", "U1.6"]], "width": 0.25, "gap": 0.25}
    (first, tracks_p, _), (second, tracks_n, _) = route_lang.expand_pair(route, pads)
    points_p, points_n = tracks_p[0]["points"], tracks_n[0]["points"]
    expect("hai track bắt đầu đúng ở hai pad, mỗi net một track liền", (first, second) == ("P", "N") and points_p[0] == (5.0, 2.0) and points_n[0] == (5.5, 2.0)
           and len(tracks_p) == len(tracks_n) == 1, f"{points_p} {points_n}")
    exact = all(round(abs(b[0] - a[0]), 4) == 0 or round(abs(b[1] - a[1]), 4) == 0 or round(abs(b[0] - a[0]) - abs(b[1] - a[1]), 4) == 0
                for points in (points_p, points_n) for a, b in zip(points, points[1:]))
    expect("mọi đoạn nằm đúng ngang, dọc hoặc chéo 45° sau khi làm tròn", exact, f"{points_p} {points_n}")
    expect("đoạn dọc và đoạn ngang của hai track cách nhau đúng bề rộng + khe",
           points_p[1][0] == 5.0 and points_n[1][0] == 5.5 and round(points_p[2][1] - points_n[2][1], 4) == 0.5, f"{points_p[:4]} {points_n[:4]}")
    outer = sum(math.dist(a, b) for a, b in zip(points_p[:4], points_p[1:4])) - sum(math.dist(a, b) for a, b in zip(points_n[:4], points_n[1:4]))
    expect("mỗi chỗ gập 45° làm track phía ngoài dài hơn track phía trong 2 x bước x tan(22.5°); ở đây hai chỗ gập cùng chiều",
           abs(outer - 2 * 2 * 0.5 * math.tan(math.radians(22.5))) < 2e-3, f"{outer:.4f} mm")
    expect("đuôi của từng net nối tiếp vào chính track đó và kết thúc ở pad", points_p[-1] == (13.0, 8.635) and points_n[-1] == (13.0, 7.365), f"{points_p[-3:]} {points_n[-3:]}")
    for name, change in (("hai điểm đầu không cách nhau bề rộng + khe -> lỗi", {"from": ["J1.A", "J1.C"]}),
                         ("hai điểm đầu không vuông góc với hướng đi đầu tiên -> lỗi", {"from": ["J1.A", "J1.D"]}),
                         ("đường tâm đặt via -> lỗi", {"path": ["y=6.0", "via", "y=8.0"]})):
        try:
            route_lang.expand_pair({**route, **change}, pads)
            expect(name, False)
        except route_lang.RouteError:
            expect(name, True)

    print("diffpair: phép đo cặp vi sai của DRC KiCad viết lại bằng Python")
    expect("KiCad nhận cặp theo hậu tố tên net", diffpair.complement("USB_DP") == ("USB_DN", 1) and diffpair.complement("/D-") == ("/D+", -1)
           and diffpair.complement("TX_P2") == ("TX_N2", 1) and diffpair.complement("RS485_A") is None)
    paired = os.path.join(PAIRED, "board.kicad_pcb")
    measured = diffpair.coupling(board_model.Board(paired), "USB_DP", "USB_DN")
    expect("T24: hơn nửa chiều dài cặp USB đi cặp ở khe 0.25 mm", measured["gap_mm"] == 0.25 and measured["tight_pct"] > 50, f"{measured['tight_mm']} / {measured['total_mm']} mm, khe {measured['gap_mm']}")
    with open(os.path.join(PAIRED, "pairs.json"), encoding="utf-8") as handle:
        saved = json.load(handle)
    said = saved["pairs"][0]["kicad"]
    expect("T24: chiều dài không ghép cặp bằng con số DRC của KiCad ghi trong pairs.json", not diffpair.verify(paired, saved) and abs(said["uncoupled_mm"] - measured["uncoupled_mm"]) <= 0.002,
           f"KiCad {said['uncoupled_mm']} mm, Python {measured['uncoupled_mm']} mm")
    work = tempfile.mkdtemp(prefix="refkit-selftest-")
    try:
        tree = sexpr.load(paired)
        longest = max((node for node in sexpr.children(tree, "segment") if mutate._net_name(node) == "USB_DN"),
                      key=lambda node: math.dist(sexpr.numbers(node, "start"), sexpr.numbers(node, "end")))
        for end in ("start", "end"):
            sexpr.child(longest, end)[1] = f"{float(sexpr.child(longest, end)[1]) + 0.3:g}"
        apart = os.path.join(work, "apart.kicad_pcb")
        sexpr.save(tree, apart)
        split = diffpair.coupling(board_model.Board(apart), "USB_DP", "USB_DN")
        gaps = sorted({round(section["gap_mm"], 3) for section in split["sections"]})
        expect("dời track USB_DN ra xa 0.3 mm -> hết đi cặp; pad của connector chen giữa hai đầu track nên KiCad cũng không tính là song song",
               split["tight_mm"] == 0 and 0.55 not in gaps, f"đi cặp {split['tight_mm']} mm; khe {gaps}")
        top = min(("start", "end"), key=lambda end: float(sexpr.child(longest, end)[2]))
        sexpr.child(longest, top)[2] = "9"
        sexpr.save(tree, apart)
        split = diffpair.coupling(board_model.Board(apart), "USB_DP", "USB_DN")
        expect("cho track đó bắt đầu bên dưới hàng pad -> thành đoạn song song khe 0.55 mm, vẫn không phải đi cặp",
               split["tight_mm"] == 0 and any(abs(section["gap_mm"] - 0.55) < 1e-3 and section["len_mm"] > 8 for section in split["sections"]),
               f"đi cặp {split['tight_mm']} mm; khe {sorted({round(section['gap_mm'], 3) for section in split['sections']})}")
    finally:
        shutil.rmtree(work, ignore_errors=True)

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
        # --- bụng linh kiện: track không được đi giữa các pad của một linh kiện
        loaded = board_model.Board(board)
        shape = geometry.belly([pad for pad in loaded.footprints["C2"].pads if not pad.through])
        spans = (round(max(x for x, _ in shape) - min(x for x, _ in shape), 3), round(max(y for _, y in shape) - min(y for _, y in shape), 3))
        expect("bụng của tụ 0603 đứng dọc: hình chữ nhật trùm hai pad và khe giữa chúng", len(shape) == 4 and spans == (0.95, 2.45), str(spans))
        expect("bụng của SOT-23-5: tứ giác có đỉnh ở tâm bốn pad góc", len(geometry.belly(loaded.footprints["U1"].pads)) == 4)
        expect("T10: đường nối EN với VIN dưới thân LDO chỉ là mục để xem (cầu nối hai pad cùng net), không phải lỗi chặn",
               not clean["under_body"] and [item["how"] for item in clean["under_own"]] == ["bridge"], str(clean["under_own"]))
        under = os.path.join(work, "under.kicad_pcb")
        mutate.mutate(board, under, "track_under_part", ref="C2", net="+5V")
        found = geometry.audit(board_model.Board(under))
        hit = [item for item in found["under_body"] if item["ref"] == "C2"]
        expect("track +5V chui giữa hai pad của tụ ra -> under_body (khác net)", len(hit) == 1 and hit[0]["why"] == "foreign" and hit[0]["net"] == "+5V" and geometry.blocking(found) >= 1, str(found["under_body"]))
        stats = geometry.belly_stats(board_model.Board(under), found)
        expect("thống kê bụng: 1 trong 2 linh kiện hai pad bị track khác net đi qua", (stats["two_pad_parts"], stats["two_pad_crossed"], stats["foreign_tracks"]) == (2, 1, 1), str(stats))
        mutate.mutate(board, under, "track_under_part", ref="C2", net="+5V", layer="B.Cu")
        found = geometry.audit(board_model.Board(under))
        expect("cùng track đó ở lớp B.Cu (linh kiện ở F.Cu) -> không tính", not found["under_body"], str(found["under_body"]))
        mutate.mutate(board, under, "track_under_part", ref="C2", net="+3V3")
        found = geometry.audit(board_model.Board(under))
        hit = [item for item in found["under_body"] if item["ref"] == "C2"]
        expect("track của chính net +3V3 chui giữa hai pad mà không nối hai pad -> under_body (cùng net, không phải cầu nối)", len(hit) == 1 and hit[0]["why"] == "own", str(found["under_body"]))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    dirty = [os.path.basename(folder) for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*")))
             if os.path.exists(os.path.join(folder, "board.kicad_pcb"))
             and geometry.blocking(geometry.audit(board_model.Board(os.path.join(folder, "board.kicad_pcb"))))]
    expect("mọi thiết kế tham chiếu sạch lỗi hình học chặn", not dirty, str(dirty))

    print("ground: pad GND không đi dây, via cạnh pad + zone")
    house = scoring.load_limits()["ground_house"]
    expect("khe hở zone của trình biên dịch plan bằng khe hở ghi trong limits.json", planning.ZONE_CLEARANCE == house["zone_clearance_mm"] and ground.house_limit() == house["tie_max_mm"],
           f"{planning.ZONE_CLEARANCE} / {house['zone_clearance_mm']}")
    expect("hệ số khe đồng đổ / bề rộng track của trình biên dịch plan bằng hệ số ghi trong limits.json",
           planning.POUR_GAP_OVER_TRACK_WIDTH == house["pour_gap_over_track_width"] and ground.pour_rule() == (house["zone_clearance_mm"], house["pour_gap_over_track_width"]),
           f"{planning.POUR_GAP_OVER_TRACK_WIDTH} / {house['pour_gap_over_track_width']}")
    rules = planning.pour_rules([0.2, 0.25, 0.4, 0.4, 0.8])
    expect("pour_rules: mỗi bề rộng lớn hơn khe hở gốc của zone một luật, các khoảng bề rộng không chồng nhau; track 0.2 và 0.25 mm không có luật",
           rules.count("(rule ") == 2 and "B.Width >= 0.4mm && B.Width < 0.8mm\")" in rules and "(constraint clearance (min 0.4mm))" in rules
           and "B.Width >= 0.8mm\")" in rules and "(constraint clearance (min 0.8mm))" in rules and "0.25mm" not in rules and "0.2mm" not in rules, rules)
    tied = ground.survey(board_model.Board(board))
    brief = ground.summary(tied)
    with open(os.path.join(DESIGN, "board.kicad_dru"), encoding="utf-8") as handle:
        expect("T10: board.kicad_dru đúng là luật sinh từ các bề rộng track của chính board", handle.read() == planning.pour_rules(segment["w"] for segment in board_model.Board(board).segments))
    wide = [item for item in tied["pour"] if item["w"] > house["zone_clearance_mm"] + 1e-9 and item["gap_mm"] is not None]
    expect("T10: KiCad đã fill theo board.kicad_dru: đồng đổ cách mỗi track rộng hơn 0.25 mm đúng bằng bề rộng track, và phủ kín mọi via GND",
           wide and all(item["gap_mm"] >= item["w"] - 0.005 for item in wide) and min(item["gap_mm"] - item["w"] for item in wide) < 0.02
           and brief["pour_gap"]["short"] == 0 and brief["uncovered_vias"] == 0 and tied["via_cover"],
           str(brief["pour_gap"]))
    expect("T10: không có đoạn track GND nào, mọi pad GND dán chỉ nối bằng vùng đổ đồng", brief["track_segments"] == 0 and brief["smd_pads"] == brief["on_zone"] == brief["pour_only"] > 0, str(brief))
    expect("T10: mỗi pad có via hoặc chân xuyên lỗ GND trong tầm nhìn, không xa hơn ngưỡng của bộ tham chiếu", not ground.house_problems(tied) and brief["tie_mm"]["max"] <= house["tie_max_mm"],
           f"xa nhất {brief['tie_mm']['max']} mm, ngưỡng {house['tie_max_mm']} mm")
    expect("T10: mỗi pad ghi đoạn thẳng từ mép pad tới đúng via được tính", all(pad.get("line") and "via ({:.3f}, {:.3f})".format(*pad["line"][1]) == pad["tie"] for pad in tied["pads"]),
           str([(pad["pad"], pad.get("line"), pad["tie"]) for pad in tied["pads"]]))
    try:
        import PIL  # noqa: F401  (chỉ ảnh soi mới cần Pillow)
        shot, zoom = ground.render(board_model.Board(board), tied, scale=40), 40
        seen = lambda x, y, name: all(abs(got - want) <= 12 for got, want in zip(shot.getpixel((int((x + 1.0) * zoom), int((y + 1.0) * zoom))), ground.RENDER_COLOURS[name]))
        expect("ảnh soi nối đất của T10: pad GND của tụ lục sáng, vùng đổ đồng THẬT lục sẫm, khe hở 0.25 mm quanh chân +5V là màu nền",
               seen(4.7, 4.1, "ground_pad") and seen(9.0, 6.0, "pour") and seen(0.92, 2.55, "background"),
               str([shot.getpixel((int((x + 1.0) * zoom), int((y + 1.0) * zoom))) for x, y in ((4.7, 4.1), (9.0, 6.0), (0.92, 2.55))]))
    except ImportError:
        print("  bỏ qua ảnh soi nối đất (refkit.ground --png): chưa cài Pillow")
    work = tempfile.mkdtemp(prefix="refkit-selftest-")
    try:
        bare = os.path.join(work, "bare.kicad_pcb")
        mutate.mutate(board, bare, "drop_ground_via", ref="U1")
        problems = ground.house_problems(ground.survey(board_model.Board(bare)))
        report = scoring.score_file("T10", bare, None)
        expect("xoá via cạnh chân GND của LDO -> vi phạm quy ước (via gần nhất xa hơn ngưỡng); bộ chấm chưa trừ điểm vì còn dưới 2 mm",
               len(problems) == 1 and problems[0].startswith("U1.2:") and "R_GND_TIE" not in checks_of(report), str(problems))
        bare_board = board_model.Board(bare)
        pin = ground.find_pad(bare_board, "U1.2")                                 # chân GND của LDO; via của nó vừa bị xoá nên hai chỗ dưới đây đều trống
        on_axis, shifted = (pin.at[0] - 1.2, pin.at[1]), (pin.at[0] - 1.18, pin.at[1] + 0.2)
        refused, allowed = ground.via_room(bare_board, on_axis, "GND"), ground.via_room(bare_board, shifted, "GND")
        expect("via_room biết dải lùi của đồng đổ: via đúng trục pad chân GND (mép cách track VIN 0.5 mm đúng 0.4 mm) bị từ chối, lệch 0.2 mm thì được; không xét đồng đổ thì chỗ đúng trục cũng đủ khe hở",
               refused[0] < 0 and "dải lùi 0.5 mm" in refused[1] and allowed[0] > 0 and ground.via_room(bare_board, on_axis, "GND", pour=False)[0] > 0,
               f"{round(refused[0], 3)} ({refused[1]}) / {round(allowed[0], 3)} ({allowed[1]})")
        good, further, dropped = scoring.load_limits()["ground_tie_mm"]["good"], bare, 0
        while dropped < 6:                                                        # từ khi có via khâu, quanh chân này còn vài via nữa: xoá dần từ gần tới xa
            mutate.mutate(further, bare + f".{dropped + 2}", "drop_ground_via", ref="U1")
            further, dropped = bare + f".{dropped + 2}", dropped + 1
            report = scoring.score_file("T10", further, None)
            if report["metrics"]["ground"]["tie_mm"]["max"] > good:
                break
        expect("xoá tiếp các via gần nhất còn lại cho tới khi chân GND của LDO xa mọi via hơn ngưỡng của bộ chấm -> R_GND_TIE",
               "R_GND_TIE" in checks_of(report) and report["metrics"]["ground"]["tie_mm"]["max"] > good, f"sau khi xoá thêm {dropped} via: {report['metrics']['ground']['tie_mm']}")
        wired = os.path.join(work, "wired.kicad_pcb")
        mutate.mutate(board, wired, "ground_track", ref="C1")
        tied = ground.survey(board_model.Board(wired))
        problems = ground.house_problems(tied)
        report = scoring.score_file("T10", wired, None)
        expect("đi dây cho pad GND của tụ -> vi phạm quy ước của bộ tham chiếu, nhưng bộ chấm không trừ điểm board vì có track GND",
               ground.summary(tied)["traced_pads"] == 1 and any("track GND" in text for text in problems) and not any(item["check"].startswith("R_GND") for item in report["findings"]), str(problems))
        fat = os.path.join(work, "fat.kicad_pcb")
        mutate.mutate(board, fat, "widen_track", net="+3V3", width=0.8)
        tied = ground.survey(board_model.Board(fat))
        problems = ground.pour_problems(tied["pour"])
        expect("nới track +3V3 từ 0.5 ra 0.8 mm mà không fill lại -> đồng đổ đứng gần hơn bề rộng track (0.35 mm < 0.8 mm), vi phạm quy ước",
               problems and all(text.startswith("track +3V3 rộng 0.8 mm") for text in problems) and set(problems) <= set(ground.house_problems(tied))
               and ground.summary(tied)["pour_gap"]["by_width"]["0.8"][1] == 0.35, str(problems[:2]))
        near = os.path.join(work, "near.kicad_pcb")
        mutate.mutate(board, near, "ground_via_beside_track", ref="U1")
        tied = ground.survey(board_model.Board(near))
        problems = ground.via_cover_problems(tied["via_cover"])
        expect("dời via GND của LDO tới sát track +5V (khe 0.2 mm, DRC vẫn cho) -> via đứng trong dải đồng đổ đã lùi khỏi track, vi phạm quy ước",
               len(problems) == 1 and problems[0].startswith("via GND") and "F.Cu" in problems[0] and problems[0] in ground.house_problems(tied), str(problems))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    horseshoe = [(0.0, 0.0), (5.0, 0.0), (5.0, 5.0), (4.0, 5.0), (4.0, 1.0), (1.0, 1.0), (1.0, 5.0), (0.0, 5.0)]
    islands = ground.Islands(types.SimpleNamespace(zones=[{"net": "GND", "keepout": False, "layers": ["F.Cu"], "outline": horseshoe, "fills": [("F.Cu", horseshoe)],
                                                           "connect": "yes", "thermal_gap": 0.5}]), "GND")
    expect("tầm nhìn trên đồng: hai nhánh của một đảo chữ U cùng đảo nhưng không nhìn thẳng thấy nhau", islands.of_points("F.Cu", [(0.5, 4.0)]) == islands.of_points("F.Cu", [(4.5, 4.0)]) == {0}
           and not islands.clear("F.Cu", 0, (0.5, 4.0), (4.5, 4.0)) and islands.clear("F.Cu", 0, (0.5, 4.0), (0.5, 0.5)))
    socket = board_model.Board(os.path.join(SOCKET, "board.kicad_pcb"))
    expect("đọc được vùng cấm đồng vẽ sẵn trong footprint khe thẻ microSD", len(socket.keepouts) == 5 and {area["owner"] for area in socket.keepouts} == {"J2"}
           and all("vias" in area["deny"] for area in socket.keepouts), str([(area["owner"], area["deny"]) for area in socket.keepouts][:1]))
    slot_x, slot_y = socket.footprints["J2"].at                                # mọi toạ độ dưới đây tính từ gốc footprint khe thẻ: thiết kế dời khe thẻ thì phép thử vẫn đúng
    strip = next(area["outline"] for area in socket.keepouts
                 if any(abs(x - (slot_x - 5.425)) < 1e-6 for x, _ in area["outline"]) and any(abs(y - (slot_y + 6.175)) < 1e-6 for _, y in area["outline"]))
    inside = (sum(x for x, _ in strip) / len(strip), sum(y for _, y in strip) / len(strip))
    margin, blocker = ground.via_room(socket, inside, "GND")
    expect("via đặt trong vùng cấm của footprint -> không được", margin < 0 and "vùng cấm via của J2" in blocker, f"dư {margin:.3f} mm so với {blocker}")
    try:
        ground.find_pad(socket, "J2.SH")
        expect("pad trùng số phải ghi #k", False)
    except KeyError:
        expect("pad trùng số phải ghi #k", True)
    shell = ground.find_pad(socket, "J2.SH#3")
    expect("J2.SH#3 là pad vỏ ở đầu E của hàng pad", (round(shell.at[0] - slot_x, 3), round(shell.at[1] - slot_y, 3)) == (4.325, -7.725), str(shell.at))
    east = [item for item in ground.spots(socket, "J2.10") if item["move"].startswith("e ")]
    expect("spots: phía đông pad 10 của khe thẻ bị vùng cấm của footprint chặn", east and all(item["blocked_by"] and "vùng cấm" in item["blocked_by"] for item in east),
           str([(item["move"], item["blocked_by"]) for item in east]))
    offenders = []
    for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*"))):
        if os.path.exists(os.path.join(folder, "board.kicad_pcb")):
            offenders += [f"{os.path.basename(folder)[:3]} {text}" for text in ground.house_problems(ground.survey(board_model.Board(os.path.join(folder, "board.kicad_pcb"))))]
    expect("mọi thiết kế tham chiếu đạt quy ước nối đất (kể cả khe đồng đổ = bề rộng track và đồng đổ phủ kín via GND)", not offenders, str(offenders[:6]))
    unruled = []
    for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*"))):
        rules_file, pcb = os.path.join(folder, "board.kicad_dru"), os.path.join(folder, "board.kicad_pcb")
        if os.path.exists(pcb) and (not os.path.exists(rules_file)
                                    or open(rules_file, encoding="utf-8").read() != planning.pour_rules(segment["w"] for segment in board_model.Board(pcb).segments)):
            unruled.append(os.path.basename(folder)[:3])
    expect("mọi thiết kế tham chiếu kèm board.kicad_dru khớp các bề rộng track của board", not unruled, str(unruled))
    split, single = [], 0
    for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*"))):
        if not os.path.exists(os.path.join(folder, "board.kicad_pcb")):
            continue
        found = ground.islands_report(board_model.Board(os.path.join(folder, "board.kicad_pcb")))
        back = [item for item in found if item["layer"] == "B.Cu"]
        if len(back) != 1:
            split.append(f"{os.path.basename(folder)[:3]} B.Cu {len(back)} đảo")
        split += [f"{os.path.basename(folder)[:3]} đảo {item['layer']} có pad {item['pads']} mà không có via" for item in found if item["pads"] and item["ties"] == 0]
        single += sum(1 for item in found if item["pads"] and item["ties"] == 1)
    expect("mọi thiết kế tham chiếu: mặt GND B.Cu liền một khối, đảo đồng nào có pad cũng có via hoặc chân xuyên lỗ", not split, str(split[:6]))
    print(f"  ghi nhận: {single} đảo đồng F.Cu có pad chỉ treo trên một via (python -m refkit.ground board --islands)")

    print("flow: thứ tự dòng nguồn - nguồn cấp -> (TVS) -> pad tụ -> pad tải")
    components, topologies = scoring.load_dataset()
    flow_house = scoring.load_limits()["supply_flow_house"]
    expect("phạm vi của phép kiểm thứ tự dòng nguồn (lớp net) bằng phạm vi ghi trong limits.json, và quy ước không cho phép đường đi tắt nào",
           tuple(flow_house["net_classes"]) == flow.NET_CLASSES and flow_house["bypass_paths"] == 0, f"{flow.NET_CLASSES} / {flow_house['net_classes']}")
    role = flow.roles(topologies["T10"], components)
    expect("T10: +5V có nguồn là chân header, tải là VIN và EN, tụ vào phục vụ chân VIN; +3V3 có nguồn là chân VOUT của LDO",
           role["+5V"]["sources"] == ["J1.1"] and role["+5V"]["loads"] == ["U1.VIN", "U1.EN"] and role["+5V"]["caps"]["C1"]["serves"] == ["U1.VIN"]
           and role["+3V3"]["sources"] == ["U1.VOUT"] and not role["+3V3"]["loads"], str(role))
    role = flow.roles(topologies["T03"], components)["VBUS"]
    expect("T03: TVS và chân nguồn của IC ESD là linh kiện bảo vệ (không phải tải), nguồn là chân VBUS của connector",
           {ref: guard["kind"] for ref, guard in role["guards"].items()} == {"D1": "tvs", "U1": "esd"} and role["sources"] == ["J1.VBUS"] and not role["loads"], str(role))
    role = flow.roles(topologies["T06"], components)
    expect("T06: anode của Schottky nối tiếp là tải của VBUS, hai cathode là nguồn của +5V",
           role["VBUS"]["loads"] == ["D1.A"] and role["+5V"]["sources"] == ["D1.K", "D2.K"] and role["+5V"]["why"] == "đầu ra của phần tử nối tiếp", str(role))
    found = flow.check(board_model.Board(board), topologies["T10"], components)
    first = found[0]["serves"][0] if found and found[0]["serves"] else {}
    expect("T10: bỏ pad tụ vào khỏi đồng của +5V thì chân VIN mất nguồn (không có đường đi tắt), và pad tụ nằm ngay trên đường (nhánh 0 mm)",
           not flow.problems(found) and [item["ok"] for item in found] == [True, True] and found[0]["part"] == "C1" and first.get("load") == "U1.1"
           and first.get("bypass_mm") is None and first.get("stub_mm") == 0.0, str(found[:1]))
    guarded = board_model.Board(os.path.join(GUARDED, "board.kicad_pcb"))
    found = flow.check(guarded, topologies["T02"], components)
    expect("T02: TVS đứng nối tiếp: mọi đường từ cả hai pad VBUS tới pad tụ bulk đều qua pad cathode của TVS",
           not flow.problems(found) and {item["part"]: item["ok"] for item in found} == {"C1": True, "D1": True}
           and [(load["load"], load["bypass_mm"], load["stub_mm"]) for item in found if item["part"] == "D1" for load in item["serves"]] == [("C1.1", None, 0.0)], str(found))
    shielded = board_model.Board(os.path.join(SHIELDED, "board.kicad_pcb"))
    found = flow.check(shielded, topologies["T03"], components)
    graph = flow.NetGraph(shielded, "VBUS")
    by_name = {pad.name: pad for pad in graph.pads}
    plugs = [graph.pad_node(pad) for pad in graph.pads if pad.name.startswith("J1.")]
    behind = lambda name: not any(node in graph.reach(graph.pad_node(by_name[name]), avoid=by_name["D1.1"]) for node in plugs)
    expect("T03: chân nguồn của IC ESD rẽ ra trước TVS (bỏ pad TVS nó vẫn tới được pad VBUS), còn pad tụ bulk đứng sau TVS (bỏ pad TVS thì mất nguồn)",
           not flow.problems(found) and next(item for item in found if item["kind"] == "esd")["behind"] == [] and not behind("U1.5") and behind("C1.1"), str(found))
    try:
        import PIL  # noqa: F401  (chỉ ảnh soi mới cần Pillow)
        shot, zoom = flow.render(guarded, topologies["T02"], components, scale=40, labels=False), 40
        seen = lambda x, y, name: all(abs(got - want) <= 12 for got, want in zip(shot.getpixel((int((x + 1.0) * zoom), int((y + 1.0) * zoom))), flow.RENDER_COLOURS[name]))
        expect("ảnh soi thứ tự dòng nguồn của T02: pad VBUS vàng, pad cathode TVS tím, pad 1 của tụ bulk lục, track VBUS giữa chúng cam",
               seen(4.05, 7.7, "source") and seen(4.05, 9.4, "guard") and seen(3.55, 11.35, "cap") and seen(4.05, 8.75, "supply"),
               str([shot.getpixel((int((x + 1.0) * zoom), int((y + 1.0) * zoom))) for x, y in ((4.05, 7.7), (4.05, 9.4), (3.55, 11.35), (4.05, 8.75))]))
    except ImportError:
        print("  bỏ qua ảnh soi thứ tự dòng nguồn (refkit.flow --png): chưa cài Pillow")
    work = tempfile.mkdtemp(prefix="refkit-selftest-")
    try:
        shortcut = os.path.join(work, "bypass.kicad_pcb")
        mutate.mutate(board, shortcut, "bypass_track", ref="J1.1", onto="U1.3", net="+5V")
        found = flow.check(board_model.Board(shortcut), topologies["T10"], components)
        wrong = flow.problems(found)
        expect("thêm một track đi tắt từ chân header tới chân EN (EN nối VIN dưới thân IC) -> flow báo đúng tụ vào: còn một đường tới VIN không qua pad tụ",
               len(wrong) == 1 and wrong[0].startswith("C1 (+5V): J1.1 tới U1.1 có đường") and "không qua pad tụ" in wrong[0] and flow.summary(found)["unordered"] == ["C1"], str(wrong))
        report = scoring.score_file("T10", shortcut, None)
        expect("... và score.py ghi chỗ sai đó vào metrics.supply_flow mà không trừ điểm (quy ước của bộ tham chiếu, không phải luật chấm)",
               report["metrics"]["supply_flow"]["problems"] == wrong and report["metrics"]["supply_flow"]["unordered"] == ["C1"]
               and not any("SUPPLY" in item["check"] or "FLOW" in item["check"] for item in report["findings"] + report["gates"]), str(report["metrics"]["supply_flow"]))
        mutate.mutate(os.path.join(GUARDED, "board.kicad_pcb"), shortcut, "bypass_track", ref="J1.A4", onto="C1.1", net="VBUS")
        found = flow.check(board_model.Board(shortcut), topologies["T02"], components)
        wrong = flow.problems(found)
        expect("T02 thêm một track từ pad VBUS phải thẳng tới pad tụ bulk -> flow báo TVS: dòng của pad đó tới tụ mà không qua pad TVS",
               len(wrong) == 1 and wrong[0].startswith("D1 (VBUS): J1.VBUS tới C1.1 có đường") and "không qua pad TVS" in wrong[0], str(wrong))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    offenders, counted = [], {}
    for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*"))):
        if not os.path.exists(os.path.join(folder, "board.kicad_pcb")):
            continue
        found = flow.check(board_model.Board(os.path.join(folder, "board.kicad_pcb")), topologies[os.path.basename(folder)[:3]], components)
        offenders += [f"{os.path.basename(folder)[:3]} {text}" for text in flow.problems(found)]
        for item in found:
            counted[item["kind"]] = counted.get(item["kind"], 0) + 1
    expect("mọi thiết kế tham chiếu: tụ, TVS và chân nguồn IC ESD trên net nguồn đều đứng đúng thứ tự nguồn cấp -> (TVS) -> pad tụ -> pad tải", not offenders and counted.get("cap", 0) > 0, str(offenders[:6]))
    print(f"  ghi nhận: đã xét {counted.get('cap', 0)} tụ, {counted.get('tvs', 0)} TVS, {counted.get('esd', 0)} chân nguồn IC ESD trên net nguồn (python -m refkit.flow --topo Txx --pcb board)")

    print("room: còn chỗ thì giãn ra - track không đứng sát đồng khác net khi phía bên kia còn trống")
    room_house = scoring.load_limits()["room_house"]
    expect("thông số của phép đo chỗ trống lấy từ limits.json (room_house): khe 0.5 mm, lệch tâm 0.1 mm, vùng thoát 1.5 mm, tầm 2.0 mm, dải sát mép 0.25 mm, đoạn tối thiểu 0.5 mm, "
           "via coi là của một pad khi cách pad không quá 1.0 mm",
           {key: value for key, value in room.house().items() if key != "evidence"}
           == {"gap_mm": 0.5, "centre_tolerance_mm": 0.1, "escape_mm": 1.5, "reach_mm": 2.0, "edge_keep_mm": 0.25, "min_run_mm": 0.5, "pad_via_mm": 1.0} and room_house == room.house(),
           str(room_house)[:160])

    def lanes(*rows, outline=(0.0, 0.0, 30.0, 30.0)):
        """Board giả: mỗi hàng (tên net, tung độ) là một track ngang 0.25 mm dài 10 mm; không pad, không via."""
        segments = [{"a": (10.0, y), "b": (20.0, y), "w": 0.25, "layer": "F.Cu", "net": net, "kind": "segment"} for net, y in rows]
        return types.SimpleNamespace(segments=segments, vias=[], outline=outline, pads=lambda: [])

    found = room.survey(lanes(("A", 10.0), ("B", 10.5)), {}, room_house)
    expect("hai track song song cách nhau 0.25 mm giữa vùng trống: cả hai bị ép suốt 10 mm, mỗi track một đoạn, sát track kia",
           found["squeezed_mm"] == 20.0 and [(run["net"], run["beside"], run["gap_mm"], run["mm"]) for run in found["runs"]] == [("A", "track B", 0.25, 10.0), ("B", "track A", 0.25, 10.0)],
           str(room.summary(found)))
    found = room.survey(lanes(("USB_DP", 10.0), ("USB_DN", 10.5)), {"USB_DP": "USB_DN", "USB_DN": "USB_DP"}, room_house)
    share = room.pair_share(found)
    expect("cũng hai track đó nhưng là một cặp vi sai: tính như MỘT dây, không bị ép; 20 mm track đang đi cặp, 0 mm có đồng khác net trong tầm",
           not found["runs"] and share == {"coupled_mm": 20.0, "near_mm": 0, "near_pct": 0.0, "squeezed_mm": 0}, str(share))
    found = room.survey(lanes(("USB_DP", 10.0), ("USB_DN", 10.5), ("C", 9.45)), {"USB_DP": "USB_DN", "USB_DN": "USB_DP"}, room_house)
    expect("thêm một track khác net cách phía ngoài của cặp 0.3 mm: CẢ HAI net của cặp bị báo (cặp đứng sát đồng khác trong khi phía kia trống), và track đó cũng bị báo",
           sorted((run["net"], run["beside"], run["pair"]) for run in found["runs"]) == [("C", "track USB_DP", False), ("USB_DN", "track C", True), ("USB_DP", "track C", True)]
           and room.pair_share(found)["squeezed_mm"] == 20.0, str([(run["net"], run["beside"], run["pair"], run["gap_mm"]) for run in found["runs"]]))
    found = room.survey(lanes(("A", 10.0), ("B", 10.5), ("C", 11.0)), {}, room_house)
    expect("ba track cách đều 0.25 mm: track giữa đứng giữa hành lang nên không bị báo, hai track ngoài bị báo",
           sorted(run["net"] for run in found["runs"]) == ["A", "C"], str([run["net"] for run in found["runs"]]))
    found = room.survey(lanes(("A", 10.0), ("B", 10.75)), {}, room_house)
    expect("hai track cách nhau đúng 0.5 mm: đạt", not found["runs"] and found["judged_mm"] == 20.0, str(room.summary(found)))
    found = room.survey(lanes(("A", 0.675)), {}, room_house)
    expect("một track cách mép board 0.55 mm (0.3 mm tính từ dải 0.25 mm sát mép) trong khi phía trong trống: bị báo là sát mép board",
           [(run["beside"], run["gap_mm"]) for run in found["runs"]] == [("mép board", 0.3)], str(found["runs"]))

    def pad(name, net, x, y, width=0.8, height=0.8):
        ref, number = name.split(".")
        return types.SimpleNamespace(name=name, ref=ref, number=number, net=net, at=(x, y), size=(width, height), shape="rect", angle=0.0, through=False, on_layer=lambda layer: layer == "F.Cu")

    def stub(*others, vias=(), end=14.0):
        """Board giả: track 0.25 mm của net A rời pad U1.1 (mép phải ở x = 10.5) và chạy ngang về E tới x = `end`; `others` là các pad khác, `vias` là các via."""
        segments = [{"a": (10.0, 10.0), "b": (end, 10.0), "w": 0.25, "layer": "F.Cu", "net": "A", "kind": "segment"}]
        pads = [pad("U1.1", "A", 10.0, 10.0, 1.0, 0.6)] + list(others)
        return types.SimpleNamespace(segments=segments, vias=[{"at": at, "size": 0.6, "drill": 0.3, "net": net} for net, at in vias], outline=(0.0, 0.0, 30.0, 30.0), pads=lambda: pads)

    found = room.survey(stub(pad("R9.1", "B", 11.2, 10.825)), {}, room_house)
    expect("vùng thoát: track vừa rời pad U1.1 đi ngang một pad của linh kiện KHÁC (R9) ở khe 0.3 mm -> bị chèn (near_runs), dù phép đo ngoài vùng thoát không thấy gì",
           not found["runs"] and [(run["net"], run["beside"], run["gap_mm"]) for run in found["near_runs"]] == [("A", "pad R9.1", 0.3)] and found["near_mm"] >= 1.0
           and room.problems(found)[0].startswith("A (F.Cu) vừa rời pad đã đi sát pad R9.1"), str(room.summary(found)))
    found = room.survey(stub(pad("U1.2", "B", 11.2, 10.825)), {}, room_house)
    expect("cũng pad đó nhưng thuộc CHÍNH linh kiện track đang rời (U1.2): bước chân quyết định khe, không báo", not found["runs"] and not found["near_runs"], str(room.summary(found)))
    found = room.survey(stub(pad("R8.1", "B", 11.2, 11.3)), {}, room_house)
    expect("pad của linh kiện khác đứng cách track 0.775 mm: không báo", not found["runs"] and not found["near_runs"], str(found["near_runs"]))
    found = room.survey(stub(vias=[("G", (11.3, 10.725))]), {}, room_house)
    expect("via của net khác đứng cách track 0.3 mm trong vùng thoát, U1 không có pad nào của net đó: bị chèn",
           [(run["beside"], run["gap_mm"]) for run in found["near_runs"]] == [("via G", 0.3)], str(found["near_runs"]))
    found = room.survey(stub(pad("U1.3", "G", 11.3, 11.8), vias=[("G", (11.3, 10.725))]), {}, room_house)
    expect("cũng via đó nhưng đứng cạnh pad U1.3 cùng net (khe 0.375 mm, trong 1.0 mm): nó là via nối đất của chính linh kiện đang rời, không báo",
           not found["near_runs"], str(found["near_runs"]))
    found = room.survey(stub(pad("R8.1", "B", 11.2, 10.825), pad("R9.1", "C", 11.2, 9.175)), {}, room_house)
    expect("trong vùng thoát không có ngoại lệ 'đứng giữa hành lang': track đứng đúng giữa hai pad của hai linh kiện khác (0.3 mm mỗi bên) vẫn bị chèn",
           len(found["near_runs"]) == 1 and found["near_runs"][0]["gap_mm"] == 0.3, str(found["near_runs"]))
    found = room.survey(stub(pad("R8.1", "B", 15.0, 10.825), pad("R9.1", "C", 15.0, 9.175), end=18.0), {}, room_house)
    expect("... còn ngoài vùng thoát thì cùng cách xếp đó được coi là đứng giữa hành lang: không báo",
           not found["runs"] and not found["near_runs"], f"{found['runs']} {found['near_runs']}")
    paired = board_model.Board(os.path.join(PAIRED, "board.kicad_pcb"))
    found = room.survey(paired, room.pairs_of(topologies["T24"]), room_house)
    share = room.pair_share(found)
    expect("T24: không đoạn nào bị ép; cặp USB đi cặp hơn 10 mm ngoài vùng thoát và không chỗ nào bị dồn về một phía",
           not room.problems(found) and found["judged_mm"] > 20 and share["coupled_mm"] > 10 and share["squeezed_mm"] == 0, f"{room.summary(found)} {share}")
    shuffled = board_model.Board(os.path.join(PAIRED, "board.kicad_pcb"))
    shuffled.segments.reverse()
    for segment in shuffled.segments[::2]:
        segment["a"], segment["b"] = segment["b"], segment["a"]
    keys = ("runs", "short_runs", "near_runs", "near_short_runs", "judged_mm", "squeezed_mm", "near_judged_mm", "near_mm")
    again = room.survey(shuffled, room.pairs_of(topologies["T24"]), room_house)
    expect("T24 với danh sách track đảo thứ tự và một nửa số track ghi ngược chiều: kết quả giống hệt (KiCad ghi track theo UUID, mỗi lần dựng lại một thứ tự khác)",
           all(again[key] == found[key] for key in keys) and room.pair_share(again) == share, str({key: (found[key], again[key]) for key in keys if again[key] != found[key]}))
    found = room.survey(paired, {}, room_house)
    expect("T24 nếu KHÔNG khai cặp vi sai: D+ và D- bị coi là hai track ép nhau (0.25 mm) - phép đo cần biết cặp để không bắt nhầm",
           {run["net"] for run in found["runs"]} == {"USB_DP", "USB_DN"} and all(run["gap_mm"] == 0.25 for run in found["runs"]), str([(run["net"], run["beside"], run["gap_mm"]) for run in found["runs"]][:4]))
    work = tempfile.mkdtemp(prefix="refkit-selftest-")
    try:
        crowded = os.path.join(work, "crowded.kicad_pcb")
        mutate.mutate(os.path.join(PAIRED, "board.kicad_pcb"), crowded, "crowd_track", net="UART_RX")
        mutated = board_model.Board(crowded)
        found = room.survey(mutated, room.pairs_of(topologies["T24"]), room_house)
        wrong = room.problems(found)
        shapes = geometry.audit(mutated)
        expect("T24 đẩy làn UART_RX sát làn UART_TX (khe 0.2 mm, đủ cho DRC) -> room báo cả hai net, khe 0.2 mm, hơn 5 mm mỗi net; hình học vẫn sạch (mọi góc giữ nguyên)",
               len(wrong) == 2 and {run["net"] for run in found["runs"]} == {"UART_RX", "UART_TX"} and all(run["gap_mm"] == 0.2 and run["mm"] > 5 for run in found["runs"])
               and wrong[0].startswith("UART_TX (F.Cu) đi sát track UART_RX") and not any(shapes[name] for name in geometry.BLOCKING), str(wrong))
        report = scoring.score_file("T24", crowded, None)
        expect("... và score.py ghi các đoạn đó vào metrics.room mà không trừ điểm (quy ước của bộ tham chiếu, không phải luật chấm); board vẫn nối đủ",
               report["metrics"]["room"]["problems"] == wrong and report["metrics"]["room"]["runs"] == 2 and report["status"] == "ROUTED_UNVERIFIED"
               and not any("ROOM" in item["check"] for item in report["findings"] + report["gates"]), str({key: report["metrics"]["room"][key] for key in ("squeezed_mm", "runs")}))
        try:
            import PIL  # noqa: F401  (chỉ ảnh soi mới cần Pillow)
            shot, zoom = room.render(mutated, found, scale=40, labels=False), 40
            spot = next(sample["at"] for sample in found["samples"] if sample["squeezed"] and sample["net"] == "UART_TX")
            pixel = shot.getpixel((int((spot[0] + 1.0) * zoom), int((spot[1] + 1.0) * zoom)))
            expect("ảnh soi chỗ trống của board đó: mẫu bị ép của UART_TX được tô đỏ", all(abs(got - want) <= 12 for got, want in zip(pixel, room.RENDER_COLOURS["squeezed"])), str(pixel))
        except ImportError:
            print("  bỏ qua ảnh soi chỗ trống (refkit.room --png): chưa cài Pillow")
        entry = os.path.join(work, "entry.kicad_pcb")
        mutate.mutate(os.path.join(PAIRED, "board.kicad_pcb"), entry, "crowd_entry", net="USB_DN")
        mutated = board_model.Board(entry)
        found = room.survey(mutated, room.pairs_of(topologies["T24"]), room_house)
        wrong = room.problems(found)
        shapes = geometry.audit(mutated)
        expect("T24 thêm một via GND cách đuôi D- 0.3 mm ngay trước chân 6 của CH340C (đủ cho DRC) -> ngoài vùng thoát không thấy gì; trong vùng thoát room báo USB_DN sát via GND, "
               "khe 0.3 mm, hơn 1 mm; hình học vẫn sạch",
               not found["runs"] and [(run["net"], run["beside"]) for run in found["near_runs"]] == [("USB_DN", "via GND")] and 0.29 < found["near_runs"][0]["gap_mm"] < 0.31
               and found["near_runs"][0]["mm"] > 1.0 and len(wrong) == 1 and wrong[0].startswith("USB_DN (F.Cu) vừa rời pad đã đi sát via GND")
               and not any(shapes[name] for name in geometry.BLOCKING), str(wrong))
        report = scoring.score_file("T24", entry, None)
        expect("... và score.py ghi đoạn đó vào metrics.room (near_runs) mà không trừ điểm",
               report["metrics"]["room"]["near_runs"] == 1 and report["metrics"]["room"]["runs"] == 0 and report["metrics"]["room"]["problems"] == wrong
               and not any("ROOM" in item["check"] for item in report["findings"] + report["gates"]), str({key: report["metrics"]["room"][key] for key in ("near_mm", "near_runs")}))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    offenders, fine_offenders, judged, shorts, near_judged, near_shorts = [], [], 0.0, 0, 0.0, 0
    for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*"))):
        if not os.path.exists(os.path.join(folder, "board.kicad_pcb")):
            continue
        loaded, partners = board_model.Board(os.path.join(folder, "board.kicad_pcb")), room.pairs_of(topologies[os.path.basename(folder)[:3]])
        found = room.survey(loaded, partners, room_house)
        offenders += [f"{os.path.basename(folder)[:3]} {text}" for text in room.problems(found)]
        fine_offenders += [f"{os.path.basename(folder)[:3]} {text}" for text in room.problems(room.survey(loaded, partners, room_house, step=0.05))]
        judged += found["judged_mm"]
        shorts += len(found["short_runs"])
        near_judged += found["near_judged_mm"]
        near_shorts += len(found["near_short_runs"])
    expect("mọi thiết kế tham chiếu: không đoạn track nào (từ 0.5 mm) đứng sát đồng khác net trong khi phía bên kia còn chỗ, "
           "và trong vùng thoát không đoạn nào đứng sát đồng của linh kiện khác", not offenders and judged > 1000 and near_judged > 1000, str(offenders[:6]))
    expect("... và kết quả đó không phụ thuộc bước lấy mẫu: đo lại với bước 0.05 mm (mặc định 0.2 mm, chiều dài đoạn chỉ chính xác tới cỡ một bước) vẫn không có đoạn nào",
           not fine_offenders, str(fine_offenders[:6]))
    print(f"  ghi nhận: đã xét {judged:.1f} mm track ngoài vùng thoát quanh pad ({shorts} chỗ ngắn hơn 0.5 mm không tính) và {near_judged:.1f} mm trong vùng thoát "
          f"({near_shorts} chỗ ngắn không tính) (python -m refkit.room board --topo Txx)")

    print("stitch: via khâu rải đều, hàng via chắn dọc track nguồn và cặp vi sai, mỗi pad GND một - hai via")
    stitch_house = scoring.load_limits()["stitch_house"]
    expect("thông số của quy ước lấy từ limits.json (stitch_house): lưới 5 mm, tầm phủ 3.6 mm (không nhỏ hơn nửa đường chéo ô lưới), hàng chắn 2.5 mm, khe 0.5 mm như room_house, "
           "cách mép 0.5 mm, hai via GND cách nhau từ 1.6 mm, mỗi pad không quá 2 via, via 0.6 / 0.3 mm",
           {key: value for key, value in stitch.house().items() if key != "evidence"}
           == {"grid_mm": 5.0, "reach_mm": 3.6, "fence_reach_mm": 2.5, "fence_classes": ["power", "diff"], "gap_mm": 0.5, "edge_mm": 0.5, "spacing_mm": 1.6, "pad_vias_max": 2, "via_mm": [0.6, 0.3]}
           and stitch_house == stitch.house() and stitch_house["reach_mm"] >= stitch_house["grid_mm"] / math.sqrt(2) and stitch_house["gap_mm"] == room_house["gap_mm"],
           str(stitch_house)[:160])

    def land(name, net, x, y, width=0.9, height=0.95, drill=0.0):
        ref, number = name.split(".")
        return types.SimpleNamespace(name=name, ref=ref, number=number, net=net, at=(x, y), size=(width, height), shape="rect", angle=0.0, drill=drill, through=bool(drill),
                                     on_layer=lambda layer: bool(drill) or layer == "F.Cu")

    def sheet(pads=(), segments=(), vias=(), courtyards=(), width=20.0, height=10.0):
        """Board giả: zone GND hai lớp phủ kín board 20 x 10 mm; `segments` = (net, (x0, y0), (x1, y1), bề rộng); `vias` = (net, (x, y)); `courtyards` = hình chữ nhật (x0, y0, x1, y1)."""
        corners = [(0.0, 0.0), (width, 0.0), (width, height), (0.0, height)]
        parts = {f"X{index}": types.SimpleNamespace(ref=f"X{index}", courtyard_polygons=[[(a, b), (c, b), (c, e), (a, e)]]) for index, (a, b, c, e) in enumerate(courtyards)}
        return types.SimpleNamespace(outline=(0.0, 0.0, width, height), keepouts=[], footprints=parts, pads=lambda: list(pads),
                                     zones=[{"net": "GND", "layers": ["F.Cu", "B.Cu"], "outline": corners, "keepout": False}],
                                     segments=[{"a": a, "b": b, "w": w, "layer": "F.Cu", "net": net, "kind": "segment"} for net, a, b, w in segments],
                                     vias=[{"at": at, "size": 0.6, "drill": 0.3, "net": net} for net, at in vias])

    def sewn(board, names=()):
        """Đặt các via mà place() đề ra vào board giả rồi đo lại."""
        planned = stitch.place(board, set(names), stitch_house)
        board.vias += [{"at": item["at"], "size": 0.6, "drill": 0.3, "net": "GND"} for item in planned]
        return planned, stitch.survey(board, set(names), stitch_house)

    anchor = [land("C1.2", "GND", 10.0, 5.0)]
    empty = sheet(pads=anchor, vias=[("GND", (10.0, 6.1))])
    found = stitch.survey(empty, set(), stitch_house)
    expect("board 20 x 10 mm chỉ có một pad GND và via của nó: phần lớn chỗ đặt được via khâu còn xa mọi chỗ nối đất -> báo từng vùng",
           found["cover"]["bare_mm2"] > 50 and stitch.problems(found) and "đặt được via khâu nhưng chỗ nối đất gần nhất cách" in stitch.problems(found)[0], str(stitch.summary(found)))
    whole = found["whole"]
    expect("số đo cả board (whole) trên board đó: điểm xa via nhất là tâm ô ở góc (11.37 mm), và phần board nằm ngoài vòng tròn bán kính 3.6 mm quanh via chiếm 1 - π·3.6² / 200 = 79.6 %; "
           "board không có chỗ nối đất nào -> 100 %",
           whole["max_mm"] == round(math.hypot(9.75, 5.85), 2) and abs(whole["beyond_pct"] - 100.0 * (1 - math.pi * 3.6 ** 2 / 200.0)) <= 0.5
           and stitch.whole_board(empty, [], 3.6)["beyond_pct"] == 100.0 and stitch.summary(found)["whole_beyond_pct"] == whole["beyond_pct"], str(whole))
    planned, found = sewn(empty)
    spots = [item["at"] for item in planned]
    expect("place() rải via: sau đó không còn vùng nào hở; có nút lưới 5 mm; không via nào đứng trong 1.0 mm quanh pad GND hay cách mép board dưới 0.5 mm; các via cách nhau từ 2.5 mm",
           not stitch.problems(found) and any(item["kind"] == "grid" for item in planned)
           and all(room._spot_on_pad(anchor[0], spot)[1] - 0.3 > 1.0 for spot in spots)
           and all(min(spot[0], 20.0 - spot[0], spot[1], 10.0 - spot[1]) - 0.3 >= 0.5 - 1e-9 for spot in spots)
           and min(math.dist(a, b) for index, a in enumerate(spots) for b in spots[index + 1:]) >= 2.5 - 1e-9,
           f"{len(planned)} via, {stitch.summary(found)}")
    rail = sheet(pads=anchor, vias=[("GND", (10.0, 6.1))], segments=[("+5V", (2.0, 2.5), (18.0, 2.5), 0.4)])
    planned, found = sewn(rail, {"+5V"})
    fence = sorted(item["at"] for item in planned if item["kind"] == "fence")
    expect("thêm một track nguồn 0.4 mm dài 16 mm: via chắn đứng ở hai bên track, tâm cách trục track 1.01 mm (nửa bề rộng + khe 0.5 + bán kính via), cùng một bên thì cách nhau từ 2.5 mm; "
           "không còn chỗ nào dọc track đặt được via mà thiếu",
           len(fence) >= 10 and {round(abs(spot[1] - 2.5), 2) for spot in fence} == {1.01} and {spot[1] < 2.5 for spot in fence} == {True, False}
           and min(math.dist(a, b) for a in fence for b in fence if a != b and (a[1] < 2.5) == (b[1] < 2.5)) >= 2.5 - 1e-9 and not found["fence"]["runs"] and not stitch.problems(found),
           f"{len(fence)} via chắn, {found['fence']['able_mm']} mm đặt được")
    wide = sheet(pads=anchor, vias=[("GND", (10.0, 6.1))], segments=[("+5V", (2.0, 2.5), (18.0, 2.5), 0.8)])
    planned, _ = sewn(wide, {"+5V"})
    expect("track rộng 0.8 mm: via chắn lùi ra 1.51 mm (đồng đổ lùi khỏi track rộng w đúng w, via đứng trong dải đó sẽ hở khỏi đồng đổ)",
           {round(abs(item["at"][1] - 2.5), 2) for item in planned if item["kind"] == "fence"} == {1.51}, str(sorted(item["at"] for item in planned if item["kind"] == "fence")[:3]))
    boxed = sheet(pads=anchor, vias=[("GND", (10.0, 6.1))], courtyards=[(13.0, 0.0, 20.0, 10.0)])
    planned, found = sewn(boxed)
    expect("courtyard của một linh kiện phủ phần phía E: không via khâu nào nằm dưới thân linh kiện, và vùng đó không bị tính là thiếu via",
           planned and all(item["at"][0] + 0.3 <= 13.0 + 1e-9 for item in planned) and not stitch.problems(found), str(sorted(item["at"] for item in planned)[-3:]))
    crowded = sheet(pads=anchor, vias=[("GND", (10.0, 6.1)), ("GND", (10.0, 3.9)), ("GND", (11.2, 5.0))])
    wrong = stitch.problems(stitch.survey(crowded, set(), stitch_house))
    expect("ba via GND trong 1.0 mm quanh một pad GND -> báo pad đó (quy ước: một, hai via là đủ); hai via thì không",
           any(text.startswith("pad GND C1.2 có 3 via GND") for text in wrong)
           and not any("pad GND" in text for text in stitch.problems(stitch.survey(sheet(pads=anchor, vias=[("GND", (10.0, 6.1)), ("GND", (10.0, 3.9))]), set(), stitch_house))),
           str(wrong[:1]))
    paired = [text for text in stitch.problems(stitch.survey(sheet(pads=anchor, vias=[("GND", (10.0, 6.1)), ("GND", (4.0, 5.0)), ("GND", (5.0, 5.0))]), set(), stitch_house)) if "hai via GND" in text]
    twins = [text for text in stitch.problems(stitch.survey(sheet(pads=anchor, vias=[("GND", (9.5, 6.1)), ("GND", (10.5, 6.1))]), set(), stitch_house)) if "hai via GND" in text]
    expect("hai via GND cách nhau 1.0 mm ở giữa board -> báo (quy ước: từ 1.6 mm); cũng cách nhau 1.0 mm nhưng cùng đứng cạnh một pad GND -> không báo",
           len(paired) == 1 and "cách nhau 1 mm" in paired[0] and not twins, str(paired + twins))
    rail = sheet(pads=anchor, vias=[("GND", (10.0, 6.1))], segments=[("+5V", (2.0, 2.5), (9.0, 2.5), 0.4), ("+5V", (9.0, 2.5), (18.0, 2.5), 0.4), ("+3V3", (3.0, 8.0), (17.0, 8.0), 0.5)])
    first = sorted(item["at"] for item in stitch.place(rail, {"+5V", "+3V3"}, stitch_house))
    rail.segments.reverse()
    for segment in rail.segments[::2]:
        segment["a"], segment["b"] = segment["b"], segment["a"]
    expect("place() cho cùng một bộ via khi danh sách track bị đảo thứ tự và ghi ngược chiều (KiCad ghi track theo UUID)",
           first == sorted(item["at"] for item in stitch.place(rail, {"+5V", "+3V3"}, stitch_house)) and len(first) > 10, f"{len(first)} via")
    base = board_model.Board(os.path.join(DESIGN, "board.kicad_pcb"))
    found = stitch.survey(base, topology=topologies["T10"])
    expect("T10: đạt cả bốn điều; có via khâu ngoài các via cạnh pad", not stitch.problems(found) and found["vias"] > sum(1 for kind in stitch.classify(found, stitch.Field(base)) if kind == "pad"),
           str(stitch.summary(found)))
    stripped = board_model.Board(os.path.join(DESIGN, "board.kicad_pcb"))
    kinds = stitch.classify(found, stitch.Field(base))
    loose = {tie["at"] for tie, kind in zip(found["points"]["ties"], kinds) if kind in ("fence", "stitch")}
    stripped.vias = [via for via in stripped.vias if via["at"] not in loose]
    again = {item["at"] for item in stitch.place(stripped, stitch.fence_nets(stripped, topologies["T10"]), stitch_house)}
    expect("T10 bỏ hết via khâu rồi cho place() tính lại: ra đúng các via đang nằm trong file board (trình biên dịch và phép kiểm dùng chung một đoạn mã)",
           loose and {tuple(round(value, 4) for value in at) for at in again} == {tuple(round(value, 4) for value in at) for at in loose}, f"{len(loose)} via trong file, {len(again)} via tính lại")
    work = tempfile.mkdtemp(prefix="refkit-selftest-")
    try:
        cases = [("T10 mất một via khâu", DESIGN, "T10", "drop_stitch_via", {}, "đặt được via khâu nhưng chỗ nối đất gần nhất cách"),
                 ("T43 mất một via chắn cạnh track +3V3", SOCKET, "T43", "drop_stitch_via", {"net": "+3V3"}, "đặt được via chắn nhưng bên đó không có chỗ nối đất nào"),
                 ("T10 có ba via quanh pad GND của tụ vào", DESIGN, "T10", "crowd_pad_vias", {"ref": "C1"}, "pad GND C1.2 có 3 via GND"),
                 ("T10 thêm một via GND cách một via khâu 1 mm", DESIGN, "T10", "tight_via_pair", {}, "cách nhau 1 mm")]
        for name, folder, topology_id, kind, options, words in cases:
            broken = os.path.join(work, kind + "-" + topology_id + ".kicad_pcb")
            mutate.mutate(os.path.join(folder, "board.kicad_pcb"), broken, kind, **options)
            mutated = board_model.Board(broken)
            wrong = stitch.problems(stitch.survey(mutated, topology=topologies[topology_id]))
            shapes = geometry.audit(mutated)
            report = scoring.score_file(topology_id, broken, None)
            expect(f"{name} -> stitch báo đúng chuyện đó; hình học vẫn sạch; score.py ghi vào metrics.stitch mà không trừ điểm",
                   any(words in text for text in wrong) and not any(shapes[check] for check in geometry.BLOCKING)
                   and report["metrics"]["stitch"]["problems"] == wrong and not any("STITCH" in item["check"] for item in report["findings"] + report["gates"]), str(wrong[:2]))
        try:
            import PIL  # noqa: F401  (chỉ ảnh soi mới cần Pillow)
            shot, zoom = stitch.render(base, found, scale=40), 40
            spot = next(tie["at"] for tie, kind in zip(found["points"]["ties"], kinds) if kind in ("fence", "stitch"))
            pixel = shot.getpixel((int((spot[0] + 1.0 + 0.22) * zoom), int((spot[1] + 1.0) * zoom)))
            expect("ảnh soi via khâu của T10: một via khâu được tô lục (via chắn: lam nhạt)",
                   any(all(abs(got - want) <= 14 for got, want in zip(pixel, stitch.RENDER_COLOURS[name])) for name in ("stitch_via", "fence_via")), str(pixel))
        except ImportError:
            print("  bỏ qua ảnh soi via khâu (refkit.stitch --png): chưa cài Pillow")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    offenders, sewn_vias, able = [], 0, 0.0
    for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*"))):
        if not os.path.exists(os.path.join(folder, "board.kicad_pcb")):
            continue
        found = stitch.survey(board_model.Board(os.path.join(folder, "board.kicad_pcb")), topology=topologies[os.path.basename(folder)[:3]])
        offenders += [f"{os.path.basename(folder)[:3]} {text}" for text in stitch.problems(found)]
        sewn_vias += found["vias"]
        able += found["cover"]["able_mm2"]
    expect("mọi thiết kế tham chiếu: mỗi pad GND không quá hai via, không cặp via GND nào dồn cụm, mọi chỗ đặt được via khâu đều có chỗ nối đất trong tầm, "
           "và dọc track nguồn, cặp vi sai chỗ nào đặt được via chắn thì có", not offenders and sewn_vias > 300, str(offenders[:6]))
    print(f"  ghi nhận: {sewn_vias} via GND trên các thiết kế tham chiếu; {able:.1f} mm² là chỗ đặt được via khâu (python -m refkit.stitch board --topo Txx)")

    print("gaps: track không chui qua khe hẹp giữa hai pad của hai linh kiện")
    disc = board_model.Pad("A", "1", "thru_hole", "circle", (0.0, 0.0), (1.0, 1.0), 0.0, ["*.Cu"], "N1", 0.6)
    other_disc = board_model.Pad("B", "1", "thru_hole", "circle", (3.0, 0.0), (1.0, 1.0), 0.0, ["*.Cu"], "N2", 0.6)
    block = board_model.Pad("C", "1", "smd", "rect", (0.0, 3.0), (1.0, 2.0), 0.0, ["F.Cu"], "N3", 0)
    expect("khe giữa hai pad tròn Ø1 cách tâm 3 mm là 2.0 mm", abs(pad_gaps.closest(disc, other_disc)[0] - 2.0) < 1e-9, str(pad_gaps.closest(disc, other_disc)[0]))
    expect("khe giữa pad tròn Ø1 và pad chữ nhật 1 x 2 cách tâm 3 mm là 1.5 mm", abs(pad_gaps.closest(disc, block)[0] - 1.5) < 1e-9, str(pad_gaps.closest(disc, block)[0]))
    squeezed = board_model.Board(os.path.join(SQUEEZED, "board.kicad_pcb"))
    found = pad_gaps.passes(squeezed)
    narrow = [item for item in found if item["net"] == "EN" and item["gap_mm"] == 0.85]
    expect("T27: EN đi qua khe 0.85 mm giữa pad của C8 và R3 với track 0.25 mm: 0.3 mm mỗi bên, chật nhưng không chặn",
           len(narrow) == 1 and narrow[0]["level"] == "tight" and narrow[0]["side_mm"] == 0.3 and pad_gaps.stats(found)["block"] == 0, str(narrow))
    expect("T27: track EN ở khe đó đang rời chính C8 và R3 (own_parts)", bool(narrow) and narrow[0]["own_parts"] == ["C8", "R3"], str(narrow))
    for segment in squeezed.segments:
        if segment["net"] == "EN":
            segment["w"] = 0.4
    widened = [item for item in pad_gaps.passes(squeezed) if item["net"] == "EN" and item["gap_mm"] == 0.85]
    expect("nới track EN lên 0.4 mm ở khe 0.85 mm -> 0.225 mm mỗi bên -> block", len(widened) == 1 and widened[0]["level"] == "block" and widened[0]["side_mm"] == 0.225, str(widened))
    squeezed = board_model.Board(os.path.join(SQUEEZED, "board.kicad_pcb"))
    stricter = [item for item in pad_gaps.passes(squeezed, block=0.35) if item["net"] == "EN" and item["gap_mm"] == 0.85]
    expect("mức chặn là tham số: cùng khe đó với --block 0.35 -> block", len(stricter) == 1 and stricter[0]["level"] == "block", str(stricter))
    for width, state in ((0.25, "tight"), (0.4, "closed")):
        row = [item for item in pad_gaps.lanes(squeezed, width=width) if item["parts"] == ["C8", "R3"]]
        expect(f"lanes: khe C8-R3 0.85 mm với track {width} mm -> {state}", len(row) == 1 and row[0]["state"] == state and row[0]["tracks"] == 0, str(row))
    wide = [item for item in pad_gaps.lanes(squeezed) if item["state"] == "open" and item["gap_mm"] >= 2.0]
    expect("lanes: khe 2.0 mm trở lên chứa được hai track 0.25 mm (mỗi track cách pad và cách nhau 0.5 mm)", bool(wide) and all(item["tracks"] >= 2 for item in wide), str(wide[:2]))
    dirty, total = [], collections.Counter()
    for path in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T*", "board.kicad_pcb"))):
        summary = pad_gaps.stats(pad_gaps.passes(board_model.Board(path)))
        total.update({name: summary[name] for name in ("passes", "block", "tight")})
        if summary["block"]:
            dirty.append(os.path.basename(os.path.dirname(path))[:3])
    expect("thiết kế tham chiếu: không track nào đi giữa hai pad của hai linh kiện mà mỗi bên còn dưới 0.3 mm", not dirty, str(dirty))
    print(f"  ghi nhận: {total['passes']} chỗ track đi giữa hai pad của hai linh kiện (khe tới 2.5 mm), {total['tight']} chỗ mỗi bên còn 0.3-0.5 mm")

    print("pick: board này nên theo thiết kế tham chiếu nào")
    for ref, value, footprint, kind in (("U1", "AP2112K-3.3", "Package_TO_SOT_SMD:SOT-23-5", "ldo_sot23"), ("FB1", "600R@100MHz", "Inductor_SMD:L_0603_1608Metric", "ferrite"),
                                        ("Q1", "AO3401A", "Package_TO_SOT_SMD:SOT-23", "pmos"), ("Q2", "AO3400A", "Package_TO_SOT_SMD:SOT-23", "nmos"),
                                        ("R7", "10k", "Resistor_SMD:R_0603_1608Metric", "passive"),
                                        ("U9", "XYZ123", "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm", "unknown")):
        expect(f"{ref} {value} -> {kind}", picker.classify(ref, value, footprint) == kind, picker.classify(ref, value, footprint))
    unrecognised = picker.selftest()
    expect("mỗi board tham chiếu, xét cả board, khớp trọn topology của chính nó và không topology nào khớp nhiều hơn", not unrecognised, str(unrecognised))
    logger = picker.pick(picker.netlist_of_board(board_model.Board(os.path.join(ROOT, "refdesigns", "T50_esp32_rs485_sd_logger", "board.kicad_pcb"))), picker.load_topologies())
    hubs = {hub: [offer["id"] for offer in item["offers"]] for item in logger["blocks"] for hub in item["hubs"]}
    expect("T50: khối SP3485 được đề nghị một thiết kế RS-485 (T38-T40, T50), khối khe thẻ được đề nghị T43, T44 hoặc T50",
           bool(set(hubs.get("U3", [])) & {"T38", "T39", "T40", "T50"}) and bool(set(hubs.get("J3", [])) & {"T43", "T44", "T50"}), str(hubs))
    expect("T50: không linh kiện nào bị xếp vào nhóm không có tham chiếu", not logger["unmatched"], str(logger["unmatched"]))
    stranger = picker.netlist_of_board(board_model.Board(os.path.join(ROOT, "refdesigns", "T50_esp32_rs485_sd_logger", "board.kicad_pcb")))
    stranger["parts"]["U3"]["kind"] = "unknown"
    listed = picker.pick(stranger, picker.load_topologies())["unmatched"]
    expect("một IC không thuộc họ linh kiện nào của 50 topology được liệt kê kèm số pad và bước chân, không kèm lời khuyên riêng",
           [(item["ref"], item["pads"], item["pitch_mm"]) for item in listed] == [("U3", 8, 1.27)] and set(listed[0]) == {"ref", "value", "pads", "pitch_mm"}, str(listed))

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
