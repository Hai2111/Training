#!/usr/bin/env python3
"""Tạo board HỎNG CÓ CHỦ Ý từ một board đúng: đề bài L4 (tự sửa) và phép thử cho chính bộ chấm.

    python -m refkit.mutate --pcb refdesigns/T10_ldo_ap2112k/board.kicad_pcb --kind far_satellite --ref C1 --out broken.kicad_pcb
    python -m refkit.mutate --list

Chỉ sửa văn bản S-expression (Python thuần). Board hỏng mở được bằng KiCad; zone fill và DRC
cũ không còn đúng với nó, và đó cũng là một phần của bài: phải fill và chạy DRC lại.
"""
import argparse
import copy
import math
import os
import sys
import uuid

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import sexpr


def _footprint(tree, ref):
    for node in sexpr.children(tree, "footprint"):
        for prop in sexpr.children(node, "property"):
            if prop[1] == "Reference" and prop[2] == ref:
                return node
    raise SystemExit(f"không có footprint {ref}")


def _net_name(node):
    net = sexpr.child(node, "net")
    return None if net is None else str(net[-1])


def far_satellite(tree, ref, distance=6.0, **_):
    """Dời linh kiện ra xa `distance` mm theo trục X: vệ tinh rời pad đích, track cũ hở đầu."""
    at = sexpr.child(_footprint(tree, ref), "at")
    at[1] = f"{float(at[1]) + distance:g}"


def flipped_satellite(tree, ref, **_):
    """Xoay linh kiện 180° tại chỗ: pad cùng net quay ra xa pad đích."""
    node = _footprint(tree, ref)
    for at in [sexpr.child(node, "at")] + [sexpr.child(pad, "at") for pad in sexpr.children(node, "pad")]:
        angle = (float(at[3]) if len(at) > 3 else 0.0) + 180.0       # toạ độ pad nằm trong hệ footprint nên giữ nguyên; góc pad trong file là góc tuyệt đối
        del at[3:]
        at.append(f"{angle % 360:g}")


def overlap(tree, ref, onto=None, **_):
    """Đặt linh kiện `ref` chồng lên linh kiện `onto`."""
    target = sexpr.child(_footprint(tree, onto), "at")
    at = sexpr.child(_footprint(tree, ref), "at")
    at[1], at[2] = target[1], target[2]


def drop_net_tracks(tree, net, **_):
    """Xoá mọi track và via của một net: net đó thành chưa đi dây."""
    tree[:] = [node for node in tree if not (isinstance(node, list) and node and node[0] in ("segment", "via", "arc") and _net_name(node) == net)]


def thin_track(tree, net, width=0.12, **_):
    """Thu mọi track của một net xuống dưới bề rộng tối thiểu."""
    for node in sexpr.children(tree, "segment"):
        if _net_name(node) == net:
            sexpr.child(node, "width")[1] = f"{width:g}"


def swap_pad_nets(tree, ref, **_):
    """Đổi net giữa hai pad đầu tiên của một linh kiện: netlist không còn khớp topology."""
    pads = [pad for pad in sexpr.children(_footprint(tree, ref), "pad") if sexpr.child(pad, "net") is not None][:2]
    if len(pads) < 2:
        raise SystemExit(f"{ref} không đủ hai pad có net")
    first, second = sexpr.child(pads[0], "net"), sexpr.child(pads[1], "net")
    first[1:], second[1:] = second[1:], first[1:]


def remove_part(tree, ref, **_):
    """Xoá hẳn một linh kiện."""
    tree.remove(_footprint(tree, ref))


def remove_zones(tree, **_):
    """Xoá mọi zone: mất mặt GND."""
    tree[:] = [node for node in tree if not (isinstance(node, list) and node and node[0] == "zone")]


def skew_vertex(tree, net, dx=0.15, dy=0.1, **_):
    """Dời một điểm gập của net đi (dx, dy) mm: hai đoạn gặp nhau ở đó vẫn nối liền nhưng lệch khỏi bội số 45°."""
    ends = {}
    for node in sexpr.children(tree, "segment"):
        if _net_name(node) != net:
            continue
        for name in ("start", "end"):
            point = sexpr.child(node, name)
            ends.setdefault((point[1], point[2]), []).append(point)
    shared = next((points for points in ends.values() if len(points) == 2), None)
    if shared is None:
        raise SystemExit(f"net {net} không có điểm gập nào chung cho đúng hai đoạn")
    for point in shared:
        point[1], point[2] = f"{float(point[1]) + dx:g}", f"{float(point[2]) + dy:g}"


