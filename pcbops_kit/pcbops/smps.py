#!/usr/bin/env python3
"""Phép kiểm hình học cho bộ nguồn xung (SMPS) trên một board KiCad đã fill zone (bản sao độc lập của refkit/smps.py trong repo Training).

    run.cmd ops.json        với mục "smps" trong spec: chạy sau khi pcbops fill zone, kết quả ở result["smps"]
    run.cmd-python -m pcbops.smps board.kicad_pcb spec.json      chỉ đo, in JSON

refkit/rulebook.py gọi check() cho mọi bài có mục "smps" trong refkit/rulebook_params.json (một dict hoặc một list dict, mỗi bộ
nguồn một mục). Đây là phép ĐO theo sổ luật H30-H35 (bổ sung 16/12/2026); ngưỡng là tham số của từng board, không có số cố định:

  hot_loop   ["C3.1", "U1.3", "U1.1", "C3.2"]   các pad theo thứ tự đi quanh vòng dòng nóng, cạnh cuối khép về pad đầu.
             Hai pad liên tiếp cùng net là cạnh ĐỒNG: phải nối nhau bằng đồng của một lớp (layer, mặc định F.Cu), không qua via.
             Hai pad liên tiếp khác net phải cùng một linh kiện (đi xuyên qua linh kiện: tụ, FET trong IC, diode).
             Đo: diện tích đa giác nối tâm pad (mm2), chu vi, và từng cạnh đồng có khép trên một lớp hay không.
  sw_net     "SW"      nút chuyển mạch: số via, diện tích đồng ngoài pad trên từng lớp (càng nhỏ càng tốt, đủ cho dòng).
  inductor   "L1"      courtyard của cuộn cảm: net yên tĩnh không được có đồng chồng lên (cả hai lớp).
  quiet_nets ["FB", "EN_BUCK"]   khoảng cách nhỏ nhất tới đồng SW (cùng lớp) và có chồng lên SW ở lớp kia không.
  noise_gap_mm 0.8     ngưỡng khoảng cách của net yên tĩnh tới đồng SW; mặc định = bề rộng pour SW lớn nhất của board (H17).
  fb         {"pin": "U1.4", "top": "R1.1", "sense": "C6.1"}
             nút FB: khoảng cách xa nhất từ chân FB tới các pad cùng net (phân áp phải đứng sát chân);
             Kelvin: từ pad "top" của phân áp tới pad "sense" (tụ ra) có một đường TRACK riêng (không tính zone) và đường đó
             không chạm pad nào khác của cùng net (không lấy áp ở chân cuộn cảm hay giữa đường tải).
  boot       {"pads": ["C4.1", "C4.2"], "pins": ["U1.6", "L1.1"]}   tổng khoảng cách tâm pad tụ boot tới hai chân của nó.
"""
import json
import math
import sys

LAYERS = ("F.Cu", "B.Cu")


def _mm(value):
    import pcbnew
    return pcbnew.ToMM(value)


def _rings(polyset):
    out = []
    for k in range(polyset.OutlineCount()):
        chain = polyset.Outline(k)
        out.append([(_mm(chain.CPoint(i).x), _mm(chain.CPoint(i).y)) for i in range(chain.PointCount())])
    return out


def _inside(point, ring):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > point[1]) != (y2 > point[1]) and point[0] < (x2 - x1) * (point[1] - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def _seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _ring_gap(ring_a, ring_b):
    """Khoảng cách nhỏ nhất giữa hai đa giác (0 khi chồng nhau)."""
    if any(_inside(p, ring_b) for p in ring_a[:1]) or any(_inside(p, ring_a) for p in ring_b[:1]):
        return 0.0
    best = 1e9
    for p in ring_a:
        for a, b in zip(ring_b, ring_b[1:] + ring_b[:1]):
            best = min(best, _seg_dist(p, a, b))
    for p in ring_b:
        for a, b in zip(ring_a, ring_a[1:] + ring_a[:1]):
            best = min(best, _seg_dist(p, a, b))
    return best


def _shoelace(points):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))) / 2.0


