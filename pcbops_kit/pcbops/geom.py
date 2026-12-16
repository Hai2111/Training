"""Hình học thuần Python cho pcbops (kiểm thử được không cần KiCad).

Mọi toạ độ tính bằng mm. Hướng đi của track luôn là bội số 45°.
"""
import math

SQRT2 = math.sqrt(2.0)


def ipc_width(amps, rise_c=10.0, copper_um=35.0):
    """Bề rộng (mm) của dây đồng lớp ngoài theo biểu đồ IPC-2221. Ước tính, không thay cho tính nhiệt thật."""
    if amps <= 0:
        return 0.0
    area_mil2 = (amps / (0.048 * rise_c ** 0.44)) ** (1 / 0.725)
    return area_mil2 / (copper_um / 25.4) * 0.0254


def via_amps(drill, plating_um=25.0, rise_c=10.0):
    """Dòng (A) một via chịu được: tiết diện thành lỗ mạ pi * (khoan + mạ) * mạ, tra IPC-2221 cho dây TRONG (k = 0.024, an toàn
    hơn dây ngoài). Ước tính: 0.3 mm ~ 0.95 A, 0.4 mm ~ 1.15 A ở +10 °C."""
    plating = plating_um / 1000.0
    area_mil2 = math.pi * (drill + plating) * plating / 0.00064516
    return 0.024 * rise_c ** 0.44 * area_mil2 ** 0.725


def round_up(value, step=0.05):
    return round(math.ceil(value / step - 1e-9) * step, 4)


def zdiff_microstrip(width, gap, height, er, thickness=0.035):
    """Trở kháng vi sai (ohm) của cặp microstrip ghép cạnh theo IPC-2141A. Ước tính ±10 %, kiểm lại bằng solver của xưởng."""
    z0 = 87.0 / math.sqrt(er + 1.41) * math.log(5.98 * height / (0.8 * width + thickness))
    return 2.0 * z0 * (1.0 - 0.48 * math.exp(-0.96 * gap / height))


def suggest_pair(target_ohm, height, er, thickness=0.035, min_width=0.1, min_gap=0.1, step=0.005):
    """Cặp (width, gap) nhỏ nhất (theo bước của xưởng) cho trở kháng vi sai gần target nhất, ưu tiên gap = width."""
    best = None
    width = min_width
    while width <= 3.0:
        for gap in (width, max(min_gap, width / 2), width * 1.5, width * 2):
            if gap < min_gap:
                continue
            z = zdiff_microstrip(width, gap, height, er, thickness)
            score = abs(z - target_ohm) + (0 if abs(gap - width) < 1e-9 else 0.5)
            if best is None or score < best[0]:
                best = (score, round(width, 3), round(gap, 3), round(z, 1))
        width += step
    return {"width": best[1], "gap": best[2], "zdiff": best[3]}


