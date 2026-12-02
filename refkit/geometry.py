"""Kiểm hình học từng net và tô sáng net để soát bằng mắt.

DRC chỉ nói board có vi phạm luật hay không; điểm số chỉ đo vài đại lượng. Cả hai đều không thấy những chỗ đi dây
vụng: đoạn lệch vài độ khỏi phương ngang/dọc/45°, mẩu track dài 0.05 mm, track vẽ đè lên chính nó, đầu track dừng lệch
tâm pad. Những lỗi đó lộ ra ngay khi tô sáng từng net lên mà nhìn. Module này làm đúng việc đó (Python thuần; chỉ phần
vẽ ảnh cần Pillow):

    python -m refkit.geometry board.kicad_pcb                    # bảng kiểm, in JSON; mã thoát 1 nếu còn lỗi chặn
    python -m refkit.geometry board.kicad_pcb --sheet nets.png   # mỗi net một ô, net đó tô sáng, lỗi khoanh đỏ
    python -m refkit.geometry board.kicad_pcb --net EN --png en.png
    python -m refkit.geometry board.kicad_pcb --overview all.png  # cả board, mỗi net một màu
    python -m refkit.geometry "refdesigns/*/board.kicad_pcb"      # nhiều board: mỗi board một dòng (cổng kiểm của CI)

Các phép kiểm (mỗi mục là danh sách vị trí, rỗng là sạch).

Lỗi chặn (BLOCKING) - thiết kế tham chiếu phải bằng 0:
  off_angle       đoạn track không nằm trên bội số của 45° (lệch quá 0.5°)
  sliver          đoạn track ngắn hơn 0.12 mm
  retrace         hai đoạn cùng net, cùng lớp, đi đè lên nhau
  acute_bend      một tuyến gập lại với góc trong nhỏ hơn 90° tại điểm chỉ có hai đoạn gặp nhau (bỏ qua điểm nằm trong pad cùng net)
  off_centre      track chạm pad cùng net nhưng không đoạn nào đi qua tâm pad (cách tâm hơn 0.06 mm), hoặc đầu track dừng lệch tâm
  loose_end       đầu track không nằm ở tâm pad, tâm via hay trên trục một đoạn khác
  via_on_pad      via đè lên pad dán cùng net (thiếc chảy vào lỗ khi hàn) hoặc đồng của via cách pad dưới 0.1 mm (không còn chỗ cho dải solder mask)
  pad_entry       track vào/ra pad chữ nhật không vuông góc với mép pad (diagonal), không nằm trên trục pad (off_axis), hoặc đồng của một đoạn
                  lấn vào pad mà trục đoạn đó không đi vào pad (grazes: chỗ gập đầu tiên nằm sát mép pad hơn nửa bề rộng track).
                  Pad tròn được vào theo hướng bất kỳ, miễn là qua tâm. Pad ô-van (hai cạnh khác nhau) phải được cắt bằng đoạn song song với một
                  trục của pad (không cắt chéo), vị trí tuỳ ý. Mép pad chữ nhật dài từ 1.4 mm (và từ 3 lần bề rộng track) được vào vuông góc
                  lệch trục nếu cả bề rộng track nằm trong mép, cách hai đầu mép 0.1 mm.

Chỉ để xem xét (không chặn):
  acute_branch    nhánh tách khỏi một đường đi tiếp với góc trong nhỏ hơn 90° (điểm có từ ba đoạn trở lên, hoặc chữ T)
  wider_than_pad  track đi dọc trục pad dán nhưng rộng hơn bề ngang của pad
  loop            net có vòng kín bằng track (hai đường đồng song song giữa cùng hai điểm)
"""
import argparse
import collections
import glob
import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model

BLOCKING = ("off_angle", "sliver", "retrace", "acute_bend", "off_centre", "loose_end", "via_on_pad", "pad_entry")
REVIEW = ("acute_branch", "wider_than_pad", "loop")
CHECKS = BLOCKING + REVIEW
ANGLE_TOLERANCE_DEG = 0.5
SLIVER_MM = 0.12
CENTRE_MM = 0.06
ENTRY_SKEW_DEG = 1.0      # track cắt mép pad lệch khỏi phương vuông góc quá chừng này là vào chéo
LONG_EDGE_MM = 1.4        # mép pad dài từ đây trở lên (và ít nhất 3 lần bề rộng track) thì được vào vuông góc lệch trục
EDGE_MARGIN_MM = 0.1      # khi vào lệch trục trên mép dài: mép track phải cách hai đầu mép pad ít nhất chừng này
GRAZE_MM = 0.005          # đồng của track lấn vào pad nhiều hơn chừng này mà trục track không đi vào pad: sượt pad (0.005 là sai số làm tròn)
VIA_PAD_GAP_MM = 0.1      # đồng của via phải cách pad dán cùng net ít nhất chừng này: chỗ cho dải solder mask giữa pad và via


