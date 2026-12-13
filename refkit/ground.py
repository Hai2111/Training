#!/usr/bin/env python3
"""Pad GND nối đất thế nào: có track không, và via (hoặc chân xuyên lỗ) GND gần nhất trên cùng đảo đồng cách mép pad bao xa.

    python -m refkit.ground board.kicad_pcb                 tóm tắt (JSON)
    python -m refkit.ground board.kicad_pcb --pads          từng pad GND dán
    python -m refkit.ground board.kicad_pcb --house         kiểm quy ước của bộ thiết kế tham chiếu; mã thoát 1 nếu vi phạm
    python -m refkit.ground board.kicad_pcb --spots U1.7    những chỗ đặt được một via quanh pad U1.7, kèm khe hở còn dư (pad trùng số: J2.SH#3)
    python -m refkit.ground board.kicad_pcb --via 6.2,6.9   khe hở còn dư của một via GND đặt tại toạ độ đó
    ... --pad-gap 0.1                                       khe tối thiểu tới pad dán cùng net cho --spots/--via (mặc định 0.15 mm)
    python -m refkit.ground board.kicad_pcb --islands       từng đảo đồng GND của từng lớp: diện tích, số via, số chân xuyên lỗ, pad dán trên nó
    python -m refkit.ground board.kicad_pcb --pour          khe giữa vùng đổ đồng và từng bề rộng track; từng via GND được đồng đổ phủ tới đâu
    python -m refkit.ground board.kicad_pcb --png gnd.png   ảnh soi nối đất: vùng đổ đồng THẬT, pad/via/track GND tô sáng, vạch pad - via
    ... --region 0,0,12,8 --scale 80 --layer F.Cu           vùng (mm), điểm ảnh trên mm và lớp đồng của ảnh
    ... --net GND                                           mặc định: mọi net có tên kiểu GND

Quy ước của bộ thiết kế tham chiếu (yêu cầu của chủ repo): PAD GND KHÔNG ĐI DÂY. Đổ zone GND trên lớp của pad và đặt một via GND
ngay cạnh pad; pad nối với via qua vùng đổ đồng, via nối xuống mặt GND ở lớp kia. Chân xuyên lỗ GND tự nó là chỗ nối hai lớp.
house_problems() kiểm năm điều: không còn track GND; mọi pad GND dán nằm trên vùng đổ đồng; mỗi pad có via hoặc chân xuyên lỗ GND
trong tầm nhìn, cách mép pad không quá ground_house.tie_max_mm của refkit/limits.json; đồng đổ cách một track rộng w (khác net) không dưới w
(pour_problems: "pour zone cho trace nguồn rộng w thì clearance bằng w", hệ số ở ground_house.pour_gap_over_track_width); và đồng đổ phủ kín
vành của mọi via GND (via_cover_problems: via đứng sát một track rộng sẽ nằm trong dải đồng đổ đã lùi ra). Đó là chuẩn riêng của refdesigns/:
phần lớn board thật bên ngoài vẫn đi dây GND và để một khe hở zone chung cho mọi bề rộng track (evidence/external/ground.json), nên
refkit/score.py KHÔNG trừ điểm một board vì những điều này; nó chỉ trừ khi pad GND ở xa mọi via/chân xuyên lỗ (R_GND_TIE).

Module này đo đúng điều đó trên file board đã fill zone:
  * "traced": pad có track GND chạm vào (cùng lớp) hay không;
  * "tie_mm": khoảng cách đồng-đồng từ mép pad tới via GND hoặc chân xuyên lỗ GND gần nhất mà từ pad NHÌN THẲNG TỚI ĐƯỢC TRÊN ĐỒNG:
    via nằm trên cùng đảo đồng với pad (đảo đồng = một đa giác filled_polygon của zone trên lớp của pad) và đoạn thẳng nối chúng
    không cắt mép đảo, tức là không vắt qua đồng khác net hay khe hở quanh đồng đó ("how": "zone"). Đoạn thẳng được phép rời pad ở điểm gần via nhất,
    ở tâm pad hoặc ở trung điểm một mép pad. Via ở gần nhưng bị một track hay một pad khác net chắn thì không được tính.
    Không có via nào nhìn thẳng tới được thì lấy via gần nhất trên cùng đảo và ghi "zone, vòng": đồng có nối nhưng phải đi vòng,
    con số là khoảng cách thẳng nên thấp hơn đường thật. Pad không nằm trên đảo nào thì tính theo đường track ("track").
    Pad có sẵn chân xuyên lỗ cùng net nằm trong nó (via tản nhiệt của footprint) thì tie_mm = 0.
Zone chưa fill (board chưa qua KiCad) thì lấy đường bao zone làm đảo đồng và ghi "unfilled": đó là giả định lạc quan.
Việc pad có thật sự nối với zone hay không vẫn do DRC của KiCad phán (unconnected_items); ở đây pad chỉ cần chạm đa giác fill.
"""
import argparse
import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model

GROUND_NAMES = ("GND", "GNDD", "GNDA", "AGND", "DGND", "PGND", "VSS", "EARTH")


def ground_nets(board):
    """Các net nối đất theo tên (GND, /GND, GNDA, VSS…) có ít nhất một pad."""
    names = {pad.net for pad in board.pads() if pad.net}
    return sorted(name for name in names if name.strip("/").upper().rsplit("/", 1)[-1] in GROUND_NAMES)


def pad_layer(pad):
    return next((layer for layer in pad.layers if layer.endswith(".Cu") and "*" not in layer and "&" not in layer), "F.Cu")


def edge_distance(pad, point):
    """Khoảng cách từ mép pad (hình chữ nhật đã xoay) tới một điểm; 0 nếu điểm nằm trong pad."""
    local = model.rotate(point[0] - pad.at[0], point[1] - pad.at[1], -pad.angle)
    return math.hypot(max(abs(local[0]) - pad.size[0] / 2, 0.0), max(abs(local[1]) - pad.size[1] / 2, 0.0))


def _samples(pad, reach=0.8):
    """Tâm pad và bốn điểm nằm trong pad gần bốn mép: pad chạm đảo đồng khi một trong các điểm này nằm trong đa giác fill."""
    out = [pad.at]
    for sx, sy in ((reach, 0), (-reach, 0), (0, reach), (0, -reach)):
        dx, dy = model.rotate(sx * pad.size[0] / 2, sy * pad.size[1] / 2, pad.angle)
        out.append((pad.at[0] + dx, pad.at[1] + dy))
    return out


def _exits(pad, target):
    """Những điểm của pad mà đồng có thể rời pad để đi thẳng tới `target`: điểm gần target nhất, tâm pad và trung điểm bốn mép."""
    return [nearest_on(pad, target)] + _samples(pad, reach=1.0)


