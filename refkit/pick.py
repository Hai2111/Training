#!/usr/bin/env python3
"""Board này nên theo thiết kế tham chiếu nào trong 50 thiết kế của refdesigns/.

    python -m refkit.pick board.kicad_pcb            # bảng: từng khối của board -> thiết kế tham chiếu gần nhất, còn thiếu gì, khối nào không có tham chiếu
    python -m refkit.pick board.kicad_pcb --json     # cùng nội dung, dạng JSON
    python -m refkit.pick --selftest                 # mỗi thiết kế tham chiếu phải tự nhận ra chính nó

Board chỉ cần có footprint và net (chưa bố trí, chưa đi dây cũng được). Python thuần, không cần KiCad.

Cách chọn, để người đọc tự kiểm lại được:
 1. Mỗi linh kiện được xếp vào một LOẠI theo giá trị, footprint và ký hiệu (bảng KINDS): đầu nối USB-C, LDO SOT-223, IC RS-485, MOSFET kênh N...
    Điện trở và tụ không có loại riêng: chúng là vệ tinh của khối.
 2. Mỗi IC, transistor, đầu nối đặc thù là TÂM của một khối. Khối gồm tâm và các linh kiện nối trực tiếp với nó qua một net không phải GND,
    hoặc qua đúng một linh kiện hai chân nối tiếp (điện trở, ferrite, diode, LED). Net nguồn nối quá nhiều thứ nên qua net nguồn chỉ tính
    các linh kiện của đường nguồn (đầu nối, ổn áp, diode, ferrite, TVS).
 3. Mỗi topology trong dataset/topologies.json được tóm thành "các loại linh kiện chính và số lượng". Một topology được đề nghị cho một khối
    khi nó có linh kiện cùng loại với tâm khối và ít nhất 60 % linh kiện chính của nó có mặt trong khối. Xếp theo số linh kiện khớp, rồi theo tỉ lệ.
    Đầu nối tính nhẹ (0.25 trong một khối, 0.5 khi so cả board): thiết kế tham chiếu nhỏ thường có một header đứng thay cho MCU.
 4. Linh kiện không thuộc loại nào trong 50 thiết kế (ổn áp xung, PHY Ethernet, thạch anh, MCU khác...) được liệt kê riêng: KHÔNG có tham chiếu.
    Dòng gợi ý đi kèm là quy tắc chung, repo này chưa có board nào đo cho nó.

Giới hạn: phép chọn dựa trên loại linh kiện và cách chúng nối với nhau, không dựa trên hình dạng board hay vị trí. Hai mạch cùng loại linh kiện
nhưng khác yêu cầu (dòng lớn, cách ly, RF) vẫn nhận cùng một đề nghị. Đề nghị là điểm bắt đầu để đọc NOTES.md và plan.json của thiết kế đó.
"""
import argparse
import collections
import json
import os
import re
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COVERAGE_MIN = 0.6       # ít nhất chừng này linh kiện chính của topology phải có trong khối
SHOWN = 3                # số đề nghị in cho mỗi khối