def _number(value):
    return f"{value:.4f}".rstrip("0").rstrip(".")


def _lead(tree, source, net):
    """Đoạn thẳng dài nhất của `net` kết thúc ở tâm một pad dán chữ nhật cùng net và đi vào pad theo trục pad.

    Trả về (nút segment trong cây, đầu ngoài P, tâm pad C, hướng đơn vị u từ P tới C, pháp tuyến n, khoảng e từ tâm tới mép pad theo u).
    """
    from refkit import board as model
    board = model.Board(source)
    best = None
    for segment in board.segments:
        if segment["kind"] != "segment" or segment["net"] != net:
            continue
        for inner, outer in ((segment["a"], segment["b"]), (segment["b"], segment["a"])):
            length = math.dist(inner, outer)
            for pad in board.pads():
                if pad.net != net or pad.through or pad.shape in ("circle", "oval") or not pad.on_layer(segment["layer"]):
                    continue
                if math.dist(pad.at, inner) > 0.01 or pad.contains(outer):
                    continue
                unit = ((inner[0] - outer[0]) / length, (inner[1] - outer[1]) / length)
                local = model.rotate(unit[0], unit[1], -pad.angle)
                if min(abs(local[0]), abs(local[1])) > 1e-3:
                    continue
                reach = pad.size[0] / 2 if abs(local[0]) > abs(local[1]) else pad.size[1] / 2
                if length >= 2 * reach + 0.9 and (best is None or length > best[0]):
                    best = (length, outer, inner, unit, (-unit[1], unit[0]), reach)
    if best is None:
        raise SystemExit(f"net {net} không có đoạn thẳng nào đủ dài đi vào tâm một pad dán chữ nhật theo trục pad")
    _, outer, inner, unit, normal, reach = best
    for node in sexpr.children(tree, "segment"):
        if _net_name(node) != net:
            continue
        ends = (tuple(sexpr.numbers(node, "start")), tuple(sexpr.numbers(node, "end")))
        if all(min(math.dist(point, end) for end in ends) < 1e-4 for point in (outer, inner)):
            return node, outer, inner, unit, normal, reach
    raise SystemExit(f"không tìm thấy nút segment của net {net} trong cây")


def _step(point, *moves):
    """point + tổng (vectơ * hệ số) của từng cặp trong moves."""
    x, y = point
    for (dx, dy), factor in moves:
        x, y = x + dx * factor, y + dy * factor
    return (x, y)


def _replace(tree, node, points):
    """Thay một nút segment bằng chuỗi đoạn đi qua `points` (cùng net, lớp, bề rộng; uuid mới)."""
    index = next(position for position, item in enumerate(tree) if item is node)
    pieces = []
    for start, end in zip(points, points[1:]):
        piece = copy.deepcopy(node)
        sexpr.child(piece, "start")[1:] = [_number(start[0]), _number(start[1])]
        sexpr.child(piece, "end")[1:] = [_number(end[0]), _number(end[1])]
        identity = sexpr.child(piece, "uuid")
        if identity is not None:
            identity[1] = sexpr.Str(str(uuid.uuid4()))
        pieces.append(piece)
    tree[index:index + 1] = pieces


def diagonal_entry(tree, net, _source=None, **_):
    """Cho track của một net vào pad bằng một đoạn chéo 45° thay cho đoạn thẳng theo trục pad (các chỗ gập khác vẫn là 45°)."""
    node, outer, inner, unit, normal, reach = _lead(tree, _source, net)
    side, run = reach + 0.15, 0.2
    first = _step(inner, (unit, -(2 * side + run)))
    second = _step(first, (unit, side), (normal, side))
    third = _step(second, (unit, run))
    _replace(tree, node, [outer, first, second, third, inner])


def off_axis_entry(tree, net, shift=0.15, _source=None, **_):
    """Dời cả đoạn track vào pad sang ngang `shift` mm: vẫn vuông góc với mép pad nhưng lệch khỏi trục pad."""
    node, outer, inner, unit, normal, reach = _lead(tree, _source, net)
    _replace(tree, node, [_step(outer, (normal, shift)), _step(inner, (normal, shift))])


