"""Đợt D: STM8 + kênh MOSFET, và RS-485 có TVS."""
from common import Design, stm8_west, stm8_east_n, stm8_nrst_bcu, nmos_channel, rs485_block

CHANNELS = [("Q1", "R2", "R3", "PWM1", "GATE1", "LOAD1"), ("Q2", "R4", "R5", "PWM2", "GATE2", "LOAD2"),
            ("Q3", "R6", "R7", "PWM3", "GATE3", "LOAD3"), ("Q4", "R8", "R9", "PWM4", "GATE4", "LOAD4")]


def _stm8_mosfets(tid, count, width, height, why):
    ux, uy = 10.4, 6.1
    qy = uy + 9.0
    d = Design(tid, width, height, why)
    stm8_west(d, ux, uy, under_via=False)
    stm8_east_n(d, ux, uy, xj=ux + {2: 8.2, 3: 9.2, 4: 12.75}[count])
    stm8_nrst_bcu(d, ux, uy)
    centres = [ux - 1.55 + 3.6 * index for index in range(count)]
    taps = []
    for (q, rs, rp, pwm, gate, load), qx in zip(CHANNELS, centres):
        taps.append(nmos_channel(d, qx, qy, q, rs, rp, pwm, gate))
    d.r("PWM1", "U1.1", f"x={ux - 0.9}", "se 0.3", "R2.1",
        why="PD4 (chân 1) vào đầu trong của pad, chui dưới thân chip xuống thẳng R nối tiếp của kênh 1.")
    d.r("PWM2", "U1.20", f"x={ux + 1.3}", "sw 0.3", f"y={uy + 2.675}", "d:R4.1",
        why="PD3 (chân 20) cũng chui dưới thân chip, ra ở đầu dưới rồi chéo sang kênh 2.")
    if count >= 3:
        qx3 = centres[2]
        d.r("PWM3", "U1.10", f"x={ux - 1.9}", "se 0.3", f"y={qy - 3.8}", "se 0.3", f"x={qx3 - 0.35}", "ne 0.825", "R6.1",
            why="PA3 (chân 10) ra ở phía W của hai đường kia nhưng kênh của nó ở phía E: nó chạy ngang y=qy-3.5, CHUI DƯỚI THÂN bốn điện trở của kênh 1 và 2 (khe 0.85 mm giữa hai pad 0603) thay cho hai via.")
    if count == 4:
        d.r("PWM4", "U1.13", "s:R8.1", why="PC3 (chân 13) ở cột phải: thẳng ra E rồi chéo xuống kênh 4.")
    return d, ux, uy, qy, centres


def _loads(d, ux, uy, qy, centres, xj3, count):
    yj3 = qy + 4.2
    d.at("J3", xj3, yj3, 0, "Cạnh S; chân 1 (+5V) ở phía W, các chân tải theo đúng thứ tự kênh từ W sang E.")
    for index in range(count):
        q, load = CHANNELS[index][0], CHANNELS[index][5]
        offset = xj3 + 2.0 * (index + 1) - centres[index]          # chân connector lệch bao nhiêu so với chân D
        leave = "s 0.7" if abs(offset) < 1e-6 else ("se 0.5" if offset > 0 else "sw 0.5")
        d.r(load, f"{q}.3", leave, "w=0.8", f"d:J3.{index + 2}", w=0.6,
            why="Rời chân D với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã ra khỏi pad; chéo về hoành độ chân connector rồi thẳng xuống.")
    d.r("+5V", "J1.1", "s:J3.1", w=0.8, why="Nguồn tải đi dọc cạnh W từ header nguồn xuống chân 1 của connector tải, 0.8 mm, tách khỏi phần điều khiển.")
    d.zone()
    d.unverify("Dòng tải không có trong topology: track tải 0.8 mm chịu ~2.0 A theo IPC-2221; mỗi chân S chỉ có một via 0.3 mm (~1.5 A) cộng zone F.Cu.")


def T30():
    d, ux, uy, qy, centres = _stm8_mosfets("T30", 2, 20.5, 22.8, "467 mm2 (gợi ý 400). Lõi STM8 ở trên, hai kênh MOSFET ngay dưới chip, connector tải ở cạnh S.")
    _loads(d, ux, uy, qy, centres, ux - 2.75, 2)
    return d


