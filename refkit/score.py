#!/usr/bin/env python3
"""Chấm một board KiCad theo một topology của dataset (hệ chấm refkit, độc lập với tools/score.py).

    python -m refkit.score --topo T01 --pcb board.kicad_pcb [--drc drc.json] [--out score.json]

Ba tầng:
  1. CỔNG (HARD)  sai là FAIL, không bàn điểm: refdes, footprint, netlist khớp tuyệt đối,
                  courtyard chồng nhau, pad ngoài board, track dưới bề rộng tối thiểu,
                  net chưa nối, DRC native có lỗi / còn unconnected / DRC không phải của file này.
  2. BỐ TRÍ (0–100)   vệ tinh sát pad đích và quay đúng phía, connector sát cạnh,
                      giao cắt ratsnest (chỉ trừ phần vượt thiết kế tham chiếu trong
                      refdesigns/baselines.json), mật độ.
  3. ĐI DÂY (0–100)   bề rộng net nguồn, đường đồng tụ decoupling -> chân nguồn, đường vòng,
                      via, góc vuông, đoạn lệch khỏi bội số 45°, cặp vi sai, nối đất, đầu track hở.
                      metrics["ground"] ghi cách từng pad GND dán nối đất (refkit/ground.py): có track không, và via hoặc
                      chân xuyên lỗ GND gần nhất trên cùng vùng đổ đồng cách mép pad bao xa (R_GND_TIE trừ điểm theo số này).
                      Trong đó "pour_gap" là khe nhỏ nhất giữa đồng đổ và track theo từng bề rộng track, "uncovered_vias" là số
                      via GND bị hở khỏi đồng đổ: quy ước của bộ tham chiếu (ground_house), chỉ để đọc, không trừ điểm.
                      metrics["diff_pairs"] ghi thêm phần chiều dài hai net thật sự đi cặp (phép đo của DRC KiCad,
                      refkit/diffpair.py): tight_mm, tight_pct, gap_mm. Chỉ để đọc, không trừ điểm.
                      metrics["geometry"] ghi đủ các phép kiểm hình học của refkit/geometry.py;
                      metrics["pad_entry"] ghi tỉ lệ chỗ track vào pad vuông góc, đúng trục (không trừ điểm).
                      metrics["supply_flow"] ghi thứ tự dòng nguồn trên từng net nguồn (refkit/flow.py): bao nhiêu tụ, TVS, IC ESD
                      đứng đúng trên đường nguồn cấp -> (TVS) -> pad tụ -> pad tải, và từng chỗ sai ("problems"). Quy ước của bộ
                      tham chiếu, chỉ để đọc, không trừ điểm.
                      metrics["room"] ghi chỗ trống quanh track (refkit/room.py): bao nhiêu mm track, ngoài vùng thoát quanh pad của nó,
                      đứng sát đồng khác net (dưới 0.5 mm) trong khi phía bên kia còn chỗ; bao nhiêu mm track, TRONG vùng thoát, đứng sát đồng
                      không thuộc linh kiện nó đang rời ("near_mm", "near_runs"); và từng đoạn như vậy ("problems").
                      Quy ước "còn chỗ thì giãn ra" của bộ tham chiếu (room_house), chỉ để đọc, không trừ điểm.
                      metrics["stitch"] ghi via khâu và hàng via chắn (refkit/stitch.py): số chỗ nối hai lớp GND, via GND theo loại đoán được
                      ("vias_by_kind": cạnh pad, via chắn, via khâu), mỗi pad GND dán có mấy via quanh nó, bao nhiêu mm² đặt được via khâu mà còn xa
                      mọi chỗ nối đất ("bare_mm2"), phần diện tích board xa mọi chỗ nối đất không xét đặt được hay không ("whole_beyond_pct"),
                      bao nhiêu mm dọc hai bên track nguồn và cặp vi sai đặt được via chắn mà chưa có ("fence_open_mm"), và từng chỗ như vậy
                      ("problems"). Quy ước của bộ tham chiếu (stitch_house), chỉ để đọc, không trừ điểm.

Ngưỡng nằm trong refkit/limits.json, mỗi ngưỡng ghi căn cứ đo từ thiết kế tham chiếu bên ngoài.
Trạng thái: FAIL | PLACED | ROUTED_UNVERIFIED | PASS. PASS chỉ khi có DRC native sạch VÀ
file drc.meta.json chứng minh DRC đó chạy trên đúng file board này (refkit/drc.py tạo ra).
"""
import argparse
import collections
import itertools
import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import diffpair, flow, geometry, ground, room, stitch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION = "refkit.score 1.7"
LDO_PARTS = ("AMS1117", "AP2112")


def load_dataset(root=ROOT):
    with open(os.path.join(root, "dataset", "components.json"), encoding="utf-8") as handle:
        components = json.load(handle)["components"]
    with open(os.path.join(root, "dataset", "topologies.json"), encoding="utf-8") as handle:
        topologies = {item["id"]: item for item in json.load(handle)["topologies"]}
    return components, topologies


def load_limits(path=None):
    with open(path or os.path.join(ROOT, "refkit", "limits.json"), encoding="utf-8") as handle:
        return json.load(handle)


