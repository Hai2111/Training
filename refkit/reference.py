#!/usr/bin/env python3
"""Quản lý bộ thiết kế tham chiếu trong refdesigns/ (Python thuần, không cần KiCad).

    python -m refkit.reference rebuild   chấm lại mọi thiết kế, ghi score.json, baselines.json, NOTES.md, README.md
    python -m refkit.reference check     chấm lại và so với file đã commit; khác là lỗi (dùng trong CI)

`check` còn bắt buộc sáu chuẩn riêng của bộ tham chiếu (không phải luật chấm điểm): 0 lỗi hình học chặn (refkit/geometry.py), cặp vi sai khớp
con số DRC của KiCad (pairs.json), quy ước nối đất (refkit/ground.py: house_problems; ngưỡng ở refkit/limits.json mục ground_house):
pad GND không đi dây, via cạnh pad + zone; đồng đổ cách một track rộng w không dưới w và phủ kín mọi via GND; board.kicad_dru khớp các bề rộng track;
thứ tự dòng nguồn (refkit/flow.py: problems): nguồn cấp -> (TVS) -> pad tụ -> pad tải, không tụ hay TVS nào treo trên nhánh rẽ;
chỗ trống quanh track (refkit/room.py: problems; ngưỡng ở refkit/limits.json mục room_house): ngoài vùng thoát quanh pad của nó, không track nào đứng cách đồng khác net
dưới 0.5 mm trong khi phía bên kia còn chỗ; trong vùng thoát, chỉ đồng của chính linh kiện track đang rời mới được đứng gần hơn 0.5 mm; cặp vi sai tính như một dây;
và via khâu, hàng via chắn (refkit/stitch.py: problems; ngưỡng ở refkit/limits.json mục stitch_house): mỗi pad GND dán có không quá hai via quanh nó, hai via GND không
cùng một pad không đứng sát nhau, mọi chỗ đặt được via khâu đều có một chỗ nối đất trong tầm, và dọc hai bên track nguồn, cặp vi sai, chỗ nào đặt được via chắn thì có.

Mỗi thư mục refdesigns/Txx_<tên>/ gồm:
  plan.json          bản layout viết tay: vị trí, tuyến, lý do (nguồn sự thật)
  board.kicad_pcb    do refkit/plan.py biên dịch từ plan.json bằng KiCad
  board.kicad_pro    luật thiết kế đã dùng
  board.kicad_dru    luật riêng của KiCad do refkit/plan.py sinh: khe giữa vùng đổ đồng và một track rộng w bằng w (zone filler và DRC của KiCad đều đọc file này)
  drc.json           DRC native của KiCad;  drc.meta.json: SHA256 của board và của board.kicad_dru lúc chạy DRC
  score.json         kết quả refkit/score.py (metrics.geometry: kiểm hình học từng net; metrics.pad_entry: cách track vào pad; đều từ refkit/geometry.py;
                     metrics.ground: pad GND nối đất thế nào, từ refkit/ground.py; metrics.supply_flow: thứ tự dòng nguồn, từ refkit/flow.py;
                     metrics.room: chỗ trống quanh track, từ refkit/room.py; metrics.stitch: via khâu và hàng via chắn, từ refkit/stitch.py)
  pairs.json         chỉ ở thiết kế có cặp vi sai KiCad nhận ra theo tên net: số đo cặp của refkit/diffpair.py kèm con số DRC của chính KiCad
                     (python -m refkit.diffpair board.kicad_pcb --kicad --json pairs.json); `check` kiểm rằng hai bên khớp nhau trên đúng file board này
  board.png          ảnh hai lớp đồng
  NOTES.md           sinh tự động từ các file trên
"""
import glob
import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import diffpair, flow, geometry, ground, room, stitch
from refkit import plan as planning
from refkit import score as scoring

ROOT = scoring.ROOT
BASELINE_KEYS = ("ratsnest_crossings", "area_mm2", "hpwl_mm", "track_len_mm", "vias")


