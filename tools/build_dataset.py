#!/usr/bin/env python3
"""Sinh bộ dữ liệu chuẩn hoá: dataset/components.json + dataset/topologies.json.

Nguồn sự thật DUY NHẤT là file này. Không sửa tay file JSON; sửa ở đây rồi chạy:
    python tools/build_dataset.py          # sinh + tự kiểm
    python tools/build_dataset.py --check  # chỉ kiểm
"""
import json, sys, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------- components
# pins: tên logic -> danh sách pad của footprint KiCad. verify=True: pinout lấy
# theo datasheet thường dùng, PHẢI đối chiếu lại datasheet đúng MPN trước khi sản xuất.
def two(fp, a="1", b="2", na="1", nb="2"): return {na: [a], nb: [b]}
C = {
 "R_0603":   {"cls": "R", "footprint": "Resistor_SMD:R_0603_1608Metric", "pins": two(0), "verify": False},
 "C_0603":   {"cls": "C", "footprint": "Capacitor_SMD:C_0603_1608Metric", "pins": two(0), "verify": False},
 "C_0805":   {"cls": "C", "footprint": "Capacitor_SMD:C_0805_2012Metric", "pins": two(0), "verify": False},
 "FB_0603":  {"cls": "FB", "footprint": "Inductor_SMD:L_0603_1608Metric", "pins": two(0), "verify": False},
 "LED_0603": {"cls": "LED", "footprint": "LED_SMD:LED_0603_1608Metric", "pins": {"K": ["1"], "A": ["2"]}, "verify": False},
 "TVS_0402": {"cls": "D", "footprint": "Diode_SMD:D_0402_1005Metric", "pins": {"K": ["1"], "A": ["2"]}, "verify": True},
 "SS14":     {"cls": "D", "footprint": "Diode_SMD:D_SMA", "pins": {"K": ["1"], "A": ["2"]}, "verify": False},
 "NTC_0603": {"cls": "TH", "footprint": "Resistor_SMD:R_0603_1608Metric", "pins": two(0), "verify": False},
 "AO3400A":  {"cls": "Q", "footprint": "Package_TO_SOT_SMD:SOT-23", "pins": {"G": ["1"], "S": ["2"], "D": ["3"]}, "verify": True},
 "AO3401A":  {"cls": "Q", "footprint": "Package_TO_SOT_SMD:SOT-23", "pins": {"G": ["1"], "S": ["2"], "D": ["3"]}, "verify": True},
 "MMBT3904": {"cls": "Q", "footprint": "Package_TO_SOT_SMD:SOT-23", "pins": {"B": ["1"], "E": ["2"], "C": ["3"]}, "verify": True},
 "PC817":    {"cls": "U", "footprint": "Package_DIP:SMDIP-4_W7.62mm", "pins": {"A": ["1"], "K": ["2"], "E": ["3"], "C": ["4"]}, "verify": True},
 "BTN_6x6":  {"cls": "SW", "footprint": "Button_Switch_SMD:SW_SPST_TL3342", "pins": {"1": ["1"], "2": ["2"]}, "verify": True},   # footprint TL3342 chỉ có pad "1" (x2) và "2" (x2)
 "BUZZER":   {"cls": "BZ", "footprint": "Buzzer_Beeper:Buzzer_12x9.5RM7.6", "pins": {"+": ["1"], "-": ["2"]}, "verify": True},
 "AMS1117-3.3": {"cls": "U", "footprint": "Package_TO_SOT_SMD:SOT-223-3_TabPin2",
                 "pins": {"GND": ["1"], "VOUT": ["2"], "VIN": ["3"]}, "verify": True},
 "AP2112K-3.3": {"cls": "U", "footprint": "Package_TO_SOT_SMD:SOT-23-5",
                 "pins": {"VIN": ["1"], "GND": ["2"], "EN": ["3"], "NC": ["4"], "VOUT": ["5"]}, "verify": True},
 "USBLC6-2SC6": {"cls": "U", "footprint": "Package_TO_SOT_SMD:SOT-23-6",
                 "pins": {"IO1": ["1", "6"], "GND": ["2"], "IO2": ["3", "4"], "VBUS": ["5"]}, "verify": True},
 "SP3485":   {"cls": "U", "footprint": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
              "pins": {"RO": ["1"], "RE#": ["2"], "DE": ["3"], "DI": ["4"], "GND": ["5"], "A": ["6"], "B": ["7"], "VCC": ["8"]}, "verify": True},
 "CH340C":   {"cls": "U", "footprint": "Package_SO:SOIC-16_3.9x9.9mm_P1.27mm",
              "pins": {"GND": ["1"], "TXD": ["2"], "RXD": ["3"], "V3": ["4"], "UD+": ["5"], "UD-": ["6"], "NC7": ["7"], "NC8": ["8"],
                       "CTS#": ["9"], "DSR#": ["10"], "RI#": ["11"], "DCD#": ["12"], "DTR#": ["13"], "RTS#": ["14"], "R232": ["15"], "VCC": ["16"]}, "verify": True},
 "STM8S003F3": {"cls": "U", "footprint": "Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm",
              "pins": {"PD4": ["1"], "PD5_TX": ["2"], "PD6_RX": ["3"], "NRST": ["4"], "PA1": ["5"], "PA2": ["6"], "VSS": ["7"], "VCAP": ["8"],
                       "VDD": ["9"], "PA3": ["10"], "PB5": ["11"], "PB4": ["12"], "PC3": ["13"], "PC4": ["14"], "PC5": ["15"], "PC6": ["16"],
                       "PC7": ["17"], "PD1_SWIM": ["18"], "PD2": ["19"], "PD3": ["20"]}, "verify": True},
 "ESP32-S3-WROOM-1": {"cls": "U", "footprint": "RF_Module:ESP32-S3-WROOM-1",
              "pins": dict({"GND": ["1", "40", "41"], "3V3": ["2"], "EN": ["3"], "IO4": ["4"], "IO5": ["5"], "IO6": ["6"], "IO7": ["7"],
                       "IO15": ["8"], "IO16": ["9"], "IO17": ["10"], "IO18": ["11"], "IO8": ["12"], "IO19": ["13"], "IO20": ["14"],
                       "IO3": ["15"], "IO46": ["16"], "IO9": ["17"], "IO10": ["18"], "IO11": ["19"], "IO12": ["20"], "IO13": ["21"],
                       "IO14": ["22"], "IO21": ["23"], "IO47": ["24"], "IO48": ["25"], "IO45": ["26"], "IO0": ["27"], "IO35": ["28"],
                       "IO36": ["29"], "IO37": ["30"], "IO38": ["31"], "IO39": ["32"], "IO40": ["33"], "IO41": ["34"], "IO42": ["35"],
                       "RXD0": ["36"], "TXD0": ["37"], "IO2": ["38"], "IO1": ["39"]}), "verify": True, "keepout": "antenna"},
 "MICROSD":  {"cls": "J", "footprint": "Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5",
              "pins": {"DAT2": ["1"], "DAT3": ["2"], "CMD": ["3"], "VDD": ["4"], "CLK": ["5"], "VSS": ["6"], "DAT0": ["7"], "DAT1": ["8"],
                       "CD": ["9"], "SHIELD": ["10", "SH"]}, "verify": True},   # pad 10: đầu còn lại của công tắc phát hiện thẻ; SH (x4): vỏ. Cả hai về GND
 "USB_C_16P": {"cls": "J", "footprint": "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
              "pins": {"GND": ["A1", "B12", "A12", "B1"], "VBUS": ["A4", "B9", "A9", "B4"], "CC1": ["A5"], "CC2": ["B5"],
                       "DP": ["A6", "B6"], "DN": ["A7", "B7"], "SBU1": ["A8"], "SBU2": ["B8"], "SHIELD": ["SH"]}, "verify": True},
 # ---- bổ sung 16/12/2026 (T51-T59): LDO SOT-23-5 của chủ repo, bộ nguồn xung có vòng dòng nóng, cảm biến LGA/DFN, bảo vệ pin.
 # Pinout đã đối chiếu datasheet (ghi nguồn trong refdesigns_rulebook/<bài>/NOTES.md); verify=True vẫn nghĩa là phải đối chiếu lại đúng MPN khi đặt hàng.
 "R_0402":   {"cls": "R", "footprint": "Resistor_SMD:R_0402_1005Metric", "pins": two(0), "verify": False},
 "C_0402":   {"cls": "C", "footprint": "Capacitor_SMD:C_0402_1005Metric", "pins": two(0), "verify": False},
 "C_1206":   {"cls": "C", "footprint": "Capacitor_SMD:C_1206_3216Metric", "pins": two(0), "verify": False},
 "SS34":     {"cls": "D", "footprint": "Diode_SMD:D_SMA", "pins": {"K": ["1"], "A": ["2"]}, "verify": False},
 "PMEG3020EH": {"cls": "D", "footprint": "Diode_SMD:D_SOD-123F", "pins": {"K": ["1"], "A": ["2"]}, "verify": True},
 "B5819W":   {"cls": "D", "footprint": "Diode_SMD:D_SOD-123", "pins": {"K": ["1"], "A": ["2"]}, "verify": True},   # Schottky 1 A 40 V
 "L_4030":   {"cls": "L", "footprint": "Inductor_SMD:L_Sunlord_SWPA4030S", "pins": two(0), "verify": False},
 "L_5040":   {"cls": "L", "footprint": "Inductor_SMD:L_Sunlord_SWPA5040S", "pins": two(0), "verify": False},
 "L_XAL4030": {"cls": "L", "footprint": "Inductor_SMD:L_Coilcraft_XAL4030-XXX", "pins": two(0), "verify": False},
 # ABLIC S-1335 (datasheet S1335_E rev 1.5, bảng 15): chân 4 SST là chân CHỌN thời gian khởi động mềm ("H" 0.1 ms, "L" 1.0 ms,
 # có kéo lên bên trong), không phải chân tụ. Bản J: ON/OFF tích cực mức cao, có kéo xuống bên trong và xả VOUT khi tắt. CIN = CL >= 1 uF.
 "S-1335J33": {"cls": "U", "footprint": "Package_TO_SOT_SMD:SOT-23-5",
               "pins": {"VIN": ["1"], "VSS": ["2"], "ON_OFF": ["3"], "SST": ["4"], "VOUT": ["5"]}, "verify": True},
 # Microchip MCP73831 SOT-23-5: cùng vỏ với S-1335 nhưng pinout khác hẳn (bài học: không chép routing theo vỏ).
 "MCP73831": {"cls": "U", "footprint": "Package_TO_SOT_SMD:SOT-23-5",
              "pins": {"STAT": ["1"], "VSS": ["2"], "VBAT": ["3"], "VDD": ["4"], "PROG": ["5"]}, "verify": True},
 # TI TLV62569DBV (SLVSDG1C, Pin Functions): buck đồng bộ 2 A trong SOT-23-5, VFB 0.6 V.
 "TLV62569DBV": {"cls": "U", "footprint": "Package_TO_SOT_SMD:SOT-23-5",
                 "pins": {"EN": ["1"], "GND": ["2"], "SW": ["3"], "VIN": ["4"], "FB": ["5"]}, "verify": True},
 # TI TPS563200DDC (SLVSCB0E, Pin Functions): buck đồng bộ 3 A, vỏ DDC (SOT-23-THIN 6 chân), VFB 0.765 V.
 "TPS563200": {"cls": "U", "footprint": "Package_TO_SOT_SMD:TSOT-23-6",
               "pins": {"GND": ["1"], "SW": ["2"], "VIN": ["3"], "VFB": ["4"], "EN": ["5"], "VBST": ["6"]}, "verify": True},
 # TI LMR14010A DDC (SLUSD87A, bảng 4-1): buck KHÔNG đồng bộ 1 A, diode Schottky ngoài, VFB 0.765 V, SHDN có nguồn dòng kéo lên (để hở = bật).
 "LMR14010A": {"cls": "U", "footprint": "Package_TO_SOT_SMD:TSOT-23-6",
               "pins": {"CB": ["1"], "GND": ["2"], "FB": ["3"], "SHDN": ["4"], "VIN": ["5"], "SW": ["6"]}, "verify": True},
 # Aerosemi MT3608 SOT-23-6: boost 1.2 MHz, VREF 0.6 V, chân 6 NC.
 "MT3608":   {"cls": "U", "footprint": "Package_TO_SOT_SMD:SOT-23-6",
              "pins": {"SW": ["1"], "GND": ["2"], "FB": ["3"], "EN": ["4"], "IN": ["5"], "NC": ["6"]}, "verify": True},
 # ST LIS2DH12 LGA-12 2x2: chân 5 (Res) nối GND, 6-8 GND; CS lên VDD_IO = chế độ I2C; SA0 xuống GND = địa chỉ 0x18.
 "LIS2DH12": {"cls": "U", "footprint": "Package_LGA:LGA-12_2x2mm_P0.5mm",
              "pins": {"SCL": ["1"], "CS": ["2"], "SDO_SA0": ["3"], "SDA": ["4"], "RES": ["5"], "GND": ["6", "7", "8"], "VDD": ["9"],
                       "VDD_IO": ["10"], "INT2": ["11"], "INT1": ["12"]}, "verify": True},
 # Sensirion SHT40 DFN-4 1.5x1.5: footprint không có pad giữa (pad giữa của vỏ không nối điện).
 "SHT40":    {"cls": "U", "footprint": "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad",
              "pins": {"SDA": ["1"], "SCL": ["2"], "VDD": ["3"], "VSS": ["4"]}, "verify": True},
 # ABLIC S-82N1B (SNT-6A) và Toshiba SSM6N58NU (UDFN6, hai pad máng D1/D2): KiCad không có footprint chuẩn, dùng thư viện riêng
 # refkit/footprints/Refkit.pretty (kích thước pad lấy từ thư viện OTUMU của chủ repo, phải đối chiếu land pattern của hãng trước khi đặt mạch).
 "S-82N1BAA": {"cls": "U", "footprint": "Refkit:ABLIC_SNT-6A",
               "pins": {"PS": ["1"], "CO": ["2"], "DO": ["3"], "VSS": ["4"], "VDD": ["5"], "VM": ["6"]}, "verify": True},
 "SSM6N58NU": {"cls": "Q", "footprint": "Refkit:Toshiba_UDFN6_2x2mm_P0.65mm_2EP",
               "pins": {"S1": ["1"], "G1": ["2"], "D2": ["3"], "S2": ["4"], "G2": ["5"], "D1": ["6"]}, "verify": True},
 # Diodes Inc. AP63205 (datasheet AP63200/1/3/5, Pin Descriptions): buck đồng bộ 2 A, 5 V cố định, TSOT26; VIN (3) và GND (4)
 # nằm cạnh nhau ở cùng một đầu vỏ nên tụ vào đặt ngang ngay dưới hai chân, vòng nóng khép trên một lớp. FB nối thẳng VOUT.
 "AP63205": {"cls": "U", "footprint": "Package_TO_SOT_SMD:TSOT-23-6",
             "pins": {"FB": ["1"], "EN": ["2"], "VIN": ["3"], "GND": ["4"], "SW": ["5"], "BST": ["6"]}, "verify": True},
 "JST_XH_2": {"cls": "J", "footprint": "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical",
              "pins": {"1": ["1"], "2": ["2"]}, "verify": False},
}
for n in (2, 3, 4, 5, 6):
    C[f"JST_PH_{n}"] = {"cls": "J", "footprint": f"Connector_JST:JST_PH_B{n}B-PH-K_1x{n:02d}_P2.00mm_Vertical",
                        "pins": {str(i): [str(i)] for i in range(1, n + 1)}, "verify": False}
    C[f"HDR_{n}"] = {"cls": "J", "footprint": f"Connector_PinHeader_2.54mm:PinHeader_1x{n:02d}_P2.54mm_Vertical",
                     "pins": {str(i): [str(i)] for i in range(1, n + 1)}, "verify": False}

