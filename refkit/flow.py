#!/usr/bin/env python3
"""Thứ tự dòng nguồn trên từng net nguồn: NGUỒN CẤP -> (TVS) -> PAD TỤ -> PAD TẢI.

    python -m refkit.flow --topo T10 --pcb board.kicad_pcb            từng tụ, TVS, IC ESD trên net nguồn: nguồn, tải nó đứng trước, đạt hay không (JSON)
    python -m refkit.flow --topo T10 --pcb board.kicad_pcb --house    mã thoát 1 nếu có linh kiện không nằm trên đường nguồn -> tải
    python -m refkit.flow --topo T10 --pcb board.kicad_pcb --png flow.png [--region x0,y0,x1,y1] [--scale 60]

Quy ước của bộ thiết kế tham chiếu (yêu cầu của chủ repo): "dòng chảy có thứ tự từ nguồn cấp -> vào tụ -> pad tải", và linh kiện bảo vệ
không treo trên một nhánh rẽ ("đang chạy thẳng lại rẽ nhánh vào diode TVS rồi rẽ ra chạy vào tụ").

  TỤ   Với mỗi tụ có một pad trên net nguồn, MỌI đường đồng (track, via, pad; không tính vùng đổ) từ nguồn cấp của net đó tới pad tải mà tụ phục vụ
       phải đi qua pad tụ. Kiểm bằng cách bỏ pad tụ khỏi đồ thị đồng của net: nếu tải vẫn còn nối với nguồn thì có một đường không qua tụ
       (tụ treo trên nhánh cụt, tụ nằm sau chân tải, hoặc một đường song song vòng qua tụ).
  TVS  Diode TVS hai chân đứng NỐI TIẾP trên đường đồng: mọi đường từ nguồn mà nó bảo vệ tới mọi pad tụ và pad tải của net phải đi qua pad TVS
       (nguồn -> pad TVS -> pad tụ bulk -> tải). TVS mà "target" là một pad tải thì đứng trên mọi đường từ nguồn tới pad tải đó.
  ESD  Chân nguồn của IC chống ESD (USBLC6: chân 5) bị hai đường dữ liệu của chính IC kẹp hai bên nên là pad cụt, không đi xuyên được trên một lớp.
       Nó phải lấy nguồn TRƯỚC mọi linh kiện khác: trên đường đồng từ nguồn tới chân đó không có pad tụ, pad TVS hay pad tải nào.

Ai là nguồn, ai là tải (roles()), suy từ dataset/topologies.json, theo thứ tự ưu tiên cho từng net lớp "power":
  1. chân ra của ổn áp trên net đó (AMS1117/AP2112K: VOUT);
  2. phần tử nối tiếp đưa nguồn từ net khác sang: cathode của diode nối tiếp (không phải TVS, không phải diode dập của một transistor),
     đầu ra của ferrite, chân S/D của P-MOS chống ngược cực, đầu ra của điện trở nối tiếp khi net không còn nguồn nào khác;
  3. connector cấp nguồn đầu tiên trên net theo thứ tự linh kiện của topology (header, JST, USB-C; khe thẻ và buzzer là tải).
Tải = mọi pad khác trên net, trừ tụ, TVS, diode dập và IC chống ESD: các phần tử đó mắc rẽ nhánh xuống GND, không tiêu thụ dòng nguồn.
Anode của một diode nối tiếp là tải của net phía trước nó (dòng rời net ở đó).
Tụ có "target" là một pad tải (tụ decoupling của một chân nguồn IC) thì phục vụ pad đó; tụ có target là chính nguồn (tụ bulk ở connector,
tụ ra của LDO) hoặc không có target thì phục vụ mọi tải của net: dòng tới tải nào cũng phải qua nó trước.

Board bên ngoài không có topology nên không biết ai là nguồn: pin_cuts() đo một điều yếu hơn nhưng không cần biết nguồn - pad tụ có chặn mọi đường đồng từ chân IC
tới phần còn lại của net không. refkit/fetch_refs.py dùng nó để ghi evidence/external/flow.json: trên 10 board ngoài có tụ decoupling, 13/47 cặp đi bằng track là "in_line".
Quy ước này vì thế chặt hơn thông lệ của các board đó; nó là chuẩn riêng của bộ thiết kế tham chiếu (python -m refkit.reference check), không phải luật chấm điểm.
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGULATORS = ("AMS1117", "AP2112")                       # chân VOUT của chúng là nguồn của net đầu ra
SUPPLY_CONNECTORS = ("HDR_", "JST_PH_", "USB_C")         # connector mà nguồn có thể đi vào; MICROSD và BUZZER là tải
ESD_PARTS = ("USBLC6",)                                  # IC chống ESD: chân nguồn của nó là pad cụt giữa hai đường dữ liệu
TVS_PARTS = ("TVS",)                                     # diode TVS hai chân: đứng nối tiếp trên đường đồng của net nó bảo vệ
NET_CLASSES = ("power",)                                 # lớp net của dataset mà quy ước áp dụng. Phải bằng supply_flow_house.net_classes của refkit/limits.json (refkit/selftest.py kiểm)
TOLERANCE = 0.005


def load_dataset(root=ROOT):
    with open(os.path.join(root, "dataset", "components.json"), encoding="utf-8") as handle:
        components = json.load(handle)["components"]
    with open(os.path.join(root, "dataset", "topologies.json"), encoding="utf-8") as handle:
        topologies = {item["id"]: item for item in json.load(handle)["topologies"]}
    return components, topologies


def roles(topology, components):
    """{tên net nguồn: {"sources": [nút], "loads": [nút], "caps": {ref: {"node", "target", "serves": [nút tải]}},
                        "guards": {ref: {"node", "kind": "tvs" | "esd", "target"}}, "why": cách chọn nguồn}}.

    Nút viết như trong topology: "U1.VIN". Chỉ xét net có lớp nằm trong NET_CLASSES ("power").
    """
    parts = {part["ref"]: part for part in topology["parts"]}
    order = {part["ref"]: index for index, part in enumerate(topology["parts"])}
    net_of, klass = {}, {}
    for net in topology["nets"]:
        klass[net["name"]] = net["class"]
        for node in net["nodes"]:
            net_of[node] = net["name"]

    def cls(ref):
        return components[parts[ref]["part"]]["cls"]

    def other_nets(ref, net_name):
        return {net_of[node] for node in net_of if node.split(".")[0] == ref and net_of[node] != net_name}

    def supply_connector(ref):
        return cls(ref) == "J" and parts[ref]["part"].startswith(SUPPLY_CONNECTORS)

    def flyback(ref):                                     # diode dập của một transistor: mắc song song với tải, không nằm trên đường nguồn
        target = parts[ref].get("target", "")
        return bool(target) and cls(target.split(".")[0]) == "Q"

    def rank(net_name):                                   # net có connector cấp nguồn đứng sớm hơn trong topology thì ở thượng nguồn
        return min((order[node.split(".")[0]] for node, name in net_of.items() if name == net_name and supply_connector(node.split(".")[0])), default=math.inf)

    out = {}
    for net in topology["nets"]:
        if net["class"] not in NET_CLASSES:
            continue
        name, nodes = net["name"], net["nodes"]
        sources, why = [node for node in nodes if node.endswith(".VOUT") and parts[node.split(".")[0]]["part"].startswith(REGULATORS)], "chân ra của ổn áp"
        if not sources:
            passing = []
            for node in nodes:
                ref, _, pin = node.partition(".")
                upstream = [other for other in other_nets(ref, name) if klass[other] != "gnd"]
                if cls(ref) == "D" and pin == "K" and upstream and not parts[ref]["part"].startswith(TVS_PARTS) and not flyback(ref):
                    passing.append(node)
                elif cls(ref) in ("FB", "L") and any(klass[other] == "power" and rank(other) < rank(name) for other in upstream):
                    passing.append(node)
                elif cls(ref) == "Q" and pin in ("S", "D") and any(klass[other] == "power" and rank(other) < rank(name) for other in upstream):
                    passing.append(node)
            sources, why = passing, "đầu ra của phần tử nối tiếp"
        if not sources:
            plugs = sorted((node for node in nodes if supply_connector(node.split(".")[0])), key=lambda node: order[node.split(".")[0]])
            sources, why = plugs[:1], "connector cấp nguồn đầu tiên"
        if not sources:                                   # net chỉ được cấp qua một điện trở nối tiếp từ net nguồn khác (cầu chia đo áp)
            sources = [node for node in nodes if cls(node.split(".")[0]) == "R" and any(klass[other] == "power" for other in other_nets(node.split(".")[0], name))]
            why = "điện trở nối tiếp từ net nguồn khác"
        caps, guards, loads = {}, {}, []
        for node in nodes:
            ref = node.split(".")[0]
            if node in sources:
                continue
            if cls(ref) == "C":
                caps[ref] = {"node": node, "target": parts[ref].get("target")}
            elif parts[ref]["part"].startswith(ESD_PARTS):
                guards[ref] = {"node": node, "kind": "esd", "target": parts[ref].get("target")}
            elif cls(ref) == "D":                         # TVS đứng nối tiếp trên đường đồng; diode dập và cathode khác đứng rẽ nhánh; anode của diode nối tiếp là chỗ dòng rời net: tải
                if parts[ref]["part"].startswith(TVS_PARTS):
                    guards[ref] = {"node": node, "kind": "tvs", "target": parts[ref].get("target")}
                elif node.endswith(".A") and not flyback(ref) and any(klass[other] != "gnd" for other in other_nets(ref, name)):
                    loads.append(node)
            else:
                loads.append(node)
        for cap in caps.values():
            cap["serves"] = [cap["target"]] if cap["target"] in loads else list(loads)
        out[name] = {"sources": sources, "loads": loads, "caps": caps, "guards": guards, "why": why}
    return out


def _on_segment(point, start, end):
    """(tham số t trên đoạn start-end của hình chiếu `point`, khoảng cách từ point tới đoạn)."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx * dx + dy * dy
    if length2 < 1e-12:
        return 0.0, math.dist(point, start)
    t = max(0.0, min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length2))
    return t, math.dist(point, (start[0] + t * dx, start[1] + t * dy))


