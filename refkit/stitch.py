#!/usr/bin/env python3
"""Via khâu và hàng via chắn: via GND có rải đều trên board không, track nguồn và cặp vi sai có via GND đi kèm hai bên không, mỗi pad GND có mấy via.

    python -m refkit.stitch board.kicad_pcb [--topo T37]              tóm tắt (JSON) và từng chỗ trái quy ước
    python -m refkit.stitch board.kicad_pcb --topo T37 --house        mã thoát 1 nếu còn chỗ trái quy ước
    python -m refkit.stitch board.kicad_pcb --topo T37 --plan         in những via mà trình biên dịch sẽ đặt thêm trên board này (không ghi gì)
    python -m refkit.stitch board.kicad_pcb --topo T37 --png stitch.png [--region x0,y0,x1,y1] [--scale 30]

Quy ước của bộ thiết kế tham chiếu (yêu cầu của chủ repo): "hàng chắn thì giữ nhưng mà giãn khoảng cách ra, tương tự line nguồn cũng nên bọc via nếu có thể,
và dải via đều trên toàn board, gần mỗi pad gnd chỉ cần 1 - 2 via là đủ". Nhánh này đọc câu đó thành bốn điều đo được (thông số: refkit/limits.json, mục stitch_house):

  1. Mỗi pad GND dán có không quá `pad_vias_max` (2) via GND trong `ground_house.tie_max_mm` (1.0 mm) quanh mép pad. (Có ít nhất một: refkit/ground.py đã kiểm.)
     Chân xuyên lỗ và via tản nhiệt vẽ sẵn trong footprint không tính: người vẽ không đặt chúng.
  2. Hai via GND không cùng phục vụ một pad thì cách nhau (tâm - tâm) ít nhất `spacing_mm`: không dồn via thành cụm.
  3. Via khâu rải đều: ở mọi chỗ ĐẶT ĐƯỢC một via khâu, chỗ nối hai lớp GND gần nhất (via GND hoặc chân xuyên lỗ GND) cách không quá `reach_mm`.
  4. Hàng via chắn: dọc HAI bên mỗi track của net lớp `fence_classes` (nguồn, cặp vi sai), ở mọi chỗ đặt được một via chắn (tâm via cách mép track đúng
     bằng khe quy định cộng bán kính via), phải có một chỗ nối hai lớp GND trong `fence_reach_mm` VÀ đứng cùng bên track đó: via ở bên này không chắn cho bên kia.
     "Nếu có thể": chỗ không đặt được thì không đòi.

"Đặt được" (Field.blocked) là một phép tính khe hở, giống nhau khi trình biên dịch đặt via và khi kiểm lại:
  - mép via cách mép board ít nhất `edge_mm`; cả via nằm trong đường bao zone GND của CẢ hai lớp (via nối hai mặt đồng đổ);
  - mép via cách mọi đồng khác net (pad, track, via; mọi lớp, vì via xuyên board) ít nhất `gap_mm` (0.5 mm, bằng room_house.gap_mm: via cũng là đồng đứng cạnh track),
    và cách mép một track rộng w ít nhất w (dải mà vùng đổ đồng lùi khỏi track đó: via đứng trong dải ấy sẽ hở khỏi đồng đổ);
  - mép via cách mép mọi pad GND dán hơn `ground_house.tie_max_mm`: pad đó đã có via của nó, via khâu không được thành via thứ ba của pad;
  - via nằm ngoài courtyard của mọi linh kiện (không đặt via khâu dưới thân linh kiện) và ngoài mọi vùng cấm via hay cấm đổ đồng (anten, khe thẻ).

Cách đặt (place), theo thứ tự: (a) hàng chắn: đi dọc từng track nguồn và cặp vi sai, mỗi bên một lượt, đặt via ở chỗ đặt được đầu tiên mà trong `fence_reach_mm`
chưa có chỗ nối đất nào cùng bên, nên các via chắn ở một bên cách nhau cỡ `fence_reach_mm`; (b) lưới: các nút của một lưới vuông bước `grid_mm` canh giữa board, nút nào đặt được và
cách mọi chỗ nối đất từ nửa bước lưới thì đặt; (c) lấp: chừng nào còn chỗ đặt được mà xa mọi chỗ nối đất hơn `reach_mm`, đặt thêm một via ở chỗ phủ được nhiều
ô còn hở nhất. Kết quả xác định: không phụ thuộc thứ tự track trong file. Đây là ngoại lệ duy nhất của nguyên tắc "plan.json ghi từng toạ độ": plan chỉ ghi luật
("stitch": {...}), refkit/plan.py đặt via theo đúng luật đó trước khi fill zone, và module này kiểm lại trên board đã lưu.

Ngoài bốn điều đó, survey() còn ghi một số đo không thuộc quy ước ("whole"): từ mọi điểm của hình chữ nhật bao board tới chỗ nối đất gần nhất, không xét chỗ đó có
đặt được via hay không (q50, q90, xa nhất, và phần diện tích xa hơn `reach_mm`). Số này đo được cả trên board không đổ đồng GND ở hai lớp ngoài, nên là số dùng để so với board ngoài.

Giới hạn: phép đo là hình học thuần. Nó không tính trở kháng hay điện cảm của đường hồi, không biết tần số nào đáng kể trên board, và coi pad vuông bo góc là hình chữ nhật.
"Rải đều" chỉ xét chỗ đặt được: vùng dưới thân linh kiện lớn (module ESP32, khe thẻ) không có via khâu và không bị tính là thiếu. Chiều dài "hai bên" của một cặp vi sai
tính cả phía trong của cặp (giữa hai track), nơi không bao giờ đặt được via. Các con số grid_mm, reach_mm, fence_reach_mm, spacing_mm là cách nhánh này diễn giải, không lấy từ chuẩn nào. Board ngoài không theo quy ước này (evidence/external/stitch.json), nên bộ chấm
chỉ ghi metrics.stitch, không trừ điểm.
"""
import argparse
import collections
import json
import math
import os
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import diffpair, ground, room

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL_MM = 0.5                                             # ô của lưới dò "chỗ này có đặt được via khâu không"
STEP_MM = 0.25                                            # bước dò dọc track khi xét hàng chắn
BUCKET_MM = 2.0                                           # ô của bảng băm không gian
NUDGE_MM = 0.01                                           # via chắn đứng xa mép track hơn mức tối thiểu chừng này, để phép so khe hở không rơi đúng vào biên
SLACK_MM = NUDGE_MM / 2                                   # một chỗ chỉ "đặt được" khi khe hở dư ra ít nhất chừng này: via khâu không bao giờ đứng đúng trên biên của một luật
ZONE_INSET_MM = 0.1                                       # mép via nằm trong đường bao zone GND ít nhất chừng này (zone không phủ hết board: phía cách ly của một opto)
POWER_NAME = re.compile(r"(^|/|_)(\+?\d+(\.\d+)?V\d*(LAN)?|\+?\d+V\d+|V(BUS|CC|DD|IN|BAT|SYS|OUT|USB|PP)\w*|3V3\w*|5V\w*|POWER_(IN|OUT)|\+BATT)$", re.IGNORECASE)