TIER = {"J": 1, "SW": 1, "BZ": 1, "L": 3}   # cơ khí; MCU = 2; IC ngoại vi/nguồn và cuộn cảm công suất = 3; R/C/D/FB/LED = 4

# ---------------------------------------------------------------- builder
class B:
    def __init__(s, tid, name, cat, intent):
        s.d = {"id": tid, "name": name, "category": cat, "intent": intent, "parts": [], "nets": collections.OrderedDict()}
        s.cnt = collections.Counter()
    def add(s, part, value="", role=None, target=None, edge=None, tier=None, ref=None):
        cls = C[part]["cls"]
        pref = {"TH": "TH", "FB": "FB", "LED": "D", "BZ": "BZ", "SW": "SW"}.get(cls, cls)
        if ref is None:
            s.cnt[pref] += 1; ref = f"{pref}{s.cnt[pref]}"
        if tier is None:
            tier = TIER.get(cls, 2 if part.startswith(("STM8", "ESP32")) else 3 if cls in ("U", "Q") else 4)
        p = {"ref": ref, "part": part, "value": value, "tier": tier}
        if role: p["role"] = role
        if target: p["target"] = target          # pad mà linh kiện vệ tinh phải bám
        if edge: p["edge"] = edge                # cạnh board cho connector: N/S/E/W
        s.d["parts"].append(p); return ref
    def net(s, name, *nodes, cls=None):
        n = s.d["nets"].setdefault(name, {"class": cls or klass(name), "nodes": []})
        for x in nodes:
            if x not in n["nodes"]: n["nodes"].append(x)
    def done(s, checks=()):
        d = s.d; d["nets"] = [{"name": k, **v} for k, v in d["nets"].items()]
        npart = len(d["parts"])
        side = 10 if npart <= 4 else 15 if npart <= 8 else 20 if npart <= 14 else 30 if npart <= 26 else 40
        d["board"] = {"w_mm": side, "h_mm": side, "layers": 2, "note": "kích thước gợi ý; bài test có thể yêu cầu thu nhỏ"}
        d["checks"] = sorted(set(BASE_CHECKS) | set(checks))
        d["difficulty"] = 1 if npart <= 6 else 2 if npart <= 14 else 3
        return d

def klass(n):
    if n == "GND": return "gnd"
    if n in ("SW", "BST") or n.startswith(("SW_", "BST_")): return "switch"   # nút chuyển mạch của bộ nguồn xung: dv/dt lớn, nguồn nhiễu
    if n.startswith(("+", "VBUS", "VIN", "3V3", "5V", "VBAT", "BAT_", "PROT_DRAIN")): return "power"
    if n in ("USB_DP", "USB_DN", "RS485_A", "RS485_B"): return "diff"
    if n.startswith(("XTAL", "VCAP", "NRST", "EN", "FB")): return "sensitive"
    return "signal"

BASE_CHECKS = ["P_OVERLAP", "P_EDGE", "P_SAT_DIST", "P_SAT_ANGLE", "P_CROSS", "P_HPWL", "R_WIDTH", "R_VIA", "R_UNROUTED", "DRC_NATIVE"]