def carries(width_mm, rise=10.0, copper_um=35.0):
    """Dòng (A) theo công thức đồ thị IPC-2221 cho dây dẫn lớp ngoài. Ước lượng."""
    area_mil2 = (width_mm / 0.0254) * (copper_um / 25.4)
    return 0.048 * rise ** 0.44 * area_mil2 ** 0.725


def via_carries(drill_mm, plating_um=20.0, rise=10.0):
    """Dòng (A) một via chịu được: cùng công thức IPC-2221, tiết diện là thành lỗ mạ (chu vi lỗ x bề dày mạ). Ước lượng."""
    area_mil2 = math.pi * drill_mm * plating_um / 1000.0 / 0.0254 ** 2
    return 0.048 * rise ** 0.44 * area_mil2 ** 0.725


def pair_impedance(width_mm, gap_mm, height=1.5, relative=4.5, copper=0.035):
    """(Z0 của một track, Zdiff của cặp) theo công thức gần đúng IPC-2141 cho microstrip ghép cạnh. Ước lượng thô: board 2 lớp 1.6 mm (lõi ~1.5 mm, εr ~4.5)."""
    single = 87.0 / math.sqrt(relative + 1.41) * math.log(5.98 * height / (0.8 * width_mm + copper))
    return single, 2 * single * (1 - 0.48 * math.exp(-0.96 * gap_mm / height))


def designs():
    out = []
    for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*"))):
        if os.path.exists(os.path.join(folder, "plan.json")) and os.path.exists(os.path.join(folder, "board.kicad_pcb")):
            out.append((os.path.basename(folder)[:3], folder))
    return out


def score_design(topology_id, folder, baseline):
    drc = os.path.join(folder, "drc.json")
    return scoring.score_file(topology_id, os.path.join(folder, "board.kicad_pcb"), drc if os.path.exists(drc) else None, baseline=baseline)