def bend_at_pad(tree, net, gap=0.05, _source=None, **_):
    """Đặt một chỗ gập 45° cách mép pad `gap` mm: track vẫn vào pad đúng trục nhưng đồng của đoạn chéo lấn vào pad."""
    node, outer, inner, unit, normal, reach = _lead(tree, _source, net)
    side, run = 0.3, 0.2
    bend = _step(inner, (unit, -(reach + gap)))
    first = _step(bend, (unit, -(2 * side + run)))
    second = _step(first, (unit, side), (normal, side))
    third = _step(second, (unit, run))
    _replace(tree, node, [outer, first, second, third, bend, inner])


def via_at_pad(tree, net, gap=0.04, size=0.6, drill=0.3, _source=None, **_):
    """Đặt một via trên đoạn track vào pad, đồng của via cách mép pad `gap` mm (không đủ chỗ cho dải solder mask)."""
    node, outer, inner, unit, normal, reach = _lead(tree, _source, net)
    at = _step(inner, (unit, -(reach + size / 2 + gap)))
    via = ["via", ["at", _number(at[0]), _number(at[1])], ["size", _number(size)], ["drill", _number(drill)],
           ["layers", sexpr.Str("F.Cu"), sexpr.Str("B.Cu")], copy.deepcopy(sexpr.child(node, "net")), ["uuid", sexpr.Str(str(uuid.uuid4()))]]
    tree.insert(next(position for position, item in enumerate(tree) if item is node) + 1, via)


def _ground_pad(source, ref):
    """(board, pad GND dán đầu tiên của `ref`, via cùng net gần mép pad đó nhất)."""
    from refkit import board as model
    from refkit import ground
    board = model.Board(source)
    nets = ground.ground_nets(board)
    pad = next((item for item in board.pads() if item.name.split(".")[0] == ref and item.net in nets and not item.through), None)
    if pad is None:
        raise SystemExit(f"{ref} không có pad GND dán nào")
    vias = [via for via in board.vias if via["net"] == pad.net]
    if not vias:
        raise SystemExit(f"net {pad.net} không có via nào")
    return board, pad, min(vias, key=lambda via: ground.edge_distance(pad, via["at"]))


def drop_ground_via(tree, ref, _source=None, **_):
    """Xoá via GND nằm cạnh pad GND của linh kiện `ref`: pad vẫn nằm trên vùng đổ đồng nhưng via gần nhất giờ ở xa."""
    _, pad, via = _ground_pad(_source, ref)
    for node in sexpr.children(tree, "via"):
        if _net_name(node) == pad.net and math.dist(sexpr.numbers(node, "at")[:2], via["at"]) < 1e-4:
            tree.remove(node)
            return
    raise SystemExit(f"không tìm thấy nút via tại {via['at']}")


def ground_track(tree, ref, width=0.25, _source=None, **_):
    """Nối pad GND của linh kiện `ref` với via GND gần nhất bằng một track: board vẫn đúng điện, nhưng pad GND đã bị đi dây."""
    _, pad, via = _ground_pad(_source, ref)
    layer = next(name for name in pad.layers if name.endswith(".Cu"))
    net = next(copy.deepcopy(sexpr.child(node, "net")) for node in sexpr.children(tree, "via") if _net_name(node) == pad.net)
    tree.append(["segment", ["start", _number(pad.at[0]), _number(pad.at[1])], ["end", _number(via["at"][0]), _number(via["at"][1])],
                 ["width", _number(width)], ["layer", sexpr.Str(layer)], net, ["uuid", sexpr.Str(str(uuid.uuid4()))]])