def ramp(value, good, bad):
    """0 khi value <= good, 1 khi value >= bad, tuyến tính ở giữa."""
    if value <= good:
        return 0.0
    if value >= bad:
        return 1.0
    return (value - good) / (bad - good)


def mst_edges(points):
    if len(points) < 2:
        return []
    inside, outside, edges = [points[0]], list(points[1:]), []
    while outside:
        a, b = min(((a, b) for a in inside for b in outside), key=lambda pair: math.dist(*pair))
        edges.append((a, b))
        inside.append(b)
        outside.remove(b)
    return edges


def segments_cross(p, q, r, s):
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if {p, q} & {r, s}:
        return False
    return orient(p, q, r) * orient(p, q, s) < 0 and orient(r, s, p) * orient(r, s, q) < 0


def satellite_kind(part, target_part, target_pin, components, net_class="signal"):
    cls = components[part["part"]]["cls"]
    target_cls = components[target_part["part"]]["cls"]
    if part.get("role") == "bulk":
        return "bulk"
    if cls == "C":
        supply = net_class == "power" or target_pin.upper().startswith("V") or "3V3" in target_pin.upper()
        if not supply:
            return "cap_signal"                  # tụ lọc ADC, RC reset/EN, chống dội: không phải decoupling nguồn
        return "ldo_cap" if target_part["part"].startswith(LDO_PARTS) else "decoupling"
    if cls == "R" and target_pin in ("CC1", "CC2"):
        return "cc"
    if cls == "R" and target_cls == "Q" and target_pin in ("G", "B"):
        return "gate"
    if (cls == "D" or part["part"].startswith("USBLC6")) and target_cls == "J":
        return "esd"
    return "other"


