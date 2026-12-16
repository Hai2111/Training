#!/usr/bin/env python3
"""Dựng lại một thiết kế tham chiếu theo sổ luật của chủ repo (bản viết lại 15/12/2026). Chạy bằng Python của KiCad:

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -m refkit.rulebook --topo T02
    ... --all                 mọi bài có trong refkit/rulebook_params.json

Đầu vào: plan.json của bài (vị trí linh kiện, đường tâm của từng route, via, zone) và một dòng tham số trong
refkit/rulebook_params.json (dòng điện của từng net nguồn và lý do). Đầu ra: refdesigns_rulebook/<bài>/board.kicad_pcb
cùng .kicad_pro, .kicad_dru và rulebook.json (tham số đã dùng, kết quả DRC của KiCad, các phép kiểm theo sổ luật).

Luật được áp, theo mã của sổ luật:
  H14  một bề rộng trace mồi cho cả board: bề rộng nhỏ nhất mà plan của board cần. Cặp vi sai giữ bề rộng riêng của nó.
  H15  net mang dòng lớn: pour cùng net bám đúng đường tâm của route, solid tại pad, priority cao hơn GND.
  H16  bề rộng pour của từng route tính từ dòng của route đó (IPC-2221, đồng ngoài 35 um, tăng nhiệt 10 độ C), làm tròn lên 0.05 mm.
       Route có dòng nhỏ (bề rộng tính ra không lớn hơn trace mồi) giữ trace mồi. Nhánh nhỏ ghi dòng riêng trong route_amps.
  H17  quanh pour rộng w: mọi trace, via, pad khác net cách ít nhất w (luật riêng trong .kicad_dru). Miễn: zone GND (Hải 15/12:
       "trừ gnd zone không phải giữ clearance với trace nguồn thì các trace còn lại đều phải giữ"), pad của chính linh kiện mà route
       nối vào (bước chân do footprint quyết định), và đoạn "lối vào pad" khai trong tham số entry (rộng bằng pad, giữ clearance gốc).
  H21  via GND rải đều (lưới grid_mm) và một hàng via bọc dọc mỗi pour, cách pour w; via nằm ngoài courtyard linh kiện.
  H22  mọi via mới cách mép mọi pad >= 0.30 mm; via GND của plan đứng gần hơn được dời ra xa pad, via khác chỉ báo.
Kiểm (không sửa): số bề rộng trace, via cách pad, chạc có góc 90 độ, DRC và số chưa nối của KiCad.
"""
import argparse
import copy
import json
import math
import os
import re
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import plan as planner

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARAMS = os.path.join(ROOT, "refkit", "rulebook_params.json")
OUT_ROOT = os.path.join(ROOT, "refdesigns_rulebook")
KICAD_CLI = os.environ.get("KICAD_CLI", r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe")
VIA = (0.6, 0.3)
VIA_PAD_EDGE = 0.30          # H22
MIN_PIECE = 0.15             # đoạn track nhỏ nhất công cụ được sinh ra (refkit.geometry chặn đoạn < 0.12 mm)
DEFAULT_GRID = 2.4           # H21: bước lưới via GND, tham số của board
VIA_SPACING = 1.6            # hai via GND không đứng gần nhau hơn mức này (tâm tới tâm)
POUR_STEP = 0.05


def ipc_width(amps, rise=10.0, copper_um=35.0):
    """Bề rộng (mm) của dây đồng ngoài theo biểu đồ IPC-2221. Ước tính."""
    if amps <= 0:
        return 0.0
    area_mil2 = (amps / (0.048 * rise ** 0.44)) ** (1 / 0.725)
    return area_mil2 / (copper_um / 25.4) * 0.0254


def round_up(value, step=POUR_STEP):
    return round(math.ceil(value / step - 1e-9) * step, 4)


def refs_in(path):
    """Các linh kiện được nhắc tới trong đường tâm của một route ("J1.A9", "d:R1.1", "z:C1.1")."""
    found = set()
    for token in path:
        for ref in re.findall(r"(?:^|[:\s])([A-Z]+[0-9]+)\.[A-Za-z0-9]+", str(token)):
            found.add(ref)
    return sorted(found)


def transform(plan, params):
    """Plan theo sổ luật: mọi track một bề rộng, route mang dòng lớn được đánh dấu để dựng pour."""
    new = copy.deepcopy(plan)
    new.pop("stitch", None)                      # via khâu theo H21 do công cụ này đặt, sau khi đã có pour
    single = [route.get("width", 0.25) for route in new["routes"] if "path" in route and "pair" not in route]
    # trace mồi = bề rộng nhỏ nhất board cần, không lớn hơn bề rộng của net class Default (bài chỉ có route nguồn vẫn có trace mồi mảnh)
    default_width = planner.DEFAULT_CLASSES["Default"]["track_width"]
    seed = params.get("seed_width") or min(single + [default_width])
    currents = params.get("currents", {})
    route_amps = {int(key): value for key, value in params.get("route_amps", {}).items()}
    pours = {}
    for index, route in enumerate(new["routes"]):
        route["_index"] = index
        if "path" in route and "pair" not in route:
            amps = route_amps.get(index, currents.get(route["net"], 0.0))
            route["width"] = seed
            # cú pháp tuyến cho đổi bề rộng giữa đường ("w=0.4"): theo H14 mọi đoạn về trace mồi
            route["path"] = [f"w={seed:g}" if re.fullmatch(r"w=[\d.]+", str(token).strip()) else token for token in route["path"]]
            width = round_up(ipc_width(amps)) if amps else 0.0
            if width > seed + 1e-9:
                entry = params.get("entry", {}).get(str(index), [0.0, 0.0])
                pours[index] = {"net": route["net"], "amps": amps, "w": width, "refs": refs_in(route["path"]), "entry": entry}
    return new, seed, pours



def _belly_hulls(saved):
    """Bụng của từng linh kiện (refkit.geometry): bao lồi các góc pad dán của nó (hai pad: cả hai pad và khe giữa)."""
    corners = {}
    for pad in saved.pads():
        if pad.through:
            continue
        ref = pad.name.split(".")[0]
        half_w, half_h = pad.size[0] / 2, pad.size[1] / 2
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            dx, dy = model.rotate(sx * half_w, sy * half_h, pad.angle)
            corners.setdefault(ref, []).append((pad.at[0] + dx, pad.at[1] + dy))
    hulls = {}
    for ref, points in corners.items():
        points = sorted(set((round(x, 4), round(y, 4)) for x, y in points))
        if len(points) < 3:
            continue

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
        hulls[ref] = lower[:-1] + upper[:-1]
    return hulls


def place_ground_ties(out_path, ground, via=(0.6, 0.3), rounds=3):
    """H20 (pad GND không đi dây, via ngay cạnh pad): pad GND dán nào chưa có via GND trong tầm ground_house.tie_max_mm thì đặt thêm
    một via ở chỗ hở gần pad nhất mà refkit.ground.spots tìm được. Via mới cách mép MỌI pad >= VIA_PAD_EDGE (H22), không nằm trong bụng
    linh kiện nào, không chồng lên via khác; KiCad fill lại zone sau mỗi lượt. Trả về các via đã đặt."""
    import pcbnew
    from refkit import ground as gcheck

    tie_max = gcheck.house_limit()
    radius = via[0] / 2
    added = []
    for _ in range(rounds):
        saved = model.Board(out_path)
        survey = gcheck.survey(saved, [ground])
        wanting = [item for item in survey["pads"] if item["zone"] and (item["tie_mm"] is None or item["how"] == "zone, vòng" or item["tie_mm"] > tie_max + 1e-9)]
        if not wanting:
            break
        hulls = _belly_hulls(saved)
        pads = list(saved.pads())
        chosen = []
        for item in wanting:
            try:
                candidates = gcheck.spots(saved, item["pad"], pad_gaps=(VIA_PAD_EDGE, 0.4, 0.5, 0.6, 0.7), size=via[0], drill=via[1])
            except KeyError:
                continue
            for candidate in candidates:
                if candidate["blocked_by"] is not None:
                    continue
                point = tuple(candidate["at"])
                if any(math.dist(point, other) < via[0] + 0.3 for other in chosen):
                    continue
                if min(gcheck.edge_distance(pad, point) for pad in pads) - radius < VIA_PAD_EDGE - 1e-6:
                    continue
                if any(model.point_in_polygon(point, hull) or min(model.point_segment_distance(point, a, b) for a, b in zip(hull, hull[1:] + hull[:1])) < radius
                       for hull in hulls.values()):
                    continue
                chosen.append(point)
                added.append({"pad": item["pad"], "at": [round(point[0], 3), round(point[1], 3)], "tie_before": item["tie_mm"]})
                break
        if not chosen:
            break
        board = pcbnew.LoadBoard(out_path)
        net = board.GetNetsByName()[ground]
        for point in chosen:
            item = pcbnew.PCB_VIA(board)
            item.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(point[0]), pcbnew.FromMM(point[1])))
            item.SetViaType(pcbnew.VIATYPE_THROUGH)
            item.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            try:
                item.SetWidth(pcbnew.F_Cu, pcbnew.FromMM(via[0]))
            except TypeError:
                item.SetWidth(pcbnew.FromMM(via[0]))
            item.SetDrill(pcbnew.FromMM(via[1]))
            item.SetNet(net)
            board.Add(item)
        pcbnew.SaveBoard(out_path, board, True)
        board = pcbnew.LoadBoard(out_path)
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        pcbnew.SaveBoard(out_path, board, True)
    return added