# ---------------------------------------------------------------- blocks
def usbc_sink(b, vbus="VBUS", tvs=False, esd=False, data=False, edge="N"):
    j = b.add("USB_C_16P", "USB-C 16P", role="anchor", edge=edge)
    b.net("GND", f"{j}.GND", f"{j}.SHIELD"); b.net(vbus, f"{j}.VBUS")
    r1 = b.add("R_0603", "5.1k", role="satellite", target=f"{j}.CC1"); r2 = b.add("R_0603", "5.1k", role="satellite", target=f"{j}.CC2")
    b.net("CC1", f"{j}.CC1", f"{r1}.1"); b.net("CC2", f"{j}.CC2", f"{r2}.1"); b.net("GND", f"{r1}.2", f"{r2}.2")
    if tvs:
        d = b.add("TVS_0402", "TVS 5V", role="satellite", target=f"{j}.VBUS"); b.net(vbus, f"{d}.K"); b.net("GND", f"{d}.A")
    if data:
        b.net("USB_DP", f"{j}.DP"); b.net("USB_DN", f"{j}.DN")
        if esd:
            u = b.add("USBLC6-2SC6", "USBLC6-2SC6", role="satellite", target=f"{j}.DP")
            b.net("USB_DP", f"{u}.IO1"); b.net("USB_DN", f"{u}.IO2"); b.net(vbus, f"{u}.VBUS"); b.net("GND", f"{u}.GND")
    c = b.add("C_0805", "10u", role="bulk", target=f"{j}.VBUS"); b.net(vbus, f"{c}.1"); b.net("GND", f"{c}.2")
    return j

def ams1117(b, vin="+5V", vout="+3V3", led=False):
    u = b.add("AMS1117-3.3", "AMS1117-3.3")
    ci = b.add("C_0805", "10u", role="satellite", target=f"{u}.VIN"); co = b.add("C_0805", "22u", role="satellite", target=f"{u}.VOUT")
    b.net(vin, f"{u}.VIN", f"{ci}.1"); b.net(vout, f"{u}.VOUT", f"{co}.1"); b.net("GND", f"{u}.GND", f"{ci}.2", f"{co}.2")
    if led:
        r = b.add("R_0603", "1k"); d = b.add("LED_0603", "green")
        b.net(vout, f"{r}.1"); b.net("PWR_LED", f"{r}.2", f"{d}.A"); b.net("GND", f"{d}.K")
    return u

def ap2112(b, vin="+5V", vout="+3V3", en_rc=False):
    u = b.add("AP2112K-3.3", "AP2112K-3.3")
    ci = b.add("C_0603", "1u", role="satellite", target=f"{u}.VIN"); co = b.add("C_0603", "1u", role="satellite", target=f"{u}.VOUT")
    b.net(vin, f"{u}.VIN", f"{ci}.1"); b.net(vout, f"{u}.VOUT", f"{co}.1"); b.net("GND", f"{u}.GND", f"{ci}.2", f"{co}.2")
    if en_rc:
        r = b.add("R_0603", "100k", role="satellite", target=f"{u}.EN"); c = b.add("C_0603", "1u", role="satellite", target=f"{u}.EN")
        b.net(vin, f"{r}.1"); b.net("EN_LDO", f"{u}.EN", f"{r}.2", f"{c}.1"); b.net("GND", f"{c}.2")
    else:
        b.net(vin, f"{u}.EN")
    return u

def stm8(b, vdd="+5V", swim=True):
    u = b.add("STM8S003F3", "STM8S003F3P6", role="core")
    c1 = b.add("C_0603", "1u", role="satellite", target=f"{u}.VCAP"); c2 = b.add("C_0603", "100n", role="satellite", target=f"{u}.VDD")
    r = b.add("R_0603", "10k", role="satellite", target=f"{u}.NRST")
    b.net("VCAP", f"{u}.VCAP", f"{c1}.1"); b.net(vdd, f"{u}.VDD", f"{c2}.1", f"{r}.1"); b.net("GND", f"{u}.VSS", f"{c1}.2", f"{c2}.2")
    b.net("NRST", f"{u}.NRST", f"{r}.2")
    if swim:
        j = b.add("HDR_4", "SWIM", role="anchor", edge="E")
        b.net(vdd, f"{j}.1"); b.net("SWIM", f"{j}.2", f"{u}.PD1_SWIM"); b.net("NRST", f"{j}.3"); b.net("GND", f"{j}.4")
    return u

def esp32(b, v="+3V3", boot=True):
    u = b.add("ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N8", role="core")
    cb = b.add("C_0805", "10u", role="satellite", target=f"{u}.3V3"); cd = b.add("C_0603", "100n", role="satellite", target=f"{u}.3V3")
    r = b.add("R_0603", "10k", role="satellite", target=f"{u}.EN"); c = b.add("C_0603", "1u", role="satellite", target=f"{u}.EN")
    b.net(v, f"{u}.3V3", f"{cb}.1", f"{cd}.1", f"{r}.1"); b.net("GND", f"{u}.GND", f"{cb}.2", f"{cd}.2", f"{c}.2")
    b.net("EN", f"{u}.EN", f"{r}.2", f"{c}.1")
    if boot:
        s = b.add("BTN_6x6", "BOOT", role="anchor", edge="S"); b.net("IO0", f"{u}.IO0", f"{s}.1"); b.net("GND", f"{s}.2")
    return u

def ch340c(b, vcc="+5V", usb_from=None):
    u = b.add("CH340C", "CH340C")
    c1 = b.add("C_0603", "100n", role="satellite", target=f"{u}.V3"); c2 = b.add("C_0603", "100n", role="satellite", target=f"{u}.VCC")
    # CH340C: VCC=5V -> V3 chỉ nối tụ 100n; VCC=3V3 -> V3 nối thẳng VCC (datasheet)
    b.net(vcc if vcc == "+3V3" else "V3", f"{u}.V3", f"{c1}.1"); b.net(vcc, f"{u}.VCC", f"{c2}.1"); b.net("GND", f"{u}.GND", f"{c1}.2", f"{c2}.2")
    b.net("USB_DP", f"{u}.UD+"); b.net("USB_DN", f"{u}.UD-")
    return u

def nmos_ch(b, u_pin, load_net, src="+5V", gate="GATE", flyback=False, idx=""):
    q = b.add("AO3400A", "AO3400A", role="driver")
    rs = b.add("R_0603", "100", role="satellite", target=f"{q}.G"); rp = b.add("R_0603", "10k", role="satellite", target=f"{q}.G")
    pw = f"PWM{idx}"; g = f"{gate}{idx}"
    b.net(pw, u_pin, f"{rs}.1"); b.net(g, f"{rs}.2", f"{rp}.1", f"{q}.G"); b.net("GND", f"{q}.S", f"{rp}.2"); b.net(load_net, f"{q}.D")
    if flyback:
        d = b.add("SS14", "SS14", role="satellite", target=f"{q}.D"); b.net(load_net, f"{d}.A"); b.net(src, f"{d}.K")
    return q

def sp3485(b, vcc="+3V3", tvs=False, term=True):
    u = b.add("SP3485", "SP3485EN")
    c = b.add("C_0603", "100n", role="satellite", target=f"{u}.VCC"); b.net(vcc, f"{u}.VCC", f"{c}.1"); b.net("GND", f"{u}.GND", f"{c}.2")
    j = b.add("JST_PH_3", "RS485", role="anchor", edge="W")
    b.net("RS485_A", f"{u}.A", f"{j}.1"); b.net("RS485_B", f"{u}.B", f"{j}.2"); b.net("GND", f"{j}.3")
    b.net("RS485_DE", f"{u}.DE", f"{u}.RE#")
    if term:
        rt = b.add("R_0603", "120"); ra = b.add("R_0603", "680"); rb = b.add("R_0603", "680")
        b.net("RS485_A", f"{rt}.1", f"{ra}.2"); b.net("RS485_B", f"{rt}.2", f"{rb}.1"); b.net(vcc, f"{ra}.1"); b.net("GND", f"{rb}.2")
    if tvs:
        for line in ("A", "B"):
            d = b.add("TVS_0402", "SM712-equiv", role="satellite", target=f"{j}.{1 if line == 'A' else 2}")
            b.net(f"RS485_{line}", f"{d}.K"); b.net("GND", f"{d}.A")
    return u

def microsd(b, v="+3V3", with_cd=True):
    j = b.add("MICROSD", "microSD", role="anchor", edge="S")
    cb = b.add("C_0805", "10u", role="satellite", target=f"{j}.VDD"); cd = b.add("C_0603", "100n", role="satellite", target=f"{j}.VDD")
    b.net(v, f"{j}.VDD", f"{cb}.1", f"{cd}.1"); b.net("GND", f"{j}.VSS", f"{j}.SHIELD", f"{cb}.2", f"{cd}.2")
    for sig, pin in (("SD_CMD", "CMD"), ("SD_D0", "DAT0"), ("SD_D1", "DAT1"), ("SD_D2", "DAT2"), ("SD_CS", "DAT3")):
        r = b.add("R_0603", "10k", role="satellite", target=f"{j}.{pin}"); b.net(sig, f"{j}.{pin}", f"{r}.2"); b.net(v, f"{r}.1")
    b.net("SD_CLK", f"{j}.CLK")
    if with_cd: b.net("SD_CD", f"{j}.CD")
    return j

def button(b, mcu_pin, v="+3V3", name="BTN", rc=True):
    s = b.add("BTN_6x6", name, role="anchor", edge="S"); r = b.add("R_0603", "10k")
    b.net(v, f"{r}.1"); b.net(name, f"{s}.1", f"{r}.2"); b.net("GND", f"{s}.2")
    if rc:
        rs = b.add("R_0603", "1k", role="satellite", target=mcu_pin); c = b.add("C_0603", "100n", role="satellite", target=mcu_pin)
        b.net(name, f"{rs}.1"); b.net(f"{name}_IN", f"{rs}.2", f"{c}.1", mcu_pin); b.net("GND", f"{c}.2")
    else:
        b.net(name, mcu_pin)

def led_out(b, mcu_pin, name):
    r = b.add("R_0603", "1k", role="satellite", target=mcu_pin); d = b.add("LED_0603", "LED")
    b.net(name, mcu_pin, f"{r}.1"); b.net(f"{name}_A", f"{r}.2", f"{d}.A"); b.net("GND", f"{d}.K")

