#!/usr/bin/env python3
"""pcbops — lệnh tự động cho các việc lặp lại của layout PCB trên BẤT KỲ board KiCad 10 nào.

Agent viết một spec JSON nói ý đồ (net nào mang bao nhiêu dòng, cặp vi sai đi hành lang nào, nhóm nào phải bằng chiều dài, bước
lưới via); tool kiểm spec (khoá lạ, miền giá trị, net/pad tồn tại), làm hình học, kiểm clearance trước khi ghi, chạy DRC của KiCad
và in vài dòng tóm tắt. Không có "out" thì ghi <pcb>.ops.kicad_pcb; ghi đè đầu vào chỉ khi khai "overwrite": true. Chạy bằng Python của KiCad (run.cmd tự tìm):

    run.cmd run spec.json
    run.cmd planes|power|pair|match|stitch --pcb IN --out OUT --spec spec.json
    run.cmd check --pcb X [--spec spec.json]
    run.cmd lengths --pcb X [--nets A,B]
    run.cmd impedance --target 90 --height 0.2 --er 4.3        (không cần KiCad)

Mã thoát: 0 = mọi phép kiểm sạch; 2 = chạy xong nhưng còn việc cho agent (dòng "!" trong tóm tắt); 1 = lỗi đầu vào/spec
(in một dòng JSON {"error": ...}). Thứ tự của run: planes -> power -> pairs -> match -> stitch -> luật -> fill -> check.
Xem AGENT_GUIDE.md.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    __package__ = "pcbops"
from pcbops import geom as geo
from pcbops import route_lang
from pcbops import checks

DRU_BEGIN = "# >>> pcbops (sinh tự động, sửa spec rồi chạy lại thay vì sửa tay)"
DRU_END = "# <<< pcbops"
POWER_PREFIX = "PWR_"

DEFAULT_FAB = {"clearance": 0.2, "via": [0.6, 0.3], "via_pad_edge": 0.30, "edge": 0.3, "min_thickness": 0.2, "pad_gap": 0.15}


# ----------------------------------------------------------------------------------------------------------------------------
class Ctx:
    """Board đang sửa cùng các tra cứu dùng chung. Một Ctx cho một lần chạy."""

    def __init__(self, pcb, spec):
        import pcbnew
        self.pcbnew = pcbnew
        self.spec = spec
        self.fab = {**DEFAULT_FAB, **spec.get("fab", {})}
        self.board = pcbnew.LoadBoard(pcb)
        self.source = pcb
        self.ground = spec.get("ground", "GND")
        self.report = {}
        self.rules = []            # (tên, điều kiện, khe mm) của khối luật pcbops
        self.warnings = []         # cảnh báo cho agent (mỗi cảnh báo là một việc: mã thoát 2)
        self.pours = []            # (tên zone, net, w, refs miễn, layer)
        self.refresh()

    # đơn vị
    def mm(self, value):
        return self.pcbnew.FromMM(float(value))

    def to_mm(self, value):
        return self.pcbnew.ToMM(value)

    def vec(self, point):
        return self.pcbnew.VECTOR2I(self.mm(point[0]), self.mm(point[1]))

    def pt(self, vector):
        return (round(self.to_mm(vector.x), 5), round(self.to_mm(vector.y), 5))

    def layer(self, name):
        return {"F.Cu": self.pcbnew.F_Cu, "B.Cu": self.pcbnew.B_Cu}[name]

    def refresh(self):
        board = self.board
        self.nets = board.GetNetsByName()
        self.pad_list = [pad for footprint in board.GetFootprints() for pad in footprint.Pads()]
        self.pads, self.boxes, self.pad_objs = {}, {}, {}
        for pad in self.pad_list:
            key = f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"
            box = pad.GetBoundingBox()
            self.pads.setdefault(key, []).append(self.pt(pad.GetPosition()))
            self.boxes.setdefault(key, []).append(tuple(self.to_mm(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())))
            self.pad_objs.setdefault(key, []).append(pad)
        self.keepouts = []          # (cấm via, cấm track, [layer id], vòng) từ vùng luật của board và của footprint
        areas = [z for z in board.Zones()] + [z for footprint in board.GetFootprints() for z in footprint.Zones()]
        for zone in areas:
            if zone.GetIsRuleArea():
                layers = [layer for layer in (self.pcbnew.F_Cu, self.pcbnew.B_Cu) if zone.IsOnLayer(layer)]
                self.keepouts.append((zone.GetDoNotAllowVias(), zone.GetDoNotAllowTracks(), layers, self.rings(zone.Outline())))
        outline = self.pcbnew.SHAPE_POLY_SET()
        try:
            board.GetBoardPolygonOutlines(outline)
        except TypeError:
            board.GetBoardPolygonOutlines(outline, True)
        edge_items = [d for d in board.GetDrawings() if d.GetLayer() == self.pcbnew.Edge_Cuts]
        edge_items += [g for f in board.GetFootprints() for g in f.GraphicalItems() if g.GetLayer() == self.pcbnew.Edge_Cuts]
        self.outline = self.rings(outline) if edge_items else []      # không có Edge.Cuts: KiCad trả hộp bao, không phải đường bao
        xs = [x for ring in self.outline for x, _ in ring] or [0.0]
        ys = [y for ring in self.outline for _, y in ring] or [0.0]
        self.extent = (min(xs), min(ys), max(xs), max(ys))

    def rings(self, polyset):
        found = []
        for k in range(polyset.OutlineCount()):
            chain = polyset.Outline(k)
            found.append([(self.to_mm(chain.CPoint(i).x), self.to_mm(chain.CPoint(i).y)) for i in range(chain.PointCount())])
        return found

    def pad(self, spec):
        """'J1.A6' hoặc 'J1.GND#2' -> đối tượng pad."""
        match = re.match(r"^([^.]+)\.([^#]+)(?:#(\d+))?$", spec)
        if not match or f"{match[1]}.{match[2]}" not in self.pad_objs:
            raise SystemExit(f"không có pad {spec}")
        choices = self.pad_objs[f"{match[1]}.{match[2]}"]
        return choices[int(match[3]) - 1 if match[3] else 0]

    def pad_box(self, pad):
        box = pad.GetBoundingBox()
        return tuple(self.to_mm(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom()))

    def pad_name(self, pad):
        return f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}"

    # đối tượng mới, luôn gắn vào board ngay (không tạo PCB_TRACK rời)
    def add_track(self, a, b, width, net, layer):
        track = self.pcbnew.PCB_TRACK(self.board)
        track.SetStart(self.vec(a))
        track.SetEnd(self.vec(b))
        track.SetWidth(self.mm(width))
        track.SetLayer(self.layer(layer) if isinstance(layer, str) else layer)
        track.SetNet(self.nets[net])
        self.board.Add(track)
        return track

    def add_polyline(self, points, width, net, layer):
        return [self.add_track(a, b, width, net, layer) for a, b in zip(points, points[1:]) if math.dist(a, b) > 1e-6]

    def add_via(self, point, net, size=None):
        size = size or self.fab["via"]
        via = self.pcbnew.PCB_VIA(self.board)
        via.SetPosition(self.vec(point))
        via.SetViaType(self.pcbnew.VIATYPE_THROUGH)
        via.SetLayerPair(self.pcbnew.F_Cu, self.pcbnew.B_Cu)
        try:
            via.SetWidth(self.pcbnew.F_Cu, self.mm(size[0]))
        except TypeError:
            via.SetWidth(self.mm(size[0]))
        via.SetDrill(self.mm(size[1]))
        via.SetNet(self.nets[net])
        self.board.Add(via)
        return via

    def add_zone(self, net, layer, rings, name, priority, solid=True, clearance=None):
        pcbnew = self.pcbnew
        zone = pcbnew.ZONE(self.board)
        zone.SetLayer(self.layer(layer))
        zone.SetNet(self.nets[net])
        zone.SetZoneName(name)
        zone.SetAssignedPriority(priority)
        zone.SetLocalClearance(self.mm(clearance if clearance is not None else self.fab["clearance"]))
        zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL)
        zone.SetMinThickness(self.mm(self.fab["min_thickness"]))
        outline = zone.Outline()
        for ring in rings:
            outline.NewOutline()
            for x, y in ring:
                outline.Append(self.mm(x), self.mm(y))
        self.board.Add(zone)
        return zone

    def union(self, polygons):
        pcbnew = self.pcbnew
        result = pcbnew.SHAPE_POLY_SET()
        for points in polygons:
            piece = pcbnew.SHAPE_POLY_SET()
            piece.NewOutline()
            for x, y in points:
                piece.Append(self.mm(x), self.mm(y))
            result.BooleanAdd(piece)
        result.Simplify()
        return self.rings(result)

    # kiểm khe trước khi ghi
    def item_layer(self, item):
        return item.GetLayer() if item.GetClass() != "PCB_VIA" else self.pcbnew.F_Cu

    def conflicts(self, shape, net, layer, clearance, skip=()):
        """Danh sách đồng khác net chạm `shape` (SHAPE_SEGMENT / SHAPE_CIRCLE) trong khoảng clearance trên `layer`."""
        pcbnew = self.pcbnew
        hits = []
        skip_ids = {item.m_Uuid.AsString() for item in skip}
        gap = self.mm(clearance)
        for item in self.board.GetTracks():
            if item.GetNetname() == net or item.m_Uuid.AsString() in skip_ids:
                continue
            if item.GetClass() == "PCB_VIA" or item.GetLayer() == layer:
                if item.GetEffectiveShape(layer if item.GetClass() == "PCB_VIA" else item.GetLayer()).Collide(shape, gap):
                    hits.append(f"{item.GetClass()[4:].lower()} {item.GetNetname()}")
        for pad in self.pad_list:
            if pad.GetNetname() == net or not pad.IsOnLayer(layer):
                continue
            if pad.GetEffectiveShape(layer).Collide(shape, gap):
                hits.append(f"pad {self.pad_name(pad)} {pad.GetNetname()}")
        return hits

    def segment_conflicts(self, a, b, width, net, layer, clearance=None, skip=()):
        layer_id = self.layer(layer) if isinstance(layer, str) else layer
        shape = self.pcbnew.SHAPE_SEGMENT(self.vec(a), self.vec(b), self.mm(width))
        hits = self.conflicts(shape, net, layer_id, self.fab["clearance"] if clearance is None else clearance, skip)
        # zone khác net (pour nguồn): khoảng cách tới đường bao, lấy mẫu dọc đoạn
        if self.outline:                                   # đồng phải nằm trong Edge.Cuts và cách mép ít nhất fab.edge
            steps = max(2, int(math.dist(a, b) / 0.1) + 1)
            for k in range(steps):
                point = (a[0] + (b[0] - a[0]) * k / (steps - 1), a[1] + (b[1] - a[1]) * k / (steps - 1))
                if geo.distance_to_rings(point, self.outline) != 0 or min(geo.depth_in_ring(point, r) for r in self.outline) < width / 2 + self.fab["edge"]:
                    hits.append("mép board (Edge.Cuts)")
                    break
        for no_vias, no_tracks, layers, rings in self.keepouts:
            if no_tracks and layer_id in layers:
                steps = max(2, int(math.dist(a, b) / 0.1) + 1)
                if any(geo.distance_to_rings((a[0] + (b[0] - a[0]) * k / (steps - 1), a[1] + (b[1] - a[1]) * k / (steps - 1)), rings) < width / 2
                       for k in range(steps)):
                    hits.append("keepout (cấm track)")
        for zone in self.board.Zones():
            if zone.GetIsRuleArea() or zone.GetNetname() in (net, self.ground) or not zone.IsOnLayer(layer_id):
                continue
            rings = self.rings(zone.Outline())
            steps = max(2, int(math.dist(a, b) / 0.1) + 1)
            for k in range(steps):
                t = k / (steps - 1)
                point = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                if geo.distance_to_rings(point, rings) < width / 2 + self.zone_gap(zone):
                    hits.append(f"zone {zone.GetZoneName() or zone.GetNetname()}")
                    break
        return sorted(set(hits))

    def zone_gap(self, zone):
        for name, _, w, _, _ in self.pours:
            if name == zone.GetZoneName():
                return w
        return self.to_mm(zone.GetLocalClearance() or self.mm(self.fab["clearance"]))

    def net_tracks(self, net):
        return [item for item in self.board.GetTracks() if item.GetClass() == "PCB_TRACK" and item.GetNetname() == net]

    def net_length(self, net):
        return sum(self.to_mm(item.GetLength()) for item in self.net_tracks(net))

    def net_graph(self, net):
        """Đồ thị đồng của net: nút = đầu track (và điểm track khác chạm vào giữa đoạn), cạnh = đoạn track; pad là nút nối mọi đầu
        track nằm trong nó. Trả về (adjacency {nút: [(nút, mm, track)]}, {tên pad: [nút]})."""
        tracks = self.net_tracks(net)
        key = lambda p: (round(p[0], 3), round(p[1], 3))
        ends = [(key(self.pt(t.GetStart())), key(self.pt(t.GetEnd())), t) for t in tracks]
        points = {p for a, b, _ in ends for p in (a, b)}
        adjacency = {}

        def link(a, b, size, track):
            adjacency.setdefault(a, []).append((b, size, track))
            adjacency.setdefault(b, []).append((a, size, track))

        for a, b, track in ends:
            inner = sorted((p for p in points if p not in (a, b) and geo.point_segment(p, a, b) < 1e-3), key=lambda p: math.dist(a, p))
            chain = [a] + inner + [b]
            for p, q in zip(chain, chain[1:]):
                link(p, q, math.dist(p, q), track)
        pad_nodes = {}
        for pad in self.pad_list:
            if pad.GetNetname() != net:
                continue
            inside = [p for p in points if pad.HitTest(self.vec(p))]
            if inside:
                name = self.pad_name(pad)
                pad_nodes.setdefault(name, []).extend(inside)
                for p, q in zip(inside, inside[1:]):
                    link(p, q, 0.0, None)
        return adjacency, pad_nodes

    def path_length(self, net, between=None):
        """Chiều dài (mm) và các track của đường ngắn nhất trên đồ thị đồng giữa hai pad. between=None: hai pad xa nhau nhất
        (đường kính của đồ thị trên các nút pad) — bỏ qua nhánh cụt như đoạn chữ U nối A6/B6 của USB-C."""
        import heapq
        adjacency, pad_nodes = self.net_graph(net)

        def dijkstra(sources):
            best = {s: 0.0 for s in sources}
            back = {}
            queue = [(0.0, s) for s in sources]
            heapq.heapify(queue)
            while queue:
                cost, node = heapq.heappop(queue)
                if cost > best.get(node, 1e18):
                    continue
                for other, size, track in adjacency.get(node, []):
                    if cost + size < best.get(other, 1e18) - 1e-12:
                        best[other] = cost + size
                        back[other] = (node, track)
                        heapq.heappush(queue, (cost + size, other))
            return best, back

        if between:
            missing = [p for p in between if p not in pad_nodes]
            if missing:
                raise SpecError(f"match: net {net} không có track chạm pad {missing}")
            pairs = [tuple(between)]
        else:
            names = sorted(pad_nodes)
            pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]]
        if net not in self.nets:
            raise SpecError(f"không có net {net} trên board")
        result = (self.net_length(net), [t for t in self.net_tracks(net)], None)
        longest = -1.0
        found = False
        for a, b in pairs:
            best, back = dijkstra(pad_nodes[a])
            reach = [(best[n], n) for n in pad_nodes[b] if n in best]
            if not reach:
                continue
            cost, node = min(reach)
            found = True
            if between or cost > longest:
                used = []
                while node in back:
                    node, track = back[node]
                    if track is not None and track not in used:
                        used.append(track)
                result = (cost, used, (a, b))
                longest = cost
        if between and not found:
            raise SpecError(f"net {net}: không có đường nối bằng track giữa {between[0]} và {between[1]} (net bị đứt?)")
        return result

    def delete(self, item):
        self.board.Delete(item)


# ----------------------------------------------------------------------------------------------------------------------------
def op_planes(ctx, cfg):
    """Zone GND phủ cả board trên các lớp đã chọn (giữ zone GND đã có), và zone plane nguồn theo vùng agent khai."""
    cfg = cfg if isinstance(cfg, dict) else {}
    layers = cfg.get("layers", ["F.Cu", "B.Cu"])
    solid = cfg.get("pad_connection", "solid") == "solid"
    made, kept = [], []
    for layer in layers:
        existing = [z for z in ctx.board.Zones() if z.GetNetname() == ctx.ground and z.IsOnLayer(ctx.layer(layer))]
        if existing:
            kept.append(layer)
            continue
        if not ctx.outline:
            raise SystemExit("board không có đường bao Edge.Cuts kín")
        ctx.add_zone(ctx.ground, layer, ctx.outline, f"{ctx.ground}_{layer[0]}", 0, solid)
        made.append(layer)
    regions = []
    for index, region in enumerate(cfg.get("regions", [])):
        name = region.get("name", f"PLANE_{re.sub(r'[^A-Za-z0-9]', '', region['net'])}_{index}")
        polygon = [tuple(p) for p in region["polygon"]]
        ctx.add_zone(region["net"], region["layer"], [polygon], name,
                     region.get("priority", 10), region.get("pad_connection", "solid") == "solid")
        layer_id = ctx.layer(region["layer"])
        anchors = sum(1 for pad in ctx.pad_list if pad.GetNetname() == region["net"] and pad.IsOnLayer(layer_id)
                      and geo.distance_to_rings(ctx.pt(pad.GetPosition()), [polygon]) == 0)
        anchors += sum(1 for item in ctx.board.GetTracks() if item.GetNetname() == region["net"]
                       and (item.GetClass() == "PCB_VIA" or item.GetLayer() == layer_id)
                       and geo.distance_to_rings(ctx.pt(item.GetPosition() if item.GetClass() == "PCB_VIA" else item.GetStart()), [polygon]) == 0)
        entry = {"name": name, "anchors": anchors}
        if not anchors:
            entry["note"] = "vùng chưa có pad, via hay track cùng net trên lớp này: KiCad sẽ bỏ thành đảo đồng — thêm via nối"
        regions.append(entry)
    ctx.report["planes"] = {"ground": ctx.ground, "created": made, "kept": kept, "regions": regions,
                            "pad_connection": "solid" if solid else "thermal"}


# ----------------------------------------------------------------------------------------------------------------------------
def op_power(ctx, cfg):
    """Route nguồn: (1) vẽ trace mồi từ đường tâm agent viết (cú pháp route_lang) nếu có, (2) với mỗi net mang dòng, dựng pour cùng net
    rộng w (IPC-2221) bám đúng các track của net đó, solid tại pad, priority cao hơn GND, (3) luật khe = w quanh pour (miễn zone GND và
    pad của linh kiện mà net chạm tới), (4) đưa track của net về bề rộng mồi."""
    seed = cfg.get("seed_width", 0.25)
    rise, copper = cfg.get("rise_c", 10.0), cfg.get("copper_um", 35.0)
    drawn = []
    for route in cfg.get("routes", []):
        tracks, vias = route_lang.expand(route["path"], ctx.pads, route.get("layer", "F.Cu"), seed, ctx.boxes)
        for track in tracks:
            ctx.add_polyline(track["points"], seed, route["net"], track["layer"])
        for point in vias:
            ctx.add_via(point, route["net"])
        drawn.append({"net": route["net"], "segments": sum(len(t["points"]) - 1 for t in tracks), "vias": len(vias)})
    ctx.refresh()
    nets = dict(cfg.get("nets", {}))
    for route in cfg.get("routes", []):
        if route.get("amps"):
            nets[route["net"]] = max(nets.get(route["net"], 0.0), route["amps"])
    # nhánh mang dòng nhỏ hơn trục (luật 1B): "branches": [{"net", "box": [x1, y1, x2, y2], "amps"}] — track nằm trọn trong hộp lấy dòng đó
    groups = []
    for net, amps in nets.items():
        tracks = ctx.net_tracks(net)
        rest = list(tracks)
        for index, branch in enumerate(b for b in cfg.get("branches", []) if b["net"] == net):
            x1, y1, x2, y2 = branch["box"]
            inside = [t for t in rest if all(x1 <= q[0] <= x2 and y1 <= q[1] <= y2 for q in (ctx.pt(t.GetStart()), ctx.pt(t.GetEnd())))]
            rest = [t for t in rest if t not in inside]
            if not inside:
                ctx.warnings.append(f"power.branches: box {branch['box']} của {net} không chứa trọn track nào (toạ độ nhầm?)")
            groups.append((net, branch["amps"], inside, f"b{index}"))
        groups.append((net, amps, rest, ""))
    result = []
    priority = 100
    for net, amps, tracks, suffix in sorted(groups, key=lambda item: -item[1]):
        w = geo.round_up(geo.ipc_width(amps, rise, copper))
        if not tracks:
            if not suffix:
                result.append({"net": net, "amps": amps, "w": w, "note": "net chưa có track: viết routes hoặc vẽ trace mồi trước"})
            continue
        for track in tracks:
            track.SetWidth(ctx.mm(seed))
        if w <= seed + 1e-9:
            result.append({"net": net + (f"[{suffix}]" if suffix else ""), "amps": amps, "w": seed, "pour": False})
            continue
        half = w / 2
        refs = set()
        by_layer, entries_by_layer = {}, {}
        joints = {}
        net_vias = [ctx.pt(v.GetPosition()) for v in ctx.board.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetname() == net]
        for track in tracks:
            for point in (ctx.pt(track.GetStart()), ctx.pt(track.GetEnd())):
                key = (round(point[0], 3), round(point[1], 3), track.GetLayer())
                joints[key] = joints.get(key, 0) + 1
        for track in tracks:
            a, b = ctx.pt(track.GetStart()), ctx.pt(track.GetEnd())
            if math.dist(a, b) < 1e-6:
                continue
            layer = track.GetLayerName()
            pieces = by_layer.setdefault(layer, [])
            entry_pieces = entries_by_layer.setdefault(layer, [])
            body = [a, b]
            for index, (point, other) in enumerate(((a, b), (b, a))):
                pad = next((p for p in ctx.pad_list if p.GetNetname() == net and p.IsOnLayer(track.GetLayer()) and p.HitTest(ctx.vec(point))), None)
                if pad is None:
                    continue
                refs.add(pad.GetParentFootprint().GetReference())
                box = ctx.pad_box(pad)
                ux, uy = geo.unit(point, other)
                across = (box[3] - box[1]) if abs(ux) >= abs(uy) else (box[2] - box[0])
                # lối vào pad: phần đoạn nằm trong pad và một đoạn sau mép pad, rộng không quá pad, chỉ giữ khe gốc (bước chân do footprint quyết định)
                inside = 0.0
                while inside < math.dist(point, other) and pad.HitTest(ctx.vec((point[0] + ux * inside, point[1] + uy * inside))):
                    inside += 0.02
                wanted = cfg.get("entries", {}).get(ctx.pad_name(pad))
                entry = min(wanted if wanted is not None else inside + half, math.dist(point, other))
                stub_end = (point[0] + ux * entry, point[1] + uy * entry)
                entry_pieces.append(geo.rectangle(point, stub_end, min(w, across) / 2))
                body[index] = stub_end
            if math.dist(body[0], body[1]) > 1e-6 and geo.unit(body[0], body[1]) == geo.unit(a, b):
                pieces.append(geo.rectangle(body[0], body[1], half))
                for point in body:
                    key = (round(point[0], 3), round(point[1], 3), track.GetLayer())
                    if joints.get(key, 0) >= 2 or any(math.dist(v, point) < 1e-3 for v in net_vias):
                        pieces.append(geo.octagon(point, half))
        for layer in sorted(set(by_layer) | set(entries_by_layer)):
            tag = f"{re.sub(r'[^A-Za-z0-9]', '', net)}{suffix}"
            if by_layer.get(layer):
                name = f"{POWER_PREFIX}{tag}_{layer[0]}"
                ctx.add_zone(net, layer, ctx.union(by_layer[layer]), name, priority, True)
                priority -= 1
                ctx.pours.append((name, net, w, sorted(refs), layer))
                exempt = " || ".join(f"B.memberOfFootprint('{ref}')" for ref in sorted(refs)) or "false"
                ctx.rules.append((f"KHE_W_{name}",
                                  f"A.Type == 'Zone' && A.Name == '{name}' && !(B.Type == 'Zone' && B.NetName == '{ctx.ground}') && !(B.Type == 'Pad' && ({exempt}))",
                                  w))
            if entries_by_layer.get(layer):
                ctx.add_zone(net, layer, ctx.union(entries_by_layer[layer]), f"{POWER_PREFIX}{tag}_ENTRY_{layer[0]}", priority, True)
                priority -= 1
        result.append({"net": net + (f"[{suffix}]" if suffix else ""), "amps": amps, "w": w, "pour": True, "layers": sorted(k for k, v in by_layer.items() if v),
                       "exempt_pads_of": sorted(refs)})
    # H19: đổi lớp nguồn đủ via — gom via của net thành cụm (cách nhau <= 2 mm), mỗi cụm phải chịu được dòng của net/nhánh đi qua
    via_warnings = []
    plating = cfg.get("via_plating_um", 25.0)
    for net, amps, tracks, suffix in groups:
        if not tracks or amps <= 0:
            continue
        layers = {t.GetLayer() for t in tracks}
        if len(layers) < 2:
            continue
        net_vias = [v for v in ctx.board.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetname() == net]
        ends = [p for t in tracks for p in (ctx.pt(t.GetStart()), ctx.pt(t.GetEnd()))]
        mine = [v for v in net_vias if any(math.dist(ctx.pt(v.GetPosition()), p) < 1e-3 for p in ends)]
        clusters = []
        for via in mine:
            point = ctx.pt(via.GetPosition())
            for cluster in clusters:
                if any(math.dist(point, ctx.pt(other.GetPosition())) <= 2.0 for other in cluster):
                    cluster.append(via)
                    break
            else:
                clusters.append([via])
        for cluster in clusters:
            capacity = sum(geo.via_amps(ctx.to_mm(v.GetDrill()), plating, rise) for v in cluster)
            if capacity < amps:
                each = geo.via_amps(ctx.to_mm(cluster[0].GetDrill()), plating, rise)
                at = ctx.pt(cluster[0].GetPosition())
                via_warnings.append(f"{net}{'[' + suffix + ']' if suffix else ''}: chỗ đổi lớp tại ({at[0]:.2f}, {at[1]:.2f}) có {len(cluster)} via "
                                    f"~{capacity:.1f} A < {amps:g} A: thiếu, cần >= {math.ceil(amps / each)} via khoan {ctx.to_mm(cluster[0].GetDrill()):g} mm (H19)")
    relocated = []
    if cfg.get("relocate_gnd_vias") and ctx.pours:
        radius = ctx.fab["via"][0] / 2
        pour_rings = [(ctx.rings(z.Outline()), w) for name, _, w, _, _ in ctx.pours for z in ctx.board.Zones() if z.GetZoneName() == name]
        for item in list(ctx.board.GetTracks()):
            if item.GetClass() != "PCB_VIA" or item.GetNetname() != ctx.ground:
                continue
            point = ctx.pt(item.GetPosition())
            if any(geo.distance_to_rings(point, rings) < w + radius - 1e-3 for rings, w in pour_rings):
                relocated.append([round(point[0], 3), round(point[1], 3)])
                ctx.delete(item)
    ctx.report["power"] = {"seed_width": seed, "routes_drawn": drawn, "nets": result, "gnd_vias_removed_from_w_gap": relocated,
                           "via_warnings": via_warnings,
                           "note": "w theo IPC-2221 (đồng ngoài, tăng nhiệt cho trước) là ước tính"}


# ----------------------------------------------------------------------------------------------------------------------------
def op_pairs(ctx, pairs):
    """Cặp vi sai từ MỘT đường tâm do agent chọn (danh sách điểm, mọi đoạn bội số 45°; góc 90° được vát). Tool sinh hai track song song
    khe không đổi, đuôi vào/ra pad thẳng theo trục pad, kiểm khe với mọi đồng khác net; có xung đột thì không ghi gì và báo chỗ."""
    out = []
    for spec in pairs:
        p_net, n_net = spec["p"], spec["n"]
        width, gap = spec.get("width", 0.25), spec.get("gap", 0.25)
        layer = spec.get("layer", "F.Cu")
        pitch = width + gap
        for net in (p_net, n_net):
            if net not in ctx.nets:
                raise SystemExit(f"cặp vi sai: không có net {net}")
        removed_items = []          # để hoàn lại nếu không ghi được cặp mới
        if spec.get("clear_box"):
            x1, y1, x2, y2 = spec["clear_box"]
            for item in list(ctx.board.GetTracks()):
                if item.GetNetname() in (p_net, n_net):
                    a = ctx.pt(item.GetStart())
                    b = ctx.pt(item.GetEnd()) if item.GetClass() == "PCB_TRACK" else a
                    if all(x1 <= q[0] <= x2 and y1 <= q[1] <= y2 for q in (a, b)):
                        if item.GetClass() == "PCB_VIA":
                            removed_items.append(("via", a, item.GetNetname(), (ctx.to_mm(item.GetWidth(ctx.pcbnew.F_Cu)), ctx.to_mm(item.GetDrill()))))
                        else:
                            removed_items.append(("track", (a, b), item.GetNetname(), (ctx.to_mm(item.GetWidth()), item.GetLayer())))
                        ctx.delete(item)
            ctx.refresh()
        removed = len(removed_items)

        def restore():
            for kind, where, net, extra in removed_items:
                if kind == "via":
                    ctx.add_via(where, net, extra)
                else:
                    ctx.add_track(where[0], where[1], extra[0], net, extra[1])
            ctx.refresh()

        try:
            centre = geo.chamfer_corners([tuple(p) for p in spec["path"]], spec.get("chamfer", 2 * pitch))
        except ValueError as error:
            restore()
            out.append({"pair": [p_net, n_net], "ok": False, "error": f"đường tâm: {error}", "restored": removed})
            continue
        try:
            plus, minus = route_lang.offset_pair(centre, pitch)
        except route_lang.RouteError as error:
            restore()
            out.append({"pair": [p_net, n_net], "ok": False, "error": str(error), "restored": removed})
            continue
        start_pads = [ctx.pad(spec["from"][0]), ctx.pad(spec["from"][1])]
        end_pads = [ctx.pad(spec["to"][0]), ctx.pad(spec["to"][1])]
        for pad, net, key in ((start_pads[0], p_net, "from[0]"), (start_pads[1], n_net, "from[1]"), (end_pads[0], p_net, "to[0]"), (end_pads[1], n_net, "to[1]")):
            if pad.GetNetname() != net:
                restore()
                raise SpecError(f"cặp {p_net}/{n_net}: {key} = {ctx.pad_name(pad)} thuộc net {pad.GetNetname() or '(không net)'}, không phải {net} "
                                f"(thứ tự from/to là [P, N])")
        off_layer = [ctx.pad_name(p) for p in start_pads + end_pads if not p.IsOnLayer(ctx.layer(layer))]
        if off_layer:
            restore()
            out.append({"pair": [p_net, n_net], "ok": False, "written": False, "restored": removed,
                        "problems": [f"pad {', '.join(off_layer)} không nằm trên lớp {layer}: đổi layer hoặc thêm via (chưa hỗ trợ via giữa cặp)"]})
            continue
        sp = [ctx.pt(p.GetPosition()) for p in start_pads]
        if math.dist(sp[0], plus[0]) + math.dist(sp[1], minus[0]) <= math.dist(sp[0], minus[0]) + math.dist(sp[1], plus[0]):
            sides = (plus, minus)
        else:
            sides = (minus, plus)
        tracks, tail_bounds, tail_widths = {}, {}, {}

        def neck(pad):
            box = ctx.pad_box(pad)
            return round(min(width, spec.get("tail_width", width), min(box[2] - box[0], box[3] - box[1])), 4)

        for net, side, first, last in ((p_net, sides[0], start_pads[0], end_pads[0]), (n_net, sides[1], start_pads[1], end_pads[1])):
            head_width, tail_width = neck(first), neck(last)
            head = [q for i, q in enumerate(tail_points(ctx, first, side[0], True, head_width))]
            tail = tail_points(ctx, last, side[-1], False, tail_width)
            head = [q for i, q in enumerate(head) if i == 0 or math.dist(q, head[i - 1]) > 1e-6]
            tail = [q for i, q in enumerate(tail) if i == 0 or math.dist(q, tail[i - 1]) > 1e-6]
            body = [q for i, q in enumerate(side) if i == 0 or math.dist(q, side[i - 1]) > 1e-6]
            points = head[:-1] + body + tail[1:]
            tracks[net] = points
            # đoạn [0, len(head)-1) là đuôi đầu, [len(head)-1, len(head)-1+len(body)-1) là thân, còn lại là đuôi cuối
            tail_bounds[net] = (len(head) - 1, len(head) - 1 + len(body) - 1)
            tail_widths[net] = (head_width, tail_width)
        problems = []
        for net, points in tracks.items():
            body_start, body_end = tail_bounds[net]
            for index, (a, b) in enumerate(zip(points, points[1:])):
                if not geo.is_45(a, b):
                    problems.append(f"{net}: đoạn {a}->{b} không theo bội số 45°")
                seg_width = width if body_start <= index < body_end else tail_widths[net][0 if index < body_start else 1]
                hits = ctx.segment_conflicts(a, b, seg_width, net, layer)
                if hits:
                    problems.append({"net": net, "segment": [a, b], "hits": hits[:4]})
        # hai track của cặp không được cắt nhau / chạm nhau
        def seg_widths(net):
            body_start, body_end = tail_bounds[net]
            pts = tracks[net]
            return [(pts[i], pts[i + 1], width if body_start <= i < body_end else tail_widths[net][0 if i < body_start else 1]) for i in range(len(pts) - 1)]

        for a, b, wa in seg_widths(p_net):
            for c, d, wc in seg_widths(n_net):
                gap_now = min(geo.point_segment(a, c, d), geo.point_segment(b, c, d), geo.point_segment(c, a, b), geo.point_segment(d, a, b))
                edge_gap = gap_now - (wa + wc) / 2
                if edge_gap < min(gap, ctx.fab["clearance"]) - 1e-3:
                    problems.append({"net": "pair", "segment": [a, b], "hits": [f"hai track của cặp cách {edge_gap:.3f} mm"]})
                    break
        entry = {"pair": [p_net, n_net], "layer": layer, "width": width, "gap": gap, "removed": removed,
                 "tail_width": {p_net: list(tail_widths[p_net]), n_net: list(tail_widths[n_net])},
                 "coupled_mm": round(geo.length(sides[0]), 3),
                 "length_mm": {p_net: round(geo.length(tracks[p_net]), 3), n_net: round(geo.length(tracks[n_net]), 3)}}
        entry["skew_mm"] = round(abs(entry["length_mm"][p_net] - entry["length_mm"][n_net]), 3)
        if problems:
            restore()
            entry.update({"ok": False, "written": False, "problems": problems[:8], "restored": removed})
        else:
            for net, points in tracks.items():
                body_start, body_end = tail_bounds[net]
                for index, (a, b) in enumerate(zip(points, points[1:])):
                    if math.dist(a, b) > 1e-6:
                        ctx.add_track(a, b, width if body_start <= index < body_end else tail_widths[net][0 if index < body_start else 1], net, layer)
            entry.update({"ok": True, "written": True})
        out.append(entry)
    ctx.report["pairs"] = out


def tail_points(ctx, pad, point, leaving, width=0.25):
    """Đuôi nối pad với đầu/cuối đoạn ghép cặp: thẳng – chéo 45° – thẳng, đoạn chéo nằm giữa khoảng trống ngoài mép pad
    (ra/vào pad vuông góc, đúng trục). Không đủ chỗ thì đoạn chéo chia đều hai bên."""
    centre = ctx.pt(pad.GetPosition())
    box = ctx.pad_box(pad)
    try:
        if leaving:
            path = [centre] + route_lang.dogleg(centre, point, width, box, None)
        else:
            path = [point] + route_lang.dogleg(point, centre, width, None, box)
        return [(round(x, 4), round(y, 4)) for x, y in path]
    except route_lang.RouteError:
        axis = 0 if (box[2] - box[0]) >= (box[3] - box[1]) else 1
        path = geo.dogleg(centre, point, first_axis=axis)
        return path if leaving else list(reversed(path))


# ----------------------------------------------------------------------------------------------------------------------------
def op_match(ctx, groups):
    failed = {net for pair in ctx.report.get("pairs", []) if not pair.get("ok") for net in pair["pair"]}
    skipped = [g for g in groups if failed & set(g["nets"])]
    groups = [g for g in groups if not (failed & set(g["nets"]))]
    ctx.report["match_skipped"] = [{"nets": g["nets"], "reason": "cặp vi sai của nhóm chưa ghi được"} for g in skipped]
    return _op_match(ctx, groups)


def _op_match(ctx, groups):
    """Bằng chiều dài trong từng nhóm net: net ngắn hơn đích (mặc định: net dài nhất nhóm) quá dung sai được chèn bướu meander vát 45°
    trên đoạn thẳng dài nhất còn chỗ; mỗi phương án được kiểm khe trước khi thay. Chiều dài = tổng chiều dài track của net (net hai đầu)."""
    out = []
    for group in groups:
        nets = group["nets"]
        tolerance = group.get("tolerance", 0.1)
        between = dict(group.get("between", {}))
        for pair in ctx.spec.get("pairs", []):                 # nhóm trùng một cặp vi sai đã khai: đo từ from tới to của cặp đó
            if set(nets) == {pair["p"], pair["n"]}:
                between.setdefault(pair["p"], [pair["from"][0], pair["to"][0]])
                between.setdefault(pair["n"], [pair["from"][1], pair["to"][1]])

        def measure(net):
            if group.get("length") == "total":
                return ctx.net_length(net), ctx.net_tracks(net), None
            return ctx.path_length(net, between.get(net))

        measured = {net: measure(net) for net in nets}
        lengths = {net: measured[net][0] for net in nets}
        endpoints = {net: measured[net][2] for net in nets}
        target = group.get("target")
        target = max(lengths.values()) if target in (None, "max") else float(target)
        done = {}
        journal = []                     # (bản sao đoạn gốc, các track mới) để hoàn lại nếu nhóm không đạt
        for net in nets:
            remaining = target - lengths[net]
            if remaining <= tolerance:
                done[net] = "đủ"
                continue
            pieces = []
            tried = set()
            while remaining > tolerance:
                on_path = {t.m_Uuid.AsString() for t in measure(net)[1]}
                candidates = [t for t in sorted(ctx.net_tracks(net), key=lambda t: -t.GetLength())
                              if t.m_Uuid.AsString() not in tried and t.m_Uuid.AsString() in on_path]
                if not candidates:
                    break
                placed = False
                for track in candidates:
                    tried.add(track.m_Uuid.AsString())
                    a, b = ctx.pt(track.GetStart()), ctx.pt(track.GetEnd())
                    width = ctx.to_mm(track.GetWidth())
                    pitch = group.get("pitch", max(3 * width, width + 2 * ctx.fab["clearance"] + 0.1))
                    amplitude_max = group.get("amplitude", 4 * width)
                    margin = pitch
                    for point in (a, b):
                        if any(p.HitTest(ctx.vec(point)) for p in ctx.pad_list):
                            margin = max(margin, group.get("pad_margin", 1.0))
                    usable = math.dist(a, b) - 2 * margin
                    n_max = int((usable + pitch) // (2 * pitch))
                    if n_max < 1:
                        continue
                    for scale in (1.0, 0.75, 0.5, 0.35):
                        amplitude = amplitude_max * scale
                        cut = min(pitch / 4, amplitude / 2)
                        capacity = n_max * (2 * amplitude - 4 * cut * (2 - math.sqrt(2)))
                        part = min(remaining, capacity)
                        if part <= 1e-3:
                            continue
                        total_len = math.dist(a, b)
                        starts = [None] + [margin + k * pitch / 2 for k in range(int(max(0.0, total_len - 2 * margin) / (pitch / 2)) + 1)]
                        attempts = [(side, start) for start in starts for side in (1, -1)]
                        for side, start in attempts:
                            built = geo.meander(a, b, part, amplitude, pitch, side, margin=margin, start_at=start)
                            if built is None:
                                continue
                            points, used = built
                            if all(not ctx.segment_conflicts(p, q, width, net, track.GetLayer(), skip=[track]) for p, q in zip(points, points[1:])):
                                layer = track.GetLayer()
                                ctx.delete(track)
                                added_tracks = ctx.add_polyline(points, width, net, layer)
                                journal.append(((a, b, width, net, layer), added_tracks))
                                for new_track in added_tracks:
                                    tried.add(new_track.m_Uuid.AsString())
                                pieces.append({"at": [a, b], "added_mm": round(part, 3), "amplitude_mm": round(used, 3)})
                                remaining -= part
                                placed = True
                                break
                        if placed:
                            break
                    if placed:
                        break
                if not placed:
                    break
            done[net] = {"pieces": pieces}
            if remaining > tolerance:
                done[net]["missing_mm"] = round(remaining, 3)
                done[net]["reason"] = "hết đoạn thẳng đủ dài và đủ chỗ hai bên: nới amplitude/pitch trong spec, hoặc dời tuyến cho có chỗ"
        after = {net: round(measure(net)[0], 3) for net in nets}
        spread = max(after.values()) - min(after.values())
        reverted = False
        if spread > tolerance + 1e-6 and journal and not group.get("partial", False):
            for (a, b, width, net, layer), added_tracks in reversed(journal):
                for item in added_tracks:
                    ctx.delete(item)
                ctx.add_track(a, b, width, net, layer)
            reverted = True
            after = {net: round(measure(net)[0], 3) for net in nets}
            spread = max(after.values()) - min(after.values())
        out.append({"nets": nets, "length": group.get("length", "path"), "between": {k: list(v) if v else None for k, v in endpoints.items()},
                    "target_mm": round(target, 3), "before_mm": {k: round(v, 3) for k, v in lengths.items()},
                    "after_mm": after, "spread_mm": round(spread, 3), "ok": spread <= tolerance + 1e-6, "actions": done,
                    **({"reverted": "nhóm không đạt nên đã hoàn lại; partial: true để giữ phần đã bù"} if reverted else {})})
    ctx.report["match"] = out


# ----------------------------------------------------------------------------------------------------------------------------
def op_stitch(ctx, cfg):
    """Đổ via GND: (1) 1–2 via cạnh mỗi pad GND dán chưa có via, (2) hàng via bọc dọc pour nguồn và dọc cặp vi sai, (3) lưới đều.
    Via chỉ đặt ở chỗ cả hai lớp đều là zone GND, ngoài courtyard, cách mép mọi pad >= via_pad_edge, cách đồng khác net >= khe."""
    cfg = cfg if isinstance(cfg, dict) else {}
    pcbnew = ctx.pcbnew
    grid = cfg.get("grid", 2.4)
    spacing = cfg.get("spacing", 1.6)
    radius = ctx.fab["via"][0] / 2
    pad_edge = ctx.fab["via_pad_edge"]
    clearance = ctx.fab["clearance"]
    gnd_rings = {}
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        gnd_rings[layer] = [ring for z in ctx.board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == ctx.ground and z.IsOnLayer(layer)
                            for ring in ctx.rings(z.Outline())]
    if not all(gnd_rings.values()):
        ctx.report["stitch"] = {"skipped": "cần zone GND ở cả F.Cu và B.Cu (chạy planes trước)"}
        return
    courtyards = []                  # (ref, vòng) — via cạnh pad được nằm trong courtyard của chính linh kiện có pad đó
    for footprint in ctx.board.GetFootprints():
        for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            yard = footprint.GetCourtyard(layer)
            if yard.OutlineCount():
                courtyards.append((footprint.GetReference(), ctx.rings(yard)))
    other_zones = [(ctx.rings(z.Outline()), ctx.zone_gap(z)) for z in ctx.board.Zones() if not z.GetIsRuleArea() and z.GetNetname() != ctx.ground]
    via_keepouts = [rings for no_vias, _, _, rings in ctx.keepouts if no_vias]
    vias = [ctx.pt(item.GetPosition()) for item in ctx.board.GetTracks() if item.GetClass() == "PCB_VIA"]          # mọi via: giữ khoảng cách
    gnd_vias = [ctx.pt(item.GetPosition()) for item in ctx.board.GetTracks()
                if item.GetClass() == "PCB_VIA" and item.GetNetname() == ctx.ground]                                  # via GND: tính "pad đã có via"

    others = [item for item in ctx.board.GetTracks() if item.GetNetname() != ctx.ground]
    x_min, y_min, x_max, y_max = ctx.extent
    added = {"manual": 0, "pad": 0, "fence": 0, "grid": 0}

    def blocked_by(point, min_spacing, own_ref=None, any_courtyard=False):
        """None nếu đặt được via GND tại point, nếu không thì lý do (cho via agent tự chỉ)."""
        edge = ctx.fab["edge"] + radius
        if not ctx.outline or geo.distance_to_rings(point, ctx.outline) != 0 or min(geo.depth_in_ring(point, r) for r in ctx.outline) < edge:
            return "ngoài board hoặc sát mép"
        if not any_courtyard:
            for ref, yard in courtyards:
                if ref != own_ref and geo.distance_to_rings(point, yard) == 0:
                    return f"trong courtyard {ref}"
        if any(geo.distance_to_rings(point, rings) < radius for rings in via_keepouts):
            return "trong vùng cấm via"
        for layer, rings in gnd_rings.items():
            if not any(geo.distance_to_rings(point, [ring]) == 0 and geo.depth_in_ring(point, ring) >= radius + clearance for ring in rings):
                return "không nằm trong zone GND ở cả hai lớp"
        for v in vias:
            if math.dist(point, v) < min_spacing:
                return f"cách via ({v[0]:.2f}, {v[1]:.2f}) {math.dist(point, v):.2f} < {min_spacing} mm"
        circle = pcbnew.SHAPE_CIRCLE(ctx.vec(point), ctx.mm(radius))
        for pad in ctx.pad_list:
            layer = pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
            if pad.GetEffectiveShape(layer).Collide(circle, ctx.mm(pad_edge)):
                return f"mép via cách pad {ctx.pad_name(pad)} < {pad_edge} mm"
        for item in others:
            if item.GetEffectiveShape(ctx.item_layer(item)).Collide(circle, ctx.mm(clearance)):
                return f"chạm khe của {item.GetClass()[4:].lower()} {item.GetNetname()}"
        for rings, gap in other_zones:
            if geo.distance_to_rings(point, rings) < gap + radius:
                return f"trong khe {gap} mm của một zone khác net"
        return None

    def free(point, min_spacing, own_ref=None, any_courtyard=False):
        return blocked_by(point, min_spacing, own_ref, any_courtyard) is None

    def place(point, kind):
        ctx.add_via(point, ctx.ground)
        vias.append(point)
        gnd_vias.append(point)
        added[kind] += 1

    # (0) via agent tự chỉ chỗ: kiểm như mọi via khác, từ chối thì nói lý do
    manual = {"placed": [], "rejected": []}
    for spot in cfg.get("manual", []):
        point = (float(spot[0]), float(spot[1]))
        reason = blocked_by(point, cfg.get("pad_spacing", 1.0), any_courtyard=True)
        if reason is None:
            place(point, "manual")
            manual["placed"].append(list(point))
        else:
            manual["rejected"].append({"at": list(point), "reason": reason})

    # (1) via cạnh pad GND
    pad_vias = cfg.get("pad_vias", 1)
    big_pad_vias = cfg.get("big_pad_vias", 2)
    big_area = cfg.get("big_pad_mm2", 4.0)
    reach = cfg.get("pad_reach", 1.0)
    unserved = []
    in_courtyard = []
    if pad_vias:
        for pad in ctx.pad_list:
            if pad.GetNetname() != ctx.ground or pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                continue
            box = ctx.pad_box(pad)
            area = (box[2] - box[0]) * (box[3] - box[1])
            want = big_pad_vias if area >= big_area else pad_vias

            def gap_to_box(point):
                dx = max(box[0] - point[0], 0, point[0] - box[2])
                dy = max(box[1] - point[1], 0, point[1] - box[3])
                return math.hypot(dx, dy) - radius

            have = sum(1 for v in gnd_vias if gap_to_box(v) <= reach)
            def tht_gap(other):              # mép chân xuyên lỗ GND tới mép pad (chân xuyên lỗ nối hai lớp như một via)
                obox = ctx.pad_box(other)
                return gap_to_box(ctx.pt(other.GetPosition())) + radius - min(obox[2] - obox[0], obox[3] - obox[1]) / 2

            have += sum(1 for other in ctx.pad_list if other is not pad and other.GetNetname() == ctx.ground
                        and other.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and tht_gap(other) <= reach)
            owner = pad.GetParentFootprint().GetReference()
            for any_courtyard in (False, True):                 # lượt hai: chỉ khi pad chưa có via nào, cho vào courtyard linh kiện khác
                if have >= (want if not any_courtyard else 1):
                    break
                ring = 0
                while have < want and pad_edge + 0.02 + ring * 0.15 <= reach + 1e-9:
                    distance = pad_edge + radius + 0.02 + ring * 0.15
                    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
                    hx, hy = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
                    for k in range(32):
                        if have >= want:
                            break
                        angle = k * math.pi / 16
                        ux, uy = math.cos(angle), math.sin(angle)
                        scale = min(hx / abs(ux) if abs(ux) > 1e-9 else 1e9, hy / abs(uy) if abs(uy) > 1e-9 else 1e9)
                        point = (cx + ux * scale + ux * distance, cy + uy * scale + uy * distance)
                        if gap_to_box(point) <= reach and free(point, cfg.get("pad_spacing", 1.0), owner, any_courtyard):
                            place(point, "pad")
                            have += 1
                            if any_courtyard:
                                in_courtyard.append(ctx.pad_name(pad))
                    ring += 1
            if have == 0:
                unserved.append(ctx.pad_name(pad))

    # (2) hàng via bọc: dọc pour nguồn (cách w) và dọc track của net được khai (cặp vi sai, nguồn không pour)
    fence_pitch = cfg.get("fence_pitch", grid)
    if cfg.get("fence", True):
        for name, net, w, _, layer in ctx.pours:
            zone = next(z for z in ctx.board.Zones() if z.GetZoneName() == name)
            ring_set = pcbnew.SHAPE_POLY_SET(zone.Outline())
            ring_set.Inflate(ctx.mm(w + radius + 0.03), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, ctx.mm(0.005))
            for ring in ctx.rings(ring_set):
                walk_ring(ring + ring[:1], fence_pitch, lambda p: free(p, spacing) and place(p, "fence"))
        fence_nets = list(cfg.get("fence_nets", []))
        for spec in ctx.spec.get("pairs", []):
            fence_nets += [spec["p"], spec["n"]]
        fence_gap = cfg.get("fence_gap")
        for net in dict.fromkeys(fence_nets):
            for track in ctx.net_tracks(net):
                a, b = ctx.pt(track.GetStart()), ctx.pt(track.GetEnd())
                if math.dist(a, b) < fence_pitch / 2:
                    continue
                width = ctx.to_mm(track.GetWidth())
                offset = width / 2 + (fence_gap if fence_gap is not None else max(width, clearance)) + radius
                ux, uy = geo.unit(a, b)
                for side in (1, -1):
                    nx, ny = -uy * side * offset, ux * side * offset
                    walk_ring([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)], fence_pitch, lambda p: free(p, spacing) and place(p, "fence"))

    # (3) lưới đều
    if cfg.get("grid_enabled", True):
        y = y_min + grid / 2
        while y < y_max:
            x = x_min + grid / 2
            while x < x_max:
                for dx, dy in [(i, j) for i in (0, 0.3, -0.3, 0.6, -0.6) for j in (0, 0.3, -0.3, 0.6, -0.6)]:
                    point = (round(x + dx, 3), round(y + dy, 3))
                    if free(point, spacing):
                        place(point, "grid")
                        break
                x += grid
            y += grid
    ctx.report["stitch"] = {"added": added, "grid_mm": grid, "spacing_mm": spacing, "gnd_pads_without_via": unserved, "manual": manual,
                            "pad_vias_in_other_courtyard": in_courtyard}


def walk_ring(points, step, visit):
    walked = 0.0
    for a, b in zip(points, points[1:]):
        size = math.dist(a, b)
        t = walked
        while t < size:
            visit((round(a[0] + (b[0] - a[0]) * t / size, 3), round(a[1] + (b[1] - a[1]) * t / size, 3)))
            t += step
        walked = t - size


# ----------------------------------------------------------------------------------------------------------------------------
def write_rules(ctx, out):
    """Khối luật pcbops trong .kicad_dru cạnh board: thay khối cũ, giữ nguyên phần người dùng viết."""
    path = os.path.splitext(out)[0] + ".kicad_dru"
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else "(version 1)\n"
    text = re.sub(re.escape(DRU_BEGIN) + r".*?" + re.escape(DRU_END) + r"\n?", "", text, flags=re.S)
    if ctx.rules:
        block = [DRU_BEGIN]
        for name, condition, gap in ctx.rules:
            block += [f'(rule "{name}"', f'  (condition "{condition}")', f"  (constraint clearance (min {gap:g}mm)))"]
        block.append(DRU_END)
        text = text.rstrip("\n") + "\n" + "\n".join(block) + "\n"
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def copy_project(source, out):
    if os.path.abspath(source) == os.path.abspath(out):
        return
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    for ext in (".kicad_pro", ".kicad_dru"):
        src = os.path.splitext(source)[0] + ext
        if os.path.exists(src):
            shutil.copyfile(src, os.path.splitext(out)[0] + ext)


def footprint_gap_rules(ctx):
    """Footprint bước nhỏ (LGA, QFN): hai pad khác net của CHÍNH nó đứng sát nhau hơn fab.clearance thì thêm luật riêng cho cặp pad
    cùng footprint, bằng khe nhỏ nhất của land pattern (không thấp hơn fab.pad_gap, khả năng pad-pad của xưởng). Track, via, zone
    và pad của linh kiện khác vẫn giữ fab.clearance. Khe đo trên hộp bao pad (với pad bo góc thì nhỏ hơn hoặc bằng khe thật)."""
    pcbnew = ctx.pcbnew
    clearance, floor = ctx.fab["clearance"], ctx.fab["pad_gap"]
    rules, too_close = [], []
    for footprint in ctx.board.GetFootprints():
        boxes = []
        for pad in footprint.Pads():
            if not pad.IsOnCopperLayer():
                continue
            box = pad.GetBoundingBox()
            boxes.append((pad.GetNetCode(), pad.GetNumber(), [pcbnew.ToMM(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())]))
        smallest = None
        for index, (net_a, number_a, a) in enumerate(boxes):
            for net_b, number_b, b in boxes[index + 1:]:
                if (net_a == net_b and net_a != 0) or (number_a and number_a == number_b):
                    continue
                gap = math.hypot(max(b[0] - a[2], a[0] - b[2], 0.0), max(b[1] - a[3], a[1] - b[3], 0.0))
                smallest = gap if smallest is None else min(smallest, gap)
        if smallest is None or smallest >= clearance - 1e-6:
            continue
        reference = footprint.GetReference()
        if smallest < floor - 1e-6:
            too_close.append(f"{reference}: hai pad khác net cách nhau {smallest:.3f} mm < fab.pad_gap {floor} mm")
            continue
        value = math.floor(smallest / 0.005 + 1e-6) * 0.005
        rules.append((f"PAD_GAP_{reference}",
                      f"A.Type == 'Pad' && B.Type == 'Pad' && A.memberOfFootprint('{reference}') && B.memberOfFootprint('{reference}')", value))
    return rules, too_close


def save_and_fill(ctx, out):
    pcbnew = ctx.pcbnew
    copy_project(ctx.source, out)
    pcbnew.SaveBoard(out, ctx.board, True)
    gap_rules, too_close = footprint_gap_rules(ctx)
    known = {name for name, _, _ in ctx.rules}
    ctx.rules += [rule for rule in gap_rules if rule[0] not in known]
    ctx.warnings += [f"footprint dưới khả năng xưởng: {item}" for item in too_close]
    write_rules(ctx, out)
    board = pcbnew.LoadBoard(out)                    # nạp lại để zone filler đọc luật mới
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out, board, True)
    return board


# ----------------------------------------------------------------------------------------------------------------------------
def op_check(pcb, spec, pours=None, board=None):
    """Báo cáo ngắn: DRC của KiCad (gom theo loại), bề rộng track, chạc 90°, pour bị thắt kèm vật cản, chiều dài và trở kháng
    ước tính của cặp vi sai, chiều dài các nhóm match, số via GND."""
    import pcbnew
    board = board or pcbnew.LoadBoard(pcb)
    ground = spec.get("ground", "GND")
    if pours is None:
        dru_path = os.path.splitext(pcb)[0] + ".kicad_dru"
        dru = open(dru_path, encoding="utf-8").read() if os.path.exists(dru_path) else ""
        pours = []
        for zone in board.Zones():
            name = zone.GetZoneName()
            if name.startswith(POWER_PREFIX) and "_ENTRY_" not in name:
                rule = re.search(r'\(rule "KHE_W_' + re.escape(name) + r'".*?memberOfFootprint.*?\(min ([\d.]+)mm\)', dru, re.S)
                refs = re.findall(r"memberOfFootprint\('([^']+)'\)", rule.group(0)) if rule else []
                pours.append((name, zone.GetNetname(), float(rule.group(1)) if rule else ctx_default_w(), refs, zone.GetLayerName()))
    drc = checks.run_drc(pcb, os.path.splitext(pcb)[0] + ".drc.json")
    pair_nets = {name for p in spec.get("pairs", []) for name in (p["p"], p["n"])}
    widths = sorted({round(pcbnew.ToMM(t.GetWidth()), 4) for t in board.GetTracks()
                     if t.GetClass() == "PCB_TRACK" and t.GetNetname() not in pair_nets})
    lengths = {}
    groups = spec.get("match", []) + [{"nets": [p["p"], p["n"]]} for p in spec.get("pairs", [])]
    if groups:
        measurer = Ctx(pcb, spec)
        for group in groups:
            for net in group["nets"]:
                lengths[net] = round(measurer.path_length(net, group.get("between", {}).get(net))[0], 3)
    impedance = {}
    stackup = spec.get("stackup")
    if stackup:
        for pair in spec.get("pairs", []):
            impedance["/".join((pair["p"], pair["n"]))] = checks.pair_impedance(pair, stackup, [lengths.get(pair["p"], 0), lengths.get(pair["n"], 0)])
    gnd_vias = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == ground)
    return {"drc": drc, "track_widths_mm": widths, "tees_90": checks.tees(board)[:10],
            "pours_pinched": checks.pinched_pours(board, pours, ground),
            "net_lengths_mm": lengths, "impedance": impedance, "gnd_vias": gnd_vias}


def ctx_default_w():
    return DEFAULT_FAB["clearance"]


def problems_count(result):
    """Số việc còn lại cho agent (quyết định mã thoát 2)."""
    count = 0
    check = result.get("check") or {}
    if check:
        count += check["drc"]["errors"] + check["drc"]["unconnected"] + len(check["tees_90"]) + len(check["pours_pinched"])
        count += sum(1 for item in check.get("impedance", {}).values() if item.get("warning"))
    count += sum(1 for pair in result.get("pairs", []) if not pair.get("ok"))
    count += sum(1 for group in result.get("match", []) if not group.get("ok"))
    count += len(result.get("match_skipped", []))
    count += len(result.get("warnings", []))
    count += len((result.get("power") or {}).get("via_warnings", []))
    count += sum(1 for region in (result.get("planes") or {}).get("regions", []) if isinstance(region, dict) and region.get("note"))
    count += sum(1 for net in (result.get("power") or {}).get("nets", []) if net.get("note"))
    count += len((result.get("stitch") or {}).get("gnd_pads_without_via", []))
    count += 1 if (result.get("stitch") or {}).get("skipped") else 0
    count += len(((result.get("stitch") or {}).get("manual") or {}).get("rejected", []))
    count += sum(len(item.get("problems", [])) for item in result.get("smps", []))
    return count



# ----------------------------------------------------------------------------------------------------------------------------
SCHEMA = {
    "_top": {"pcb", "out", "overwrite", "ground", "fab", "stackup", "planes", "power", "pairs", "match", "stitch", "check", "smps"},
    "fab": {"clearance", "via", "via_pad_edge", "edge", "min_thickness", "pad_gap"},
    "stackup": {"height", "er", "copper_um"},
    "planes": {"layers", "pad_connection", "regions"},
    "planes.regions": {"net", "layer", "polygon", "priority", "name", "pad_connection"},
    "power": {"seed_width", "rise_c", "copper_um", "nets", "branches", "entries", "routes", "relocate_gnd_vias", "via_plating_um"},
    "power.branches": {"net", "box", "amps"},
    "power.routes": {"net", "amps", "layer", "path"},
    "pairs": {"p", "n", "from", "to", "path", "width", "gap", "layer", "chamfer", "tail_width", "clear_box", "zdiff", "rise_ns"},
    "match": {"nets", "tolerance", "target", "between", "amplitude", "pitch", "partial", "length", "pad_margin"},
    "stitch": {"grid", "spacing", "pad_vias", "big_pad_vias", "big_pad_mm2", "pad_reach", "pad_spacing", "fence", "fence_nets",
               "fence_pitch", "fence_gap", "grid_enabled", "manual"},
}


def validate_spec(spec, ctx):
    """Kiểm spec trước khi động vào board. Lỗi chắc chắn (giá trị ngoài miền, net bắt buộc không có) -> SpecError (mã 1);
    khoá lạ, net/pad tham chiếu không có -> cảnh báo (mã 2). Khoá bắt đầu bằng "_" là ghi chú, bỏ qua."""
    warn = ctx.warnings.append

    def unknown(where, data, allowed):
        if isinstance(data, dict):
            for key in data:
                if not key.startswith("_") and key not in allowed:
                    warn(f"khoá lạ '{key}' trong {where} (bị bỏ qua; gõ nhầm?) — khoá hợp lệ: {', '.join(sorted(allowed))}")

    def positive(where, value, allow_zero=False):
        if value is None:
            return
        if not isinstance(value, (int, float)) or value < 0 or (value == 0 and not allow_zero):
            raise SpecError(f"{where} = {value!r}: phải là số {'>= 0' if allow_zero else '> 0'}")

    unknown("spec", spec, SCHEMA["_top"])
    for section in ("fab", "stackup", "planes", "power", "stitch"):
        if isinstance(spec.get(section), dict):
            unknown(section, spec[section], SCHEMA[section])
    fab = spec.get("fab", {})
    for key in ("clearance", "via_pad_edge", "min_thickness"):
        positive(f"fab.{key}", fab.get(key))
    positive("fab.edge", fab.get("edge"), allow_zero=True)
    if "via" in fab and not (isinstance(fab["via"], list) and len(fab["via"]) == 2 and fab["via"][0] > fab["via"][1] > 0):
        raise SpecError(f"fab.via = {fab['via']!r}: phải là [đường kính, lỗ khoan] với đường kính > lỗ khoan > 0")
    if spec.get("stackup"):
        positive("stackup.height", spec["stackup"].get("height"))
        positive("stackup.er", spec["stackup"].get("er"))
    needs_ground = any(spec.get(key) not in (None, False) for key in ("planes", "stitch"))
    if needs_ground and ctx.ground not in ctx.nets:
        raise SpecError(f"không có net GND tên '{ctx.ground}' trên board (khoá ground); các net có: "
                        + ", ".join(sorted(str(n) for n in ctx.nets.keys() if str(n))[:20]))
    planes = spec.get("planes") or {}
    if isinstance(planes, dict):
        for index, region in enumerate(planes.get("regions", [])):
            unknown(f"planes.regions[{index}]", region, SCHEMA["planes.regions"])
            if region.get("net") not in ctx.nets:
                raise SpecError(f"planes.regions[{index}]: không có net {region.get('net')}")
    power = spec.get("power") or {}
    if isinstance(power, dict):
        positive("power.seed_width", power.get("seed_width"))
        for net, amps in (power.get("nets") or {}).items():
            positive(f"power.nets.{net}", amps)
        for index, branch in enumerate(power.get("branches", [])):
            unknown(f"power.branches[{index}]", branch, SCHEMA["power.branches"])
            positive(f"power.branches[{index}].amps", branch.get("amps"))
            box = branch.get("box", [])
            if len(box) != 4 or box[0] >= box[2] or box[1] >= box[3]:
                raise SpecError(f"power.branches[{index}].box = {box!r}: phải là [x1, y1, x2, y2] với x1 < x2, y1 < y2")
        for index, route in enumerate(power.get("routes", [])):
            unknown(f"power.routes[{index}]", route, SCHEMA["power.routes"])
            positive(f"power.routes[{index}].amps", route.get("amps"), allow_zero=True)
            if route.get("net") not in ctx.nets:
                raise SpecError(f"power.routes[{index}]: không có net {route.get('net')}")
        for pad_name in (power.get("entries") or {}):
            if pad_name not in ctx.pad_objs:
                warn(f"power.entries: không có pad {pad_name} (bị bỏ qua)")
    for index, pair in enumerate(spec.get("pairs") or []):
        unknown(f"pairs[{index}]", pair, SCHEMA["pairs"])
        for key in ("width", "gap", "chamfer", "tail_width", "zdiff", "rise_ns"):
            positive(f"pairs[{index}].{key}", pair.get(key))
        for key in ("p", "n"):
            if pair.get(key) not in ctx.nets:
                raise SpecError(f"pairs[{index}].{key}: không có net {pair.get(key)}")
        if pair.get("zdiff") and not spec.get("stackup"):
            warn(f"pairs[{index}] có zdiff = {pair['zdiff']} nhưng spec không có stackup: trở kháng KHÔNG được kiểm")
    for index, group in enumerate(spec.get("match") or []):
        unknown(f"match[{index}]", group, SCHEMA["match"])
        positive(f"match[{index}].tolerance", group.get("tolerance"), allow_zero=True)
        for key in ("pitch", "amplitude", "pad_margin"):
            positive(f"match[{index}].{key}", group.get(key))
        if len(group.get("nets", [])) < 2:
            raise SpecError(f"match[{index}].nets: cần ít nhất hai net")
        for net in group["nets"]:
            if net not in ctx.nets:
                raise SpecError(f"match[{index}]: không có net {net}")
        if group.get("length", "path") not in ("path", "total"):
            raise SpecError(f"match[{index}].length = {group['length']!r}: chỉ nhận 'path' hoặc 'total'")
    stitch = spec.get("stitch") or {}
    if isinstance(stitch, dict):
        for key in ("grid", "fence_pitch", "big_pad_mm2"):
            positive(f"stitch.{key}", stitch.get(key))
        for key in ("spacing", "pad_reach", "pad_spacing", "pad_vias", "big_pad_vias", "fence_gap"):
            positive(f"stitch.{key}", stitch.get(key), allow_zero=True)
        for net in stitch.get("fence_nets", []):
            if net not in ctx.nets:
                warn(f"stitch.fence_nets: không có net {net} (bị bỏ qua)")

# ----------------------------------------------------------------------------------------------------------------------------
STEPS = (("planes", op_planes), ("power", op_power), ("pairs", op_pairs), ("match", op_match), ("stitch", op_stitch))


def default_out(pcb):
    return os.path.splitext(pcb)[0] + ".ops.kicad_pcb"


def run(spec, pcb=None, out=None, only=None):
    pcb = pcb or spec["pcb"]
    out = out or spec.get("out") or default_out(pcb)
    if os.path.abspath(out) == os.path.abspath(pcb) and not spec.get("overwrite"):
        raise SpecError("out trùng pcb: sẽ ghi đè board đầu vào; đặt out khác, hoặc khai \"overwrite\": true nếu thật sự muốn")
    ctx = Ctx(pcb, spec)
    validate_spec(spec, ctx)
    for key, function in STEPS:
        if only and key not in only:
            continue
        if key in spec and spec[key] not in (None, False):
            function(ctx, spec[key])
            ctx.refresh()
    board = save_and_fill(ctx, out)
    result = {"pcb": out, "ground": ctx.ground, **ctx.report, "warnings": ctx.warnings}
    if spec.get("check", True) is not False:
        result["check"] = op_check(out, spec, ctx.pours, board)
    if spec.get("smps"):
        from pcbops import smps as smps_check
        specs = spec["smps"] if isinstance(spec["smps"], list) else [spec["smps"]]
        widths = [w for _, net_name, w, _, _ in ctx.pours if any(net_name == item.get("sw_net") for item in specs)]
        default_gap = max(widths) if widths else ctx.fab["clearance"]
        result["smps"] = [smps_check.check(board, item, default_gap) for item in specs]
    report_path = os.path.splitext(out)[0] + ".ops.json"
    result["report"] = report_path
    with open(report_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=1, ensure_ascii=False)
    return result


def summary(result):
    """Vài dòng cho agent đọc: đủ để quyết định bước tiếp, chi tiết nằm trong <board>.ops.json."""
    lines = []
    check = result.get("check", {})
    for item in result.get("smps", []):
        loop = item["hot_loop"]
        lines.append(f"smps {item['name']}: vòng nóng {loop['area_mm2']} mm2, khép một lớp={loop['closed_on_layer']}, via SW={item['sw']['vias']}, "
                     + ("đạt" if item["ok"] else "CHƯA ĐẠT"))
        for problem in item.get("problems", []):
            lines.append(f"  ! {problem}")
    if check:
        drc = check["drc"]
        lines.append(f"DRC errors={drc['errors']} unconnected={drc['unconnected']} tees90={len(check['tees_90'])} "
                     f"pinched={len(check['pours_pinched'])} gnd_vias={check['gnd_vias']}")
        for error in drc.get("first_errors", [])[:5]:
            lines.append(f"  ! {error['type']}: {' | '.join(error['items'])}")
        for item in drc.get("first_unconnected", [])[:5]:
            lines.append(f"  ! chưa nối: {item}")
        ground = result.get("ground", "GND")
        for pinch in check["pours_pinched"]:
            blockers = pinch.get("blockers", [])
            lines.append(f"  ! pour {pinch['zone']} còn {pinch['fill_ratio']:.0%} (w {pinch.get('w_mm')}): vật cản "
                         + "; ".join(f"{b['item']} cách {b['gap_mm']} tại {b['at']}" for b in blockers[:4])
                         + (f" (+{len(blockers) - 4})" if len(blockers) > 4 else ""))
            if any(b["item"] == f"via {ground}" for b in blockers):
                lines.append("    gợi ý: via GND nằm trong khe w -> power.relocate_gnd_vias: true (stitch đặt lại via ở chỗ hợp lệ)")
    for name, item in (check.get("impedance") or {}).items():
        line = f"impedance {name}: ~{item['zdiff_est_ohm']} ohm"
        if item.get("critical_length_mm") is not None:
            line += f", độ dài tới hạn {item['critical_length_mm']} mm, {'CẦN' if item['needs_control'] else 'không cần'} kiểm soát"
        lines.append(line)
        if item.get("warning"):
            lines.append(f"  ! {item['warning']}")
        elif item.get("note"):
            lines.append(f"  {item['note']}")
    if "power" in result and result["power"].get("gnd_vias_removed_from_w_gap"):
        lines.append(f"power: bỏ {len(result['power']['gnd_vias_removed_from_w_gap'])} via GND nằm trong khe w (stitch đặt lại chỗ hợp lệ)")
    for warning in (result.get("power") or {}).get("via_warnings", []):
        lines.append(f"  ! via: {warning}")
    if "power" in result:
        for net in result["power"]["nets"]:
            lines.append(f"power {net['net']}: {net.get('amps')} A -> w {net.get('w')} mm" + (" pour" if net.get("pour") else "") +
                         (f" ({net['note']})" if net.get("note") else ""))
    for pair in result.get("pairs", []):
        state = "OK" if pair.get("ok") else "KHÔNG GHI"
        lines.append(f"pair {'/'.join(pair['pair'])}: {state} skew {pair.get('skew_mm')} mm coupled {pair.get('coupled_mm')} mm")
        for problem in pair.get("problems", [])[:4]:
            lines.append(f"  ! {problem}")
        if pair.get("error"):
            lines.append(f"  ! {pair['error']}")
    for group in result.get("match_skipped", []):
        lines.append(f"  ! match {','.join(group['nets'])} bỏ qua: {group['reason']}")
    for group in result.get("match", []):
        lines.append(f"match {','.join(group['nets'])}: spread {group['spread_mm']} mm {'OK' if group['ok'] else 'CHƯA ĐẠT'} {group['after_mm']}"
                     + (" (đã hoàn lại)" if group.get("reverted") else ""))
        for net, action in group["actions"].items():
            if isinstance(action, dict) and action.get("missing_mm"):
                lines.append(f"  ! {net}: thiếu {action['missing_mm']} mm — {action['reason']}")
    if "stitch" in result:
        stitch = result["stitch"]
        if stitch.get("skipped"):
            lines.append(f"  ! stitch bỏ qua: {stitch['skipped']}")
        else:
            lines.append(f"stitch {stitch.get('added')}")
        for reject in (stitch.get("manual") or {}).get("rejected", []):
            lines.append(f"  ! via tay tại {reject['at']} bị từ chối: {reject['reason']}")
        if stitch.get("pad_vias_in_other_courtyard"):
            lines.append(f"  via cạnh pad nằm trong courtyard linh kiện khác (không còn chỗ ngoài): {', '.join(stitch['pad_vias_in_other_courtyard'])}")
        if stitch.get("gnd_pads_without_via"):
            lines.append(f"  ! pad GND chưa có via cạnh pad: {', '.join(stitch['gnd_pads_without_via'])}")
    if "planes" in result:
        planes = result["planes"]
        lines.append(f"planes created={planes['created']} kept={planes['kept']} {planes['pad_connection']}")
        for region in planes.get("regions", []):
            if isinstance(region, dict) and region.get("note"):
                lines.append(f"  ! {region['name']}: {region['note']}")
    for warning in result.get("warnings", []):
        lines.append(f"  ! cảnh báo: {warning}")
    remaining = problems_count(result)
    lines.append("KẾT QUẢ: sạch" if remaining == 0 else
                 f"KẾT QUẢ: còn {remaining} việc (số DRC ở dòng đầu và các dòng '!'), chi tiết trong {os.path.basename(result.get('report', '')) or 'báo cáo --json'}")
    return "\n".join(lines)


def load_spec(path):
    if not os.path.exists(path):
        raise SpecError(f"không thấy spec: {path}")
    with open(path, encoding="utf-8-sig") as handle:
        try:
            spec = json.load(handle)
        except json.JSONDecodeError as error:
            raise SpecError(f"spec không phải JSON hợp lệ ({path}, dòng {error.lineno}, cột {error.colno}): {error.msg}")
    base = os.path.dirname(os.path.abspath(path))
    for key in ("pcb", "out"):
        if spec.get(key) and not os.path.isabs(spec[key]):
            spec[key] = os.path.join(base, spec[key])
    return spec


def main(argv=None):
    parser = argparse.ArgumentParser(prog="pcbops", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["run", "planes", "power", "pair", "match", "stitch", "check", "lengths", "impedance"])
    parser.add_argument("spec_file", nargs="?", help="spec JSON (bắt buộc với run)")
    parser.add_argument("--pcb")
    parser.add_argument("--out")
    parser.add_argument("--spec")
    parser.add_argument("--nets", help="lengths: danh sách net, phân cách bằng dấu phẩy")
    parser.add_argument("--json", action="store_true", help="in cả báo cáo JSON thay vì tóm tắt")
    parser.add_argument("--target", type=float, help="impedance: trở kháng vi sai yêu cầu (ohm)")
    parser.add_argument("--height", type=float, help="impedance: bề dày điện môi tới mặt tham chiếu (mm)")
    parser.add_argument("--er", type=float, default=4.5)
    args = parser.parse_args(argv)

    if args.command == "impedance":
        if not args.target or not args.height:
            raise SpecError("impedance cần --target và --height")
        print(json.dumps(geo.suggest_pair(args.target, args.height, args.er), ensure_ascii=False))
        return 0
    spec_path = args.spec_file or args.spec
    spec = load_spec(spec_path) if spec_path else {}
    pcb = args.pcb or spec.get("pcb")
    if not pcb:
        raise SpecError("cần --pcb hoặc spec có khoá pcb")
    if not os.path.exists(pcb):
        raise SpecError(f"không thấy file board: {pcb}")
    if args.command == "lengths":
        ctx = Ctx(pcb, spec)
        wanted = args.nets.split(",") if args.nets else sorted({t.GetNetname() for t in ctx.board.GetTracks() if t.GetClass() == "PCB_TRACK"})
        lengths = {}
        for net in wanted:
            path, _, ends = ctx.path_length(net)
            lengths[net] = {"total": round(ctx.net_length(net), 3), "path": round(path, 3), "between": list(ends) if ends else None}
        print(json.dumps(lengths, ensure_ascii=False))
        return 0
    if args.command == "check":
        result = {"check": op_check(pcb, spec), "report": ""}
    else:
        only = None
        if args.command != "run":
            key = {"pair": "pairs"}.get(args.command, args.command)
            only = {key}
            if spec.get(key) in (None, False):
                if key in ("planes", "stitch"):
                    spec[key] = {}
                else:
                    raise SpecError(f"lệnh {args.command} cần khoá '{key}' trong spec")
        result = run(spec, pcb, args.out or spec.get("out"), only)
    print(json.dumps(result, indent=1, ensure_ascii=False) if args.json else summary(result))
    return 0 if problems_count(result) == 0 else 2


class SpecError(Exception):
    pass


def entry(argv=None):
    """Điểm vào dòng lệnh: lỗi đầu vào in một dòng JSON và thoát 1; pcbnew đôi khi làm sập tiến trình lúc dọn dẹp
    (hộp wxWidgets Debug Alert) nên thoát gọn bằng os._exit sau khi đã ghi xong."""
    import traceback
    for stream in (sys.stdout, sys.stderr):          # stdout là pipe trên Windows mặc định cp1252: tiếng Việt làm sập lệnh in
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    try:
        code = main(argv)
    except (SpecError, SystemExit, KeyError, ValueError, route_lang.RouteError, Exception) as error:
        if isinstance(error, SystemExit) and error.code in (0, None):
            code = 0
        elif isinstance(error, SystemExit) and isinstance(error.code, int):
            code = error.code
        else:
            message = str(error.code) if isinstance(error, SystemExit) else f"{type(error).__name__}: {error}"
            payload = {"error": message}
            if not isinstance(error, (SpecError, SystemExit)):
                frames = traceback.extract_tb(error.__traceback__)[-3:]
                payload["where"] = [f"{os.path.basename(f.filename)}:{f.lineno} {f.name}" for f in frames]
            print(json.dumps(payload, ensure_ascii=False))
            code = 1
    sys.stdout.flush()
    os._exit(code)


if __name__ == "__main__":
    entry()