class Islands:
    """Các đảo đồng của một net trên từng lớp, lấy từ filled_polygon của zone."""

    def __init__(self, board, net):
        self.shapes, self.unfilled = {}, False
        self.relief, self.walls = {}, {}             # (lớp, chỉ số) -> bề rộng khe nan nhiệt (0 nếu nối đặc); -> các cạnh thật của đảo
        for zone in board.zones:
            if zone["net"] != net or zone["keepout"]:
                continue
            fills = list(zone.get("fills", []))
            if not fills and len(zone["outline"]) >= 3:        # chưa fill: coi cả đường bao là một đảo
                fills, self.unfilled = [(layer, zone["outline"]) for layer in zone["layers"]], True
            for layer, shape in fills:
                xs, ys = zip(*shape)
                self.shapes.setdefault(layer, []).append((shape, (min(xs), min(ys), max(xs), max(ys))))
                self.relief[(layer, len(self.shapes[layer]) - 1)] = 0.0 if zone.get("connect", "yes") == "yes" else zone.get("thermal_gap", 0.5)

    def _walls(self, layer, index):
        """Cạnh của đảo, bỏ các khe rộng 0 mà KiCad dùng để nối lỗ vào biên (một cạnh đi rồi chính cạnh đó đi ngược lại)."""
        key = (layer, index)
        if key not in self.walls:
            shape = self.shapes[layer][index][0]
            tidy = [(round(x, 5), round(y, 5)) for x, y in shape]
            edges = [(a, b) for a, b in zip(tidy, tidy[1:] + tidy[:1]) if a != b]
            seen = set(edges)
            self.walls[key] = [(a, b) for a, b in edges if (b, a) not in seen]
        return self.walls[key]

    def clear(self, layer, index, start, end):
        """Đoạn thẳng start-end có nằm trọn trên đồng của đảo không: không cắt cạnh nào của đảo và trung điểm nằm trong đảo."""
        if math.dist(start, end) < 1e-6:
            return True
        low_x, high_x = min(start[0], end[0]), max(start[0], end[0])
        low_y, high_y = min(start[1], end[1]), max(start[1], end[1])
        side = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
        for a, b in self._walls(layer, index):
            if max(a[0], b[0]) < low_x or min(a[0], b[0]) > high_x or max(a[1], b[1]) < low_y or min(a[1], b[1]) > high_y:
                continue
            d1, d2, d3, d4 = side(a, b, start), side(a, b, end), side(start, end, a), side(start, end, b)
            if (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0):
                return False
        middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        return model.point_in_polygon(middle, self.shapes[layer][index][0])

    def of_points(self, layer, points):
        """Chỉ số các đảo trên `layer` chứa ít nhất một điểm."""
        out = set()
        for index, (shape, box) in enumerate(self.shapes.get(layer, [])):
            for point in points:
                if box[0] <= point[0] <= box[2] and box[1] <= point[1] <= box[3] and model.point_in_polygon(point, shape):
                    out.add(index)
                    break
        return out

    def of_pad(self, layer, pad, slack=0.02):
        """Các đảo mà pad chạm vào: đồng phủ lên pad (nối đặc), hoặc một nan nhiệt của đảo đi vào trong pad."""
        out = self.of_points(layer, _samples(pad))
        reach = max(pad.size) / 2 + slack
        for index, (shape, box) in enumerate(self.shapes.get(layer, [])):
            if index in out or not (box[0] - reach <= pad.at[0] <= box[2] + reach and box[1] - reach <= pad.at[1] <= box[3] + reach):
                continue
            if any(abs(vertex[0] - pad.at[0]) <= reach and abs(vertex[1] - pad.at[1]) <= reach and pad.contains(vertex, slack) for vertex in shape):
                out.add(index)
        return out


def nearest_on(pad, point):
    """Điểm trên pad (hình chữ nhật đã xoay) gần `point` nhất."""
    local = model.rotate(point[0] - pad.at[0], point[1] - pad.at[1], -pad.angle)
    held = (max(-pad.size[0] / 2, min(pad.size[0] / 2, local[0])), max(-pad.size[1] / 2, min(pad.size[1] / 2, local[1])))
    dx, dy = model.rotate(held[0], held[1], pad.angle)
    return (pad.at[0] + dx, pad.at[1] + dy)


def _shift(start, end, length):
    """Điểm cách `start` một đoạn `length` về phía `end` (không vượt quá end)."""
    total = math.dist(start, end)
    if total <= length or total < 1e-9:
        return end
    return (start[0] + (end[0] - start[0]) * length / total, start[1] + (end[1] - start[1]) * length / total)


def _track_tie(copper, pad):
    """Đường track ngắn nhất từ pad tới một via hoặc chân xuyên lỗ cùng net; None nếu không có."""
    import heapq
    start = ("p", copper.pads.index(pad))
    best, heap, counter = {start: 0.0}, [(0.0, 0, start)], 1
    while heap:
        cost, _, node = heapq.heappop(heap)
        if node[0] == "v":
            return cost, "via"
        if node[0] == "p" and node != start and copper.pads[node[1]].through:
            return cost, copper.pads[node[1]].name
        if cost > best.get(node, math.inf):
            continue
        for other, length in copper.edges.get(node, {}).items():
            if other != ("z",) and cost + length < best.get(other, math.inf):
                best[other] = cost + length
                heapq.heappush(heap, (cost + length, counter, other))
                counter += 1
    return None, None


