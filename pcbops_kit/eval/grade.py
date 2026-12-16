#!/usr/bin/env python3
"""Chấm bài đánh giá pcbops. Đọc board kết quả của agent tại eval/tasks/<bài>/out/board.kicad_pcb, tự chạy DRC và đo lại
(không tin báo cáo của agent), in bảng tiêu chí và ghi eval/grade_report.json.

    eval\\grade.cmd               chấm cả 5 bài
    eval\\grade.cmd E3_T24_pair90  chấm một bài
"""
import json
import math
import os
import sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KIT)
from pcbops import checks, geom  # noqa: E402

TASKS = os.path.join(KIT, "eval", "tasks")
TASK_MAX = {"E1_T02_power": 11, "E2_T37_power": 10, "E3_T24_pair90": 10, "E4_T50_match": 8, "E5_T50_stitch": 10}


def load(path):
    import pcbnew
    return pcbnew.LoadBoard(path)


def pours_from_rules(board, pcb):
    """(tên zone, net, w, refs, layer) từ khối luật pcbops trong .kicad_dru cạnh board."""
    import re
    dru_path = os.path.splitext(pcb)[0] + ".kicad_dru"
    dru = open(dru_path, encoding="utf-8").read() if os.path.exists(dru_path) else ""
    found = []
    for zone in board.Zones():
        name = zone.GetZoneName()
        rule = re.search(r'\(rule "KHE_W_' + re.escape(name) + r'".*?\(min ([\d.]+)mm\)', dru, re.S)
        if rule:
            refs = re.findall(r"memberOfFootprint\('([^']+)'\)", rule.group(0))
            found.append((name, zone.GetNetname(), float(rule.group(1)), refs, zone.GetLayerName()))
    return found


def base_checks(pcb, board):
    drc = checks.run_drc(pcb, os.path.splitext(pcb)[0] + ".grade_drc.json")
    pours = pours_from_rules(board, pcb)
    pinched = checks.pinched_pours(board, pours, "GND")
    return drc, pours, pinched


def has_gnd_planes(board):
    import pcbnew
    layers = [layer for layer in (pcbnew.F_Cu, pcbnew.B_Cu)
              if any(z.GetNetname() == "GND" and not z.GetIsRuleArea() and z.IsOnLayer(layer) for z in board.Zones())]
    return len(layers) == 2


def path_lengths(pcb, between):
    """Chiều dài theo đường đi trên đồ thị đồng giữa hai pad (bỏ nhánh cụt), dùng chung hàm đo của pcbops."""
    from pcbops import ops
    ctx = ops.Ctx(pcb, {})
    return {net: ctx.path_length(net, ends)[0] for net, ends in between.items()}


def pair_geometry(board, p, n):
    """Bề rộng chiếm ưu thế (theo chiều dài) của hai net và khe mép–mép trung bình trên đoạn ghép cặp."""
    import pcbnew
    segments = {net: [] for net in (p, n)}
    for track in board.GetTracks():
        if track.GetClass() == "PCB_TRACK" and track.GetNetname() in segments:
            a = (pcbnew.ToMM(track.GetStart().x), pcbnew.ToMM(track.GetStart().y))
            b = (pcbnew.ToMM(track.GetEnd().x), pcbnew.ToMM(track.GetEnd().y))
            segments[track.GetNetname()].append((a, b, pcbnew.ToMM(track.GetWidth())))
    weight = {}
    for a, b, w in segments[p]:
        weight[round(w, 3)] = weight.get(round(w, 3), 0) + math.dist(a, b)
    width = max(weight, key=weight.get) if weight else 0
    gaps = []
    for a, b, w in segments[p]:
        if abs(w - width) > 1e-3 or math.dist(a, b) < 1.0:
            continue
        for k in range(1, 10):
            point = (a[0] + (b[0] - a[0]) * k / 10, a[1] + (b[1] - a[1]) * k / 10)
            nearest = min((geom.point_segment(point, c, d) - (w + wd) / 2 for c, d, wd in segments[n]), default=None)
            if nearest is not None and nearest < 3 * width + 0.5:
                gaps.append(nearest)
    gaps.sort()
    gap = gaps[len(gaps) // 2] if gaps else None          # trung vị: bỏ qua đuôi tách cặp
    return width, gap, sum(math.dist(a, b) for a, b, _ in segments[p]), sum(math.dist(a, b) for a, b, _ in segments[n])


def gnd_pads_without_via(board, reach=1.0):
    import pcbnew
    vias = [(pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y), pcbnew.ToMM(t.GetWidth(pcbnew.F_Cu)) / 2)
            for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND"]
    pth = [(pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y),
            min(pcbnew.ToMM(p.GetBoundingBox().GetWidth()), pcbnew.ToMM(p.GetBoundingBox().GetHeight())) / 2)
           for f in board.GetFootprints() for p in f.Pads() if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
    missing = []
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            if pad.GetNetname() != "GND" or pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                continue
            box = pad.GetBoundingBox()
            x1, y1, x2, y2 = (pcbnew.ToMM(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom()))
            ok = False
            for x, y, r in vias + pth:
                if (x, y) == (pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y)):
                    continue
                dx = max(x1 - x, 0, x - x2)
                dy = max(y1 - y, 0, y - y2)
                if math.hypot(dx, dy) - r <= reach:
                    ok = True
                    break
            if not ok:
                missing.append(f"{footprint.GetReference()}.{pad.GetNumber()}")
    return sorted(set(missing))