def track_under_part(tree, ref, net, width=0.2, overhang=0.6, layer=None, _source=None, **_):
    """Vẽ một track của `net` chui giữa hai pad dán đầu tiên của linh kiện `ref`, vuông góc với trục linh kiện và nhô ra mỗi bên `overhang` mm."""
    from refkit import board as model
    board = model.Board(_source)
    pads = [pad for pad in board.footprints[ref].pads if not pad.through][:2]
    if len(pads) < 2:
        raise SystemExit(f"{ref} không đủ hai pad dán")
    first, second = pads
    length = math.dist(first.at, second.at)
    axis = ((second.at[0] - first.at[0]) / length, (second.at[1] - first.at[1]) / length)
    normal = (-axis[1], axis[0])
    middle = ((first.at[0] + second.at[0]) / 2, (first.at[1] + second.at[1]) / 2)
    reach = max(abs((corner[0] - middle[0]) * normal[0] + (corner[1] - middle[1]) * normal[1]) for pad in pads for corner in pad.corners()) + overhang
    source = next((node for node in tree if isinstance(node, list) and node and node[0] in ("segment", "via") and _net_name(node) == net), None)
    if source is None:
        raise SystemExit(f"net {net} không có track hay via nào để lấy mã net")
    layer = layer or next(name for name in first.layers if name.endswith(".Cu"))
    start, end = _step(middle, (normal, -reach)), _step(middle, (normal, reach))
    tree.append(["segment", ["start", _number(start[0]), _number(start[1])], ["end", _number(end[0]), _number(end[1])], ["width", _number(width)],
                 ["layer", sexpr.Str(layer)], copy.deepcopy(sexpr.child(source, "net")), ["uuid", sexpr.Str(str(uuid.uuid4()))]])


def widen_track(tree, net, width=0.8, **_):
    """Nới mọi track của một net ra `width` mm mà KHÔNG fill lại zone: đồng đổ vẫn đứng ở khe hở cũ, gần hơn bề rộng mới của track."""
    for node in sexpr.children(tree, "segment"):
        if _net_name(node) == net:
            sexpr.child(node, "width")[1] = f"{width:g}"


def ground_via_beside_track(tree, ref, gap=0.2, _source=None, **_):
    """Dời via GND cạnh pad GND của linh kiện `ref` tới sát track khác net rộng nhất ở gần nó (khe đồng-đồng `gap` mm, đủ cho DRC):
    khe hở vẫn hợp lệ, nhưng via đứng trong dải mà vùng đổ đồng phải lùi khỏi track đó, nên đồng đổ không còn phủ nó."""
    from refkit import board as model
    board, pad, via = _ground_pad(_source, ref)
    layer = next(name for name in pad.layers if name.endswith(".Cu"))
    tracks = [segment for segment in board.segments if segment["layer"] == layer and segment["net"] != pad.net and math.dist(segment["a"], segment["b"]) > 1e-6]
    if not tracks:
        raise SystemExit(f"lớp {layer} không có track khác net nào")
    widest = max(segment["w"] for segment in tracks)
    track = min((segment for segment in tracks if segment["w"] >= widest - 1e-9), key=lambda segment: model.point_segment_distance(via["at"], segment["a"], segment["b"]))
    (ax, ay), (bx, by) = track["a"], track["b"]
    length2 = (bx - ax) ** 2 + (by - ay) ** 2
    along = max(0.0, min(1.0, ((via["at"][0] - ax) * (bx - ax) + (via["at"][1] - ay) * (by - ay)) / length2))
    foot = (ax + along * (bx - ax), ay + along * (by - ay))
    away = (via["at"][0] - foot[0], via["at"][1] - foot[1])
    reach = math.hypot(*away)
    unit = (away[0] / reach, away[1] / reach) if reach > 1e-6 else (-(by - ay) / math.sqrt(length2), (bx - ax) / math.sqrt(length2))
    target = _step(foot, (unit, track["w"] / 2 + gap + via["size"] / 2))
    for node in sexpr.children(tree, "via"):
        if _net_name(node) == pad.net and math.dist(sexpr.numbers(node, "at")[:2], via["at"]) < 1e-4:
            sexpr.child(node, "at")[1:3] = [_number(target[0]), _number(target[1])]
            return
    raise SystemExit(f"không tìm thấy nút via tại {via['at']}")