class _Board:
    def __init__(self, board):
        import pcbnew
        self.pcbnew = pcbnew
        self.board = board
        self.layer_id = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
        self.pads = {}
        for footprint in board.GetFootprints():
            for pad in footprint.Pads():
                self.pads.setdefault(f"{footprint.GetReference()}.{pad.GetNumber()}", []).append(pad)
        self.footprints = {footprint.GetReference(): footprint for footprint in board.GetFootprints()}

    def pad(self, key):
        found = self.pads.get(key)
        if not found:
            raise KeyError(f"không có pad {key}")
        return found[0]

    def centre(self, key):
        pad = self.pad(key)
        return (_mm(pad.GetPosition().x), _mm(pad.GetPosition().y))

    def copper(self, net, layer, pads=True, tracks=True, zones=True, vias=True):
        """Các đa giác đồng của một net trên một lớp (hợp lại, mỗi vòng ngoài một đa giác)."""
        pcbnew = self.pcbnew
        lid = self.layer_id[layer]
        poly = pcbnew.SHAPE_POLY_SET()
        error = pcbnew.FromMM(0.005)
        if pads:
            for footprint in self.board.GetFootprints():
                for pad in footprint.Pads():
                    if pad.GetNetname() == net and pad.IsOnLayer(lid):
                        pad.TransformShapeToPolygon(poly, lid, 0, error, pcbnew.ERROR_INSIDE)
        for item in self.board.GetTracks():
            if item.GetNetname() != net:
                continue
            is_via = item.GetClass() == "PCB_VIA"
            if (is_via and vias) or (not is_via and tracks and item.GetLayer() == lid):
                item.TransformShapeToPolygon(poly, lid, 0, error, pcbnew.ERROR_INSIDE)
        if zones:
            for zone in self.board.Zones():
                if zone.GetNetname() == net and zone.IsOnLayer(lid):
                    poly.BooleanAdd(zone.GetFilledPolysList(lid))
        poly.Simplify()
        return poly

    def area(self, polyset):
        return polyset.Area() / 1e12


def _connected_on_layer(model, net, layer, key_a, key_b):
    rings = _rings(model.copper(net, layer))
    a, b = model.centre(key_a), model.centre(key_b)
    return any(_inside(a, ring) and _inside(b, ring) for ring in rings)


def _track_path(model, net, start_key, end_key):
    """Đường đi chỉ bằng track/via của `net` từ pad start tới pad end. Trả (độ dài mm, danh sách pad cùng net bị chạm giữa đường)."""
    pcbnew = model.pcbnew
    start_pad, end_pad = model.pad(start_key), model.pad(end_key)
    graph = {}
    via_points = set()

    def node(point):
        return (round(point[0], 3), round(point[1], 3))

    for item in model.board.GetTracks():
        if item.GetNetname() != net:
            continue
        if item.GetClass() == "PCB_VIA":
            via_points.add(node((_mm(item.GetPosition().x), _mm(item.GetPosition().y))))
            continue
        a = node((_mm(item.GetStart().x), _mm(item.GetStart().y)))
        b = node((_mm(item.GetEnd().x), _mm(item.GetEnd().y)))
        length = math.dist(a, b)
        graph.setdefault(a, []).append((b, length))
        graph.setdefault(b, []).append((a, length))
    # nút nằm trên đoạn khác (chạc chữ T) nối vào đoạn đó
    nodes = list(graph)
    for point in nodes:
        for other, edges in list(graph.items()):
            for target, length in list(edges):
                if point in (other, target):
                    continue
                if _seg_dist(point, other, target) < 1e-3:
                    graph[point].append((other, math.dist(point, other)))
                    graph[point].append((target, math.dist(point, target)))
                    graph[other].append((point, math.dist(point, other)))
                    graph[target].append((point, math.dist(point, target)))

    def in_pad(point, pad):
        return pad.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(point[0]), pcbnew.FromMM(point[1])))

    starts = [point for point in graph if in_pad(point, start_pad)]
    goals = {point for point in graph if in_pad(point, end_pad)}
    if not starts or not goals:
        return None, []
    same_net_pads = [pad for pads in model.pads.values() for pad in pads if pad.GetNetname() == net and pad not in (start_pad, end_pad)]
    best = {point: 0.0 for point in starts}
    previous = {}
    queue = sorted((0.0, point) for point in starts)
    import heapq
    heapq.heapify(queue)
    reached = None
    while queue:
        distance, point = heapq.heappop(queue)
        if distance > best.get(point, 1e18) + 1e-9:
            continue
        if point in goals:
            reached = point
            break
        for target, length in graph.get(point, []):
            candidate = distance + length
            if candidate < best.get(target, 1e18) - 1e-9:
                best[target] = candidate
                previous[target] = point
                heapq.heappush(queue, (candidate, target))
    if reached is None:
        return None, []
    path = [reached]
    while path[-1] in previous:
        path.append(previous[path[-1]])
    touched = sorted({f"{pad.GetParentFootprint().GetReference()}.{pad.GetNumber()}" for point in path for pad in same_net_pads if in_pad(point, pad)})
    return round(best[reached], 3), touched