def T31():
    d, ux, uy, qy, centres = _stm8_mosfets("T31", 3, 21.5, 22.8, "490 mm2 (gợi ý 900). Ba kênh cách nhau 3.6 mm; thứ tự kênh W->E trùng thứ tự chân connector tải.")
    _loads(d, ux, uy, qy, centres, ux - 1.95, 3)
    return d


def T32():
    d, ux, uy, qy, centres = _stm8_mosfets("T32", 4, 25.1, 22.8, "572 mm2 (gợi ý 900).")
    _loads(d, ux, uy, qy, centres, ux - 1.15, 4)
    return d


def T33():
    d, ux, uy, qy, centres = _stm8_mosfets("T33", 2, 20.5, 30.0, "615 mm2 (gợi ý 900). Như T30, thêm hai diode dập SMA xếp dọc giữa MOSFET và connector tải.")
    xj3, y1, y2, yj3 = ux - 2.75, qy + 3.75, qy + 7.3, qy + 11.3
    d.at("D1", xj3, y1, 0, "Diode dập kênh 1: anode nằm ngay trên đường LOAD1 (x của chân 2 connector), cathode quay về trunk +5V phía W; khe 1.18 mm tới chân D.")
    d.at("D2", xj3 + 2.0, y2, 0, "Diode dập kênh 2: lệch đúng 2.0 mm (bước JST) nên anode nằm trên LOAD2, cathode nằm trên đường +5V, và LOAD1 chui giữa hai pad của nó.")
    d.at("J3", xj3, yj3, 0, "Cạnh S; +5V, LOAD1, LOAD2 từ W sang E.")
    d.r("LOAD1", "Q1.3", "s 0.7", "w=0.8", "s:D1.2", "J3.2", w=0.6, why="D (cổ 0.6 mm bằng bề ngang pad, rồi 0.8 mm) -> pad anode D1 -> thẳng xuống connector, chui giữa hai pad của D2.")
    d.r("LOAD2", "Q2.3", "s 0.7", "w=0.8", "s:D2.2", "J3.3", w=0.6, why="D -> pad anode D2 -> connector.")
    d.r("+5V", "J1.1", "s:D1.1", w=0.8, why="Nguồn tải dọc cạnh W tới cathode D1.")
    d.r("+5V", "D1.1", f"x={xj3 - 0.5}", "se 0.5", "D2.1", "J3.1", w=0.8, why="Từ cathode D1 chui giữa hai pad của D1, qua cathode D2, xuống chân 1 connector: vòng dập của mỗi kênh nằm gọn giữa diode và connector.")
    d.zone()
    d.accept("D2 cách chân D của Q2 4.7 mm: hai diode SMA không xếp được cạnh nhau trong bước 2.0 mm của connector nên phải xếp dọc.")
    d.unverify("Dòng tải cảm không có trong topology; track tải 0.8 mm chịu ~2.0 A theo IPC-2221.")
    return d


def T39():
    ux, uy = 14.1, 6.4
    d = Design("T39", 23.0, 13.9, "320 mm2 (gợi ý 400). T38 kéo dài 1.5 mm về W cho hai TVS.")
    block = rs485_block(d, ux, uy, DA="D1", DB="D2")
    d.at("J1", ux + 7.0, uy - 4.445, 0, "Cạnh E. Thứ tự +3V3, TX, RX, DE, GND từ trên xuống; chân 2 (TX) đúng tung độ chân DI.")
    d.r("+3V3", "J1.1", "sw 1.345", f"x={block['bias_x']}", f"d:{block['bias']}", w=0.5, why="Trunk +3V3 dọc cạnh N tới R bias.")
    d.r("RS485_TX", "J1.2", "U1.4", why="Thẳng.")
    d.r("RS485_RX", "J1.3", "d:U1.1", why="Chéo trước rồi thẳng vào chân RO.")
    d.r("RS485_DE", "J1.4", f"x={ux + 1.1}", "nw 0.3", f"y={uy - 0.335}", "ne 0.3", "U1.3", why="DE đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad, thay cho một via.")
    d.r("RS485_DE", "U1.2", f"x={ux + 0.8}", why="RE# nối chữ T vào đoạn dọc của DE.")
    d.zone()
    d.accept("R_DETOUR trên RS485_DE như T38.")
    return d