def house(path=None):
    """Thông số của quy ước: refkit/limits.json, mục stitch_house."""
    with open(path or os.path.join(ROOT, "refkit", "limits.json"), encoding="utf-8") as handle:
        return json.load(handle)["stitch_house"]


def fence_nets(board, topology=None, classes=("power", "diff")):
    """Tên các net cần hàng chắn. Có topology: net thuộc các lớp `classes`. Không có (board ngoài): net nguồn theo tên, cộng cặp vi sai theo hậu tố tên net như KiCad."""
    if topology is not None:
        return {net["name"] for net in topology["nets"] if net["class"] in classes}
    routed = {segment["net"] for segment in board.segments if segment["net"]}
    names = {name for name in routed if "power" in classes and POWER_NAME.search(name)}
    if "diff" in classes:
        for name in routed:
            found = diffpair.complement(name)
            if found and found[0] in routed:
                names.add(name)
    return names - set(ground.ground_nets(board))


def ties(board, nets):
    """Mọi chỗ nối hai lớp trên net đất: [{"at", "radius", "kind": "via" | "through", "name"}]. Chân xuyên lỗ GND tự nó là một chỗ nối."""
    out = [{"at": via["at"], "radius": via["size"] / 2, "kind": "via", "name": "via"} for via in board.vias if via["net"] in nets]
    out += [{"at": pad.at, "radius": min(pad.size) / 2, "kind": "through", "name": pad.name} for pad in board.pads() if pad.net in nets and pad.drill]
    return sorted(out, key=lambda tie: (round(tie["at"][0], 4), round(tie["at"][1], 4), tie["kind"]))


def _polygon_reach(point, polygon):
    """Khoảng cách từ điểm tới đường bao đa giác; âm nếu điểm nằm trong."""
    reach = min(model.point_segment_distance(point, a, b) for a, b in zip(polygon, polygon[1:] + polygon[:1]))
    return -reach if model.point_in_polygon(point, polygon) else reach


