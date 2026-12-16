"""Ngôn ngữ đi dây "bằng tay" (từ refkit của repo Training): agent viết từng điểm, công cụ chỉ đặt đúng như đã viết.

Một tuyến (route) là danh sách token đọc từ trái sang phải, bắt đầu ở một điểm:

  "J1.A5"          tâm pad A5 của J1 ("J1.SH#2": pad thứ 2 mang số SH; "U1.3@0.4,-0.2": lệch khỏi tâm pad)
  [12.5, 7.0]      điểm tuyệt đối trên board (mm, gốc ở góc trên trái của board)
  "n 1.2"          đi 1.2 mm về bắc; e/s/w tương tự; "ne 0.5": chéo 45°, 0.5 mm theo mỗi trục (nw/se/sw)
  "x=9.0"          đi ngang tới x = 9.0;        "x=R1.1": tới hoành độ của pad R1.1
  "y=4.2"          đi dọc tới y = 4.2;          "y=R1.1": tới tung độ của pad R1.1
  "d:R1.1"         tới đích bằng đoạn chéo 45° trước rồi đoạn thẳng
  "s:R1.1"         tới đích bằng đoạn thẳng trước rồi đoạn chéo 45° (đích cũng có thể là "x,y")
  "z:R1.1"         vào pad cho đúng cách: thẳng - một đoạn chéo 45° - thẳng. Đoạn chéo nuốt hết độ lệch ngang và nằm chính
                   giữa khoảng trống giữa mép pad vừa rời (nếu điểm hiện tại nằm trong một pad) và mép pad đích, nên cả hai
                   pad đều được cắt vuông góc, đúng trục. Báo lỗi nếu khoảng trống không đủ cho đoạn chéo cộng nửa bề rộng
                   track ở mỗi đầu; khi đó phải dời linh kiện hoặc viết tuyến khác. Không dùng "d:"/"s:" để kết thúc ở pad
                   chữ nhật: "s:" vào pad bằng đoạn chéo, "d:" rời pad bằng đoạn chéo (refkit.geometry báo pad_entry).
  "via"            đặt via tại điểm hiện tại và đổi lớp F.Cu <-> B.Cu
  "w=0.5"          đổi bề rộng từ điểm hiện tại
  "layer=B.Cu"     đổi lớp không qua via (chỉ hợp lệ trên chân xuyên lỗ)

Cặp vi sai không viết thành hai tuyến rời: viết MỘT đường tâm, expand_pair() sinh hai track song song khe không đổi, gập cùng lúc
(cùng kiểu hình học với công cụ Route Differential Pair của KiCad; mọi toạ độ vẫn do người viết quyết định). Xem expand_pair().

Không có token nào "tự tìm đường": mọi toạ độ do người viết quyết định. Module này là Python
thuần để kiểm thử được mà không cần KiCad.
"""
import math
import re

DIRECTIONS = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0), "ne": (1, -1), "nw": (-1, -1), "se": (1, 1), "sw": (-1, 1)}
_PAD = re.compile(r"^([A-Za-z_]+\d+)\.([^#@]+?)(?:#(\d+))?(?:@(-?[\d.]+),(-?[\d.]+))?$")
_MOVE = re.compile(r"^(n|s|e|w|ne|nw|se|sw) (-?[\d.]+)$")
_POINT = re.compile(r"^(-?[\d.]+),(-?[\d.]+)$")


class RouteError(ValueError):
    pass


def pad_point(spec, pads):
    """pads: {"REF.PAD": [(x, y), ...]} theo thứ tự pad trong footprint."""
    match = _PAD.match(spec)
    if not match:
        raise RouteError(f"không hiểu điểm '{spec}'")
    ref, number, index, dx, dy = match.groups()
    key = f"{ref}.{number}"
    if key not in pads:
        raise RouteError(f"không có pad {key}")
    choices = pads[key]
    if index is None and len(choices) > 1:
        raise RouteError(f"{key} có {len(choices)} pad cùng số: ghi rõ {key}#1..#{len(choices)}")
    x, y = choices[int(index) - 1 if index else 0]
    return (x + float(dx or 0), y + float(dy or 0))


def target_point(spec, pads):
    if isinstance(spec, (list, tuple)):
        return (float(spec[0]), float(spec[1]))
    match = _POINT.match(spec)
    if match:
        return (float(match[1]), float(match[2]))
    return pad_point(spec, pads)