def bypass_track(tree, ref, onto, net, width=0.25, _source=None, **_):
    """Vẽ thêm một track thẳng của `net` từ pad của linh kiện `ref` tới pad của linh kiện `onto` (ghi "REF" hoặc "REF.PAD"): board vẫn nối đủ, nhưng giữa hai pad đó
    có thêm một đường đồng đi tắt, không qua pad tụ (hay pad TVS) đang đứng trên đường cũ. Thứ tự nguồn cấp -> tụ -> tải không còn được bảo đảm (python -m refkit.flow)."""
    from refkit import board as model
    board = model.Board(_source)
    ends = []
    for name in (ref, onto):                             # "REF" = pad đầu tiên của linh kiện trên net đó; "REF.PAD" = đúng pad đó
        part = name.split(".")[0]
        pads = [item for item in board.footprints[part].pads if item.net == net and ("." not in name or item.name == name)] if part in board.footprints else []
        if not pads:
            raise SystemExit(f"{name} không có pad nào trên net {net}")
        ends.append(pads[0])
    layer = next((name for name in ends[1].layers if name.endswith(".Cu") and ends[0].on_layer(name)), None)
    if layer is None:
        raise SystemExit(f"{ref} và {onto} không có pad nào chung một lớp đồng trên net {net}")
    source = next((node for node in tree if isinstance(node, list) and node and node[0] in ("segment", "via") and _net_name(node) == net), None)
    if source is None:
        raise SystemExit(f"net {net} không có track hay via nào để lấy mã net")
    tree.append(["segment", ["start", _number(ends[0].at[0]), _number(ends[0].at[1])], ["end", _number(ends[1].at[0]), _number(ends[1].at[1])], ["width", _number(width)],
                 ["layer", sexpr.Str(layer)], copy.deepcopy(sexpr.child(source, "net")), ["uuid", sexpr.Str(str(uuid.uuid4()))]])


def crowd_track(tree, net, gap=0.2, _source=None, **_):
    """Đẩy đoạn thẳng dài nhất của `net` (đoạn có hai đầu là điểm gập thường) sang ngang, về phía đồng khác net gần nó nhất, tới khi khe đồng-đồng còn `gap` mm
    (đủ cho DRC); hai đoạn kề được kéo dài hoặc rút ngắn theo, nên tuyến vẫn nối liền và giữ nguyên mọi góc. Board vẫn nối đủ, nhưng track đứng sát hàng xóm
    trong khi phía bên kia còn trống: đúng điều quy ước "còn chỗ thì giãn ra" cấm (python -m refkit.room)."""
    from refkit import board as model
    from refkit import room
    board = model.Board(_source)
    limits = room.house()
    own = [segment for segment in board.segments if segment["net"] == net and segment["kind"] == "segment"]
    busy = [pad.at for pad in board.pads() if pad.net == net] + [via["at"] for via in board.vias if via["net"] == net]

    def plain_bend(point, segment):
        """Đoạn duy nhất khác của net gặp `segment` tại `point` (cùng lớp, không song song), hoặc None nếu ở đó có pad, via hay chữ T."""
        if any(math.dist(point, spot) < 0.3 for spot in busy):
            return None
        met = [other for other in own if other is not segment and other["layer"] == segment["layer"] and min(math.dist(point, other["a"]), math.dist(point, other["b"])) < 1e-4]
        return met[0] if len(met) == 1 else None

    for segment in sorted(own, key=lambda item: -math.dist(item["a"], item["b"])):
        length = math.dist(segment["a"], segment["b"])
        if length < 2.0:
            break
        before, after = plain_bend(segment["a"], segment), plain_bend(segment["b"], segment)
        if before is None or after is None:
            continue
        unit = ((segment["b"][0] - segment["a"][0]) / length, (segment["b"][1] - segment["a"][1]) / length)
        normal = (-unit[1], unit[0])
        around = room._Neighbours(board, segment, limits["reach_mm"], limits["edge_keep_mm"])
        nearest = {1: limits["reach_mm"], -1: limits["reach_mm"]}
        for step in range(1, 20):
            point = _step(segment["a"], (unit, length * step / 20.0))
            for side, found in around.sides(point, unit, segment["w"] / 2, {net}).items():
                nearest[side] = min(nearest[side], found[0])
        side = 1 if nearest[1] <= nearest[-1] else -1
        shift = nearest[side] - gap
        if nearest[side] >= limits["reach_mm"] - 1e-9 or shift < 0.1:
            continue
        moved = []
        for point, other in ((segment["a"], before), (segment["b"], after)):
            far = other["b"] if math.dist(point, other["a"]) < 1e-4 else other["a"]
            reach = math.dist(point, far)
            along = ((point[0] - far[0]) / reach, (point[1] - far[1]) / reach)
            across = along[0] * normal[0] + along[1] * normal[1]
            if abs(across) < 1e-6 or reach + side * shift / across < 0.3:
                moved = None
                break
            moved.append((point, _step(point, (along, side * shift / across))))
        if not moved:
            continue
        for node in sexpr.children(tree, "segment"):
            if _net_name(node) != net:
                continue
            for name in ("start", "end"):
                end = sexpr.child(node, name)
                for old, new in moved:
                    if math.dist((float(end[1]), float(end[2])), old) < 1e-4:
                        end[1:3] = [_number(new[0]), _number(new[1])]
        return
    raise SystemExit(f"net {net} không có đoạn thẳng nào dài từ 2 mm, hai đầu là điểm gập thường, có đồng khác net ở bên cạnh để đẩy vào")


