#!/usr/bin/env python3
"""Chỗ trống quanh track: track có đứng SÁT đồng khác net trong khi phía bên kia còn chỗ không.

    python -m refkit.room board.kicad_pcb [--topo T37]                tổng chiều dài bị ép và từng đoạn bị ép: net nào, sát cái gì, khe bao nhiêu, bên kia còn bao nhiêu (JSON)
    python -m refkit.room board.kicad_pcb --topo T37 --house          mã thoát 1 nếu còn đoạn bị ép (ngoài vùng thoát) hoặc bị chèn (trong vùng thoát)
    python -m refkit.room board.kicad_pcb --topo T37 --png room.png [--region x0,y0,x1,y1] [--scale 40]

Quy ước của bộ thiết kế tham chiếu (yêu cầu của chủ repo, khi xem vùng CH340C - header UART - STM8 của T37):
"còn nhiều không gian nhưng lại xếp sát vào nhau". DRC chỉ hỏi khe có đủ luật tối thiểu (0.2 mm) không; nó không hỏi vì sao hai track tín hiệu chạy cách nhau
đúng 0.2 mm suốt mấy chục mm trong khi ngay bên cạnh là vùng trống.

Phép đo. Dọc từng đoạn track, cứ `step` mm lấy một mẫu. Ở mỗi mẫu, tìm đồng KHÁC NET gần nhất ở bên trái và ở bên phải (pad, track, via trên cùng lớp, và mép board;
không tính vùng đổ đồng: vùng đổ tự lùi theo track). Một vật chỉ được coi là "ở bên cạnh" khi điểm gần nhất của nó nằm trong hình quạt 45° quanh pháp tuyến của track;
vật nằm thẳng phía trước (pad đích, track cắt ngang ở đằng xa) không tính. Khe là khe đồng-đồng; xa hơn `reach` coi như trống.

Một mẫu BỊ ÉP khi khe ở bên chật nhỏ hơn `gap_mm` (0.5 mm) VÀ track không nằm giữa chỗ nó có:
        khe_chật < gap_mm    và    khe_chật < (khe_chật + khe_rộng) / 2 - centre_tolerance_mm
Tức là: hoặc cách mọi đồng khác net ít nhất 0.5 mm, hoặc - khi hành lang hẹp hơn thế - đứng đúng giữa hành lang (lệch không quá 0.1 mm). Không có trường hợp thứ ba.

Không xét:
  - mẫu cách pad CÙNG NET của nó dưới `escape_mm` (1.5 mm): ở đó hàng xóm là pad bên cạnh của chính linh kiện, bước chân quyết định khe, không phải người vẽ
    (vùng thoát; trong đó có phép đo thứ hai, xem dưới);
  - đoạn bị ép ngắn hơn `min_run_mm` (0.5 mm): chỗ track lượn qua góc một pad.

Trong vùng thoát. Lý do miễn ở trên chỉ đúng với ĐỒNG CỦA CHÍNH LINH KIỆN MÀ TRACK ĐANG RỜI: các pad của linh kiện đó, track của những net có pad trên nó,
và via đứng cách một pad cùng net của nó không quá `pad_via_mm` (1.0 mm: via nối pad đó xuống vùng đổ). Đồng của linh kiện KHÁC đứng ở đó là do người vẽ đặt vào.
Vì vậy mẫu trong vùng thoát được đo riêng: nó BỊ CHÈN khi ở một bên bất kỳ có đồng không thuộc linh kiện nó đang rời đứng cách dưới `gap_mm`.
Ở đây không có ngoại lệ "đứng giữa hành lang": hành lang đó do chính người vẽ dựng lên khi đặt một linh kiện khác vào đường thoát của track (điện trở kéo lên
đứng chắn trước hai chân UART của một MCU: hai track phải lách qua khe 1.3 mm giữa pad điện trở và hàng chân, cách nhau 0.2 mm). Mẫu nằm trong pad của chính nó
không xét (đó là pad, không phải track); đoạn bị chèn ngắn hơn `min_run_mm` không tính. Kết quả: "near_runs", "near_mm".

Cặp vi sai được coi là MỘT dây dẫn: ở mẫu mà net kia của cặp đi sát bên cạnh (khe <= 0.35 mm), hai phía của "dây" là phía ngoài của track này và phía ngoài của track kia.
Hai track của một cặp đứng sát nhau là đúng; cái bị bắt là cả cặp đứng sát đồng khác (cặp USB đi dọc đầu pad của một hàng chân IC trong khi kênh dưới chip còn rộng).
Cặp lấy từ lớp "diff" của topology (--topo), hoặc theo hậu tố tên net như KiCad (+/-, P/N) khi không có topology.

Giới hạn: pad vuông bo góc được tính như hình chữ nhật (khe ở góc pad bị tính nhỏ hơn thật tới 0.09 mm); mép board là hình chữ nhật bao của Edge.Cuts;
chiều dài một đoạn là tổng chiều dài các mẫu của nó nên chỉ chính xác tới cỡ một bước lấy mẫu (mặc định 0.2 mm): đoạn dài thật 0.4-0.6 mm có thể rơi về bên nào của
`min_run_mm` cũng được (--step 0.05 để đo kỹ hơn; bộ thiết kế tham chiếu được kiểm ở cả hai bước);
phép đo là hình học thuần - nó không tính nhiễu xuyên âm, không biết tín hiệu nào nhanh, và không biết vì sao người vẽ để track ở đó.
Board ngoài: 29.4 % chiều dài track (ngoài vùng thoát) bị ép theo định nghĩa này, từng board 0.0-44.0 %; trên phần cặp vi sai đang đi cặp, 58.9 % chiều dài có đồng khác net
cách phía ngoài của cặp dưới 0.5 mm; trong vùng thoát, 15.9 % chiều dài track bị chèn, từng board 0.0-45.5 % (evidence/external/room.json). Quy ước này vì thế chặt hơn thông lệ;
nó là chuẩn riêng của bộ thiết kế tham chiếu (python -m refkit.reference check), bộ chấm chỉ ghi metrics.room, không trừ điểm.
"""
import argparse
import collections
import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import diffpair

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP_MM = 0.2                                             # bước lấy mẫu dọc track (mặc định; `survey(step=...)` và `--step` đổi được)
JOIN_MM = 0.4                                             # hai mẫu bị ép thuộc cùng một đoạn khi cách nhau không quá chừng này (hai bước lấy mẫu mặc định)
PAIR_COUPLED_MM = 0.35                                    # hai net của một cặp coi là "đang đi cặp" khi khe đồng-đồng không quá chừng này