class _Buckets:
    """Bảng băm không gian: mỗi vật ghi vào mọi ô mà hộp bao (đã nới) của nó chạm tới."""

    def __init__(self, size=BUCKET_MM):
        self.size, self.cells = size, collections.defaultdict(list)

    def add(self, item, box):
        for column in range(int(math.floor(box[0] / self.size)), int(math.floor(box[2] / self.size)) + 1):
            for row in range(int(math.floor(box[1] / self.size)), int(math.floor(box[3] / self.size)) + 1):
                self.cells[(column, row)].append(item)

    def near(self, point):
        return self.cells.get((int(math.floor(point[0] / self.size)), int(math.floor(point[1] / self.size))), ())


class Field:
    """Chỗ nào trên board đặt được một via khâu (xem docstring của module). Dựng một lần cho một board, hỏi nhiều lần."""

    def __init__(self, board, limits=None, nets=None):
        self.board, self.limits = board, dict(limits or house())
        self.nets = set(nets if nets is not None else ground.ground_nets(board))
        self.radius = self.limits["via_mm"][0] / 2
        self.gap, self.edge = self.limits["gap_mm"], self.limits["edge_mm"]
        self.tie = ground.house_limit()
        self.base, self.factor = ground.pour_rule()
        self.items = _Buckets()
        grow = self.radius + 1e-6
        for pad in board.pads():
            if pad.net in self.nets and pad.drill:
                continue                                     # chân xuyên lỗ GND là một chỗ nối đất, không phải vật cản
            keep = self.tie if pad.net in self.nets else self.gap
            label = f"pad GND {pad.name} (đã có via của nó)" if pad.net in self.nets else f"pad {pad.name}"
            half = math.hypot(*pad.size) / 2 + keep + SLACK_MM + grow
            self.items.add(("pad", pad, keep, label), (pad.at[0] - half, pad.at[1] - half, pad.at[0] + half, pad.at[1] + half))
        for segment in board.segments:
            if segment["net"] in self.nets:
                continue
            keep = self.track_keep(segment["w"])
            half = segment["w"] / 2 + keep + SLACK_MM + grow
            self.items.add(("track", segment, keep, f"track {segment['net']} ({segment['layer']})"),
                           (min(segment["a"][0], segment["b"][0]) - half, min(segment["a"][1], segment["b"][1]) - half,
                            max(segment["a"][0], segment["b"][0]) + half, max(segment["a"][1], segment["b"][1]) + half))
        for via in board.vias:
            if via["net"] in self.nets:
                continue
            half = via["size"] / 2 + self.gap + SLACK_MM + grow
            self.items.add(("via", via, self.gap, f"via {via['net']}"), (via["at"][0] - half, via["at"][1] - half, via["at"][0] + half, via["at"][1] + half))
        areas = [(f"courtyard {footprint.ref}", polygon) for footprint in board.footprints.values() for polygon in footprint.courtyard_polygons if len(polygon) >= 3]
        areas += [(f"vùng cấm của {area['owner'] or 'board'}", area["outline"]) for area in board.keepouts
                  if {"vias", "copperpour"} & set(area["deny"]) and any(layer.endswith(".Cu") for layer in area["layers"] or ["F.Cu"])]
        for label, polygon in areas:
            xs, ys = zip(*polygon)
            self.items.add(("area", polygon, 0.0, label), (min(xs) - grow, min(ys) - grow, max(xs) + grow, max(ys) + grow))
        self.pours = {layer: [zone["outline"] for zone in board.zones if zone["net"] in self.nets and not zone["keepout"] and layer in zone["layers"] and len(zone["outline"]) >= 3]
                      for layer in ("F.Cu", "B.Cu")}

    def track_keep(self, width):
        """Khe tối thiểu giữa mép via và mép một track khác net rộng `width`: gap_mm, hoặc dải lùi của đồng đổ nếu dải đó rộng hơn."""
        return max(self.gap, ground.pour_needed(width, self.base, self.factor))

    def blocked(self, point):
        """None nếu đặt được một via khâu tại `point`; ngược lại là tên vật cản đầu tiên tìm thấy."""
        if not self.board.outline:
            return "board không có đường bao"
        left, top, right, bottom = self.board.outline
        if min(point[0] - left, right - point[0], point[1] - top, bottom - point[1]) - self.radius < self.edge - 1e-9:
            return "mép board"
        for layer, shapes in self.pours.items():
            if not any(_polygon_reach(point, shape) <= -(self.radius + ZONE_INSET_MM) for shape in shapes):
                return f"ngoài zone GND của {layer}"
        for kind, thing, keep, label in self.items.near(point):
            if kind == "pad":
                if room._spot_on_pad(thing, point)[1] - self.radius < keep + SLACK_MM:
                    return label
            elif kind == "track":
                if model.point_segment_distance(point, thing["a"], thing["b"]) - thing["w"] / 2 - self.radius < keep + SLACK_MM:
                    return label
            elif kind == "via":
                if math.dist(point, thing["at"]) - thing["size"] / 2 - self.radius < keep + SLACK_MM:
                    return label
            elif _polygon_reach(point, thing) < self.radius - 1e-9:
                return label
        return None

    def cells(self):
        """Các điểm của lưới dò (bước CELL_MM, canh theo góc trên trái của board) mà tại đó đặt được một via khâu."""
        if not self.board.outline:
            return []
        left, top, right, bottom = self.board.outline
        out = []
        for row in range(int(round((bottom - top) / CELL_MM)) + 1):
            for column in range(int(round((right - left) / CELL_MM)) + 1):
                point = (round(left + column * CELL_MM, 4), round(top + row * CELL_MM, 4))
                if self.blocked(point) is None:
                    out.append(point)
        return out

    def fence_candidates(self, names):
        """Chỗ đứng của via chắn dọc hai bên mọi track thuộc `names`: [{"at", "net", "layer", "side", "key", "along", "ok"}], theo thứ tự xác định.

        Mỗi đoạn track được dò từ đầu có toạ độ nhỏ hơn; "side" +1 / -1 là bên trái / bên phải của hướng đó. Tâm via cách trục track nửa bề rộng track cộng
        khe quy định (track_keep) cộng bán kính via. "ok" là chỗ đó có đặt được không. "key" gom các chỗ đứng của cùng một bên của cùng một đoạn track.
        """
        segments = []
        for segment in self.board.segments:
            if segment["net"] not in names or segment.get("kind", "segment") != "segment":
                continue
            start, end = sorted((tuple(round(value, 4) for value in segment["a"]), tuple(round(value, 4) for value in segment["b"])))
            if math.dist(start, end) > 1e-6:
                segments.append((segment["net"], segment["layer"], start, end, segment["w"]))
        out = []
        for net, layer, start, end, width in sorted(set(segments)):
            length = math.dist(start, end)
            unit = ((end[0] - start[0]) / length, (end[1] - start[1]) / length)
            normal = (-unit[1], unit[0])
            offset = width / 2 + self.track_keep(width) + self.radius + NUDGE_MM
            count = max(1, int(math.ceil(length / STEP_MM)))
            for side in (1, -1):
                for index in range(count + 1):
                    along = length * index / count
                    point = (round(start[0] + unit[0] * along + normal[0] * side * offset, 4), round(start[1] + unit[1] * along + normal[1] * side * offset, 4))
                    out.append({"at": point, "net": net, "layer": layer, "side": side, "key": (net, layer, start, end, side), "along": round(along, 4),
                                "origin": start, "normal": normal, "half": width / 2,
                                "mm": length / count if 0 < index < count else length / count / 2, "ok": self.blocked(point) is None})
        return out