def i2c_header(b, sda, scl, v="+3V3", pull=True, edge="E"):
    j = b.add("JST_PH_4", "I2C", role="anchor", edge=edge)
    b.net(v, f"{j}.1"); b.net("GND", f"{j}.2"); b.net("I2C_SDA", f"{j}.3", sda); b.net("I2C_SCL", f"{j}.4", scl)
    if pull:
        r1 = b.add("R_0603", "4.7k"); r2 = b.add("R_0603", "4.7k")
        b.net(v, f"{r1}.1", f"{r2}.1"); b.net("I2C_SDA", f"{r1}.2"); b.net("I2C_SCL", f"{r2}.2")

# ---------------------------------------------------------------- 50 topologies
T = []
def new(tid, name, cat, intent): b = B(tid, name, cat, intent); T.append(b); return b

b = new("T01", "usbc_sink_5v", "power_input", "USB-C sink 5V: CC1/CC2 5.1k, bulk cap"); usbc_sink(b)
b = new("T02", "usbc_sink_tvs", "power_input", "USB-C sink + TVS VBUS"); usbc_sink(b, tvs=True)
b = new("T03", "usbc_sink_tvs_esd_data", "power_input", "USB-C sink + TVS + ESD array cho D+/D-"); usbc_sink(b, tvs=True, esd=True, data=True)
b = new("T04", "jst2_schottky_input", "power_input", "Nguồn JST2 qua Schottky chống ngược, bulk cap")
j = b.add("JST_PH_2", "PWR", role="anchor", edge="W"); d = b.add("SS14", "SS14", role="satellite", target=f"{j}.1"); c = b.add("C_0805", "10u", role="bulk", target=f"{d}.K")
b.net("VIN", f"{j}.1", f"{d}.A"); b.net("+5V", f"{d}.K", f"{c}.1"); b.net("GND", f"{j}.2", f"{c}.2")
b = new("T05", "jst2_pmos_reverse_polarity", "power_input", "Chống ngược cực bằng P-MOS AO3401")
j = b.add("JST_PH_2", "PWR", role="anchor", edge="W"); q = b.add("AO3401A", "AO3401A"); r = b.add("R_0603", "10k", role="satellite", target=f"{q}.G"); c = b.add("C_0805", "10u", role="bulk", target=f"{q}.S")
b.net("VIN", f"{j}.1", f"{q}.D"); b.net("+5V", f"{q}.S", f"{c}.1"); b.net("PMOS_G", f"{q}.G", f"{r}.1"); b.net("GND", f"{j}.2", f"{r}.2", f"{c}.2")
b = new("T06", "usbc_jst_diode_oring", "power_input", "OR nguồn USB-C và JST2 bằng 2 Schottky")
usbc_sink(b, vbus="VBUS"); j = b.add("JST_PH_2", "EXT", role="anchor", edge="W")
d1 = b.add("SS14", "SS14"); d2 = b.add("SS14", "SS14"); c = b.add("C_0805", "22u", role="bulk", target=f"{d1}.K")
b.net("VBUS", f"{d1}.A"); b.net("VEXT", f"{j}.1", f"{d2}.A"); b.net("+5V", f"{d1}.K", f"{d2}.K", f"{c}.1"); b.net("GND", f"{j}.2", f"{c}.2")
b = new("T07", "ferrite_pi_filter", "power_input", "Lọc pi C-FB-C từ +5V sang +5V_F, có header vào/ra")
ji = b.add("HDR_2", "IN", role="anchor", edge="W"); jo = b.add("HDR_2", "OUT", role="anchor", edge="E")
c1 = b.add("C_0805", "10u"); f = b.add("FB_0603", "600R@100MHz"); c2 = b.add("C_0805", "10u")
b.net("+5V", f"{ji}.1", f"{c1}.1", f"{f}.1"); b.net("+5V_F", f"{f}.2", f"{c2}.1", f"{jo}.1"); b.net("GND", f"{ji}.2", f"{jo}.2", f"{c1}.2", f"{c2}.2")
b = new("T08", "header_3v3_in_decouple", "power_input", "Header 3V3 vào, bulk + decoupling gần đầu vào")
j = b.add("HDR_2", "3V3", role="anchor", edge="W"); c1 = b.add("C_0805", "10u", role="bulk", target=f"{j}.1"); c2 = b.add("C_0603", "100n")
b.net("+3V3", f"{j}.1", f"{c1}.1", f"{c2}.1"); b.net("GND", f"{j}.2", f"{c1}.2", f"{c2}.2")