def _crosses_pad(pad, start, end, margin=0.0):
    """Đoạn start-end có đi qua đồng của pad (hình chữ nhật đã xoay) không."""
    a = model.rotate(start[0] - pad.at[0], start[1] - pad.at[1], -pad.angle)
    b = model.rotate(end[0] - pad.at[0], end[1] - pad.at[1], -pad.angle)
    half_x, half_y = pad.size[0] / 2 + margin, pad.size[1] / 2 + margin
    low, high = 0.0, 1.0                                  # cắt đoạn thẳng bằng hình chữ nhật (Liang-Barsky)
    for delta, origin, half in ((b[0] - a[0], a[0], half_x), (b[1] - a[1], a[1], half_y)):
        if abs(delta) < 1e-12:
            if abs(origin) > half:
                return False
            continue
        first, second = (-half - origin) / delta, (half - origin) / delta
        low, high = max(low, min(first, second)), min(high, max(first, second))
        if low > high:
            return False
    return True


class NetGraph:
    """Đồ thị đồng của một net, mỗi đoạn track đã được cắt ở mọi chỗ nối chữ T, via và tâm pad nó đi qua.

    Nút là điểm (x, y, lớp); cạnh là mẩu track (có hình học) hoặc mối hàn dài 0 (đầu track chạm thân track khác, via nối hai lớp, pad gom các điểm nằm trong nó).
    Cắt như vậy để "bỏ một pad khỏi đồ thị" có nghĩa hình học: bỏ mọi điểm nằm trong pad và mọi mẩu track đi qua pad.
    """

    def __init__(self, board, net):
        self.net = net
        self.pads = [pad for pad in board.pads() if pad.net == net]
        self.vias = [via for via in board.vias if via["net"] == net]
        self.segments = [segment for segment in board.segments if segment["net"] == net and math.dist(segment["a"], segment["b"]) > 1e-9]
        self.edges = {}                                   # nút -> {nút: (chiều dài, mẩu track (lớp, đầu, cuối) hoặc None)}
        self.points = {}                                  # nút điểm -> toạ độ
        self._build()

    def _node(self, point, layer):
        key = (round(point[0], 3), round(point[1], 3), layer)
        self.points.setdefault(key, (point[0], point[1]))
        self.edges.setdefault(key, {})
        return key

    def _link(self, first, second, length, piece=None):
        if first == second:
            return
        known = self.edges.setdefault(first, {}).get(second)
        if known is None or length < known[0]:
            self.edges[first][second] = (length, piece)
            self.edges.setdefault(second, {})[first] = (length, piece)

    def _build(self):
        for index, segment in enumerate(self.segments):
            layer, start, end, half = segment["layer"], segment["a"], segment["b"], segment["w"] / 2
            cuts = {0.0: start, 1.0: end}
            welds = []                                    # (tham số t, nút của điểm bên ngoài hàn vào đây)
            for other_index, other in enumerate(self.segments):
                if other_index == index or other["layer"] != layer:
                    continue
                for point in (other["a"], other["b"]):
                    t, distance = _on_segment(point, start, end)
                    if distance <= max(half, other["w"] / 2) + TOLERANCE:
                        cuts.setdefault(round(t, 6), (start[0] + t * (end[0] - start[0]), start[1] + t * (end[1] - start[1])))
                        welds.append((round(t, 6), self._node(point, layer)))
            for via in self.vias:
                t, distance = _on_segment(via["at"], start, end)
                if distance <= max(half, via["size"] / 2) + TOLERANCE:
                    cuts.setdefault(round(t, 6), (start[0] + t * (end[0] - start[0]), start[1] + t * (end[1] - start[1])))
            for pad in self.pads:
                if not pad.on_layer(layer):
                    continue
                t, distance = _on_segment(pad.at, start, end)
                if distance <= half + TOLERANCE:
                    cuts.setdefault(round(t, 6), (start[0] + t * (end[0] - start[0]), start[1] + t * (end[1] - start[1])))
            ordered = sorted(cuts)
            nodes = {t: self._node(cuts[t], layer) for t in ordered}
            for first, second in zip(ordered, ordered[1:]):
                self._link(nodes[first], nodes[second], math.dist(cuts[first], cuts[second]), (layer, cuts[first], cuts[second]))
            for t, outside in welds:
                self._link(nodes[t], outside, 0.0)
        layers = sorted({key[2] for key in self.points})
        for index, via in enumerate(self.vias):
            hub = ("via", index)
            self.edges.setdefault(hub, {})
            for key, point in list(self.points.items()):
                if math.dist(point, via["at"]) <= via["size"] / 2 + TOLERANCE:
                    self._link(hub, key, 0.0)
        for index, pad in enumerate(self.pads):
            hub = ("pad", index)
            self.edges.setdefault(hub, {})
            for key, point in list(self.points.items()):
                if pad.on_layer(key[2]) and pad.contains(point, margin=TOLERANCE):
                    self._link(hub, key, math.dist(point, pad.at))
            for via_index, via in enumerate(self.vias):
                if pad.contains(via["at"], margin=TOLERANCE):
                    self._link(hub, ("via", via_index), math.dist(via["at"], pad.at))

    def pad_node(self, pad):
        return ("pad", self.pads.index(pad))

    def without(self, pad):
        """(các nút bị bỏ, hàm cho biết một cạnh có bị bỏ không) khi lấy `pad` khỏi đồ thị."""
        gone = {self.pad_node(pad)}
        for key, point in self.points.items():
            if pad.on_layer(key[2]) and pad.contains(point, margin=TOLERANCE):
                gone.add(key)
        for index, via in enumerate(self.vias):
            if pad.contains(via["at"], margin=TOLERANCE):
                gone.add(("via", index))

        def cut(piece):
            return piece is not None and pad.on_layer(piece[0]) and _crosses_pad(pad, piece[1], piece[2])
        return gone, cut

    def reach(self, start, avoid=None, trail=None):
        """{nút: chiều dài đường đồng ngắn nhất từ nút `start`}; `avoid` = pad phải tránh (bỏ khỏi đồ thị).

        `trail` (dict) nhận nút đứng trước của từng nút trên đường ngắn nhất, để path() dựng lại đường đi.
        """
        import heapq
        gone, cut = self.without(avoid) if avoid is not None else (set(), lambda piece: False)
        if start in gone:
            return {}
        best, heap, counter = {start: 0.0}, [(0.0, 0, start)], 1
        while heap:
            cost, _, node = heapq.heappop(heap)
            if cost > best.get(node, math.inf):
                continue
            for other, (length, piece) in self.edges.get(node, {}).items():
                if other in gone or cut(piece):
                    continue
                if cost + length < best.get(other, math.inf):
                    best[other] = cost + length
                    if trail is not None:
                        trail[other] = node
                    heapq.heappush(heap, (cost + length, counter, other))
                    counter += 1
        return best

    def spot(self, node):
        """Toạ độ của một nút: điểm trên track, tâm via hoặc tâm pad."""
        if node[0] == "pad":
            return self.pads[node[1]].at
        if node[0] == "via":
            return self.vias[node[1]]["at"]
        return self.points[node]

    def path(self, start, goals, avoid=None):
        """(chiều dài, [toạ độ]) của đường đồng ngắn nhất từ nút `start` tới nút gần nhất trong `goals`; (None, []) nếu không tới được."""
        trail = {}
        best = self.reach(start, avoid, trail)
        goal = min((node for node in goals if node in best), key=lambda node: best[node], default=None)
        if goal is None:
            return None, []
        nodes = [goal]
        while nodes[-1] != start:
            nodes.append(trail[nodes[-1]])
        return best[goal], [self.spot(node) for node in reversed(nodes)]