def _key(point, layer):
    return (round(point[0], 3), round(point[1], 3), layer)


def _direction(start, end):
    length = math.dist(start, end)
    if length < 1e-9:
        return (0.0, 0.0)
    return ((end[0] - start[0]) / length, (end[1] - start[1]) / length)


def _interior(first, second):
    return math.degrees(math.acos(max(-1.0, min(1.0, first[0] * second[0] + first[1] * second[1]))))


def _local(pad, point):
    """Toạ độ của `point` trong hệ của pad (gốc ở tâm pad, trục theo cạnh pad)."""
    return model.rotate(point[0] - pad.at[0], point[1] - pad.at[1], -pad.angle)


def _crosses(pad, start, end):
    """Đoạn start-end có đi qua hình chữ nhật của pad không (Liang-Barsky trong hệ của pad)."""
    (x0, y0), (x1, y1) = _local(pad, start), _local(pad, end)
    half_w, half_h = pad.size[0] / 2, pad.size[1] / 2
    enter, leave = 0.0, 1.0
    for step, room in ((x0 - x1, x0 + half_w), (x1 - x0, half_w - x0), (y0 - y1, y0 + half_h), (y1 - y0, half_h - y0)):
        if abs(step) < 1e-12:
            if room < 0:
                return False
            continue
        t = room / step
        if step < 0:
            enter = max(enter, t)
        else:
            leave = min(leave, t)
    return enter <= leave


def _crossings(pad, start, end):
    """Các chỗ đoạn start-end cắt mép hình chữ nhật của pad: [(điểm trong hệ pad, hướng đơn vị trong hệ pad, tên mép)]."""
    (x0, y0), (x1, y1) = _local(pad, start), _local(pad, end)
    half_w, half_h = pad.size[0] / 2, pad.size[1] / 2
    length = math.hypot(x1 - x0, y1 - y0)
    if length < 1e-9:
        return []
    unit = ((x1 - x0) / length, (y1 - y0) / length)
    out = []
    for edge, axis, value, limit in (("W", 0, -half_w, half_h), ("E", 0, half_w, half_h), ("N", 1, -half_h, half_w), ("S", 1, half_h, half_w)):
        a, b = (x0, x1) if axis == 0 else (y0, y1)
        if abs(b - a) < 1e-9:                             # song song với mép này
            continue
        t = (value - a) / (b - a)
        slack = 1e-6 / length                             # đầu mút nằm đúng trên mép (chỗ gập ngay tại mép pad) cũng là một lần cắt
        if not -slack <= t <= 1 + slack:
            continue
        t = min(1.0, max(0.0, t))
        along = (y0 + t * (y1 - y0)) if axis == 0 else (x0 + t * (x1 - x0))
        if abs(along) <= limit + 1e-6:
            point = (x0 + t * (x1 - x0), y0 + t * (y1 - y0))
            if not any(math.dist(point, other[0]) < 1e-6 for other in out):       # đi qua đúng góc pad: chỉ tính một lần
                out.append((point, unit, edge, along))
    return out


def _gap_to_pad(pad, point):
    """Khoảng cách từ `point` tới hình chữ nhật của pad (0 nếu nằm trong pad)."""
    x, y = _local(pad, point)
    return math.hypot(max(abs(x) - pad.size[0] / 2, 0.0), max(abs(y) - pad.size[1] / 2, 0.0))


def _segment_gap_to_pad(pad, start, end):
    """Khoảng cách từ trục đoạn start-end tới hình chữ nhật của pad (0 nếu trục đoạn đi vào pad)."""
    if _crosses(pad, start, end):
        return 0.0
    first, second = _local(pad, start), _local(pad, end)
    half_w, half_h = pad.size[0] / 2, pad.size[1] / 2
    corners = ((-half_w, -half_h), (half_w, -half_h), (half_w, half_h), (-half_w, half_h))
    return min([_gap_to_pad(pad, start), _gap_to_pad(pad, end)] + [model.point_segment_distance(corner, first, second) for corner in corners])