def house(path=None):
    """Thông số của quy ước: refkit/limits.json, mục room_house."""
    with open(path or os.path.join(ROOT, "refkit", "limits.json"), encoding="utf-8") as handle:
        return json.load(handle)["room_house"]


def pairs_of(topology):
    """{net: net kia của cặp} từ các net lớp "diff" của topology (đứng liền nhau từng đôi)."""
    names = [net["name"] for net in topology["nets"] if net["class"] == "diff"]
    mapping = {}
    for first, second in zip(names[0::2], names[1::2]):
        mapping[first], mapping[second] = second, first
    return mapping


def pairs_by_name(board):
    """{net: net kia của cặp} theo hậu tố tên net, như KiCad nhận cặp vi sai (dùng cho board không có topology)."""
    routed = {segment["net"] for segment in board.segments}
    mapping = {}
    for name in routed:
        found = diffpair.complement(name)
        if found and found[0] in routed:
            mapping[name] = found[0]
    return mapping


def _spot_on_pad(pad, point):
    """(điểm gần nhất trên đồng của pad, khoảng cách tới nó; 0 nếu `point` nằm trong pad). Pad tròn và ô-van theo đúng hình; còn lại là hình chữ nhật."""
    local = model.rotate(point[0] - pad.at[0], point[1] - pad.at[1], -pad.angle)
    width, height = pad.size
    if pad.shape == "circle" or (pad.shape == "oval" and abs(width - height) < 1e-6):
        radius, distance = width / 2, math.hypot(*local)
        if distance <= radius:
            return point, 0.0
        back = model.rotate(local[0] * radius / distance, local[1] * radius / distance, pad.angle)
        return (pad.at[0] + back[0], pad.at[1] + back[1]), distance - radius
    if pad.shape == "oval":
        radius = min(width, height) / 2
        reach = max(width, height) / 2 - radius
        core = (max(-reach, min(reach, local[0])), 0.0) if width >= height else (0.0, max(-reach, min(reach, local[1])))
        distance = math.hypot(local[0] - core[0], local[1] - core[1])
        if distance <= radius:
            return point, 0.0
        spot = (core[0] + (local[0] - core[0]) * radius / distance, core[1] + (local[1] - core[1]) * radius / distance)
        back = model.rotate(spot[0], spot[1], pad.angle)
        return (pad.at[0] + back[0], pad.at[1] + back[1]), distance - radius
    clamped = (max(-width / 2, min(width / 2, local[0])), max(-height / 2, min(height / 2, local[1])))
    back = model.rotate(clamped[0], clamped[1], pad.angle)
    spot = (pad.at[0] + back[0], pad.at[1] + back[1])
    return spot, math.dist(spot, point)