def pads_of(board, topology, components, node):
    """Các pad trên board của một nút topology "REF.CHÂN" (một chân có thể là nhiều pad: VBUS của USB-C, VOUT và tab của SOT-223)."""
    ref, _, pin = node.partition(".")
    part = next((item for item in topology["parts"] if item["ref"] == ref), None)
    if part is None or ref not in board.footprints:
        return []
    numbers = set(components[part["part"]]["pins"].get(pin, []))
    return [pad for pad in board.footprints[ref].pads if pad.number in numbers]


def pads_of(board, topology, components, node):
    """Các pad trên board của một nút topology "REF.CHÂN" (một chân có thể là nhiều pad: VBUS của USB-C, VOUT và tab của SOT-223)."""
    ref, _, pin = node.partition(".")
    part = next((item for item in topology["parts"] if item["ref"] == ref), None)
    if part is None or ref not in board.footprints:
        return []
    numbers = set(components[part["part"]]["pins"].get(pin, []))
    return [pad for pad in board.footprints[ref].pads if pad.number in numbers]


KIND_NAMES = {"cap": "tụ", "tvs": "TVS", "esd": "IC ESD"}


def board_net(board, topology, components, net_name):
    """Tên trên board của một net trong topology (board của người khác có thể đặt tên net khác đi): net mà đa số pad của các nút thuộc net đó mang."""
    net = next((item for item in topology["nets"] if item["name"] == net_name), None)
    names = collections.Counter(pad.net for node in (net["nodes"] if net else []) for pad in pads_of(board, topology, components, node) if pad.net)
    return names.most_common(1)[0][0] if names else net_name