# (loại, nhãn, mẫu). Thứ tự có nghĩa: mẫu đứng trước thắng. Mẫu so với "ký hiệu | giá trị | tên footprint", không phân biệt hoa thường.
KINDS = (
    ("mounting", "lỗ bắt vít", r"MountingHole|Fiducial|TestPoint|^(H|MH|FID|TP)\d+ \|"),
    ("usb_c", "đầu nối USB-C", r"USB[_ -]?C|TYPE-?C"),
    ("microsd", "khe microSD", r"MICRO ?SD|TF[_ -]?CARD|DM3AT"),
    ("rj45", "đầu nối RJ45", r"RJ45|HR91\d+|MAGJACK"),
    ("ethernet", "PHY hoặc MAC Ethernet", r"W5[15]00|LAN87\d\d|ENC28J60|DP838\d\d|RTL8201|KSZ80\d\d|IP101"),
    ("esp32", "module ESP32", r"ESP32|ESP-?12|ESP8266|WROOM|WROVER"),
    ("stm8", "MCU STM8", r"STM8"),
    ("mcu_other", "MCU khác", r"STM32|ATMEGA|ATTINY|RP2040|RP2350|NRF5\d|SAMD\d|GD32|CH32|PIC\d\d|MSP430|ATSAM"),
    ("ch340", "cầu USB-UART", r"CH340|CH343|CH9102|CP210\d|FT23[012]"),
    ("can", "IC CAN", r"TJA10\d\d|MCP25[56]\d|SN65HVD23\d"),
    ("rs485", "IC RS-485", r"SP3485|MAX3?48\d|MAX1348\d|SN65HVD|THVD|ADM3?48\d|ST3485|SN75176"),
    ("esd_array", "IC chống ESD nhiều kênh", r"USBLC6|SRV05|TPD[24]E|PRTR5V|ESDA6V|SP0503"),
    ("stepper", "IC lái động cơ", r"A4988|DRV8\d+|TMC\d+|L298|TB67"),
    ("buck", "ổn áp xung", r"TLV62\d+|TPS5\d+|TPS6\d+|MP1584|MP2\d{3}|LM2596|AP3\d{3}|SY8\d+|MT3608|XL\d{4}|RT8\d+|AOZ\d+|LMR\d+|JW5\d+"),
    ("ldo_sot223", "LDO SOT-223", r"1117"),
    ("ldo_sot23", "LDO SOT-23-5", r"AP2112|ME6211|XC62\d\d|RT9013|MIC5219|TLV7\d\d|LP5907|AP7333|SPX3819|HT73\d\d|MCP170\d"),
    ("opto", "opto cách ly", r"PC8\d\d|EL817|EL357|LTV-?8\d\d|TLP\d+"),
    ("pmos", "MOSFET kênh P", r"AO3401|AO3407|SI2301|DMG2305|DMP\d|IRLML(64|52|93)\d\d|PMOS"),
    ("nmos", "MOSFET kênh N", r"AO340[02]|2N7002|BSS138|SI2302|IRLML|DMN\d|NMOS"),
    ("npn", "transistor NPN", r"MMBT3904|MMBT2222|S?S8050|BC8[14]7|2N3904"),
    ("buzzer", "còi", r"BUZZER|MLT-\d|CMT-\d"),
    ("ferrite", "ferrite", r"FERRITE|@ ?100 ?MHZ|BLM\d|FB_\d|^FB\d+ \|"),
    ("crystal", "thạch anh", r"CRYSTAL|XTAL|\dMHZ|32\.768|^(Y|X)\d+ \|"),
    ("ntc", "NTC", r"NTC|THERMISTOR|B3950"),
    ("tvs", "TVS", r"TVS|SM712|SMAJ|SMBJ|SMF\d|PESD|LESD|ESD\d"),
    ("schottky", "diode Schottky", r"SS[1-5]\d\b|B5819|1N58\d\d|MBR\d|BAT54|SCHOTTKY|B0520"),
    ("led", "LED", r"LED"),
    ("button", "nút nhấn", r"BTN|BUTTON|TACT|B3U|TL3342|SW_SPST|SW_PUSH|^(SW|S)\d+ \|"),
    ("conn", "đầu nối", r"^HDR_|^JST_|CONN|HEADER|TERMINAL|JST|MOLEX|SCREW|^(J|P|CN|X|JP)\d+ \|"),
)
# Vai của một đầu nối thường, đọc từ giá trị của nó và tên các net nó mang. Đầu nối có vai là tâm của một khối (T16, T41, T45...).
ROLES = (
    ("conn_i2c", "đầu nối I2C", r"I2C|SDA|SCL"),
    ("conn_spi", "đầu nối SPI", r"SPI|MOSI|MISO|SCLK|\bSCK"),
    ("conn_rs485", "đầu nối bus RS-485", r"RS-?485|485_?[AB]\b"),
    ("conn_debug", "đầu nối nạp và gỡ lỗi", r"SWIM|SWD|SWCLK|JTAG|PROG"),
    ("conn_uart", "đầu nối UART", r"UART|\bTXD?\d?\b|\bRXD?\d?\b|_TXD?\b|_RXD?\b"),
)
ROLE_PATTERN = tuple((kind, re.compile(pattern, re.IGNORECASE)) for kind, _, pattern in ROLES)
LABEL = {kind: label for kind, label, _ in KINDS + ROLES}
PATTERN = tuple((kind, re.compile(pattern, re.IGNORECASE)) for kind, _, pattern in KINDS)
SATELLITE = {"passive", "ferrite", "tvs", "schottky", "led", "button", "ntc", "conn", "crystal", "mounting"}      # không làm tâm khối
SERIES = {"passive", "ferrite", "schottky", "led"}                                                                 # hai chân, đi xuyên qua được khi dựng khối
POWER_PATH = {"usb_c", "conn", "conn_i2c", "conn_spi", "conn_rs485", "conn_debug", "conn_uart", "ldo_sot223", "ldo_sot23", "buck", "schottky", "pmos", "ferrite", "tvs"}            # qua net nguồn chỉ tính các loại này
CONNECTORS = {"conn", "conn_i2c", "conn_spi", "conn_rs485", "conn_debug", "conn_uart"}
CONNECTOR_WEIGHT_BOARD = 0.5     # so cả board: một đầu nối tính nửa linh kiện chính
CONNECTOR_WEIGHT_BLOCK = 0.25    # so một khối: thiết kế tham chiếu nhỏ thường có thêm một header đứng thay cho MCU, board thật không có header đó
GROUND = re.compile(r"GND|VSS|EARTH|SHIELD|PGND|AGND", re.IGNORECASE)
POWER = re.compile(r"^/?(\+?\d+(\.\d+)?V\d*\w*|\+?\dV\d\w*|VCC\w*|VDD\w*|VBUS\w*|VIN\w*|VBAT\w*|VSYS\w*|VOUT\w*|PWR\w*)$", re.IGNORECASE)
# Loại không có trong 50 thiết kế: gợi ý chung, KHÔNG phải số đo của repo này.
OUTSIDE = {
    "buck": "ổn áp xung: không có tham chiếu (repo chỉ có LDO). Giữ thứ tự nguồn → tụ vào → IC → cuộn cảm → tụ ra → tải của mục 'Thứ tự dòng nguồn'; "
            "tụ vào sát chân VIN–GND, nút SW ngắn, đường FB lấy từ pad tụ ra và tránh xa SW",
    "ethernet": "Ethernet: không có tham chiếu. Hai cặp TX/RX đi theo mục 'Cặp vi sai' (T24, T38); điện trở đầu cuối đứng sát chân PHY",
    "rj45": "RJ45: không có tham chiếu. Đặt như một đầu nối sát mép board, PHY quay hàng chân TX/RX về phía nó",
    "crystal": "thạch anh: không có tham chiếu. Thạch anh và hai tụ tải sát chân XI/XO, không track khác net đi dưới thân nó",
    "mcu_other": "MCU khác STM8/ESP32: không có tham chiếu đúng loại. Cách đặt tụ decoupling, reset và header nạp lấy từ T18–T20 (MCU có chân) hoặc T21–T23 (module)",
    "stepper": "IC lái động cơ: không có tham chiếu. Phần tải và diode dập gần nhất là T33",
    "can": "IC CAN: không có tham chiếu đúng loại. Bố trí gần nhất là khối RS-485 T38–T40 (đầu cuối 120 Ω, TVS sát đầu nối, cặp đi đối xứng)",
}