b = new("T09", "ldo_ams1117", "regulation", "AMS1117 5V->3V3 với tụ vào/ra"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2"); ams1117(b)
b = new("T10", "ldo_ap2112k", "regulation", "AP2112K 5V->3V3, EN nối VIN"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2"); ap2112(b)
b = new("T11", "ldo_ap2112k_en_rc", "regulation", "AP2112K có trễ EN bằng RC"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2"); ap2112(b, en_rc=True)
b = new("T12", "ldo_ams1117_power_led", "regulation", "AMS1117 + LED báo nguồn"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2"); ams1117(b, led=True)
b = new("T13", "usbc_tvs_ams1117", "regulation", "USB-C + TVS -> AMS1117 3V3"); usbc_sink(b, vbus="+5V", tvs=True); ams1117(b)
b = new("T14", "usbc_ap2112k", "regulation", "USB-C -> AP2112K 3V3"); usbc_sink(b, vbus="+5V"); ap2112(b)
b = new("T15", "dual_ldo_rails", "regulation", "Hai rail 3V3 và 3V3_AUX tách decoupling"); usbc_sink(b, vbus="+5V", tvs=True); ams1117(b); ap2112(b, vout="+3V3_AUX")

b = new("T16", "uart_header_series_r", "protection", "Header UART + điện trở nối tiếp bảo vệ TX/RX")
j = b.add("JST_PH_3", "UART", role="anchor", edge="W"); jm = b.add("HDR_3", "MCU", role="anchor", edge="E")
r1 = b.add("R_0603", "100", role="satellite", target=f"{j}.2"); r2 = b.add("R_0603", "100", role="satellite", target=f"{j}.3")
b.net("GND", f"{j}.1", f"{jm}.1"); b.net("UART_TX_EXT", f"{j}.2", f"{r1}.1"); b.net("UART_TX", f"{r1}.2", f"{jm}.2"); b.net("UART_RX_EXT", f"{j}.3", f"{r2}.1"); b.net("UART_RX", f"{r2}.2", f"{jm}.3")
b = new("T17", "header_signal_tvs", "protection", "TVS trên 2 đường tín hiệu ngoài + R nối tiếp")
j = b.add("JST_PH_3", "IO", role="anchor", edge="W"); jm = b.add("HDR_3", "MCU", role="anchor", edge="E"); b.net("GND", f"{j}.1", f"{jm}.1")
for k in (2, 3):
    d = b.add("TVS_0402", "TVS", role="satellite", target=f"{j}.{k}"); r = b.add("R_0603", "220")
    b.net(f"IO{k}_EXT", f"{j}.{k}", f"{d}.K", f"{r}.1"); b.net(f"IO{k}", f"{r}.2", f"{jm}.{k}"); b.net("GND", f"{d}.A")

b = new("T18", "stm8_min", "mcu_core", "STM8S003 tối thiểu: VCAP, VDD, NRST, SWIM"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2"); stm8(b)
b = new("T19", "stm8_led", "mcu_core", "STM8 tối thiểu + 1 LED"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2"); u = stm8(b); led_out(b, f"{u}.PD4", "LED1")
b = new("T20", "stm8_button", "mcu_core", "STM8 + nút nhấn có pull-up và RC chống dội"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2"); u = stm8(b); button(b, f"{u}.PC3", v="+5V")
b = new("T21", "esp32s3_min", "mcu_core", "ESP32-S3 module tối thiểu: decoupling, EN RC, BOOT"); j = b.add("HDR_2", "3V3", role="anchor", edge="W"); b.net("+3V3", f"{j}.1"); b.net("GND", f"{j}.2"); esp32(b)
b = new("T22", "esp32s3_native_usb", "mcu_core", "ESP32-S3 USB native: USB-C + ESD + AMS1117")
usbc_sink(b, vbus="+5V", tvs=True, esd=True, data=True); ams1117(b); u = esp32(b); b.net("USB_DN", f"{u}.IO19"); b.net("USB_DP", f"{u}.IO20")
b = new("T23", "esp32s3_uart_header", "mcu_core", "ESP32-S3 + header UART0 lập trình"); j = b.add("HDR_4", "PROG", role="anchor", edge="W")
u = esp32(b); b.net("+3V3", f"{j}.1"); b.net("GND", f"{j}.2"); b.net("UART0_TX", f"{u}.TXD0", f"{j}.3"); b.net("UART0_RX", f"{u}.RXD0", f"{j}.4")

b = new("T24", "ch340c_usb_uart", "usb_uart", "USB-C -> CH340C -> header TX/RX")
usbc_sink(b, vbus="+5V", data=True); u = ch340c(b); j = b.add("JST_PH_3", "UART", role="anchor", edge="S")
b.net("GND", f"{j}.1"); b.net("UART_TX", f"{u}.TXD", f"{j}.2"); b.net("UART_RX", f"{u}.RXD", f"{j}.3")
b = new("T25", "ch340c_esd", "usb_uart", "CH340C + ESD array + TVS")
usbc_sink(b, vbus="+5V", tvs=True, esd=True, data=True); u = ch340c(b); j = b.add("JST_PH_3", "UART", role="anchor", edge="S")
b.net("GND", f"{j}.1"); b.net("UART_TX", f"{u}.TXD", f"{j}.2"); b.net("UART_RX", f"{u}.RXD", f"{j}.3")
b = new("T26", "ch340c_stm8", "usb_uart", "CH340C nối chéo UART với STM8, 1k chống tranh chấp với header ngoài")
usbc_sink(b, vbus="+5V", tvs=True, data=True); c = ch340c(b); u = stm8(b)
r1 = b.add("R_0603", "1k", role="satellite", target=f"{c}.TXD"); r2 = b.add("R_0603", "1k", role="satellite", target=f"{u}.PD5_TX")
b.net("CH_TX", f"{c}.TXD", f"{r1}.1"); b.net("UART_RX", f"{r1}.2", f"{u}.PD6_RX"); b.net("UART_TX", f"{u}.PD5_TX", f"{r2}.1"); b.net("CH_RX", f"{r2}.2", f"{c}.RXD")
b = new("T27", "ch340c_esp32_autoprog", "usb_uart", "CH340C + 2 NPN DTR/RTS tự nạp ESP32-S3")
usbc_sink(b, vbus="+5V", tvs=True, data=True); c = ch340c(b, vcc="+3V3"); ams1117(b); u = esp32(b, boot=False)
b.net("UART0_RX", f"{c}.TXD", f"{u}.RXD0"); b.net("UART0_TX", f"{c}.RXD", f"{u}.TXD0")
q1 = b.add("MMBT3904", "MMBT3904"); q2 = b.add("MMBT3904", "MMBT3904"); rb1 = b.add("R_0603", "10k", role="satellite", target=f"{q1}.B"); rb2 = b.add("R_0603", "10k", role="satellite", target=f"{q2}.B")
b.net("DTR", f"{c}.DTR#", f"{rb1}.1", f"{q2}.E"); b.net("RTS", f"{c}.RTS#", f"{rb2}.1", f"{q1}.E")
b.net("Q1_B", f"{rb1}.2", f"{q1}.B"); b.net("Q2_B", f"{rb2}.2", f"{q2}.B"); b.net("EN", f"{q1}.C"); b.net("IO0", f"{q2}.C", f"{u}.IO0")
b = new("T28", "ch340c_3v3_supply", "usb_uart", "CH340C chạy 3V3 (V3 nối VCC) sau LDO")
usbc_sink(b, vbus="+5V", data=True); ap2112(b); u = b.add("CH340C", "CH340C"); c = b.add("C_0603", "100n", role="satellite", target=f"{u}.VCC")
b.net("+3V3", f"{u}.VCC", f"{u}.V3", f"{c}.1"); b.net("GND", f"{u}.GND", f"{c}.2"); b.net("USB_DP", f"{u}.UD+"); b.net("USB_DN", f"{u}.UD-")
j = b.add("JST_PH_3", "UART", role="anchor", edge="S"); b.net("GND", f"{j}.1"); b.net("UART_TX", f"{u}.TXD", f"{j}.2"); b.net("UART_RX", f"{u}.RXD", f"{j}.3")

def mos_board(tid, name, n, flyback=False, intent=""):
    b = new(tid, name, "driver", intent); jp = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{jp}.1"); b.net("GND", f"{jp}.2")
    u = stm8(b); pins = ["PD4", "PD3", "PA3", "PC3"][:n]
    jl = b.add(f"JST_PH_{n + 1}", "LOAD", role="anchor", edge="S"); b.net("+5V", f"{jl}.1")
    for i, p in enumerate(pins, 1):
        nmos_ch(b, f"{u}.{p}", f"LOAD{i}", flyback=flyback, idx=str(i)); b.net(f"LOAD{i}", f"{jl}.{i + 1}")
    return b
b = new("T29", "nmos_lowside_1ch", "driver", "1 kênh AO3400 low-side: R gate nối tiếp + pulldown, tải JST2")
jp = b.add("HDR_3", "IN", role="anchor", edge="W"); b.net("+5V", f"{jp}.1"); b.net("GND", f"{jp}.3")
nmos_ch(b, f"{jp}.2", "LOAD1", idx="1"); jl = b.add("JST_PH_2", "LOAD", role="anchor", edge="E"); b.net("+5V", f"{jl}.1"); b.net("LOAD1", f"{jl}.2")
mos_board("T30", "stm8_nmos_2ch", 2, intent="STM8 + 2 kênh MOSFET")
mos_board("T31", "stm8_nmos_rgb3", 3, intent="STM8 + 3 kênh RGB (topology singleRgbCtrl rút gọn)")
mos_board("T32", "stm8_nmos_4ch", 4, intent="STM8 + 4 kênh MOSFET lặp")
mos_board("T33", "stm8_nmos_2ch_flyback", 2, flyback=True, intent="2 kênh tải cảm (motor/solenoid) có diode dập")
b = new("T34", "npn_buzzer", "driver", "NPN MMBT3904 lái buzzer + diode dập")
jp = b.add("HDR_3", "IN", role="anchor", edge="W"); q = b.add("MMBT3904", "MMBT3904"); r = b.add("R_0603", "1k", role="satellite", target=f"{q}.B")
z = b.add("BUZZER", "Buzzer", role="anchor", edge="E"); d = b.add("SS14", "SS14", role="satellite", target=f"{q}.C")
b.net("+5V", f"{jp}.1", f"{z}.+", f"{d}.K"); b.net("GND", f"{jp}.3", f"{q}.E"); b.net("BUZ_CTRL", f"{jp}.2", f"{r}.1"); b.net("BUZ_B", f"{r}.2", f"{q}.B"); b.net("BUZ_N", f"{z}.-", f"{q}.C", f"{d}.A")
b = new("T35", "stm8_led_x4", "driver", "STM8 + 4 LED báo trạng thái lặp lại"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2")
u = stm8(b); [led_out(b, f"{u}.{p}", f"LED{i}") for i, p in enumerate(("PC4", "PC5", "PC6", "PC7"), 1)]
b = new("T36", "pmos_highside_switch", "driver", "Công tắc high-side AO3401 lái bằng NPN")
jp = b.add("HDR_3", "IN", role="anchor", edge="W"); q = b.add("AO3401A", "AO3401A"); n_ = b.add("MMBT3904", "MMBT3904")
rg = b.add("R_0603", "10k", role="satellite", target=f"{q}.G"); rb = b.add("R_0603", "1k", role="satellite", target=f"{n_}.B"); jl = b.add("JST_PH_2", "LOAD", role="anchor", edge="E")
b.net("+5V", f"{jp}.1", f"{q}.S", f"{rg}.1"); b.net("GND", f"{jp}.3", f"{n_}.E", f"{jl}.2"); b.net("HS_CTRL", f"{jp}.2", f"{rb}.1"); b.net("HS_B", f"{rb}.2", f"{n_}.B")
b.net("HS_G", f"{q}.G", f"{rg}.2", f"{n_}.C"); b.net("LOAD_HS", f"{q}.D", f"{jl}.1")
b = new("T37", "stm8_rgb_full", "driver", "Tham chiếu singleRgbCtrl: USB-C+TVS, CH340C, STM8, 3 MOSFET, J2 RGB, SWIM, UART")
usbc_sink(b, vbus="+5V", tvs=True, data=True); c = ch340c(b); u = stm8(b)
b.net("UART_TX", f"{u}.PD5_TX", f"{c}.RXD"); b.net("UART_RX", f"{u}.PD6_RX", f"{c}.TXD")
ju = b.add("HDR_3", "UART_DEBUG", role="anchor", edge="W"); b.net("GND", f"{ju}.1"); b.net("UART_TX", f"{ju}.2"); b.net("UART_RX", f"{ju}.3")
jl = b.add("JST_PH_4", "RGB", role="anchor", edge="S"); b.net("+5V", f"{jl}.1")
for i, (p, col) in enumerate((("PA3", "R"), ("PD3", "G"), ("PD4", "B")), 1):
    nmos_ch(b, f"{u}.{p}", f"LED_{col}", idx=col); b.net(f"LED_{col}", f"{jl}.{i + 1}")

b = new("T38", "rs485_sp3485", "interface", "SP3485 + termination 120R + bias 680R"); jp = b.add("HDR_5", "MCU", role="anchor", edge="E")
u = sp3485(b); b.net("+3V3", f"{jp}.1"); b.net("GND", f"{jp}.5"); b.net("RS485_TX", f"{jp}.2", f"{u}.DI"); b.net("RS485_RX", f"{jp}.3", f"{u}.RO"); b.net("RS485_DE", f"{jp}.4")
b = new("T39", "rs485_tvs", "interface", "SP3485 + TVS trên A/B"); jp = b.add("HDR_5", "MCU", role="anchor", edge="E")
u = sp3485(b, tvs=True); b.net("+3V3", f"{jp}.1"); b.net("GND", f"{jp}.5"); b.net("RS485_TX", f"{jp}.2", f"{u}.DI"); b.net("RS485_RX", f"{jp}.3", f"{u}.RO"); b.net("RS485_DE", f"{jp}.4")
b = new("T40", "esp32_rs485", "interface", "ESP32-S3 + SP3485 điều khiển DE/RE")
j = b.add("HDR_2", "3V3", role="anchor", edge="N"); b.net("+3V3", f"{j}.1"); b.net("GND", f"{j}.2"); u = esp32(b); r = sp3485(b, tvs=True)
b.net("RS485_TX", f"{u}.IO17", f"{r}.DI"); b.net("RS485_RX", f"{u}.IO18", f"{r}.RO"); b.net("RS485_DE", f"{u}.IO8")
b = new("T41", "i2c_header_pullups", "interface", "Header I2C 4 chân + pull-up 4.7k + decoupling")
jm = b.add("HDR_4", "MCU", role="anchor", edge="W"); b.net("+3V3", f"{jm}.1"); b.net("GND", f"{jm}.2"); i2c_header(b, f"{jm}.3", f"{jm}.4")
c = b.add("C_0603", "100n"); b.net("+3V3", f"{c}.1"); b.net("GND", f"{c}.2")
b = new("T42", "esp32_i2c_two_ports", "interface", "ESP32-S3 + 2 cổng I2C song song (lặp)")
j = b.add("HDR_2", "3V3", role="anchor", edge="W"); b.net("+3V3", f"{j}.1"); b.net("GND", f"{j}.2"); u = esp32(b)
i2c_header(b, f"{u}.IO1", f"{u}.IO2", edge="E"); j2 = b.add("JST_PH_4", "I2C_B", role="anchor", edge="E")
b.net("+3V3", f"{j2}.1"); b.net("GND", f"{j2}.2"); b.net("I2C_SDA", f"{j2}.3"); b.net("I2C_SCL", f"{j2}.4")
b = new("T43", "microsd_spi", "interface", "microSD SPI + pull-up + decoupling, header MCU"); jm = b.add("HDR_6", "SPI", role="anchor", edge="N")
microsd(b, with_cd=False); b.net("+3V3", f"{jm}.1"); b.net("GND", f"{jm}.2"); b.net("SD_CLK", f"{jm}.3"); b.net("SD_CMD", f"{jm}.4"); b.net("SD_D0", f"{jm}.5"); b.net("SD_CS", f"{jm}.6")
b = new("T44", "esp32_microsd", "interface", "ESP32-S3 + microSD SPI"); j = b.add("HDR_2", "3V3", role="anchor", edge="W"); b.net("+3V3", f"{j}.1"); b.net("GND", f"{j}.2")
u = esp32(b); microsd(b)
for s, p in (("SD_CLK", "IO12"), ("SD_CMD", "IO11"), ("SD_D0", "IO13"), ("SD_CS", "IO10"), ("SD_CD", "IO9")): b.net(s, f"{u}.{p}")
b = new("T45", "spi_header_series_r", "interface", "Header SPI 6 chân, 33R nối tiếp SCK/MOSI gần nguồn phát")
ji = b.add("HDR_6", "MCU", role="anchor", edge="W"); jo = b.add("HDR_6", "DEV", role="anchor", edge="E")
b.net("+3V3", f"{ji}.1", f"{jo}.1"); b.net("GND", f"{ji}.2", f"{jo}.2"); b.net("SPI_MISO", f"{ji}.5", f"{jo}.5"); b.net("SPI_CS", f"{ji}.6", f"{jo}.6")
for k, s in ((3, "SPI_SCK"), (4, "SPI_MOSI")):
    r = b.add("R_0603", "33", role="satellite", target=f"{ji}.{k}"); b.net(f"{s}_SRC", f"{ji}.{k}", f"{r}.1"); b.net(s, f"{r}.2", f"{jo}.{k}")

b = new("T46", "stm8_buttons_x4", "input", "STM8 + 4 nút nhấn RC lặp lại"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2")
u = stm8(b); [button(b, f"{u}.{p}", v="+5V", name=f"BTN{i}") for i, p in enumerate(("PC3", "PC4", "PC5", "PC6"), 1)]
b = new("T47", "opto_input_pc817", "input", "Ngõ vào cách ly PC817 -> pull-up về MCU")
ji = b.add("JST_PH_2", "IN", role="anchor", edge="W"); jm = b.add("HDR_3", "MCU", role="anchor", edge="E"); o = b.add("PC817", "PC817")
r1 = b.add("R_0603", "2.2k", role="satellite", target=f"{o}.A"); r2 = b.add("R_0603", "10k", role="satellite", target=f"{o}.C")
b.net("IN_P", f"{ji}.1", f"{r1}.1"); b.net("OPTO_A", f"{r1}.2", f"{o}.A"); b.net("IN_N", f"{ji}.2", f"{o}.K")
b.net("+3V3", f"{jm}.1", f"{r2}.1"); b.net("OPTO_OUT", f"{o}.C", f"{r2}.2", f"{jm}.2"); b.net("GND", f"{o}.E", f"{jm}.3")
b = new("T48", "stm8_ntc_adc", "input", "STM8 đọc NTC qua cầu phân áp + tụ lọc ADC"); j = b.add("HDR_2", "5V", role="anchor", edge="W"); b.net("+5V", f"{j}.1"); b.net("GND", f"{j}.2")
u = stm8(b); n_ = b.add("NTC_0603", "10k B3950"); r = b.add("R_0603", "10k"); c = b.add("C_0603", "100n", role="satellite", target=f"{u}.PD2")
b.net("+5V", f"{r}.1"); b.net("NTC_ADC", f"{r}.2", f"{n_}.1", f"{c}.1", f"{u}.PD2"); b.net("GND", f"{n_}.2", f"{c}.2")
b = new("T49", "vin_divider_adc", "input", "Cầu chia đo điện áp nguồn vào ADC ESP32 + tụ lọc")
j = b.add("HDR_2", "3V3", role="anchor", edge="W"); jv = b.add("JST_PH_2", "VIN", role="anchor", edge="N"); b.net("+3V3", f"{j}.1"); b.net("GND", f"{j}.2", f"{jv}.2"); u = esp32(b, boot=False)
r1 = b.add("R_0603", "100k"); r2 = b.add("R_0603", "33k"); c = b.add("C_0603", "100n", role="satellite", target=f"{u}.IO4")
b.net("VIN", f"{jv}.1", f"{r1}.1"); b.net("VIN_ADC", f"{r1}.2", f"{r2}.1", f"{c}.1", f"{u}.IO4"); b.net("GND", f"{r2}.2", f"{c}.2")
b = new("T50", "esp32_rs485_sd_logger", "system", "Mini logger: USB-C nguồn, AMS1117, ESP32-S3, RS485, microSD, LED, nút")
usbc_sink(b, vbus="+5V", tvs=True); ams1117(b); u = esp32(b); r = sp3485(b, tvs=True); microsd(b)
b.net("RS485_TX", f"{u}.IO17", f"{r}.DI"); b.net("RS485_RX", f"{u}.IO18", f"{r}.RO"); b.net("RS485_DE", f"{u}.IO8")
for s, p in (("SD_CLK", "IO12"), ("SD_CMD", "IO11"), ("SD_D0", "IO13"), ("SD_CS", "IO10"), ("SD_CD", "IO9")): b.net(s, f"{u}.{p}")
led_out(b, f"{u}.IO38", "LED_STAT")

# ---------------------------------------------------------------- T51-T59 (bổ sung 16/12/2026)
# Khối nguồn dùng lại được. Giá trị linh kiện lấy theo bảng "recommended component values" / ứng dụng mẫu của datasheet.
def s1335(b, vin="VBAT", vout="+3V3", hf=False):
    """ABLIC S-1335J33 (LDO 150 mA, SOT-23-5) như trong OTUMU của chủ repo: ON/OFF và SST kéo lên VIN qua 10k
    (luôn bật, khởi động mềm 0.1 ms), CIN = CL = 4.7 uF (datasheet: CIN = CL >= 1 uF)."""
    u = b.add("S-1335J33", "S-1335J33-M5T1U3")
    ci = b.add("C_0603", "4.7u", role="satellite", target=f"{u}.VIN")
    co = b.add("C_0603", "4.7u", role="satellite", target=f"{u}.VOUT")
    ron = b.add("R_0603", "10k", role="satellite", target=f"{u}.ON_OFF")
    rss = b.add("R_0603", "10k", role="satellite", target=f"{u}.SST")
    b.net(vin, f"{u}.VIN", f"{ci}.1", f"{ron}.1", f"{rss}.1"); b.net(vout, f"{u}.VOUT", f"{co}.1")
    b.net("GND", f"{u}.VSS", f"{ci}.2", f"{co}.2")
    b.net("EN_LDO", f"{u}.ON_OFF", f"{ron}.2"); b.net("LDO_SST", f"{u}.SST", f"{rss}.2")
    if hf:
        ch = b.add("C_0603", "100n", role="satellite", target=f"{u}.VIN"); b.net(vin, f"{ch}.1"); b.net("GND", f"{ch}.2")
    return u

def ap63205(b, vin="+12V", vout="+5V"):
    """Diodes AP63205 12V -> 5V 2A theo mạch mẫu của datasheet: C1 10 uF, C2 2x22 uF, C3 100 nF (BST), L 4.7 uH; EN nối VIN."""
    u = b.add("AP63205", "AP63205WU-7")
    ci = b.add("C_1206", "10u 50V", role="satellite", target=f"{u}.VIN"); cb = b.add("C_0603", "100n", role="satellite", target=f"{u}.BST")
    l1 = b.add("L_5040", "4.7uH Isat>=3A", role="satellite", target=f"{u}.SW"); co1 = b.add("C_1206", "22u 10V"); co2 = b.add("C_1206", "22u 10V")
    b.net(vin, f"{u}.VIN", f"{u}.EN", f"{ci}.1"); b.net("GND", f"{u}.GND", f"{ci}.2", f"{co1}.2", f"{co2}.2")
    b.net("SW", f"{u}.SW", f"{l1}.1", f"{cb}.2"); b.net("BST", f"{u}.BST", f"{cb}.1"); b.net(vout, f"{l1}.2", f"{co1}.1", f"{co2}.1", f"{u}.FB")
    return u

def tps563200(b, vin="+12V", vout="+5V"):
    """TI TPS563200 12V -> 5V 3A: R2 54.9k / R3 10k, L 3.3 uH, COUT 2x22 uF (20-68 uF), CBST 0.1 uF, CIN > 10 uF (SLVSCB0E);
    EN kéo lên VIN 10k và tụ 0.1 uF sát chân như EVM TPS563200EVM-652 (SLVUAA3A)."""
    u = b.add("TPS563200", "TPS563200DDCR")
    c1 = b.add("C_1206", "10u 25V", role="satellite", target=f"{u}.VIN"); c2 = b.add("C_1206", "10u 25V", role="satellite", target=f"{u}.VIN")
    chf = b.add("C_0603", "100n", role="satellite", target=f"{u}.VIN"); cb = b.add("C_0603", "100n", role="satellite", target=f"{u}.VBST")
    l1 = b.add("L_XAL4030", "3.3uH Isat>=4A", role="satellite", target=f"{u}.SW")
    co1 = b.add("C_1206", "22u 10V"); co2 = b.add("C_1206", "22u 10V")
    rt = b.add("R_0603", "54.9k", role="satellite", target=f"{u}.VFB"); rb = b.add("R_0603", "10k", role="satellite", target=f"{u}.VFB")
    ren = b.add("R_0603", "10k", role="satellite", target=f"{u}.EN")
    b.net(vin, f"{u}.VIN", f"{c1}.1", f"{c2}.1", f"{chf}.1", f"{ren}.1")
    b.net("GND", f"{u}.GND", f"{c1}.2", f"{c2}.2", f"{chf}.2", f"{co1}.2", f"{co2}.2", f"{rb}.2")
    b.net("SW", f"{u}.SW", f"{l1}.1", f"{cb}.2"); b.net("BST", f"{u}.VBST", f"{cb}.1")
    b.net(vout, f"{l1}.2", f"{co1}.1", f"{co2}.1", f"{rt}.1"); b.net("FB", f"{u}.VFB", f"{rt}.2", f"{rb}.1"); b.net("EN_BUCK", f"{u}.EN", f"{ren}.2")
    return u

b = new("T51", "ldo_s1335_sot23_5", "regulation", "LDO S-1335J33 (SOT-23-5, LDO chủ repo hay dùng) từ pin Li-ion ra 3V3: ON/OFF, SST kéo lên VIN")
j = b.add("JST_PH_2", "BAT", role="anchor", edge="W"); b.net("VBAT", f"{j}.1"); b.net("GND", f"{j}.2"); s1335(b, hf=True)
jo = b.add("HDR_2", "3V3", role="anchor", edge="E"); b.net("+3V3", f"{jo}.1"); b.net("GND", f"{jo}.2")

b = new("T52", "charger_mcp73831_sot23_5", "power_input", "Sạc Li-ion MCP73831 (SOT-23-5, pinout khác S-1335) từ USB-C, PROG 2k = 500 mA, LED STAT sáng khi sạc đầy")
j = usbc_sink(b, vbus="VBUS"); u = b.add("MCP73831", "MCP73831T-2ACI/OT")
ci = b.add("C_0805", "4.7u", role="satellite", target=f"{u}.VDD"); cb = b.add("C_0805", "4.7u", role="satellite", target=f"{u}.VBAT")
rp = b.add("R_0603", "2k", role="satellite", target=f"{u}.PROG"); rl = b.add("R_0603", "1k"); d = b.add("LED_0603", "red")
jb = b.add("JST_PH_2", "BAT", role="anchor", edge="S")
# STAT: thấp khi đang sạc, cao khi sạc xong, Hi-Z khi tắt (MCP73831-2): LED + điện trở từ STAT xuống GND sáng khi sạc đầy
b.net("VBUS", f"{u}.VDD", f"{ci}.1"); b.net("GND", f"{u}.VSS", f"{ci}.2", f"{cb}.2", f"{rp}.2", f"{jb}.2", f"{d}.K")
b.net("VBAT", f"{u}.VBAT", f"{cb}.1", f"{jb}.1"); b.net("PROG", f"{u}.PROG", f"{rp}.1"); b.net("CHG_STAT", f"{u}.STAT", f"{rl}.1"); b.net("CHG_LED", f"{rl}.2", f"{d}.A")

b = new("T53", "buck_tps563200_sync", "smps", "Buck đồng bộ TPS563200 12V -> 5V 3A: vòng nóng CIN-VIN-GND, nút SW, tụ boot, phân áp FB Kelvin")
j = b.add("JST_XH_2", "12V IN", role="anchor", edge="W"); b.net("+12V", f"{j}.1"); b.net("GND", f"{j}.2"); tps563200(b)
jo = b.add("JST_XH_2", "5V OUT", role="anchor", edge="E"); b.net("+5V", f"{jo}.1"); b.net("GND", f"{jo}.2")

b = new("T54", "boost_mt3608", "smps", "Boost MT3608 pin Li-ion -> 5V 1A: vòng nóng ở phía ra SW-diode-COUT-GND, diode SOD-123F")
j = b.add("JST_PH_2", "BAT", role="anchor", edge="W"); u = b.add("MT3608", "MT3608")
ci = b.add("C_1206", "22u 10V", role="satellite", target=f"{u}.IN"); l1 = b.add("L_5040", "4.7uH Isat>=3A", role="satellite", target=f"{u}.SW")
d = b.add("PMEG3020EH", "PMEG3020EH", role="satellite", target=f"{u}.SW"); co1 = b.add("C_1206", "22u 10V"); co2 = b.add("C_1206", "22u 10V")
rt = b.add("R_0603", "73.2k", role="satellite", target=f"{u}.FB"); rb = b.add("R_0603", "10k", role="satellite", target=f"{u}.FB")
jo = b.add("JST_PH_2", "5V OUT", role="anchor", edge="E")
b.net("VBAT", f"{j}.1", f"{ci}.1", f"{l1}.1", f"{u}.IN", f"{u}.EN"); b.net("GND", f"{j}.2", f"{u}.GND", f"{ci}.2", f"{co1}.2", f"{co2}.2", f"{rb}.2", f"{jo}.2")
b.net("SW", f"{u}.SW", f"{l1}.2", f"{d}.A"); b.net("+5V", f"{d}.K", f"{co1}.1", f"{co2}.1", f"{rt}.1", f"{jo}.1"); b.net("FB", f"{u}.FB", f"{rt}.2", f"{rb}.1")

b = new("T55", "buck_lmr14010a_async", "smps", "Buck không đồng bộ LMR14010A 12V -> 5V 1A + Schottky SOD-123: diode nằm trong vòng nóng CIN-VIN-SW-D-GND")
j = b.add("JST_XH_2", "12V IN", role="anchor", edge="N"); u = b.add("LMR14010A", "LMR14010ADDCR")
ci = b.add("C_1206", "10u 25V", role="satellite", target=f"{u}.VIN"); chf = b.add("C_0603", "100n", role="satellite", target=f"{u}.VIN")
cb = b.add("C_0603", "100n", role="satellite", target=f"{u}.CB"); l1 = b.add("L_5040", "22uH Isat>=1.5A", role="satellite", target=f"{u}.SW")
d = b.add("B5819W", "B5819W", role="satellite", target=f"{u}.SW"); co = b.add("C_1206", "22u 10V")
rt = b.add("R_0603", "54.9k", role="satellite", target=f"{u}.FB"); rb = b.add("R_0603", "10k", role="satellite", target=f"{u}.FB")
jo = b.add("JST_PH_2", "5V OUT", role="anchor", edge="E")
b.net("+12V", f"{j}.1", f"{u}.VIN", f"{ci}.1", f"{chf}.1"); b.net("GND", f"{j}.2", f"{u}.GND", f"{ci}.2", f"{chf}.2", f"{d}.A", f"{co}.2", f"{rb}.2", f"{jo}.2")
b.net("SW", f"{u}.SW", f"{l1}.1", f"{d}.K", f"{cb}.2"); b.net("BST", f"{u}.CB", f"{cb}.1")
b.net("+5V", f"{l1}.2", f"{co}.1", f"{rt}.1", f"{jo}.1"); b.net("FB", f"{u}.FB", f"{rt}.2", f"{rb}.1")

b = new("T56", "buck_tlv62569_sot23_5", "smps", "Buck TLV62569 (SOT-23-5, cùng vỏ với LDO T51) 5V -> 3V3 2A: L 2.2uH, tụ feed-forward 6.8 pF")
j = b.add("JST_PH_2", "5V IN", role="anchor", edge="W"); u = b.add("TLV62569DBV", "TLV62569DBVR")
ci = b.add("C_0805", "4.7u", role="satellite", target=f"{u}.VIN"); l1 = b.add("L_4030", "2.2uH Isat>=2.5A", role="satellite", target=f"{u}.SW")
co = b.add("C_0805", "22u"); rt = b.add("R_0603", "453k", role="satellite", target=f"{u}.FB"); rb = b.add("R_0603", "100k", role="satellite", target=f"{u}.FB")
cff = b.add("C_0603", "6.8p", role="satellite", target=f"{u}.FB"); jo = b.add("JST_XH_2", "3V3 OUT", role="anchor", edge="E")
b.net("+5V", f"{j}.1", f"{u}.VIN", f"{u}.EN", f"{ci}.1"); b.net("GND", f"{j}.2", f"{u}.GND", f"{ci}.2", f"{co}.2", f"{rb}.2", f"{jo}.2")
b.net("SW", f"{u}.SW", f"{l1}.1"); b.net("+3V3", f"{l1}.2", f"{co}.1", f"{rt}.1", f"{cff}.1", f"{jo}.1"); b.net("FB", f"{u}.FB", f"{rt}.2", f"{rb}.1", f"{cff}.2")

b = new("T57", "power_tree_buck_ldo", "system", "Cây nguồn 12V -> AP63205 5V -> S-1335 3V3: chia vùng ồn (SMPS) / vùng yên (LDO), thứ tự dòng chảy")
j = b.add("JST_XH_2", "12V IN", role="anchor", edge="W"); b.net("+12V", f"{j}.1"); b.net("GND", f"{j}.2"); ap63205(b)
j5 = b.add("HDR_2", "5V OUT", role="anchor", edge="N"); b.net("+5V", f"{j5}.1"); b.net("GND", f"{j5}.2"); s1335(b, vin="+5V")
j3 = b.add("HDR_2", "3V3 OUT", role="anchor", edge="E"); b.net("+3V3", f"{j3}.1"); b.net("GND", f"{j3}.2")

b = new("T58", "sensor_node_lis2dh12_sht40", "interface", "Nút cảm biến I2C: LIS2DH12 (LGA-12 bước 0.5) + SHT40 (DFN-4), tụ 0402, cổng JST 6 chân; thoát chân LGA không đi giữa pad, nhóm chân bị kẹp nối bằng via")
# J1: 1 +3V3, 2 GND, 3 INT2, 4 INT1, 5 SCL, 6 SDA (thứ tự chọn để không đường nào cắt nhau trên lớp trên).
# LIS2DH12: CS lên VDD_IO = chế độ I2C; SA0 lên VDD_IO = địa chỉ 0x19 (CS và SA0 kề nhau, chung một nhánh +3V3). SHT40-AD1F: 0x44.
# Điện trở kéo lên I2C đặt ở board chủ (khối kéo lên như T41), không đặt ở nút cảm biến.
j = b.add("JST_PH_6", "SENSOR", role="anchor", edge="W"); u1 = b.add("LIS2DH12", "LIS2DH12TR")
c1 = b.add("C_0402", "100n", role="satellite", target=f"{u1}.VDD_IO"); c2 = b.add("C_0402", "100n", role="satellite", target=f"{u1}.VDD")
c3 = b.add("C_0603", "10u", role="satellite", target=f"{u1}.VDD"); u2 = b.add("SHT40", "SHT40-AD1F")
c4 = b.add("C_0402", "100n", role="satellite", target=f"{u2}.VDD")
b.net("+3V3", f"{j}.1", f"{u1}.VDD", f"{u1}.VDD_IO", f"{u1}.CS", f"{u1}.SDO_SA0", f"{c1}.1", f"{c2}.1", f"{c3}.1", f"{u2}.VDD", f"{c4}.1")
b.net("GND", f"{j}.2", f"{u1}.GND", f"{u1}.RES", f"{c1}.2", f"{c2}.2", f"{c3}.2", f"{u2}.VSS", f"{c4}.2")
b.net("ACC_INT2", f"{j}.3", f"{u1}.INT2"); b.net("ACC_INT1", f"{j}.4", f"{u1}.INT1")
b.net("I2C_SCL", f"{j}.5", f"{u1}.SCL", f"{u2}.SCL"); b.net("I2C_SDA", f"{j}.6", f"{u1}.SDA", f"{u2}.SDA")

b = new("T59", "bms_s82n1b_ssm6n58nu", "power_input", "Bảo vệ pin 1 cell S-82N1B (SNT-6A) + 2 MOSFET SSM6N58NU (UDFN6): BAT- và P- là hai net, không gộp vào một mặt GND")
jb = b.add("JST_PH_2", "BAT", role="anchor", edge="W"); u = b.add("S-82N1BAA", "S-82N1BAA-I6T1U7"); q = b.add("SSM6N58NU", "SSM6N58NU")
rv = b.add("R_0603", "330", role="satellite", target=f"{u}.VDD"); cv = b.add("C_0603", "100n", role="satellite", target=f"{u}.VDD")
rm = b.add("R_0603", "470", role="satellite", target=f"{u}.VM"); rps = b.add("R_0603", "1k", role="satellite", target=f"{u}.PS")
jp = b.add("JST_PH_3", "PACK", role="anchor", edge="E")
b.net("VBAT", f"{jb}.1", f"{rv}.1", f"{jp}.1"); b.net("PROT_VDD", f"{rv}.2", f"{cv}.1", f"{u}.VDD"); b.net("BAT_NEG", f"{jb}.2", f"{cv}.2", f"{u}.VSS", f"{q}.S1")
b.net("PROT_DO", f"{u}.DO", f"{q}.G1"); b.net("PROT_CO", f"{u}.CO", f"{q}.G2"); b.net("PROT_DRAIN", f"{q}.D1", f"{q}.D2")
b.net("GND", f"{q}.S2", f"{rm}.2", f"{jp}.3"); b.net("PROT_VM", f"{u}.VM", f"{rm}.1"); b.net("PS_CTRL", f"{jp}.2", f"{rps}.1"); b.net("PROT_PS", f"{rps}.2", f"{u}.PS")

TOPOS = [b.done() for b in T]

# ---------------------------------------------------------------- bài rút khỏi bộ đang dùng (16/12/2026)
# Tiêu chí (một cho mọi bài): trong một họ topology lồng nhau, giữ bài gốc nhỏ nhất và những bài mà phần thêm mang một bài học
# chưa có ở bài đang dùng khác; rút bài mà phần thêm chỉ là lặp lại một khối đã có (LED, nút, kênh MOSFET, cổng I2C, TVS...).
# Số đo: Jaccard có trọng số của tập linh kiện, và tỉ lệ linh kiện của bài này nằm trong bài phủ nó. ID giữ nguyên, không tái dùng.
RETIRED = {
    "T10": (["T11", "T14", "T51"], "AP2112K + 2 tụ nằm trọn trong T11 (thêm RC trễ EN) và T14; bài LDO SOT-23-5 cơ bản nay là T51 (S-1335J33, LDO chủ repo dùng)"),
    "T12": (["T09", "T35"], "T09 thêm 1 LED báo nguồn; cặp R + LED đã có ở T35 và T50"),
    "T19": (["T18", "T35"], "T18 thêm 1 LED; T35 có 4 kênh LED cùng khối"),
    "T20": (["T18", "T46"], "T18 thêm 1 nút có RC; T46 có 4 nút cùng khối"),
    "T30": (["T32", "T33"], "2 kênh MOSFET nằm trọn trong T32 (4 kênh); T33 cùng 2 kênh có thêm diode dập"),
    "T31": (["T32", "T37"], "3 kênh: chỉ kém T32 một kênh; RGB đầy đủ ở T37"),
    "T39": (["T38", "T40"], "T38 thêm 2 TVS trên A/B; TVS cho RS485 đã có ở T40 và T50"),
    "T42": (["T21", "T41"], "T21 thêm 2 cổng I2C giống nhau, tức lặp khối của T41"),
    "T44": (["T43", "T50"], "ESP32 + microSD nằm trọn trong T50; khối microSD riêng ở T43"),
}

def _multiset(t):
    return collections.Counter(p["part"] for p in t["parts"])

for _t in TOPOS:
    if _t["id"] in RETIRED:
        _covered, _why = RETIRED[_t["id"]]
        _mine = _multiset(_t)
        _stats = {}
        for _other in _covered:
            _theirs = _multiset(next(x for x in TOPOS if x["id"] == _other))
            _keys = set(_mine) | set(_theirs)
            _stats[_other] = {"jaccard": round(sum(min(_mine[k], _theirs[k]) for k in _keys) / sum(max(_mine[k], _theirs[k]) for k in _keys), 2),
                              "contained": round(sum(min(_mine[k], _theirs[k]) for k in _mine) / sum(_mine.values()), 2)}
        _t["retired"] = {"date": "2026-12-16", "covered_by": _covered, "reason": _why, "similarity": _stats}

# ---------------------------------------------------------------- check
def check(comps, topos):
    err = []; ids = set()
    for t in topos:
        tid = t["id"]
        if tid in ids: err.append(f"{tid}: id trùng")
        ids.add(tid); refs = {}
        for p in t["parts"]:
            if p["ref"] in refs: err.append(f"{tid}: ref trùng {p['ref']}")
            if p["part"] not in comps: err.append(f"{tid}: part lạ {p['part']}")
            refs[p["ref"]] = p["part"]
        used = collections.Counter()
        for n in t["nets"]:
            if len(n["nodes"]) < 2: err.append(f"{tid}: net {n['name']} chỉ có {len(n['nodes'])} node")
            for nd in n["nodes"]:
                r, _, pin = nd.partition(".")
                if r not in refs: err.append(f"{tid}: {nd} ref không tồn tại"); continue
                if pin not in comps[refs[r]]["pins"]: err.append(f"{tid}: {nd} pin không có trong {refs[r]}")
                used[nd] += 1
        for nd, k in used.items():
            if k > 1: err.append(f"{tid}: {nd} thuộc {k} net (short)")
        for p in t["parts"]:
            if "target" in p:
                r, _, pin = p["target"].partition(".")
                if r not in refs or pin not in comps[refs[r]]["pins"]: err.append(f"{tid}: target sai {p['ref']}->{p['target']}")
            pins_used = [nd for nd in used if nd.startswith(p["ref"] + ".")]
            if not pins_used: err.append(f"{tid}: {p['ref']} không nối gì")
    active = {t["id"] for t in topos if "retired" not in t}
    for t in topos:
        for other in t.get("retired", {}).get("covered_by", []):
            if other not in active: err.append(f"{t['id']}: bài phủ {other} không phải bài đang dùng")
    return err

if __name__ == "__main__":
    errs = check(C, TOPOS)
    if errs:
        print("\n".join(errs)); sys.exit(1)
    if "--check" not in sys.argv:
        os.makedirs(os.path.join(ROOT, "dataset"), exist_ok=True)
        json.dump({"version": 1, "components": C}, open(os.path.join(ROOT, "dataset/components.json"), "w"), indent=1, ensure_ascii=False)
        json.dump({"version": 1, "topologies": TOPOS}, open(os.path.join(ROOT, "dataset/topologies.json"), "w"), indent=1, ensure_ascii=False)
    cats = collections.Counter(t["category"] for t in TOPOS if "retired" not in t)
    active = [t["id"] for t in TOPOS if "retired" not in t]
    print(f"OK {len(TOPOS)} topology ({len(active)} đang dùng, {len(TOPOS) - len(active)} đã rút), {len(C)} linh kiện; {dict(cats)}")
