"""Phép kiểm của pcbops: DRC của KiCad (kicad-cli), bề rộng track, chạc 90°, pour bị thắt kèm vật cản, chiều dài net,
trở kháng ước tính của cặp vi sai. Chạy trong Python của KiCad (cần pcbnew)."""
import glob
import json
import math
import os
import subprocess

from . import geom


def find_kicad_cli():
    """KICAD_CLI trong môi trường, rồi cạnh python.exe đang chạy (bin của KiCad), rồi các thư mục cài mặc định."""
    if os.environ.get("KICAD_CLI") and os.path.exists(os.environ["KICAD_CLI"]):
        return os.environ["KICAD_CLI"]
    import sys
    here = os.path.join(os.path.dirname(sys.executable), "kicad-cli.exe" if os.name == "nt" else "kicad-cli")
    if os.path.exists(here):
        return here
    patterns = [r"C:\Program Files\KiCad\*\bin\kicad-cli.exe", "/usr/bin/kicad-cli", "/usr/local/bin/kicad-cli",
                "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"]
    for pattern in patterns:
        found = sorted(glob.glob(pattern), reverse=True)
        if found:
            return found[0]
    return "kicad-cli"


def run_drc(pcb, report_path):
    cli = find_kicad_cli()
    for attempt in range(2):                      # kicad-cli đôi khi treo ở lần đầu khi một KiCad khác đang bận: chạy lại một lần
        try:
            subprocess.run([cli, "pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors",
                            "--output", report_path, pcb], capture_output=True, text=True, timeout=300)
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
    unconnected = [" — ".join(item["description"] for item in u.get("items", [])) for u in drc.get("unconnected_items", [])]
    return {"errors": len(errors), "unconnected": len(unconnected), "by_kind": kinds,
            "first_errors": errors[:12], "first_unconnected": unconnected[:8], "report": os.path.basename(report_path)}


def _rings(pcbnew, polyset):
    found = []
    for k in range(polyset.OutlineCount()):
        chain = polyset.Outline(k)
        found.append([(pcbnew.ToMM(chain.CPoint(i).x), pcbnew.ToMM(chain.CPoint(i).y)) for i in range(chain.PointCount())])
    return found


def tees(board):
    """Chạc 90°: tại một nút có >= 3 nhánh cùng net, hai nhánh thẳng hàng và một nhánh vuông góc (chữ Y lệch 45° không tính).
    Nút nằm trong pad cùng net là nhiều đường cùng vào pad, không tính."""
    import pcbnew
    by_net = {}
    for item in board.GetTracks():
        if item.GetClass() != "PCB_TRACK":
            continue
        a = (round(pcbnew.ToMM(item.GetStart().x), 3), round(pcbnew.ToMM(item.GetStart().y), 3))
        b = (round(pcbnew.ToMM(item.GetEnd().x), 3), round(pcbnew.ToMM(item.GetEnd().y), 3))
        if a != b:
            by_net.setdefault((item.GetNetname(), item.GetLayer()), []).append((a, b))
    pads = [pad for footprint in board.GetFootprints() for pad in footprint.Pads()]
    found = []
    for (net_name, _), pieces in by_net.items():
        nodes = {}
        for a, b in pieces:
            nodes.setdefault(a, []).append(b)
            nodes.setdefault(b, []).append(a)
        for a, b in pieces:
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
            if any(pad.GetNetname() == net_name and pad.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(point[0]), pcbnew.FromMM(point[1])))
                   for pad in pads):
                continue
            directions = []
            for end in ends:
                dx, dy = end[0] - point[0], end[1] - point[1]
                size = math.hypot(dx, dy)
                if size > 1e-9:
                    directions.append((dx / size, dy / size))
            straight = [(u, v) for i, u in enumerate(directions) for v in directions[i + 1:] if u[0] * v[0] + u[1] * v[1] < -0.999]
            if any(abs(w[0] * u[0] + w[1] * u[1]) < 0.02 for u, v in straight for w in directions if w is not u and w is not v):
                found.append({"net": net_name, "at": list(point)})
    return found