def _spot_on_track(segment, point):
    """(điểm gần nhất trên TRỤC của đoạn track, khoảng cách tới trục)."""
    start, end = segment["a"], segment["b"]
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx * dx + dy * dy
    if length2 < 1e-12:
        return start, math.dist(start, point)
    t = max(0.0, min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length2))
    spot = (start[0] + t * dx, start[1] + t * dy)
    return spot, math.dist(spot, point)


class _Neighbours:
    """Đồng quanh một đoạn track, lọc sẵn theo lớp và theo vùng, để hỏi nhanh "bên trái / bên phải điểm này có gì"."""

    def __init__(self, board, segment, reach, edge_keep):
        layer = segment["layer"]
        margin = reach + 2.0
        low = (min(segment["a"][0], segment["b"][0]) - margin, min(segment["a"][1], segment["b"][1]) - margin)
        high = (max(segment["a"][0], segment["b"][0]) + margin, max(segment["a"][1], segment["b"][1]) + margin)
        inside = lambda at: low[0] <= at[0] <= high[0] and low[1] <= at[1] <= high[1]
        self.pads = [pad for pad in board.pads() if (pad.through or pad.on_layer(layer)) and inside(pad.at)]
        self.tracks = [other for other in board.segments if other["layer"] == layer and other is not segment
                       and max(other["a"][0], other["b"][0]) >= low[0] and min(other["a"][0], other["b"][0]) <= high[0]
                       and max(other["a"][1], other["b"][1]) >= low[1] and min(other["a"][1], other["b"][1]) <= high[1]]
        self.vias = [via for via in board.vias if inside(via["at"])]
        self.outline, self.reach, self.edge_keep = board.outline, reach, edge_keep

    def sides(self, point, direction, half, own):
        """{+1: (khe, nhãn, điểm), -1: (...)}: đồng không thuộc các net `own` gần nhất ở bên trái (+1) và bên phải (-1) của hướng đi, nhìn từ `point`."""
        normal = (-direction[1], direction[0])
        best = {1: (self.reach, None, None), -1: (self.reach, None, None)}

        def offer(spot, distance, radius, label):
            across = (spot[0] - point[0]) * normal[0] + (spot[1] - point[1]) * normal[1]
            along = (spot[0] - point[0]) * direction[0] + (spot[1] - point[1]) * direction[1]
            if distance < 1e-9 or abs(along) > abs(across) + 1e-9:
                return
            side = 1 if across > 0 else -1
            gap = distance - radius - half
            held = best[side]
            if gap < held[0] - 1e-9 or (abs(gap - held[0]) <= 1e-9 and held[1] is not None and _order(label, spot) < _order(held[1], held[2])):
                best[side] = (gap, label, (round(spot[0], 6), round(spot[1], 6)))     # hai vật cách đều: chọn theo nhãn rồi toạ độ, không theo thứ tự trong file

        for pad in self.pads:
            if pad.net not in own:
                offer(*_spot_on_pad(pad, point), 0.0, f"pad {pad.name}")
        for other in self.tracks:
            if other["net"] not in own:
                offer(*_spot_on_track(other, point), other["w"] / 2, f"track {other['net']}")
        for via in self.vias:
            if via["net"] not in own:
                offer(via["at"], math.dist(via["at"], point), via["size"] / 2, f"via {via['net']}")
        if self.outline:
            left, top, right, bottom = self.outline
            for spot in ((left, point[1]), (right, point[1]), (point[0], top), (point[0], bottom)):
                offer(spot, math.dist(spot, point), self.edge_keep, "mép board")
        return best

    def partner(self, point, direction, half, partner_net):
        """(phía, khe, điểm trên trục, nửa bề rộng) của track thuộc net kia của cặp nằm sát bên cạnh `point`, hoặc None."""
        normal = (-direction[1], direction[0])
        found = None
        for other in self.tracks:
            if other["net"] != partner_net:
                continue
            spot, distance = _spot_on_track(other, point)
            across = (spot[0] - point[0]) * normal[0] + (spot[1] - point[1]) * normal[1]
            along = (spot[0] - point[0]) * direction[0] + (spot[1] - point[1]) * direction[1]
            if distance < 1e-9 or abs(along) > abs(across) + 1e-9:
                continue
            gap = distance - other["w"] / 2 - half
            if gap <= PAIR_COUPLED_MM and (found is None or gap < found[1]):
                found = (1 if across > 0 else -1, gap, spot, other["w"] / 2)
        return found