def survey(board, nets=None):
    """Từng pad GND dán của board: {"pad", "net", "layer", "at", "zone", "traced", "tie_mm", "tie", "how"}; kèm tổng track và via của các net đó.

    Pad nối đất qua vùng đổ đồng còn có "line": hai đầu của đoạn thẳng từ pad tới via/chân xuyên lỗ được tính (render() vẽ đoạn này).
    "via_cover": đồng đổ phủ từng via nối đất tới đâu (via_cover); "pour": khe giữa đồng đổ và từng đoạn track khác net (pour_gaps).
    """
    nets = list(nets) if nets is not None else ground_nets(board)
    pads, tracks, vias, unfilled = [], [], 0, False
    for net in nets:
        islands = Islands(board, net)
        unfilled = unfilled or islands.unfilled
        copper = model.Copper(board, net, zones_connect=False)
        tracks += copper.segments
        vias += len(copper.vias)
        through = [pad for pad in copper.pads if pad.through]
        for pad in copper.pads:
            if pad.through:
                continue
            layer = pad_layer(pad)
            traced = any(segment["layer"] == layer and model.point_segment_distance(pad.at, segment["a"], segment["b"]) <= max(pad.size) / 2 + segment["w"] / 2
                         and (pad.contains(segment["a"], 0.005) or pad.contains(segment["b"], 0.005)
                              or model.point_segment_distance(pad.at, segment["a"], segment["b"]) <= min(pad.size) / 2)
                         for segment in copper.segments)
            entry = {"pad": pad.name, "net": net, "layer": layer, "at": [round(pad.at[0], 3), round(pad.at[1], 3)], "traced": traced,
                     "zone": False, "tie_mm": None, "tie": None, "how": None}
            inside = [other for other in through if pad.gap_to(other) <= 0]      # via tản nhiệt của footprint nằm ngay trong pad
            if inside:
                entry.update({"tie_mm": 0.0, "tie": inside[0].name, "how": "pad"})
            home = islands.of_pad(layer, pad)
            if home:
                entry["zone"] = True
                ties = []                                # (khe đồng-đồng, tên, các đảo chung, điểm trên pad, điểm trên via/chân, có phải pad không)
                for via in copper.vias:
                    shared = islands.of_points(layer, [via["at"]]) & home
                    if shared:
                        ties.append((max(edge_distance(pad, via["at"]) - via["size"] / 2, 0.0), f"via ({via['at'][0]:.3f}, {via['at'][1]:.3f})",
                                     shared, nearest_on(pad, via["at"]), via["at"], False))
                for other in through:
                    shared = islands.of_pad(layer, other) & home
                    if shared:
                        near = nearest_on(pad, other.at)
                        ties.append((pad.gap_to(other), other.name, shared, near, nearest_on(other, near), True))
                ties.sort(key=lambda item: item[0])
                if ties and entry["tie_mm"] is None:
                    seen = None
                    for gap, name, shared, here, there, is_pad in ties[:8]:      # via gần nhất mà từ pad nhìn thẳng tới được trên đồng
                        for index in shared:
                            relief = islands.relief.get((layer, index), 0.0)
                            for leave in ([here] if relief else _exits(pad, there)):          # nối đặc: đồng rời pad ở điểm nào cũng được
                                start = _shift(leave, there, relief + 0.05) if relief else leave
                                finish = _shift(there, leave, relief + 0.05) if relief and is_pad else there
                                if islands.clear(layer, index, start, finish):
                                    seen = (gap, name, leave, there)
                                    break
                            if seen:
                                break
                        if seen:
                            break
                    gap, name, here, there = seen or (ties[0][0], ties[0][1], ties[0][3], ties[0][4])
                    entry.update({"tie_mm": round(gap, 3), "tie": name, "how": "zone" if seen else "zone, vòng",
                                  "line": [[round(here[0], 3), round(here[1], 3)], [round(there[0], 3), round(there[1], 3)]]})
            if entry["tie_mm"] is None:
                length, name = _track_tie(copper, pad)
                if length is not None:
                    entry.update({"tie_mm": round(length, 3), "tie": name, "how": "track"})
            pads.append(entry)
    return {"nets": nets, "pads": pads, "track_segments": len(tracks), "track_mm": round(sum(math.dist(s["a"], s["b"]) for s in tracks), 2),
            "vias": vias, "unfilled": unfilled, "via_cover": via_cover(board, nets), "pour": pour_gaps(board)}


def quantile(values, share):
    """Phần tử ở vị trí `share` của dãy đã sắp xếp (không nội suy); None nếu dãy rỗng."""
    return values[min(len(values) - 1, int(share * len(values)))] if values else None


def summary(result):
    """Tóm tắt của survey(): số pad, số pad còn track, tổng track GND, phân bố khoảng cách pad - via.

    "pour_only": pad nằm trên vùng đổ đồng và không có track nào chạm vào (đúng kiểu "via cạnh pad + zone");
    "detour": pad mà via gần nhất trên cùng đảo đồng không nhìn thẳng tới được (đồng phải đi vòng quanh một track khác net);
    "uncovered_vias": số via GND mà đồng đổ không phủ kín vành; "pour_gap": khe giữa đồng đổ và track theo từng bề rộng track,
    "short" = số đoạn track mà đồng đổ đứng gần hơn mức cần (bề rộng của chính track đó, tối thiểu khe hở gốc của zone).
    """
    pads = result["pads"]
    ties = sorted(pad["tie_mm"] for pad in pads if pad["tie_mm"] is not None)
    out = {"nets": result["nets"], "smd_pads": len(pads), "on_zone": sum(1 for pad in pads if pad["zone"]),
           "traced_pads": sum(1 for pad in pads if pad["traced"]), "pour_only": sum(1 for pad in pads if pad["zone"] and not pad["traced"]),
           "track_segments": result["track_segments"], "track_mm": result["track_mm"],
           "vias": result["vias"], "tie_mm": {"p50": quantile(ties, 0.5), "p90": quantile(ties, 0.9), "max": ties[-1] if ties else None},
           "detour": [pad["pad"] for pad in pads if pad["how"] == "zone, vòng"],
           "untied": [pad["pad"] for pad in pads if pad["tie_mm"] is None], "unfilled": result["unfilled"]}
    if "via_cover" in result:                                # via GND mà đồng đổ không phủ kín vành
        out["uncovered_vias"] = len(via_cover_problems(result["via_cover"]))
    if "pour" in result:                                     # khe đồng đổ theo bề rộng track: {"0.4": [số đoạn có đồng đổ bên cạnh, khe nhỏ nhất, khe cần]}
        brief = pour_summary(result["pour"])
        out["pour_gap"] = {"by_width": {width: [row["beside_pour"], row["min_gap_mm"], row["needed_mm"]] for width, row in brief["by_width"].items()},
                           "ok_pct": brief["ok_pct"], "short": len(brief["short"])}
    return out