def notes(topology, folder, plan, report):
    metrics = report["metrics"]
    drc = metrics.get("drc")
    meta_path = os.path.join(folder, "drc.meta.json")
    meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}
    lines = [f"# {topology['id']} {topology['name']} — thiết kế tham chiếu", "",
             f"> {topology['intent']}", "",
             "Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.", "",
             "![hai lớp đồng](board.png)", "",
             "## Kết quả", "",
             "| Mục | Giá trị |", "|---|---|",
             f"| Trạng thái | **{report['status']}** |",
             f"| Điểm | tổng {report['score']['total']} · bố trí {report['score']['placement']} · đi dây {report['score']['routing']} |",
             f"| Board | {metrics['board_mm'][0]} x {metrics['board_mm'][1]} mm = {metrics['area_mm2']} mm² (dataset gợi ý {metrics['suggested_area_mm2']} mm²; tổng courtyard {metrics['courtyard_area_mm2']} mm²) |",
             f"| Track / via | {metrics['tracks']} đoạn, {metrics['track_len_mm']} mm / {metrics['vias']} via ({metrics.get('vias_by_class', {})}) |",
             f"| Giao cắt ratsnest / HPWL | {metrics['ratsnest_crossings']} / {metrics['hpwl_mm']} mm |"]
    shapes = metrics.get("geometry")
    if shapes:
        review = ", ".join(f"{name} {shapes[name]}" for name in geometry.REVIEW if shapes[name]) or "không có"
        lines.append(f"| Hình học từng net (`refkit/geometry.py`) | {sum(shapes[name] for name in geometry.BLOCKING)} lỗi chặn "
                     f"({', '.join(f'{name} {shapes[name]}' for name in geometry.BLOCKING)}); mục chỉ để xem xét: {review} |")
    tied = metrics.get("ground")
    if tied and tied.get("smd_pads"):
        house = scoring.load_limits()["ground_house"]
        spread = tied["tie_mm"]
        lines.append(f"| Nối đất (`refkit/ground.py`) | {tied['smd_pads']} pad GND dán, {tied['pour_only']} pad chỉ nối bằng vùng đổ đồng, {tied['track_segments']} đoạn track GND; "
                     f"{tied['vias']} via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị {spread['p50']} mm, xa nhất {spread['max']} mm "
                     f"(quy ước của bộ tham chiếu: ≤ {house['tie_max_mm']} mm, nhìn thẳng tới được trên đồng) |")
        gaps = tied.get("pour_gap", {}).get("by_width", {})
        beside = [(width, row) for width, row in gaps.items() if row[1] is not None]
        if beside:
            lines.append("| Khe đồng đổ quanh track (`board.kicad_dru`) | " + "; ".join(f"track {width} mm: khe nhỏ nhất {row[1]} mm" for width, row in beside)
                         + f" (quy ước: khe = {house['pour_gap_over_track_width']:g} × bề rộng track, tối thiểu {house['zone_clearance_mm']} mm); "
                         f"{tied.get('uncovered_vias', 0)} via GND bị hở khỏi đồng đổ |")
    order = metrics.get("supply_flow")
    if order and order.get("parts"):
        names = {"cap": "tụ", "tvs": "TVS", "esd": "chân nguồn IC ESD"}
        counted = ", ".join(f"{value['ordered']}/{value['count']} {names.get(kind, kind)}" for kind, value in order["kinds"].items())
        lines.append(f"| Thứ tự dòng nguồn (`refkit/flow.py`) | {counted} đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; "
                     f"{order['pairs_ordered']}/{order['pairs']} cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện"
                     + ("" if not order["problems"] else "; SAI: " + " / ".join(order["problems"])) + " |")
    spare = metrics.get("room")
    if spare and spare.get("judged_mm"):
        house = scoring.load_limits()["room_house"]
        pair = spare.get("pair") or {}
        coupled = ("" if not pair.get("coupled_mm") else f"; cặp vi sai đang đi cặp: {pair['near_mm']} / {pair['coupled_mm']} mm có đồng khác net cách phía ngoài của cặp dưới {house['gap_mm']} mm "
                                                         f"(đứng giữa hành lang), {pair['squeezed_mm']} mm bị dồn về một phía")
        near = ("" if "near_judged_mm" not in spare else f"; trong vùng thoát: {spare['near_mm']} / {spare['near_judged_mm']} mm track đứng cách đồng không thuộc linh kiện nó đang rời "
                                                       f"dưới {house['gap_mm']} mm, {spare['near_runs']} đoạn")
        lines.append(f"| Chỗ trống quanh track (`refkit/room.py`) | {spare['squeezed_mm']} / {spare['judged_mm']} mm track (ngoài vùng thoát {house['escape_mm']} mm quanh pad của nó) "
                     f"đứng cách đồng khác net dưới {house['gap_mm']} mm trong khi phía bên kia còn chỗ; {spare['runs']} đoạn{near}{coupled}"
                     + ("" if not spare["problems"] else "; SAI: " + " / ".join(spare["problems"])) + " |")
    sewn = metrics.get("stitch")
    if sewn and sewn.get("ties"):
        house = scoring.load_limits()["stitch_house"]
        tie = scoring.load_limits()["ground_house"]["tie_max_mm"]
        by_vias = ", ".join(f"{count} pad có {vias} via" for vias, count in sorted(sewn["pads_by_vias"].items()))
        kinds = sewn.get("vias_by_kind") or {}
        split = f" ({kinds.get('pad', 0)} cạnh pad GND, {kinds.get('fence', 0)} via chắn, {kinds.get('stitch', 0)} via khâu)" if kinds else ""
        lines.append(f"| Via khâu và hàng via chắn (`refkit/stitch.py`) | {sewn['vias']} via GND{split} và {sewn['through']} chân xuyên lỗ GND ({sewn['per_cm2']} chỗ nối hai lớp trên mỗi cm²); "
                     f"pad GND dán theo số via trong {tie} mm quanh nó: {by_vias or 'không có pad GND dán'} (quy ước: không quá {house['pad_vias_max']}); "
                     f"{sewn['close_pairs']} cặp via GND không cùng một pad đứng cách nhau dưới {house['spacing_mm']} mm; "
                     f"rải đều: {sewn['bare_mm2']} / {sewn['able_mm2']} mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn {house['reach_mm']} mm"
                     + (f" (xa nhất {sewn['far_mm']} mm)" if sewn.get("far_mm") is not None else "")
                     + (f"; tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), {sewn['whole_beyond_pct']} % diện tích board xa mọi chỗ nối đất hơn {house['reach_mm']} mm"
                        if sewn.get("whole_beyond_pct") is not None else "")
                     + f"; hàng chắn: dọc hai bên {sewn['fence_sides_mm']} mm track nguồn và cặp vi sai, {sewn['fence_able_mm']} mm đặt được via chắn, "
                     f"{sewn['fence_open_mm']} mm trong đó chưa có chỗ nối đất nào cùng bên trong {house['fence_reach_mm']} mm; tính cả chỗ không đặt được, "
                     f"{sewn['fence_kept_mm']} mm có một chỗ nối đất cùng bên trong tầm đó"
                     + ("" if not sewn["problems"] else "; SAI: " + " / ".join(sewn["problems"])) + " |")
    entries = metrics.get("pad_entry")
    if entries and entries.get("crossings"):
        lines.append(f"| Track vào pad | {entries['crossings']} chỗ trục track cắt mép pad cùng net: {entries['clean_pct']} % vuông góc và đúng trục "
                     f"({entries['diagonal']} chéo, {entries['off_axis']} lệch trục, {entries['grazes']} chỗ đồng của đoạn gập lấn vào pad) |")
    if isinstance(drc, dict):
        lines += [f"| DRC native | KiCad {drc.get('kicad_version')}: {drc['errors']} lỗi, {drc['unconnected']} chưa nối, {drc['warnings']} cảnh báo {drc['by_kind'] if drc['by_kind'] else ''} |",
                  f"| DRC thuộc đúng file này | {'có' if metrics.get('drc_bound_to_this_file') else 'KHÔNG'} (SHA256 `{report['pcb_sha256'][:16]}…`, chạy {meta.get('utc', '?')}"
                  + (f"; kèm luật riêng `{meta['rules']}` SHA256 `{meta['rules_sha256'][:16]}…`" if meta.get("rules_sha256") else "") + ") |"]
    lines += ["", "## Bố trí (do người viết quyết định, công cụ chỉ đặt)", "", f"Board: {plan['board'].get('why', '')}", "",
              "| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |", "|---|---|---|---|---|"]
    parts = {part["ref"]: part for part in topology["parts"]}
    for ref, spot in plan["placement"].items():
        lines.append(f"| {ref} | {parts[ref]['part']} {parts[ref].get('value', '')} | {spot['at'][0]}, {spot['at'][1]} | {spot.get('rot', 0)}° | {spot.get('why', '')} |")
    if metrics.get("satellites"):
        lines += ["", "## Vệ tinh so với ngưỡng có căn cứ ngoài", "",
                  "| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |", "|---|---|---|---|---|---|"]
        limits = scoring.load_limits()["satellite_gap_mm"]
        for ref, info in metrics["satellites"].items():
            path = metrics.get("decoupling_path_mm", {}).get(ref)
            lines.append(f"| {ref} | {info['kind']} | {info['target']} | {info['gap_mm']} mm | {limits[info['kind']]['good']} / {limits[info['kind']]['max']} mm | {'' if path is None else str(path) + ' mm'} |")
        lines += ["", "Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`."]
    lines += ["", "## Đi dây (từng tuyến do người viết chọn; không autorouter)", "",
              "| Net | Lớp | Rộng | Tuyến | Vì sao |", "|---|---|---|---|---|"]
    widths = set()
    klass = {net["name"]: net["class"] for net in topology["nets"]}
    for route in plan.get("routes", []):
        if "pair" in route:                              # cặp vi sai: một đường tâm, hai track song song
            path = ("cặp từ " + " và ".join(str(token) for token in route["from"]) + "; đường tâm: " + " → ".join(str(token) for token in route["path"])
                    + "; rồi " + " | ".join(f"{name}: " + (" → ".join(str(token) for token in tail) or "hết") for name, tail in zip(route["pair"], route["tails"])))
            lines.append(f"| {' + '.join(route['pair'])} | {route.get('layer', 'F.Cu')} | {route.get('width', 0.25)}, khe {route.get('gap', 0.25)} | `{path}` | {route.get('why', '')} |")
            continue
        if "via_at" in route:                           # via không track, pad nối với nó qua zone
            spot = " → ".join(str(token) for token in route["via_at"])
            lines.append(f"| {route['net']} | via, không track | — | `{spot}` | {route.get('why', '')} |")
            continue
        if klass.get(route["net"]) in ("power", "gnd"):
            widths.add(route.get("width", 0.25))
        path = " → ".join(str(token) for token in route["path"])
        lines.append(f"| {route['net']} | {route.get('layer', 'F.Cu')} | {route.get('width', 0.25)} | `{path}` | {route.get('why', '')} |")
    for zone in plan.get("zones", []):
        lines.append(f"| {zone['net']} | zone {', '.join(zone['layers'])} | — | toàn board | {zone.get('why', '')} |")
    lines += ["", "## Kiểm tra vật lý", "",
              "Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:", "",
              "| Bề rộng track của net nguồn | Dòng ước lượng |", "|---|---|"]
    lines += [f"| {width} mm | {carries(width):.2f} A |" for width in sorted(widths)]
    if tied and tied.get("vias"):
        lines += ["", f"GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng {via_carries(0.3):.1f} A theo cùng công thức; "
                      "net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất."]
    ratios = metrics.get("detour_ratio", {})
    if ratios:
        lines += ["", "Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: " + ", ".join(f"{net} ×{ratio}" for net, ratio in ratios.items()) + "."]
    saved = {}
    if os.path.exists(os.path.join(folder, "pairs.json")):
        with open(os.path.join(folder, "pairs.json"), encoding="utf-8") as handle:
            record = json.load(handle)
        saved = {tuple(item["nets"]): (item, record.get("kicad_cli_version")) for item in record["pairs"]}
    tight = scoring.load_limits()["diff_tight_gap_mm"]["max"]
    for pair in metrics.get("diff_pairs", []):
        speed = "USB full-speed 12 Mbit/s có bit 83 ns" if pair["nets"][0].startswith("USB") else "SP3485 chạy tối đa 10 Mbit/s, bit 100 ns"
        text = (f"Cặp vi sai {pair['nets'][0]}/{pair['nets'][1]}: {pair['len_mm'][0]} mm / {pair['len_mm'][1]} mm, lệch {pair['mismatch_mm']} mm "
                f"(1 mm ≈ 6 ps trên FR-4; {speed}). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.")
        if pair.get("gap_mm") is None:
            text += f" Hai net không có đoạn nào đi cặp với khe ≤ {tight} mm (phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`)."
        else:
            text += (f" Hai net đi cặp {pair['tight_mm']} mm = {pair['tight_pct']} % chiều dài, khe {pair['gap_mm']} mm "
                     f"(đoạn song song có khe ≤ {tight} mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`).")
        item, version = saved.get(tuple(pair["nets"]), saved.get(tuple(reversed(pair["nets"])), (None, None)))
        if item and "kicad" in item:
            text += (f" DRC của KiCad {version} trên chính file này, luật dò khe 0–{tight} mm: không ghép cặp {item['kicad']['uncoupled_mm']} mm "
                     f"trên {item['total_mm']} mm, skew {item['kicad']['skew_mm']} mm (`pairs.json`).")
        drawn = next((route for route in plan.get("routes", []) if set(route.get("pair", [])) == set(pair["nets"])), None)
        if drawn:
            single, both = pair_impedance(drawn.get("width", 0.25), drawn.get("gap", 0.25))
            text += (f" Ước lượng IPC-2141 cho hai track {drawn.get('width', 0.25)} mm, khe {drawn.get('gap', 0.25)} mm trên lõi 1.5 mm (εr 4.5): mỗi track {single:.0f} Ω, "
                     f"vi sai {both:.0f} Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.")
        if not pair.get("kicad_pair"):
            text += (" KiCad không coi hai net này là cặp vi sai (tên không có hậu tố +/− hay P/N), nên công cụ Route Differential Pair "
                     "và các ràng buộc diff_pair_* của KiCad không áp dụng cho chúng.")
        lines += ["", text]
    if report["findings"]:
        lines += ["", "## Điểm bị trừ và lý do chấp nhận", ""]
        lines += [f"- **{item['check']}** (−{item['lost']}): {item['msg']}." for item in report["findings"]]
    if plan.get("accepted"):
        lines += [""] + [f"- {text}" for text in plan["accepted"]]
    lines += ["", "## Chưa kiểm chứng", ""]
    lines += [f"- {text}" for text in plan.get("unverified", [])]
    lines += ["- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.",
              "- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.",
              "- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.",
              "- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất."]
    return "\n".join(lines) + "\n"