def _order(label, spot):
    """Khoá sắp xếp của một vật đứng cạnh track: nhãn rồi toạ độ điểm gần nhất (làm tròn 1 µm)."""
    return (label or "", round(spot[0], 3), round(spot[1], 3)) if spot else (label or "", 0.0, 0.0)


def _of_footprint(label, spot, refs, pads_by_ref, tie):
    """Vật mang nhãn `label` (điểm gần nhất `spot`) có thuộc một linh kiện trong `refs` không: pad của nó, track của một net có pad trên nó,
    hoặc via đứng cách một pad cùng net của nó không quá `tie` mm."""
    kind, _, name = label.partition(" ")
    if kind == "pad":
        return name.split(".")[0] in refs
    if kind == "track":
        return any(pad.net == name for ref in refs for pad in pads_by_ref[ref])
    if kind == "via":
        return any(pad.net == name and _spot_on_pad(pad, spot)[1] <= tie + 1e-9 for ref in refs for pad in pads_by_ref[ref])
    return False


def survey(board, pairs=None, limits=None, step=None):
    """Đo chỗ trống quanh mọi track của board. `pairs` = {net: net kia của cặp}; `limits` = mục room_house của limits.json;
    `step` = bước lấy mẫu dọc track (mm), mặc định STEP_MM. Chiều dài một đoạn là tổng chiều dài các mẫu của nó, nên chỉ chính xác tới cỡ một bước.

    Trả về {"limits", "samples": [...], "runs": [...], "short_runs": [...], "judged_mm", "squeezed_mm", "near_runs": [...], "near_short_runs": [...],
    "near_judged_mm", "near_mm"}. Mỗi run là một đoạn liền nhau của một net cạnh cùng một vật: {"net", "layer", "beside", "pair", "mm", "gap_mm",
    "other_side_mm", "from", "to"}. "runs" = bị ép ngoài vùng thoát; "near_runs" = bị chèn trong vùng thoát bởi đồng không thuộc linh kiện track đang rời.
    """
    limits = dict(limits or house())
    pairs = pairs or {}
    target, tolerance, escape, tie = limits["gap_mm"], limits["centre_tolerance_mm"], limits["escape_mm"], limits.get("pad_via_mm", 1.0)
    pads_by_net, pads_by_ref = collections.defaultdict(list), collections.defaultdict(list)
    for pad in board.pads():
        pads_by_net[pad.net].append(pad)
        pads_by_ref[pad.ref].append(pad)
    samples = []
    for segment in board.segments:
        length = math.dist(segment["a"], segment["b"])
        if length < 1e-6 or segment.get("kind", "segment") != "segment":
            continue
        net, layer, half = segment["net"], segment["layer"], segment["w"] / 2
        other_net = pairs.get(net)
        own = {net, other_net} if other_net else {net}
        direction = ((segment["b"][0] - segment["a"][0]) / length, (segment["b"][1] - segment["a"][1]) / length)
        around = _Neighbours(board, segment, limits["reach_mm"], limits["edge_keep_mm"])
        own_pads = [pad for pad in pads_by_net.get(net, []) if pad.through or pad.on_layer(layer)]
        count = max(1, int(math.ceil(length / (step or STEP_MM))))
        for index in range(count):
            t = (index + 0.5) / count
            point = (round(segment["a"][0] + t * (segment["b"][0] - segment["a"][0]), 6), round(segment["a"][1] + t * (segment["b"][1] - segment["a"][1]), 6))
            away = [_spot_on_pad(pad, point)[1] for pad in own_pads]
            leaving = {pad.ref for pad, distance in zip(own_pads, away) if distance < escape}
            sample = {"net": net, "layer": layer, "at": point, "mm": length / count, "pair": False, "squeezed": False, "crowded": False,
                      "escape": bool(leaving), "on_pad": bool(leaving) and min(away) <= 1e-9}
            samples.append(sample)
            if sample["on_pad"]:
                continue
            sides = around.sides(point, direction, half, own)
            beside = around.partner(point, direction, half, other_net) if other_net else None
            if beside:                                    # cặp vi sai: một "dây" gồm hai track; hai phía của nó là phía ngoài của mỗi track
                side, _, spot, partner_half = beside
                outer = around.sides(spot, direction, partner_half, own)
                sides = {side: outer[side], -side: sides[-side]}
                sample["pair"] = True
            if sample["escape"]:                          # vùng thoát: chỉ đồng của chính linh kiện đang rời mới được đứng gần hơn gap_mm
                foreign = [found for found in (sides[1], sides[-1]) if found[0] < target - 1e-9 and not _of_footprint(found[1], found[2], leaving, pads_by_ref, tie)]
                if foreign:
                    gap, label, spot = min(foreign, key=lambda found: (round(found[0], 9), _order(found[1], found[2])))
                    sample.update({"crowded": True, "gap_mm": gap, "other_side_mm": max(sides[1][0], sides[-1][0]), "beside": label, "spot": spot})
                continue
            if abs(sides[1][0] - sides[-1][0]) <= 1e-9:     # hai bên cách đều: chọn theo nhãn, để kết quả không đổi khi track bị ghi ngược chiều
                tight_side = min((1, -1), key=lambda side: _order(sides[side][1], sides[side][2]))
            else:
                tight_side = 1 if sides[1][0] < sides[-1][0] else -1
            tight, wide = sides[tight_side][0], sides[-tight_side][0]
            sample.update({"gap_mm": tight, "other_side_mm": wide, "beside": sides[tight_side][1], "spot": sides[tight_side][2]})
            sample["squeezed"] = tight < target - 1e-9 and tight < (tight + wide) / 2 - tolerance - 1e-9
    floor = limits["min_run_mm"] - 1e-9
    runs, near = _runs(samples, "squeezed"), _runs(samples, "crowded")
    kept, near_kept = [run for run in runs if run["mm"] >= floor], [run for run in near if run["mm"] >= floor]
    judged = math.fsum(sample["mm"] for sample in samples if not sample["escape"])
    near_judged = math.fsum(sample["mm"] for sample in samples if sample["escape"] and not sample["on_pad"])
    return {"limits": limits, "samples": samples, "runs": kept, "short_runs": [run for run in runs if run not in kept],
            "judged_mm": round(judged, 2), "squeezed_mm": round(math.fsum(run["mm"] for run in kept), 2),
            "near_runs": near_kept, "near_short_runs": [run for run in near if run not in near_kept],
            "near_judged_mm": round(near_judged, 2), "near_mm": round(math.fsum(run["mm"] for run in near_kept), 2)}