def _grid_nodes(board, limits):
    """Các nút của lưới vuông bước grid_mm, canh giữa phần board mà via đứng được (cách mép edge_mm cộng bán kính via)."""
    if not board.outline:
        return []
    left, top, right, bottom = board.outline
    margin, pitch = limits["edge_mm"] + limits["via_mm"][0] / 2, limits["grid_mm"]

    def line(low, high):
        span = (high - margin) - (low + margin)
        if span < 0:
            return []
        count = int(math.floor(span / pitch + 1e-9)) + 1
        first = low + margin + (span - (count - 1) * pitch) / 2
        return [round(first + index * pitch, 4) for index in range(count)]

    return [(x, y) for y in line(top, bottom) for x in line(left, right)]


def _nearest(point, spots):
    return min((math.dist(point, spot) for spot in spots), default=math.inf)


def whole_board(board, spots, reach, cell=CELL_MM):
    """Từ mọi điểm của hình chữ nhật bao board (tâm các ô `cell` mm) tới chỗ nối đất gần nhất, KHÔNG xét chỗ đó có đặt được via hay không.

    Đo được trên board bất kỳ, kể cả board không đổ đồng GND ở hai lớp ngoài (board 4 lớp có mặt đất ở lớp trong), nên dùng để so với board bên ngoài.
    {"q50_mm", "q90_mm", "max_mm", "beyond_pct": phần diện tích xa mọi chỗ nối đất hơn `reach`}; None nếu board không có đường bao.
    """
    if not board.outline:
        return None
    if not spots:
        return {"q50_mm": None, "q90_mm": None, "max_mm": None, "beyond_pct": 100.0}
    left, top, right, bottom = board.outline
    columns, rows = max(1, int(round((right - left) / cell))), max(1, int(round((bottom - top) / cell)))
    distances = sorted(_nearest((left + (column + 0.5) * (right - left) / columns, top + (row + 0.5) * (bottom - top) / rows), spots)
                       for row in range(rows) for column in range(columns))
    pick = lambda share: round(distances[min(len(distances) - 1, int(share * len(distances)))], 2)
    return {"q50_mm": pick(0.5), "q90_mm": pick(0.9), "max_mm": round(distances[-1], 2),
            "beyond_pct": round(100.0 * sum(1 for value in distances if value > reach + 1e-9) / len(distances), 1)}