def pinched_pours(board, pours, ground):
    """Pour nguồn bị KiCad cắt khi fill (vì khe w): tỉ lệ đồng thật / đồng thiết kế < 0.97, kèm vật cản trong khe w.

    pours: [(tên zone, net, w, [ref được miễn], layer)]."""
    import pcbnew
    result = []
    for name, net, w, refs, _ in pours:
        zone = next((z for z in board.Zones() if z.GetZoneName() == name), None)
        if zone is None:
            continue
        layer = zone.GetLayer()
        drawn = zone.Outline().Area()
        filled = zone.GetFilledPolysList(layer)
        missing = pcbnew.SHAPE_POLY_SET(zone.Outline())
        missing.BooleanSubtract(filled)
        same = pcbnew.SHAPE_POLY_SET()
        for other in board.Zones():
            if other.GetNetname() == net and other.GetZoneName() != name and other.IsOnLayer(layer):
                same.BooleanAdd(other.GetFilledPolysList(layer))
        for footprint in board.GetFootprints():
            for pad in footprint.Pads():
                if pad.GetNetname() == net and pad.IsOnLayer(layer):
                    pad.TransformShapeToPolygon(same, layer, 0, pcbnew.FromMM(0.005), pcbnew.ERROR_INSIDE)
        missing.BooleanSubtract(same)
        ratio = 1.0 - missing.Area() / drawn if drawn else 0.0
        if ratio >= 0.97:
            continue
        rings = _rings(pcbnew, zone.Outline())
        blockers = []
        for item in board.GetTracks():                   # luật khe w chỉ miễn ZONE GND: via và track GND vẫn là vật cản
            if item.GetNetname() == net or not (item.GetClass() == "PCB_VIA" or item.GetLayer() == layer):
                continue
            if item.GetClass() == "PCB_TRACK":
                half = pcbnew.ToMM(item.GetWidth()) / 2
                a = (pcbnew.ToMM(item.GetStart().x), pcbnew.ToMM(item.GetStart().y))
                b = (pcbnew.ToMM(item.GetEnd().x), pcbnew.ToMM(item.GetEnd().y))
                steps = max(2, int(math.dist(a, b) / 0.1) + 1)
                points = [(a[0] + (b[0] - a[0]) * k / (steps - 1), a[1] + (b[1] - a[1]) * k / (steps - 1)) for k in range(steps)]
            else:
                half = pcbnew.ToMM(item.GetWidth(pcbnew.F_Cu)) / 2
                points = [(pcbnew.ToMM(item.GetPosition().x), pcbnew.ToMM(item.GetPosition().y))]
            distances = [geom.distance_to_rings(p, rings) for p in points]
            gap = min(distances) - half
            if gap < w - 1e-3:
                near = points[distances.index(min(distances))]
                blockers.append({"item": f"{item.GetClass()[4:].lower()} {item.GetNetname()}", "gap_mm": round(gap, 3),
                                 "at": [round(near[0], 2), round(near[1], 2)]})
        for footprint in board.GetFootprints():
            if footprint.GetReference() in refs:
                continue
            for pad in footprint.Pads():
                if pad.GetNetname() == net or not pad.IsOnLayer(layer):
                    continue
                box = pad.GetBoundingBox()
                corners = [(pcbnew.ToMM(x), pcbnew.ToMM(y)) for x in (box.GetLeft(), box.GetRight()) for y in (box.GetTop(), box.GetBottom())]
                centre = (pcbnew.ToMM(pad.GetPosition().x), pcbnew.ToMM(pad.GetPosition().y))
                gap = min(geom.distance_to_rings(p, rings) for p in corners + [centre])
                if gap < w - 1e-3:
                    blockers.append({"item": f"pad {footprint.GetReference()}.{pad.GetNumber()} {pad.GetNetname()}",
                                     "gap_mm": round(gap, 3), "at": [round(centre[0], 2), round(centre[1], 2)]})
        result.append({"zone": name, "w_mm": w, "fill_ratio": round(ratio, 3),
                       "blockers": sorted(blockers, key=lambda b: b["gap_mm"])[:8]})
    return result


def net_length(board, net):
    import pcbnew
    return sum(pcbnew.ToMM(t.GetLength()) for t in board.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetNetname() == net)


def pair_impedance(spec_pair, stackup, lengths):
    """Trở kháng vi sai ước tính (IPC-2141A, microstrip ghép cạnh) và lời khuyên có cần kiểm soát hay không.

    stackup: {"height": mm điện môi tới mặt tham chiếu, "er": hằng số điện môi, "copper_um": 35}.
    spec_pair: khoá "zdiff" (ohm yêu cầu), "rise_ns" (thời gian sườn nhanh nhất), "width", "gap"."""
    width, gap = spec_pair.get("width", 0.25), spec_pair.get("gap", 0.25)
    height, er = stackup["height"], stackup.get("er", 4.5)
    thickness = stackup.get("copper_um", 35) / 1000
    estimate = geom.zdiff_microstrip(width, gap, height, er, thickness)
    out = {"zdiff_est_ohm": round(estimate, 1)}
    longest = max(lengths) if lengths else 0.0
    rise = spec_pair.get("rise_ns")
    if rise:
        # sườn trải dài rise / (ps mỗi mm); đường ngắn hơn ~1/6 độ dài đó thì trở kháng không đáng kể
        delay_ps_mm = 3.336 * math.sqrt(0.475 * er + 0.67)       # microstrip, ước tính
        critical = rise * 1000 / delay_ps_mm / 6
        out["critical_length_mm"] = round(critical, 1)
        out["needs_control"] = longest > critical
    target = spec_pair.get("zdiff")
    if target:
        deviation = (estimate - target) / target
        out["target_ohm"] = target
        out["deviation"] = round(deviation, 3)
        if abs(deviation) > 0.10 and out.get("needs_control", True):
            suggestion = geom.suggest_pair(target, height, er, thickness)
            out["warning"] = (f"Zdiff ước tính {estimate:.0f} ohm lệch {deviation:+.0%} so với {target} ohm; "
                              f"gợi ý width {suggestion['width']} / gap {suggestion['gap']} mm trên điện môi {height} mm")
        elif abs(deviation) > 0.10:
            out["note"] = (f"Zdiff ước tính {estimate:.0f} ohm khác {target} ohm nhưng đường dài nhất {longest:.1f} mm ngắn hơn "
                           f"độ dài tới hạn {out['critical_length_mm']} mm: không cần kiểm soát trở kháng")
    return out