def check(board, spec, default_gap=None):
    """Đo một bộ nguồn xung theo `spec` (xem docstring của module). Trả dict kết quả; khoá "ok" tổng hợp các điều bắt buộc."""
    model = _Board(board)
    layer = spec.get("layer", "F.Cu")
    result = {"name": spec.get("name", spec.get("kind", "smps")), "kind": spec.get("kind"), "problems": []}

    loop = spec.get("hot_loop") or []
    if loop:
        centres = [model.centre(key) for key in loop]
        edges = []
        for index, key in enumerate(loop):
            other = loop[(index + 1) % len(loop)]
            net_a, net_b = model.pad(key).GetNetname(), model.pad(other).GetNetname()
            if net_a == net_b:
                closed = _connected_on_layer(model, net_a, layer, key, other)
                edges.append({"from": key, "to": other, "net": net_a, "kind": "copper", "same_layer": closed})
                if not closed:
                    result["problems"].append(f"vòng nóng: {key} -> {other} ({net_a}) không khép trên {layer} (đi qua via hoặc hở)")
            elif key.split(".")[0] == other.split(".")[0]:
                edges.append({"from": key, "to": other, "kind": "part"})
            else:
                edges.append({"from": key, "to": other, "kind": "invalid"})
                result["problems"].append(f"vòng nóng: {key} -> {other} khác net và khác linh kiện (spec sai)")
        perimeter = sum(math.dist(a, b) for a, b in zip(centres, centres[1:] + centres[:1]))
        result["hot_loop"] = {"pads": loop, "area_mm2": round(_shoelace(centres), 3), "perimeter_mm": round(perimeter, 3), "edges": edges,
                              "closed_on_layer": all(edge.get("same_layer", True) for edge in edges if edge["kind"] == "copper")}

    sw = spec.get("sw_net")
    sw_rings = {}
    if sw:
        vias = [item for item in board.GetTracks() if item.GetClass() == "PCB_VIA" and item.GetNetname() == sw]
        copper = {name: round(model.area(model.copper(sw, name, pads=False, vias=False)), 3) for name in LAYERS}
        sw_rings = {name: _rings(model.copper(sw, name)) for name in LAYERS}
        result["sw"] = {"net": sw, "vias": len(vias), "copper_outside_pads_mm2": copper,
                        "layers_with_copper": [name for name in LAYERS if copper[name] > 1e-6]}
        if spec.get("max_sw_vias") is not None and len(vias) > spec["max_sw_vias"]:
            result["problems"].append(f"nút SW có {len(vias)} via, quá {spec['max_sw_vias']} của board")

    gap_limit = spec.get("noise_gap_mm", default_gap if default_gap is not None else 0.5)
    yard = []
    if spec.get("inductor"):
        footprint = model.footprints[spec["inductor"]]
        for yard_layer in (model.pcbnew.F_CrtYd, model.pcbnew.B_CrtYd):
            yard += _rings(footprint.GetCourtyard(yard_layer))
    quiet_report = []
    for net in spec.get("quiet_nets", []):
        rings = {name: _rings(model.copper(net, name)) for name in LAYERS}
        same = [_ring_gap(a, b) for name in LAYERS for a in rings[name] for b in sw_rings.get(name, [])]
        cross = [_ring_gap(a, b) for name, other in (("F.Cu", "B.Cu"), ("B.Cu", "F.Cu")) for a in rings[name] for b in sw_rings.get(other, [])]
        under = any(_ring_gap(a, y) == 0.0 for name in LAYERS for a in rings[name] for y in yard)
        entry = {"net": net, "min_gap_to_sw_mm": round(min(same), 3) if same else None,
                 "overlaps_sw_other_layer": bool(cross) and min(cross) == 0.0, "under_inductor": under}
        entry["ok"] = (entry["min_gap_to_sw_mm"] is None or entry["min_gap_to_sw_mm"] >= gap_limit - 1e-6) \
            and not entry["overlaps_sw_other_layer"] and not under
        if not entry["ok"]:
            result["problems"].append(f"net yên tĩnh {net}: cách SW {entry['min_gap_to_sw_mm']} mm (ngưỡng {gap_limit}), "
                                      f"chồng SW lớp kia {entry['overlaps_sw_other_layer']}, dưới cuộn cảm {under}")
        quiet_report.append(entry)
    if quiet_report:
        result["quiet"] = {"noise_gap_mm": gap_limit, "nets": quiet_report}

    fb = spec.get("fb")
    if fb:
        pin = model.pad(fb["pin"])
        net = pin.GetNetname()
        node_pads = [key for key, pads in model.pads.items() for pad in pads if pad.GetNetname() == net and key != fb["pin"]]
        span = max((math.dist(model.centre(fb["pin"]), model.centre(key)) for key in node_pads), default=0.0)
        report = {"net": net, "node_pads": sorted(set(node_pads)), "node_span_mm": round(span, 3)}
        if fb.get("top") and fb.get("sense"):
            sense_net = model.pad(fb["sense"]).GetNetname()
            length, touched = _track_path(model, sense_net, fb["top"], fb["sense"])
            report.update({"sense_net": sense_net, "sense_track_mm": length, "touches_other_pads": touched,
                           "kelvin": length is not None and not touched})
            if not report["kelvin"]:
                result["problems"].append(f"FB: đường cảm biến {fb['top']} -> {fb['sense']} không riêng (độ dài {length}, chạm {touched})")
        if fb.get("max_span_mm") is not None and span > fb["max_span_mm"]:
            result["problems"].append(f"FB: phân áp cách chân FB {span:.2f} mm, quá {fb['max_span_mm']}")
        result["fb"] = report

    boot = spec.get("boot")
    if boot:
        pads, pins = boot["pads"], boot["pins"]
        span = math.dist(model.centre(pads[0]), model.centre(pins[0])) + math.dist(model.centre(pads[1]), model.centre(pins[1]))
        result["boot"] = {"pads": pads, "pins": pins, "span_mm": round(span, 3)}

    result["ok"] = not result["problems"]
    return result


def main():
    import pcbnew
    board = pcbnew.LoadBoard(sys.argv[1])
    with open(sys.argv[2], encoding="utf-8") as handle:
        specs = json.load(handle)
    specs = specs if isinstance(specs, list) else [specs]
    print(json.dumps([check(board, spec) for spec in specs], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