def escorts(candidate, spots, reach):
    """Những chỗ nối đất trong `spots` đi kèm chỗ đứng `candidate` của một via chắn: cách nó không quá `reach` và đứng cùng bên track (ngoài mép track ở bên đó)."""
    origin, normal, side, half = candidate["origin"], candidate["normal"], candidate["side"], candidate["half"]
    return [spot for spot in spots if math.dist(candidate["at"], spot) <= reach + 1e-9
            and ((spot[0] - origin[0]) * normal[0] + (spot[1] - origin[1]) * normal[1]) * side > half]


def place(board, names, limits=None, field=None):
    """Những via khâu và via chắn cần đặt thêm trên `board` (chưa có via khâu): [{"at": (x, y), "kind": "fence" | "grid" | "fill", "beside": net}].

    `names`: các net cần hàng chắn (fence_nets). Không đụng tới board; refkit/plan.py đặt đúng các toạ độ này rồi mới fill zone.
    """
    limits = dict(limits or house())
    field = field or Field(board, limits)
    spots = [tie["at"] for tie in ties(board, field.nets)]
    new = []
    for candidate in field.fence_candidates(names):          # (a) hàng chắn
        if candidate["ok"] and not escorts(candidate, spots, limits["fence_reach_mm"]) and _nearest(candidate["at"], spots) >= limits["spacing_mm"] - 1e-9:
            spots.append(candidate["at"])
            new.append({"at": candidate["at"], "kind": "fence", "beside": candidate["net"]})
    for node in _grid_nodes(board, limits):                  # (b) lưới
        if field.blocked(node) is None and _nearest(node, spots) >= limits["grid_mm"] / 2 - 1e-9:
            spots.append(node)
            new.append({"at": node, "kind": "grid", "beside": None})
    cells = field.cells()                                    # (c) lấp chỗ còn hở
    far = [_nearest(cell, spots) for cell in cells]
    reach, floor = limits["reach_mm"], limits["grid_mm"] / 2
    while True:
        bare = [cell for cell, distance in zip(cells, far) if distance > reach + 1e-9]
        if not bare:
            break
        best = None
        for cell, distance in zip(cells, far):
            if distance < floor - 1e-9 or _nearest(cell, bare) > reach:
                continue
            covered = [math.dist(cell, other) for other in bare if math.dist(cell, other) <= reach + 1e-9]
            score = (-len(covered), round(math.fsum(covered), 6), cell[1], cell[0])
            if covered and (best is None or score < best[0]):
                best = (score, cell)
        if best is None:                                     # không xảy ra: chính một ô còn hở luôn là chỗ đặt được
            break
        spots.append(best[1])
        new.append({"at": best[1], "kind": "fill", "beside": None})
        far = [min(distance, math.dist(cell, best[1])) for cell, distance in zip(cells, far)]
    return new


def _regions(points, step):
    """Gom các điểm lưới kề nhau (8 hướng) thành từng vùng."""
    left = {(int(round(point[0] / step)), int(round(point[1] / step))): point for point in points}
    out = []
    while left:
        key, point = left.popitem()
        stack, members = [key], [point]
        while stack:
            column, row = stack.pop()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    other = (column + dx, row + dy)
                    if other in left:
                        members.append(left.pop(other))
                        stack.append(other)
        out.append(sorted(members))
    return sorted(out, key=lambda members: (-len(members), members[0]))