def _runs(samples, flag="squeezed"):
    """Gom các mẫu mang cờ `flag` liền nhau (cùng net, cùng lớp, cạnh cùng một vật) thành từng đoạn.

    Hai mẫu thuộc cùng một đoạn khi cách nhau không quá JOIN_MM (hai bước lấy mẫu mặc định); đoạn là thành phần liên thông của quan hệ đó, nên kết quả không phụ thuộc
    thứ tự các track trong file board (KiCad ghi track theo thứ tự UUID, mỗi lần dựng lại một khác)."""
    groups = collections.defaultdict(list)
    for sample in samples:
        if sample[flag]:
            groups[(sample["net"], sample["layer"], sample["beside"])].append(sample)
    reach = JOIN_MM + 1e-6
    runs = []
    for (net, layer, beside), members in groups.items():
        members = sorted(members, key=lambda sample: (round(sample["at"][0], 6), round(sample["at"][1], 6)))
        parent = list(range(len(members)))

        def root(index):
            while parent[index] != index:
                parent[index] = parent[parent[index]]
                index = parent[index]
            return index

        for first in range(len(members)):
            for second in range(first + 1, len(members)):
                if members[second]["at"][0] - members[first]["at"][0] > reach:
                    break                                 # đã xếp theo hoành độ: các mẫu sau còn xa hơn
                if math.dist(members[first]["at"], members[second]["at"]) <= reach:
                    parent[root(second)] = root(first)
        clusters = collections.defaultdict(list)
        for index, sample in enumerate(members):
            clusters[root(index)].append(sample)
        for cluster in clusters.values():
            worst = min(cluster, key=lambda sample: (round(sample["gap_mm"], 6), sample["at"]))
            first, last = max(((a, b) for a in cluster for b in cluster), key=lambda pair: (math.dist(pair[0]["at"], pair[1]["at"]), pair[0]["at"], pair[1]["at"]))
            first, last = sorted((first, last), key=lambda sample: sample["at"])
            runs.append({"net": net, "layer": layer, "beside": beside, "pair": any(sample["pair"] for sample in cluster),
                         "mm": round(math.fsum(sample["mm"] for sample in cluster), 2), "gap_mm": round(worst["gap_mm"], 3), "other_side_mm": round(worst["other_side_mm"], 2),
                         "from": [round(first["at"][0], 2), round(first["at"][1], 2)], "to": [round(last["at"][0], 2), round(last["at"][1], 2)]})
    return sorted(runs, key=lambda run: (-run["mm"], run["net"], str(run["beside"]), run["from"], run["to"]))