def _entry_fault(pad, segment):
    """Các chỗ một đoạn track vào/ra pad chữ nhật không đạt: [(kiểu, điểm trong hệ pad, mép, độ lệch góc, độ lệch trục)].

    Đạt: trục track cắt mép pad vuông góc và đúng trục pad. Mép dài (>= LONG_EDGE_MM và >= 3 lần bề rộng track) được vào
    vuông góc lệch trục, miễn là cả bề rộng track nằm trong mép và cách hai đầu mép EDGE_MARGIN_MM.
    """
    faults = []
    crossings = _crossings(pad, segment["a"], segment["b"])
    for point, unit, edge, along in crossings:
        edge_length = pad.size[1] if edge in ("W", "E") else pad.size[0]
        parallel = abs(unit[1]) if edge in ("W", "E") else abs(unit[0])
        skew = math.degrees(math.asin(min(1.0, parallel)))
        if skew > ENTRY_SKEW_DEG:
            faults.append(("diagonal", point, edge, skew, abs(along)))
        elif abs(along) > CENTRE_MM:
            roomy = edge_length >= max(LONG_EDGE_MM, 3 * segment["w"]) and abs(along) + segment["w"] / 2 <= edge_length / 2 - EDGE_MARGIN_MM + 1e-6
            if not roomy:
                faults.append(("off_axis", point, edge, skew, abs(along)))
    if not crossings:
        gap = _segment_gap_to_pad(pad, segment["a"], segment["b"])
        if 1e-6 < gap < segment["w"] / 2 - GRAZE_MM:
            first, second = _local(pad, segment["a"]), _local(pad, segment["b"])
            middle = ((first[0] + second[0]) / 2, (first[1] + second[1]) / 2)
            nearest = min((first, second, middle), key=lambda point: math.hypot(max(abs(point[0]) - pad.size[0] / 2, 0.0), max(abs(point[1]) - pad.size[1] / 2, 0.0)))
            faults.append(("grazes", nearest, "-", 0.0, round(segment["w"] / 2 - gap, 3)))
    return faults


def _is_round(pad):
    """Pad tròn (kể cả ô-van có hai cạnh bằng nhau): vào theo hướng nào cũng như nhau."""
    return pad.shape == "circle" or (pad.shape == "oval" and abs(pad.size[0] - pad.size[1]) < 1e-6)


def _oval_core(pad):
    """Pad ô-van trong hệ của pad: hai đầu mút đường tâm và bán kính (pad là mọi điểm cách đường tâm không quá bán kính)."""
    half_w, half_h = pad.size[0] / 2, pad.size[1] / 2
    radius = min(half_w, half_h)
    if half_w >= half_h:
        return (-(half_w - radius), 0.0), (half_w - radius, 0.0), radius
    return (0.0, -(half_h - radius)), (0.0, half_h - radius), radius


def _segments_distance(first_a, first_b, second_a, second_b):
    """Khoảng cách nhỏ nhất giữa hai đoạn thẳng (0 nếu cắt nhau)."""
    def side(origin, target, point):
        return (target[0] - origin[0]) * (point[1] - origin[1]) - (target[1] - origin[1]) * (point[0] - origin[0])

    if (side(first_a, first_b, second_a) * side(first_a, first_b, second_b) < 0
            and side(second_a, second_b, first_a) * side(second_a, second_b, first_b) < 0):
        return 0.0
    return min(model.point_segment_distance(first_a, second_a, second_b), model.point_segment_distance(first_b, second_a, second_b),
               model.point_segment_distance(second_a, first_a, first_b), model.point_segment_distance(second_b, first_a, first_b))


def _oval_crossing(pad, segment):
    """Đoạn track cắt đường bao pad ô-van: (số lần cắt, độ lệch góc so với trục pad gần nhất, điểm trong hệ pad); None nếu không cắt."""
    first, second = _local(pad, segment["a"]), _local(pad, segment["b"])
    core_a, core_b, radius = _oval_core(pad)
    inside = [model.point_segment_distance(point, core_a, core_b) <= radius + 1e-6 for point in (first, second)]
    if all(inside) or _segments_distance(first, second, core_a, core_b) > radius - 1e-6:
        return None                                       # nằm gọn trong pad, hoặc trục đoạn không chạm pad
    unit = _direction(first, second)
    skew = math.degrees(math.asin(min(1.0, min(abs(unit[0]), abs(unit[1])))))
    point = first if inside[0] else second if inside[1] else ((first[0] + second[0]) / 2, (first[1] + second[1]) / 2)
    return (1 if any(inside) else 2), skew, point


def _rounded(point):
    return [round(value, 3) for value in point]