def survey(board, names=None, limits=None, topology=None):
    """Đo bốn điều của quy ước trên một board. `names`: các net cần hàng chắn (mặc định fence_nets(board, topology)).

    Trả về {"limits", "ties", "vias", "through", "per_cm2", "nearest_mm", "pads": {...}, "close": [...], "cover": {...}, "whole": {...}, "fence": {...},
    "kinds": số chỗ nối đất theo loại mà classify() đoán ("pad", "fence", "stitch", "through")}.
    """
    limits = dict(limits or house())
    field = Field(board, limits)
    names = set(names) if names is not None else fence_nets(board, topology, tuple(limits["fence_classes"]))
    found = ties(board, field.nets)
    spots = [tie["at"] for tie in found]
    free = [tie for tie in found if tie["kind"] == "via"]
    left, top, right, bottom = board.outline or (0.0, 0.0, 0.0, 0.0)
    area = (right - left) * (bottom - top)
    # 1. số via quanh từng pad GND dán
    by_count, over, serving = collections.Counter(), [], []
    ground_pads = [pad for pad in board.pads() if pad.net in field.nets and not pad.drill]
    for pad in ground_pads:
        beside = [tie for tie in free if room._spot_on_pad(pad, tie["at"])[1] - tie["radius"] <= field.tie + 1e-9]
        serving.append((pad, {tie["at"] for tie in beside}))
        by_count[min(len(beside), limits["pad_vias_max"] + 1)] += 1
        if len(beside) > limits["pad_vias_max"]:
            over.append({"pad": pad.name, "vias": len(beside)})
    # 2. hai via GND đứng sát nhau mà không cùng phục vụ một pad
    close = []
    for index, first in enumerate(free):
        for second in free[index + 1:]:
            distance = math.dist(first["at"], second["at"])
            if distance < limits["spacing_mm"] - 1e-9 and not any(first["at"] in group and second["at"] in group for _, group in serving):
                close.append({"a": [round(value, 3) for value in first["at"]], "b": [round(value, 3) for value in second["at"]], "mm": round(distance, 3)})
    gaps = [min(math.dist(tie["at"], other["at"]) for other in found if other is not tie) for tie in found] if len(found) > 1 else []
    # 3. rải đều
    cells = field.cells()
    far = [_nearest(cell, spots) for cell in cells]
    bare = [cell for cell, distance in zip(cells, far) if distance > limits["reach_mm"] + 1e-9]
    worst = max(zip(far, cells), default=(0.0, None))
    regions = [{"at": [round(sum(point[0] for point in members) / len(members), 2), round(sum(point[1] for point in members) / len(members), 2)],
                "mm2": round(len(members) * CELL_MM * CELL_MM, 2), "far_mm": round(max(_nearest(point, spots) for point in members), 2)}
               for members in _regions(bare, CELL_MM)]
    # 4. hàng chắn
    candidates = field.fence_candidates(names)
    runs, total, able, kept, open_mm = [], 0.0, 0.0, 0.0, 0.0
    group = []
    for candidate in candidates + [None]:
        escorted = candidate is not None and bool(escorts(candidate, spots, limits["fence_reach_mm"]))
        lone = candidate is not None and candidate["ok"] and not escorted and _nearest(candidate["at"], spots) >= limits["spacing_mm"] - 1e-9
        if candidate is not None:
            total += candidate["mm"]
            able += candidate["mm"] if candidate["ok"] else 0.0
            kept += candidate["mm"] if escorted else 0.0
            open_mm += candidate["mm"] if lone else 0.0
        if group and (not lone or candidate["key"] != group[-1]["key"] or candidate["along"] - group[-1]["along"] > 2 * STEP_MM + 1e-6):
            runs.append({"net": group[0]["net"], "layer": group[0]["layer"], "mm": round(math.fsum(item["mm"] for item in group), 2),
                         "from": [round(value, 2) for value in group[0]["at"]], "to": [round(value, 2) for value in group[-1]["at"]]})
            group = []
        if lone:
            group.append(candidate)
    out = {"limits": limits, "ties": len(found), "vias": len(free), "through": len(found) - len(free),
            "per_cm2": round(100.0 * len(found) / area, 2) if area else None, "nearest_mm": round(min(gaps), 3) if gaps else None,
            "pads": {"count": len(ground_pads), "by_vias": {str(count): by_count[count] for count in sorted(by_count)}, "over": over},
            "close": sorted(close, key=lambda item: (item["mm"], item["a"], item["b"])),
            "cover": {"able_mm2": round(len(cells) * CELL_MM * CELL_MM, 1), "bare_mm2": round(len(bare) * CELL_MM * CELL_MM, 1), "far_mm": round(worst[0], 2) if cells else None,
                      "far_at": list(worst[1]) if cells else None, "regions": regions},
            "whole": whole_board(board, spots, limits["reach_mm"]),
            "fence": {"nets": sorted(names), "sides_mm": round(total, 1), "able_mm": round(able, 1), "kept_mm": round(kept, 1), "open_mm": round(open_mm, 1),
                      "runs": sorted(runs, key=lambda run: (-run["mm"], run["net"], run["from"]))},
            "points": {"ties": found, "cells": cells, "bare": bare, "candidates": candidates}}
    out["kinds"] = dict(collections.Counter(classify(out, field)))
    return out