def pad_box(spec, boxes):
    """Hộp (x1, y1, x2, y2) của pad mà `spec` chỉ tới; None nếu spec là toạ độ trần hoặc không có dữ liệu hộp."""
    if not boxes or isinstance(spec, (list, tuple)) or _POINT.match(spec):
        return None
    match = _PAD.match(spec)
    if not match:
        return None
    ref, number, index = match.group(1), match.group(2), match.group(3)
    choices = boxes.get(f"{ref}.{number}")
    if not choices:
        return None
    return choices[int(index) - 1 if index else 0]


def box_at(point, boxes):
    """Hộp của pad chứa `point` (None nếu điểm không nằm trong pad nào)."""
    for choices in (boxes or {}).values():
        for box in choices:
            if box[0] - 1e-6 <= point[0] <= box[2] + 1e-6 and box[1] - 1e-6 <= point[1] <= box[3] + 1e-6:
                return box
    return None


def dogleg(here, goal, width, leaving, entering):
    """Các điểm của đường thẳng - chéo 45° - thẳng từ `here` tới `goal`; leaving/entering: hộp pad rời đi và pad đích (hoặc None)."""
    dx, dy = goal[0] - here[0], goal[1] - here[1]
    if min(abs(dx), abs(dy)) < 1e-6:
        return [goal]
    axis = 0 if abs(dx) >= abs(dy) else 1                # trục đi chính; trục còn lại là độ lệch ngang
    sign = math.copysign(1.0, (dx, dy)[axis])
    travel, offset = abs((dx, dy)[axis]), abs((dx, dy)[1 - axis])
    start = 0.0
    if leaving:
        start = (leaving[axis + 2] - here[axis]) if sign > 0 else (here[axis] - leaving[axis])
    end = travel
    if entering:
        end = (entering[axis] - here[axis]) if sign > 0 else (here[axis] - entering[axis + 2])
    room = end - start
    if room + 1e-6 < offset + width:
        raise RouteError(f"z: khoảng trống {room:.3f} mm giữa hai mép pad không đủ cho đoạn chéo {offset:.3f} mm cộng {width / 2:.3f} mm thẳng ở mỗi đầu")
    first = start + (room - offset) / 2                  # chiều dài đoạn thẳng đầu, tính từ điểm hiện tại
    bend = list(here)
    bend[axis] = here[axis] + sign * first
    after = list(bend)
    after[axis] += sign * offset
    after[1 - axis] = goal[1 - axis]
    return [tuple(bend), tuple(after), goal]


def expand(path, pads, layer="F.Cu", width=0.25, boxes=None):
    """Trả về (tracks, vias): tracks = [{"layer", "width", "points": [(x, y), ...]}], vias = [(x, y)].

    boxes: {"REF.PAD": [(x1, y1, x2, y2), ...]} cùng thứ tự với pads; chỉ token "z:" cần tới.
    """
    if not path:
        raise RouteError("tuyến rỗng")
    tracks, vias = [], []
    here = target_point(path[0], pads)
    current = {"layer": layer, "width": width, "points": [here]}

    def close():
        nonlocal current
        if len(current["points"]) > 1:
            tracks.append(current)
        current = {"layer": current["layer"], "width": current["width"], "points": [here]}

    def go(point):
        nonlocal here
        point = (round(point[0], 4), round(point[1], 4))
        if math.dist(point, here) > 1e-6:
            current["points"].append(point)
            here = point

    for token in path[1:]:
        if isinstance(token, (list, tuple)):
            go(target_point(token, pads))
            continue
        move = _MOVE.match(token)
        if move:
            dx, dy = DIRECTIONS[move[1]]
            go((here[0] + dx * float(move[2]), here[1] + dy * float(move[2])))
        elif token == "via":
            vias.append(here)
            close()
            current["layer"] = "B.Cu" if current["layer"] == "F.Cu" else "F.Cu"
        elif token.startswith("w="):
            close()
            current["width"] = float(token[2:])
        elif token.startswith("layer="):
            close()
            current["layer"] = token[6:]
        elif token.startswith(("x=", "y=")):
            value = token[2:]
            try:
                number = float(value)
            except ValueError:
                number = pad_point(value, pads)[0 if token[0] == "x" else 1]
            go((number, here[1]) if token[0] == "x" else (here[0], number))
        elif token.startswith("z:"):
            if boxes is None:
                raise RouteError("z: cần kích thước pad (boxes); truyền boxes (pcbops tự truyền)")
            goal = target_point(token[2:], pads)
            for point in dogleg(here, goal, current["width"], box_at(here, boxes), pad_box(token[2:], boxes)):
                go(point)
        elif token.startswith(("d:", "s:")):
            goal = target_point(token[2:], pads)
            dx, dy = goal[0] - here[0], goal[1] - here[1]
            diagonal = min(abs(dx), abs(dy))
            step = (math.copysign(diagonal, dx), math.copysign(diagonal, dy))
            if token[0] == "d":
                go((here[0] + step[0], here[1] + step[1]))
            else:
                go((goal[0] - step[0], goal[1] - step[1]))
            go(goal)
        else:
            go(pad_point(token, pads))
    close()
    return tracks, vias