def check(board, topology, components):
    """Từng tụ, TVS và chân nguồn IC ESD trên net nguồn:
    [{"part", "kind": "cap" | "tvs" | "esd", "net", "target", "sources", "serves": [{"load", "ok", "through_mm", "bypass_mm", "stub_mm", "why"}], "behind", "ok"}].

    Tụ và TVS: "serves" là từng pad mà linh kiện phải đứng trước (tụ: pad tải nó phục vụ; TVS: mọi pad tụ và pad tải của net). "ok" của một pad:
    mọi đường đồng từ nguồn tới pad đó đều qua pad linh kiện. "through_mm": nguồn -> linh kiện -> pad đó đi theo đồng dài bao nhiêu;
    "bypass_mm": đường ngắn nhất từ nguồn tới pad đó KHÔNG qua pad linh kiện (None khi không có: đạt); "stub_mm": pad linh kiện cách đường
    nguồn -> pad ngắn nhất bao xa, tính với cùng một pad nguồn (0 = nằm trên đường đó; lớn hơn 0 = treo trên nhánh).
    Pad chưa nối với nguồn bằng track thì "ok" = None ("why" nói rõ).
    IC ESD: "behind" là những pad linh kiện khác đứng GIỮA nguồn và chân nguồn của IC (rỗng = đạt), "source_to_part_mm" là chiều dài đồng từ nguồn tới chân.
    """
    out = []
    for net_name, role in roles(topology, components).items():
        graph = NetGraph(board, board_net(board, topology, components, net_name))
        source_pads = [pad for node in role["sources"] for pad in pads_of(board, topology, components, node)]
        source_nodes = [graph.pad_node(pad) for pad in source_pads if pad in graph.pads]
        cap_nodes = [cap["node"] for cap in role["caps"].values()]
        todo = [(ref, "cap", cap["node"], cap["target"], cap["serves"]) for ref, cap in sorted(role["caps"].items())]
        for ref, guard in sorted(role["guards"].items()):
            before = [guard["target"]] if guard["target"] in role["loads"] else cap_nodes + list(role["loads"])
            todo.append((ref, guard["kind"], guard["node"], guard["target"], before))
        for ref, kind, node, target, serves in todo:
            part_pads = [pad for pad in pads_of(board, topology, components, node) if pad in graph.pads]
            entry = {"part": ref, "kind": kind, "net": net_name, "board_net": graph.net, "target": target, "sources": role["sources"], "source_why": role["why"], "serves": [], "ok": True}
            if not part_pads or not source_nodes:
                entry.update({"ok": None, "why": "không tìm thấy pad linh kiện hoặc pad nguồn trên board"})
                out.append(entry)
                continue
            part_pad = part_pads[0]
            from_part = graph.reach(graph.pad_node(part_pad))
            to_part = min((from_part.get(source, math.inf) for source in source_nodes), default=math.inf)
            entry["source_to_part_mm"] = round(to_part, 2) if to_part < math.inf else None
            if to_part == math.inf:
                entry.update({"ok": None, "why": f"{KIND_NAMES[kind]} chưa nối với nguồn bằng track"})
                out.append(entry)
                continue
            if kind == "esd":                             # pad cụt: chỉ đòi không linh kiện nào đứng giữa nguồn và nó
                behind = []
                for other_node in cap_nodes + [guard["node"] for other, guard in role["guards"].items() if other != ref] + list(role["loads"]):
                    for other_pad in pads_of(board, topology, components, other_node):
                        if other_pad not in graph.pads:
                            continue
                        around = graph.reach(graph.pad_node(part_pad), avoid=other_pad)
                        if not any(source in around for source in source_nodes):
                            behind.append(other_pad.name)
                entry.update({"behind": behind, "ok": not behind})
                out.append(entry)
                continue
            for load in serves:
                for load_pad in pads_of(board, topology, components, load):
                    if load_pad not in graph.pads:
                        continue
                    item = {"load": load_pad.name, "ok": None, "through_mm": None, "bypass_mm": None, "stub_mm": None}
                    whole = graph.reach(graph.pad_node(load_pad))
                    direct = min((whole.get(source, math.inf) for source in source_nodes), default=math.inf)
                    part_to_load = whole.get(graph.pad_node(part_pad), math.inf)
                    if direct == math.inf:
                        item["why"] = "chưa nối với nguồn bằng track (qua vùng đổ hoặc chưa đi dây)"
                    elif part_to_load == math.inf:
                        item.update({"ok": False, "bypass_mm": round(direct, 2), "why": f"{KIND_NAMES[kind]} không nối với đường nguồn -> pad này bằng track"})
                    else:
                        around = graph.reach(graph.pad_node(load_pad), avoid=part_pad)
                        bypass = min((around.get(source, math.inf) for source in source_nodes), default=math.inf)
                        stub = min(max(0.0, (from_part[source] + part_to_load - whole[source]) / 2) for source in source_nodes if source in from_part and source in whole)
                        item.update({"ok": bypass == math.inf, "through_mm": round(to_part + part_to_load, 2),
                                     "bypass_mm": None if bypass == math.inf else round(bypass, 2), "stub_mm": round(stub, 2)})
                        if bypass < math.inf:
                            item["why"] = (f"{KIND_NAMES[kind]} treo trên nhánh: dòng tới pad này không qua pad {KIND_NAMES[kind]}" if item["stub_mm"] > 0.05
                                           else f"có đường song song từ nguồn tới pad này không qua pad {KIND_NAMES[kind]}")
                    entry["serves"].append(item)
            states = [item["ok"] for item in entry["serves"]]
            entry["ok"] = False if False in states else (None if None in states else True)
            out.append(entry)
    return out