def crowd_entry(tree, net, gap=0.3, size=0.6, drill=0.3, ground="GND", _source=None, **_):
    """Đặt thêm một via GND (via khâu nối hai mặt đồng đổ) cạnh đoạn track của `net` vừa rời pad của nó, mép via cách mép track `gap` mm: khe hở đủ cho DRC,
    board vẫn nối đủ, hình học từng net không đổi. Nhưng đoạn track ngay sau pad giờ đứng sát đồng của một thứ không thuộc linh kiện nó đang rời.
    Phép đo ngoài vùng thoát của refkit.room không thấy (vùng thoát được miễn); phép đo trong vùng thoát (near_runs) phải thấy."""
    from refkit import board as model
    from refkit import room
    board = model.Board(_source)
    limits = room.house()
    escape, tie = limits["escape_mm"], limits.get("pad_via_mm", 1.0)
    own_pads = [pad for pad in board.pads() if pad.net == net]
    template = next((node for node in tree if isinstance(node, list) and node and node[0] == "via" and _net_name(node) == ground), None)
    if template is None:
        raise SystemExit(f"board không có via {ground} nào để lấy mã net")
    left, top, right, bottom = board.outline

    def clear(at, refs):
        """Chỗ đặt via có hợp lệ không: trong board, cách đồng khác net đủ cho DRC và cho dải lùi của đồng đổ, không nằm cạnh pad GND của linh kiện track đang rời."""
        if not (left + 0.8 <= at[0] <= right - 0.8 and top + 0.8 <= at[1] <= bottom - 0.8):
            return False
        for pad in board.pads():
            distance = room._spot_on_pad(pad, at)[1] - size / 2
            if pad.net != ground and distance < 0.3:
                return False
            if pad.net == ground and (distance < 0.15 or (pad.ref in refs and distance < tie + 0.1)):
                return False
        for other in board.segments:
            if other["net"] != ground and model.point_segment_distance(at, other["a"], other["b"]) - other["w"] / 2 - size / 2 < max(gap, other["w"]) - 1e-6:
                return False
        return all(math.dist(at, via["at"]) - size / 2 - via["size"] / 2 >= 0.3 for via in board.vias)

    tracks = [segment for segment in board.segments if segment["net"] == net and segment["layer"] == "F.Cu" and segment["kind"] == "segment"]
    for segment in sorted(tracks, key=lambda item: -math.dist(item["a"], item["b"])):
        length = math.dist(segment["a"], segment["b"])
        if length < 1.2:
            break
        unit = ((segment["b"][0] - segment["a"][0]) / length, (segment["b"][1] - segment["a"][1]) / length)
        normal = (-unit[1], unit[0])
        for step in range(1, 20):
            along = length * step / 20.0
            if not 0.6 <= along <= length - 0.6:            # via chèn khoảng 1.1 mm track: cả đoạn đó phải nằm trên đoạn thẳng này
                continue
            point = _step(segment["a"], (unit, along))
            away = [(room._spot_on_pad(pad, point)[1], pad.ref) for pad in own_pads if pad.through or pad.on_layer("F.Cu")]
            refs = {ref for distance, ref in away if distance < escape - 0.6}
            if not refs or min(distance for distance, ref in away) < 0.6:
                continue                                    # ngoài vùng thoát, hoặc sát pad tới mức một phần đoạn bị chèn nằm trong pad
            for side in (1, -1):
                at = _step(point, (normal, side * (segment["w"] / 2 + gap + size / 2)))
                if clear(at, refs):
                    tree.append(["via", ["at", _number(at[0]), _number(at[1])], ["size", _number(size)], ["drill", _number(drill)],
                                 ["layers", sexpr.Str("F.Cu"), sexpr.Str("B.Cu")], copy.deepcopy(sexpr.child(template, "net")), ["uuid", sexpr.Str(str(uuid.uuid4()))]])
                    return
    raise SystemExit(f"net {net} không có đoạn thẳng nào (F.Cu, từ 1.2 mm) trong vùng thoát của pad cùng net mà bên cạnh còn chỗ cho một via {ground}")


