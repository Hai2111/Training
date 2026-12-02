#!/usr/bin/env python3
"""Đo cặp vi sai trên một board: hai net chạy cặp được bao nhiêu mm, khe bao nhiêu, lệch chiều dài bao nhiêu.

    python -m refkit.diffpair board.kicad_pcb                         mọi cặp KiCad nhận ra theo tên net
    python -m refkit.diffpair board.kicad_pcb --pair RS485_A RS485_B   thêm một cặp gọi đích danh (tên KiCad không nhận)
    python -m refkit.diffpair board.kicad_pcb --kicad                 đo cả bằng DRC của chính KiCad rồi so hai kết quả
    ... --json out.json

Vì sao có file này: công cụ Route Differential Pair của KiCad (menu Route, phím 6) chỉ chạy tương tác bằng chuột; kicad-cli, pcbnew Python
và IPC API đều không gọi được nó. refkit vì vậy viết cặp bằng một đường tâm (route_lang.expand_pair) rồi KIỂM lại bằng đúng phép đo mà
KiCad dùng trong DRC cho cặp vi sai. Phép đo này cũng chấm được board do người khác (hay do chính công cụ của KiCad) vẽ.

Hai cách đo, một định nghĩa:
  * coupling(): Python thuần, không cần KiCad. Chép lại extractDiffPairCoupledItems() và Run() trong
    pcbnew/drc/drc_test_provider_diff_pair_coupling.cpp của KiCad 10.0.4, tính trên toạ độ nguyên nanomet như KiCad:
      - với mỗi đoạn track P và mỗi đoạn track N cùng lớp: hai đường thẳng chứa chúng không được cắt nhau trong miền toạ độ 32 bit
        (song song tuyệt đối, hoặc lệch nhau ít tới mức giao điểm nằm ngoài ±2147 mm); thẳng hàng thì không tính;
      - phần hình chiếu chung của N lên P là "đoạn ghép cặp"; khe = khoảng cách gần nhất giữa hai phần đó trừ hai nửa bề rộng;
      - đoạn ghép cặp bị loại nếu thanh nối hai điểm gần nhất chạm đồng khác trên lớp đó. Không tính: hai track cha; track/via có chứa
        một trong bốn đầu mút của đoạn ghép cặp; pad mà track cha đi ra từ đó. Mọi pad, track, via khác đều tính, kể cả của chính cặp;
      - chiều dài không ghép cặp = max(tổng dài P, tổng dài N) trừ tổng các đoạn ghép cặp có khe nằm trong cửa sổ của luật.
    Chưa chép: cung tròn (KiCad chỉ ghép cung với cung đồng tâm; ở đây cung chỉ được cộng vào tổng chiều dài và đếm trong "arcs"),
    chữ và hình vẽ trên lớp đồng, bo góc của pad (pad tính là hình chữ nhật đã xoay).
  * probe(): chép board sang thư mục tạm, viết luật dò vào .kicad_dru rồi chạy `kicad-cli pcb drc`; đọc con số "actual" KiCad in ra cho
    diff_pair_uncoupled, diff_pair_gap và skew. Board gốc không bị đụng tới.

KiCad nhận cặp theo hậu tố tên net (DRC_ENGINE::MatchDpSuffix): ...+/...- hoặc ...P/...N, sau đó chỉ được là chữ số hoặc dấu "_".
USB_DP/USB_DN là một cặp; RS485_A/RS485_B thì không, nên công cụ cặp vi sai và các ràng buộc diff_pair_* của KiCad bỏ qua nó.
Quy tắc đó chỉ nhìn tên: nó cũng coi IN_P/IN_N của T47 (hai đầu vào của opto, không phải cặp vi sai) là một cặp và lệnh này sẽ in ra cặp đó.
refkit/score.py và refkit/reference.py chỉ xét các net mà topology xếp vào lớp `diff`.
"""
import argparse
import json
import math
import os
import re
import shutil
import sys
import tempfile

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model

SUFFIX = {"+": ("-", 1), "-": ("+", -1), "P": ("N", 1), "N": ("P", -1)}
TIGHT_GAP_MM = 0.3            # khe lớn nhất còn gọi là "đi cặp": xem evidence/external/README.md, mục cặp vi sai
DRC_EPSILON_NM = 500          # GetDRCEpsilon() mặc định của KiCad: 0.0005 mm
_INT_MAX, _INT_MIN = 2 ** 31 - 1, -2 ** 31


