#!/usr/bin/env python3
"""Biên dịch một bản layout viết tay (plan.json) thành board KiCad. Chạy bằng Python của KiCad (cần pcbnew):

    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" -m refkit.plan --topo T01 --plan refdesigns/T01_usbc_sink_5v/plan.json --out refdesigns/T01_usbc_sink_5v/board.kicad_pcb
    ... --stage place      chỉ đặt linh kiện (bài L1), không đi dây
    ... --pads             in toạ độ mọi pad sau khi đặt, để viết tuyến

Công cụ KHÔNG tự tìm đường và không gọi autorouter: nó đặt footprint, track, via và zone đúng
toạ độ ghi trong plan, fill zone bằng KiCad rồi lưu. Mọi quyết định hình học nằm trong plan,
mỗi mục có trường "why". Cú pháp tuyến: xem refkit/route_lang.py và refkit/HAND_LAYOUT.md.

Cạnh board nó ghi <tên>.kicad_pro (luật thiết kế, net class) và <tên>.kicad_dru (luật riêng của KiCad:
vùng đổ đồng cách một track rộng w đúng w, mỗi bề rộng có trên board một luật; xem pour_rules).
KiCad fill zone và chạy DRC theo cả hai file đó.

plan.json:
  {"topology": "T01",
   "board": {"w": 14, "h": 12},
   "rules": {...}                                   tuỳ chọn, ghi đè DEFAULT_RULES
   "placement": {"J1": {"at": [7, 3.4], "rot": 0, "why": "..."}, ...},
   "zones": [{"net": "GND", "layers": ["B.Cu"], "solid": false, "rect": [x1, y1, x2, y2], "clearance": 0.25, "why": "..."}],
                                                    "rect" tuỳ chọn; "clearance": khe giữa đồng của zone và đồng khác net, mặc định 0.25 mm
                                                    (khe hở GỐC: quanh một track rộng w hơn mức đó, khe hở là w theo luật trong .kicad_dru)
   "keepouts": [{"rect": [x1, y1, x2, y2], "layers": ["F.Cu"], "deny": ["zones"], "why": "..."}],
                                                    tuỳ chọn: vùng cấm (rule area của KiCad). "deny" gồm "zones" (không đổ đồng), "tracks", "vias";
                                                    mặc định chỉ "zones". Ví dụ: không đổ đồng lớp trên dưới thân cảm biến MEMS LGA (ST TN0018),
                                                    không đồng nào dưới cảm biến ẩm ngoài pad (Sensirion SHT4x)
   "silk_refs": false                               tuỳ chọn: true để in refdes lên silkscreen
   "routes": [{"net": "CC1", "layer": "F.Cu", "width": 0.25, "path": ["J1.A5", "s 1.0", "d:R1.1"], "why": "..."},
              {"pair": ["USB_DP", "USB_DN"], "from": ["J1.B6", "J1.A7"], "path": ["y=18.0"], "tails": [["sw 0.3", "U1.5"], ["y=19.3", "sw 0.3", "U1.6"]],
               "width": 0.25, "gap": 0.25, "why": "..."},               cặp vi sai: một đường tâm, hai track song song (route_lang.expand_pair)
              {"net": "GND", "via_at": ["C1.2", "s 1.05"], "why": "..."}],     via không track: chỉ đặt một via ở điểm cuối của lời chỉ chỗ.
                                                                         Pad GND không đi dây: pad nối với via này qua zone (refkit/ground.py đo lại)
   "stitch": {"net": "GND", "grid_mm": 5.0, "reach_mm": 3.6, "fence_reach_mm": 2.5, "fence_classes": ["power", "diff"], "gap_mm": 0.5, "edge_mm": 0.5,
              "via_mm": [0.6, 0.3], "why": "..."}}
                                                    tuỳ chọn: via khâu và hàng via chắn. Đây là chỗ DUY NHẤT plan ghi luật chứ không ghi toạ độ: sau khi đặt xong
                                                    track và via của người viết, refkit/stitch.py tính chỗ đứng của từng via (hàng chắn dọc track nguồn và cặp vi sai,
                                                    lưới, rồi lấp chỗ còn hở), công cụ đặt đúng các via đó rồi mới fill zone. Kết quả xác định; refkit.stitch kiểm lại.
"""
import argparse
import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import diffpair, route_lang, stitch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_RULES = {
    "min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3,
    "min_via_annular_width": 0.13, "min_copper_edge_clearance": 0.3, "min_hole_clearance": 0.25, "min_hole_to_hole": 0.25,
}
DEFAULT_CLASSES = {
    "Default": {"clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3},
    "Power": {"clearance": 0.2, "track_width": 0.5, "via_diameter": 0.6, "via_drill": 0.3},
}
# Khe giữa vùng đổ đồng và đồng khác net. KiCad mặc định 0.5 mm cho zone mới: với khe đó vùng đổ không len được tới đầu một chân TSSOP bước 0.65 mm,
# nên pad GND buộc phải có track. 0.25 mm là giá trị hay gặp nhất ở các board tham chiếu ngoài (0.2-0.508 mm; evidence/external/ground.json).
# Phải bằng ground_house.zone_clearance_mm của refkit/limits.json (refkit/selftest.py kiểm).
ZONE_CLEARANCE = 0.25
# Khe giữa vùng đổ đồng và một track rộng w phải bằng k x w (yêu cầu của chủ repo: "pour zone cho trace nguồn rộng w thì clearance bằng w"; k = 1).
# KiCad không có ô nào ghi "khe hở = bề rộng track", nên pour_rules() viết mỗi bề rộng lớn hơn ZONE_CLEARANCE thành một luật riêng trong board.kicad_dru:
# cả zone filler lẫn DRC của KiCad đọc file đó. Phải bằng ground_house.pour_gap_over_track_width của refkit/limits.json (refkit/selftest.py kiểm).
POUR_GAP_OVER_TRACK_WIDTH = 1.0
# Net class của các cặp vi sai mà KiCad nhận ra theo tên net (…P/…N, …+/…-): "DP Width" / "DP Gap" là số mà công cụ Route Differential Pair
# (menu Route, phím 6) của KiCad lấy khi vẽ cặp bằng tay trên board này. Cặp mang tên khác (RS485_A/RS485_B) thì công cụ đó không nhận, nên không gán.
PAIR_CLASS = {"clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3,
              "diff_pair_width": 0.25, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25}
# Khe pad dán - pad dán (khác net) nhỏ nhất xưởng phổ thông nhận: JLCPCB 0.15 mm (trang năng lực, 12/2026; track-track 0.10 mm).
# Chỉ dùng làm sàn cho khe giữa các pad của CHÍNH một footprint bước nhỏ (footprint_gap_rules); mọi khe khác giữ khe hở của net class.
# Board làm ở xưởng khác: ghi "fab_min_pad_gap" trong "rules" của plan.json.
FAB_MIN_CLEARANCE = 0.15


def load_dataset():
    with open(os.path.join(ROOT, "dataset", "components.json"), encoding="utf-8") as handle:
        components = json.load(handle)["components"]
    with open(os.path.join(ROOT, "dataset", "topologies.json"), encoding="utf-8") as handle:
        topologies = {item["id"]: item for item in json.load(handle)["topologies"]}
    return components, topologies


def pad_nets(topology, components):
    """{(ref, số pad): tên net} theo topology."""
    parts = {part["ref"]: part for part in topology["parts"]}
    out = {}
    for net in topology["nets"]:
        for node in net["nodes"]:
            ref, _, pin = node.partition(".")
            for number in components[parts[ref]["part"]]["pins"][pin]:
                out[(ref, number)] = net["name"]
    return out


def write_project(path, topology, plan):
    rules = {key: value for key, value in {**DEFAULT_RULES, **plan.get("rules", {})}.items() if key != "fab_min_pad_gap"}   # khoá riêng của refkit, không phải luật KiCad
    sheet = {"wire_width": 6, "bus_width": 12}
    diff = [net["name"] for net in topology["nets"] if net["class"] == "diff"]
    paired = [name for name in diff if (diffpair.complement(name) or (None,))[0] in diff]
    known = {**DEFAULT_CLASSES, **({"DiffPair": PAIR_CLASS} if paired else {}), **plan.get("net_classes", {})}
    classes = [{"name": name, **values, **sheet} for name, values in known.items()]
    power = [net["name"] for net in topology["nets"] if net["class"] in ("power", "gnd")]
    project = {"board": {"design_settings": {"rules": rules}},
               "net_settings": {"classes": classes, "netclass_assignments": None,
                                "netclass_patterns": [{"netclass": "Power", "pattern": name} for name in power]
                                                     + [{"netclass": "DiffPair", "pattern": name} for name in paired]}}
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(project, handle, indent=2)


def pour_rules(widths, base=ZONE_CLEARANCE, factor=POUR_GAP_OVER_TRACK_WIDTH):
    """Nội dung file luật riêng của KiCad (.kicad_dru): vùng đổ đồng cách một track rộng w đúng factor x w, cho mọi bề rộng có trên board.

    Mỗi bề rộng một luật, điều kiện là một khoảng bề rộng không chồng nhau nên thứ tự luật không quan trọng. Track có factor x w không lớn hơn `base`
    thì không có luật: zone giữ khe hở gốc của nó (một luật riêng sẽ THAY khe hở gốc chứ không cộng thêm). Pad và via không thuộc luật này.
    """
    steps = sorted({round(float(width), 4) for width in widths if factor * float(width) > base + 1e-9})
    lines = ["(version 1)",
             "# Sinh bởi refkit/plan.py từ plan.json; không sửa tay. Board Setup > Design Rules > Custom Rules của KiCad hiện đúng nội dung này.",
             f"# Quy ước: đổ đồng quanh một track rộng w thì khe hở = {factor:g} x w. Khe hở gốc của zone là {base:g} mm,",
             "# nên chỉ track rộng hơn mức đó mới cần luật; track hẹp hơn, pad và via giữ khe hở gốc."]
    for index, width in enumerate(steps):
        upper = f" && B.Width < {steps[index + 1]:g}mm" if index + 1 < len(steps) else ""
        lines += [f'(rule "pour_gap_track_{width:g}mm"',
                  f'  (condition "A.Type == \'Zone\' && B.Type == \'Track\' && B.Width >= {width:g}mm{upper}")',
                  f"  (constraint clearance (min {round(factor * width, 4):g}mm)))"]
    return "\n".join(lines) + "\n"


def footprint_gap_rules(board, clearance, floor_gap=FAB_MIN_CLEARANCE):
    """Luật riêng (.kicad_dru) cho footprint có hai pad khác net đứng sát nhau hơn `clearance` (LGA, QFN, WLCSP bước 0.5 mm trở xuống).

    Khe giữa các pad của CHÍNH footprint đó do land pattern của nhà sản xuất quyết định (LGA-12 2x2 mm bước 0.5 mm: pad 0.35 mm, khe 0.15 mm),
    nên luật chỉ hạ khe hở cho cặp pad cùng footprint, xuống đúng khe nhỏ nhất của land pattern; track, via, zone và pad của linh kiện khác vẫn
    giữ `clearance`. Khe dưới FAB_MIN_CLEARANCE thì dừng: footprint đó không gia công được ở xưởng phổ thông.
    Khe đo trên hộp bao của pad: đúng với pad chữ nhật theo trục, nhỏ hơn hoặc bằng khe thật với pad bo góc (nên luật không bao giờ lỏng hơn thực tế).
    """
    import pcbnew

    lines = []
    for footprint in sorted(board.GetFootprints(), key=lambda item: item.GetReference()):
        boxes = []
        for pad in footprint.Pads():
            if not pad.IsOnCopperLayer():                # lỗ dán thiếc riêng (pad chỉ có F.Paste) không phải đồng
                continue
            box = pad.GetBoundingBox()
            boxes.append((pad.GetNetCode(), pad.GetNumber(), [pcbnew.ToMM(value) for value in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())]))
        smallest = None
        for index, (net_a, number_a, a) in enumerate(boxes):
            for net_b, number_b, b in boxes[index + 1:]:
                if net_a == net_b and net_a != 0:
                    continue
                if number_a and number_a == number_b:      # cùng số chân = cùng một chân của linh kiện
                    continue
                dx = max(b[0] - a[2], a[0] - b[2], 0.0)
                dy = max(b[1] - a[3], a[1] - b[3], 0.0)
                gap = math.hypot(dx, dy)
                smallest = gap if smallest is None else min(smallest, gap)
        if smallest is None or smallest >= clearance - 1e-6:
            continue
        reference = footprint.GetReference()
        if smallest < floor_gap - 1e-6:
            raise SystemExit(f"{reference}: hai pad khác net cách nhau {smallest:.3f} mm, dưới khả năng gia công {floor_gap} mm")
        floor = math.floor(smallest / 0.005 + 1e-6) * 0.005
        lines += [f"# land pattern của {footprint.GetFPID().GetLibItemName()}: pad khác net cách nhau {smallest:.3f} mm",
                  f'(rule "pad_gap_{reference}"',
                  f"  (condition \"A.Type == 'Pad' && B.Type == 'Pad' && A.memberOfFootprint('{reference}') && B.memberOfFootprint('{reference}')\")",
                  f"  (constraint clearance (min {floor:g}mm)))"]
    return lines