def summary(found):
    """Tóm tắt check(): số linh kiện đã xét và số đạt thứ tự, theo loại; những linh kiện không đạt và những linh kiện chưa xét được."""
    kinds = {}
    for item in found:
        counts = kinds.setdefault(item["kind"], {"count": 0, "ordered": 0})
        counts["count"] += 1
        counts["ordered"] += 1 if item["ok"] is True else 0
    return {"parts": len(found), "ordered": sum(1 for item in found if item["ok"] is True),
            "unordered": [item["part"] for item in found if item["ok"] is False], "unknown": [item["part"] for item in found if item["ok"] is None],
            "pairs": sum(len(item["serves"]) for item in found), "pairs_ordered": sum(1 for item in found for load in item["serves"] if load["ok"] is True),
            "kinds": kinds}


def problems(found):
    """Những linh kiện vi phạm thứ tự "nguồn cấp -> (TVS) -> pad tụ -> pad tải" (quy ước của bộ thiết kế tham chiếu). Rỗng = đạt."""
    out = []
    for item in found:
        name, label = KIND_NAMES[item["kind"]], f"{item['part']} ({item['net']})"
        if item["ok"] is None and not item["serves"]:
            out.append(f"{label}: {item.get('why') or 'chưa xét được'}")
            continue
        if item["kind"] == "esd":
            if item["behind"]:
                out.append(f"{label}: chân nguồn của IC ESD lấy nguồn sau {', '.join(item['behind'])}; nó phải rẽ ra trước mọi linh kiện khác trên net")
            continue
        for load in item["serves"]:
            if load["ok"] is False:
                out.append(f"{label}: {' / '.join(item['sources'])} tới {load['load']} có đường {load['bypass_mm']} mm không qua pad {name}"
                           + (f" (qua {name}: {load['through_mm']} mm; pad {name} cách đường đó {load['stub_mm']} mm)" if load["through_mm"] is not None else "")
                           + f": {load.get('why', '')}")
            elif load["ok"] is None:
                out.append(f"{label}: {load['load']}: {load.get('why', 'chưa xét được')}")
    return out