_UNITS = {(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)}


def via_spot(tokens, pads, boxes=None):
    """Điểm đặt via của một mục "via_at": lời chỉ chỗ gồm một điểm đầu (thường là pad mà via phục vụ) rồi các bước đi; via nằm ở điểm cuối.

    Không vẽ track nào: pad nối với via qua vùng đổ đồng. Lời chỉ chỗ không được chứa "via", "w=" hay "layer=".
    """
    tracks, vias = expand(tokens, pads, "F.Cu", 0.25, boxes)
    if vias or len(tracks) > 1:
        raise RouteError("via_at chỉ nhận một điểm đầu và các bước đi; không có via, w= hay layer=")
    return tracks[0]["points"][-1] if tracks else target_point(tokens[0], pads)


def _unit(start, end):
    """Hướng của đoạn start-end trong tám hướng (bội số 45°); báo lỗi nếu đoạn lệch khỏi tám hướng đó."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    if abs(dx) < 1e-6 and abs(dy) < 1e-6:
        raise RouteError("cặp vi sai: đường tâm có hai điểm trùng nhau")
    if abs(dx) > 1e-6 and abs(dy) > 1e-6 and abs(abs(dx) - abs(dy)) > 1e-4:
        raise RouteError(f"cặp vi sai: đoạn tâm {start} -> {end} không nằm trên bội số 45°")
    sign = lambda value: 0 if abs(value) < 1e-6 else (1 if value > 0 else -1)
    return (sign(dx), sign(dy))


def offset_pair(centre, pitch):
    """Hai đường song song với đường tâm `centre`, mỗi đường cách tâm pitch/2: trả về (bên +, bên -).

    Bên + nằm về phía pháp tuyến (-uy, ux) của đoạn đầu. Mỗi đỉnh của đường con là giao của hai đường song song kề nhau: tại chỗ gập, mỗi đoạn
    kề nó dài thêm pitch/2 * tan(góc gập / 2) ở đường phía ngoài và ngắn đi chừng đó ở đường phía trong, nên một chỗ gập 45° làm hai đường lệch
    nhau 2 * pitch * tan(22.5°) = 0.83 * pitch (0.41 mm với bước 0.5 mm). Công cụ cặp vi sai nào cũng vậy; muốn bù thì gập ngược lại ở chỗ khác.
    Toạ độ làm tròn tới 0.1 µm nhưng mỗi đoạn giữ ĐÚNG hướng của đoạn tâm tương ứng (ngang, dọc, hoặc chéo với |dx| = |dy| tới từng chữ số):
    DRC của KiCad chỉ tính hai đoạn là ghép cặp khi hai đường thẳng chứa chúng không cắt nhau (refkit/diffpair.py). Sai số làm tròn không
    cộng dồn: mỗi đỉnh được tính lại từ vị trí chính xác của nó.
    """
    half = pitch / 2
    units = [_unit(start, end) for start, end in zip(centre, centre[1:])]
    normals = [(-unit[1] / math.hypot(*unit), unit[0] / math.hypot(*unit)) for unit in units]
    for before, after in zip(normals, normals[1:]):
        if before[0] * after[0] + before[1] * after[1] < -1e-6:
            raise RouteError("cặp vi sai: đường tâm gập quá 90° tại một điểm")
    sides = []
    for side in (1, -1):
        exact = []
        for index, point in enumerate(centre):
            before, after = normals[max(index - 1, 0)], normals[min(index, len(normals) - 1)]
            scale = side * half / (1 + before[0] * after[0] + before[1] * after[1])
            exact.append((point[0] + scale * (before[0] + after[0]), point[1] + scale * (before[1] + after[1])))
        here = (round(exact[0][0], 4), round(exact[0][1], 4))
        points = [here]
        for index, unit in enumerate(units):
            target = exact[index + 1]
            following = units[index + 1] if index + 1 < len(units) else None
            if unit[1] == 0:
                step = round((target[0] - here[0]) * unit[0], 4)
            elif unit[0] == 0:
                step = round((target[1] - here[1]) * unit[1], 4)
            elif following is not None and following[0] == 0:          # đoạn sau đi dọc: hoành độ phải đúng
                step = round((target[0] - here[0]) * unit[0], 4)
            elif following is None or following[1] == 0:                # đoạn sau đi ngang (hoặc hết): tung độ phải đúng
                step = round((target[1] - here[1]) * unit[1], 4)
            else:
                step = round(((target[0] - here[0]) * unit[0] + (target[1] - here[1]) * unit[1]) / 2, 4)
            if step * math.hypot(*unit) < 0.12:
                raise RouteError(f"cặp vi sai: đoạn thứ {index + 1} của đường tâm quá ngắn cho bước cặp {pitch} mm")
            here = (round(here[0] + unit[0] * step, 4), round(here[1] + unit[1] * step, 4))
            points.append(here)
        sides.append(points)
    return sides[0], sides[1]


def expand_pair(route, pads, boxes=None):
    """Một cặp vi sai viết bằng MỘT đường tâm: trả về [(net, tracks, vias), (net, tracks, vias)].

    route: {"pair": [net P, net N], "from": [điểm đầu của P, điểm đầu của N], "path": [token của đường tâm...],
            "tails": [[token nối tiếp của P...], [token nối tiếp của N...]], "width": 0.25, "gap": 0.25, "layer": "F.Cu"}
    Hai điểm đầu phải cách nhau đúng width + gap và nằm vuông góc với hướng đi đầu tiên; đường tâm bắt đầu ở trung điểm của chúng.
    Hai track chạy song song, khe không đổi, gập cùng lúc. "tails" là phần mỗi net tự đi tiếp từ cuối đoạn ghép cặp tới pad của nó.
    """
    width, gap, layer = route.get("width", 0.25), route.get("gap", 0.25), route.get("layer", "F.Cu")
    pitch = width + gap
    starts = [target_point(spec, pads) for spec in route["from"]]
    if abs(math.dist(*starts) - pitch) > 2e-3:
        raise RouteError(f"cặp vi sai: hai điểm đầu cách nhau {math.dist(*starts):.3f} mm, không bằng bề rộng + khe = {pitch:.3f} mm")
    middle = (round((starts[0][0] + starts[1][0]) / 2, 4), round((starts[0][1] + starts[1][1]) / 2, 4))
    tracks, vias = expand([list(middle)] + list(route["path"]), pads, layer, width, boxes)
    if vias or len(tracks) != 1:
        raise RouteError("cặp vi sai: đường tâm không được đổi lớp, đổi bề rộng hay đặt via")
    centre = tracks[0]["points"]
    plus, minus = offset_pair(centre, pitch)
    order = (plus, minus) if math.dist(plus[0], starts[0]) <= math.dist(minus[0], starts[0]) else (minus, plus)
    if math.dist(order[0][0], starts[0]) > 2e-3 or math.dist(order[1][0], starts[1]) > 2e-3:
        raise RouteError("cặp vi sai: hai điểm đầu không nằm vuông góc với hướng đi đầu tiên của đường tâm")
    tails = route.get("tails") or [[], []]
    out = []
    for net, points, tail in zip(route["pair"], order, tails):
        own_tracks, own_vias = [{"layer": layer, "width": width, "points": list(points)}], []
        if tail:
            more, own_vias = expand([list(points[-1])] + list(tail), pads, layer, width, boxes)
            if more and more[0]["layer"] == layer and more[0]["width"] == width:
                own_tracks[0]["points"] += more[0]["points"][1:]
                more = more[1:]
            own_tracks += more
        for track in own_tracks:                         # bỏ điểm thừa nằm giữa hai đoạn thẳng hàng cùng hướng
            kept = track["points"][:1]
            for point, after in zip(track["points"][1:], track["points"][2:] + [None]):
                if after is not None:
                    first = (point[0] - kept[-1][0], point[1] - kept[-1][1])
                    second = (after[0] - point[0], after[1] - point[1])
                    if abs(first[0] * second[1] - first[1] * second[0]) < 1e-9 and first[0] * second[0] + first[1] * second[1] > 0:
                        continue
                kept.append(point)
            track["points"] = kept
        out.append((net, own_tracks, own_vias))
    return out