def write_library_table(board_dir, topology, components, fp_dir=None):
    """fp-lib-table cạnh board cho các thư viện footprint riêng của refkit (refkit/footprints/<tên>.pretty): KiCad mở board
    và chạy DRC sẽ tìm được footprint gốc (không báo lib_footprint_issues). Đường dẫn tương đối theo ${KIPRJMOD}."""
    own = os.path.join(ROOT, "refkit", "footprints")
    libraries = sorted({components[part["part"]]["footprint"].split(":", 1)[0] for part in topology["parts"]})
    local = [name for name in libraries if footprint_dir(name, fp_dir) == os.path.join(own, name + ".pretty")]
    path = os.path.join(board_dir, "fp-lib-table")
    if not local:
        return None
    lines = ["(fp_lib_table", "  (version 7)"]
    for name in local:
        relative = os.path.relpath(os.path.join(own, name + ".pretty"), board_dir).replace(os.sep, "/")
        lines.append(f'  (lib (name "{name}")(type "KiCad")(uri "${{KIPRJMOD}}/{relative}")(options "")(descr "refkit: footprint riêng"))')
    lines.append(")")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    return path


def footprint_dir(library, override=None):
    # refkit/footprints/<thư viện>.pretty: footprint KiCad không có sẵn (ví dụ Refkit:ABLIC_SNT-6A), tìm trước thư viện chuẩn
    candidates = [override, os.path.join(ROOT, "refkit", "footprints"),
                  os.environ.get("KICAD10_FOOTPRINT_DIR"), os.environ.get("KICAD9_FOOTPRINT_DIR"), os.environ.get("KICAD8_FOOTPRINT_DIR"),
                  os.path.join(os.path.dirname(os.path.dirname(sys.executable)), "share", "kicad", "footprints"), "/usr/share/kicad/footprints"]
    for base in candidates:
        if base and os.path.isdir(os.path.join(base, library + ".pretty")):
            return os.path.join(base, library + ".pretty")
    raise SystemExit(f"không tìm thấy thư viện footprint {library}.pretty; truyền --fp-dir")