def pin_cuts(board, pairs):
    """Phép đo KHÔNG cần biết ai là nguồn, dùng cho board bên ngoài (không có topology): với từng cặp (ref tụ, tên net trên board, tên pad chân IC "U1.8"),
    pad tụ có chặn mọi đường đồng từ chân IC tới phần còn lại của net không.

    "Phần còn lại" = pad của mọi linh kiện khác trên net đó, trừ tụ (ref bắt đầu bằng C) và trừ chính IC. Trả về [{"cap", "net", "pin", "state", "stub_mm", "bypass_mm"}]:
      in_line      bỏ pad tụ thì chân IC không còn nối với linh kiện nào khác bằng track: dòng tới chân, từ bất kỳ nguồn nào, đều qua pad tụ;
      bypassed     chân IC vẫn tới được một linh kiện khác mà không qua pad tụ ("bypass_mm": đường ngắn nhất như thế; "stub_mm": pad tụ cách đường ngắn nhất
                   chân IC -> linh kiện khác bao xa, 0 = nằm trên đường đó nhưng còn một đường song song);
      pour         chân IC không nối với linh kiện nào khác bằng track (cấp qua vùng đổ đồng / mặt nguồn): không xét được bằng track;
      cap_on_pour  chân IC có track tới linh kiện khác nhưng pad tụ không nằm trên mạng track đó (tụ nối qua vùng đổ đồng).
    """
    out, graphs = [], {}
    for cap_ref, net, pin_name in pairs:
        graph = graphs.get(net) or graphs.setdefault(net, NetGraph(board, net))
        pin = next((pad for pad in graph.pads if pad.name == pin_name), None)
        cap_pads = [pad for pad in graph.pads if pad.ref == cap_ref]
        entry = {"cap": cap_ref, "net": net, "pin": pin_name, "state": None, "stub_mm": None, "bypass_mm": None}
        out.append(entry)
        if pin is None or not cap_pads:
            entry["state"] = "missing"
            continue
        others = [graph.pad_node(pad) for pad in graph.pads if pad.ref not in (cap_ref, pin.ref) and not pad.ref.startswith("C")]
        whole = graph.reach(graph.pad_node(pin))
        if not any(node in whole for node in others):
            entry["state"] = "pour"
            continue
        cap_pad = min(cap_pads, key=lambda pad: math.dist(pad.at, pin.at))
        if graph.pad_node(cap_pad) not in whole:
            entry["state"] = "cap_on_pour"
            continue
        around = graph.reach(graph.pad_node(pin), avoid=cap_pad)
        bypass = min((around[node] for node in others if node in around), default=None)
        from_cap = graph.reach(graph.pad_node(cap_pad))
        stub = min(max(0.0, (from_cap[node] + whole[graph.pad_node(cap_pad)] - whole[node]) / 2) for node in others if node in whole and node in from_cap)
        entry.update({"state": "in_line" if bypass is None else "bypassed", "stub_mm": round(stub, 2), "bypass_mm": None if bypass is None else round(bypass, 2)})
    return out


