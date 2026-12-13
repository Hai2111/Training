#!/usr/bin/env python3
"""Khe giữa hai pad của hai linh kiện: track đi qua được không, và track nào đã chui qua khe hẹp.

DRC chỉ hỏi "đồng có cách đồng đủ luật không". Khe 0.65 mm giữa hai pad của hai điện trở đứng cạnh nhau đủ luật cho một track 0.25 mm
(0.2 mm mỗi bên), nên DRC im lặng khi track chui qua đó. Module này hỏi câu mà DRC không hỏi (Python thuần; chỉ phần vẽ ảnh cần Pillow):

    python -m refkit.gaps board.kicad_pcb                   # board đã đi dây: mọi chỗ track đi giữa hai pad khác net; mã thoát 1 nếu có chỗ chặn
    python -m refkit.gaps board.kicad_pcb --png gaps.png    # ảnh: khoanh đỏ chỗ chặn, khoanh cam chỗ chật
    python -m refkit.gaps placed.kicad_pcb --lanes          # board mới bố trí: mỗi khe giữa hai linh kiện chứa được mấy track
    python -m refkit.gaps placed.kicad_pcb --lanes --png lanes.png   # vạch đỏ: khe đóng; cam: chật; xanh: số track đi lọt
    python -m refkit.gaps "refdesigns/*/board.kicad_pcb"    # nhiều board: mỗi board một dòng (cổng kiểm của CI)

Cách đo. Với mỗi cặp pad thuộc HAI LINH KIỆN KHÁC NHAU trên cùng một lớp, khe g là khoảng cách đồng–đồng giữa chúng. Một track rộng w
"đi giữa" hai pad khi trục của nó cắt đoạn thẳng ngắn nhất nối hai pad và cả hai pad đều khác net với nó. Chỗ còn lại mỗi bên, nếu track
đứng đúng giữa khe, là side = (g - w) / 2.

  block   side < m        lỗi chặn: dời linh kiện hoặc đi lối khác          (m: --block, mặc định 0.3 mm)
  tight   side < s        để xem xét: đạt mức chặn nhưng chưa đạt khoảng giãn (s: --good, mặc định 0.5 mm, mức "còn chỗ thì giãn ra" của refkit.room)
  ok      còn lại

Chế độ --lanes không cần track: với mỗi cặp linh kiện đứng gần nhau, lấy khe hẹp nhất giữa pad của chúng và tính số track rộng --width
đi lọt khi mỗi track cách pad và cách nhau s:  n = floor((g - s) / (w + s)).  n = 0 mà g >= w + 2m là "tight" (lọt một track,
mỗi bên từ m tới s); g < w + 2m là "closed": khi đi dây phải coi khe đó như một bức tường.

Những gì module này KHÔNG xét:
  - hai pad của cùng một linh kiện: đó là bụng linh kiện, việc của `python -m refkit.geometry` (under_body);
  - track đang nằm trong pad cùng net của nó (chân IC đi ra giữa hai chân kề bên);
  - lỗ không mạ, via, track khác: khoảng cách tới chúng là việc của DRC và của refkit.room.
Pad tròn tính đúng hình tròn; pad ô-van và bo góc tính theo hình chữ nhật bao (khe đo được hẹp hơn thật một chút: nghiêng về phía báo lỗi).
"""
import argparse
import collections
import glob
import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model

# Hai mức dưới đây là giá trị mặc định, không phải hằng số của luật: --block và --good đổi chúng cho một board có lớp gia công hay bề rộng track khác.
SIDE_BLOCK_MM = 0.3      # mỗi bên track còn dưới chừng này (khi đứng giữa khe): lỗi chặn
SIDE_GOOD_MM = 0.5       # mức "còn chỗ thì giãn ra" của refkit.room; dưới mức này là chật
WIDEST_MM = 2.5          # chỉ xét khe hẹp hơn chừng này; rộng hơn thì không còn là "đi giữa hai pad"
TRACK_MM = 0.25          # bề rộng track mặc định của chế độ --lanes
CELL_MM = 4.0            # ô lưới để tìm pad gần nhau
ROUNDING_MM = 0.002      # sai số làm tròn toạ độ: khe 0.85 mm với track 0.25 mm là đúng 0.3 mm mỗi bên, không phải lỗi


def _is_round(pad):
    return pad.shape == "circle" or (pad.shape == "oval" and abs(pad.size[0] - pad.size[1]) < 1e-6)


def _closest_on_polygon(point, polygon):
    best = (math.inf, None)
    for index, start in enumerate(polygon):
        end = polygon[(index + 1) % len(polygon)]
        dx, dy = end[0] - start[0], end[1] - start[1]
        length = dx * dx + dy * dy
        t = 0.0 if length <= 0 else max(0.0, min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length))
        foot = (start[0] + t * dx, start[1] + t * dy)
        distance = math.dist(point, foot)
        if distance < best[0]:
            best = (distance, foot)
    return best