def complement(name):
    """(tên net bù, cực tính +1/-1) theo quy tắc hậu tố của KiCad; None nếu tên không mang hậu tố cặp vi sai."""
    for count, char in enumerate(reversed(name), start=1):
        if char in "0123456789_":
            continue
        if char not in SUFFIX:
            return None
        other, polarity = SUFFIX[char]
        return name[:len(name) - count] + other + name[len(name) - count + 1:], polarity
    return None


def pairs_by_name(board):
    """[(net dương, net âm)] mà KiCad coi là cặp vi sai trên board này (cả hai net đều có track)."""
    routed = {segment["net"] for segment in board.segments}
    out = []
    for name in sorted(routed):
        match = complement(name)
        if match and match[1] > 0 and match[0] in routed:
            out.append((name, match[0]))
    return out


# ------------------------------------------------------------------ số học nguyên của KiCad (libs/kimath)
def _div(a, b):
    """Chia nguyên kiểu C++: cắt về 0."""
    quotient = abs(a) // abs(b)
    return quotient if (a < 0) == (b < 0) else -quotient


def _rescale(numerator, value, denominator):
    """rescale(): numerator * value / denominator, làm tròn tới số nguyên gần nhất."""
    product = numerator * value
    half = _div(denominator, 2)
    return _div(product - half if (product < 0) != (denominator < 0) else product + half, denominator)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def _norm(vector):
    """VECTOR2I::EuclideanNorm(): làm tròn tới nanomet."""
    return int(round(math.hypot(vector[0], vector[1])))


def _lines_meet(first, second):
    """SEG::Intersect(second, false, aLines=true) có trả về điểm hay không."""
    e, f, offset = _sub(first[1], first[0]), _sub(second[1], second[0]), _sub(second[0], first[0])
    determinant = _cross(f, e)
    if determinant == 0:
        return _cross(e, offset) == 0                      # thẳng hàng: coi như cắt nhau; song song lệch nhau: không
    parameter = _cross(e, offset)
    x = second[0][0] + _rescale(parameter, f[0], determinant)
    y = second[0][1] + _rescale(parameter, f[1], determinant)
    return _INT_MIN <= x <= _INT_MAX and _INT_MIN <= y <= _INT_MAX


def _segments_meet(first, second):
    """SEG::Intersect(second) ở chế độ đoạn thẳng: hai đoạn có điểm chung."""
    e, f, offset = _sub(first[1], first[0]), _sub(second[1], second[0]), _sub(second[0], first[0])
    determinant = _cross(f, e)
    if determinant == 0:
        if _cross(e, offset) != 0:
            return False
        axis = 0 if abs(e[0]) >= abs(e[1]) else 1
        low, high = sorted((first[0][axis], first[1][axis]))
        other_low, other_high = sorted((second[0][axis], second[1][axis]))
        return high >= other_low and other_high >= low
    p, q = _cross(f, offset), _cross(e, offset)
    if determinant > 0:
        return 0 <= q <= determinant and 0 <= p <= determinant
    return determinant <= q <= 0 and determinant <= p <= 0


def _line_project(segment, point):
    d = _sub(segment[1], segment[0])
    square = _dot(d, d)
    if square == 0:
        return segment[0]
    t = _dot(d, _sub(point, segment[0]))
    return (segment[0][0] + _rescale(t, d[0], square), segment[0][1] + _rescale(t, d[1], square))


def _nearest_point(segment, point):
    d = _sub(segment[1], segment[0])
    square = _dot(d, d)
    if square == 0:
        return segment[0]
    t = _dot(d, _sub(point, segment[0]))
    if t < 0:
        return segment[0]
    if t > square:
        return segment[1]
    return (segment[0][0] + _rescale(t, d[0], square), segment[0][1] + _rescale(t, d[1], square))


def _tcoef(segment, point):
    return _dot(_sub(segment[1], segment[0]), _sub(point, segment[0]))


def _common_projection(p, n):
    """commonParallelProjection(): (phần của P, phần của N) hoặc None."""
    projected = (_line_project(p, n[0]), _line_project(p, n[1]))
    t_a, t_b = sorted((0, _tcoef(p, p[1])))
    proj_a, proj_b = sorted((_tcoef(p, projected[0]), _tcoef(p, projected[1])))
    if t_b <= proj_a or t_a >= proj_b:
        return None
    ordered = sorted((0, _tcoef(p, p[1]), _tcoef(p, projected[0]), _tcoef(p, projected[1])))
    d = _sub(p[1], p[0])
    square = _dot(d, d)
    clip = tuple((p[0][0] + _rescale(d[0], t, square), p[0][1] + _rescale(d[1], t, square)) for t in ordered[1:3])
    return clip, (_line_project(n, clip[0]), _line_project(n, clip[1]))