def summary(found):
    """Bản tóm tắt ghi vào score.json (metrics.stitch)."""
    fence, cover = found["fence"], found["cover"]
    return {"ties": found["ties"], "vias": found["vias"], "through": found["through"], "vias_by_kind": {kind: found["kinds"].get(kind, 0) for kind in ("pad", "fence", "stitch")},
            "per_cm2": found["per_cm2"], "nearest_mm": found["nearest_mm"],
            "pads": found["pads"]["count"], "pads_by_vias": found["pads"]["by_vias"], "pads_over": len(found["pads"]["over"]), "close_pairs": len(found["close"]),
            "able_mm2": cover["able_mm2"], "bare_mm2": cover["bare_mm2"], "bare_regions": len(cover["regions"]), "far_mm": cover["far_mm"],
            "whole_q90_mm": (found["whole"] or {}).get("q90_mm"), "whole_max_mm": (found["whole"] or {}).get("max_mm"), "whole_beyond_pct": (found["whole"] or {}).get("beyond_pct"),
            "fence_nets": len(fence["nets"]), "fence_sides_mm": fence["sides_mm"], "fence_able_mm": fence["able_mm"], "fence_kept_mm": fence["kept_mm"],
            "fence_open_mm": fence["open_mm"], "fence_open_runs": len(fence["runs"])}


def problems(found):
    """Từng chỗ trái quy ước thành một dòng chữ; rỗng nếu board đạt."""
    limits, tie = found["limits"], ground.house_limit()
    out = [f"pad GND {item['pad']} có {item['vias']} via GND trong {tie:g} mm quanh nó (quy ước: 1 - {limits['pad_vias_max']} via là đủ)" for item in found["pads"]["over"]]
    out += [f"hai via GND tại {tuple(item['a'])} và {tuple(item['b'])} cách nhau {item['mm']:g} mm (quy ước: từ {limits['spacing_mm']:g} mm, trừ hai via của cùng một pad)"
            for item in found["close"]]
    out += [f"vùng {region['mm2']:g} mm² quanh {tuple(region['at'])} đặt được via khâu nhưng chỗ nối đất gần nhất cách {region['far_mm']:g} mm (quy ước: không quá {limits['reach_mm']:g} mm)"
            for region in found["cover"]["regions"]]
    out += [f"{run['net']} ({run['layer']}): {run['mm']:g} mm dọc một bên track, từ {tuple(run['from'])} tới {tuple(run['to'])}, đặt được via chắn nhưng bên đó không có chỗ nối đất nào "
            f"trong {limits['fence_reach_mm']:g} mm" for run in found["fence"]["runs"]]
    return out


RENDER_COLOURS = {"background": (16, 22, 28), "pour": (66, 50, 34), "outline": (214, 204, 60), "pad": (104, 70, 70), "track": (120, 80, 80), "track_other_layer": (52, 72, 110),
                  "fence_net": (232, 150, 60), "able": (30, 52, 44), "bare": (150, 40, 40), "pad_via": (235, 235, 235), "fence_via": (90, 220, 255),
                  "stitch_via": (120, 235, 130), "through": (190, 170, 110), "open": (255, 70, 70)}