def _loops(segments, pads, vias):
    """Số vòng kín độc lập trong đồ thị track của một net (pad và via gộp thành một nút)."""
    pieces = []
    for segment in segments:
        start, end = segment["a"], segment["b"]
        length = math.dist(start, end)
        cuts = {0.0, 1.0}
        for other in segments:
            if other is segment or other["layer"] != segment["layer"]:
                continue
            for point in (other["a"], other["b"]):
                if model.point_segment_distance(point, start, end) > 0.01:
                    continue
                t = ((point[0] - start[0]) * (end[0] - start[0]) + (point[1] - start[1]) * (end[1] - start[1])) / (length * length)
                if 0.01 / length < t < 1 - 0.01 / length:
                    cuts.add(round(t, 6))
        ordered = sorted(cuts)
        for first, second in zip(ordered, ordered[1:]):
            pieces.append((_key((start[0] + first * (end[0] - start[0]), start[1] + first * (end[1] - start[1])), segment["layer"]),
                           _key((start[0] + second * (end[0] - start[0]), start[1] + second * (end[1] - start[1])), segment["layer"])))
    parent = {}

    def find(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(first, second):
        parent[find(first)] = find(second)

    nodes = {node for piece in pieces for node in piece}
    for pad in pads:
        inside = [node for node in nodes if pad.on_layer(node[2]) and pad.contains((node[0], node[1]))]
        for node in inside[1:]:
            union(inside[0], node)
    for via in vias:
        at = [node for node in nodes if math.dist((node[0], node[1]), via["at"]) < 0.01]
        for node in at[1:]:
            union(at[0], node)
    edges = [(find(first), find(second)) for first, second in pieces if find(first) != find(second)]
    vertices = {node for edge in edges for node in edge}
    group = {node: node for node in vertices}

    def root(node):
        while group[node] != node:
            group[node] = group[group[node]]
            node = group[node]
        return node

    for first, second in edges:
        group[root(first)] = root(second)
    components = len({root(node) for node in vertices})
    return len(edges) - len(vertices) + components


def audit(board):
    """board: refkit.board.Board. Trả về {tên phép kiểm: [mục, ...]}."""
    found = {name: [] for name in CHECKS}
    by_net = collections.defaultdict(list)
    for segment in board.segments:
        if math.dist(segment["a"], segment["b"]) > 1e-6:
            by_net[segment["net"]].append(segment)
    pads_by_net = collections.defaultdict(list)
    for pad in board.pads():
        pads_by_net[pad.net].append(pad)
    vias_by_net = collections.defaultdict(list)
    for via in board.vias:
        vias_by_net[via["net"]].append(via)

    for net, vias in sorted(vias_by_net.items()):
        for via in vias:
            for pad in pads_by_net.get(net, []):
                if pad.through:
                    continue
                gap = _gap_to_pad(pad, via["at"]) - via["size"] / 2           # âm: via đè lên pad
                if gap < VIA_PAD_GAP_MM - 1e-6:
                    found["via_on_pad"].append({"net": net, "pad": pad.name, "at": _rounded(via["at"]), "gap_mm": round(gap, 3)})

    for net, segments in sorted(by_net.items()):
        pads, vias = pads_by_net.get(net, []), vias_by_net.get(net, [])
        usage = collections.defaultdict(list)          # điểm -> [(đoạn, đầu kia)]
        for segment in segments:
            length = math.dist(segment["a"], segment["b"])
            if segment["kind"] == "segment":
                angle = math.degrees(math.atan2(segment["b"][1] - segment["a"][1], segment["b"][0] - segment["a"][0])) % 45.0
                off = min(angle, 45.0 - angle)
                if off > ANGLE_TOLERANCE_DEG:
                    found["off_angle"].append({"net": net, "at": _rounded(segment["a"]), "to": _rounded(segment["b"]), "length_mm": round(length, 2), "off_deg": round(off, 1)})
                if length < SLIVER_MM:
                    found["sliver"].append({"net": net, "at": _rounded(segment["a"]), "length_mm": round(length, 3)})
            if length < 0.002:                         # ngắn hơn bước làm tròn toạ độ: đã báo ở sliver, không xét góc
                continue
            usage[_key(segment["a"], segment["layer"])].append((segment, segment["b"]))
            usage[_key(segment["b"], segment["layer"])].append((segment, segment["a"]))

        for (x, y, layer), members in usage.items():
            # Góc nhọn nằm gọn trong pad cùng net không phải là góc nhọn của đồng: pad phủ kín chỗ đó.
            in_pad = any(pad.on_layer(layer) and pad.contains((x, y)) for pad in pads)
            for i in range(len(members)):
                for j in range(i + 1, len(members)):
                    first, second = _direction((x, y), members[i][1]), _direction((x, y), members[j][1])
                    interior = _interior(first, second)
                    if interior < 1.0:
                        found["retrace"].append({"net": net, "at": [x, y]})
                    elif interior < 89.0 and not in_pad:
                        kind = "acute_bend" if len(members) == 2 else "acute_branch"
                        found[kind].append({"net": net, "at": [x, y], "angle_deg": round(interior, 1)})
            if len(members) == 1 and not in_pad:           # đầu track cắm vào GIỮA một đoạn khác: nhánh chữ T
                segment, far = members[0]
                for other in segments:
                    if other is segment or other["layer"] != layer:
                        continue
                    if min(math.dist((x, y), other["a"]), math.dist((x, y), other["b"])) < 0.01:
                        continue
                    if model.point_segment_distance((x, y), other["a"], other["b"]) > 0.01:
                        continue
                    branch = _direction((x, y), far)
                    interior = min(_interior(branch, _direction((x, y), other["a"])), _interior(branch, _direction((x, y), other["b"])))
                    if interior < 89.0:
                        found["acute_branch"].append({"net": net, "at": [x, y], "angle_deg": round(interior, 1)})

        for index, segment in enumerate(segments):       # đè lên nhau mà không chung đầu mút
            for other in segments[index + 1:]:
                if other["layer"] != segment["layer"]:
                    continue
                first, second = _direction(segment["a"], segment["b"]), _direction(other["a"], other["b"])
                if abs(first[0] * second[1] - first[1] * second[0]) > 1e-3:
                    continue
                if model.point_segment_distance(other["a"], segment["a"], segment["b"]) > 1e-3:
                    continue
                span = sorted((point[0] - segment["a"][0]) * first[0] + (point[1] - segment["a"][1]) * first[1] for point in (other["a"], other["b"]))
                overlap = min(span[1], math.dist(segment["a"], segment["b"])) - max(span[0], 0.0)
                if overlap > 0.02:
                    found["retrace"].append({"net": net, "at": _rounded(other["a"]), "overlap_mm": round(overlap, 2)})

        reported = set()                                  # pad đã báo lệch tâm
        for segment in segments:                          # đầu cuối của track
            for name in ("a", "b"):
                point = segment[name]
                if len(usage[_key(point, segment["layer"])]) != 1:
                    continue
                if any(math.dist(point, via["at"]) < 0.01 for via in vias):
                    continue
                if any(other is not segment and other["layer"] == segment["layer"]
                       and model.point_segment_distance(point, other["a"], other["b"]) < 0.01 for other in segments):
                    continue
                home = next((pad for pad in pads if pad.on_layer(segment["layer"]) and pad.contains(point)), None)
                if home is None:
                    found["loose_end"].append({"net": net, "at": _rounded(point)})
                elif math.dist(point, home.at) > CENTRE_MM:
                    reported.add(id(home))
                    found["off_centre"].append({"net": net, "pad": home.name, "at": _rounded(point), "offset_mm": round(math.dist(point, home.at), 2)})

        for pad in pads:                                  # track chạm pad nhưng không qua tâm; track rộng hơn pad
            touching = [segment for segment in segments if pad.on_layer(segment["layer"]) and _crosses(pad, segment["a"], segment["b"])]
            if not touching:
                continue
            nearest = min(model.point_segment_distance(pad.at, segment["a"], segment["b"]) for segment in touching)
            if nearest > CENTRE_MM and id(pad) not in reported:
                found["off_centre"].append({"net": net, "pad": pad.name, "at": _rounded(pad.at), "offset_mm": round(nearest, 2)})
            if pad.through:
                continue
            for segment in touching:
                if model.point_segment_distance(pad.at, segment["a"], segment["b"]) > CENTRE_MM:
                    continue
                along = _direction(_local(pad, segment["a"]), _local(pad, segment["b"]))
                if abs(along[1]) < 0.1:
                    across = pad.size[1]
                elif abs(along[0]) < 0.1:
                    across = pad.size[0]
                else:                                     # đi chéo qua tâm: dây cung vuông góc với track tại tâm pad
                    across = min(pad.size) * math.sqrt(2)
                if segment["w"] > across + 0.02:
                    found["wider_than_pad"].append({"net": net, "pad": pad.name, "at": _rounded(pad.at), "track_mm": segment["w"], "pad_mm": round(across, 3)})

        for pad in pads:                                  # cách track cắt mép pad chữ nhật: phải vuông góc với mép và nằm trên trục pad
            if _is_round(pad):
                continue
            for segment in segments:
                if not pad.on_layer(segment["layer"]):
                    continue
                if pad.shape == "oval":                    # pad ô-van: chỉ cấm cắt chéo
                    crossing = _oval_crossing(pad, segment)
                    if crossing and crossing[1] > ENTRY_SKEW_DEG:
                        back = model.rotate(crossing[2][0], crossing[2][1], pad.angle)
                        found["pad_entry"].append({"net": net, "pad": pad.name, "at": _rounded((pad.at[0] + back[0], pad.at[1] + back[1])), "how": "diagonal",
                                                   "edge": "oval", "skew_deg": round(crossing[1], 1), "off_axis_mm": 0.0})
                    continue
                for how, point, edge, skew, offset in _entry_fault(pad, segment):
                    back = model.rotate(point[0], point[1], pad.angle)
                    found["pad_entry"].append({"net": net, "pad": pad.name, "at": _rounded((pad.at[0] + back[0], pad.at[1] + back[1])), "how": how, "edge": edge,
                                               "skew_deg": round(skew, 1), "off_axis_mm": round(offset, 3)})

        cycles = _loops(segments, pads, vias)
        if cycles > 0:
            found["loop"].append({"net": net, "cycles": cycles, "at": _rounded(segments[0]["a"])})

    unique = {}
    for name, items in found.items():
        seen, kept = set(), []
        for item in items:
            marker = json.dumps(item, sort_keys=True)
            if marker not in seen:
                seen.add(marker)
                kept.append(item)
        unique[name] = kept
    return unique


def summary(found):
    return {name: len(found[name]) for name in CHECKS}


def entry_stats(board, found=None):
    """Mẫu số cho pad_entry: số chỗ trục track cắt mép pad chữ nhật hoặc ô-van cùng net và tỉ lệ chỗ đạt (vuông góc, đúng trục; pad ô-van: không cắt chéo).

    Trả về {"crossings", "diagonal", "off_axis", "grazes", "clean_pct"}; clean_pct là None khi không có chỗ cắt nào.
    """
    found = found or audit(board)
    pads_by_net = collections.defaultdict(list)
    for pad in board.pads():
        if not _is_round(pad):
            pads_by_net[pad.net].append(pad)
    seen = set()
    ovals = 0
    for segment in board.segments:
        if math.dist(segment["a"], segment["b"]) <= 1e-6:
            continue
        for pad in pads_by_net.get(segment["net"], []):
            if not pad.on_layer(segment["layer"]):
                continue
            if pad.shape == "oval":
                crossing = _oval_crossing(pad, segment)
                ovals += crossing[0] if crossing else 0
                continue
            for point, unit, edge, _ in _crossings(pad, segment["a"], segment["b"]):
                seen.add((id(pad), edge, round(point[0], 3), round(point[1], 3), round(abs(unit[0]), 3), round(abs(unit[1]), 3)))
    kinds = collections.Counter(item["how"] for item in found["pad_entry"])
    crossings = len(seen) + ovals
    faulty = min(crossings, kinds["diagonal"] + kinds["off_axis"])
    return {"crossings": crossings, "diagonal": kinds["diagonal"], "off_axis": kinds["off_axis"], "grazes": kinds["grazes"],
            "clean_pct": round(100.0 * (crossings - faulty) / crossings, 1) if crossings else None}


def blocking(found):
    return sum(len(found[name]) for name in BLOCKING)


def _paint_pad(draw, px, pad, colour, scale, background=(16, 22, 28)):
    """Vẽ một pad đúng hình: tròn, ô-van (hai nửa đường tròn nối bằng đoạn thẳng) hay chữ nhật; lỗ khoan tô màu nền."""
    if _is_round(pad):
        centre, radius = px(pad.at), pad.size[0] * scale / 2
        draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], fill=colour)
    elif pad.shape == "oval":
        core_a, core_b, radius = _oval_core(pad)
        ends = []
        for point in (core_a, core_b):
            offset = model.rotate(point[0], point[1], pad.angle)
            ends.append(px((pad.at[0] + offset[0], pad.at[1] + offset[1])))
        reach = radius * scale
        draw.line(ends, fill=colour, width=max(1, int(round(2 * reach))))
        for centre in ends:
            draw.ellipse([centre[0] - reach, centre[1] - reach, centre[0] + reach, centre[1] + reach], fill=colour)
    else:
        draw.polygon([px(corner) for corner in pad.corners()], fill=colour)
    if pad.drill:
        centre, radius = px(pad.at), pad.drill * scale / 2
        draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], fill=background)