def _loose_vias(source):
    """(board, field, các via GND không đứng trong tầm tie_max_mm của pad GND dán nào): đó là các via khâu và via chắn."""
    from refkit import board as model
    from refkit import room, stitch
    board = model.Board(source)
    field = stitch.Field(board)
    pads = [pad for pad in board.pads() if pad.net in field.nets and not pad.drill]
    loose = [via for via in board.vias if via["net"] in field.nets
             and not any(room._spot_on_pad(pad, via["at"])[1] - via["size"] / 2 <= field.tie + 1e-9 for pad in pads)]
    return board, field, sorted(loose, key=lambda via: (round(via["at"][0], 4), round(via["at"][1], 4)))


def _add_ground_via(tree, at, net, size=0.6, drill=0.3):
    template = next((node for node in sexpr.children(tree, "via") if _net_name(node) == net), None)
    if template is None:
        raise SystemExit(f"board không có via {net} nào để lấy mã net")
    tree.append(["via", ["at", _number(at[0]), _number(at[1])], ["size", _number(size)], ["drill", _number(drill)],
                 ["layers", sexpr.Str("F.Cu"), sexpr.Str("B.Cu")], copy.deepcopy(sexpr.child(template, "net")), ["uuid", sexpr.Str(str(uuid.uuid4()))]])


def drop_stitch_via(tree, net=None, _source=None, **_):
    """Xoá một via khâu (via GND không đứng cạnh pad GND nào): chọn via mà khi mất nó, phần board đặt được via khâu nhưng xa mọi chỗ nối đất là lớn nhất.
    Có `net`: xoá một via chắn, chọn via mà khi mất nó, đoạn dọc track của net đó không còn chỗ nối đất nào đi kèm là dài nhất. Board vẫn nối đủ và DRC vẫn sạch,
    nhưng via GND không còn rải đều (python -m refkit.stitch)."""
    from refkit import stitch
    board, field, loose = _loose_vias(_source)
    if not loose:
        raise SystemExit("board không có via khâu nào")
    spots = [tie["at"] for tie in stitch.ties(board, field.nets)]
    lost = {}
    if net:                                                  # chỗ đứng của via chắn sẽ hở nếu nó chỉ có đúng một chỗ nối đất đi kèm (cùng bên track, trong tầm)
        for item in field.fence_candidates({net}):
            beside = stitch.escorts(item, spots, field.limits["fence_reach_mm"]) if item["ok"] else []
            if len(beside) == 1:
                lost[beside[0]] = lost.get(beside[0], 0) + 1
    else:                                                    # ô này sẽ hở nếu mất chỗ nối đất gần nó nhất và chỗ gần nhì ở ngoài tầm
        reach = field.limits["reach_mm"]
        for point in field.cells():
            ordered = sorted((math.dist(point, spot), spot) for spot in spots)
            if ordered and ordered[0][0] <= reach + 1e-9 and (len(ordered) < 2 or ordered[1][0] > reach + 1e-9):
                lost[ordered[0][1]] = lost.get(ordered[0][1], 0) + 1
    best = max(loose, key=lambda via: (lost.get(via["at"], 0), -via["at"][0], -via["at"][1]))
    if not lost.get(best["at"]):
        raise SystemExit("không via khâu nào mà mất đi thì để lại chỗ hở" + (f" dọc net {net}" if net else ""))
    for node in sexpr.children(tree, "via"):
        if _net_name(node) == best["net"] and math.dist(sexpr.numbers(node, "at")[:2], best["at"]) < 1e-4:
            tree.remove(node)
            return
    raise SystemExit(f"không tìm thấy nút via tại {best['at']}")