def index(components, topologies, reports):
    rulebook_root = os.path.join(ROOT, "refdesigns_rulebook")
    rulebook_only = {}
    for topology_id in topologies:
        if topology_id not in reports:
            found = sorted(glob.glob(os.path.join(rulebook_root, topology_id + "_*", "board.kicad_pcb")))
            if found:
                rulebook_only[topology_id] = os.path.basename(os.path.dirname(found[0]))
    retired = [topology_id for topology_id, topology in topologies.items() if topology.get("retired")]
    active = [topology_id for topology_id in topologies if topology_id not in retired]
    lines = ["# Thiết kế tham chiếu (reference designs)", "",
             "Sinh tự động bởi `python -m refkit.reference rebuild`. Mỗi thiết kế là một `plan.json` viết tay, biên dịch bằng `refkit/plan.py`,",
             "kiểm bằng DRC native của KiCad và chấm bằng `refkit/score.py`. Xem `NOTES.md` trong từng thư mục.", "",
             f"**{len(reports)} / {len(topologies)} topology có thiết kế tham chiếu theo quy ước cũ ở thư mục này.** "
             f"Bộ đang dùng: {len(active)} bài; {len(retired)} bài đã rút (giữ để tra, xem `../refdesigns_rulebook/_retired/README.md`); "
             f"{len(rulebook_only)} bài chỉ dựng theo sổ luật trong `../refdesigns_rulebook/`.", "",
             "| ID | Tên | Khó | Tham chiếu | Trạng thái | Điểm | Board (mm) | Track mm / via | DRC lỗi / chưa nối |", "|---|---|---|---|---|---|---|---|---|"]
    for topology_id, topology in topologies.items():
        mark = " (đã rút)" if topology.get("retired") else ""
        if topology_id in reports:
            folder, report = reports[topology_id]
            metrics = report["metrics"]
            drc = metrics.get("drc") if isinstance(metrics.get("drc"), dict) else {}
            lines.append(f"| {topology_id} | {topology['name']} | {topology['difficulty']} | [{os.path.basename(folder)}]({os.path.basename(folder)}/NOTES.md) | **{report['status']}**{mark} | "
                         f"{report['score']['total']} | {metrics['board_mm'][0]} x {metrics['board_mm'][1]} | {metrics['track_len_mm']} / {metrics['vias']} | {drc.get('errors', '?')} / {drc.get('unconnected', '?')} |")
        elif topology_id in rulebook_only:
            folder = rulebook_only[topology_id]
            lines.append(f"| {topology_id} | {topology['name']} | {topology['difficulty']} | [{folder}](../refdesigns_rulebook/{folder}/NOTES.md) | chỉ theo sổ luật{mark} | | | | |")
        else:
            lines.append(f"| {topology_id} | {topology['name']} | {topology['difficulty']} | — | chưa có{mark} | | | | |")
    return "\n".join(lines) + "\n"

