#!/usr/bin/env python3
"""refkit.ops — lệnh tự động cho các việc lặp lại của layout, chạy trên BẤT KỲ board KiCad nào (không cần plan.json).

Chia việc: agent quyết định ý đồ (net nào mang bao nhiêu dòng, cặp vi sai đi hành lang nào, nhóm nào phải bằng chiều dài, bước lưới
via); tool làm phần hình học lặp lại, tự kiểm clearance trước khi ghi, và trả một báo cáo JSON ngắn. Mọi lệnh đọc --pcb, ghi --out
(không bao giờ ghi đè đầu vào trừ khi --out trùng --pcb), chép .kicad_pro/.kicad_dru đi kèm, quản lý luật riêng trong một khối có
đánh dấu của .kicad_dru (giữ nguyên luật người dùng đã viết).

Chạy bằng Python của KiCad:

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -m refkit.ops run spec.json
    ... -m refkit.ops planes  --pcb in.kicad_pcb --out out.kicad_pcb [--spec spec.json]
    ... -m refkit.ops power   --pcb ... --out ... --spec spec.json      (spec["power"])
    ... -m refkit.ops pair    --pcb ... --out ... --spec spec.json      (spec["pairs"])
    ... -m refkit.ops match   --pcb ... --out ... --spec spec.json      (spec["match"])
    ... -m refkit.ops stitch  --pcb ... --out ... [--spec spec.json]    (spec["stitch"])
    ... -m refkit.ops check   --pcb ... [--spec spec.json]
    ... -m refkit.ops lengths --pcb ... [--nets A,B]
    python -m refkit.ops impedance --target 90 --height 1.5 --er 4.5   (không cần KiCad)

Thứ tự của "run": planes -> power -> pairs -> match -> stitch -> luật .kicad_dru -> fill zone -> check. Spec mẫu và ý nghĩa từng khoá:
refkit/AGENT_OPS.md. Các con số mặc định (via 0.6/0.3, khe 0.2, via cách pad 0.30, lưới 2.4) là tham số của board, không phải luật cứng.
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
from refkit import opsgeom as geo
from refkit import route_lang

KICAD_CLI = os.environ.get("KICAD_CLI", r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe")
DRU_BEGIN = "# >>> refkit.ops (sinh tự động, sửa spec rồi chạy lại thay vì sửa tay)"
DRU_END = "# <<< refkit.ops"
POWER_PREFIX = "PWR_"

DEFAULT_FAB = {"clearance": 0.2, "via": [0.6, 0.3], "via_pad_edge": 0.30, "edge": 0.3, "min_thickness": 0.2}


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
        self.rules = []            # (tên, điều kiện, khe mm) của khối luật refkit.ops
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
        outline = self.pcbnew.SHAPE_POLY_SET()
        try:
            board.GetBoardPolygonOutlines(outline)
        except TypeError:
            board.GetBoardPolygonOutlines(outline, True)
        self.outline = self.rings(outline)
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
        for zone in self.board.Zones():
            if zone.GetNetname() in (net, self.ground) or not zone.IsOnLayer(layer_id):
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
    ctx.report["power"] = {"seed_width": seed, "routes_drawn": drawn, "nets": result,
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
        if spec.get("clear_box"):
            x1, y1, x2, y2 = spec["clear_box"]
            removed = 0
            for item in list(ctx.board.GetTracks()):
                if item.GetNetname() in (p_net, n_net):
                    a = ctx.pt(item.GetStart())
                    b = ctx.pt(item.GetEnd()) if item.GetClass() == "PCB_TRACK" else a
                    if all(x1 <= q[0] <= x2 and y1 <= q[1] <= y2 for q in (a, b)):
                        ctx.delete(item)
                        removed += 1
            ctx.refresh()
        else:
            removed = 0
        centre = geo.chamfer_corners([tuple(p) for p in spec["path"]], spec.get("chamfer", 2 * pitch))
        try:
            plus, minus = route_lang.offset_pair(centre, pitch)
        except route_lang.RouteError as error:
            out.append({"pair": [p_net, n_net], "ok": False, "error": str(error)})
            continue
        start_pads = [ctx.pad(spec["from"][0]), ctx.pad(spec["from"][1])]
        end_pads = [ctx.pad(spec["to"][0]), ctx.pad(spec["to"][1])]
        sp = [ctx.pt(p.GetPosition()) for p in start_pads]
        if math.dist(sp[0], plus[0]) + math.dist(sp[1], minus[0]) <= math.dist(sp[0], minus[0]) + math.dist(sp[1], plus[0]):
            sides = (plus, minus)
        else:
            sides = (minus, plus)
        tracks = {}
        for net, side, first, last in ((p_net, sides[0], start_pads[0], end_pads[0]), (n_net, sides[1], start_pads[1], end_pads[1])):
            head = tail_points(ctx, first, side[0], True, width)
            tail = tail_points(ctx, last, side[-1], False, width)
            points = head[:-1] + list(side) + tail[1:]
            cleaned = [points[0]]
            for point in points[1:]:
                if math.dist(point, cleaned[-1]) > 1e-6:
                    cleaned.append(point)
            tracks[net] = cleaned
        problems = []
        for net, points in tracks.items():
            for a, b in zip(points, points[1:]):
                if not geo.is_45(a, b):
                    problems.append(f"{net}: đoạn {a}->{b} không theo bội số 45°")
                hits = ctx.segment_conflicts(a, b, width, net, layer)
                if hits:
                    problems.append({"net": net, "segment": [a, b], "hits": hits[:4]})
        # hai track của cặp không được cắt nhau / chạm nhau
        for a, b in zip(tracks[p_net], tracks[p_net][1:]):
            for c, d in zip(tracks[n_net], tracks[n_net][1:]):
                gap_now = min(geo.point_segment(a, c, d), geo.point_segment(b, c, d), geo.point_segment(c, a, b), geo.point_segment(d, a, b))
                if gap_now < width + ctx.fab["clearance"] - 1e-3 and gap_now < pitch - 1e-3:
                    problems.append({"net": "pair", "segment": [a, b], "hits": [f"hai track của cặp cách {gap_now - width:.3f} mm"]})
                    break
        entry = {"pair": [p_net, n_net], "layer": layer, "width": width, "gap": gap, "removed": removed,
                 "coupled_mm": round(geo.length(sides[0]), 3),
                 "length_mm": {p_net: round(geo.length(tracks[p_net]), 3), n_net: round(geo.length(tracks[n_net]), 3)}}
        entry["skew_mm"] = round(abs(entry["length_mm"][p_net] - entry["length_mm"][n_net]), 3)
        if problems:
            entry.update({"ok": False, "written": False, "problems": problems[:8]})
        else:
            for net, points in tracks.items():
                ctx.add_polyline(points, width, net, layer)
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
    """Bằng chiều dài trong từng nhóm net: net ngắn hơn đích (mặc định: net dài nhất nhóm) quá dung sai được chèn bướu meander vát 45°
    trên đoạn thẳng dài nhất còn chỗ; mỗi phương án được kiểm khe trước khi thay. Chiều dài = tổng chiều dài track của net (net hai đầu)."""
    out = []
    for group in groups:
        nets = group["nets"]
        tolerance = group.get("tolerance", 0.1)
        lengths = {net: ctx.net_length(net) for net in nets}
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
                candidates = [t for t in sorted(ctx.net_tracks(net), key=lambda t: -t.GetLength()) if t.m_Uuid.AsString() not in tried]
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
                        for side in (1, -1):
                            built = geo.meander(a, b, part, amplitude, pitch, side, margin=margin)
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
        after = {net: round(ctx.net_length(net), 3) for net in nets}
        spread = max(after.values()) - min(after.values())
        reverted = False
        if spread > tolerance + 1e-6 and journal and not group.get("partial", False):
            for (a, b, width, net, layer), added_tracks in reversed(journal):
                for item in added_tracks:
                    ctx.delete(item)
                ctx.add_track(a, b, width, net, layer)
            reverted = True
            after = {net: round(ctx.net_length(net), 3) for net in nets}
            spread = max(after.values()) - min(after.values())
        out.append({"nets": nets, "target_mm": round(target, 3), "before_mm": {k: round(v, 3) for k, v in lengths.items()},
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
        gnd_rings[layer] = [ring for z in ctx.board.Zones() if z.GetNetname() == ctx.ground and z.IsOnLayer(layer) for ring in ctx.rings(z.Outline())]
    if not all(gnd_rings.values()):
        ctx.report["stitch"] = {"skipped": "cần zone GND ở cả F.Cu và B.Cu (chạy planes trước)"}
        return
    courtyards = []
    for footprint in ctx.board.GetFootprints():
        for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            yard = footprint.GetCourtyard(layer)
            if yard.OutlineCount():
                courtyards.append(ctx.rings(yard))
    other_zones = [(ctx.rings(z.Outline()), ctx.zone_gap(z)) for z in ctx.board.Zones() if z.GetNetname() != ctx.ground]
    vias = [ctx.pt(item.GetPosition()) for item in ctx.board.GetTracks() if item.GetClass() == "PCB_VIA"]
    others = [item for item in ctx.board.GetTracks() if item.GetNetname() != ctx.ground]
    x_min, y_min, x_max, y_max = ctx.extent
    added = {"pad": 0, "fence": 0, "grid": 0}

    def free(point, min_spacing):
        edge = ctx.fab["edge"] + radius
        if not ctx.outline or geo.distance_to_rings(point, ctx.outline) != 0 or min(geo.depth_in_ring(point, r) for r in ctx.outline) < edge:
            return False
        if any(geo.distance_to_rings(point, yard) == 0 for yard in courtyards):
            return False
        for rings in gnd_rings.values():
            if not any(geo.distance_to_rings(point, [ring]) == 0 and geo.depth_in_ring(point, ring) >= radius + clearance for ring in rings):
                return False
        if any(math.dist(point, v) < min_spacing for v in vias):
            return False
        circle = pcbnew.SHAPE_CIRCLE(ctx.vec(point), ctx.mm(radius))
        for pad in ctx.pad_list:
            layer = pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
            if pad.GetEffectiveShape(layer).Collide(circle, ctx.mm(pad_edge)):
                return False
        for item in others:
            if item.GetEffectiveShape(ctx.item_layer(item)).Collide(circle, ctx.mm(clearance)):
                return False
        for rings, gap in other_zones:
            if geo.distance_to_rings(point, rings) < gap + radius:
                return False
        return True

    def place(point, kind):
        ctx.add_via(point, ctx.ground)
        vias.append(point)
        added[kind] += 1

    # (1) via cạnh pad GND
    pad_vias = cfg.get("pad_vias", 1)
    big_pad_vias = cfg.get("big_pad_vias", 2)
    big_area = cfg.get("big_pad_mm2", 4.0)
    reach = cfg.get("pad_reach", 1.0)
    unserved = []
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

            have = sum(1 for v in vias if gap_to_box(v) <= reach)
            have += sum(1 for other in ctx.pad_list if other is not pad and other.GetNetname() == ctx.ground
                        and other.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and gap_to_box(ctx.pt(other.GetPosition())) <= reach)
            ring = 0
            while have < want and ring < 6:
                distance = pad_edge + radius + 0.02 + ring * 0.15
                candidates = []
                cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
                for k in range(32):
                    angle = k * math.pi / 16
                    ux, uy = math.cos(angle), math.sin(angle)
                    # điểm trên đường bao hình chữ nhật bo tròn quanh pad, cách mép pad `distance`
                    hx, hy = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
                    scale = min(hx / abs(ux) if abs(ux) > 1e-9 else 1e9, hy / abs(uy) if abs(uy) > 1e-9 else 1e9)
                    edge_point = (cx + ux * scale, cy + uy * scale)
                    candidates.append((edge_point[0] + ux * distance, edge_point[1] + uy * distance))
                for point in candidates:
                    if have >= want:
                        break
                    if gap_to_box(point) <= reach and free(point, cfg.get("pad_spacing", 1.0)):
                        place(point, "pad")
                        have += 1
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
    ctx.report["stitch"] = {"added": added, "grid_mm": grid, "spacing_mm": spacing, "gnd_pads_without_via": unserved}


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
    """Khối luật refkit.ops trong .kicad_dru cạnh board: thay khối cũ, giữ nguyên phần người dùng viết."""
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


def save_and_fill(ctx, out):
    pcbnew = ctx.pcbnew
    copy_project(ctx.source, out)
    pcbnew.SaveBoard(out, ctx.board, True)
    write_rules(ctx, out)
    board = pcbnew.LoadBoard(out)                    # nạp lại để zone filler đọc luật mới
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out, board, True)
    return board


# ----------------------------------------------------------------------------------------------------------------------------
def op_check(pcb, spec, pours=None, board=None):
    """Báo cáo ngắn: DRC của KiCad (gom theo loại), bề rộng track, chạc 90°, pour bị thắt, chiều dài và lệch của cặp/nhóm."""
    import pcbnew
    from refkit import rulebook
    board = board or pcbnew.LoadBoard(pcb)
    pours = pours if pours is not None else [(z.GetZoneName(), z.GetNetname(), 0, [], z.GetLayerName())
                                             for z in board.Zones() if z.GetZoneName().startswith(POWER_PREFIX) and "_ENTRY_" not in z.GetZoneName()]
    pair_nets = {name for p in spec.get("pairs", []) for name in (p["p"], p["n"])}
    base = rulebook.check(board, pcb, None, pair_nets, [(name, net, w, refs, None, layer) for name, net, w, refs, layer in pours],
                          report_path=os.path.splitext(pcb)[0] + ".drc.json")
    lengths = {}
    for group in spec.get("match", []) + [{"nets": [p["p"], p["n"]]} for p in spec.get("pairs", [])]:
        for net in group["nets"]:
            lengths[net] = round(sum(pcbnew.ToMM(t.GetLength()) for t in board.GetTracks()
                                     if t.GetClass() == "PCB_TRACK" and t.GetNetname() == net), 3)
    ground = spec.get("ground", "GND")
    gnd_vias = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA" and t.GetNetname() == ground)
    # pour bị thắt: kể ra đồng khác net (không phải GND, không phải pad được miễn) nằm trong khe w của pour — agent dời chúng hoặc đổi tuyến
    widths = {name: (w, refs) for name, _, w, refs, _ in pours}
    for entry in base["pours_pinched"]:
        w, refs = widths.get(entry["zone"], (0, []))
        zone = next((z for z in board.Zones() if z.GetZoneName() == entry["zone"]), None)
        if zone is None or not w:
            continue
        rings = []
        outline = zone.Outline()
        for k in range(outline.OutlineCount()):
            chain = outline.Outline(k)
            rings.append([(pcbnew.ToMM(chain.CPoint(i).x), pcbnew.ToMM(chain.CPoint(i).y)) for i in range(chain.PointCount())])
        blockers = []
        for item in board.GetTracks():
            if item.GetNetname() in (zone.GetNetname(), ground) or not (item.GetClass() == "PCB_VIA" or item.GetLayer() == zone.GetLayer()):
                continue
            half = pcbnew.ToMM(item.GetWidth()) / 2 if item.GetClass() == "PCB_TRACK" else pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu)) / 2
            ends = [item.GetStart(), item.GetEnd()] if item.GetClass() == "PCB_TRACK" else [item.GetPosition()]
            points = [(pcbnew.ToMM(v.x), pcbnew.ToMM(v.y)) for v in ends]
            if len(points) == 2:
                steps = max(2, int(math.dist(*points) / 0.1) + 1)
                points = [(points[0][0] + (points[1][0] - points[0][0]) * k / (steps - 1),
                           points[0][1] + (points[1][1] - points[0][1]) * k / (steps - 1)) for k in range(steps)]
            gap = min(geo.distance_to_rings(p, rings) for p in points) - half
            if gap < w - 1e-3:
                near = min(points, key=lambda p: geo.distance_to_rings(p, rings))
                blockers.append({"item": f"{item.GetClass()[4:].lower()} {item.GetNetname()}", "gap_mm": round(gap, 3),
                                 "at": [round(near[0], 2), round(near[1], 2)]})
        for footprint in board.GetFootprints():
            if footprint.GetReference() in refs:
                continue
            for pad in footprint.Pads():
                if pad.GetNetname() in (zone.GetNetname(), ground) or not pad.IsOnLayer(zone.GetLayer()):
                    continue
                box = pad.GetBoundingBox()
                corners = [(pcbnew.ToMM(x), pcbnew.ToMM(y)) for x in (box.GetLeft(), box.GetRight()) for y in (box.GetTop(), box.GetBottom())]
                centre = (pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y))
                gap = min(geo.distance_to_rings(p, rings) for p in corners + [centre])
                if gap < w - 1e-3:
                    blockers.append({"item": f"pad {footprint.GetReference()}.{pad.GetNumber()} {pad.GetNetname()}", "gap_mm": round(gap, 3),
                                     "at": [round(centre[0], 2), round(centre[1], 2)]})
        entry["blockers"] = sorted(blockers, key=lambda b: b["gap_mm"])[:8]
        entry["w_mm"] = w
    return {"drc": base["drc"], "track_widths_mm": base["track_widths_mm"], "tees_90": base["tees_90"][:10],
            "pours_pinched": base["pours_pinched"], "net_lengths_mm": lengths, "gnd_vias": gnd_vias}


# ----------------------------------------------------------------------------------------------------------------------------
STEPS = (("planes", op_planes), ("power", op_power), ("pairs", op_pairs), ("match", op_match), ("stitch", op_stitch))


def run(spec, pcb=None, out=None, only=None):
    pcb = pcb or spec["pcb"]
    out = out or spec.get("out") or pcb
    ctx = Ctx(pcb, spec)
    for key, function in STEPS:
        if only and key not in only:
            continue
        if key in spec and spec[key] not in (None, False):
            function(ctx, spec[key])
            ctx.refresh()
    board = save_and_fill(ctx, out)
    result = {"pcb": out, **ctx.report}
    if spec.get("check", True) is not False:
        result["check"] = op_check(out, spec, ctx.pours, board)
    report_path = os.path.splitext(out)[0] + ".ops.json"
    with open(report_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=1, ensure_ascii=False)
    return result


def summary(result):
    """Vài dòng cho agent đọc: đủ để quyết định bước tiếp, chi tiết nằm trong <board>.ops.json."""
    lines = []
    check = result.get("check", {})
    if check:
        drc = check["drc"]
        lines.append(f"DRC errors={drc['errors']} unconnected={drc['unconnected']} tees90={len(check['tees_90'])} "
                     f"pinched={len(check['pours_pinched'])} gnd_vias={check['gnd_vias']}")
        for error in drc.get("first_errors", [])[:5]:
            lines.append(f"  ! {error['type']}: {' | '.join(error['items'])}")
        for pinch in check["pours_pinched"]:
            lines.append(f"  ! pour {pinch['zone']} còn {pinch['fill_ratio']:.0%} (w {pinch.get('w_mm')}): vật cản "
                         + "; ".join(f"{b['item']} cách {b['gap_mm']} tại {b['at']}" for b in pinch.get("blockers", [])[:4]))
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
    for group in result.get("match", []):
        lines.append(f"match {','.join(group['nets'])}: spread {group['spread_mm']} mm {'OK' if group['ok'] else 'CHƯA ĐẠT'} {group['after_mm']}"
                     + (" (đã hoàn lại)" if group.get("reverted") else ""))
        for net, action in group["actions"].items():
            if isinstance(action, dict) and action.get("missing_mm"):
                lines.append(f"  ! {net}: thiếu {action['missing_mm']} mm — {action['reason']}")
    if "stitch" in result:
        lines.append(f"stitch {result['stitch']}")
    if "planes" in result:
        lines.append(f"planes {result['planes']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["run", "planes", "power", "pair", "match", "stitch", "check", "lengths", "impedance"])
    parser.add_argument("spec_file", nargs="?", help="spec JSON (bắt buộc với run)")
    parser.add_argument("--pcb")
    parser.add_argument("--out")
    parser.add_argument("--spec")
    parser.add_argument("--nets", help="lengths: danh sách net, phân cách bằng dấu phẩy")
    parser.add_argument("--json", action="store_true", help="in cả báo cáo JSON thay vì tóm tắt")
    parser.add_argument("--target", type=float)
    parser.add_argument("--height", type=float, help="impedance: bề dày điện môi tới mặt GND (mm)")
    parser.add_argument("--er", type=float, default=4.5)
    args = parser.parse_args()

    if args.command == "impedance":
        print(json.dumps(geo.suggest_pair(args.target, args.height, args.er), ensure_ascii=False))
        return
    spec_path = args.spec_file or args.spec
    spec = {}
    if spec_path:
        with open(spec_path, encoding="utf-8-sig") as handle:
            spec = json.load(handle)
        base = os.path.dirname(os.path.abspath(spec_path))
        for key in ("pcb", "out"):
            if spec.get(key) and not os.path.isabs(spec[key]):
                spec[key] = os.path.join(base, spec[key])
    pcb = args.pcb or spec.get("pcb")
    if not pcb:
        parser.error("cần --pcb hoặc spec có khoá pcb")
    if args.command == "check":
        result = {"check": op_check(pcb, spec)}
    elif args.command == "lengths":
        import pcbnew
        board = pcbnew.LoadBoard(pcb)
        wanted = set(args.nets.split(",")) if args.nets else None
        lengths = {}
        for track in board.GetTracks():
            if track.GetClass() == "PCB_TRACK" and (wanted is None or track.GetNetname() in wanted):
                lengths[track.GetNetname()] = lengths.get(track.GetNetname(), 0.0) + pcbnew.ToMM(track.GetLength())
        print(json.dumps({k: round(v, 3) for k, v in sorted(lengths.items())}, ensure_ascii=False))
        return
    else:
        only = None
        if args.command != "run":
            key = {"pair": "pairs"}.get(args.command, args.command)
            only = {key}
            if spec.get(key) in (None, False):
                if key in ("planes", "stitch"):
                    spec[key] = {}
                else:
                    parser.error(f"lệnh {args.command} cần khoá '{key}' trong spec")
        result = run(spec, pcb, args.out or spec.get("out") or pcb, only)
    print(json.dumps(result, indent=1, ensure_ascii=False) if args.json else summary(result))
    sys.stdout.flush()
    os._exit(0)                     # pcbnew đôi khi làm sập tiến trình lúc dọn dẹp (hộp wxWidgets Debug Alert): thoát gọn sau khi đã ghi xong


if __name__ == "__main__":
    main()