def render(board, highlight=None, scale=40, margin=1.0, marks=None):
    """Ảnh board: mọi đồng màu xám, net `highlight` tô sáng (F.Cu vàng, B.Cu xanh lơ); `marks` khoanh đỏ. Cần Pillow.

    marks: kết quả của audit() (khoanh mọi lỗi chặn của net đang tô sáng, hoặc của cả board khi highlight=None).
    """
    from PIL import Image, ImageDraw
    xs = [point[0] for segment in board.segments for point in (segment["a"], segment["b"])] + [pad.at[0] for pad in board.pads()]
    ys = [point[1] for segment in board.segments for point in (segment["a"], segment["b"])] + [pad.at[1] for pad in board.pads()]
    outline = getattr(board, "outline", None)        # (x0, y0, x1, y1) của Edge.Cuts
    if outline and len(outline) == 4:
        xs += [outline[0], outline[2]]
        ys += [outline[1], outline[3]]
    left, top = min(xs) - margin, min(ys) - margin
    width, height = int((max(xs) + margin - left) * scale), int((max(ys) + margin - top) * scale)
    picture = Image.new("RGB", (width, height), (16, 22, 28))
    draw = ImageDraw.Draw(picture)

    def px(point):
        return ((point[0] - left) * scale, (point[1] - top) * scale)

    def paint(lit):
        for pad in board.pads():
            if (pad.net == highlight) != lit:
                continue
            _paint_pad(draw, px, pad, (255, 214, 64) if lit else (74, 84, 96), scale)
        for segment in board.segments:
            if (segment["net"] == highlight) != lit:
                continue
            if lit:
                colour = (255, 240, 150) if segment["layer"] == "F.Cu" else (64, 200, 255)
            else:
                colour = (96, 104, 114) if segment["layer"] == "F.Cu" else (58, 76, 98)
            start, end = px(segment["a"]), px(segment["b"])
            thickness = max(1, int(segment["w"] * scale))
            draw.line([start, end], fill=colour, width=thickness)
            for centre in (start, end):
                draw.ellipse([centre[0] - thickness / 2, centre[1] - thickness / 2, centre[0] + thickness / 2, centre[1] + thickness / 2], fill=colour)
        for via in board.vias:
            if (via["net"] == highlight) != lit:
                continue
            centre, radius = px(via["at"]), via["size"] * scale / 2
            draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], fill=(255, 255, 255) if lit else (150, 156, 164))
            draw.ellipse([centre[0] - radius / 2, centre[1] - radius / 2, centre[0] + radius / 2, centre[1] + radius / 2], fill=(16, 22, 28))

    if outline and len(outline) == 4:
        draw.rectangle([px((outline[0], outline[1])), px((outline[2], outline[3]))], outline=(214, 204, 60), width=2)
    paint(False)
    if highlight is not None:
        paint(True)
    for name in BLOCKING if marks else ():
        for item in marks[name]:
            if highlight is not None and item["net"] != highlight:
                continue
            centre, radius = px(item["at"]), max(8.0, 0.45 * scale)
            draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], outline=(255, 64, 64), width=max(2, int(scale / 14)))
    return picture