def build():
    components, topologies = scoring.load_dataset()
    baselines, reports, files = {}, {}, {}
    for topology_id, folder in designs():
        raw = score_design(topology_id, folder, baseline=None)
        baselines[topology_id] = {key: raw["metrics"].get(key) for key in BASELINE_KEYS}
    files[os.path.join(ROOT, "refdesigns", "baselines.json")] = json.dumps(baselines, indent=1) + "\n"
    for topology_id, folder in designs():
        report = score_design(topology_id, folder, baseline=baselines[topology_id])
        reports[topology_id] = (folder, report)
        with open(os.path.join(folder, "plan.json"), encoding="utf-8") as handle:
            plan = json.load(handle)
        files[os.path.join(folder, "score.json")] = json.dumps(report, indent=1, ensure_ascii=False) + "\n"
        files[os.path.join(folder, "NOTES.md")] = notes(topologies[topology_id], folder, plan, report)
    files[os.path.join(ROOT, "refdesigns", "README.md")] = index(components, topologies, reports)
    return files, reports


def paired_nets(topology):
    """Các net lớp diff của topology mà KiCad cũng nhận là cặp vi sai theo tên (USB_DP/USB_DN có, RS485_A/RS485_B không)."""
    diff = [net["name"] for net in topology["nets"] if net["class"] == "diff"]
    return [name for name in diff if (diffpair.complement(name) or (None,))[0] in diff]


