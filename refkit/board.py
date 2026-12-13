"""Mô hình hình học của một file .kicad_pcb, đọc bằng Python thuần (KiCad 5 → 10).

Dùng chung cho score.py (chấm bài), measure_ref.py (đo thiết kế tham chiếu bên
ngoài) và selftest.py. Không cần cài KiCad.

Toạ độ: mm, trục Y hướng xuống như KiCad. Góc quay theo quy ước của KiCad
(dương = ngược chiều kim đồng hồ khi nhìn trên màn hình).
"""
import hashlib
import math

from . import sexpr

EPS = 1e-6


def sha256(path):
    """SHA256 của nội dung file, coi CRLF như LF để git đổi kiểu xuống dòng không làm đổi mã băm."""
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read().replace(b"\r\n", b"\n")).hexdigest()


def rotate(px, py, degrees):
    angle = math.radians(degrees)
    return (px * math.cos(angle) + py * math.sin(angle), -px * math.sin(angle) + py * math.cos(angle))


def convex_hull(points):
    points = sorted(set((round(x, 6), round(y, 6)) for x, y in points))
    if len(points) <= 2:
        return points

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def convex_overlap(poly_a, poly_b):
    """Độ chồng lấn (mm) của hai đa giác lồi theo định lý trục tách; <= 0 là không chồng."""
    if len(poly_a) < 3 or len(poly_b) < 3:
        return 0.0
    depth = math.inf
    for poly in (poly_a, poly_b):
        for index, start in enumerate(poly):
            end = poly[(index + 1) % len(poly)]
            normal = (end[1] - start[1], start[0] - end[0])
            length = math.hypot(*normal)
            if length < EPS:
                continue
            normal = (normal[0] / length, normal[1] / length)
            a = [p[0] * normal[0] + p[1] * normal[1] for p in poly_a]
            b = [p[0] * normal[0] + p[1] * normal[1] for p in poly_b]
            depth = min(depth, min(max(a), max(b)) - max(min(a), min(b)))
            if depth <= 0:
                return depth
    return depth


def point_segment_distance(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx * dx + dy * dy
    if length2 < EPS:
        return math.dist(point, start)
    t = max(0.0, min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length2))
    return math.dist(point, (start[0] + t * dx, start[1] + t * dy))


class Pad:
    def __init__(self, ref, number, kind, shape, at, size, angle, layers, net, drill):
        self.ref, self.number, self.kind, self.shape = ref, number, kind, shape
        self.at, self.size, self.angle = at, size, angle
        self.layers, self.net, self.drill = layers, net, drill
        self.through = kind in ("thru_hole", "np_thru_hole")

    @property
    def name(self):
        return f"{self.ref}.{self.number}"

    def on_layer(self, layer):
        return self.through or layer in self.layers or "*.Cu" in self.layers

    @property
    def copper_layers(self):
        if self.through or "*.Cu" in self.layers:
            return ("F.Cu", "B.Cu")
        return tuple(layer for layer in self.layers if layer.endswith(".Cu"))

    def corners(self):
        half_w, half_h = self.size[0] / 2, self.size[1] / 2
        return [(self.at[0] + dx, self.at[1] + dy)
                for dx, dy in (rotate(sx * half_w, sy * half_h, self.angle) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)))]

    def box(self):
        xs, ys = zip(*self.corners())
        return (min(xs), min(ys), max(xs), max(ys))

    def contains(self, point, margin=0.0):
        local = rotate(point[0] - self.at[0], point[1] - self.at[1], -self.angle)
        return abs(local[0]) <= self.size[0] / 2 + margin and abs(local[1]) <= self.size[1] / 2 + margin

    def gap_to(self, other):
        """Khe hở đồng–đồng gần đúng (mm) giữa hai pad, tính theo hình chữ nhật bao đã xoay."""
        a, b = self.corners(), other.corners()
        overlap = convex_overlap(a, b)
        if overlap > 0:
            return 0.0
        best = math.inf
        for poly_a, poly_b in ((a, b), (b, a)):
            for point in poly_a:
                for index, start in enumerate(poly_b):
                    best = min(best, point_segment_distance(point, start, poly_b[(index + 1) % len(poly_b)]))
        return best