PALETTE = ((255, 99, 71), (64, 200, 255), (255, 214, 64), (120, 220, 120), (230, 130, 255), (255, 160, 60), (90, 160, 255), (250, 120, 170),
           (160, 230, 220), (200, 200, 90), (190, 150, 255), (255, 190, 150))


def overview(board, scale=40, margin=1.0, skip=("GND",), marks=None):
    """Ảnh cả board, mỗi net một màu (GND xám); track B.Cu cùng màu nhưng tối hơn. Dùng để soát nhanh hình dạng mọi net cùng lúc."""
    from PIL import Image, ImageDraw
    xs = [point[0] for segment in board.segments for point in (segment["a"], segment["b"])] + [pad.at[0] for pad in board.pads()]
    ys = [point[1] for segment in board.segments for point in (segment["a"], segment["b"])] + [pad.at[1] for pad in board.pads()]
    outline = getattr(board, "outline", None)
    if outline and len(outline) == 4:
        xs += [outline[0], outline[2]]
        ys += [outline[1], outline[3]]
    left, top = min(xs) - margin, min(ys) - margin
    picture = Image.new("RGB", (int((max(xs) + margin - left) * scale), int((max(ys) + margin - top) * scale)), (16, 22, 28))
    draw = ImageDraw.Draw(picture)
    names = sorted({pad.net for pad in board.pads() if pad.net and pad.net.strip("/") not in skip} | {segment["net"] for segment in board.segments if segment["net"].strip("/") not in skip})
    colour_of = {name: PALETTE[index % len(PALETTE)] for index, name in enumerate(names)}

    def px(point):
        return ((point[0] - left) * scale, (point[1] - top) * scale)

    def shade(colour, factor):
        return tuple(int(channel * factor) for channel in colour)

    if outline and len(outline) == 4:
        draw.rectangle([px((outline[0], outline[1])), px((outline[2], outline[3]))], outline=(214, 204, 60), width=2)
    for pad in board.pads():
        _paint_pad(draw, px, pad, shade(colour_of.get(pad.net, (90, 98, 108)), 0.55), scale)
    for layer, factor in (("B.Cu", 0.6), ("F.Cu", 1.0)):
        for segment in board.segments:
            if segment["layer"] != layer:
                continue
            colour = shade(colour_of.get(segment["net"], (120, 128, 138)), factor)
            start, end = px(segment["a"]), px(segment["b"])
            thickness = max(1, int(segment["w"] * scale))
            draw.line([start, end], fill=colour, width=thickness)
            for centre in (start, end):
                draw.ellipse([centre[0] - thickness / 2, centre[1] - thickness / 2, centre[0] + thickness / 2, centre[1] + thickness / 2], fill=colour)
    for via in board.vias:
        centre, radius = px(via["at"]), via["size"] * scale / 2
        draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], fill=(235, 235, 235))
        draw.ellipse([centre[0] - radius / 2, centre[1] - radius / 2, centre[0] + radius / 2, centre[1] + radius / 2], fill=(16, 22, 28))
    for name in BLOCKING if marks else ():
        for item in marks[name]:
            centre, radius = px(item["at"]), max(8.0, 0.45 * scale)
            draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], outline=(255, 64, 64), width=max(2, int(scale / 14)))
    return picture


