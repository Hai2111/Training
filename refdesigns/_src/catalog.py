"""Sinh refdesigns/CATALOG.md: danh sách 50 thiết kế tham chiếu theo nhóm, kèm số liệu đo từ score.json.

    python refdesigns/_src/catalog.py

Cột "Kỹ thuật chính" là ghi chú viết tay bên dưới; các cột còn lại đọc từ dataset và từ kết quả chấm.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

GROUPS = [("power_input", "Nguồn vào"), ("regulation", "Ổn áp"), ("protection", "Bảo vệ"), ("mcu_core", "Lõi MCU"), ("usb_uart", "USB-UART"),
          ("driver", "Mạch lái"), ("interface", "Giao tiếp"), ("input", "Ngõ vào"), ("system", "Hệ thống")]

TECHNIQUE = {
    "T01": "Hai pad VBUS gặp nhau phía bắc hàng pad (0.4 mm, hai cổ 0.25 mm cạnh lỗ định vị); pad trái đi thẳng xuống pad tụ bulk",
    "T02": "Pad VBUS đi xuyên pad cathode của TVS rồi vào pad tụ bulk: nguồn → TVS → tụ trên một đường thẳng, không nhánh rẽ",
    "T03": "Hai chữ U lồng nhau cho D+/D-; IC ESD đặt xuyên dòng, D- là một đoạn thẳng từ pad tới chân IC",
    "T06": "Hai Schottky OR xếp song song, cathode cùng phía; VBUS rời pad tụ bulk rồi mới tới anode D1, nút OR nằm ngay trên pad tụ ra",
    "T09": "Một hàng W→E: header, tụ vào, LDO, tụ ra đứng phía tab (chân VOUT → tab → pad tụ ra)",
    "T12": "Một hàng W→E theo chiều dòng: header, tụ vào, LDO, tab → pad tụ ra → R → LED",
    "T13": "Một trunk +5V thẳng dọc cạnh W: pad VBUS → TVS → tụ bulk → pad tụ vào → chân VIN; tụ ra đứng phía tab",
    "T14": "Khối USB-C ở trên, khối LDO xếp ngang ngay dưới; +5V rời pad tụ bulk rồi mới sang pad tụ vào và chân VIN",
    "T15": "Một trunk +5V dọc cạnh W: TVS → tụ bulk → xuyên pad tụ vào của AMS1117 → xuống AP2112K; mỗi LDO có tụ vào riêng nằm trên đường của nó",
    "T18": "NRST đi giữa hai hàng chân của chính TSSOP ra phía bắc; nguồn vòng phía nam",
    "T20": "R nối tiếp đứng thẳng trên cột của nút; +5V của header SWIM đi vòng quanh nút theo mép S và E thay vì cắt ngang cột đó",
    "T21": "Anten nhô khỏi mép board; cột 100n/tụ EN sát chân, cột 10u/R kéo ở ngoài",
    "T22": "Module xoay -90° để anten xa USB; D- thẳng một đường từ pad USB qua IC ESD xuống chân IO19",
    "T23": "Mỗi net UART một via, đầu kia của đoạn B.Cu là chân xuyên lỗ của header",
    "T24": "Cặp USB đi cặp (khe 0.25 mm) từ hai pad kề nhau của connector xuống ĐÚNG GIỮA kênh dưới thân SOIC-16 (1.1 mm tới đầu pad mỗi bên), lần lượt rẽ vào đầu trong của pad chân 5 và 6; cột nguồn dưới pad VBUS phải: tụ bulk → tụ 100n đứng ngoài đầu chân 16 → chân 16; hai làn UART cạnh W cách nhau và cách mép board 0.5 mm",
    "T25": "CH340C xoay 180° để nhận cặp USB đúng thứ tự; sau IC ESD hai đường chụm lại, đi cặp rồi toả đối xứng vào chân 5 và 6; +5V rời pad tụ bulk, vòng cạnh E và cạnh S tới tụ 100n (không via), cách pad connector UART và mép board 0.5 mm",
    "T26": "UART vào chân 2/3 của STM8 từ phía ngoài: làn ngoài ở CH340C tới chân thấp hơn, hai đường lồng nhau, không bắt chéo, không via; +5V sau tụ bulk đi cạnh E, xuyên chân 1 của header SWIM, vòng phía nam chip tới tụ VDD (không via)",
    "T27": "Hai chỗ bắt chéo bắt buộc (TXD/RXD và mạch tự nạp DTR/RTS): mỗi chỗ một jumper B.Cu 3 mm ngay cạnh chip, không dùng thân điện trở làm cầu; ba làn UART0/IO0 dọc cạnh W cách nhau 0.5 mm, IO0 đi giữa hàng chân của chip và của module",
    "T28": "V3 nối VCC bằng track dưới thân SOIC, gặp pad tụ 100n trước chân 16; cặp USB đi cặp dưới thân chip, gập 45° rồi toả đối xứng vào chân 5 và 6; pad VBUS → tụ bulk → tụ vào → chân VIN trên một cột",
    "T30": "PWM đi giữa hai hàng chân của chính TSSOP xuống kênh MOSFET",
    "T31": "Chip xoay -90° để thứ tự ba chân PWM (PA3, PD3, PD4) khớp thứ tự ba kênh: không đường PWM nào bắt chéo, không via PWM",
    "T32": "Bốn kênh lặp lại cách nhau 3.6 mm; không hướng xoay nào của chip khớp cả bốn kênh nên PWM3 nhảy 8.7 mm qua B.Cu",
    "T33": "D1 và D2 nằm ngang cùng một hàng, anode thẳng dưới chân D của Q1 và Q2: hai đường tải đi xuyên pad anode; +5V của D2 vòng phía nam hàng chân connector",
    "T35": "Bốn hàng R+LED nằm trong túi giữa SWIM (bắc), NRST (nam, đông) và chip (tây): hàng trên cùng cách đường SWIM 0.5 mm, đoạn NRST phía nam cách hàng dưới cùng và cách mép board 0.5 mm; bốn đường LED lồng nhau, chéo 45° cách nhau 0.5 mm; làn NRST đi lên giữa hai via GND của LED và hàng chân header SWIM; bốn cathode dùng chung hai via",
    "T36": "Chuỗi thẳng W→E theo chiều dòng: header, R base, NPN, R kéo gate, P-MOS, connector tải; chân D quay về tải",
    "T37": "UART đi F.Cu vào chân 2/3 từ phía ngoài: hai làn cách nhau 0.5 mm ở phía W header UART, mỗi đường đi xuyên chân của nó; sau tụ bulk trunk +5V chia ba chữ T (CH340C, MCU, LED): dòng LED đi cạnh E, nhánh MCU nhảy 5.2 mm qua B.Cu dưới hai đường UART; R kéo NRST đứng phía W cột tụ để hai đường UART và NRST xoè so le vào chân 2/3/4; PWMR nhảy B.Cu",
    "T38": "DE đi giữa hai hàng chân của chính SOIC-8; A/B đối xứng",
    "T39": "TVS đứng ngay sau connector, trước mọi linh kiện khác",
    "T40": "Khối RS-485 đặt ngang hàng các chân IO17/IO18/IO8",
    "T41": "Pull-up SDA treo dưới trunk +3V3, pull-up SCL treo phía dưới đường SCL: hành lang 2.54 mm giữa SDA và SCL để trống; +3V3 của pull-up SCL đi 10.6 mm trên B.Cu từ một via cạnh pad tới chân xuyên lỗ của JST",
    "T42": "+3V3 sang cạnh E bằng B.Cu giữa hai chân xuyên lỗ: không via",
    "T43": "Mỗi đường một làn riêng giữa các linh kiện: CLK vòng ngoài pad GND của hai tụ (0.5 mm mỗi bên), D0 đi B.Cu từ chân xuyên lỗ của header",
    "T44": "Bó SPI ngược thứ tự: vòng qua đầu hàng pad, vào pad từ phía nam dưới khe thẻ; bốn track cách nhau 0.5 mm",
    "T46": "+5V là một thanh cái dọc mép W-S-E, cách pad nút và mép board 0.5 mm; bước nút 9.6 mm để ba ngón đi thẳng lên đúng giữa khe của hai nút kề nhau (0.6 mm mỗi bên) tới pull-up nằm ngay trên pad nút",
    "T49": "Phía bắc hàng chân chia ba cột (3V3, EN, cầu chia ADC); VIN lấy từ chân xuyên lỗ của connector qua một via",
    "T50": "Ghép các khối đã kiểm: USB+LDO, RS-485, microSD, lõi ESP32",
}


PAIR_NOTE = {
    "T03": "Topology không có nơi nhận D+/D-: cặp kết thúc ở IC ESD, hai kênh của IC cách nhau 1.9 mm. Phần đi cặp là 1 mm ở hai pad kề nhau của connector",
    "T22": "Sau IC ESD chỉ còn 2.2 mm tới chân IO19/IO20 (bước chân module 1.27 mm): không có đoạn nào để chụm lại",
    "T24": "Đi cặp một đoạn thẳng 10.3 mm từ hai pad kề nhau B6/A7 xuống đúng giữa kênh dưới thân chip; D+ rẽ vào chân 5, D- đi tiếp 1.27 mm rồi rẽ vào chân 6",
    "T25": "IC ESD tách hai đường ra 1.9 mm; sau đó chúng chụm lại, đi cặp 3.6 mm, toả đối xứng vào chân 5/6",
    "T26": "Cùng khối USB + CH340C với T24",
    "T27": "Cùng khối USB + CH340C với T24",
    "T28": "Đi cặp ngay từ hai pad kề nhau A6/B7: chéo 0.6 mm vào giữa hai điện trở CC (cách mỗi pad từ 0.5 mm), xuống dưới thân chip, gập 45° rồi toả đối xứng vào chân 5/6",
    "T37": "Cùng khối USB + CH340C với T24",
    "T38": "A và B là ảnh gương của nhau: song song, khe 1.7 mm, hai bên điện trở đầu cuối 120 Ω; chụm về khe 0.97 mm ở chân 6/7 của SP3485",
    "T39": "Như T38, thêm hai TVS ngay sau connector",
    "T40": "Như T39",
    "T50": "Như T39",
}


def pair_rows(rows):
    """Bảng cặp vi sai: số đo từ score.json (metrics.diff_pairs) và con số DRC của KiCad từ pairs.json."""
    lines = ["## Cặp vi sai", "",
             "Công cụ Route Differential Pair của KiCad (menu Route, phím 6) chỉ chạy tương tác bằng chuột; `kicad-cli`, pcbnew Python và IPC API không gọi được nó. "
             "Ở đây cặp được viết bằng một đường tâm trong `plan.json` (`refkit/route_lang.py`, `expand_pair`): hai track song song, khe không đổi, gập cùng lúc. "
             "Kết quả được đo lại bằng đúng phép đo cặp vi sai của DRC KiCad (`python -m refkit.diffpair`), và với các cặp KiCad nhận ra theo tên net thì bằng chính "
             "`kicad-cli pcb drc` với luật dò `diff_pair_gap` / `diff_pair_uncoupled` / `skew` (`pairs.json` của từng thiết kế).", "",
             "- *Đi cặp*: tổng chiều dài hai net chạy song song với khe đồng–đồng ≤ 0.3 mm, so với net dài hơn. Ngưỡng 0.3 mm lấy từ 9 cặp USB trên 6 board ngoài "
             "(khe chính 0.20–0.30 mm; đi cặp 7–87 % chiều dài, trung vị 56 %): `evidence/external/pairs.json`.",
             "- *DRC KiCad*: chiều dài không ghép cặp và skew do KiCad 10.0.4 in ra trên chính file board; `refkit.reference check` kiểm rằng phép đo Python cho cùng con số.",
             "- KiCad chỉ coi hai net là cặp vi sai khi tên có hậu tố `+`/`-` hoặc `P`/`N`. `RS485_A`/`RS485_B` (tên do dataset đặt) không được nhận, "
             "nên công cụ cặp vi sai và các ràng buộc `diff_pair_*` của KiCad không áp dụng cho bốn thiết kế RS-485.", "",
             "| ID | Cặp | Dài (mm) | Lệch (mm) | Đi cặp | Khe (mm) | DRC KiCad: không ghép cặp / skew (mm) | Cách đi |", "|---|---|---|---|---|---|---|---|"]
    for row in rows.values():
        saved = os.path.join(ROOT, "refdesigns", row["folder"], "pairs.json")
        asked = {tuple(item["nets"]): item.get("kicad") for item in load(saved)["pairs"]} if os.path.exists(saved) else {}
        for pair in row["pairs"]:
            said = asked.get(tuple(pair["nets"]))
            coupled = "0" if pair["gap_mm"] is None else f"{pair['tight_mm']} mm = {pair['tight_pct']} %"
            kicad = f"{said['uncoupled_mm']} / {said['skew_mm']}" if said else "KiCad không nhận tên cặp"
            lines.append(f"| [{row['topology']['id']}]({row['folder']}/NOTES.md) | {pair['nets'][0]} / {pair['nets'][1]} | {pair['len_mm'][0]} / {pair['len_mm'][1]} | {pair['mismatch_mm']} | "
                         f"{coupled} | {'—' if pair['gap_mm'] is None else pair['gap_mm']} | {kicad} | {PAIR_NOTE.get(row['topology']['id'], '')} |")
    return lines + [""]


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def fallback(why):
    """Câu cuối của lý do chọn kích thước board, nếu nó nói về cách bố trí chứ không phải về diện tích."""
    last = why.split(". ")[-1].rstrip(".")
    return "—" if not last or "mm2" in last or "gợi ý" in last.lower() else last


def main():
    topologies = load(os.path.join(ROOT, "dataset", "topologies.json"))["topologies"]
    rows = {}
    for topology in topologies:
        folder = os.path.join(ROOT, "refdesigns", f"{topology['id']}_{topology['name']}")
        score = load(os.path.join(folder, "score.json"))
        plan = load(os.path.join(folder, "plan.json"))
        metrics = score["metrics"]
        vias = metrics.get("vias_by_class", {})
        other_vias = sum(count for kind, count in vias.items() if kind != "gnd")
        rows[topology["id"]] = {
            "topology": topology, "folder": os.path.basename(folder), "score": score["score"], "status": score["status"],
            "board": metrics["board_mm"], "area": metrics["area_mm2"], "suggested": metrics.get("suggested_area_mm2"),
            "vias": f"{other_vias} / {vias.get('gnd', 0)}", "crossings": metrics.get("ratsnest_crossings", 0),
            "parts": len(topology["parts"]), "nets": len(topology["nets"]),
            "technique": TECHNIQUE.get(topology["id"]) or fallback(plan["board"].get("why", "")),
            "accepted": len(plan.get("accepted", [])), "unverified": len(plan.get("unverified", [])),
            "geometry": metrics.get("geometry", {}), "pad_entry": metrics.get("pad_entry", {}), "pairs": metrics.get("diff_pairs", []),
            "ground": metrics.get("ground", {}), "flow": metrics.get("supply_flow", {}), "room": metrics.get("room", {}), "stitch": metrics.get("stitch", {}),
        }
    scores = [row["score"]["total"] for row in rows.values()]
    passed = sum(1 for row in rows.values() if row["status"] == "PASS")
    blocking = ("off_angle", "sliver", "retrace", "acute_bend", "off_centre", "loose_end", "via_on_pad", "pad_entry")
    clean = sum(1 for row in rows.values() if not sum(row["geometry"].get(name, 0) for name in blocking))
    crossings = sum(row["pad_entry"].get("crossings", 0) for row in rows.values())
    faulty = sum(row["pad_entry"].get(name, 0) for row in rows.values() for name in ("diagonal", "off_axis"))
    grazes = sum(row["pad_entry"].get("grazes", 0) for row in rows.values())
    tied = [row["ground"] for row in rows.values() if row["ground"].get("smd_pads")]
    ground_pads = sum(item["smd_pads"] for item in tied)
    ground_tracks = sum(item["track_segments"] for item in tied)
    ground_vias = sum(item["vias"] for item in tied)
    ground_far = max(item["tie_mm"]["max"] for item in tied)
    poured = [row["ground"]["pour_gap"] for row in rows.values() if row["ground"].get("pour_gap")]
    with open(os.path.join(ROOT, "refkit", "limits.json"), encoding="utf-8") as handle:
        base = json.load(handle)["ground_house"]["zone_clearance_mm"]
    wide = {}                                                # bề rộng track (> khe hở gốc của zone) -> (số đoạn có đồng đổ bên cạnh, khe nhỏ nhất)
    for item in poured:
        for width, (beside, gap, needed) in item["by_width"].items():
            if float(width) <= base + 1e-9 or gap is None:   # track không rộng hơn khe hở gốc, hoặc không có đồng đổ bên cạnh
                continue
            count, least = wide.get(width, (0, gap))
            wide[width] = (count + beside, min(least, gap))
    pour_short = sum(item["short"] for item in poured)
    bare_vias = sum(row["ground"].get("uncovered_vias", 0) for row in rows.values())
    ordered = [row["flow"] for row in rows.values() if row["flow"].get("parts")]   # thứ tự dòng nguồn (refkit/flow.py), chỉ các thiết kế có tụ/TVS trên net nguồn
    flow_kinds = {kind: (sum(item["kinds"].get(kind, {}).get("ordered", 0) for item in ordered), sum(item["kinds"].get(kind, {}).get("count", 0) for item in ordered))
                  for kind in ("cap", "tvs", "esd")}
    flow_pairs = (sum(item["pairs_ordered"] for item in ordered), sum(item["pairs"] for item in ordered))
    flow_wrong = sum(len(item["unordered"]) for item in ordered)
    spare = [row["room"] for row in rows.values() if row["room"].get("judged_mm")]   # chỗ trống quanh track (refkit/room.py)
    room_judged, room_squeezed, room_runs = sum(item["judged_mm"] for item in spare), sum(item["squeezed_mm"] for item in spare), sum(item["runs"] for item in spare)
    near_judged, near_crowded, near_runs = (sum(row["room"].get(key, 0) for row in rows.values()) for key in ("near_judged_mm", "near_mm", "near_runs"))
    with open(os.path.join(ROOT, "refkit", "limits.json"), encoding="utf-8") as handle:
        room_house = json.load(handle)["room_house"]
    sewn = [row["stitch"] for row in rows.values() if row["stitch"].get("ties")]   # via khâu và hàng via chắn (refkit/stitch.py)
    sewn_kinds = {kind: sum(item["vias_by_kind"][kind] for item in sewn) for kind in ("pad", "fence", "stitch")}
    sewn_able, sewn_bare = sum(item["able_mm2"] for item in sewn), sum(item["bare_mm2"] for item in sewn)
    fence_sides, fence_able, fence_open = (sum(item[key] for item in sewn) for key in ("fence_sides_mm", "fence_able_mm", "fence_open_mm"))
    sewn_over, sewn_close = sum(item["pads_over"] for item in sewn), sum(item["close_pairs"] for item in sewn)
    beyond = sorted(item["whole_beyond_pct"] for item in sewn)
    with open(os.path.join(ROOT, "refkit", "limits.json"), encoding="utf-8") as handle:
        stitch_house = json.load(handle)["stitch_house"]
    lines = ["# Danh sách thiết kế tham chiếu", "",
             "Sinh bởi `python refdesigns/_src/catalog.py` từ `score.json` và `plan.json` của từng thiết kế.", "",
             f"**{passed} / {len(rows)} thiết kế PASS** (DRC native KiCad: 0 lỗi, 0 chưa nối). Điểm thấp nhất {min(scores)}, cao nhất {max(scores)}, "
             f"trung bình {sum(scores) / len(scores):.1f}. "
             f"**{clean} / {len(rows)} không còn lỗi hình học chặn** khi kiểm từng net bằng `python -m refkit.geometry` (đoạn lệch góc, mẩu vụn, track đè, đầu track lệch tâm pad, "
             f"via trên hoặc sát pad, track vào pad chéo hay lệch trục). Trên cả {len(rows)} board có {crossings} chỗ trục track cắt mép pad chữ nhật hoặc ô-van: "
             f"{crossings - faulty} chỗ vuông góc và đúng trục, {faulty} chỗ chéo hoặc lệch trục, {grazes} chỗ đồng của đoạn gập lấn vào pad. "
             f"**Pad GND không đi dây**: {ground_tracks} đoạn track GND trên {ground_pads} pad GND dán của {len(tied)} thiết kế có pad GND dán; mỗi pad nối qua vùng đổ đồng tới một via hoặc chân xuyên lỗ GND "
             f"nhìn thẳng tới được, xa nhất {ground_far} mm tính từ mép pad ({ground_vias} via GND; `python -m refkit.ground`, quy ước ≤ 1.0 mm). "
             f"**Khe đồng đổ bằng bề rộng track**: vùng đổ đồng cách " + ", ".join(f"track {width} mm ít nhất {gap} mm ({count} đoạn)" for width, (count, gap) in sorted(wide.items(), key=lambda pair: float(pair[0])))
             + f"; {pour_short} đoạn có đồng đổ đứng gần hơn bề rộng của nó, {bare_vias} via GND bị hở khỏi đồng đổ (`python -m refkit.ground <board> --pour`; luật ở `board.kicad_dru` của từng thiết kế). "
             f"**Dòng nguồn có thứ tự: nguồn cấp → (TVS) → pad tụ → pad tải**: trên các net nguồn của {len(ordered)} thiết kế, {flow_kinds['cap'][0]} / {flow_kinds['cap'][1]} tụ, "
             f"{flow_kinds['tvs'][0]} / {flow_kinds['tvs'][1]} diode TVS và {flow_kinds['esd'][0]} / {flow_kinds['esd'][1]} chân nguồn IC chống ESD đứng đúng trên đường đồng từ nguồn tới tải "
             f"({flow_pairs[0]} / {flow_pairs[1]} cặp linh kiện–pad phía sau không còn đường đi tắt; {flow_wrong} linh kiện đứng sai; `python -m refkit.flow --topo Txx --pcb <board> --house`). "
             f"**Còn chỗ thì giãn ra**: trên {room_judged:.1f} mm track nằm ngoài vùng thoát {room_house['escape_mm']} mm quanh pad của nó, {room_squeezed:.1f} mm ({room_runs} đoạn) đứng cách đồng khác net "
             f"(pad, track, via, mép board) dưới {room_house['gap_mm']} mm trong khi phía bên kia còn chỗ; chỗ hành lang hẹp hơn thế thì track đứng giữa hành lang, cặp vi sai tính như một dây. "
             f"Trong vùng thoát ({near_judged:.1f} mm track, không tính phần nằm trong pad của chính nó), {near_crowded:.1f} mm ({near_runs} đoạn) đứng cách đồng không thuộc linh kiện nó đang rời "
             f"dưới {room_house['gap_mm']} mm: ở đó chỉ pad kề bên của chính linh kiện, cùng track và via của các pad đó, mới được đứng gần hơn "
             f"(`python -m refkit.room <board> --topo Txx --house`). "
             f"**Via khâu rải đều, hàng via chắn dọc track nguồn**: {sum(sewn_kinds.values())} via GND = {sewn_kinds['pad']} đứng cạnh pad GND + {sewn_kinds['fence']} via chắn + {sewn_kinds['stitch']} via khâu. "
             f"Trên {sewn_able:.1f} mm² chỗ đặt được một via khâu, {sewn_bare:.1f} mm² còn xa mọi chỗ nối hai lớp GND hơn {stitch_house['reach_mm']} mm; dọc hai bên {fence_sides:.1f} mm track nguồn và cặp vi sai, "
             f"{fence_able:.1f} mm đặt được một via chắn và {fence_open:.1f} mm trong đó không có chỗ nối đất cùng bên trong {stitch_house['fence_reach_mm']} mm; {sewn_over} pad GND có quá {stitch_house['pad_vias_max']} via, "
             f"{sewn_close} cặp via GND không cùng một pad đứng cách nhau dưới {stitch_house['spacing_mm']} mm. Tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), phần diện tích board xa mọi chỗ nối đất "
             f"hơn {stitch_house['reach_mm']} mm là {beyond[0]}-{beyond[-1]} % tuỳ thiết kế, giữa {(beyond[len(beyond) // 2 - 1] + beyond[len(beyond) // 2]) / 2 if len(beyond) % 2 == 0 else beyond[len(beyond) // 2]:g} % "
             f"(`python -m refkit.stitch <board> --topo Txx --house`).", "",
             "- *Điểm* chấm bằng `refkit/score.py` với chính thiết kế này làm mốc giao cắt ratsnest (`baselines.json`), nên `P_CROSS` không bị trừ. "
             "Điểm cao chỉ nói thiết kế qua mọi phép kiểm hiện có, không nói nó tối ưu.",
             "- *Via*: số via trên net tín hiệu và nguồn / số via GND. Via GND không phải via đổi lớp của một track và không có track nào nối vào: nó đứng cạnh một pad GND (hoặc giữa hai pad GND kề nhau), "
             "hoặc là via chắn dọc một track nguồn, hoặc là via khâu nối hai mặt đồng đổ. Via chắn và via khâu do trình biên dịch đặt theo luật `stitch` của `plan.json`.",
             "- *Giao cắt*: số cặp đường ratsnest cắt nhau ở bố trí này (không tính GND). Mỗi giao cắt đã được giải bằng một kỹ thuật đi dây, không phải bằng cách bỏ qua.",
             "- *Chấp nhận / chưa kiểm*: số mục người viết tự khai trong `plan.json` (xem `NOTES.md` của từng thiết kế).",
             "- Cách giải từng loại bài toán: [PROBLEMS.md](PROBLEMS.md).", ""]
    for key, title in GROUPS:
        members = [row for row in rows.values() if row["topology"]["category"] == key]
        if not members:
            continue
        lines += [f"## {title} ({len(members)})", "",
                  "| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for row in members:
            topology = row["topology"]
            suggested = f"{row['area']:.0f} ({row['suggested']:.0f})" if row["suggested"] else f"{row['area']:.0f}"
            lines.append(f"| [{topology['id']}]({row['folder']}/NOTES.md) | {topology['intent']} ([ảnh]({row['folder']}/board.png)) | {row['parts']} / {row['nets']} | "
                         f"{row['board'][0]} x {row['board'][1]} | {suggested} | {row['score']['total']} | {row['vias']} | {row['crossings']} | "
                         f"{row['accepted']} / {row['unverified']} | {row['technique']} |")
        lines.append("")
    lines += pair_rows(rows)
    with open(os.path.join(ROOT, "refdesigns", "CATALOG.md"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))
    print(f"{passed}/{len(rows)} PASS; điểm {min(scores)}..{max(scores)}")


if __name__ == "__main__":
    main()