def crowd_pad_vias(tree, ref, size=0.6, drill=0.3, _source=None, **_):
    """Đặt thêm via GND quanh pad GND của linh kiện `ref` cho tới khi pad có ba via trong tầm 1.0 mm. Mỗi via đều đủ khe hở, board vẫn nối đủ,
    nhưng gần một pad GND chỉ cần một, hai via (python -m refkit.stitch)."""
    from refkit import ground, room
    board, pad, _ = _ground_pad(_source, ref)
    tie = ground.house_limit()
    have = [via["at"] for via in board.vias if via["net"] == pad.net and room._spot_on_pad(pad, via["at"])[1] - via["size"] / 2 <= tie + 1e-9]
    added = []
    for wanted in (0.15, 0.3, 0.5):
        for ux, uy in ((0, -1), (0, 1), (1, 0), (-1, 0), (0.7071, -0.7071), (-0.7071, -0.7071), (0.7071, 0.7071), (-0.7071, 0.7071)):
            if len(have) + len(added) >= 3:
                break
            low, high = 0.0, 8.0                             # tìm cự ly để mép via cách mép pad đúng `wanted`
            for _ in range(40):
                middle = (low + high) / 2
                if room._spot_on_pad(pad, (pad.at[0] + ux * middle, pad.at[1] + uy * middle))[1] - size / 2 < wanted:
                    low = middle
                else:
                    high = middle
            at = (round(pad.at[0] + ux * high, 3), round(pad.at[1] + uy * high, 3))
            if ground.via_room(board, at, pad.net, own=pad, size=size, drill=drill)[0] >= 0 and all(math.dist(at, other) >= size + 0.3 for other in have + added):
                added.append(at)
    if len(have) + len(added) < 3:
        raise SystemExit(f"quanh pad {pad.name} không đủ chỗ để có ba via")
    for at in added:
        _add_ground_via(tree, at, pad.net, size, drill)


def tight_via_pair(tree, gap=1.0, size=0.6, drill=0.3, _source=None, **_):
    """Đặt thêm một via GND cách một via khâu sẵn có `gap` mm (tâm - tâm), ở chỗ vẫn đặt được via: khe hở đều đủ, nhưng hai via GND không cùng một pad
    đứng sát nhau thành cụm (python -m refkit.stitch)."""
    board, field, loose = _loose_vias(_source)
    for via in loose:
        for ux, uy in ((1, 0), (-1, 0), (0, 1), (0, -1), (0.7071, 0.7071), (-0.7071, 0.7071), (0.7071, -0.7071), (-0.7071, -0.7071)):
            at = (round(via["at"][0] + ux * gap, 3), round(via["at"][1] + uy * gap, 3))
            if field.blocked(at) is None and all(math.dist(at, other["at"]) >= gap - 1e-3 for other in board.vias):
                _add_ground_via(tree, at, via["net"], size, drill)
                return
    raise SystemExit("không via khâu nào còn chỗ bên cạnh cho một via nữa")


KINDS = {function.__name__: function for function in
         (far_satellite, flipped_satellite, overlap, drop_net_tracks, thin_track, swap_pad_nets, remove_part, remove_zones, skew_vertex,
          diagonal_entry, off_axis_entry, bend_at_pad, via_at_pad, drop_ground_via, ground_track, track_under_part, widen_track, ground_via_beside_track,
          bypass_track, crowd_track, crowd_entry, drop_stitch_via, crowd_pad_vias, tight_via_pair)}


def mutate(source, destination, kind, **arguments):
    tree = sexpr.load(source)
    KINDS[kind](tree, _source=source, **arguments)
    sexpr.save(tree, destination)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--pcb")
    parser.add_argument("--out")
    parser.add_argument("--kind", choices=sorted(KINDS))
    parser.add_argument("--ref")
    parser.add_argument("--onto")
    parser.add_argument("--net")
    args = parser.parse_args()
    if args.list or not args.kind:
        for name, function in KINDS.items():
            print(f"{name:24} {' '.join(function.__doc__.split())}")
        return
    if os.path.abspath(args.pcb) == os.path.abspath(args.out):
        raise SystemExit("không ghi đè board gốc: chọn --out khác")
    options = {key: value for key, value in (("ref", args.ref), ("onto", args.onto), ("net", args.net)) if value}
    print(mutate(args.pcb, args.out, args.kind, **options))


if __name__ == "__main__":
    main()