class Scorer:
    def __init__(self, topology, components, board, limits, drc=None, drc_meta=None, baseline=None):
        self.topo, self.comps, self.board, self.lim = topology, components, board, limits
        self.drc, self.drc_meta, self.baseline = drc, drc_meta, baseline or {}
        self.parts = {part["ref"]: part for part in topology["parts"]}
        self.gates, self.findings, self.metrics = [], [], {}
        self.net_of = {}             # tên net topology -> tên net trên PCB

    # ------------------------------------------------------------------ ghi nhận
    def gate(self, check, message, fix, **extra):
        self.gates.append({"check": check, "severity": "HARD", "msg": message, "fix": fix, **extra})

    def finding(self, check, group, lost, message, fix, **extra):
        self.findings.append({"check": check, "severity": "SOFT", "group": group, "lost": round(lost, 2), "msg": message, "fix": fix, **extra})

    def pads_of(self, node):
        ref, _, pin = node.partition(".")
        footprint = self.board.footprints.get(ref)
        if footprint is None or ref not in self.parts:
            return []
        numbers = self.comps[self.parts[ref]["part"]]["pins"].get(pin, [])
        return footprint.pads_named(numbers)

    # ------------------------------------------------------------------ cổng: capture
    def check_capture(self):
        board = self.board
        for ref in self.parts:
            if ref not in board.footprints:
                self.gate("G_REF_MISSING", f"{ref} không có trên PCB", "đặt đúng refdes theo topology", ref=ref)
        for ref in board.footprints:
            if ref not in self.parts:
                self.gate("G_REF_EXTRA", f"{ref} không thuộc topology", "xoá hoặc đổi refdes", ref=ref)
        for ref in board.duplicate_refs:
            self.gate("G_REF_DUPLICATE", f"refdes {ref} xuất hiện nhiều lần", "mỗi refdes chỉ một footprint", ref=ref)
        for ref, part in self.parts.items():
            footprint = board.footprints.get(ref)
            wanted = self.comps[part["part"]]["footprint"]
            if footprint and footprint.lib_id != wanted:
                self.gate("G_FOOTPRINT", f"{ref} dùng footprint {footprint.lib_id}, topology yêu cầu {wanted}", "đổi đúng footprint trong components.json", ref=ref)
            if footprint:
                known = {pad.number for pad in footprint.pads}
                for pin, numbers in self.comps[part["part"]]["pins"].items():
                    absent = [number for number in numbers if number not in known]
                    if absent:
                        self.gate("G_PAD_MAP", f"{ref}.{pin}: footprint không có pad {absent}", "sửa map chân trong tools/build_dataset.py hoặc đổi footprint", ref=ref)
        if board.outline is None:
            self.gate("G_OUTLINE", "không có đường bao Edge.Cuts", "vẽ đường bao board khép kín trên Edge.Cuts")
        # netlist: phân hoạch pad trên PCB phải trùng topology
        used = {}
        claimed = set()
        for net in self.topo["nets"]:
            pads = [pad for node in net["nodes"] for pad in self.pads_of(node)]
            claimed.update(pad.name for pad in pads)
            names = {pad.net for pad in pads}
            if not pads:
                continue
            if "" in names:
                loose = sorted(pad.name for pad in pads if not pad.net)
                self.gate("G_NET", f"net {net['name']}: pad {loose} chưa gán net", "gán net cho pad theo topology", net=net["name"])
            names.discard("")
            if len(names) > 1:
                self.gate("G_NET", f"net {net['name']} bị tách thành {sorted(names)} trên PCB", "đồng bộ netlist theo topology", net=net["name"])
            elif names:
                name = names.pop()
                if name in used:
                    self.gate("G_NET", f"net {net['name']} và {used[name]} bị chập thành '{name}' trên PCB", "tách hai net theo topology", net=net["name"])
                used[name] = net["name"]
                self.net_of[net["name"]] = name
        for ref in self.parts:
            footprint = board.footprints.get(ref)
            for pad in footprint.pads if footprint else []:
                if pad.name not in claimed and pad.net in used:
                    self.gate("G_NET", f"{pad.name} không có trong topology nhưng đang nối vào {pad.net}", "bỏ net khỏi pad này", ref=ref)

    # ------------------------------------------------------------------ cổng + điểm: bố trí
    def check_placement(self):
        board, lim = self.board, self.lim
        present = [ref for ref in self.parts if ref in board.footprints]
        overlaps = 0
        for a, b in itertools.combinations(present, 2):
            depth = board.footprints[a].overlap_with(board.footprints[b])
            if depth is not None:
                overlaps += 1
                detail = f"sâu {depth:.2f} mm" if depth > 0 else "(courtyard không lồi, không ước lượng độ sâu)"
                self.gate("G_OVERLAP", f"courtyard {a} chồng {b} {detail}", f"dịch {b} ra ít nhất {depth + 0.1:.2f} mm", ref=b, xy=board.footprints[b].at)
        self.metrics["overlaps"] = overlaps
        if board.outline:
            x1, y1, x2, y2 = board.outline
            for pad in (pad for ref in present for pad in board.footprints[ref].pads):
                bx1, by1, bx2, by2 = pad.box()
                if bx1 < x1 - 0.01 or by1 < y1 - 0.01 or bx2 > x2 + 0.01 or by2 > y2 + 0.01:
                    self.gate("G_OFF_BOARD", f"pad {pad.name} nằm ngoài đường bao", "đưa linh kiện vào trong board", ref=pad.ref, xy=pad.at)
                    break

        edge_parts = [ref for ref in present if "edge" in self.parts[ref]]
        if board.outline and edge_parts:
            share = 15.0 / len(edge_parts)
            for ref in edge_parts:
                box, edge = board.footprints[ref].box(), self.parts[ref]["edge"]
                distance = {"N": box[1] - y1, "S": y2 - box[3], "W": box[0] - x1, "E": x2 - box[2]}[edge]
                severity = ramp(distance, lim["edge_mm"]["good"], lim["edge_mm"]["max"])
                if severity:
                    self.finding("P_EDGE", "placement", share * severity, f"{ref} cách cạnh {edge} {distance:.2f} mm",
                                 f"đưa {ref} sát cạnh {edge} (<= {lim['edge_mm']['good']} mm), miệng connector hướng ra ngoài", ref=ref, value=round(distance, 2))

        satellites = [ref for ref in present if "target" in self.parts[ref]]
        gaps = {}
        share = 50.0 / len(satellites) if satellites else 0.0
        for ref in satellites:
            part = self.parts[ref]
            target_ref, _, target_pin = part["target"].partition(".")
            target_pads = self.pads_of(part["target"])
            if not target_pads or target_ref not in self.parts:
                continue
            net = target_pads[0].net
            own = [pad for pad in board.footprints[ref].pads if pad.net == net and net]
            other = [pad for pad in board.footprints[ref].pads if pad.net != net]
            if not own:
                continue
            net_class = next((item["class"] for item in self.topo["nets"] if part["target"] in item["nodes"]), "signal")
            kind = satellite_kind(part, self.parts[target_ref], target_pin, self.comps, net_class)
            limit = lim["satellite_gap_mm"][kind]
            pad, target = min(((p, t) for p in own for t in target_pads), key=lambda pair: pair[0].gap_to(pair[1]))
            gap = pad.gap_to(target)
            gaps[ref] = {"kind": kind, "gap_mm": round(gap, 2), "target": target.name}
            severity = ramp(gap, limit["good"], limit["max"])
            if severity:
                self.finding("P_SAT_GAP", "placement", share * severity,
                             f"{ref} ({kind}) cách pad đích {target.name} {gap:.2f} mm đồng–đồng (tốt <= {limit['good']}, tối đa {limit['max']})",
                             f"dời {ref} về phía {target.name} tại ({target.at[0]:.2f}, {target.at[1]:.2f})", ref=ref, target=target.name, value=round(gap, 2))
            if other and min(q.gap_to(target) for q in other) < gap - 0.05:
                self.finding("P_SAT_ORIENT", "placement", share * 0.5, f"{ref} quay pad sai phía so với {target.name}",
                             f"xoay {ref} 180° để pad net {net} hướng về pad đích", ref=ref, target=target.name)
        self.metrics["satellites"] = gaps

        edges, hpwl = [], 0.0
        for net in self.topo["nets"]:
            points = sorted({(round(pad.at[0], 3), round(pad.at[1], 3)) for node in net["nodes"] for pad in self.pads_of(node)})
            if len(points) < 2:
                continue
            xs, ys = zip(*points)
            hpwl += (max(xs) - min(xs)) + (max(ys) - min(ys))
            if net["class"] != "gnd":
                edges += [(net["name"], a, b) for a, b in mst_edges(points)]
        crossings = sum(1 for (n1, a, b), (n2, c, d) in itertools.combinations(edges, 2) if n1 != n2 and segments_cross(a, b, c, d))
        self.metrics["ratsnest_crossings"], self.metrics["hpwl_mm"] = crossings, round(hpwl, 1)
        allowed = self.baseline.get("ratsnest_crossings", 0)        # số giao cắt mà thiết kế tham chiếu đã chứng minh là đi được không cần via
        if crossings > allowed:
            self.finding("P_CROSS", "placement", min(20.0, lim["crossing_penalty"] * (crossings - allowed)),
                         f"{crossings} giao cắt ratsnest (không tính GND); thiết kế tham chiếu: {allowed}",
                         "xoay/đổi chỗ linh kiện để các net không bắt chéo trước khi đi dây", value=crossings)

        if board.outline:
            area = (x2 - x1) * (y2 - y1)
            courtyard_area = sum(board.footprints[ref].courtyard_area() for ref in present)
            suggested = self.topo["board"]["w_mm"] * self.topo["board"]["h_mm"]
            ratio = area / courtyard_area if courtyard_area else math.inf
            self.metrics.update({"board_mm": [round(x2 - x1, 2), round(y2 - y1, 2)], "area_mm2": round(area, 1), "courtyard_area_mm2": round(courtyard_area, 1),
                                 "area_ratio": round(ratio, 2), "suggested_area_mm2": suggested, "area_vs_suggested": round(area / suggested, 2)})
            severity = ramp(ratio, lim["area_ratio"]["good"], lim["area_ratio"]["max"])
            if severity:
                self.finding("P_AREA", "placement", 15.0 * severity, f"board rộng gấp {ratio:.1f} lần tổng diện tích courtyard",
                             f"thu board về <= {lim['area_ratio']['good']} lần diện tích courtyard", value=round(ratio, 2))

    # ------------------------------------------------------------------ cổng + điểm: đi dây
    def check_routing(self):
        board, lim = self.board, self.lim
        segments = board.segments
        self.metrics.update({"tracks": len(segments), "vias": len(board.vias),
                             "track_len_mm": round(sum(math.dist(s["a"], s["b"]) for s in segments), 1)})
        if not segments:
            self.metrics["routed"] = False
            return
        self.metrics["routed"] = True
        thin = [s for s in segments if s["w"] < lim["min_width_mm"] - 1e-6]
        for s in thin[:20]:
            self.gate("G_WIDTH", f"track {s['net']} rộng {s['w']} mm < {lim['min_width_mm']}", "đi lại đoạn này đúng bề rộng tối thiểu", net=s["net"], xy=s["a"])
        self.metrics["thin_tracks"] = len(thin)

        pcb_name = self.net_of
        klass = {pcb_name[n["name"]]: n["class"] for n in self.topo["nets"] if n["name"] in pcb_name}
        coppers = {name: model.Copper(board, name) for name in klass}
        unrouted = 0
        for name, copper in coppers.items():
            groups = copper.groups()
            if len(groups) > 1:
                unrouted += 1
                smallest = min(groups, key=len)
                self.gate("G_UNROUTED", f"net {name} còn {len(groups)} cụm chưa nối bằng đồng, ví dụ {smallest[:3]}",
                          "nối nốt bằng track/via; với GND dùng via xuống zone", net=name)
        self.metrics["unrouted_nets"] = unrouted

        # --- bề rộng net nguồn
        power_nets = [name for name, cls in klass.items() if cls == "power"]
        narrow_total, power_total = 0.0, 0.0
        for name in power_nets:
            narrow = sum(math.dist(s["a"], s["b"]) for s in segments if s["net"] == name and s["w"] < lim["power_width_mm"]["good"] - 1e-6)
            total = sum(math.dist(s["a"], s["b"]) for s in segments if s["net"] == name)
            power_total += total
            if narrow > lim["power_neck_mm"]:
                narrow_total += narrow
                self.finding("R_POWER_WIDTH", "routing", 0.0, f"net nguồn {name}: {narrow:.1f} mm track hẹp hơn {lim['power_width_mm']['good']} mm",
                             f"đi net {name} rộng >= {lim['power_width_mm']['good']} mm; chỉ thắt cổ <= {lim['power_neck_mm']} mm khi vào pad nhỏ", net=name, value=round(narrow, 1))
        power_lost = 15.0 * (narrow_total / power_total) if power_total else 0.0
        for item in self.findings:
            if item["check"] == "R_POWER_WIDTH" and narrow_total:
                item["lost"] = round(power_lost * item["value"] / narrow_total, 2)

        # --- đường đồng tụ decoupling -> chân nguồn
        caps = [ref for ref, info in self.metrics.get("satellites", {}).items() if info["kind"] in ("decoupling", "ldo_cap")]
        share = 20.0 / len(caps) if caps else 0.0
        paths = {}
        for ref in caps:
            target_pads = self.pads_of(self.parts[ref]["target"])
            net = target_pads[0].net
            copper = model.Copper(board, net, zones_connect=False)
            own = [pad for pad in board.footprints[ref].pads if pad.net == net]
            lengths = [copper.path_length(pad, target) for pad in own for target in target_pads]
            lengths = [length for length in lengths if length is not None]
            limit = lim["decoupling_path_mm"]
            if not lengths:
                paths[ref] = None
                self.finding("R_DECOUPLE_PATH", "routing", share, f"{ref} không nối tới {self.parts[ref]['target']} bằng track trực tiếp",
                             "nối pad tụ thẳng vào chân nguồn bằng track ngắn, không vòng qua via/zone", ref=ref)
                continue
            paths[ref] = round(min(lengths), 2)
            severity = ramp(min(lengths), limit["good"], limit["max"])
            if severity:
                self.finding("R_DECOUPLE_PATH", "routing", share * severity,
                             f"{ref} -> {self.parts[ref]['target']}: đường đồng {min(lengths):.2f} mm (tốt <= {limit['good']}, tối đa {limit['max']})",
                             "rút ngắn đường đồng từ tụ tới chân nguồn; nguồn nên đi qua pad tụ rồi mới vào chân IC", ref=ref, value=round(min(lengths), 2))
        self.metrics["decoupling_path_mm"] = paths

        # --- tụ treo trên nhánh cụt: pad tụ cách đường dòng đi qua bao nhiêu mm (0 = nguồn đi xuyên qua pad tụ).
        #     Chỉ ghi nhận, chưa trừ điểm: chưa có ngưỡng đo từ thiết kế tham chiếu bên ngoài.
        stubs = {}
        for net in self.topo["nets"]:
            if net["class"] == "gnd" or net["name"] not in pcb_name:
                continue
            copper = model.Copper(board, pcb_name[net["name"]], zones_connect=False)
            is_cap = {pad.ref: self.comps[self.parts[pad.ref]["part"]]["cls"] == "C" for pad in copper.pads if pad.ref in self.parts}
            others = [pad for pad in copper.pads if is_cap.get(pad.ref) is False]
            for ref in sorted(ref for ref, flag in is_cap.items() if flag):
                best = None
                for cap_pad in (pad for pad in copper.pads if pad.ref == ref):
                    for first, second in itertools.combinations(others, 2):
                        legs = (copper.path_length(first, cap_pad), copper.path_length(cap_pad, second), copper.path_length(first, second))
                        if None not in legs:
                            stub = max(0.0, (legs[0] + legs[1] - legs[2]) / 2)
                            best = stub if best is None else min(best, stub)
                if best is not None:
                    stubs[ref] = round(best, 2)
        self.metrics["cap_stub_mm"] = stubs

        # --- thứ tự dòng nguồn: nguồn cấp -> (TVS) -> pad tụ -> pad tải (refkit/flow.py). Biết ai là nguồn, ai là tải nên chặt hơn cap_stub_mm ở trên.
        #     Quy ước của bộ thiết kế tham chiếu; chỉ ghi nhận, không trừ điểm: chưa có phép đo nào trên thiết kế tham chiếu bên ngoài để đặt ngưỡng.
        ordered = flow.check(board, self.topo, self.comps)
        self.metrics["supply_flow"] = dict(flow.summary(ordered), problems=flow.problems(ordered))

        # --- chỗ trống quanh track (refkit/room.py): track có đứng sát đồng khác net trong khi phía bên kia còn chỗ không. Quy ước của bộ thiết kế tham chiếu;
        #     chỉ ghi nhận, không trừ điểm: trên board ngoài 29.4 % chiều dài track ngoài vùng thoát bị ép và 15.9 % chiều dài trong vùng thoát bị chèn theo cùng phép đo
        #     (evidence/external/room.json).
        partners = {pcb_name[first]: pcb_name[second] for first, second in room.pairs_of(self.topo).items() if first in pcb_name and second in pcb_name}
        spare = room.survey(board, partners, lim["room_house"])
        self.metrics["room"] = dict(room.summary(spare), pair=room.pair_share(spare), problems=room.problems(spare))

        # --- via khâu và hàng via chắn (refkit/stitch.py): via GND có rải đều không, track nguồn và cặp vi sai có via GND đi kèm không, mỗi pad GND có mấy via.
        #     Quy ước của bộ thiết kế tham chiếu; chỉ ghi nhận, không trừ điểm: board ngoài không theo quy ước này (evidence/external/stitch.json).
        fenced = {pcb_name[net["name"]] for net in self.topo["nets"] if net["class"] in lim["stitch_house"]["fence_classes"] and net["name"] in pcb_name}
        sewn = stitch.survey(board, fenced, lim["stitch_house"])
        self.metrics["stitch"] = dict(stitch.summary(sewn), problems=stitch.problems(sewn))

        # --- đường vòng
        signal_like = [n for n in self.topo["nets"] if n["class"] != "gnd" and n["name"] in pcb_name]
        ratios = {}
        share = 20.0 / len(signal_like) if signal_like else 0.0
        for net in signal_like:
            name = pcb_name[net["name"]]
            points = sorted({(round(pad.at[0], 3), round(pad.at[1], 3)) for node in net["nodes"] for pad in self.pads_of(node)})
            tree = sum(math.dist(a, b) for a, b in mst_edges(points))
            routed = sum(math.dist(s["a"], s["b"]) for s in segments if s["net"] == name)
            if tree < 0.5 or not routed:
                continue
            ratio = routed / tree
            ratios[net["name"]] = round(ratio, 2)
            severity = ramp(ratio, lim["detour_ratio"]["good"], lim["detour_ratio"]["max"]) if routed - tree > 2.0 else 0.0
            if severity:
                self.finding("R_DETOUR", "routing", share * severity, f"net {net['name']}: track {routed:.1f} mm so với cây ngắn nhất {tree:.1f} mm (x{ratio:.2f})",
                             "đi lại net này ngắn hơn hoặc dời linh kiện chắn đường", net=net["name"], value=round(ratio, 2))
        self.metrics["detour_ratio"] = ratios

        # --- via
        via_by_class = collections.Counter(klass.get(via["net"], "other") for via in board.vias)
        self.metrics["vias_by_class"] = dict(via_by_class)
        signal_vias = via_by_class["signal"] + via_by_class["diff"] + via_by_class["sensitive"]
        lost = min(15.0, lim["via_penalty"]["signal"] * signal_vias + lim["via_penalty"]["power"] * via_by_class["power"])
        if lost:
            self.finding("R_VIA", "routing", lost, f"{signal_vias} via trên net tín hiệu, {via_by_class['power']} via trên net nguồn",
                         "ưu tiên đi cùng lớp; chỉ đổi lớp khi có lợi ích cụ thể về thoát pad hoặc đường hồi", value=signal_vias + via_by_class["power"])

        # --- góc vuông / góc nhọn
        corners = self._sharp_corners()
        self.metrics["sharp_corners"] = len(corners)
        corner_lost = min(10.0, lim["corner_penalty"] * len(corners))
        if corners:
            self.finding("R_CORNER", "routing", corner_lost, f"{len(corners)} góc >= 90° trên track, ví dụ tại {corners[0]}",
                         "vát góc thành hai lần gập 45°", xy=corners[0], value=len(corners))

        # --- hình học từng net (refkit/geometry.py). Ghi nhận mọi phép kiểm; chỉ đoạn lệch khỏi bội số 45° bị trừ điểm,
        #     chung quỹ 10 điểm với góc vuông: 12 board tham chiếu ngoài chỉ có 1 đoạn lệch góc trên 6750 đoạn,
        #     còn mẩu vụn, track đè, đầu track lệch tâm pad, via trên/sát pad và track vào pad chéo hay lệch trục có ở 6–12/12 board thật
        #     (evidence/external/geometry.json: chỉ 64 % chỗ track cắt mép pad là vuông góc và đúng trục). metrics["pad_entry"] ghi tỉ lệ đó của board đang chấm.
        found = geometry.audit(board)
        self.metrics["geometry"] = geometry.summary(found)
        self.metrics["pad_entry"] = geometry.entry_stats(board, found)
        skewed = found["off_angle"]
        if skewed:
            self.finding("R_OFF_ANGLE", "routing", min(10.0 - corner_lost, lim["off_angle_penalty"] * len(skewed)),
                         f"{len(skewed)} đoạn track lệch khỏi bội số 45°, ví dụ từ {skewed[0]['at']} tới {skewed[0]['to']} (lệch {skewed[0]['off_deg']}°)",
                         "dời linh kiện hoặc điểm gập để đoạn này nằm đúng phương ngang, dọc hoặc chéo 45°", xy=skewed[0]["at"], value=len(skewed))

        # --- cặp vi sai
        diff = [n for n in self.topo["nets"] if n["class"] == "diff" and n["name"] in pcb_name]
        pair_points = 0.0
        if len(diff) >= 2:
            pair_points = 10.0
            for a, b in zip(diff[0::2], diff[1::2]):
                length = {n["name"]: sum(math.dist(s["a"], s["b"]) for s in segments if s["net"] == pcb_name[n["name"]]) for n in (a, b)}
                layers = {n["name"]: {s["layer"] for s in segments if s["net"] == pcb_name[n["name"]]} for n in (a, b)}
                mismatch = abs(length[a["name"]] - length[b["name"]])
                named = diffpair.complement(pcb_name[a["name"]])             # cực tính theo tên net như KiCad; không có hậu tố thì giữ thứ tự của topology
                plus, minus = (b, a) if named and named[1] < 0 else (a, b)
                coupled = diffpair.coupling(board, pcb_name[plus["name"]], pcb_name[minus["name"]], lim["diff_tight_gap_mm"]["max"])
                self.metrics.setdefault("diff_pairs", []).append({
                    "nets": [a["name"], b["name"]], "len_mm": [round(v, 2) for v in length.values()], "mismatch_mm": round(mismatch, 2),
                    "tight_mm": round(coupled["tight_mm"], 2), "tight_pct": coupled["tight_pct"],
                    "gap_mm": None if coupled["gap_mm"] is None else round(coupled["gap_mm"], 3),
                    "kicad_pair": bool(named and named[0] == pcb_name[b["name"]])})
                severity = ramp(mismatch, lim["diff_mismatch_mm"]["good"], lim["diff_mismatch_mm"]["max"])
                if layers[a["name"]] != layers[b["name"]]:
                    severity = max(severity, 0.5)
                if severity:
                    self.finding("R_DIFF", "routing", 10.0 * severity / (len(diff) // 2), f"cặp {a['name']}/{b['name']}: lệch {mismatch:.2f} mm, lớp {sorted(layers[a['name']])} / {sorted(layers[b['name']])}",
                                 "đi hai net song song, cùng lớp, cùng số via, bù chiều dài ở đầu gần connector", net=a["name"], value=round(mismatch, 2))

        # --- nối đất
        ground_nets = [pcb_name[n["name"]] for n in self.topo["nets"] if n["class"] == "gnd" and n["name"] in pcb_name]
        ground_lost = 0.0
        tied = ground.survey(board, ground_nets)                 # từng pad GND dán: có track không, via/chân xuyên lỗ gần nhất trên cùng đảo đồng
        self.metrics["ground"] = ground.summary(tied)
        for name in ground_nets:
            zone_layers = board.zone_layers(name)
            self.metrics["ground_zone_layers"] = sorted(zone_layers)
            if not zone_layers:
                ground_lost += 5.0
                self.finding("R_GND_ZONE", "routing", 5.0, f"net {name} không có zone", "đổ zone GND ít nhất một lớp (thường B.Cu) để có đường hồi liền", net=name)
        share = 5.0 / len(tied["pads"]) if tied["pads"] else 0.0
        good, worst = lim["ground_tie_mm"]["good"], lim["ground_tie_mm"]["max"]
        for pad in tied["pads"]:
            distance = pad["tie_mm"]
            severity = 1.0 if distance is None else ramp(distance, good, worst)
            if severity:
                ground_lost += share * severity
                if distance is None:
                    where = "không tới được via hay chân xuyên lỗ GND nào, cả qua vùng đổ đồng lẫn qua track"
                else:
                    where = (f"via hoặc chân xuyên lỗ GND gần nhất ({pad['tie']}) cách mép pad {distance:.2f} mm "
                             + ("theo track" if pad["how"] == "track" else "trên cùng vùng đổ đồng"))
                self.finding("R_GND_TIE", "routing", share * severity, f"pad GND {pad['pad']}: {where}",
                             f"đặt một via GND cách mép pad <= {good} mm; pad nối với via qua zone, không cần track", ref=pad["pad"].split(".")[0], xy=tuple(pad["at"]))

        # --- đầu track hở
        dangling = [point for copper in coppers.values() for point in copper.dangling()]
        self.metrics["dangling_ends"] = len(dangling)
        if dangling:
            self.finding("R_DANGLING", "routing", min(10.0, 2.0 * len(dangling)), f"{len(dangling)} đầu track không chạm pad/via/track, ví dụ {dangling[0]}",
                         "xoá đoạn thừa hoặc nối cho tới pad", xy=dangling[0], value=len(dangling))
        self.metrics["routing_scale"] = 100.0 / (90.0 + pair_points)

    def _sharp_corners(self):
        ends = collections.defaultdict(list)
        for segment in self.board.segments:
            if segment["kind"] != "segment":
                continue
            for point, other in ((segment["a"], segment["b"]), (segment["b"], segment["a"])):
                ends[(segment["net"], segment["layer"], round(point[0], 3), round(point[1], 3))].append(other)
        pads = self.board.pads()
        out = []
        for (net, layer, x, y), others in ends.items():
            if len(others) != 2:
                continue
            if any(pad.net == net and pad.on_layer(layer) and pad.contains((x, y), 0.01) for pad in pads):
                continue
            if any(via["net"] == net and math.dist(via["at"], (x, y)) < via["size"] / 2 for via in self.board.vias):
                continue
            v1, v2 = (others[0][0] - x, others[0][1] - y), (others[1][0] - x, others[1][1] - y)
            n1, n2 = math.hypot(*v1), math.hypot(*v2)
            if n1 < 1e-6 or n2 < 1e-6:
                continue
            cosine = (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)
            if cosine > -0.05:           # góc giữa hai đoạn <= ~93°, tức gập >= ~87°
                out.append((x, y))
        return out

    # ------------------------------------------------------------------ cổng: DRC native
    def check_drc(self):
        if self.drc is None:
            self.metrics["drc"] = "NOT_RUN"
            return False
        violations = [v for v in self.drc.get("violations", []) if not v.get("excluded")]
        errors = [v for v in violations if v.get("severity") == "error"]
        unconnected = self.drc.get("unconnected_items", [])
        parity = self.drc.get("schematic_parity", [])
        kinds = collections.Counter(f"{v.get('severity')}:{v.get('type')}" for v in violations)
        self.metrics["drc"] = {"errors": len(errors), "warnings": len(violations) - len(errors), "unconnected": len(unconnected),
                               "parity": len(parity), "by_kind": dict(kinds), "kicad_version": self.drc.get("kicad_version")}
        for violation in errors[:20]:
            position = (violation.get("items") or [{}])[0].get("pos", {})
            self.gate("G_DRC", f"DRC: {violation.get('description', violation.get('type'))}", "sửa tại vị trí DRC báo", xy=(position.get("x"), position.get("y")), type=violation.get("type"))
        for item in unconnected[:20]:
            names = [entry.get("description", "") for entry in item.get("items", [])]
            self.gate("G_DRC_UNCONNECTED", f"DRC: chưa nối {names}", "nối hai đối tượng này bằng đồng rồi fill lại zone")
        for item in parity[:20]:
            self.gate("G_DRC_PARITY", f"DRC: lệch schematic – {item.get('description', item.get('type'))}", "đồng bộ PCB với schematic")
        bound = bool(self.drc_meta) and self.drc_meta.get("pcb_sha256") == self.board.sha256
        if self.drc_meta and not bound:
            self.gate("G_DRC_STALE", "drc.json được chạy trên một file board khác (SHA256 không khớp)", "chạy lại refkit/drc.py trên đúng file board này")
        self.metrics["drc_bound_to_this_file"] = bound
        return bound

    # ------------------------------------------------------------------ tổng hợp
    def run(self):
        self.check_capture()
        self.check_placement()
        self.check_routing()
        bound = self.check_drc()
        placement = max(0.0, 100.0 - sum(f["lost"] for f in self.findings if f["group"] == "placement"))
        routed = self.metrics.get("routed", False)
        routing = None
        if routed:
            routing = max(0.0, 100.0 - sum(f["lost"] for f in self.findings if f["group"] == "routing") * self.metrics.pop("routing_scale", 1.0))
        weights = self.lim["weights"]
        total = placement if routing is None else weights["placement"] * placement + weights["routing"] * routing
        uncapped = total
        if self.gates:
            total = min(total, 49.0)             # board còn lỗi HARD không bao giờ xếp trên board sạch
            status = "FAIL"
        elif not routed:
            status = "PLACED"
        elif self.drc is not None and bound:
            status = "PASS"
        else:
            status = "ROUTED_UNVERIFIED"
        if self.baseline:
            self.metrics["vs_reference"] = {key: round(self.metrics[key] / self.baseline[key], 2) for key in ("area_mm2", "hpwl_mm", "track_len_mm")
                                            if self.baseline.get(key) and self.metrics.get(key) is not None}
            self.metrics["vs_reference"]["vias"] = f"{self.metrics.get('vias', 0)} / {self.baseline.get('vias', 0)}"
        capture_ok = not any(g["check"].startswith(("G_REF", "G_FOOTPRINT", "G_PAD_MAP", "G_NET", "G_OUTLINE")) for g in self.gates)
        placement_ok = capture_ok and not any(g["check"] in ("G_OVERLAP", "G_OFF_BOARD") for g in self.gates)
        return {"tool": VERSION, "topology": self.topo["id"], "name": self.topo["name"], "pcb": os.path.basename(self.board.path), "pcb_sha256": self.board.sha256,
                "status": status,
                "levels": {"L0_capture": capture_ok, "L1_placement": placement_ok, "L2_routing": status == "PASS"},
                "score": {"total": round(total, 1), "placement": round(placement, 1), "routing": None if routing is None else round(routing, 1),
                          "before_hard_cap": round(uncapped, 1)},
                "hard_count": len(self.gates), "gates": self.gates,
                "findings": sorted(self.findings, key=lambda item: -item["lost"]), "metrics": self.metrics}


def load_baseline(topology_id, root=ROOT):
    path = os.path.join(root, "refdesigns", "baselines.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as handle:
        return json.load(handle).get(topology_id)


def score_file(topology_id, pcb, drc_path=None, limits=None, root=ROOT, baseline="auto"):
    components, topologies = load_dataset(root)
    if topology_id not in topologies:
        raise SystemExit(f"không có topology {topology_id}")
    if baseline == "auto":
        baseline = load_baseline(topology_id, root)
    drc = meta = None
    if drc_path:
        with open(drc_path, encoding="utf-8") as handle:
            drc = json.load(handle)
        meta_path = os.path.splitext(drc_path)[0] + ".meta.json"
        if os.path.exists(meta_path):
            with open(meta_path, encoding="utf-8") as handle:
                meta = json.load(handle)
    return Scorer(topologies[topology_id], components, model.Board(pcb), limits or load_limits(), drc, meta, baseline).run()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--topo", required=True)
    parser.add_argument("--pcb", required=True)
    parser.add_argument("--drc", help="JSON của kicad-cli pcb drc; cạnh nó nên có <tên>.meta.json do refkit/drc.py ghi")
    parser.add_argument("--out")
    args = parser.parse_args()
    report = score_file(args.topo, args.pcb, args.drc)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=1, ensure_ascii=False)
    score = report["score"]
    print(f"{report['topology']} {report['status']} total={score['total']} placement={score['placement']} routing={score['routing']} hard={report['hard_count']}")
    for item in report["gates"][:15]:
        print(f"  [HARD] {item['check']}: {item['msg']} -> {item['fix']}")
    for item in report["findings"][:15]:
        print(f"  [-{item['lost']:.1f}] {item['check']}: {item['msg']} -> {item['fix']}")
    sys.exit(1 if report["hard_count"] else 0)


if __name__ == "__main__":
    main()