def run(topo_id, params, components, topologies, out_root=OUT_ROOT):
    import pcbnew

    def mm(value):
        return pcbnew.FromMM(float(value))

    def vec(point):
        return pcbnew.VECTOR2I(mm(point[0]), mm(point[1]))

    topology = topologies[topo_id]
    # Bài T01-T50 có bản gốc trong refdesigns/; bài bổ sung từ 16/12/2026 (T51-) chỉ có plan.json trong refdesigns_rulebook/<bài>/.
    source_root = os.path.join(ROOT, "refdesigns")
    source_dir = next((os.path.join(source_root, name) for name in sorted(os.listdir(source_root)) if name.startswith(topo_id + "_")), None)
    if topology.get("retired"):                  # bài đã rút (16/12): kết quả cũ nằm trong refdesigns_rulebook/_retired/, chạy lại cũng ghi vào đó
        out_root = os.path.join(out_root, "_retired")
    out_dir = os.path.join(out_root, os.path.basename(source_dir) if source_dir else f"{topo_id}_{topology['name']}")
    # Bài phải sửa vị trí hay đường tâm để đạt sổ luật có plan riêng cạnh kết quả; bài khác dùng nguyên plan gốc.
    own_plan = os.path.join(out_dir, "plan.json")
    if not os.path.exists(own_plan) and source_dir is None:
        raise SystemExit(f"{topo_id}: chưa có {os.path.relpath(own_plan, ROOT)}")
    plan_path = own_plan if os.path.exists(own_plan) else os.path.join(source_dir, "plan.json")
    with open(plan_path, encoding="utf-8") as handle:
        plan = json.load(handle)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "board.kicad_pcb")
    new_plan, seed, pours = transform(plan, params)
    expanded = []
    planner.build(topology, components, new_plan, out_path, collect=expanded)
    gnd_nets = sorted(net["name"] for net in topology["nets"] if net["class"] == "gnd")
    ground = (plan.get("stitch") or {}).get("net", gnd_nets[0] if gnd_nets else "GND")
    pair_nets = {name for route in plan["routes"] if "pair" in route for name in route["pair"]}

    board = pcbnew.LoadBoard(out_path)
    nets = board.GetNetsByName()
    layer_id = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
    pad_list = [pad for footprint in board.GetFootprints() for pad in footprint.Pads()]

    def pad_at(point, net_name):
        for pad in pad_list:
            if pad.GetNetname() == net_name and pad.HitTest(vec(point)):
                return pad
        return None

    def octagon(center, half):
        radius = half / math.cos(math.pi / 8)
        return [(center[0] + radius * math.cos(math.pi / 8 + k * math.pi / 4), center[1] + radius * math.sin(math.pi / 8 + k * math.pi / 4))
                for k in range(8)]

    def rectangle(a, b, half):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        nx, ny = -dy / length * half, dx / length * half
        return [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]

    def polyset(polygons):
        result = pcbnew.SHAPE_POLY_SET()
        for points in polygons:
            piece = pcbnew.SHAPE_POLY_SET()
            piece.NewOutline()
            for point in points:
                piece.Append(mm(point[0]), mm(point[1]))
            result.BooleanAdd(piece)
        result.Simplify()
        return result

    def cut(points, start, end):
        """Đường gấp khúc bỏ `start` mm ở đầu và `end` mm ở cuối."""
        def trim(line, amount):
            out = list(line)
            while amount > 1e-9 and len(out) >= 2:
                length = math.dist(out[0], out[1])
                if length <= amount + 1e-9:
                    amount -= length
                    out.pop(0)
                    continue
                t = amount / length
                out[0] = (out[0][0] + (out[1][0] - out[0][0]) * t, out[0][1] + (out[1][1] - out[0][1]) * t)
                amount = 0
            return out
        line = trim(points, start)
        return list(reversed(trim(list(reversed(line)), end)))

    # ---- H15/H16: pour along each heavy route ----
    via_points = {tuple(round(v, 4) for v in point) for _, _, _, vias in expanded for point in vias}
    pour_zones = []                  # (zone name, net, w, refs, polyset, layer)
    priority = 100
    for index, info in sorted(pours.items(), key=lambda item: -item[1]["w"]):
        tracks = [track for route, name, tracks, _ in expanded if route.get("_index") == index for track in tracks]
        half = info["w"] / 2
        for layer_name in sorted({track["layer"] for track in tracks}):
            main, entries = [], []
            for track in (track for track in tracks if track["layer"] == layer_name):
                points = [tuple(point) for point in track["points"]]
                # lối vào pad chỉ có ở đầu đầu tiên và đầu cuối cùng của cả route, không ở hai đầu của đoạn nằm sau một via
                start_cut = info["entry"][0] if track is tracks[0] else 0.0
                end_cut = info["entry"][1] if track is tracks[-1] else 0.0
                for end_index, amount in ((0, start_cut), (-1, end_cut)):
                    if amount > 0:
                        pad = pad_at(points[end_index], info["net"])
                        stub = cut(points, 0, max(sum(math.dist(a, b) for a, b in zip(points, points[1:])) - amount, 0)) if end_index == 0 \
                            else cut(points, max(sum(math.dist(a, b) for a, b in zip(points, points[1:])) - amount, 0), 0)
                        if pad is not None and len(stub) >= 2:
                            box = pad.GetBoundingBox()
                            horizontal = abs(stub[1][0] - stub[0][0]) > abs(stub[1][1] - stub[0][1])
                            across = pcbnew.ToMM(box.GetHeight() if horizontal else box.GetWidth())
                            entries += [rectangle(a, b, min(half, across / 2)) for a, b in zip(stub, stub[1:]) if math.dist(a, b) > 1e-6]
                body = cut(points, start_cut, end_cut)
                body = [point for k, point in enumerate(body) if k == 0 or math.dist(point, body[k - 1]) > 1e-6]
                if len(body) < 2:
                    continue
                main += [rectangle(a, b, half) for a, b in zip(body, body[1:])]
                main += [octagon(point, half) for point in body[1:-1]]
                main += [octagon(point, half) for point in (body[0], body[-1]) if tuple(round(v, 4) for v in point) in via_points]
            for kind, polygons in (("P", main), ("E", entries)):
                if not polygons:
                    continue
                rings = []                               # vòng ngoài của hợp các mảnh, giữ bằng toạ độ Python (không giữ con trỏ SHAPE_POLY_SET)
                merged = polyset(polygons)
                for k in range(merged.OutlineCount()):
                    chain = merged.Outline(k)
                    rings.append([(pcbnew.ToMM(chain.CPoint(i).x), pcbnew.ToMM(chain.CPoint(i).y)) for i in range(chain.PointCount())])
                zone = pcbnew.ZONE(board)
                zone.SetLayer(layer_id[layer_name])
                zone.SetNet(nets[info["net"]])
                name = f"{kind}{index}{layer_name[0]}_{re.sub(r'[^A-Za-z0-9]', '', info['net'])}"
                zone.SetZoneName(name)
                zone.SetAssignedPriority(priority)
                priority -= 1
                zone.SetLocalClearance(mm(planner.ZONE_CLEARANCE))
                zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
                zone.SetMinThickness(mm(min(0.2, seed)))
                outline = zone.Outline()
                for ring in rings:
                    outline.NewOutline()
                    for x, y in ring:
                        outline.Append(mm(x), mm(y))
                board.Add(zone)
                if kind == "P":
                    pour_zones.append((name, info["net"], info["w"], info["refs"], rings, layer_name))

    # ---- H22: GND vias of the plan closer than 0.30 mm to a pad edge move away from it ----
    radius = VIA[0] / 2
    moved, via_pad_report = [], []

    def pad_gap(point, layer=None):
        best, which = 1e9, None
        for pad in pad_list:
            box = pad.GetBoundingBox()
            x1, y1, x2, y2 = (pcbnew.ToMM(v) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom()))
            dx = max(x1 - point[0], 0, point[0] - x2)
            dy = max(y1 - point[1], 0, point[1] - y2)
            gap = math.hypot(dx, dy) - radius
            if gap < best:
                best, which = gap, (pad, (x1, y1, x2, y2))
        return best, which

    tracks_all = list(board.GetTracks())

    def clear_of_others(point, net_name, skip=None):
        circle = pcbnew.SHAPE_CIRCLE(vec(point), mm(radius))
        for item in tracks_all:
            if item is skip or item.GetNetname() == net_name:
                continue
            layer = item.GetLayer() if item.GetClass() != "PCB_VIA" else pcbnew.F_Cu
            if item.GetEffectiveShape(layer).Collide(circle, mm(0.2)):
                return False
        for pad in pad_list:
            if pad.GetNetname() != net_name and pad.GetEffectiveShape(pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu).Collide(circle, mm(0.2)):
                return False
        edge = 0.3 + radius
        return edge <= point[0] <= plan["board"]["w"] - edge and edge <= point[1] <= plan["board"]["h"] - edge

    for item in tracks_all:
        if item.GetClass() != "PCB_VIA":
            continue
        point = (pcbnew.ToMM(item.GetPosition().x), pcbnew.ToMM(item.GetPosition().y))
        gap, (pad, box) = pad_gap(point)
        if gap >= VIA_PAD_EDGE - 1e-6:
            continue
        pinned = any(math.dist(point, tuple(spot)) < 0.01 for spot in params.get("pinned_vias", []))
        if item.GetNetname() == ground and not pinned:
            best = None
            for step in (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.2, 1.5, 1.8, 2.0, 2.3, 2.6, 3.0):
                for k in range(32):
                    angle = k * math.pi / 16
                    target = (point[0] + step * math.cos(angle), point[1] + step * math.sin(angle))
                    if pad_gap(target)[0] >= VIA_PAD_EDGE - 1e-6 and clear_of_others(target, ground, skip=item):
                        best = target
                        break
                if best:
                    break
            if best:
                item.SetPosition(vec(best))
                moved.append({"from": [round(v, 3) for v in point], "to": [round(v, 3) for v in best], "gap_before": round(gap, 3)})
                continue
        via_pad_report.append({"net": item.GetNetname(), "at": [round(v, 3) for v in point], "gap_mm": round(gap, 3),
                               "pad": pad.GetParentFootprint().GetReference() + "." + pad.GetNumber(),
                               **({"pinned": params.get("pinned_why", "giữ nguyên theo tham số board")} if pinned else {})})

    # ---- H14: a branch that meets a track at 90 degrees joins it with a 45 degree piece instead ----
    tee_fixed, tee_left = [], []
    segments = [item for item in board.GetTracks() if item.GetClass() == "PCB_TRACK"]

    def ends(item):
        return ((pcbnew.ToMM(item.GetStart().x), pcbnew.ToMM(item.GetStart().y)), (pcbnew.ToMM(item.GetEnd().x), pcbnew.ToMM(item.GetEnd().y)))

    def on_segment(point, a, b, tolerance=1e-4):
        cross = (b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0])
        if abs(cross) > tolerance:
            return False
        return min(a[0], b[0]) - tolerance <= point[0] <= max(a[0], b[0]) + tolerance and min(a[1], b[1]) - tolerance <= point[1] <= max(a[1], b[1]) + tolerance

    def in_own_pad(point, net_name):
        return any(pad.GetNetname() == net_name and pad.HitTest(vec(point)) for pad in pad_list)

    def touches_own_pad(a, b, width, net_name, layer):
        """Đoạn a-b (rộng width) chạm đồng của một pad cùng net: một đoạn mới sinh ra (mảnh 45° của chạc, mẩu nối via đã trượt)
        mà chạm pad thì là lối vào pad sai (refkit.geometry: pad_entry grazes/diagonal), nên không được dùng."""
        shape = pcbnew.SHAPE_SEGMENT(vec(a), vec(b), mm(width))
        return any(pad.GetNetname() == net_name and pad.IsOnLayer(layer) and pad.GetEffectiveShape(layer).Collide(shape, 0) for pad in pad_list)

    def segment_clear(a, b, width, net_name, layer, skip):
        shape = pcbnew.SHAPE_SEGMENT(vec(a), vec(b), mm(width))      # không tạo PCB_TRACK rời: binding cũ sập khi huỷ vật thể rời
        for item in board.GetTracks():
            if item.m_Uuid.AsString() in skip or item.GetNetname() == net_name:
                continue
            item_layer = item.GetLayer() if item.GetClass() != "PCB_VIA" else layer
            if item.GetClass() != "PCB_VIA" and item.GetLayer() != layer:
                continue
            if item.GetEffectiveShape(item_layer).Collide(shape, mm(0.2)):
                return False
        for pad in pad_list:
            if pad.GetNetname() != net_name and pad.IsOnLayer(layer) and pad.GetEffectiveShape(layer).Collide(shape, mm(0.2)):
                return False
        return True

    # ---- H22 for signal vias: slide the via away from the pad; each track ending on it is extended along its own direction,
    # or gets a short piece in the move direction where that keeps a 135 degree bend. Kept only when every gap still holds. ----
    def slide_signal_via(entry):
        via = next((item for item in board.GetTracks() if item.GetClass() == "PCB_VIA"
                    and abs(pcbnew.ToMM(item.GetPosition().x) - entry["at"][0]) < 1e-3
                    and abs(pcbnew.ToMM(item.GetPosition().y) - entry["at"][1]) < 1e-3), None)
        if via is None:
            return None
        here = entry["at"]
        net_name = via.GetNetname()
        attached = []
        for item in board.GetTracks():
            if item.GetClass() != "PCB_TRACK" or item.GetNetname() != net_name:
                continue
            a = (pcbnew.ToMM(item.GetStart().x), pcbnew.ToMM(item.GetStart().y))
            b = (pcbnew.ToMM(item.GetEnd().x), pcbnew.ToMM(item.GetEnd().y))
            if math.dist(a, here) < 1e-3:
                attached.append((item, "start", b))
            elif math.dist(b, here) < 1e-3:
                attached.append((item, "end", a))
        if not attached:
            return None
        for step in (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5):
            for k in range(8):
                ux, uy = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
                target = (here[0] + ux * step, here[1] + uy * step)
                if pad_gap(target)[0] < VIA_PAD_EDGE - 1e-6 or not clear_of_others(target, net_name, skip=via):
                    continue
                plan_ok, edits = True, []
                for item, which, other in attached:
                    vx, vy = other[0] - here[0], other[1] - here[1]
                    length = math.hypot(vx, vy)
                    vx, vy = vx / length, vy / length
                    width = pcbnew.ToMM(item.GetWidth())
                    if abs(ux * vy - uy * vx) < 1e-6:                       # move along the track itself: stretch or shorten it
                        if math.dist(target, other) < MIN_PIECE:            # không để lại mẩu track ngắn (refkit.geometry: sliver)
                            plan_ok = False
                            break
                        if not segment_clear(target, other, width, net_name, item.GetLayer(), {item.m_Uuid.AsString(), via.m_Uuid.AsString()}):
                            plan_ok = False
                            break
                        edits.append(("move", item, which, None))
                    elif abs(ux * vx + uy * vy + 0.7071) < 0.01 or abs(ux * vx + uy * vy + 1) < 0.01:   # 135 degree bend at the old point
                        if step < MIN_PIECE or touches_own_pad(target, here, width, net_name, item.GetLayer()):
                            plan_ok = False
                            break
                        if not segment_clear(target, here, width, net_name, item.GetLayer(), {item.m_Uuid.AsString(), via.m_Uuid.AsString()}):
                            plan_ok = False
                            break
                        edits.append(("stub", item, which, width))
                    else:
                        plan_ok = False
                        break
                if not plan_ok:
                    continue
                via.SetPosition(vec(target))
                for kind, item, which, width in edits:
                    if kind == "move":
                        (item.SetStart if which == "start" else item.SetEnd)(vec(target))
                    else:
                        piece = pcbnew.PCB_TRACK(board)
                        piece.SetStart(vec(target))
                        piece.SetEnd(vec(here))
                        piece.SetWidth(item.GetWidth())
                        piece.SetLayer(item.GetLayer())
                        piece.SetNet(item.GetNet())
                        board.Add(piece)
                return target
        return None

    still_close = []
    for entry in via_pad_report:
        if entry["net"] == ground or entry.get("pinned"):
            still_close.append(entry)
            continue
        target = slide_signal_via(entry)
        if target is None:
            still_close.append(entry)
        else:
            moved.append({"from": entry["at"], "to": [round(v, 3) for v in target], "gap_before": entry["gap_mm"], "net": entry["net"]})
    via_pad_report[:] = still_close
    segments = [item for item in board.GetTracks() if item.GetClass() == "PCB_TRACK"]

    for branch in list(segments):
        a, b = ends(branch)
        for far, joint in ((a, b), (b, a)):
            if in_own_pad(joint, branch.GetNetname()):
                continue
            trunk = None
            for other in segments:
                if other is branch or other.GetNetname() != branch.GetNetname() or other.GetLayer() != branch.GetLayer():
                    continue
                c, d = ends(other)
                if on_segment(joint, c, d) and math.dist(joint, c) > 1e-3 and math.dist(joint, d) > 1e-3:
                    trunk = (other, c, d)
                    break
            length = math.dist(far, joint)
            if length < 1e-6:
                continue
            ux, uy = (joint[0] - far[0]) / length, (joint[1] - far[1]) / length
            pieces = []                                       # đoạn của trục: đoạn mà nút nằm giữa, hoặc hai đoạn thẳng hàng cùng dừng ở nút
            if trunk is not None:
                pieces = [trunk]
            else:
                touching = []
                for other in segments:
                    if other is branch or other.GetNetname() != branch.GetNetname() or other.GetLayer() != branch.GetLayer():
                        continue
                    c, d = ends(other)
                    if math.dist(c, joint) < 1e-3 or math.dist(d, joint) < 1e-3:
                        touching.append((other, c, d))
                if len(touching) == 2:
                    (o1, c1, d1), (o2, c2, d2) = touching
                    v1 = (d1[0] - c1[0], d1[1] - c1[1])
                    v2 = (d2[0] - c2[0], d2[1] - c2[1])
                    if abs(v1[0] * v2[1] - v1[1] * v2[0]) < 1e-6 * max(1e-9, math.hypot(*v1) * math.hypot(*v2)):
                        pieces = touching
            if not pieces:
                continue
            other, c, d = pieces[0]
            tl = math.dist(c, d)
            tx, ty = (d[0] - c[0]) / tl, (d[1] - c[1]) / tl
            if abs(ux * tx + uy * ty) > 0.02:
                continue                                       # not perpendicular
            width = pcbnew.ToMM(branch.GetWidth())
            done = False
            for size in (0.5, 0.35, 0.25, 0.2, 0.15):
                cut = min(size, length / 2)
                for sign in (1, -1):
                    bend = (joint[0] - ux * cut, joint[1] - uy * cut)
                    meet = (joint[0] + sign * tx * cut, joint[1] + sign * ty * cut)
                    host = next(((o, c2, d2) for o, c2, d2 in pieces if on_segment(meet, c2, d2) and min(math.dist(meet, c2), math.dist(meet, d2)) > 1e-3), None)
                    if host is None:
                        continue
                    skip_ids = {branch.m_Uuid.AsString()} | {o.m_Uuid.AsString() for o, _, _ in pieces}
                    if math.dist(far, bend) < MIN_PIECE or touches_own_pad(bend, meet, width, branch.GetNetname(), branch.GetLayer()):
                        continue                               # mảnh 45° sát pad (lối vào pad sai) hoặc nhánh còn một mẩu: thử cỡ cắt khác
                    if not segment_clear(bend, meet, width, branch.GetNetname(), branch.GetLayer(), skip_ids):
                        continue
                    if far == a:
                        branch.SetEnd(vec(bend))
                    else:
                        branch.SetStart(vec(bend))
                    piece = pcbnew.PCB_TRACK(board)
                    piece.SetStart(vec(bend))
                    piece.SetEnd(vec(meet))
                    piece.SetWidth(branch.GetWidth())
                    piece.SetLayer(branch.GetLayer())
                    piece.SetNet(branch.GetNet())
                    board.Add(piece)
                    segments.append(piece)
                    tee_fixed.append({"net": branch.GetNetname(), "at": [round(v, 3) for v in joint], "cut_mm": cut})
                    done = True
                    break
                if done:
                    break
            if not done:
                tee_left.append({"net": branch.GetNetname(), "at": [round(v, 3) for v in joint]})

    # ---- H21: even GND grid plus a row of vias along each pour ----
    gnd_layers = {zone.GetLayer() for zone in board.Zones() if zone.GetNetname() == ground}
    added = {"fence": 0, "grid": 0}
    width_mm, height_mm = plan["board"]["w"], plan["board"]["h"]
    grid = params.get("grid_mm", DEFAULT_GRID)
    if {pcbnew.F_Cu, pcbnew.B_Cu} <= gnd_layers and params.get("stitch", True):
        courtyards = []
        for footprint in board.GetFootprints():
            for layer in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
                yard = footprint.GetCourtyard(layer)
                if yard.OutlineCount():
                    courtyards.append(yard)
        others = [item for item in board.GetTracks() if item.GetNetname() != ground]
        vias = [(pcbnew.ToMM(item.GetPosition().x), pcbnew.ToMM(item.GetPosition().y)) for item in board.GetTracks() if item.GetClass() == "PCB_VIA"]
        other_zones = [(zone.Outline(), next((w for name, _, w, _, _, _ in pour_zones if name == zone.GetZoneName()), planner.ZONE_CLEARANCE))
                       for zone in board.Zones() if zone.GetNetname() != ground]

        def outlines_of(polyset):
            found = []
            for k in range(polyset.OutlineCount()):
                chain = polyset.Outline(k)
                found.append([(pcbnew.ToMM(chain.CPoint(i).x), pcbnew.ToMM(chain.CPoint(i).y)) for i in range(chain.PointCount())])
            return found

        def distance_to(point, rings):
            """0 khi điểm nằm trong một vòng, nếu không thì khoảng cách tới cạnh gần nhất (mm). Python thuần: hàm của KiCad
            SHAPE_POLY_SET.SquaredDistance làm sập tiến trình với vài outline vừa dựng."""
            best = 1e9
            for ring in rings:
                inside = False
                for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
                    if (y1 > point[1]) != (y2 > point[1]) and point[0] < (x2 - x1) * (point[1] - y1) / (y2 - y1) + x1:
                        inside = not inside
                    dx, dy = x2 - x1, y2 - y1
                    t = max(0.0, min(1.0, ((point[0] - x1) * dx + (point[1] - y1) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
                    best = min(best, math.hypot(point[0] - x1 - t * dx, point[1] - y1 - t * dy))
                if inside:
                    return 0.0
            return best

        courtyards = [outlines_of(yard) for yard in courtyards]
        gnd_rings = {layer: [ring for zone in board.Zones() if zone.GetNetname() == ground and zone.GetLayer() == layer
                             for ring in outlines_of(zone.Outline())] for layer in (pcbnew.F_Cu, pcbnew.B_Cu)}
        other_zones = [(outlines_of(outline), clearance) for outline, clearance in other_zones]

        def _deep_inside(point, ring, margin):
            """Điểm nằm trong vòng và cách mọi cạnh của nó ít nhất margin."""
            best = 1e9
            for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
                dx, dy = x2 - x1, y2 - y1
                t = max(0.0, min(1.0, ((point[0] - x1) * dx + (point[1] - y1) * dy) / (dx * dx + dy * dy))) if dx or dy else 0.0
                best = min(best, math.hypot(point[0] - x1 - t * dx, point[1] - y1 - t * dy))
            return best >= margin

        def free(point):
            x, y = point
            edge = 0.3 + radius
            if not (edge <= x <= width_mm - edge and edge <= y <= height_mm - edge):
                return False
            p = vec(point)
            if any(distance_to(point, yard) == 0 for yard in courtyards):
                return False
            for rings in gnd_rings.values():                  # via khâu chỉ có nghĩa khi cả hai lớp đều là đồng GND tại đó
                if not any(distance_to(point, [ring]) == 0 and _deep_inside(point, ring, radius + 0.3) for ring in rings):
                    return False
            if any(math.dist(point, v) < VIA_SPACING for v in vias):
                return False
            circle = pcbnew.SHAPE_CIRCLE(p, mm(radius))
            for pad in pad_list:
                if pad.GetEffectiveShape(pcbnew.F_Cu if pad.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu).Collide(circle, mm(VIA_PAD_EDGE)):
                    return False
            for item in others:
                layer = item.GetLayer() if item.GetClass() != "PCB_VIA" else pcbnew.F_Cu
                if item.GetEffectiveShape(layer).Collide(circle, mm(0.2)):
                    return False
            for rings, clearance in other_zones:
                if distance_to(point, rings) < clearance + radius:
                    return False
            return True

        def place(point, kind):
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(vec(point))
            via.SetViaType(pcbnew.VIATYPE_THROUGH)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            try:
                via.SetWidth(pcbnew.F_Cu, mm(VIA[0]))
            except TypeError:
                via.SetWidth(mm(VIA[0]))
            via.SetDrill(mm(VIA[1]))
            via.SetNet(nets[ground])
            board.Add(via)
            vias.append(point)
            added[kind] += 1

        for name, _, w, _, rings, _ in pour_zones:
            ring = polyset(rings)
            ring.Inflate(mm(w + radius + 0.03), pcbnew.CORNER_STRATEGY_CHAMFER_ALL_CORNERS, mm(0.005))
            for k in range(ring.OutlineCount()):
                outline = ring.Outline(k)
                points = [(pcbnew.ToMM(outline.CPoint(i).x), pcbnew.ToMM(outline.CPoint(i).y)) for i in range(outline.PointCount())]
                points.append(points[0])
                walked = 0.0
                for a, b in zip(points, points[1:]):
                    length = math.dist(a, b)
                    t = walked
                    while t < length:
                        point = (a[0] + (b[0] - a[0]) * t / length, a[1] + (b[1] - a[1]) * t / length)
                        if free(point):
                            place(point, "fence")
                        t += grid
                    walked = t - length
        y = grid / 2
        while y < height_mm:
            x = grid / 2
            while x < width_mm:
                for dx, dy in [(a, b) for a in (0, 0.3, -0.3, 0.6, -0.6) for b in (0, 0.3, -0.3, 0.6, -0.6)]:
                    point = (round(x + dx, 3), round(y + dy, 3))
                    if free(point):
                        place(point, "grid")
                        break
                x += grid
            y += grid

    pcbnew.SaveBoard(out_path, board, True)

    # ---- project file: one track width (H14); custom rules: H17 ----
    project_path = os.path.splitext(out_path)[0] + ".kicad_pro"
    with open(project_path, encoding="utf-8") as handle:
        project = json.load(handle)
    for net_class in project["net_settings"]["classes"]:
        if net_class["name"] != "DiffPair":
            net_class["track_width"] = seed
    with open(project_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(project, handle, indent=2)
    exempt_ground = " || ".join(f"B.NetName == '{name}'" for name in gnd_nets) or "B.NetName == 'GND'"
    lines = ["(version 1)",
             "# Sinh bởi refkit/rulebook.py; không sửa tay.",
             "# H17 (sổ luật 15/12): pour nguồn rộng w thì mọi trace, via, pad khác net cách nó ít nhất w.",
             "# Miễn: zone GND (Hải 15/12) và pad của chính linh kiện mà route nối vào (bước chân do footprint quyết định)."]
    # H31 (bổ sung 16/12): trong ô công suất của một bộ nguồn xung (các net khai trong tham số cell_nets: VIN, SW, BST, GND, VOUT
    # của chính bộ nguồn đó) các net công suất đứng sát nhau theo khe gia công, không theo w: vòng nóng phải nhỏ nhất có thể.
    # Mọi net KHÔNG thuộc ô (FB, EN, tín hiệu, nguồn khác) vẫn giữ w với pour của ô, nên H17 tự giữ chúng xa nút SW.
    cell = set(params.get("cell_nets", []))
    if cell:
        lines.append("# H31: ô công suất của bộ nguồn xung: " + ", ".join(sorted(cell)) + " miễn khe w với nhau (giữ khe gia công).")
    for name, net_name, w, refs, _, _ in pour_zones:
        exempt_pads = " || ".join(f"B.memberOfFootprint('{ref}')" for ref in refs) or "false"
        exempt_cell = " || ".join(f"B.NetName == '{other}'" for other in sorted(cell - {net_name})) if net_name in cell else ""
        lines += [f'(rule "H17_{name}"',
                  f"  (condition \"A.Type == 'Zone' && A.Name == '{name}' && !(B.Type == 'Zone' && ({exempt_ground})) && !(B.Type == 'Pad' && ({exempt_pads}))"
                  + (f" && !({exempt_cell})" if exempt_cell else "") + "\")",
                  f"  (constraint clearance (min {w:g}mm)))"]
    # Footprint bước nhỏ (LGA, QFN): khe giữa các pad của chính nó theo land pattern, không thấp hơn khả năng gia công (refkit/plan.py)
    clearance = max(values["clearance"] for values in {**planner.DEFAULT_CLASSES, **new_plan.get("net_classes", {})}.values())
    lines += planner.footprint_gap_rules(board, clearance, new_plan.get("rules", {}).get("fab_min_pad_gap", planner.FAB_MIN_CLEARANCE))
    with open(os.path.splitext(out_path)[0] + ".kicad_dru", "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")

    board = pcbnew.LoadBoard(out_path)               # nạp lại để zone filler đọc luật mới
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(out_path, board, True)
    # H20: pad GND dán chưa có via GND trong tầm (refkit/limits.json ground_house.tie_max_mm): công cụ đặt thêm via cạnh pad
    ties_added = place_ground_ties(out_path, ground) if params.get("tie_vias", True) else []
    if ties_added:
        board = pcbnew.LoadBoard(out_path)
    report = check(board, out_path, seed, pair_nets, pour_zones)
    report["gnd_tie_vias_added"] = ties_added
    # H30-H35 (bổ sung 16/12): bộ nguồn xung khai trong tham số "smps" được đo bằng refkit/smps.py (vòng nóng, nút SW, FB Kelvin, boot)
    smps_specs = params.get("smps")
    if smps_specs:
        from refkit import smps as smps_check
        measured = []
        for spec in (smps_specs if isinstance(smps_specs, list) else [smps_specs]):
            sw_w = max((w for _, net_name, w, _, _, _ in pour_zones if net_name == spec.get("sw_net")), default=planner.ZONE_CLEARANCE)
            measured.append(smps_check.check(board, spec, default_gap=sw_w))
        report["smps"] = measured
    result = {"topology": topo_id, "source_plan": os.path.relpath(plan_path, ROOT).replace("\\", "/"),
              "params": params, "seed_width_mm": seed,
              "pours": [{"zone": name, "net": net_name, "w_mm": w, "exempt_pads_of": refs, "layer": layer}
                        for name, net_name, w, refs, _, layer in pour_zones],
              "vias_added": added, "grid_mm": grid, "gnd_vias_moved_for_H22": moved, "tees_fixed": tee_fixed, "tees_not_fixed": tee_left, "vias_too_close_to_pad": via_pad_report, **report}
    with open(os.path.join(out_dir, "rulebook.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=1, ensure_ascii=False)
    return result


def check(board, out_path, seed, pair_nets, pour_zones, report_path=None):
    import pcbnew
    # H16 "không thắt cổ chai": KiCad không báo lỗi khi tự cắt pour cho đủ khe; đo đồng thật so với đồng thiết kế
    pinched = []
    names = {name: layer for name, _, _, _, _, layer in pour_zones}
    for zone in board.Zones():
        if zone.GetZoneName() in names:
            layer = pcbnew.F_Cu if names[zone.GetZoneName()] == "F.Cu" else pcbnew.B_Cu
            drawn = zone.Outline().Area()
            filled = zone.GetFilledPolysList(layer)
            # phần thiếu = đồng thiết kế - đồng thật; trừ tiếp đồng cùng net của zone khác và của pad (zone cùng net priority cao hơn
            # lấy phần chồng lên nhau, pad cùng net tự nó là đồng): chỉ phần còn lại mới là chỗ bị thắt
            missing = pcbnew.SHAPE_POLY_SET(zone.Outline())
            missing.BooleanSubtract(filled)
            same = pcbnew.SHAPE_POLY_SET()
            for other in board.Zones():
                if other.GetNetname() == zone.GetNetname() and other.GetZoneName() != zone.GetZoneName() and other.IsOnLayer(layer):
                    same.BooleanAdd(other.GetFilledPolysList(layer))
            for footprint in board.GetFootprints():
                for pad in footprint.Pads():
                    if pad.GetNetname() == zone.GetNetname() and pad.IsOnLayer(layer):
                        pad.TransformShapeToPolygon(same, layer, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
            missing.BooleanSubtract(same)
            ratio = 1.0 - missing.Area() / drawn if drawn else 0.0
            if ratio < 0.97:
                spots = []
                for k in range(missing.OutlineCount()):
                    if missing.Outline(k).Area() > 1e10:          # bỏ mảnh vụn dưới 0,01 mm2
                        box = missing.Outline(k).BBox()
                        spots.append([round(pcbnew.ToMM(v), 2) for v in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())])
                pinched.append({"zone": zone.GetZoneName(), "fill_ratio": round(ratio, 3), "pieces": filled.OutlineCount(),
                                "drawn_outlines": zone.Outline().OutlineCount(), "missing_at": spots})
    segments = [item for item in board.GetTracks() if item.GetClass() == "PCB_TRACK"]
    widths = sorted({round(pcbnew.ToMM(item.GetWidth()), 4) for item in segments if item.GetNetname() not in pair_nets})
    # chạc có góc 90 độ: tại một nút (đầu đoạn, hoặc đầu đoạn nằm giữa đoạn khác) có >= 3 nhánh cùng net và hai nhánh vuông góc
    by_net = {}
    for item in segments:
        a = (round(pcbnew.ToMM(item.GetStart().x), 3), round(pcbnew.ToMM(item.GetStart().y), 3))
        b = (round(pcbnew.ToMM(item.GetEnd().x), 3), round(pcbnew.ToMM(item.GetEnd().y), 3))
        if a != b:
            by_net.setdefault((item.GetNetname(), item.GetLayer()), []).append((a, b))
    tees = []
    for (net_name, _), pieces in by_net.items():
        nodes = {}
        for a, b in pieces:
            nodes.setdefault(a, []).append(b)
            nodes.setdefault(b, []).append(a)
        for a, b in pieces:                                   # đầu đoạn nằm giữa một đoạn khác: đoạn đó góp hai nhánh
            for point in list(nodes):
                if point in (a, b):
                    continue
                cross = (b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0])
                if abs(cross) < 1e-6 and min(a[0], b[0]) - 1e-6 <= point[0] <= max(a[0], b[0]) + 1e-6 \
                        and min(a[1], b[1]) - 1e-6 <= point[1] <= max(a[1], b[1]) + 1e-6:
                    nodes[point] += [a, b]
        for point, ends in nodes.items():
            if len(ends) < 3:
                continue
            # nút nằm trong pad cùng net là nhiều đường cùng vào một pad (nút chung tại pad), không phải chạc trên track
            if any(pad.GetNetname() == net_name and pad.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(point[0]), pcbnew.FromMM(point[1])))
                   for footprint in board.GetFootprints() for pad in footprint.Pads()):
                continue
            directions = []
            for end in ends:
                dx, dy = end[0] - point[0], end[1] - point[1]
                length = math.hypot(dx, dy)
                if length > 1e-9:
                    directions.append((dx / length, dy / length))
            # chạc 90°: hai nhánh thẳng hàng (một trục đi qua) và một nhánh vuông góc với trục. Chữ Y mà mỗi nhánh lệch trục 45° (135° với trục) không tính.
            straight = [(u, v) for i, u in enumerate(directions) for v in directions[i + 1:] if u[0] * v[0] + u[1] * v[1] < -0.999]
            if any(abs(w[0] * u[0] + w[1] * u[1]) < 0.02 for u, v in straight for w in directions if w is not u and w is not v):
                tees.append({"net": net_name, "at": list(point)})
    report_path = report_path or os.path.join(os.path.dirname(out_path), "drc.json")
    for attempt in range(2):                          # kicad-cli đôi khi treo ở lần chạy đầu khi KiCad khác đang bận: chạy lại một lần
        try:
            subprocess.run([KICAD_CLI, "pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors", "--output", report_path, out_path],
                           capture_output=True, text=True, timeout=300)
            break
        except subprocess.TimeoutExpired:
            if attempt:
                raise
    with open(report_path, encoding="utf-8") as handle:
        drc = json.load(handle)
    kinds = {}
    for violation in drc.get("violations", []):
        key = violation["severity"] + ":" + violation["type"]
        kinds[key] = kinds.get(key, 0) + 1
    errors = [{"type": v["type"], "items": [item["description"] for item in v.get("items", [])]}
              for v in drc.get("violations", []) if v["severity"] == "error"]
    return {"track_widths_mm": widths, "tees_90": tees, "pours_pinched": pinched,
            "drc": {"errors": len(errors), "unconnected": len(drc.get("unconnected_items", [])),
            "by_kind": kinds, "first_errors": errors[:12]}}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--topo", action="append", default=[])
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    with open(PARAMS, encoding="utf-8") as handle:
        table = json.load(handle)["boards"]
    components, topologies = planner.load_dataset()
    # --all: mọi bài đang dùng (bài có trường "retired" trong dataset đã rút khỏi bộ, xem tools/build_dataset.py RETIRED)
    chosen = sorted(name for name in table if "retired" not in topologies.get(name, {})) if args.all else args.topo
    summary = []
    for topo_id in chosen:
        try:
            result = run(topo_id, table[topo_id], components, topologies)
        except Exception as error:                   # một bài hỏng không chặn các bài sau; lỗi được in ra để sửa
            print(json.dumps({"topo": topo_id, "error": repr(error)[:300]}, ensure_ascii=False), flush=True)
            continue
        summary.append({"topo": topo_id, "widths": result["track_widths_mm"], "pours": [(p["net"], p["w_mm"]) for p in result["pours"]],
                        "pinched": [(p["zone"], p["fill_ratio"], p["pieces"]) for p in result["pours_pinched"]],
                        "drc_errors": result["drc"]["errors"], "unconnected": result["drc"]["unconnected"], "tees_90": len(result["tees_90"]),
                        "via_pad": len(result["vias_too_close_to_pad"]), "vias_added": result["vias_added"]})
        if result.get("smps"):
            summary[-1]["smps"] = [{"name": item["name"], "ok": item["ok"], "loop_mm2": item.get("hot_loop", {}).get("area_mm2"),
                                    "problems": item["problems"][:3]} for item in result["smps"]]
        print(json.dumps(summary[-1], ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