def classify(ref, value, footprint):
    """Loại của một linh kiện. Điện trở, tụ, cuộn cảm thường: 'passive'. Không nhận ra: 'unknown'."""
    text = f"{ref} | {value} | {footprint.split(':')[-1]}"
    for kind, pattern in PATTERN:
        if pattern.search(text):
            return kind
    if re.match(r"^(R|C|L|RN)\d+$", ref) or re.search(r"^(R|C|L)_\d{4}", footprint.split(":")[-1]):
        return "passive"
    return "unknown"


def _net_class(name, members):
    if not name or name.startswith("unconnected"):
        return None
    if GROUND.search(name):
        return "gnd"
    if POWER.match(name) or len(members) >= 9:
        return "power"
    return "signal"


def _assign_roles(parts, nets):
    """Đầu nối thường nhận vai theo giá trị của nó và tên các net không phải GND mà nó mang."""
    carried = collections.defaultdict(list)
    for name, net in nets.items():
        if net["class"] != "gnd":
            for ref in net["refs"]:
                carried[ref].append(name)
    for ref, part in parts.items():
        if part["kind"] != "conn":
            continue
        text = " ".join([part["value"]] + sorted(carried[ref]))
        part["kind"] = next((kind for kind, pattern in ROLE_PATTERN if pattern.search(text)), "conn")