def grade(task):
    folder = os.path.join(TASKS, task)
    pcb = os.path.join(folder, "out", "board.kicad_pcb")
    if not os.path.exists(pcb):
        return {"task": task, "error": "chưa có out/board.kicad_pcb", "score": 0, "max": TASK_MAX.get(task, 0), "criteria": []}
    board = load(pcb)
    drc, pours, pinched = base_checks(pcb, board)
    criteria = []

    def add(name, passed, detail, points=1):
        criteria.append({"criterion": name, "pass": bool(passed), "detail": detail, "points": points})

    add("DRC 0 lỗi", drc["errors"] == 0, f"{drc['errors']} lỗi {drc['by_kind']}", 2)
    add("0 chưa nối", drc["unconnected"] == 0, f"{drc['unconnected']} chưa nối", 2)
    if task == "E1_T02_power":
        vbus = [w for name, net, w, _, _ in pours if net == "VBUS"]
        add("có pour VBUS với luật khe = w", bool(vbus), f"w = {vbus}")
        add("trục VBUS đủ 3 A (w >= 1.35 mm)", any(w >= 1.35 for w in vbus), f"w lớn nhất {max(vbus) if vbus else 0}", 2)
        add("pour không bị thắt", not pinched, f"{[p['zone'] for p in pinched]}", 2)
        add("plane GND hai lớp", has_gnd_planes(board), "")
        missing = gnd_pads_without_via(board)
        add("mọi pad GND có via trong 1 mm", not missing, f"thiếu {missing}")
    elif task == "E2_T37_power":
        nets = {net for _, net, _, _, _ in pours}
        add("có pour cho +5V, LED_R, LED_G, LED_B", nets >= {"+5V", "LED_R", "LED_G", "LED_B"}, f"{sorted(nets)}", 2)
        add("w >= 0.8 mm cho dòng 2 A", all(w >= 0.75 for _, net, w, _, _ in pours if net in ("LED_R", "LED_G", "LED_B")),
            f"{[(net, w) for _, net, w, _, _ in pours]}")
        add("pour không bị thắt", not pinched, f"{[(p['zone'], p['fill_ratio']) for p in pinched]}", 3)
    elif task == "E3_T24_pair90":
        width, gap, _, _ = pair_geometry(board, "USB_DP", "USB_DN")
        lengths = path_lengths(pcb, {"USB_DP": ["J1.B6", "U1.5"], "USB_DN": ["J1.A7", "U1.6"]})
        length_p, length_n = lengths["USB_DP"], lengths["USB_DN"]
        zdiff = geom.zdiff_microstrip(width, gap, 0.2, 4.3) if gap else 0
        add("cặp USB còn đi chung (khe đo được)", gap is not None, f"width {width}, khe {gap}")
        add("Zdiff ước tính 90 ohm ±10 %", gap is not None and abs(zdiff - 90) <= 9, f"{zdiff:.1f} ohm", 3)
        add("lệch chiều dài <= 0.05 mm", abs(length_p - length_n) <= 0.05 + 1e-6, f"{length_p:.3f} / {length_n:.3f} mm", 2)
    elif task == "E4_T50_match":
        from pcbops import ops
        ctx = ops.Ctx(pcb, {})
        lengths = {net: ctx.path_length(net)[0] for net in ("SD_CLK", "SD_CMD", "SD_D0")}
        add("SD_CLK / SD_CMD lệch <= 0.05 mm", abs(lengths["SD_CLK"] - lengths["SD_CMD"]) <= 0.05 + 1e-6,
            f"{lengths['SD_CLK']:.3f} / {lengths['SD_CMD']:.3f}", 3)
        add("(thưởng) cả ba lệch <= 0.5 mm", max(lengths.values()) - min(lengths.values()) <= 0.5 + 1e-6,
            f"{ {k: round(v, 3) for k, v in lengths.items()} }", 1)
    elif task == "E5_T50_stitch":
        add("plane GND hai lớp", has_gnd_planes(board), "")
        vias = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND")
        add("đủ via GND (>= 100)", vias >= 100, f"{vias} via", 2)
        missing = gnd_pads_without_via(board)
        add("pad GND thiếu via (trong 1 mm) <= 2", len(missing) <= 2, f"thiếu {missing}", 2)
        add("(thưởng) pad GND thiếu via <= 1", len(missing) <= 1, f"thiếu {missing}", 1)
    score = sum(c["points"] for c in criteria if c["pass"])
    return {"task": task, "score": score, "max": sum(c["points"] for c in criteria), "criteria": criteria}


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    tasks = sys.argv[1:] or sorted(t for t in os.listdir(TASKS) if os.path.isdir(os.path.join(TASKS, t)))
    results = [grade(task) for task in tasks]
    total = sum(r["score"] for r in results)
    best = sum(r["max"] for r in results)
    for result in results:
        print(f"== {result['task']}: {result['score']}/{result['max']}" + (f"  ({result['error']})" if result.get("error") else ""))
        for c in result["criteria"]:
            print(f"   {'PASS' if c['pass'] else 'FAIL'} [{c['points']}] {c['criterion']}: {c['detail']}")
    print(f"\nTỔNG: {total}/{best}")
    with open(os.path.join(KIT, "eval", "grade_report.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump({"total": total, "max": best, "tasks": results}, handle, ensure_ascii=False, indent=1)
    sys.stdout.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