def length(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def unit(a, b):
    d = math.dist(a, b)
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def is_45(a, b, tolerance=1e-4):
    dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
    return dx < tolerance or dy < tolerance or abs(dx - dy) < tolerance


def octagon(center, half):
    radius = half / math.cos(math.pi / 8)
    return [(center[0] + radius * math.cos(math.pi / 8 + k * math.pi / 4),
             center[1] + radius * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]


def rectangle(a, b, half):
    dx, dy = b[0] - a[0], b[1] - a[1]
    size = math.hypot(dx, dy)
    nx, ny = -dy / size * half, dx / size * half
    return [(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)]


def point_segment(point, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if not dx and not dy:
        return math.dist(point, a)
    t = max(0.0, min(1.0, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy)


def distance_to_rings(point, rings):
    """0 khi điểm nằm trong một vòng; nếu không, khoảng cách tới cạnh gần nhất."""
    best = 1e9
    for ring in rings:
        inside = False
        for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
            if (y1 > point[1]) != (y2 > point[1]) and point[0] < (x2 - x1) * (point[1] - y1) / (y2 - y1) + x1:
                inside = not inside
            best = min(best, point_segment(point, (x1, y1), (x2, y2)))
        if inside:
            return 0.0
    return best


def depth_in_ring(point, ring):
    """Khoảng cách từ điểm (đã biết nằm trong vòng) tới cạnh gần nhất."""
    return min(point_segment(point, a, b) for a, b in zip(ring, ring[1:] + ring[:1]))


def chamfer_corners(points, size):
    """Thay mỗi góc 90° của đường tâm bằng hai góc 45° (cắt `size` mm mỗi bên, không quá nửa đoạn kề). Góc 45° giữ nguyên.

    Báo lỗi nếu có đoạn không theo bội số 45° hoặc góc gập quá 90°."""
    for a, b in zip(points, points[1:]):
        if not is_45(a, b):
            raise ValueError(f"đoạn {a} -> {b} không theo bội số 45°")
    out = [tuple(points[0])]
    for index in range(1, len(points) - 1):
        before, here, after = points[index - 1], points[index], points[index + 1]
        u1, u2 = unit(before, here), unit(here, after)
        dot = u1[0] * u2[0] + u1[1] * u2[1]
        if dot < -1e-6:
            raise ValueError(f"đường tâm gập quá 90° tại {here}")
        if abs(dot) < 1e-6:
            cut = min(size, math.dist(before, here) / 2, math.dist(here, after) / 2)
            out.append((here[0] - u1[0] * cut, here[1] - u1[1] * cut))
            out.append((here[0] + u2[0] * cut, here[1] + u2[1] * cut))
        else:
            out.append(tuple(here))
    out.append(tuple(points[-1]))
    return [(round(x, 4), round(y, 4)) for x, y in out]


def dogleg(start, goal, first_axis=None):
    """Đường từ start tới goal bằng tối đa ba đoạn: thẳng – chéo 45° – thẳng, đoạn chéo nằm giữa.

    first_axis: 0 (đi ngang trước) hoặc 1 (đi dọc trước); None = trục có độ dời lớn hơn. Dùng cho đuôi của cặp vi sai:
    ra khỏi pad thẳng theo trục pad, vào pad thẳng theo trục pad."""
    dx, dy = goal[0] - start[0], goal[1] - start[1]
    if abs(dx) < 1e-6 or abs(dy) < 1e-6 or abs(abs(dx) - abs(dy)) < 1e-6:
        return [tuple(start), tuple(goal)]
    axis = first_axis if first_axis is not None else (0 if abs(dx) >= abs(dy) else 1)
    travel = (dx, dy)[axis]
    offset = (dx, dy)[1 - axis]
    if abs(travel) < abs(offset):                       # trục chọn không đủ dài cho đoạn chéo: đi chéo trước theo trục kia
        axis = 1 - axis
        travel, offset = offset, travel
    straight = (abs(travel) - abs(offset)) / 2
    sign = math.copysign(1.0, travel)
    bend = list(start)
    bend[axis] += sign * straight
    after = list(bend)
    after[axis] += sign * abs(offset)
    after[1 - axis] = goal[1 - axis]
    points = [tuple(start), tuple(bend), tuple(after), tuple(goal)]
    cleaned = [points[0]]
    for point in points[1:]:
        if math.dist(point, cleaned[-1]) > 1e-6:
            cleaned.append(point)
    return [(round(x, 4), round(y, 4)) for x, y in cleaned]


def meander(a, b, delta, amplitude_max, pitch, side=1, chamfer=None, margin=None, start_at=None):
    """Điểm của đoạn a–b sau khi chèn các bướu chữ nhật vát góc 45° để dài thêm đúng `delta` mm.

    Bướu vuông góc với đoạn về phía `side` (+1: pháp tuyến (-uy, ux)), rộng `pitch`, cách nhau `pitch`, biên độ <= amplitude_max.
    Ưu tiên ít bướu nhất mà biên độ không vượt amplitude_max (ít góc gập). start_at: vị trí (mm tính từ a) của chân bướu đầu;
    None = đặt các bướu ở giữa đoạn. Trả về (points, amplitude) hoặc None nếu đoạn không đủ dài.
    """
    if delta <= 1e-6:
        return [tuple(a), tuple(b)], 0.0
    total = math.dist(a, b)
    margin = pitch if margin is None else margin
    chamfer = pitch / 4 if chamfer is None else chamfer
    usable = total - 2 * margin
    n_max = int((usable + pitch) // (2 * pitch))
    if n_max < 1:
        return None
    k = 4 * (2 - SQRT2)
    choice = None
    for n in range(1, n_max + 1):
        per = delta / n
        cut = min(chamfer, pitch / 2)
        amplitude = (per + k * cut) / 2
        if amplitude < 2 * cut:                       # bướu thấp: vát hết, thành hình thang 45°
            amplitude = per / (2 * (SQRT2 - 1))
            cut = amplitude / 2
            if cut > pitch / 2:
                continue
        if amplitude <= amplitude_max + 1e-9:
            choice = (n, amplitude, cut)
            break
    if choice is None:
        return None
    n, amplitude, cut = choice
    ux, uy = unit(a, b)
    nx, ny = -uy * side, ux * side
    used = n * pitch + (n - 1) * pitch
    start = (total - used) / 2 if start_at is None else start_at
    if start < margin - 1e-9 or start + used > total - margin + 1e-9:
        return None

    def at(along, up):
        return (a[0] + ux * along + nx * up, a[1] + uy * along + ny * up)

    points = [tuple(a)]
    for index in range(n):
        x0 = start + index * 2 * pitch
        for along, up in ((x0 - cut, 0), (x0, cut), (x0, amplitude - cut), (x0 + cut, amplitude),
                          (x0 + pitch - cut, amplitude), (x0 + pitch, amplitude - cut), (x0 + pitch, cut), (x0 + pitch + cut, 0)):
            point = at(along, up)
            if math.dist(point, points[-1]) > 1e-6:
                points.append(point)
    points.append(tuple(b))
    return [(round(x, 5), round(y, 5)) for x, y in points], amplitude