def netlist_of_board(board):
    """{'parts': {ref: {'kind','value','pads'}}, 'nets': {tên: {'class','refs'}}} đọc từ một refkit.board.Board."""
    parts, members = {}, collections.defaultdict(set)
    for footprint in board.footprints.values():
        parts[footprint.ref] = {"kind": classify(footprint.ref, str(footprint.value or ""), str(footprint.lib_id or "")), "value": str(footprint.value or ""),
                                "pads": len({pad.number for pad in footprint.pads})}
        for pad in footprint.pads:
            if pad.net:
                members[pad.net].add(footprint.ref)
    nets = {}
    for name, refs in members.items():
        kind = _net_class(name, refs)
        if kind:
            nets[name] = {"class": kind, "refs": refs}
    _assign_roles(parts, nets)
    return {"parts": parts, "nets": nets}


def netlist_of_topology(topology):
    """Cùng cấu trúc, đọc từ một mục của dataset/topologies.json."""
    parts = {}
    for part in topology["parts"]:
        kind = classify(part["ref"], f"{part['part']} {part.get('value', '')}", part["part"])
        parts[part["ref"]] = {"kind": kind, "value": part.get("value", ""), "pads": 0}
    nets = {}
    for net in topology["nets"]:
        refs = {node.split(".")[0] for node in net["nodes"]}
        nets[net["name"]] = {"class": {"gnd": "gnd", "power": "power"}.get(net.get("class"), "signal"), "refs": refs}
    _assign_roles(parts, nets)
    return {"parts": parts, "nets": nets}


def signature(netlist):
    """Các loại linh kiện chính và số lượng (bỏ điện trở, tụ, lỗ bắt vít, linh kiện không nhận ra)."""
    return collections.Counter(part["kind"] for part in netlist["parts"].values() if part["kind"] not in ("passive", "unknown", "mounting"))


def cluster(netlist, hub):
    """Các linh kiện thuộc khối có tâm `hub` (kể cả hub)."""
    parts, nets = netlist["parts"], netlist["nets"]
    by_ref = collections.defaultdict(list)
    for name, net in nets.items():
        for ref in net["refs"]:
            by_ref[ref].append(name)
    block = {hub}
    for name in by_ref[hub]:
        net = nets[name]
        if net["class"] == "gnd":
            continue
        for ref in net["refs"]:
            kind = parts[ref]["kind"]
            if ref == hub or kind == "mounting":
                continue
            if net["class"] == "power" and kind not in POWER_PATH:
                continue
            block.add(ref)
            if kind not in SERIES:
                continue
            for onward in by_ref[ref]:                       # đi xuyên một linh kiện hai chân nối tiếp
                far = nets[onward]
                if onward == name or far["class"] == "gnd" or (far["class"] == "power" and kind == "passive"):
                    continue
                for other in far["refs"]:
                    if parts[other]["kind"] != "mounting" and not (far["class"] == "power" and parts[other]["kind"] not in POWER_PATH):
                        block.add(other)
    return block


def _weights(kind, count, hub_kind):
    """Trọng số của từng linh kiện loại `kind` trong một topology, xếp từ nặng tới nhẹ. Đầu nối nhẹ hơn; riêng tâm khối luôn tính đủ 1."""
    if kind not in CONNECTORS:
        return [1.0] * count
    if hub_kind is None:
        return [CONNECTOR_WEIGHT_BOARD] * count
    return ([1.0] if kind == hub_kind else []) + [CONNECTOR_WEIGHT_BLOCK] * (count - (1 if kind == hub_kind else 0))


def match(block_kinds, wanted, hub_kind=None):
    """(trọng số khớp, tỉ lệ phủ, các loại còn thiếu) của một topology có chữ ký `wanted` so với khối có các loại `block_kinds`.

    hub_kind: loại của tâm khối khi so một khối; None khi so cả board.
    """
    matched = sum(sum(_weights(kind, count, hub_kind)[:block_kinds.get(kind, 0)]) for kind, count in wanted.items())
    total = sum(sum(_weights(kind, count, hub_kind)) for kind, count in wanted.items())
    missing = {kind: count - block_kinds.get(kind, 0) for kind, count in wanted.items() if count > block_kinds.get(kind, 0)}
    return matched, (matched / total if total else 0.0), missing