def summary(found):
    """Bản tóm tắt ghi vào score.json (metrics.room)."""
    judged, runs, near = found["judged_mm"], found["runs"], found["near_runs"]
    keys = ("net", "beside", "mm", "gap_mm", "other_side_mm")
    return {"judged_mm": found["judged_mm"], "squeezed_mm": found["squeezed_mm"],
            "squeezed_pct": round(100.0 * found["squeezed_mm"] / judged, 1) if judged else None, "runs": len(runs),
            "pair_runs": sum(1 for run in runs if run["pair"]),
            "worst": [{key: run[key] for key in keys} for run in runs[:5]],
            "near_judged_mm": found["near_judged_mm"], "near_mm": found["near_mm"], "near_runs": len(near),
            "near_worst": [{key: run[key] for key in keys} for run in near[:5]]}


def pair_share(found):
    """Riêng cho cặp vi sai: trên phần hai net đang đi cặp (chỉ tính ngoài vùng thoát), bao nhiêu mm track có đồng khác net đứng cách phía ngoài của cặp dưới gap_mm.

    Chiều dài cộng trên cả hai track của cặp. "near" không phân biệt cặp đứng giữa hành lang hay bị dồn về một phía; "squeezed" là phần bị dồn về một phía
    (đúng định nghĩa của survey). Dùng để so thói quen của board ngoài: cặp của họ có hay đi sát pad và track khác không.
    """
    target = found["limits"]["gap_mm"]
    coupled = [sample for sample in found["samples"] if sample["pair"] and not sample["escape"]]
    total = math.fsum(sample["mm"] for sample in coupled)
    near = math.fsum(sample["mm"] for sample in coupled if sample["gap_mm"] < target - 1e-9)
    squeezed = math.fsum(sample["mm"] for sample in coupled if sample["squeezed"])
    return {"coupled_mm": round(total, 2), "near_mm": round(near, 2), "near_pct": round(100.0 * near / total, 1) if total else None, "squeezed_mm": round(squeezed, 2)}