RENDER_COLOURS = {"background": (16, 22, 28), "outline": (214, 204, 60), "pad": (92, 60, 60), "track": (110, 70, 70), "track_other_layer": (52, 72, 110),
                  "supply": (232, 150, 60), "supply_other_layer": (150, 110, 80), "source": (255, 226, 80), "cap": (98, 228, 132), "guard": (226, 120, 226),
                  "load": (96, 190, 255), "bad": (255, 70, 70), "via": (150, 156, 164), "text": (235, 235, 235)}


def render(board, topology, components, found=None, region=None, scale=40, nets=None, labels=True):
    """Ảnh soi thứ tự dòng nguồn của mặt F.Cu. Cần Pillow.

    Track của net nguồn cam (đoạn ở B.Cu nâu nhạt); pad nguồn vàng, pad tụ lục, pad TVS / chân nguồn IC ESD tím, pad tải lam; đồng khác đỏ sẫm.
    Mỗi cặp (linh kiện, pad) không đạt có một vạch đỏ dọc đường đồng ngắn nhất từ nguồn tới pad đó mà KHÔNG qua pad linh kiện;
    linh kiện không đạt được khoanh đỏ. `region` = (x0, y0, x1, y1) mm, mặc định cả board; `scale` = điểm ảnh trên mm; `nets` giới hạn các net được tô.
    """
    from PIL import Image, ImageDraw, ImageFont
    from refkit import geometry
    colours = RENDER_COLOURS
    role = roles(topology, components)
    found = check(board, topology, components) if found is None else found
    if region is None:
        if board.outline:
            region = (board.outline[0] - 1.0, board.outline[1] - 1.0, board.outline[2] + 1.0, board.outline[3] + 1.0)
        else:
            xs, ys = zip(*[pad.at for pad in board.pads()])
            region = (min(xs) - 2.0, min(ys) - 2.0, max(xs) + 2.0, max(ys) + 2.0)
    left, top, right, bottom = region
    over = 2                                              # vẽ gấp đôi rồi thu nhỏ: mép mịn mà không cần thư viện nào khác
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

    wanted = set(nets or role)
    lit = {board_net(board, topology, components, name) for name in wanted}
    for back in (True, False):                            # track B.Cu nằm dưới, track F.Cu nằm trên
        for supply in (False, True):
            for segment in board.segments:
                if (segment["layer"] == "B.Cu") != back or (segment["net"] in lit) != supply:
                    continue
                if supply:
                    colour = colours["supply_other_layer"] if back else colours["supply"]
                else:
                    colour = colours["track_other_layer"] if back else colours["track"]
                line(segment["a"], segment["b"], colour, segment["w"])
    kinds = {}
    for net_name, info in role.items():
        if net_name not in wanted:
            continue
        for kind, nodes in (("load", info["loads"]), ("cap", [cap["node"] for cap in info["caps"].values()]),
                            ("guard", [guard["node"] for guard in info["guards"].values()]), ("source", info["sources"])):
            for node in nodes:
                for pad in pads_of(board, topology, components, node):
                    kinds[id(pad)] = kind
    for pad in board.pads():
        if pad.through or pad.on_layer("F.Cu"):
            geometry._paint_pad(draw, px, pad, colours[kinds.get(id(pad), "pad")], zoom, colours["background"])
    for via in board.vias:
        centre, outer, inner = px(via["at"]), via["size"] * zoom / 2, via["drill"] * zoom / 2
        draw.ellipse([centre[0] - outer, centre[1] - outer, centre[0] + outer, centre[1] + outer], fill=colours["via"])
        draw.ellipse([centre[0] - inner, centre[1] - inner, centre[0] + inner, centre[1] + inner], fill=colours["background"])
    graphs = {}
    for item in found:
        if item["net"] not in wanted or item["ok"] is not False:
            continue
        graph = graphs.setdefault(item["net"], NetGraph(board, item.get("board_net", item["net"])))
        source_nodes = [graph.pad_node(pad) for node in item["sources"] for pad in pads_of(board, topology, components, node) if pad in graph.pads]
        part_pad = next(pad for pad in board.footprints[item["part"]].pads if pad in graph.pads)
        for load in item["serves"]:
            if load["ok"] is False:
                load_pad = next(pad for pad in graph.pads if pad.name == load["load"])
                _, points = graph.path(graph.pad_node(load_pad), source_nodes, avoid=part_pad)
                for start, end in zip(points, points[1:]):
                    line(start, end, colours["bad"], 0.12)
        centre, radius = px(part_pad.at), 1.0 * zoom
        draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], outline=colours["bad"], width=max(2, int(0.08 * zoom)))
    if board.outline:
        draw.rectangle([px((board.outline[0], board.outline[1])), px((board.outline[2], board.outline[3]))], outline=colours["outline"], width=max(2, int(0.06 * zoom)))
    picture = picture.resize((size[0] // over, size[1] // over), Image.LANCZOS)
    if labels:
        draw = ImageDraw.Draw(picture)
        try:
            label_font = ImageFont.load_default(max(11, int(scale * 0.34)))
        except TypeError:                                 # Pillow cũ: phông mặc định không đổi cỡ được
            label_font = ImageFont.load_default()
        for footprint in board.footprints.values():
            if left <= footprint.at[0] <= right and top <= footprint.at[1] <= bottom:
                spot = ((footprint.at[0] - left) * scale, (footprint.at[1] - top) * scale)
                draw.text((spot[0] - 8, spot[1] - 7), footprint.ref, fill=colours["text"], font=label_font)
    return picture


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--topo", required=True)
    parser.add_argument("--pcb", required=True)
    parser.add_argument("--house", action="store_true", help="mã thoát 1 nếu có tụ, TVS hay IC ESD không đứng đúng thứ tự trên đường nguồn -> tải")
    parser.add_argument("--png", help="ghi ảnh soi thứ tự dòng nguồn ra file này (cần Pillow)")
    parser.add_argument("--region", help="x0,y0,x1,y1 (mm) cho --png")
    parser.add_argument("--scale", type=float, default=40, help="điểm ảnh trên mm cho --png")
    args = parser.parse_args()
    components, topologies = load_dataset()
    board = model.Board(args.pcb)
    found = check(board, topologies[args.topo], components)
    for item in found:
        if item["kind"] == "esd":
            state = "?" if item["ok"] is None else "đạt" if item["ok"] else "KHÔNG"
            detail = f"{item['part']}: rẽ ra trước mọi linh kiện khác: {state}" + (f" (đứng sau {', '.join(item['behind'])})" if item.get("behind") else "")
        else:
            loads = ", ".join(f"{load['load']} {'đạt' if load['ok'] else 'KHÔNG' if load['ok'] is False else '?'}" for load in item["serves"])
            detail = f"{KIND_NAMES[item['kind']]} -> {loads or 'không có tải trên net'}"
        print(f"{item['part']:5} {item['kind']:4} {item['net']:9} nguồn {' / '.join(item['sources'])} ({item['source_why']}) -> {detail}")
    print(json.dumps(summary(found), ensure_ascii=False))
    if args.png:
        region = tuple(float(value) for value in args.region.split(",")) if args.region else None
        render(board, topologies[args.topo], components, found, region=region, scale=args.scale).save(args.png)
        print("ảnh:", args.png)
    if args.house:
        wrong = problems(found)
        for line in wrong:
            print("THỨ TỰ DÒNG NGUỒN:", line)
        sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