def chain_loops(segments):
    """Ghép các đoạn thẳng rời (fp_line) thành các vòng kín theo đầu mút trùng nhau."""
    def key(point):
        return (round(point[0], 3), round(point[1], 3))
    links = {}
    for a, b in segments:
        links.setdefault(key(a), []).append(key(b))
        links.setdefault(key(b), []).append(key(a))
    loops, seen = [], set()
    for start in links:
        if start in seen or len(links[start]) != 2:
            continue
        loop, previous, current = [start], None, start
        while True:
            seen.add(current)
            following = [point for point in links[current] if point != previous]
            if not following:
                break
            previous, current = current, following[0]
            if current == start or current in seen:
                break
            loop.append(current)
        if len(loop) >= 3:
            loops.append(loop)
    return loops


def polygon_area(polygon):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(polygon, polygon[1:] + polygon[:1]))) / 2


def point_in_polygon(point, polygon, margin=0.0):
    """Điểm nằm hẳn bên trong đa giác, cách mọi cạnh hơn margin."""
    inside = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > point[1]) != (b[1] > point[1]) and point[0] < (b[0] - a[0]) * (point[1] - a[1]) / (b[1] - a[1]) + a[0]:
            inside = not inside
    return inside and all(point_segment_distance(point, a, b) > margin for a, b in zip(polygon, polygon[1:] + polygon[:1]))


def polygons_overlap(poly_a, poly_b, margin=0.002):
    """Hai đa giác đơn (lồi hoặc lõm) có phần trong chung; chạm cạnh trong phạm vi margin không tính."""
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    edges_a = list(zip(poly_a, poly_a[1:] + poly_a[:1]))
    edges_b = list(zip(poly_b, poly_b[1:] + poly_b[:1]))
    for p, q in edges_a:
        for r, s in edges_b:
            d1, d2, d3, d4 = orient(p, q, r), orient(p, q, s), orient(r, s, p), orient(r, s, q)
            scale = margin * max(math.dist(p, q), math.dist(r, s), 1e-9)
            if d1 * d2 < 0 and d3 * d4 < 0 and min(abs(d1), abs(d2), abs(d3), abs(d4)) > scale:
                return True
    return any(point_in_polygon(point, poly_b, margin) for point in poly_a) or any(point_in_polygon(point, poly_a, margin) for point in poly_b)


class Footprint:
    def __init__(self, ref, lib_id, at, rotation, layer, value):
        self.ref, self.lib_id, self.at, self.rotation, self.layer, self.value = ref, lib_id, at, rotation, layer, value
        self.pads = []
        self.courtyard = []          # bao lồi của courtyard trong toạ độ board (dùng cho hộp bao)
        self.courtyard_polygons = [] # các vòng courtyard thật, có thể lõm (ví dụ module có vùng cấm anten)

    def overlap_with(self, other):
        """None nếu không chồng; ngược lại là độ sâu chồng (mm) khi cả hai lồi, hoặc 0.0 khi có đa giác lõm."""
        mine = self.courtyard_polygons or [self.courtyard]
        theirs = other.courtyard_polygons or [other.courtyard]
        if not any(len(a) >= 3 and len(b) >= 3 and polygons_overlap(a, b) for a in mine for b in theirs):
            return None
        simple = len(mine) == 1 and len(theirs) == 1 and len(mine[0]) == len(self.courtyard) and len(theirs[0]) == len(other.courtyard)
        return max(convex_overlap(self.courtyard, other.courtyard), 0.0) if simple else 0.0

    def courtyard_area(self):
        if self.courtyard_polygons:
            return sum(polygon_area(polygon) for polygon in self.courtyard_polygons)
        box = self.box()
        return (box[2] - box[0]) * (box[3] - box[1])

    def pads_named(self, numbers):
        return [pad for pad in self.pads if pad.number in numbers]

    def box(self):
        points = self.courtyard or [corner for pad in self.pads for corner in pad.corners()] or [self.at]
        xs, ys = zip(*points)
        return (min(xs), min(ys), max(xs), max(ys))