def problems(found):
    """Từng đoạn bị ép (ngoài vùng thoát) và từng đoạn bị chèn (trong vùng thoát) thành một dòng chữ; rỗng nếu board đạt quy ước."""
    target = found["limits"]["gap_mm"]
    out = []
    for run in found["runs"]:
        what = "cặp vi sai " if run["pair"] else ""
        room = "trống" if run["other_side_mm"] >= found["limits"]["reach_mm"] - 1e-9 else f"{run['other_side_mm']:g} mm"
        out.append(f"{what}{run['net']} ({run['layer']}) đi sát {run['beside']} {run['mm']:g} mm, từ {tuple(run['from'])} tới {tuple(run['to'])}: "
                   f"khe {run['gap_mm']:g} mm (quy ước {target:g} mm hoặc đứng giữa hành lang), phía bên kia còn {room}")
    for run in found["near_runs"]:
        what = "cặp vi sai " if run["pair"] else ""
        out.append(f"{what}{run['net']} ({run['layer']}) vừa rời pad đã đi sát {run['beside']} {run['mm']:g} mm, từ {tuple(run['from'])} tới {tuple(run['to'])}: "
                   f"khe {run['gap_mm']:g} mm (trong vùng thoát chỉ đồng của chính linh kiện đang rời mới được đứng gần hơn {target:g} mm)")
    return out


RENDER_COLOURS = {"background": (16, 22, 28), "outline": (214, 204, 60), "pad": (104, 70, 70), "track": (132, 84, 84), "track_other_layer": (52, 72, 110),
                  "via": (150, 156, 164), "squeezed": (255, 70, 70), "pair": (255, 190, 60), "near": (255, 90, 220), "reach": (255, 226, 80), "text": (235, 235, 235)}