def classify(found, field=None):
    """Mỗi via GND thuộc loại nào, đoán theo chỗ đứng (file board không ghi lý do của từng via): "pad" (trong tie_max_mm quanh một pad GND dán),
    "fence" (đứng đúng cự ly via chắn cạnh một track cần hàng chắn) hay "stitch" (còn lại)."""
    board = field.board if field else None
    tie = ground.house_limit()
    pads = [pad for pad in board.pads() if pad.net in field.nets and not pad.drill] if board else []
    spots = collections.defaultdict(list)
    for candidate in found["points"]["candidates"]:
        spots[(int(candidate["at"][0] // 1.0), int(candidate["at"][1] // 1.0))].append(candidate["at"])
    out = []
    for item in found["points"]["ties"]:
        if item["kind"] == "through":
            out.append("through")
        elif any(room._spot_on_pad(pad, item["at"])[1] - item["radius"] <= tie + 1e-9 for pad in pads):
            out.append("pad")
        else:
            column, row = int(item["at"][0] // 1.0), int(item["at"][1] // 1.0)
            near = [spot for dx in (-1, 0, 1) for dy in (-1, 0, 1) for spot in spots.get((column + dx, row + dy), ())]
            out.append("fence" if any(math.dist(spot, item["at"]) <= STEP_MM for spot in near) else "stitch")
    return out


def render(board, found, region=None, scale=30, field=None):
    """Ảnh soi (cần Pillow): nền nâu sẫm là VÙNG ĐỔ ĐỒNG GND THẬT của F.Cu (filled_polygon KiCad đã fill), nền đen là chỗ không có đồng (khe quanh track và pad,
    ngoài zone); pad F.Cu đỏ sẫm, track B.Cu lam sẫm, track cần hàng chắn màu cam; phủ lên đồng đổ: lục sẫm là chỗ đặt được via khâu, đỏ sẫm là chỗ đặt được
    mà còn xa mọi chỗ nối đất; via cạnh pad GND trắng, via chắn lam nhạt, via khâu lục, chân xuyên lỗ GND vàng sẫm; chấm đỏ là chỗ thiếu via chắn."""
    from PIL import Image, ImageDraw
    from refkit import geometry
    colours = RENDER_COLOURS
    field = field or Field(board, found["limits"])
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

    def dot(point, radius_mm, colour, hole_mm=0.0):
        centre, radius = px(point), radius_mm * zoom
        draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], fill=colour)
        if hole_mm:
            inner = hole_mm * zoom
            draw.ellipse([centre[0] - inner, centre[1] - inner, centre[0] + inner, centre[1] + inner], fill=colours["background"])

    for zone in board.zones:                                 # vùng đổ đồng thật của F.Cu, nằm dưới mọi thứ khác
        if zone["net"] in field.nets and not zone["keepout"]:
            for fill_layer, shape in zone.get("fills", []):
                if fill_layer == "F.Cu" and len(shape) >= 3:
                    draw.polygon([px(point) for point in shape], fill=colours["pour"])
    half = CELL_MM / 2
    bare = set(found["points"]["bare"])
    for cell in found["points"]["cells"]:
        draw.rectangle([px((cell[0] - half, cell[1] - half)), px((cell[0] + half, cell[1] + half))], fill=colours["bare" if cell in bare else "able"])
    names = set(found["fence"]["nets"])
    for back in (True, False):
        for segment in board.segments:
            if (segment["layer"] == "B.Cu") == back:
                colour = colours["fence_net"] if segment["net"] in names and not back else colours["track_other_layer" if back else "track"]
                thickness = max(over, int(round(segment["w"] * zoom)))
                a, b = px(segment["a"]), px(segment["b"])
                draw.line([a, b], fill=colour, width=thickness)
                for centre in (a, b):
                    draw.ellipse([centre[0] - thickness / 2, centre[1] - thickness / 2, centre[0] + thickness / 2, centre[1] + thickness / 2], fill=colour)
    for pad in board.pads():
        if pad.through or pad.on_layer("F.Cu"):
            geometry._paint_pad(draw, px, pad, colours["pad"], zoom, colours["background"])
    for via in board.vias:
        if via["net"] not in field.nets:
            dot(via["at"], via["size"] / 2, (150, 156, 164), via["drill"] / 2)
    kinds = classify(found, field)
    for item, kind in zip(found["points"]["ties"], kinds):
        colour = {"through": colours["through"], "pad": colours["pad_via"], "fence": colours["fence_via"], "stitch": colours["stitch_via"]}[kind]
        dot(item["at"], item["radius"], colour, 0.15)
    limit = found["limits"]["fence_reach_mm"]
    spots = [item["at"] for item in found["points"]["ties"]]
    for candidate in found["points"]["candidates"]:
        if candidate["ok"] and not escorts(candidate, spots, limit) and _nearest(candidate["at"], spots) >= found["limits"]["spacing_mm"] - 1e-9:
            dot(candidate["at"], 0.12, colours["open"])
    if board.outline:
        draw.rectangle([px((board.outline[0], board.outline[1])), px((board.outline[2], board.outline[3]))], outline=colours["outline"], width=max(2, int(0.06 * zoom)))
    return picture.resize((size[0] // over, size[1] // over), Image.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb")
    parser.add_argument("--topo", help="mã topology (T37): lấy net nguồn và cặp vi sai từ lớp net của dataset; không có thì đoán theo tên net")
    parser.add_argument("--house", action="store_true", help="mã thoát 1 nếu còn chỗ trái quy ước")
    parser.add_argument("--plan", action="store_true", help="in những via sẽ được đặt thêm theo luật (không ghi gì vào board)")
    parser.add_argument("--png", help="ghi ảnh soi ra file này (cần Pillow)")
    parser.add_argument("--region", help="x0,y0,x1,y1 (mm) cho --png")
    parser.add_argument("--scale", type=float, default=30.0, help="điểm ảnh trên mm cho --png")
    args = parser.parse_args()
    board = model.Board(args.pcb)
    topology = None
    if args.topo:
        with open(os.path.join(ROOT, "dataset", "topologies.json"), encoding="utf-8") as handle:
            topology = next(item for item in json.load(handle)["topologies"] if item["id"] == args.topo)
    if args.plan:
        limits = house()
        for item in place(board, fence_nets(board, topology, tuple(limits["fence_classes"])), limits):
            print(json.dumps({"at": list(item["at"]), "kind": item["kind"], "beside": item["beside"]}, ensure_ascii=False))
        return
    found = survey(board, topology=topology)
    for text in problems(found):
        print("VIA KHÂU: " + text)
    print(json.dumps(summary(found), ensure_ascii=False))
    if args.png:
        region = tuple(float(value) for value in args.region.split(",")) if args.region else None
        render(board, found, region=region, scale=args.scale).save(args.png)
    sys.exit(1 if args.house and problems(found) else 0)


if __name__ == "__main__":
    main()