def _nearest_points(first, second):
    """SEG::NearestPoints(): (điểm trên first, điểm trên second, bình phương khoảng cách)."""
    if _segments_meet(first, second):
        return first[0], first[0], 0
    origin = (_nearest_point(second, first[0]), _nearest_point(second, first[1]), _nearest_point(first, second[0]), _nearest_point(first, second[1]))
    on_first = (first[0], first[1], origin[2], origin[3])
    on_second = (origin[0], origin[1], second[0], second[1])
    distance = [_dot(_sub(a, b), _sub(a, b)) for a, b in zip(on_first, on_second)]
    index = min(range(4), key=lambda item: (distance[item], item))
    return on_first[index], on_second[index], distance[index]


# ------------------------------------------------------------------ đồng nằm giữa hai track
def _nm(point):
    return (int(round(point[0] * 1e6)), int(round(point[1] * 1e6)))


def _mm(point):
    return (point[0] / 1e6, point[1] / 1e6)


def _segment_gap(a, b, c, d):
    """Khoảng cách (mm) giữa hai đoạn thẳng ab và cd."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    d1, d2, d3, d4 = side(c, d, a), side(c, d, b), side(a, b, c), side(a, b, d)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)) and (d1 != d2) and (d3 != d4):
        return 0.0
    return min(model.point_segment_distance(a, c, d), model.point_segment_distance(b, c, d),
               model.point_segment_distance(c, a, b), model.point_segment_distance(d, a, b))


def _pad_hit(pad, start, end):
    corners = pad.corners()
    if pad.contains(start) or pad.contains(end):
        return True
    return any(_segment_gap(start, end, one, two) <= 0 for one, two in zip(corners, corners[1:] + corners[:1]))


def _blocked(board, layer, rung, ends, parents):
    """True nếu thanh nối `rung` chạm đồng mà phép lọc excludeSelf của KiCad không bỏ qua.

    ends: bốn đầu mút của đoạn ghép cặp (mm); parents: hai track cha (dict của _tracks).
    """
    start, end = rung
    for pad in board.pads():
        if not pad.on_layer(layer) or not _pad_hit(pad, start, end):
            continue
        if any(pad.contains(parent["a"]) != pad.contains(parent["b"]) for parent in parents):
            continue                                        # track cha đi ra từ chính pad này
        return True
    for via in board.vias:
        if any(math.dist(via["at"], point) <= via["size"] / 2 for point in ends):
            continue
        if model.point_segment_distance(via["at"], start, end) < via["size"] / 2:
            return True
    for segment in board.segments:
        if segment["layer"] != layer or any(segment is parent["source"] for parent in parents):
            continue
        if any(model.point_segment_distance(point, segment["a"], segment["b"]) <= segment["w"] / 2 for point in ends):
            continue                                        # nối trực tiếp vào đoạn ghép cặp
        if _segment_gap(start, end, segment["a"], segment["b"]) < segment["w"] / 2:
            return True
    return False


def _tracks(board, net):
    """(đoạn thẳng, số cung) của một net; chiều dài cung cộng vào tổng nhưng cung không tham gia ghép cặp."""
    straight, arc_length, arcs, pending = [], 0.0, 0, None
    for segment in board.segments:
        if segment["net"] != net:
            continue
        if segment["kind"] == "arc":                       # refkit.board chẻ mỗi cung thành hai dây cung liên tiếp
            if pending is None:
                pending = segment
                continue
            arc_length += _arc_length(pending["a"], pending["b"], segment["b"])
            arcs += 1
            pending = None
            continue
        straight.append({"a": segment["a"], "b": segment["b"], "w": segment["w"], "layer": segment["layer"], "source": segment,
                         "nm": (_nm(segment["a"]), _nm(segment["b"]))})
    return straight, arc_length, arcs


def _arc_length(start, middle, end):
    ax, ay = start
    bx, by = middle
    cx, cy = end
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return math.dist(start, end)
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    radius = math.dist((ux, uy), start)
    return radius * sum(2 * math.asin(min(1.0, math.dist(*chord) / (2 * radius))) for chord in ((start, middle), (middle, end)))


def coupling(board, net_p, net_n, tight=TIGHT_GAP_MM):
    """Phép đo cặp vi sai của DRC KiCad, viết lại bằng Python thuần.

    Trả về {"nets", "len_mm": [P, N], "mismatch_mm", "total_mm": max(P, N), "arcs": số cung bị bỏ qua,
            "sections": [{"layer", "len_mm", "gap_mm", "p": [đầu, cuối], "n": [đầu, cuối]}]   mọi đoạn ghép cặp KiCad chấp nhận,
            "tight_mm": tổng chiều dài các đoạn có khe <= tight, "tight_pct": so với total_mm,
            "gap_mm": khe (làm tròn tới µm) của đoạn dài nhất trong nhóm khe chiếm nhiều chiều dài nhất (None nếu không có), "uncoupled_mm": total_mm - tight_mm}.
    """
    plus, plus_arc, plus_arcs = _tracks(board, net_p)
    minus, minus_arc, minus_arcs = _tracks(board, net_n)
    sections = []
    for track in plus:
        p = track["nm"]
        if _dot(_sub(p[1], p[0]), _sub(p[1], p[0])) <= 2:
            continue
        for other in minus:
            n = other["nm"]
            if other["layer"] != track["layer"] or _dot(_sub(n[1], n[0]), _sub(n[1], n[0])) <= 2 or _lines_meet(p, n):
                continue
            clips = _common_projection(p, n)
            if clips is None:
                continue
            near_p, near_n, square = _nearest_points(*clips)
            gap = math.isqrt(square) - (int(round(track["w"] * 1e6)) + int(round(other["w"] * 1e6))) // 2
            ends = [_mm(point) for clip in clips for point in clip]
            if _blocked(board, track["layer"], (_mm(near_n), _mm(near_p)), ends, (track, other)):
                continue
            sections.append({"layer": track["layer"], "len_mm": _norm(_sub(clips[1][0], clips[1][1])) / 1e6, "gap_mm": gap / 1e6,
                             "p": [list(_mm(point)) for point in clips[0]], "n": [list(_mm(point)) for point in clips[1]]})
    lengths = []
    for tracks, arc in ((plus, plus_arc), (minus, minus_arc)):
        total = 0
        for track in tracks:
            total = int(total + math.dist(*track["nm"]))    # KiCad cộng dồn vào một số nguyên nanomet
        lengths.append(total / 1e6 + arc)
    total = max(lengths)
    measured = {"nets": [net_p, net_n], "len_mm": [round(value, 4) for value in lengths], "mismatch_mm": round(abs(lengths[0] - lengths[1]), 4),
                "total_mm": round(total, 4), "arcs": plus_arcs + minus_arcs, "sections": sections}
    inside = [section for section in sections if section["gap_mm"] <= tight + DRC_EPSILON_NM / 1e6]
    groups = []                                             # gom các đoạn có khe sai khác không quá 0.01 mm: [tổng dài, đoạn dài nhất]
    for section in sorted(inside, key=lambda item: -item["len_mm"]):
        group = next((group for group in groups if abs(group[1]["gap_mm"] - section["gap_mm"]) <= 0.01), None)
        if group is None:
            groups.append([section["len_mm"], section])
        else:
            group[0] += section["len_mm"]
    tight_length = sum(section["len_mm"] for section in inside)
    measured.update({"tight_gap_max_mm": tight, "tight_mm": round(tight_length, 4), "tight_pct": round(100 * tight_length / total, 1) if total else None,
                     "gap_mm": round(max(groups, key=lambda group: group[0])[1]["gap_mm"], 3) if groups else None, "uncoupled_mm": round(total - tight_length, 4)})
    return measured


def uncoupled_within(measured, low, high):
    """Chiều dài không ghép cặp KiCad báo khi luật cho khe trong [low, high] (mm), kể cả dung sai DRC 0.0005 mm."""
    epsilon = DRC_EPSILON_NM / 1e6
    inside = sum(section["len_mm"] for section in measured["sections"] if low - epsilon <= section["gap_mm"] <= high + epsilon)
    return round(measured["total_mm"] - inside, 4)


# ------------------------------------------------------------------ đo bằng DRC của KiCad
PROBE_RULES = """(version 1)
(rule "refkit_pair_coupling"
  (condition "A.inDiffPair('*')")
  (constraint diff_pair_gap (min {low}mm) (max {high}mm))
  (constraint diff_pair_uncoupled (max 0.0001mm)))