def pair_problems(reports):
    """Thiết kế có net lớp diff mà KiCad nhận là cặp vi sai phải kèm pairs.json của đúng file board, và phép đo Python phải khớp con số DRC KiCad ghi trong đó."""
    out = []
    _, topologies = scoring.load_dataset()
    for topology_id, (folder, _) in reports.items():
        pcb, saved = os.path.join(folder, "board.kicad_pcb"), os.path.join(folder, "pairs.json")
        if not paired_nets(topologies[topology_id]):
            if os.path.exists(saved):
                out.append(f"{topology_id}: có pairs.json nhưng topology không có cặp vi sai nào KiCad nhận ra")
            continue
        if not os.path.exists(saved):
            out.append(f"{topology_id}: thiếu pairs.json (python -m refkit.diffpair {os.path.relpath(pcb, ROOT)} --kicad --json ...)")
            continue
        with open(saved, encoding="utf-8") as handle:
            out += [f"{topology_id}: {text}" for text in diffpair.verify(pcb, json.load(handle))]
    return out


def ground_problems(reports):
    """Quy ước của bộ tham chiếu: pad GND không đi dây, via cạnh pad + zone, đồng đổ cách track rộng w không dưới w và phủ kín via GND (ground.house_problems);
    zone GND đúng khe hở gốc và nối đặc như ground_house ghi; board.kicad_dru đúng là luật sinh từ các bề rộng track của board (plan.pour_rules)."""
    out = []
    house = scoring.load_limits()["ground_house"]
    for topology_id, (folder, _) in reports.items():
        board = model.Board(os.path.join(folder, "board.kicad_pcb"))
        nets = ground.ground_nets(board)
        out += [f"{topology_id}: {text}" for text in ground.house_problems(ground.survey(board, nets), house["tie_max_mm"])]
        for zone in board.zones:
            if zone["net"] not in nets or zone["keepout"]:
                continue
            if zone["clearance"] is None or abs(zone["clearance"] - house["zone_clearance_mm"]) > 1e-6:
                out.append(f"{topology_id}: zone {zone['net']} trên {zone['layers']} có khe hở {zone['clearance']} mm, quy ước là {house['zone_clearance_mm']} mm")
            if zone["connect"] != "yes":
                out.append(f"{topology_id}: zone {zone['net']} trên {zone['layers']} nối pad kiểu '{zone['connect']}', quy ước là nối đặc")
        rules = os.path.join(folder, "board.kicad_dru")
        if not os.path.exists(rules):
            out.append(f"{topology_id}: thiếu board.kicad_dru (luật khe đồng đổ = bề rộng track; dựng lại bằng refkit.plan)")
        else:
            with open(rules, encoding="utf-8") as handle:
                if handle.read() != planning.pour_rules(segment["w"] for segment in board.segments):
                    out.append(f"{topology_id}: board.kicad_dru không khớp các bề rộng track của board (dựng lại bằng refkit.plan)")
            meta_path = os.path.join(folder, "drc.meta.json")
            if os.path.exists(meta_path):
                with open(meta_path, encoding="utf-8") as handle:
                    if json.load(handle).get("rules_sha256") != model.sha256(rules):
                        out.append(f"{topology_id}: DRC trong drc.json chưa chạy với board.kicad_dru hiện tại (chạy lại python -m refkit.drc)")
    return out