def _toward(start, end, distance):
    length = math.dist(start, end)
    if length <= 1e-9:
        return start
    return (start[0] + (end[0] - start[0]) * distance / length, start[1] + (end[1] - start[1]) * distance / length)


def closest(first, second):
    """(khe đồng–đồng, điểm trên pad thứ nhất, điểm trên pad thứ hai). Khe <= 0 khi hai pad chạm hoặc chồng nhau."""
    round_a, round_b = _is_round(first), _is_round(second)
    if round_a and round_b:
        gap = math.dist(first.at, second.at) - first.size[0] / 2 - second.size[0] / 2
        return gap, _toward(first.at, second.at, first.size[0] / 2), _toward(second.at, first.at, second.size[0] / 2)
    if round_a or round_b:
        disc, other = (first, second) if round_a else (second, first)
        if other.contains(disc.at):
            return 0.0, disc.at, disc.at
        distance, foot = _closest_on_polygon(disc.at, other.corners())
        on_disc = _toward(disc.at, foot, disc.size[0] / 2)
        return (distance - disc.size[0] / 2, on_disc, foot) if round_a else (distance - disc.size[0] / 2, foot, on_disc)
    corners_a, corners_b = first.corners(), second.corners()
    if model.convex_overlap(corners_a, corners_b) > 0:
        return 0.0, first.at, second.at
    best = (math.inf, None, None)
    for point in corners_a:
        distance, foot = _closest_on_polygon(point, corners_b)
        if distance < best[0]:
            best = (distance, point, foot)
    for point in corners_b:
        distance, foot = _closest_on_polygon(point, corners_a)
        if distance < best[0]:
            best = (distance, foot, point)
    return best


def _crossing(a, b, c, d):
    """Giao điểm của hai đoạn ab và cd; None nếu không cắt."""
    r, s = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1])
    denominator = r[0] * s[1] - r[1] * s[0]
    if abs(denominator) < 1e-12:
        return None
    t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / denominator
    u = ((c[0] - a[0]) * r[1] - (c[1] - a[1]) * r[0]) / denominator
    return (a[0] + t * r[0], a[1] + t * r[1]) if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0 else None