(rule "refkit_pair_skew"
  (condition "A.inDiffPair('*')")
  (constraint skew (max 0.0001mm)))
"""
_ACTUAL = re.compile(r"actual (-?[\d.]+) mm")
_NET = re.compile(r"\[([^\]]+)\]")


def probe(pcb, low, high, cli=None, keep=None):
    """Hỏi chính KiCad: {"kicad_cli_version": ..., "pairs": {(P, N): {"uncoupled_mm", "skew_mm", "gap_out": [(khe, vị trí P, vị trí N), ...]}}}.

    gap_out: các đoạn ghép cặp KiCad chấp nhận nhưng có khe ngoài [low, high]. Cặp không có vi phạm diff_pair_uncoupled nghĩa là
    KiCad tính toàn bộ chiều dài của nó là ghép cặp (uncoupled_mm = 0).
    """
    from refkit import drc

    folder = keep or tempfile.mkdtemp(prefix="refkit_pair_")
    os.makedirs(folder, exist_ok=True)
    copy = os.path.join(folder, "probe.kicad_pcb")
    shutil.copyfile(pcb, copy)
    project = os.path.splitext(pcb)[0] + ".kicad_pro"
    if os.path.exists(project):
        shutil.copyfile(project, os.path.join(folder, "probe.kicad_pro"))
    with open(os.path.join(folder, "probe.kicad_dru"), "w", encoding="utf-8") as handle:
        handle.write(PROBE_RULES.format(low=low, high=high))
    report, meta = drc.run(copy, os.path.join(folder, "probe.drc.json"), cli)
    out = {pair: {"uncoupled_mm": 0.0, "skew_mm": 0.0, "gap_out": set()} for pair in pairs_by_name(model.Board(pcb))}
    for item in report.get("violations", []):
        kind = item.get("type")
        if kind not in ("diff_pair_uncoupled_length_too_long", "diff_pair_gap_out_of_range", "skew_out_of_range"):
            continue
        entries = item.get("items", [])
        nets = {name for entry in entries for name in _NET.findall(entry.get("description", ""))}
        actual = _ACTUAL.search(item.get("description", ""))
        for pair, values in out.items():
            if not nets & set(pair) or not actual:
                continue
            if kind == "diff_pair_uncoupled_length_too_long":
                values["uncoupled_mm"] = float(actual[1])
            elif kind == "skew_out_of_range":
                values["skew_mm"] = float(actual[1])
            else:                                           # KiCad báo mỗi đoạn hai lần (một lần cho mỗi khoá luật): gộp bằng set
                values["gap_out"].add((float(actual[1]),) + tuple((entry["pos"]["x"], entry["pos"]["y"]) for entry in entries))
    for values in out.values():
        values["gap_out"] = sorted(values["gap_out"])
    if keep is None:
        shutil.rmtree(folder, ignore_errors=True)
    return {"kicad_cli_version": meta["kicad_cli_version"], "pairs": out}


# ------------------------------------------------------------------ bản ghi pairs.json
def _wide(measured):
    return [section for section in measured["sections"] if section["gap_mm"] > measured["tight_gap_max_mm"] + DRC_EPSILON_NM / 1e6]


def measure_board(board, extra=(), tight=TIGHT_GAP_MM):
    """Đo mọi cặp KiCad nhận theo tên, cộng các cặp gọi đích danh trong `extra`."""
    named = pairs_by_name(board)
    out = []
    for pair in named + [tuple(pair) for pair in extra if tuple(pair) not in named]:
        measured = coupling(board, *pair, tight=tight)
        measured["kicad_recognises"] = pair in named
        out.append(measured)
    return out


def record(pcb, extra=(), tight=TIGHT_GAP_MM, kicad=False, cli=None):
    """Nội dung pairs.json của một board; kicad=True thì hỏi thêm DRC của KiCad và ghi cạnh số đo Python."""
    board = model.Board(pcb)
    out = {"pcb": os.path.basename(pcb), "pcb_sha256": board.sha256, "tight_gap_max_mm": tight, "pairs": measure_board(board, extra, tight)}
    if kicad and any(item["kicad_recognises"] for item in out["pairs"]):
        asked = probe(pcb, 0, tight, cli)
        out["kicad_cli_version"] = asked["kicad_cli_version"]
        for item in out["pairs"]:
            said = asked["pairs"].get(tuple(item["nets"]))
            if said is not None:
                item["kicad"] = {"uncoupled_mm": said["uncoupled_mm"], "skew_mm": said["skew_mm"], "wide_sections": len(said["gap_out"])}
    return out


def disagreements(item):
    """Chỗ phép đo Python của một cặp khác con số DRC của KiCad ghi kèm (rỗng = khớp)."""
    said = item.get("kicad")
    if said is None:
        return []
    out = []
    if abs(said["uncoupled_mm"] - item["uncoupled_mm"]) > 0.002:
        out.append(f"không ghép cặp: KiCad {said['uncoupled_mm']} mm, Python {item['uncoupled_mm']} mm")
    if said["wide_sections"] != len(_wide(item)):
        out.append(f"số đoạn khe rộng: KiCad {said['wide_sections']}, Python {len(_wide(item))}")
    return out


def verify(pcb, saved):
    """So pairs.json đã lưu với board hiện tại (Python thuần): trả về danh sách điều không khớp."""
    board = model.Board(pcb)
    if saved.get("pcb_sha256") != board.sha256:
        return ["pairs.json không thuộc board này (SHA256 khác): chạy lại python -m refkit.diffpair <board> --kicad --json pairs.json"]
    problems = []
    fresh = {tuple(item["nets"]): item for item in measure_board(board, [item["nets"] for item in saved["pairs"]], saved["tight_gap_max_mm"])}
    for item in saved["pairs"]:
        name = "/".join(item["nets"])
        now = fresh[tuple(item["nets"])]
        for key in ("mismatch_mm", "total_mm", "tight_mm", "uncoupled_mm"):
            if abs(now[key] - item[key]) > 2e-4:
                problems.append(f"{name}: {key} đã lưu {item[key]}, đo lại {now[key]}")
        if item["kicad_recognises"] and "kicad" not in item:
            problems.append(f"{name}: chưa có số đo của DRC KiCad (chạy với --kicad)")
        problems += [f"{name}: {text}" for text in disagreements({**now, "kicad": item["kicad"]})] if "kicad" in item else []
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb")
    parser.add_argument("--pair", nargs=2, metavar=("P", "N"), action="append", help="đo thêm một cặp gọi đích danh")
    parser.add_argument("--tight", type=float, default=TIGHT_GAP_MM, help="khe lớn nhất còn gọi là đi cặp (mm)")
    parser.add_argument("--kicad", action="store_true", help="đo cả bằng kicad-cli (luật dò: khe 0..--tight) và so với phép đo Python thuần")
    parser.add_argument("--kicad-cli")
    parser.add_argument("--json", help="ghi bản ghi pairs.json")
    args = parser.parse_args()
    result = record(args.pcb, args.pair or [], args.tight, args.kicad, args.kicad_cli)
    if not result["pairs"]:
        print("không có cặp nào KiCad nhận ra theo tên net (…+/…- hoặc …P/…N); dùng --pair P N để đo một cặp gọi đích danh")
    disagree = 0
    for item in result["pairs"]:
        print(f"{item['nets'][0]} / {item['nets'][1]}: dài {item['len_mm'][0]} / {item['len_mm'][1]} mm, lệch {item['mismatch_mm']} mm" +
              ("" if item["kicad_recognises"] else "   (KiCad không coi là cặp: tên net không có hậu tố +/- hay P/N)"))
        if item["gap_mm"] is None:
            print(f"   không có đoạn nào đi cặp với khe <= {args.tight} mm")
        else:
            print(f"   đi cặp {item['tight_mm']} / {item['total_mm']} mm ({item['tight_pct']} %), khe chính {item['gap_mm']} mm; không ghép cặp {item['uncoupled_mm']} mm")
        if _wide(item):
            print(f"   song song nhưng xa nhau (khe mm): {sorted({section['gap_mm'] for section in _wide(item)})}")
        if item["arcs"]:
            print(f"   {item['arcs']} cung tròn chỉ được cộng vào chiều dài, chưa xét ghép cặp")
        if "kicad" in item:
            wrong = disagreements(item)
            disagree += 1 if wrong else 0
            print(f"   KiCad DRC ({result['kicad_cli_version']}): không ghép cặp {item['kicad']['uncoupled_mm']} mm, {item['kicad']['wide_sections']} đoạn khe rộng, "
                  f"skew {item['kicad']['skew_mm']} mm -> " + ("khớp với phép đo Python" if not wrong else "KHÔNG khớp: " + "; ".join(wrong)))
    if args.json:
        with open(args.json, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(result, ensure_ascii=False, indent=1) + "\n")
    sys.exit(1 if disagree else 0)


if __name__ == "__main__":
    main()