def house_limit():
    """Khoảng cách mép pad - mép via lớn nhất mà bộ thiết kế tham chiếu cho phép (mm): refkit/limits.json, mục ground_house."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "limits.json"), encoding="utf-8") as handle:
        return float(json.load(handle)["ground_house"]["tie_max_mm"])


def house_problems(result, tie_max=None):
    """Những chỗ một board vi phạm quy ước "pad GND không đi dây: via cạnh pad + zone". Rỗng = đạt.

    Quy ước (yêu cầu của chủ repo, áp cho refdesigns/; KHÔNG phải luật trừ điểm cho board của agent):
      1. không có đoạn track nào trên net GND;
      2. mọi pad GND dán nằm trên vùng đổ đồng GND của chính lớp đó, zone đã fill;
      3. mỗi pad có một via GND hoặc chân xuyên lỗ GND cách mép pad không quá tie_max mm, nhìn thẳng tới được trên đồng;
      4. đồng đổ phủ kín vành của mọi via GND (via_cover_problems);
      5. đồng đổ cách một track rộng w không dưới w, tối thiểu khe hở gốc của zone (pour_problems).
    """
    out = []
    tie_max = house_limit() if tie_max is None else tie_max
    if result["unfilled"]:
        out.append("zone GND chưa fill: chưa kiểm được pad nào thật sự nằm trên đồng")
    if result["track_segments"]:
        out.append(f"còn {result['track_segments']} đoạn track GND ({result['track_mm']} mm)")
    for pad in result["pads"]:
        if pad["traced"]:
            out.append(f"{pad['pad']}: có track GND chạm vào pad")
        if not pad["zone"]:
            out.append(f"{pad['pad']}: không nằm trên vùng đổ đồng {pad['net']} của lớp {pad['layer']}")
        elif pad["tie_mm"] is None:
            out.append(f"{pad['pad']}: đảo đồng của pad không có via hay chân xuyên lỗ {pad['net']} nào")
        elif pad["how"] == "zone, vòng":
            out.append(f"{pad['pad']}: via gần nhất ({pad['tie']}, {pad['tie_mm']} mm) bị đồng khác net chắn, đồng đổ phải đi vòng")
        elif pad["tie_mm"] > tie_max + 1e-9:
            out.append(f"{pad['pad']}: via/chân xuyên lỗ gần nhất ({pad['tie']}) cách mép pad {pad['tie_mm']} mm > {tie_max} mm")
    out += via_cover_problems(result.get("via_cover", []))
    out += pour_problems(result.get("pour", []))
    return out


# ------------------------------------------------------------------ khe giữa vùng đổ đồng và track
POUR_REACH = 1.5                                         # mm: đồng đổ xa mép track hơn thế này thì không tính là "ở cạnh track"


def _segment_gap(first_a, first_b, second_a, second_b):
    """Khoảng cách nhỏ nhất giữa hai đoạn thẳng (0 nếu cắt nhau)."""
    def side(origin, target, point):
        return (target[0] - origin[0]) * (point[1] - origin[1]) - (target[1] - origin[1]) * (point[0] - origin[0])

    if (side(first_a, first_b, second_a) * side(first_a, first_b, second_b) < 0
            and side(second_a, second_b, first_a) * side(second_a, second_b, first_b) < 0):
        return 0.0
    return min(model.point_segment_distance(first_a, second_a, second_b), model.point_segment_distance(first_b, second_a, second_b),
               model.point_segment_distance(second_a, first_a, first_b), model.point_segment_distance(second_b, first_a, first_b))


def pour_walls(board, cell=1.0):
    """Mọi cạnh thật của đồng đổ (zone đã fill, mọi net), xếp theo lớp vào lưới ô `cell` mm: {lớp: {(ô x, ô y): [(đầu, cuối, net của zone)]}}.

    Zone chưa fill không có cạnh nào ở đây (không đo được khe); khe rộng 0 mà KiCad dùng để nối lỗ vào biên đã được bỏ (Islands._walls).
    """
    grid = {}
    for net in sorted({zone["net"] for zone in board.zones if not zone["keepout"] and zone.get("fills")}):
        islands = Islands(board, net)
        for layer, shapes in islands.shapes.items():
            cells = grid.setdefault(layer, {})
            for index in range(len(shapes)):
                for a, b in islands._walls(layer, index):
                    for cx in range(int(math.floor(min(a[0], b[0]) / cell)), int(math.floor(max(a[0], b[0]) / cell)) + 1):
                        for cy in range(int(math.floor(min(a[1], b[1]) / cell)), int(math.floor(max(a[1], b[1]) / cell)) + 1):
                            cells.setdefault((cx, cy), []).append((a, b, net))
    return grid


def pour_gaps(board, reach=POUR_REACH, cell=1.0):
    """Từng đoạn track: khe đồng-đồng nhỏ nhất từ mép track tới đồng đổ KHÁC NET trên cùng lớp, đo trên filled_polygon thật.

    [{"net", "layer", "w", "a", "b", "mm", "gap_mm", "pour", "at"}]: "gap_mm" là None khi trong tầm `reach` mm quanh track không có đồng đổ nào;
    "pour" là net của vùng đổ gần nhất, "at" là trung điểm cạnh đồng đổ gần track nhất (để tìm chỗ đó trên board).
    """
    grid = pour_walls(board, cell)
    out = []
    for segment in board.segments:
        cells = grid.get(segment["layer"], {})
        a, b, half = segment["a"], segment["b"], segment["w"] / 2
        far = half + reach
        best, seen = None, set()
        for cx in range(int(math.floor((min(a[0], b[0]) - far) / cell)), int(math.floor((max(a[0], b[0]) + far) / cell)) + 1):
            for cy in range(int(math.floor((min(a[1], b[1]) - far) / cell)), int(math.floor((max(a[1], b[1]) + far) / cell)) + 1):
                for wall in cells.get((cx, cy), ()):
                    if wall[2] == segment["net"] or wall in seen:
                        continue
                    seen.add(wall)
                    gap = _segment_gap(a, b, wall[0], wall[1]) - half
                    if gap <= reach and (best is None or gap < best[0]):
                        best = (gap, wall)
        entry = {"net": segment["net"], "layer": segment["layer"], "w": round(segment["w"], 4), "a": [round(a[0], 3), round(a[1], 3)],
                 "b": [round(b[0], 3), round(b[1], 3)], "mm": round(math.dist(a, b), 3), "gap_mm": None, "pour": None, "at": None}
        if best:
            wall = best[1]
            entry.update({"gap_mm": round(max(best[0], 0.0), 3), "pour": wall[2],
                          "at": [round((wall[0][0] + wall[1][0]) / 2, 3), round((wall[0][1] + wall[1][1]) / 2, 3)]})
        out.append(entry)
    return out


def pour_rule():
    """(khe hở gốc của zone, hệ số k) của quy ước "khe giữa đồng đổ và một track rộng w = k x w": refkit/limits.json, mục ground_house."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "limits.json"), encoding="utf-8") as handle:
        house = json.load(handle)["ground_house"]
    return float(house["zone_clearance_mm"]), float(house["pour_gap_over_track_width"])


def pour_needed(width, base, factor=1.0):
    """Khe tối thiểu giữa đồng đổ và một track rộng `width`: k x bề rộng track, nhưng không nhỏ hơn khe hở gốc của zone."""
    return max(base, factor * width)