def _cell(point):
    return (int(point[0] // CELL_MM), int(point[1] // CELL_MM))


def pad_pairs(board, layer, widest=WIDEST_MM):
    """Mọi cặp pad của hai linh kiện khác nhau trên `layer` có khe đồng–đồng trong (0, widest]: [(pad, pad, khe, điểm, điểm)]."""
    pads = [pad for pad in board.pads() if pad.kind != "np_thru_hole" and pad.on_layer(layer)]
    reach = max((max(pad.size) for pad in pads), default=0.0) + widest
    span = max(1, int(math.ceil(reach / CELL_MM)))
    grid = collections.defaultdict(list)
    for index, pad in enumerate(pads):
        grid[_cell(pad.at)].append(index)
    pairs = []
    for index, first in enumerate(pads):
        home = _cell(first.at)
        box_a = first.box()
        for dx in range(-span, span + 1):
            for dy in range(-span, span + 1):
                for other in grid.get((home[0] + dx, home[1] + dy), ()):
                    second = pads[other]
                    if other <= index or second.ref == first.ref:
                        continue
                    box_b = second.box()
                    if box_b[0] - box_a[2] > widest or box_a[0] - box_b[2] > widest or box_b[1] - box_a[3] > widest or box_a[1] - box_b[3] > widest:
                        continue
                    gap, point_a, point_b = closest(first, second)
                    if 0.0 < gap <= widest:
                        pairs.append((first, second, gap, point_a, point_b))
    return pairs


def _level(side, block=SIDE_BLOCK_MM, good=SIDE_GOOD_MM):
    if side < block - ROUNDING_MM:
        return "block"
    return "tight" if side < good - ROUNDING_MM else "ok"


def passes(board, widest=WIDEST_MM, block=SIDE_BLOCK_MM, good=SIDE_GOOD_MM):
    """Mọi chỗ một track đi giữa hai pad khác net của hai linh kiện khác nhau. Mỗi (net, cặp pad, lớp) một mục, xếp từ hẹp tới rộng."""
    found = {}
    for layer in ("F.Cu", "B.Cu"):
        segments = [segment for segment in board.segments if segment["layer"] == layer and math.dist(segment["a"], segment["b"]) > 1e-6]
        if not segments:
            continue
        own = collections.defaultdict(list)
        for pad in board.pads():
            if pad.on_layer(layer):
                own[pad.net].append(pad)
        grid = collections.defaultdict(list)
        for pair in pad_pairs(board, layer, widest):
            grid[_cell(((pair[3][0] + pair[4][0]) / 2, (pair[3][1] + pair[4][1]) / 2))].append(pair)
        for segment in segments:
            low, high = _cell((min(segment["a"][0], segment["b"][0]), min(segment["a"][1], segment["b"][1]))), _cell((max(segment["a"][0], segment["b"][0]), max(segment["a"][1], segment["b"][1])))
            for cell_x in range(low[0] - 1, high[0] + 2):
                for cell_y in range(low[1] - 1, high[1] + 2):
                    for first, second, gap, point_a, point_b in grid.get((cell_x, cell_y), ()):
                        if segment["net"] in (first.net, second.net):
                            continue
                        where = _crossing(segment["a"], segment["b"], point_a, point_b)
                        if where is None or any(pad.contains(where, segment["w"] / 2) for pad in own[segment["net"]]):
                            continue
                        side = (gap - segment["w"]) / 2
                        key = (segment["net"], first.name, second.name, layer)
                        if key in found and found[key]["side_mm"] <= round(side, 3):
                            continue
                        leaving = sorted({pad.ref for pad in own[segment["net"]] if pad.ref in (first.ref, second.ref)})
                        found[key] = {"net": segment["net"], "layer": layer, "pads": [first.name, second.name], "gap_mm": round(gap, 3), "width_mm": segment["w"],
                                      "side_mm": round(side, 3), "level": _level(side, block, good), "at": [round(where[0], 3), round(where[1], 3)],
                                      "own_parts": leaving}        # linh kiện trong cặp có pad thuộc net của track: track đang rời hoặc tới chính nó
    return sorted(found.values(), key=lambda item: (item["side_mm"], item["net"], item["pads"]))


def lanes(board, width=TRACK_MM, widest=WIDEST_MM, block=SIDE_BLOCK_MM, good=SIDE_GOOD_MM):
    """Khe hẹp nhất giữa từng cặp linh kiện đứng gần nhau và số track rộng `width` đi lọt. Không cần track: dùng ngay sau khi bố trí."""
    best = {}
    for layer in ("F.Cu", "B.Cu"):
        for first, second, gap, point_a, point_b in pad_pairs(board, layer, widest):
            key = (tuple(sorted((first.ref, second.ref))), layer)
            if key not in best or gap < best[key][2]:
                best[key] = (first, second, gap, point_a, point_b)
    rows = []
    for (parts, layer), (first, second, gap, point_a, point_b) in best.items():
        count = int(math.floor((gap - good + ROUNDING_MM) / (width + good)))
        if gap < width + 2 * block - ROUNDING_MM:
            state = "closed"
        elif count < 1:
            state = "tight"
        else:
            state = "open"
        rows.append({"parts": list(parts), "layer": layer, "pads": [first.name, second.name], "gap_mm": round(gap, 3), "tracks": max(0, count), "state": state,
                     "same_net": bool(first.net) and first.net == second.net, "a": [round(point_a[0], 3), round(point_a[1], 3)], "b": [round(point_b[0], 3), round(point_b[1], 3)]})
    return sorted(rows, key=lambda row: (row["gap_mm"], row["parts"]))


def stats(found):
    """Số liệu của passes(): bao nhiêu chỗ, bao nhiêu chặn, bao nhiêu chật, khe hẹp nhất đã có track đi qua."""
    return {"passes": len(found), "block": sum(1 for item in found if item["level"] == "block"), "tight": sum(1 for item in found if item["level"] == "tight"),
            "narrowest_gap_mm": min((item["gap_mm"] for item in found), default=None), "least_side_mm": min((item["side_mm"] for item in found), default=None)}


def lane_stats(rows):
    return {"part_pairs": len(rows), "closed": sum(1 for row in rows if row["state"] == "closed"), "tight": sum(1 for row in rows if row["state"] == "tight"),
            "open": sum(1 for row in rows if row["state"] == "open")}


def render(board, found=None, rows=None, scale=40):
    """Ảnh board. found (passes): khoanh đỏ chỗ chặn, cam chỗ chật. rows (lanes): vạch nối hai pad, đỏ = đóng, cam = chật, xanh + số = số track đi lọt."""
    from PIL import ImageDraw
    from refkit import geometry
    picture = geometry.render(board, scale=scale)
    draw = ImageDraw.Draw(picture)
    xs = [point[0] for segment in board.segments for point in (segment["a"], segment["b"])] + [pad.at[0] for pad in board.pads()]
    ys = [point[1] for segment in board.segments for point in (segment["a"], segment["b"])] + [pad.at[1] for pad in board.pads()]
    outline = getattr(board, "outline", None)
    if outline and len(outline) == 4:
        xs += [outline[0], outline[2]]
        ys += [outline[1], outline[3]]
    left, top = min(xs) - 1.0, min(ys) - 1.0           # cùng lề với geometry.render

    def px(point):
        return ((point[0] - left) * scale, (point[1] - top) * scale)

    try:
        from PIL import ImageFont
        font = ImageFont.load_default(size=max(10, int(scale * 0.5)))      # Pillow >= 10.1
    except (TypeError, OSError):
        font = None
    for row in rows or ():
        colour = {"closed": (255, 64, 64), "tight": (255, 160, 60), "open": (90, 210, 120)}[row["state"]]
        start, end = px(row["a"]), px(row["b"])
        draw.line([start, end], fill=colour, width=max(2, int(scale / 10)))
        if row["state"] == "open":
            draw.text(((start[0] + end[0]) / 2 + 4, (start[1] + end[1]) / 2 - scale * 0.3), str(row["tracks"]), fill=colour, font=font)
    for item in found or ():
        if item["level"] == "ok":
            continue
        centre, radius = px(item["at"]), max(8.0, 0.45 * scale)
        colour = (255, 64, 64) if item["level"] == "block" else (255, 160, 60)
        draw.ellipse([centre[0] - radius, centre[1] - radius, centre[0] + radius, centre[1] + radius], outline=colour, width=max(2, int(scale / 14)))
    return picture


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb", nargs="+", help="một hay nhiều file .kicad_pcb (nhận cả mẫu như refdesigns/*/board.kicad_pcb)")
    parser.add_argument("--lanes", action="store_true", help="không xét track: liệt kê khe giữa từng cặp linh kiện và số track đi lọt")
    parser.add_argument("--width", type=float, default=TRACK_MM, help="bề rộng track dùng cho --lanes (mm)")
    parser.add_argument("--block", type=float, default=SIDE_BLOCK_MM, help="mỗi bên track còn dưới chừng này (mm) là lỗi chặn; mặc định 0.3")
    parser.add_argument("--good", type=float, default=SIDE_GOOD_MM, help="khoảng giãn mong muốn mỗi bên (mm); mặc định 0.5")
    parser.add_argument("--all", action="store_true", help="in cả những chỗ đạt (mặc định chỉ in chỗ chặn và chỗ chật; --lanes: chỉ in khe đóng và khe chật)")
    parser.add_argument("--png", help="ghi ảnh board (chỉ dùng với một board)")
    parser.add_argument("--scale", type=float, default=40, help="điểm ảnh trên mỗi mm của ảnh --png")
    args = parser.parse_args()
    paths = [path for pattern in args.pcb for path in (sorted(glob.glob(pattern)) or [pattern])]
    if len(paths) > 1:
        if args.png or args.lanes:
            parser.error("--png và --lanes chỉ dùng với một board")
        total = collections.Counter()
        dirty = 0
        narrowest = None
        for path in paths:
            summary = stats(passes(model.Board(path), block=args.block, good=args.good))
            total.update({name: summary[name] for name in ("passes", "block", "tight")})
            dirty += 1 if summary["block"] else 0
            if summary["narrowest_gap_mm"] is not None:
                narrowest = summary["narrowest_gap_mm"] if narrowest is None else min(narrowest, summary["narrowest_gap_mm"])
            print(f"{'LỖI ' if summary['block'] else 'sạch'} {path} {summary}")
        print(json.dumps({"boards": len(paths), "boards_with_block": dirty, **total, "narrowest_gap_mm": narrowest}, ensure_ascii=False))
        return 1 if dirty else 0
    board = model.Board(paths[0])
    if args.lanes:
        rows = lanes(board, width=args.width, block=args.block, good=args.good)
        if args.png:
            render(board, rows=rows, scale=args.scale).save(args.png)
        shown = rows if args.all else [row for row in rows if row["state"] != "open"]
        print(json.dumps({"track_mm": args.width, "block_mm": args.block, "good_mm": args.good, "summary": lane_stats(rows), "gaps": shown}, ensure_ascii=False, indent=1))
        return 0
    found = passes(board, block=args.block, good=args.good)
    if args.png:
        render(board, found=found, scale=args.scale).save(args.png)
    shown = found if args.all else [item for item in found if item["level"] != "ok"]
    print(json.dumps({"block_mm": args.block, "good_mm": args.good, "summary": stats(found), "blocking": stats(found)["block"], "findings": shown}, ensure_ascii=False, indent=1))
    return 1 if stats(found)["block"] else 0


if __name__ == "__main__":
    sys.exit(main())