def load_topologies(root=ROOT):
    with open(os.path.join(root, "dataset", "topologies.json"), encoding="utf-8") as handle:
        return json.load(handle)["topologies"]


def load_techniques(root=ROOT):
    """ID -> cột 'Kỹ thuật chính' của refdesigns/CATALOG.md (rỗng nếu chưa có file hoặc cột ghi '—')."""
    path = os.path.join(root, "refdesigns", "CATALOG.md")
    found = {}
    if not os.path.exists(path):
        return found
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            head = re.match(r"\[(T\d+)\]\(([^/]+)/NOTES\.md\)", cells[0]) if cells else None
            if head and len(cells) >= 10 and head.group(1) not in found:
                found[head.group(1)] = {"folder": head.group(2), "technique": "" if cells[-1] == "—" else cells[-1]}
    return found


def pick(netlist, topologies, shown=SHOWN):
    """Đề nghị cho từng khối của một netlist. Trả về {'blocks': [...], 'outside': [...], 'unknown': [...], 'references': [ID,...]}."""
    signatures = {topology["id"]: signature(netlist_of_topology(topology)) for topology in topologies}
    names = {topology["id"]: topology["name"] for topology in topologies}
    known = set().union(*signatures.values())
    parts = netlist["parts"]
    blocks, outside, unknown = [], [], []
    for ref in sorted(parts, key=lambda item: (-parts[item]["pads"], item)):
        kind = parts[ref]["kind"]
        if kind == "unknown":
            if parts[ref]["pads"] >= 3:
                unknown.append({"ref": ref, "value": parts[ref]["value"], "pads": parts[ref]["pads"]})
            continue
        if kind in OUTSIDE:
            outside.append({"ref": ref, "value": parts[ref]["value"], "kind": kind, "label": LABEL[kind], "hint": OUTSIDE[kind]})
            continue
        if kind in SATELLITE or kind not in known:
            continue
        members = cluster(netlist, ref)
        kinds = collections.Counter(parts[member]["kind"] for member in members)
        offers = []
        for identifier, wanted in signatures.items():
            if kind not in wanted:
                continue
            matched, coverage, missing = match(kinds, wanted, hub_kind=kind)
            if coverage >= COVERAGE_MIN:
                offers.append({"id": identifier, "name": names[identifier], "matched": matched, "coverage": round(coverage, 2),
                               "missing": [f"{count} × {LABEL[name]}" for name, count in sorted(missing.items())]})
        offers.sort(key=lambda offer: (-offer["matched"], -offer["coverage"], offer["id"]))
        blocks.append({"hub": ref, "value": parts[ref]["value"], "kind": kind, "label": LABEL[kind], "parts": len(members),
                       "kinds": {LABEL.get(name, name): count for name, count in sorted(kinds.items()) if name not in ("passive", "unknown")},
                       "offers": offers[:shown]})
    merged = []                                              # gộp các khối cùng loại có cùng đề nghị (các kênh lặp lại)
    for block in blocks:
        key = (block["kind"], tuple(offer["id"] for offer in block["offers"]))
        twin = next((item for item in merged if item["key"] == key), None)
        if twin:
            twin["hubs"].append(block["hub"])
        else:
            merged.append({**block, "key": key, "hubs": [block["hub"]]})
    for block in merged:
        del block["key"], block["hub"]
    whole = signature(netlist)                              # cả board như một khối: board nhỏ thường trùng đúng một topology
    overall = []
    for identifier, wanted in signatures.items():
        matched, coverage, missing = match(whole, wanted)
        if coverage >= COVERAGE_MIN:
            extra = sum((whole - wanted).values())
            overall.append({"id": identifier, "name": names[identifier], "matched": matched, "coverage": round(coverage, 2), "extra_parts": extra,
                            "missing": [f"{count} × {LABEL[name]}" for name, count in sorted(missing.items())]})
    overall.sort(key=lambda offer: (-offer["matched"], -offer["coverage"], offer["extra_parts"], offer["id"]))
    references = sorted({offer["id"] for block in merged for offer in block["offers"][:1]} | {offer["id"] for offer in overall[:1]})
    return {"board": overall[:shown], "blocks": merged, "outside": outside, "unknown": unknown, "references": references}