def build(topology, components, plan, out_path, stage="route", fp_dir=None, show_pads=False, collect=None):
    """Dựng board từ plan. `collect` (tuỳ chọn): một list nhận lại mọi (route, net, tracks, vias) đã khai triển, để công cụ khác
    (refkit/rulebook.py) dựng thêm đồng đổ bám đúng đường tâm của route mà không phải dịch lại cú pháp tuyến."""
    import pcbnew

    def mm(value):
        return pcbnew.FromMM(float(value))

    def at(x, y):
        return pcbnew.VECTOR2I(mm(x), mm(y))

    board = pcbnew.BOARD()
    width, height = plan["board"]["w"], plan["board"]["h"]
    corners = [(0, 0), (width, 0), (width, height), (0, height)]
    for start, end in zip(corners, corners[1:] + corners[:1]):
        edge = pcbnew.PCB_SHAPE(board)
        edge.SetShape(pcbnew.SHAPE_T_SEGMENT)
        edge.SetStart(at(*start))
        edge.SetEnd(at(*end))
        edge.SetLayer(pcbnew.Edge_Cuts)
        edge.SetWidth(mm(0.1))
        board.Add(edge)

    nets = {}

    def net(name):
        if name not in nets:
            nets[name] = pcbnew.NETINFO_ITEM(board, name)
            board.Add(nets[name])
        return nets[name]

    wanted = pad_nets(topology, components)
    pads, boxes = {}, {}
    missing = [part["ref"] for part in topology["parts"] if part["ref"] not in plan["placement"]]
    if missing:
        raise SystemExit(f"plan thiếu vị trí cho: {missing}")
    for part in topology["parts"]:
        ref = part["ref"]
        spot = plan["placement"][ref]
        spot = {"at": spot[:2], "rot": spot[2] if len(spot) > 2 else 0} if isinstance(spot, list) else spot
        library, name = components[part["part"]]["footprint"].split(":", 1)
        footprint = pcbnew.FootprintLoad(footprint_dir(library, fp_dir), name)
        if footprint is None:
            raise SystemExit(f"không nạp được footprint {library}:{name}")
        footprint.SetFPID(pcbnew.LIB_ID(library, name))
        footprint.SetReference(ref)
        footprint.SetValue(part.get("value") or part["part"])
        if not plan.get("silk_refs", False):                 # board vài chục mm2: chữ refdes đè lên pad; refdes vẫn còn trên lớp Fab
            footprint.Reference().SetVisible(False)
        board.Add(footprint)
        footprint.SetPosition(at(*spot["at"]))
        footprint.SetOrientationDegrees(spot.get("rot", 0))
        for pad in footprint.Pads():
            number = pad.GetNumber()
            name_of_net = wanted.get((ref, number))
            if name_of_net:
                pad.SetNet(net(name_of_net))
            position = pad.GetPosition()
            pads.setdefault(f"{ref}.{number}", []).append((round(pcbnew.ToMM(position.x), 4), round(pcbnew.ToMM(position.y), 4)))
            box = pad.GetBoundingBox()
            boxes.setdefault(f"{ref}.{number}", []).append(tuple(round(pcbnew.ToMM(value), 4) for value in (box.GetLeft(), box.GetTop(), box.GetRight(), box.GetBottom())))
    if show_pads:
        for key in sorted(pads, key=lambda item: (item.split(".")[0], item)):
            ref, number = key.split(".", 1)
            print(f"{key:12} {wanted.get((ref, number), '-'):12} " + "  ".join(f"({x:.3f}, {y:.3f})" for x, y in pads[key]))

    counts = {"tracks": 0, "vias": 0, "zones": 0}
    widths = []                                              # bề rộng của mọi đoạn track đã đặt: mỗi bề rộng một luật khe hở đồng đổ (pour_rules)
    if stage == "route":
        layer_id = {"F.Cu": pcbnew.F_Cu, "B.Cu": pcbnew.B_Cu}
        expanded = []                                        # [(route, net, tracks, vias)]; một route "pair" cho hai net
        for index, route in enumerate(plan.get("routes", [])):
            names = route["pair"] if "pair" in route else [route["net"]]
            if "via_at" in route and ("path" in route or "pair" in route):
                raise SystemExit(f"route #{index} ({' / '.join(names)}): via_at không đi cùng path hay pair")
            if "via_at" not in route and "path" not in route:
                raise SystemExit(f"route #{index} ({' / '.join(names)}): thiếu path (hoặc via_at)")
            for name in names:
                if name not in nets:
                    raise SystemExit(f"route #{index}: net {name} không có trong topology")
            try:
                if "pair" in route:
                    expanded += [(route, name, tracks, vias) for name, tracks, vias in route_lang.expand_pair(route, pads, boxes)]
                elif "via_at" in route:                      # via không track: đường chỉ chỗ chỉ dùng để tính điểm đặt via
                    expanded.append((route, route["net"], [], [route_lang.via_spot(route["via_at"], pads, boxes)]))
                else:
                    tracks, vias = route_lang.expand(route["path"], pads, route.get("layer", "F.Cu"), route.get("width", 0.25), boxes)
                    expanded.append((route, route["net"], tracks, vias))
            except route_lang.RouteError as error:
                raise SystemExit(f"route #{index} ({' / '.join(names)}): {error}")
        if collect is not None:
            collect.extend(expanded)
        for route, name, tracks, vias in expanded:
            for track in tracks:
                for start, end in zip(track["points"], track["points"][1:]):
                    segment = pcbnew.PCB_TRACK(board)
                    segment.SetStart(at(*start))
                    segment.SetEnd(at(*end))
                    segment.SetWidth(mm(track["width"]))
                    widths.append(track["width"])
                    segment.SetLayer(layer_id[track["layer"]])
                    segment.SetNet(nets[name])
                    board.Add(segment)
                    counts["tracks"] += 1
            for point in vias:
                via = pcbnew.PCB_VIA(board)
                via.SetPosition(at(*point))
                via.SetViaType(pcbnew.VIATYPE_THROUGH)
                via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                size, drill = route.get("via", [0.6, 0.3])           # "via": [đường kính, lỗ khoan] tuỳ chọn cho route này
                try:
                    via.SetWidth(pcbnew.F_Cu, mm(size))        # KiCad 9+: via có padstack theo lớp
                except TypeError:
                    via.SetWidth(mm(size))
                via.SetDrill(mm(drill))
                via.SetNet(nets[name])
                board.Add(via)
                counts["vias"] += 1
        inset = plan.get("zone_inset", 0.0)
        for zone_plan in plan.get("zones", []):
            for layer in zone_plan["layers"]:
                zone = pcbnew.ZONE(board)
                zone.SetLayer(layer_id[layer])
                zone.SetNet(nets[zone_plan["net"]])
                outline = zone.Outline()
                outline.NewOutline()
                x1, y1, x2, y2 = zone_plan.get("rect", (inset, inset, width - inset, height - inset))       # "rect": chỉ đổ một phần board (ví dụ phía sau hàng rào cách ly)
                for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
                    outline.Append(mm(x), mm(y))
                zone.SetMinThickness(mm(zone_plan.get("min_thickness", 0.2)))
                zone.SetLocalClearance(mm(zone_plan.get("clearance", ZONE_CLEARANCE)))
                if zone_plan.get("solid", False):
                    zone.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
                board.Add(zone)
                counts["zones"] += 1
        for keepout_plan in plan.get("keepouts", []):
            # Vùng cấm: KiCad bỏ trống vùng này khi fill zone (và cấm track/via nếu ghi trong "deny"); pad vẫn được phép.
            unknown = set(keepout_plan.get("deny", ["zones"])) - {"zones", "tracks", "vias"}
            if unknown:
                raise SystemExit(f"keepout: không hiểu deny {sorted(unknown)} (chỉ có zones, tracks, vias)")
            deny = set(keepout_plan.get("deny", ["zones"]))
            area = pcbnew.ZONE(board)
            area.SetIsRuleArea(True)
            layers = pcbnew.LSET()
            for layer in keepout_plan["layers"]:
                layers.AddLayer(layer_id[layer])
            area.SetLayerSet(layers)
            area.SetDoNotAllowZoneFills("zones" in deny)
            area.SetDoNotAllowTracks("tracks" in deny)
            area.SetDoNotAllowVias("vias" in deny)
            area.SetDoNotAllowPads(False)
            area.SetDoNotAllowFootprints(False)
            outline = area.Outline()
            outline.NewOutline()
            x1, y1, x2, y2 = keepout_plan["rect"]
            for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
                outline.Append(mm(x), mm(y))
            board.Add(area)
            counts["keepouts"] = counts.get("keepouts", 0) + 1

    write_project(os.path.splitext(out_path)[0] + ".kicad_pro", topology, plan)
    write_library_table(os.path.dirname(os.path.abspath(out_path)), topology, components, fp_dir)
    with open(os.path.splitext(out_path)[0] + ".kicad_dru", "w", encoding="utf-8", newline="\n") as handle:
        clearance = max(values["clearance"] for values in {**DEFAULT_CLASSES, **plan.get("net_classes", {})}.values())
        floor_gap = plan.get("rules", {}).get("fab_min_pad_gap", FAB_MIN_CLEARANCE)
        handle.write(pour_rules(widths) + "".join(line + "\n" for line in footprint_gap_rules(board, clearance, floor_gap)))
    pcbnew.SaveBoard(out_path, board, True)
    if stage == "route" and plan.get("stitch") and counts["zones"]:
        # Via khâu: đọc lại board vừa lưu (chưa fill) bằng bộ đọc thuần Python, để chỗ đứng của từng via được tính bằng đúng đoạn mã mà `refkit.stitch --house` dùng khi kiểm.
        rule = plan["stitch"]
        settings = {**stitch.house(), **{key: value for key, value in rule.items() if key not in ("net", "why")}}
        saved = model.Board(out_path)
        size, drill = settings["via_mm"]
        for item in stitch.place(saved, stitch.fence_nets(saved, topology, tuple(settings["fence_classes"])), settings):
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(at(*item["at"]))
            via.SetViaType(pcbnew.VIATYPE_THROUGH)
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            try:
                via.SetWidth(pcbnew.F_Cu, mm(size))
            except TypeError:
                via.SetWidth(mm(size))
            via.SetDrill(mm(drill))
            via.SetNet(nets[rule.get("net", "GND")])
            board.Add(via)
            counts["vias"] += 1
            counts["stitch_" + item["kind"]] = counts.get("stitch_" + item["kind"], 0) + 1
        pcbnew.SaveBoard(out_path, board, True)
    if counts["zones"]:
        board = pcbnew.LoadBoard(out_path)               # nạp lại để zone fill dùng luật trong .kicad_pro và luật riêng trong .kicad_dru
        pcbnew.ZONE_FILLER(board).Fill(board.Zones())
        pcbnew.SaveBoard(out_path, board, True)
    return {"board": out_path, "footprints": len(topology["parts"]), "nets": len(nets), **counts, "kicad": pcbnew.Version()}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--topo", required=True)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--stage", choices=("place", "route"), default="route")
    parser.add_argument("--pads", action="store_true")
    parser.add_argument("--fp-dir", help="thư mục chứa các thư viện *.pretty của KiCad")
    args = parser.parse_args()
    components, topologies = load_dataset()
    with open(args.plan, encoding="utf-8") as handle:
        plan = json.load(handle)
    if plan.get("topology", args.topo) != args.topo:
        raise SystemExit(f"plan viết cho {plan['topology']}, không phải {args.topo}")
    result = build(topologies[args.topo], components, plan, os.path.abspath(args.out), args.stage, args.fp_dir, args.pads)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