class Board:
    def __init__(self, path):
        self.path = str(path)
        self.sha256 = sha256(path)
        tree = sexpr.load(path)
        if tree[0] != "kicad_pcb":
            raise ValueError(f"{path} không phải file .kicad_pcb")
        self.version = sexpr.value(tree, "version")
        self.net_names = {}
        for net in sexpr.children(tree, "net"):          # KiCad <= 9: bảng (net số "tên")
            if len(net) >= 3:
                self.net_names[str(net[1])] = str(net[2])
        self.footprints = {}
        self.duplicate_refs = []
        area_nodes = [(None, node) for node in sexpr.children(tree, "zone")]
        for node in sexpr.children(tree, "footprint") + sexpr.children(tree, "module"):
            footprint = self._footprint(node)
            if footprint.ref in self.footprints:
                self.duplicate_refs.append(footprint.ref)
            self.footprints[footprint.ref] = footprint
            area_nodes += [(footprint.ref, zone) for zone in sexpr.children(node, "zone")]
        self.keepouts = []                           # vùng cấm (rule area) của board và của từng footprint; đường bao luôn ở toạ độ board
        for owner, node in area_nodes:
            rules = sexpr.child(node, "keepout")
            shape = sexpr.child(node, "polygon")
            if rules is None or not shape:
                continue
            layers = []
            for item in (sexpr.child(node, "layers") or sexpr.child(node, "layer") or [])[1:]:
                layers += ["F.Cu", "B.Cu"] if str(item) in ("F&B.Cu", "*.Cu") else [str(item)]
            points = [tuple(float(v) for v in xy[1:3]) for xy in sexpr.children(sexpr.child(shape, "pts"), "xy")]
            deny = sorted(str(item[0]) for item in rules[1:] if isinstance(item, list) and len(item) >= 2 and str(item[1]) == "not_allowed")
            if len(points) >= 3:
                self.keepouts.append({"owner": owner, "layers": layers, "outline": points, "deny": deny})
        self.segments = []
        for node in sexpr.children(tree, "segment"):
            start, end = sexpr.numbers(node, "start"), sexpr.numbers(node, "end")
            self.segments.append({"a": tuple(start[:2]), "b": tuple(end[:2]), "w": float(sexpr.value(node, "width", default=0)),
                                  "layer": str(sexpr.value(node, "layer")), "net": self._net(node), "kind": "segment"})
        for node in sexpr.children(tree, "arc"):
            start, mid, end = sexpr.numbers(node, "start"), sexpr.numbers(node, "mid"), sexpr.numbers(node, "end")
            if not (start and mid and end) or sexpr.child(node, "net") is None:
                continue
            base = {"w": float(sexpr.value(node, "width", default=0)), "layer": str(sexpr.value(node, "layer")), "net": self._net(node), "kind": "arc"}
            self.segments.append({**base, "a": tuple(start[:2]), "b": tuple(mid[:2])})       # cung = 2 dây cung: đủ cho liên thông và chiều dài gần đúng
            self.segments.append({**base, "a": tuple(mid[:2]), "b": tuple(end[:2])})
        self.vias = []
        for node in sexpr.children(tree, "via"):
            at = sexpr.numbers(node, "at")
            self.vias.append({"at": tuple(at[:2]), "size": float(sexpr.value(node, "size", default=0.6)),
                              "drill": float(sexpr.value(node, "drill", default=0.3)), "net": self._net(node)})
        self.zones = []
        for node in sexpr.children(tree, "zone"):
            layers = []
            for item in (sexpr.child(node, "layers") or sexpr.child(node, "layer") or [])[1:]:
                layers += ["F.Cu", "B.Cu"] if str(item) in ("F&B.Cu", "*.Cu") else [str(item)]
            outline = sexpr.child(node, "polygon")
            points = [tuple(float(v) for v in xy[1:3]) for xy in sexpr.children(sexpr.child(outline, "pts"), "xy")] if outline else []
            name = sexpr.value(node, "net_name")
            keepout = sexpr.child(node, "keepout") is not None
            fills = []                                   # [(lớp, đa giác)]: mỗi đảo đồng sau khi fill là một đa giác; lỗ được nối vào biên bằng khe rộng 0
            for fill in sexpr.children(node, "filled_polygon"):
                shape = [tuple(float(v) for v in xy[1:3]) for xy in sexpr.children(sexpr.child(fill, "pts") or [], "xy")]
                if len(shape) >= 3:
                    fills.append((str(sexpr.value(fill, "layer", default=layers[0] if layers else "")), shape))
            connect = sexpr.child(node, "connect_pads") or []
            mode = next((str(item) for item in connect[1:] if not isinstance(item, list)), "thermal")     # yes = nối đặc; không ghi = nan nhiệt
            settings = sexpr.child(node, "fill") or []
            self.zones.append({"net": str(name) if name is not None else self._net(node), "layers": layers, "outline": points,
                               "filled": bool(fills), "keepout": keepout, "fills": fills, "connect": mode,
                               "clearance": next((float(item[1]) for item in connect[1:] if isinstance(item, list) and item[0] == "clearance"), None),
                               "thermal_gap": float(sexpr.value(settings, "thermal_gap", default=0.5)) if settings else 0.5})
        self.outline = self._outline(tree)

    # ------------------------------------------------------------------ đọc
    def _net(self, node):
        net = sexpr.child(node, "net")
        if net is None or len(net) < 2:
            return ""
        if len(net) >= 3:
            return str(net[2])
        if isinstance(net[1], sexpr.Str):
            return str(net[1])
        return self.net_names.get(str(net[1]), "" if str(net[1]) == "0" else str(net[1]))

    def _footprint(self, node):
        at = sexpr.numbers(node, "at")
        x, y, rotation = at[0], at[1], (at[2] if len(at) > 2 else 0.0)
        ref = value = ""
        for prop in sexpr.children(node, "property"):
            if prop[1] == "Reference":
                ref = str(prop[2])
            elif prop[1] == "Value":
                value = str(prop[2])
        for item in sexpr.children(node, "fp_text"):
            if item[1] == "reference" and not ref:
                ref = str(item[2])
            elif item[1] == "value" and not value:
                value = str(item[2])
        footprint = Footprint(ref, str(node[1]), (x, y), rotation, str(sexpr.value(node, "layer")), value)

        def world(px, py):
            dx, dy = rotate(px, py, rotation)
            return (x + dx, y + dy)

        for pad in sexpr.children(node, "pad"):
            pad_at = sexpr.numbers(pad, "at")
            size = sexpr.numbers(pad, "size")
            if not pad_at or not size:
                continue
            drill = sexpr.child(pad, "drill")
            drill_mm = next((float(item) for item in (drill or [])[1:] if _is_number(item)), 0.0)
            footprint.pads.append(Pad(ref, str(pad[1]), str(pad[2]), str(pad[3]), world(pad_at[0], pad_at[1]), (size[0], size[1]),
                                      pad_at[2] if len(pad_at) > 2 else 0.0,
                                      [str(item) for item in (sexpr.child(pad, "layers") or [])[1:]], self._net(pad), drill_mm))
        points, loose, polygons = [], [], []
        for kind in ("fp_line", "fp_rect", "fp_poly", "fp_circle", "fp_arc"):
            for shape in sexpr.children(node, kind):
                layer = str(sexpr.value(shape, "layer", default=""))
                if not layer.endswith("CrtYd"):
                    continue
                start, end = sexpr.numbers(shape, "start"), sexpr.numbers(shape, "end")
                if kind == "fp_rect":
                    polygons.append([(start[0], start[1]), (end[0], start[1]), (end[0], end[1]), (start[0], end[1])])
                elif kind == "fp_circle":
                    centre = sexpr.numbers(shape, "center")
                    radius = math.dist(centre[:2], end[:2])
                    polygons.append([(centre[0] + radius * math.cos(math.radians(a)), centre[1] + radius * math.sin(math.radians(a))) for a in range(0, 360, 15)])
                elif kind == "fp_poly":
                    polygons.append([tuple(float(v) for v in xy[1:3]) for xy in sexpr.children(sexpr.child(shape, "pts"), "xy")])
                elif kind == "fp_line":
                    loose.append((tuple(start[:2]), tuple(end[:2])))
                else:
                    points += [tuple(values[:2]) for values in (start, end, sexpr.numbers(shape, "mid")) if values]
        polygons += chain_loops(loose)
        points += [point for polygon in polygons for point in polygon] + [point for segment in loose for point in segment]
        footprint.courtyard = convex_hull([world(px, py) for px, py in points])
        footprint.courtyard_polygons = [[world(px, py) for px, py in polygon] for polygon in polygons]
        return footprint

    def _outline(self, tree):
        points = []
        nodes = [(node, None) for kind in ("gr_line", "gr_rect", "gr_arc", "gr_circle", "gr_poly") for node in sexpr.children(tree, kind)]
        for node, _ in nodes:
            if str(sexpr.value(node, "layer", default="")) != "Edge.Cuts":
                continue
            start, end = sexpr.numbers(node, "start"), sexpr.numbers(node, "end")
            if node[0] == "gr_rect":
                points += [(start[0], start[1]), (end[0], start[1]), (end[0], end[1]), (start[0], end[1])]
            elif node[0] == "gr_circle":
                centre = sexpr.numbers(node, "center")
                radius = math.dist(centre[:2], end[:2])
                points += [(centre[0] - radius, centre[1] - radius), (centre[0] + radius, centre[1] + radius)]
            elif node[0] == "gr_poly":
                points += [tuple(float(v) for v in xy[1:3]) for xy in sexpr.children(sexpr.child(node, "pts"), "xy")]
            else:
                points += [tuple(values[:2]) for values in (start, end, sexpr.numbers(node, "mid")) if values]
        if not points:
            return None
        xs, ys = zip(*points)
        return (min(xs), min(ys), max(xs), max(ys))

    # ------------------------------------------------------------------ tiện ích
    def pads(self):
        return [pad for footprint in self.footprints.values() for pad in footprint.pads]

    def zone_layers(self, net):
        return {layer for zone in self.zones if zone["net"] == net and not zone["keepout"] for layer in zone["layers"]}