def flow_problems(reports):
    """Quy ước của bộ tham chiếu: dòng nguồn có thứ tự nguồn cấp -> (TVS) -> pad tụ -> pad tải (flow.problems rỗng ở mọi thiết kế)."""
    components, topologies = scoring.load_dataset()
    out = []
    for topology_id, (folder, _) in reports.items():
        board = model.Board(os.path.join(folder, "board.kicad_pcb"))
        out += [f"{topology_id}: {text}" for text in flow.problems(flow.check(board, topologies[topology_id], components))]
    return out


def room_problems(reports):
    """Quy ước của bộ tham chiếu: còn chỗ thì giãn ra (room.problems rỗng ở mọi thiết kế: không đoạn nào bị ép ngoài vùng thoát, không đoạn nào bị chèn trong vùng thoát)."""
    _, topologies = scoring.load_dataset()
    house = room.house()
    out = []
    for topology_id, (folder, _) in reports.items():
        board = model.Board(os.path.join(folder, "board.kicad_pcb"))
        out += [f"{topology_id}: {text}" for text in room.problems(room.survey(board, room.pairs_of(topologies[topology_id]), house))]
    return out


def stitch_problems(reports):
    """Quy ước của bộ tham chiếu: via khâu rải đều, hàng via chắn dọc track nguồn và cặp vi sai, mỗi pad GND không quá hai via (stitch.problems rỗng ở mọi thiết kế)."""
    _, topologies = scoring.load_dataset()
    house = stitch.house()
    out = []
    for topology_id, (folder, _) in reports.items():
        board = model.Board(os.path.join(folder, "board.kicad_pcb"))
        out += [f"{topology_id}: {text}" for text in stitch.problems(stitch.survey(board, limits=house, topology=topologies[topology_id]))]
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    files, reports = build()
    if mode == "rebuild":
        for path, content in files.items():
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
    stale = []
    for path, content in files.items():
        if not os.path.exists(path) or open(path, encoding="utf-8").read() != content:
            stale.append(os.path.relpath(path, ROOT))
    for topology_id, (folder, report) in reports.items():
        print(f"{topology_id} {report['status']:18} total={report['score']['total']:5} placement={report['score']['placement']:5} routing={report['score']['routing']}  {os.path.basename(folder)}")
    bad = [topology_id for topology_id, (_, report) in reports.items() if report["status"] != "PASS"]
    rough = [topology_id for topology_id, (_, report) in reports.items()
             if sum(report["metrics"].get("geometry", {}).get(name, 0) for name in geometry.BLOCKING)]
    unpaired = pair_problems(reports)
    ungrounded = ground_problems(reports)
    unordered = flow_problems(reports)
    crowded = room_problems(reports)
    unsewn = stitch_problems(reports)
    if stale:
        print("KHÔNG KHỚP với file đã commit:", stale)
    if bad:
        print("Thiết kế tham chiếu không PASS:", bad)
    if rough:
        print("Thiết kế tham chiếu còn lỗi hình học chặn (python -m refkit.geometry <board>):", rough)
    for text in unpaired:
        print("Cặp vi sai:", text)
    for text in ungrounded:
        print("Nối đất:", text)
    for text in unordered:
        print("Thứ tự dòng nguồn:", text)
    for text in crowded:
        print("Chỗ trống quanh track:", text)
    for text in unsewn:
        print("Via khâu:", text)
    sys.exit(1 if stale or bad or rough or unpaired or ungrounded or unordered or crowded or unsewn else 0)


if __name__ == "__main__":
    main()