def report(result, techniques):
    lines = []
    if result["board"]:
        best = result["board"][0]
        missing = f"; board không có: {', '.join(best['missing'])}" if best["missing"] else ""
        lines.append(f"Cả board gần nhất với {best['id']} {best['name']}: phủ {int(round(best['coverage'] * 100))} %{missing}; "
                     f"board có thêm {best['extra_parts']} linh kiện chính ngoài thiết kế đó")
    for block in result["blocks"]:
        hubs = ", ".join(block["hubs"])
        lines.append(f"Khối {hubs}  {block['value']}  [{block['label']}]  ({block['parts']} linh kiện trong khối)")
        if not block["offers"]:
            lines.append("    không thiết kế tham chiếu nào phủ được 60 % khối này: bố trí theo 'Thứ tự quyết định khi bố trí' của refkit/HAND_LAYOUT.md")
        for offer in block["offers"]:
            missing = f"; board không có: {', '.join(offer['missing'])}" if offer["missing"] else ""
            note = techniques.get(offer["id"], {})
            folder = f"refdesigns/{note['folder']}/" if note.get("folder") else ""
            lines.append(f"    {offer['id']} {offer['name']}  phủ {int(round(offer['coverage'] * 100))} %{missing}  {folder}")
            if note.get("technique"):
                lines.append(f"        {note['technique']}")
    if result["outside"]:
        lines.append("KHÔNG có thiết kế tham chiếu (gợi ý dưới đây là quy tắc chung, chưa có số đo ở repo này):")
        for item in result["outside"]:
            lines.append(f"    {item['ref']}  {item['value']}: {item['hint']}")
    if result["unknown"]:
        lines.append("Không nhận ra loại (thêm mẫu vào KINDS của refkit/pick.py nếu cần): " + ", ".join(f"{item['ref']} {item['value']}" for item in result["unknown"]))
    lines.append("Đọc trước: " + (", ".join(result["references"]) or "không có") + "  (NOTES.md và plan.json của từng thiết kế; bảng đầy đủ ở refdesigns/CATALOG.md)")
    return "\n".join(lines)


def selftest(root=ROOT):
    """Mỗi board tham chiếu, xét cả board, phải khớp trọn topology của chính nó: phủ 100 %, không thừa linh kiện chính, không topology nào khớp nhiều hơn.

    Phép thử này bắt được chỗ bảng KINDS đọc tên trong dataset (USB_C_16P, HDR_4) khác với footprint KiCad của cùng linh kiện. Trả về danh sách ID không đạt.
    """
    topologies = load_topologies(root)
    techniques = load_techniques(root)
    failed = []
    for topology in topologies:
        folder = techniques.get(topology["id"], {}).get("folder")
        path = os.path.join(root, "refdesigns", folder or "", "board.kicad_pcb")
        if not folder or not os.path.exists(path):
            failed.append(topology["id"] + " (không thấy board)")
            continue
        offers = pick(netlist_of_board(model.Board(path)), topologies, shown=len(topologies))["board"]
        own = next((offer for offer in offers if offer["id"] == topology["id"]), None)
        if own is None or own["coverage"] < 0.999 or own["extra_parts"] or own["matched"] < offers[0]["matched"]:
            failed.append(topology["id"])
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb", nargs="?", help="file .kicad_pcb (chỉ cần footprint và net)")
    parser.add_argument("--json", action="store_true", help="in JSON thay cho bảng")
    parser.add_argument("--shown", type=int, default=SHOWN, help="số đề nghị cho mỗi khối")
    parser.add_argument("--selftest", action="store_true", help="kiểm rằng mỗi thiết kế tham chiếu tự nhận ra chính nó")
    args = parser.parse_args()
    if args.selftest:
        failed = selftest()
        print(json.dumps({"failed": failed}, ensure_ascii=False))
        return 1 if failed else 0
    if not args.pcb:
        parser.error("cần một file .kicad_pcb")
    result = pick(netlist_of_board(model.Board(args.pcb)), load_topologies(), shown=args.shown)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
    else:
        print(report(result, load_techniques()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