def pour_summary(gaps, base=None, factor=None, slack=0.005):
    """Tóm tắt pour_gaps() theo bề rộng track.

    "by_width": {"0.4": {"segments", "mm", "beside_pour", "min_gap_mm", "needed_mm"}}: beside_pour = số đoạn có đồng đổ trong tầm POUR_REACH;
    "short": những đoạn mà khe tới đồng đổ nhỏ hơn mức cần (pour_needed) quá `slack` mm; "ok_pct": phần chiều dài track cạnh đồng đổ đạt mức cần.
    """
    if base is None or factor is None:
        base, factor = pour_rule()
    by_width, short, beside_mm, ok_mm = {}, [], 0.0, 0.0
    for item in gaps:
        row = by_width.setdefault(f"{item['w']:g}", {"segments": 0, "mm": 0.0, "beside_pour": 0, "min_gap_mm": None,
                                                     "needed_mm": round(pour_needed(item["w"], base, factor), 3)})
        row["segments"] += 1
        row["mm"] = round(row["mm"] + item["mm"], 3)
        if item["gap_mm"] is None:
            continue
        row["beside_pour"] += 1
        row["min_gap_mm"] = item["gap_mm"] if row["min_gap_mm"] is None else min(row["min_gap_mm"], item["gap_mm"])
        beside_mm += item["mm"]
        if item["gap_mm"] < pour_needed(item["w"], base, factor) - slack:
            short.append(item)
        else:
            ok_mm += item["mm"]
    return {"zone_clearance_mm": base, "gap_over_width": factor, "segments": len(gaps), "beside_pour": sum(row["beside_pour"] for row in by_width.values()),
            "by_width": {key: by_width[key] for key in sorted(by_width, key=float)},
            "ok_pct": round(100.0 * ok_mm / beside_mm, 1) if beside_mm else None,
            "short": [{key: item[key] for key in ("net", "layer", "w", "gap_mm", "pour", "at")} for item in short]}


def pour_problems(gaps, base=None, factor=None, slack=0.005):
    """Những đoạn track mà đồng đổ khác net nằm gần hơn bề rộng của chính track đó. Rỗng = đạt.

    Quy ước của bộ thiết kế tham chiếu (yêu cầu của chủ repo): đổ đồng quanh một track rộng w thì khe hở phải bằng w. Track hẹp hơn khe hở gốc
    của zone giữ khe hở gốc. refkit/plan.py ghi quy ước này thành luật riêng của KiCad (board.kicad_dru) để chính KiCad fill và DRC theo nó;
    hàm này đo lại trên vùng đổ đồng thật, nên một track được nới rộng mà chưa fill lại cũng bị bắt.
    """
    out = []
    if base is None or factor is None:
        base, factor = pour_rule()
    for item in pour_summary(gaps, base, factor, slack)["short"]:
        needed = pour_needed(item["w"], base, factor)
        out.append(f"track {item['net']} rộng {item['w']} mm trên {item['layer']}: đồng đổ {item['pour']} cách mép track {item['gap_mm']} mm < {needed:g} mm "
                   f"tại ({item['at'][0]}, {item['at'][1]})")
    return out


def via_cover(board, nets=None, cell=1.0):
    """Từng via nối đất, trên từng lớp có vùng đổ đồng đã fill của chính net đó: đồng đổ phủ vành via tới đâu.

    [{"net", "at", "size", "layer", "edge_mm"}]: edge_mm = khoảng cách từ tâm via tới mép đồng đổ gần nhất (tối đa `cell` mm); ÂM khi tâm via nằm ngoài
    mọi đảo đồng, tức là via đứng trong khe hở mà vùng đổ chừa cho một track hay pad khác net. Đồng đổ phủ kín vành via khi edge_mm >= size / 2.
    Chỉ xét via nằm trong đường bao của zone trên lớp đó (zone chỉ đổ một phần board thì via ở ngoài không tính).

    Vì sao phải đo: khe hở giữa vùng đổ và một track rộng w là w (pour_problems), trong khi luật khe hở đồng-đồng chỉ đòi 0.2 mm. Một via GND đặt sát
    track nguồn vẫn qua DRC nhưng nằm trọn trong dải đồng đổ đã lùi ra: pad GND cạnh nó không còn nối với nó qua vùng đổ nữa.
    """
    nets = list(nets) if nets is not None else ground_nets(board)
    grid = pour_walls(board, cell)
    out = []
    for net in nets:
        islands = Islands(board, net)
        if islands.unfilled:
            continue
        outlines = [(layer, zone["outline"]) for zone in board.zones if zone["net"] == net and not zone["keepout"] and len(zone["outline"]) >= 3
                    for layer in zone["layers"]]
        for via in board.vias:
            if via["net"] != net:
                continue
            for layer in sorted(islands.shapes):
                if not any(own == layer and model.point_in_polygon(via["at"], shape) for own, shape in outlines):
                    continue
                cx, cy = int(math.floor(via["at"][0] / cell)), int(math.floor(via["at"][1] / cell))
                nearest = cell
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for a, b, owner in grid.get(layer, {}).get((cx + dx, cy + dy), ()):
                            if owner == net:
                                nearest = min(nearest, model.point_segment_distance(via["at"], a, b))
                inside = bool(islands.of_points(layer, [via["at"]]))
                out.append({"net": net, "at": [round(via["at"][0], 3), round(via["at"][1], 3)], "size": via["size"], "layer": layer,
                            "edge_mm": round(nearest if inside else -nearest, 3)})
    return out