def _is_number(item):
    try:
        float(item)
        return True
    except (TypeError, ValueError):
        return False


def strip_net(name):
    """Tên net để so khớp: bỏ dấu '/' của sheet gốc KiCad."""
    return name[1:] if name.startswith("/") else name


class Copper:
    """Đồ thị đồng của một net: pad, đầu mút track, via. Có xét lớp và nối chữ T."""

    def __init__(self, board, net, zones_connect=True):
        self.board, self.net = board, net
        self.pads = [pad for pad in board.pads() if pad.net == net]
        self.segments = [segment for segment in board.segments if segment["net"] == net]
        self.vias = [via for via in board.vias if via["net"] == net]
        self.zone_layers = board.zone_layers(net) if zones_connect else set()
        self.nodes = []              # (kind, index, layer_set, point)
        self.edges = {}              # node -> {node: length}
        self._build()

    def _add_edge(self, a, b, length):
        self.edges.setdefault(a, {})[b] = min(length, self.edges.get(a, {}).get(b, math.inf))
        self.edges.setdefault(b, {})[a] = min(length, self.edges.get(b, {}).get(a, math.inf))

    def _build(self):
        ends = []                    # (node, point, layer, half_width)
        for index, segment in enumerate(self.segments):
            a, b = ("s", index, 0), ("s", index, 1)
            self._add_edge(a, b, math.dist(segment["a"], segment["b"]))
            ends.append((a, segment["a"], segment["layer"], segment["w"] / 2))
            ends.append((b, segment["b"], segment["layer"], segment["w"] / 2))
        # đầu mút với đầu mút / thân track khác cùng lớp (nối chữ T)
        for i, (node, point, layer, half) in enumerate(ends):
            for other, other_point, other_layer, other_half in ends[i + 1:]:
                if layer == other_layer and math.dist(point, other_point) <= max(half, other_half) + 0.005:
                    self._add_edge(node, other, 0.0)
            for index, segment in enumerate(self.segments):
                if node[1] == index or segment["layer"] != layer:
                    continue
                if point_segment_distance(point, segment["a"], segment["b"]) <= segment["w"] / 2 + 0.005:
                    self._add_edge(node, ("s", index, 0), math.dist(point, segment["a"]))
                    self._add_edge(node, ("s", index, 1), math.dist(point, segment["b"]))
        for index, via in enumerate(self.vias):
            node = ("v", index)
            self.edges.setdefault(node, {})
            for end_node, point, layer, half in ends:
                if math.dist(point, via["at"]) <= via["size"] / 2 + 0.005:
                    self._add_edge(node, end_node, 0.0)
            for seg_index, segment in enumerate(self.segments):
                if point_segment_distance(via["at"], segment["a"], segment["b"]) <= segment["w"] / 2 + 0.005:
                    self._add_edge(node, ("s", seg_index, 0), math.dist(via["at"], segment["a"]))
                    self._add_edge(node, ("s", seg_index, 1), math.dist(via["at"], segment["b"]))
        for index, pad in enumerate(self.pads):
            node = ("p", index)
            self.edges.setdefault(node, {})
            for end_node, point, layer, half in ends:
                if pad.on_layer(layer) and pad.contains(point, margin=0.005):
                    self._add_edge(node, end_node, math.dist(point, pad.at))
            for seg_index, segment in enumerate(self.segments):          # track đi xuyên qua pad
                if pad.on_layer(segment["layer"]) and point_segment_distance(pad.at, segment["a"], segment["b"]) <= segment["w"] / 2 + 0.005:
                    self._add_edge(node, ("s", seg_index, 0), math.dist(pad.at, segment["a"]))
                    self._add_edge(node, ("s", seg_index, 1), math.dist(pad.at, segment["b"]))
            for via_index, via in enumerate(self.vias):
                if pad.contains(via["at"], margin=0.005):
                    self._add_edge(node, ("v", via_index), math.dist(via["at"], pad.at))
        # zone: pad/via chạm lớp có zone cùng net coi như nối qua zone (DRC native mới là trọng tài)
        if self.zone_layers:
            hub = ("z",)
            self.edges.setdefault(hub, {})
            for index, pad in enumerate(self.pads):
                if any(pad.on_layer(layer) for layer in self.zone_layers):
                    self._add_edge(hub, ("p", index), 0.0)
            for index in range(len(self.vias)):
                self._add_edge(hub, ("v", index), 0.0)

    def groups(self):
        """Các cụm pad đã nối với nhau bằng đồng."""
        seen, out = set(), []
        for index in range(len(self.pads)):
            start = ("p", index)
            if start in seen:
                continue
            stack, members = [start], []
            seen.add(start)
            while stack:
                node = stack.pop()
                if node[0] == "p":
                    members.append(self.pads[node[1]].name)
                for other in self.edges.get(node, {}):
                    if other not in seen:
                        seen.add(other)
                        stack.append(other)
            out.append(sorted(set(members)))
        merged = {}
        for members in out:                      # hai pad cùng số của một linh kiện (tab + chân) tính là một
            merged.setdefault(tuple(members), members)
        return list(merged.values())

    def path_length(self, pad_a, pad_b, through_zone=False):
        """Chiều dài đường đồng ngắn nhất giữa hai pad (Dijkstra); None nếu chưa nối."""
        import heapq
        try:
            start, goal = ("p", self.pads.index(pad_a)), ("p", self.pads.index(pad_b))
        except ValueError:
            return None
        best = {start: 0.0}
        heap = [(0.0, 0, start)]
        counter = 1
        while heap:
            cost, _, node = heapq.heappop(heap)
            if node == goal:
                return cost
            if cost > best.get(node, math.inf):
                continue
            for other, length in self.edges.get(node, {}).items():
                if other == ("z",) and not through_zone:
                    continue
                new = cost + length
                if new < best.get(other, math.inf):
                    best[other] = new
                    heapq.heappush(heap, (new, counter, other))
                    counter += 1
        return None

    def dangling(self):
        """Đầu track không chạm pad, via hay track khác."""
        out = []
        for index, segment in enumerate(self.segments):
            for end in (0, 1):
                node = ("s", index, end)
                others = [other for other in self.edges.get(node, {}) if other != ("s", index, 1 - end)]
                if not others:
                    out.append(segment["a"] if end == 0 else segment["b"])
        return out