def render(board, found, region=None, scale=40, labels=True):
    """Ảnh soi của mặt F.Cu (cần Pillow): đồng đỏ sẫm, track B.Cu lam sẫm; mỗi đoạn bị ép tô đỏ (cặp vi sai: cam), mỗi đoạn bị chèn trong vùng thoát tô tím,
    kèm nhãn khe (mm)."""
    from PIL import Image, ImageDraw, ImageFont
    from refkit import geometry
    colours = RENDER_COLOURS
    if region is None:
        region = (board.outline[0] - 1.0, board.outline[1] - 1.0, board.outline[2] + 1.0, board.outline[3] + 1.0)
    left, top, right, bottom = region
    over = 2
    zoom = scale * over
    size = (max(1, int(round((right - left) * zoom))), max(1, int(round((bottom - top) * zoom))))
    picture = Image.new("RGB", size, colours["background"])
    draw = ImageDraw.Draw(picture)

    def px(point):
        return ((point[0] - left) * zoom, (point[1] - top) * zoom)

    def line(start, end, colour, width_mm):
        thickness = max(over, int(round(width_mm * zoom)))
        a, b = px(start), px(end)
        draw.line([a, b], fill=colour, width=thickness)
        for centre in (a, b):
            draw.ellipse([centre[0] - thickness / 2, centre[1] - thickness / 2, centre[0] + thickness / 2, centre[1] + thickness / 2], fill=colour)

    for back in (True, False):
        for segment in board.segments:
            if (segment["layer"] == "B.Cu") == back:
                line(segment["a"], segment["b"], colours["track_other_layer"] if back else colours["track"], segment["w"])
    for pad in board.pads():
        if pad.through or pad.on_layer("F.Cu"):
            geometry._paint_pad(draw, px, pad, colours["pad"], zoom, colours["background"])
    for via in board.vias:
        centre, outer, inner = px(via["at"]), via["size"] * zoom / 2, via["drill"] * zoom / 2
        draw.ellipse([centre[0] - outer, centre[1] - outer, centre[0] + outer, centre[1] + outer], fill=colours["via"])
        draw.ellipse([centre[0] - inner, centre[1] - inner, centre[0] + inner, centre[1] + inner], fill=colours["background"])
    kept = {(run["net"], run["layer"], run["beside"]) for run in found["runs"]}
    near = {(run["net"], run["layer"], run["beside"]) for run in found["near_runs"]}
    for sample in found["samples"]:
        if sample["layer"] != "F.Cu" or not (sample["squeezed"] or sample["crowded"]):
            continue
        key = (sample["net"], sample["layer"], sample["beside"])
        if key in (kept if sample["squeezed"] else near):
            centre, radius = px(sample["at"]), 0.16 * zoom
            colour = colours["near"] if sample["crowded"] else colours["pair" if sample["pair"] else "squeezed"]
            draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], fill=colour)
    if board.outline:
        draw.rectangle([px((board.outline[0], board.outline[1])), px((board.outline[2], board.outline[3]))], outline=colours["outline"], width=max(2, int(0.06 * zoom)))
    picture = picture.resize((size[0] // over, size[1] // over), Image.LANCZOS)
    if labels:
        draw = ImageDraw.Draw(picture)
        try:
            font = ImageFont.load_default(max(11, int(scale * 0.34)))
        except TypeError:
            font = ImageFont.load_default()
        for run in found["runs"] + found["near_runs"]:
            if run["layer"] != "F.Cu":
                continue
            middle = ((run["from"][0] + run["to"][0]) / 2, (run["from"][1] + run["to"][1]) / 2)
            if not (left <= middle[0] <= right and top <= middle[1] <= bottom):
                continue
            spot = ((middle[0] - left) * scale + 4, (middle[1] - top) * scale - 6)
            words = f"{run['gap_mm']:g}"
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                draw.text((spot[0] + dx, spot[1] + dy), words, fill=(0, 0, 0), font=font)
            draw.text(spot, words, fill=colours["reach"], font=font)
    return picture


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb")
    parser.add_argument("--topo", help="mã topology (T37): lấy cặp vi sai từ lớp net của dataset; không có thì nhận cặp theo hậu tố tên net")
    parser.add_argument("--house", action="store_true", help="mã thoát 1 nếu còn đoạn track bị ép trong khi phía bên kia còn chỗ, hoặc bị chèn trong vùng thoát")
    parser.add_argument("--png", help="ghi ảnh soi ra file này (cần Pillow)")
    parser.add_argument("--region", help="x0,y0,x1,y1 (mm) cho --png")
    parser.add_argument("--scale", type=float, default=40.0, help="điểm ảnh trên mm cho --png")
    parser.add_argument("--step", type=float, default=STEP_MM, help="bước lấy mẫu dọc track (mm); nhỏ hơn thì chiều dài từng đoạn chính xác hơn, chạy lâu hơn")
    args = parser.parse_args()
    board = model.Board(args.pcb)
    if args.topo:
        with open(os.path.join(ROOT, "dataset", "topologies.json"), encoding="utf-8") as handle:
            topology = next(item for item in json.load(handle)["topologies"] if item["id"] == args.topo)
        pairs = pairs_of(topology)
    else:
        pairs = pairs_by_name(board)
    found = survey(board, pairs, step=args.step)
    for text in problems(found):
        print("XẾP SÁT KHI CÒN CHỖ: " + text)
    print(json.dumps(dict(summary(found), pair=pair_share(found)), ensure_ascii=False))
    if args.png:
        region = tuple(float(value) for value in args.region.split(",")) if args.region else None
        render(board, found, region=region, scale=args.scale).save(args.png)
    sys.exit(1 if args.house and (found["runs"] or found["near_runs"]) else 0)


if __name__ == "__main__":
    main()