def via_cover_limit():
    """Phần vành via GND được phép hở khỏi đồng đổ (mm): refkit/limits.json, mục ground_house."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "limits.json"), encoding="utf-8") as handle:
        return float(json.load(handle)["ground_house"]["via_uncovered_max_mm"])


def via_cover_problems(cover, slack=None):
    """Những via nối đất mà đồng đổ không phủ kín vành (hở quá `slack` mm). Rỗng = đạt."""
    slack = via_cover_limit() if slack is None else slack
    out = []
    for item in cover:
        radius = item["size"] / 2
        if item["edge_mm"] >= radius - slack - 1e-9:
            continue
        if item["edge_mm"] < 0:
            out.append(f"via {item['net']} tại ({item['at'][0]}, {item['at'][1]}): tâm via nằm ngoài đồng đổ của lớp {item['layer']} "
                       f"(mép đồng đổ cách tâm {-item['edge_mm']} mm): via đứng trong khe hở của đồng khác net")
        else:
            out.append(f"via {item['net']} tại ({item['at'][0]}, {item['at'][1]}): đồng đổ của lớp {item['layer']} chỉ phủ tới cách tâm via {item['edge_mm']} mm, "
                       f"vành via rộng tới {radius:g} mm (hở {round(radius - item['edge_mm'], 3)} mm > {slack} mm)")
    return out


# ------------------------------------------------------------------ chỗ đặt via quanh một pad
def find_pad(board, name):
    """Pad dán theo tên "REF.SỐ"; nhiều pad trùng số thì ghi "REF.SỐ#k" (k đếm từ 1, cùng thứ tự với ngôn ngữ tuyến của plan.json)."""
    base, _, index = name.partition("#")
    found = [pad for pad in board.pads() if pad.name == base and not pad.through]
    if not found:
        raise KeyError(f"không có pad dán {base}")
    if index:
        return found[int(index) - 1]
    if len(found) > 1:
        places = ", ".join(f"#{number} ({pad.at[0]:.3f}, {pad.at[1]:.3f})" for number, pad in enumerate(found, 1))
        raise KeyError(f"{base} có {len(found)} pad dán: ghi rõ {base}#k; {places}")
    return found[0]


def via_room(board, point, net, own=None, size=0.6, drill=0.3, clearance=0.2, hole_gap=0.25, edge=0.3, pad_gap=0.15, pour=True):
    """Khe hở nhỏ nhất còn dư (mm; âm = vi phạm) của một via `size`/`drill` thuộc `net` đặt tại `point`, và vật quyết định con số đó.

    Xét: mép board, pad khác net (clearance), pad dán cùng net (pad_gap: chỗ cho dải solder mask), lỗ của pad và via khác (hole_gap),
    track và via khác net trên mọi lớp, và vùng cấm via của board lẫn của từng footprint. Đây là phép tính khe hở; DRC của KiCad mới là trọng tài.
    pour=True (mặc định): via còn phải đứng ngoài DẢI LÙI của đồng đổ quanh mỗi track khác net, tức là mép via cách mép một track rộng w
    ít nhất pour_needed(w) trừ phần vành được phép hở (ground_house.via_uncovered_max_mm); với track không rộng hơn khe hở gốc của zone thì
    `clearance` vẫn là số quyết định. Không có điều này, một vị trí đủ luật khe hở vẫn cho ra via bị hở khỏi đồng đổ (via_cover_problems).
    """
    radius, hole = size / 2, drill / 2
    margins = []
    base, factor = pour_rule() if pour else (0.0, 0.0)
    bare = via_cover_limit() if pour else 0.0
    if board.outline:
        left, top, right, bottom = board.outline
        margins.append((min(point[0] - left, right - point[0], point[1] - top, bottom - point[1]) - radius - edge, "mép board"))
    for other in board.pads():
        gap = edge_distance(other, point)
        if other.net != net:
            margins.append((gap - radius - clearance, f"pad {other.name}"))
        elif not other.through:
            margins.append((gap - radius - pad_gap, f"chính pad {other.name}" if other is own else f"pad cùng net {other.name}"))
        if other.drill:
            margins.append((math.dist(other.at, point) - other.drill / 2 - hole - hole_gap, f"lỗ {other.name}"))
    for segment in board.segments:
        if segment["net"] != net:
            keep = max(clearance, pour_needed(segment["w"], base, factor) - bare) if pour else clearance
            margins.append((model.point_segment_distance(point, segment["a"], segment["b"]) - segment["w"] / 2 - radius - keep,
                            f"track {segment['net']} ({segment['layer']})" + (f", dải lùi {pour_needed(segment['w'], base, factor):g} mm của đồng đổ" if keep > clearance else "")))
    for via in board.vias:
        distance = math.dist(via["at"], point)
        margins.append((distance - via["drill"] / 2 - hole - hole_gap, f"lỗ via {via['net']} ({via['at'][0]:.3f}, {via['at'][1]:.3f})"))
        if via["net"] != net:
            margins.append((distance - via["size"] / 2 - radius - clearance, f"via {via['net']}"))
    for area in board.keepouts:                              # vùng cấm via: của board hoặc vẽ sẵn trong footprint (khe thẻ, anten...)
        if "vias" not in area["deny"]:
            continue
        shape = area["outline"]
        reach = min(model.point_segment_distance(point, a, b) for a, b in zip(shape, shape[1:] + shape[:1]))
        margins.append(((-reach if model.point_in_polygon(point, shape) else reach) - radius, f"vùng cấm via của {area['owner'] or 'board'}"))
    return min(margins) if margins else (math.inf, "")


def spots(board, pad_name, net=None, pad_gaps=(0.15, 0.25, 0.4), **rules):
    """Các vị trí quanh pad mà một via đặt được, theo tám hướng và ba cự ly; mỗi vị trí kèm khe hở nhỏ nhất còn dư.

    Đây là phép tính khe hở, không phải tự đặt via: người viết chọn một vị trí rồi ghi vào plan.json (và ghi lý do).
    margin_mm < 0 nghĩa là vị trí đó vi phạm một luật; "blocked_by" nói luật nào. `rules` chuyển cho via_room().
    """
    pad = find_pad(board, pad_name)
    net = net or pad.net
    radius = rules.get("size", 0.6) / 2
    out = []
    for name, (ux, uy) in (("n", (0, -1)), ("s", (0, 1)), ("e", (1, 0)), ("w", (-1, 0)), ("ne", (1, -1)), ("nw", (-1, -1)), ("se", (1, 1)), ("sw", (-1, 1))):
        length = math.hypot(ux, uy)
        for wanted in pad_gaps:
            low, high = 0.0, 8.0                              # tìm cự ly để mép via cách mép pad đúng `wanted`
            for _ in range(44):
                middle = (low + high) / 2
                point = (pad.at[0] + ux / length * middle, pad.at[1] + uy / length * middle)
                if edge_distance(pad, point) - radius < wanted:
                    low = middle
                else:
                    high = middle
            point = (round(pad.at[0] + ux / length * high, 3), round(pad.at[1] + uy / length * high, 3))
            margin, blocker = via_room(board, point, net, own=pad, **rules)
            out.append({"move": f"{name} {round(high / length if length > 1 else high, 3)}", "at": list(point), "pad_gap_mm": wanted,
                        "margin_mm": round(margin, 3), "blocked_by": blocker if margin < -1e-9 else None, "nearest": blocker})
    return sorted(out, key=lambda item: (item["blocked_by"] is not None, item["pad_gap_mm"], -item["margin_mm"]))


# ------------------------------------------------------------------ các đảo đồng
def islands_report(board, nets=None):
    """Từng đảo đồng nối đất của từng lớp: diện tích, số via, số chân xuyên lỗ, những pad dán nằm trên nó.

    Một lớp có nhiều đảo nghĩa là track khác net đã cắt vùng đổ đồng của lớp đó. Đảo chỉ có MỘT via hoặc chân xuyên lỗ ("ties" == 1) thì mọi
    dòng hồi của các pad trên đảo đi qua đúng lỗ đó: đủ cho tụ lọc và tín hiệu, cần xem lại khi pad là đường về của dòng tải.
    Đảo có pad mà "ties" == 0 là pad chưa nối đất (DRC của KiCad báo unconnected_items).
    """
    nets = list(nets) if nets is not None else ground_nets(board)
    out = []
    for net in nets:
        islands = Islands(board, net)
        copper = model.Copper(board, net, zones_connect=False)
        for layer in sorted(islands.shapes):
            for index, (shape, _) in enumerate(islands.shapes[layer]):
                area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, shape[1:] + shape[:1]))) / 2
                vias = sum(1 for via in copper.vias if index in islands.of_points(layer, [via["at"]]))
                through = sum(1 for pad in copper.pads if pad.through and index in islands.of_pad(layer, pad))
                pads = [pad.name for pad in copper.pads if not pad.through and pad_layer(pad) == layer and index in islands.of_pad(layer, pad)]
                out.append({"net": net, "layer": layer, "area_mm2": round(area, 2), "vias": vias, "through": through, "ties": vias + through, "pads": pads,
                            "unfilled": islands.unfilled})
    return sorted(out, key=lambda item: (item["net"], item["layer"], -item["area_mm2"]))


# ------------------------------------------------------------------ ảnh soi nối đất
RENDER_COLOURS = {
    "background": (16, 22, 28), "grid": (24, 31, 39), "grid_major": (32, 41, 51), "outline": (214, 204, 60),
    "pour": (26, 72, 62),                    # vùng đổ đồng GND thật của lớp đang soi
    "pad": (168, 74, 74), "track": (196, 84, 84), "track_other_layer": (72, 112, 184), "via": (150, 156, 164),
    "ground_pad": (98, 228, 132), "ground_track": (255, 160, 48), "ground_via": (246, 246, 246),
    "tie": (255, 226, 80), "bad": (255, 70, 70),
}


def tie_ok(pad, tie_max):
    """Pad này có nối đất qua vùng đổ đồng đúng kiểu không: nằm trên vùng đổ đồng, có via/chân xuyên lỗ trong tầm nhìn, không xa quá tie_max.

    Không xét pad có track hay không: track GND đã hiện màu cam trên ảnh, và house_problems() mới là chỗ cấm track.
    """
    return bool(pad["zone"] and pad["tie_mm"] is not None and pad["how"] != "zone, vòng" and pad["tie_mm"] <= tie_max + 1e-9)


def render(board, result=None, region=None, scale=60, layer="F.Cu", tie_max=None):
    """Ảnh soi nối đất của một lớp đồng. Cần Pillow.

    Nền lục sẫm là VÙNG ĐỔ ĐỒNG GND THẬT (filled_polygon KiCad đã fill) của `layer`, không phải đường bao zone; pad GND lục sáng,
    via GND trắng, track GND cam; đồng khác net trên lớp đó đỏ sẫm, track của lớp kia xanh lam. Mỗi pad GND dán có một vạch từ mép pad
    tới via hoặc chân xuyên lỗ được tính là chỗ nối đất của nó: vàng khi đạt (tie_ok), đỏ khi chỗ nối ấy bị đồng khác net chắn hoặc xa quá tie_max.
    Pad không đạt nào cũng được khoanh đỏ, kể cả pad không chạm vùng đổ đồng và pad mà đảo đồng của nó không có via nào (hai loại này không có vạch).
    Via GND mà đồng đổ của lớp này không phủ kín vành cũng được khoanh đỏ; đoạn track mà đồng đổ đứng gần hơn mức cần (bề rộng của chính nó) có một vạch đỏ dọc tâm.
    `region` = (x0, y0, x1, y1) mm, mặc định cả board; `scale` = điểm ảnh trên mm.
    """
    from PIL import Image, ImageDraw
    from refkit import geometry
    colours = RENDER_COLOURS
    result = survey(board) if result is None else result
    nets = set(result["nets"])
    tie_max = house_limit() if tie_max is None else tie_max
    if region is None:
        if board.outline:
            region = (board.outline[0] - 1.0, board.outline[1] - 1.0, board.outline[2] + 1.0, board.outline[3] + 1.0)
        else:
            xs, ys = zip(*[pad.at for pad in board.pads()])
            region = (min(xs) - 2.0, min(ys) - 2.0, max(xs) + 2.0, max(ys) + 2.0)
    left, top, right, bottom = region
    over = 2                                                 # vẽ gấp đôi rồi thu nhỏ: mép mịn mà không cần thư viện nào khác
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

    def ring(point, outer_mm, inner_mm, colour):
        centre, outer, inner = px(point), outer_mm * zoom / 2, inner_mm * zoom / 2
        draw.ellipse([centre[0] - outer, centre[1] - outer, centre[0] + outer, centre[1] + outer], fill=colour)
        draw.ellipse([centre[0] - inner, centre[1] - inner, centre[0] + inner, centre[1] + inner], fill=colours["background"])

    for step, colour in ((1, colours["grid"]), (5, colours["grid_major"])):          # lưới 1 mm, đậm hơn mỗi 5 mm
        for value in range(int(math.floor(left / step)) * step, int(math.ceil(right)) + 1, step):
            draw.line([px((value, top)), px((value, bottom))], fill=colour, width=1)
        for value in range(int(math.floor(top / step)) * step, int(math.ceil(bottom)) + 1, step):
            draw.line([px((left, value)), px((right, value))], fill=colour, width=1)
    for zone in board.zones:
        if zone["net"] in nets and not zone["keepout"]:
            for fill_layer, shape in zone.get("fills", []):
                if fill_layer == layer and len(shape) >= 3:
                    draw.polygon([px(point) for point in shape], fill=colours["pour"])
    for own_layer in (False, True):                          # track của lớp kia nằm dưới, track của lớp đang soi nằm trên
        for wanted_ground in (False, True):
            for segment in board.segments:
                if (segment["layer"] == layer) != own_layer or (segment["net"] in nets) != wanted_ground:
                    continue
                colour = colours["ground_track"] if wanted_ground else colours["track"] if own_layer else colours["track_other_layer"]
                line(segment["a"], segment["b"], colour, segment["w"])
    for wanted_ground in (False, True):
        for pad in board.pads():
            if (pad.net in nets) != wanted_ground or not (pad.through or pad_layer(pad) == layer):
                continue
            geometry._paint_pad(draw, px, pad, colours["ground_pad"] if wanted_ground else colours["pad"], zoom, colours["background"])
    for via in board.vias:
        ring(via["at"], via["size"], via["drill"], colours["ground_via"] if via["net"] in nets else colours["via"])
    for pad in result["pads"]:
        if pad["layer"] != layer:
            continue
        good = tie_ok(pad, tie_max)
        if pad.get("line"):
            line(pad["line"][0], pad["line"][1], colours["tie"] if good else colours["bad"], 0.06)
        if not good:
            centre, radius = px(pad["at"]), max(0.55 * zoom, 6 * over)
            draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], outline=colours["bad"], width=max(2, int(0.07 * zoom)))
    if result.get("via_cover"):                              # via GND hở khỏi đồng đổ của lớp đang soi
        slack = via_cover_limit()
        for item in result["via_cover"]:
            if item["layer"] == layer and item["edge_mm"] < item["size"] / 2 - slack - 1e-9:
                centre, radius = px(item["at"]), max(0.55 * zoom, 6 * over)
                draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], outline=colours["bad"], width=max(2, int(0.07 * zoom)))
    if result.get("pour"):                                   # track mà đồng đổ đứng gần hơn bề rộng của nó
        base, factor = pour_rule()
        for item in result["pour"]:
            if item["layer"] == layer and item["gap_mm"] is not None and item["gap_mm"] < pour_needed(item["w"], base, factor) - 0.005:
                line(item["a"], item["b"], colours["bad"], 0.08)
    if board.outline:
        draw.rectangle([px((board.outline[0], board.outline[1])), px((board.outline[2], board.outline[3]))], outline=colours["outline"], width=max(2, int(0.06 * zoom)))
    return picture.resize((size[0] // over, size[1] // over), Image.LANCZOS)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb")
    parser.add_argument("--net", action="append", help="tên net nối đất; mặc định mọi net tên kiểu GND")
    parser.add_argument("--pads", action="store_true", help="in từng pad")
    parser.add_argument("--house", action="store_true",
                        help="kiểm quy ước của bộ thiết kế tham chiếu (không track GND, via trong tầm nhìn <= ground_house.tie_max_mm, đồng đổ cách track rộng w không dưới w, "
                             "đồng đổ phủ kín via GND); mã thoát 1 nếu vi phạm")
    parser.add_argument("--spots", metavar="REF.PAD", help="liệt kê chỗ đặt được via quanh pad này (pad trùng số: REF.PAD#k)")
    parser.add_argument("--via", metavar="X,Y", help="khe hở còn dư của một via GND đặt tại toạ độ này")
    parser.add_argument("--islands", action="store_true", help="in từng đảo đồng GND của từng lớp: diện tích, số via, số chân xuyên lỗ, pad dán nằm trên nó")
    parser.add_argument("--pour", action="store_true", help="in khe giữa vùng đổ đồng và track theo từng bề rộng track, và những via GND mà đồng đổ không phủ kín")
    parser.add_argument("--png", metavar="FILE", help="lưu ảnh soi nối đất: vùng đổ đồng thật, pad/via/track GND tô sáng, vạch pad - via (cần Pillow)")
    parser.add_argument("--region", metavar="X0,Y0,X1,Y1", help="vùng của ảnh --png tính bằng mm; mặc định cả board")
    parser.add_argument("--scale", type=float, default=60, help="điểm ảnh trên mm của ảnh --png (mặc định 60)")
    parser.add_argument("--layer", default="F.Cu", help="lớp đồng của ảnh --png (mặc định F.Cu)")
    parser.add_argument("--pad-gap", type=float, default=0.15,
                        help="khe tối thiểu giữa via và pad dán cùng net cho --spots/--via (mặc định 0.15 mm; ngưỡng cứng của refkit.geometry là 0.1 mm)")
    args = parser.parse_args()
    board = model.Board(args.pcb)
    if args.spots:
        for item in spots(board, args.spots, pad_gap=args.pad_gap):
            state = "được" if item["blocked_by"] is None else f"KHÔNG ({item['blocked_by']} thiếu {-item['margin_mm']} mm)"
            print(f"{item['move']:10} tại ({item['at'][0]}, {item['at'][1]})  mép via cách mép pad {item['pad_gap_mm']} mm  {state}; dư {item['margin_mm']} mm so với {item['nearest']}")
        return
    if args.via:
        point = tuple(float(value) for value in args.via.split(","))
        for net in args.net or ground_nets(board):
            margin, blocker = via_room(board, point, net, pad_gap=args.pad_gap)
            print(f"via {net} tại {point}: {'được' if margin >= 0 else 'KHÔNG'}; dư {margin:.3f} mm so với {blocker}")
        return
    result = survey(board, args.net)
    if args.png:
        region = tuple(float(value) for value in args.region.split(",")) if args.region else None
        render(board, result, region=region, scale=args.scale, layer=args.layer).save(args.png)
    if args.islands:
        for item in islands_report(board, args.net):
            note = "  <- chỉ một chỗ nối xuống lớp kia" if item["ties"] == 1 and item["pads"] else "  <- KHÔNG có via hay chân xuyên lỗ" if item["ties"] == 0 else ""
            print(f"đảo {item['net']} {item['layer']:5} {item['area_mm2']:8.2f} mm2  via {item['vias']:2}  chân xuyên lỗ {item['through']:2}  pad dán {len(item['pads']):2} "
                  f"{' '.join(item['pads'][:8])}{' …' if len(item['pads']) > 8 else ''}{note}")
    if args.pads:
        for pad in result["pads"]:
            print(f"{pad['pad']:10} {pad['layer']:5} {'zone ' if pad['zone'] else 'ngoài zone'} {'có track ' if pad['traced'] else 'không track'} "
                  f"nối đất: {pad['tie_mm']} mm tới {pad['tie']} ({pad['how']})")
    if args.pour:
        brief = pour_summary(result["pour"])
        for width, row in brief["by_width"].items():
            gap = "không có đồng đổ trong tầm" if row["min_gap_mm"] is None else f"khe nhỏ nhất tới đồng đổ {row['min_gap_mm']} mm"
            print(f"track rộng {width:>5} mm: {row['segments']:3} đoạn, {row['mm']:7.2f} mm; {row['beside_pour']:3} đoạn có đồng đổ bên cạnh; {gap} (cần >= {row['needed_mm']:g} mm)")
        for text in pour_problems(result["pour"]):
            print("KHE ĐỒNG ĐỔ:", text)
        bare = [item for item in result["via_cover"] if item["edge_mm"] < item["size"] / 2]
        print(f"via GND: {len(result['via_cover'])} lượt (via x lớp có vùng đổ), {len(result['via_cover']) - len(bare)} lượt được đồng đổ phủ kín vành")
        for item in bare:
            state = f"hở {round(item['size'] / 2 - item['edge_mm'], 3)} mm vành" if item["edge_mm"] >= 0 else "TÂM NẰM NGOÀI đồng đổ"
            print(f"   via {item['net']} ({item['at'][0]}, {item['at'][1]}) {item['layer']}: mép đồng đổ cách tâm {item['edge_mm']} mm -> {state}")
    print(json.dumps(summary(result), ensure_ascii=False))
    if args.house:
        problems = house_problems(result)
        for line in problems:
            print("QUY ƯỚC GND:", line)
        if not problems:
            base, factor = pour_rule()
            print(f"Đạt quy ước GND: không track, mọi pad có via/chân xuyên lỗ trong {house_limit()} mm trên vùng đổ đồng, đồng đổ phủ kín mọi via GND, "
                  f"và cách mỗi track không dưới {factor:g} x bề rộng track (tối thiểu {base:g} mm).")
        sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