def sheet(board, scale=22, columns=4, skip=("GND",), marks=None):
    """Một ảnh ghép: mỗi net (trừ GND) một ô, net đó tô sáng; ô nào có lỗi chặn thì tên net màu đỏ kèm số lỗi."""
    from PIL import Image, ImageDraw
    nets = sorted({segment["net"] for segment in board.segments if segment["net"].strip("/") not in skip})
    tiles = [(net, render(board, net, scale=scale, marks=marks)) for net in nets]
    if not tiles:
        return render(board, None, scale=scale)
    tile_width, tile_height = tiles[0][1].size
    columns = min(columns, len(tiles))
    rows = (len(tiles) + columns - 1) // columns
    canvas = Image.new("RGB", (columns * (tile_width + 6), rows * (tile_height + 22)), (8, 10, 12))
    draw = ImageDraw.Draw(canvas)
    for index, (net, tile) in enumerate(tiles):
        x, y = (index % columns) * (tile_width + 6), (index // columns) * (tile_height + 22)
        canvas.paste(tile, (x, y + 18))
        count = sum(1 for name in BLOCKING for item in marks[name] if item["net"] == net) if marks else 0
        label = net.strip("/") + (f"  ({count})" if count else "")
        draw.text((x + 4, y + 3), label, fill=(255, 90, 90) if count else (255, 214, 64))
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb", nargs="+", help="một hay nhiều file .kicad_pcb (nhận cả mẫu như refdesigns/*/board.kicad_pcb)")
    parser.add_argument("--net", help="tên net cần tô sáng (dùng với --png)")
    parser.add_argument("--png", help="ghi ảnh board với net --net tô sáng")
    parser.add_argument("--sheet", help="ghi ảnh ghép: mỗi net một ô")
    parser.add_argument("--overview", help="ghi ảnh cả board, mỗi net một màu")
    parser.add_argument("--scale", type=float, default=40, help="điểm ảnh trên mỗi mm của ảnh --png và --overview")
    args = parser.parse_args()
    paths = [path for pattern in args.pcb for path in (sorted(glob.glob(pattern)) or [pattern])]
    if len(paths) > 1:                                    # nhiều board: mỗi board một dòng, dùng làm cổng kiểm
        if args.png or args.sheet or args.overview:
            parser.error("--png, --sheet và --overview chỉ dùng với một board")
        total = {name: 0 for name in CHECKS}
        dirty = 0
        for path in paths:
            found = audit(model.Board(path))
            counts = {name: len(found[name]) for name in CHECKS if found[name]}
            for name in CHECKS:
                total[name] += len(found[name])
            dirty += 1 if blocking(found) else 0
            print(f"{'LỖI ' if blocking(found) else 'sạch'} {path} {counts if counts else ''}".rstrip())
        print(json.dumps({"boards": len(paths), "boards_with_blocking": dirty, "blocking": sum(total[name] for name in BLOCKING), "summary": total}, ensure_ascii=False))
        return 1 if dirty else 0
    board = model.Board(paths[0])
    found = audit(board)
    if args.png:
        names = {segment["net"] for segment in board.segments}
        net = next((name for name in names if name.strip("/") == (args.net or "")), None)
        render(board, net, scale=args.scale, marks=found).save(args.png)
    if args.sheet:
        sheet(board, marks=found).save(args.sheet)
    if args.overview:
        overview(board, scale=args.scale, marks=found).save(args.overview)
    print(json.dumps({"summary": summary(found), "blocking": blocking(found), "pad_entry_stats": entry_stats(board, found), "findings": found}, ensure_ascii=False, indent=1))
    return 1 if blocking(found) else 0


if __name__ == "__main__":
    sys.exit(main())
