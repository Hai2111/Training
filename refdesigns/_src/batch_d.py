"""Đợt D: STM8 + kênh MOSFET, và RS-485 có TVS."""
from common import Design, stm8_west, stm8_east_n, stm8_nrst_bcu, nmos_channel, rs485_block

CHANNELS = [("Q1", "R2", "R3", "PWM1", "GATE1", "LOAD1"), ("Q2", "R4", "R5", "PWM2", "GATE2", "LOAD2"),
            ("Q3", "R6", "R7", "PWM3", "GATE3", "LOAD3"), ("Q4", "R8", "R9", "PWM4", "GATE4", "LOAD4")]


def _stm8_mosfets(tid, count, width, height, why):
    ux, uy = 10.4, 6.1
    qy = uy + 9.4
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
    d.r("PWM2", "U1.20", f"x={ux + 1.3}", "sw 0.3", f"y={uy + 2.5}", "se 2.0", "R4.1",
        why="PD3 (chân 20) cũng chui dưới thân chip, ra ở đầu dưới, chéo 2.0 mm sang cột R nối tiếp của kênh 2 (cách pad chân 11 0.23 mm) rồi 0.18 mm thẳng xuống pad theo trục pad.")
    if count >= 3:
        qx3 = centres[2]
        d.r("PWM3", "U1.10", f"x={ux - 1.9}", "se 0.3", f"y={qy - 3.8}", "se 0.3", f"x={round(qx3 - 0.55, 4)}", "ne 0.825", "R6.1",
            why="PA3 (chân 10) ra ở phía W của hai đường kia nhưng kênh của nó ở phía E: nó chạy ngang y=qy-3.5, CHUI DƯỚI THÂN các điện trở của kênh 1, 2 và R kéo xuống của kênh 3 "
                "(khe 0.85 mm giữa hai pad 0603) thay cho hai via, rồi chéo lên giữa hai điện trở của kênh 3 và 0.2 mm thẳng vào pad R nối tiếp theo trục pad.")
    if count == 4:
        d.r("PWM4", "U1.13", f"x={round(centres[3] + 0.95 - 2.5, 4)}", "se 2.5", "R8.1",
            why="PC3 (chân 13) ở cột phải: thẳng ra E, chéo 2.5 mm xuống cột R nối tiếp của kênh 4 rồi thẳng xuống pad theo trục pad.")
    return d, ux, uy, qy, centres


def _loads(d, ux, uy, qy, centres, xj3, count):
    offsets = [round(xj3 + 2.0 * (index + 1) - centres[index], 4) for index in range(count)]     # chân connector lệch bao nhiêu so với chân D
    yj3 = round(qy + 3.4 + max(abs(offset) for offset in offsets), 4)   # đủ chỗ cho đoạn chéo dài nhất cộng đoạn thẳng ở hai đầu
    d.at("J3", xj3, yj3, 0, "Cạnh S; chân 1 (+5V) ở phía W, các chân tải theo đúng thứ tự kênh từ W sang E. Khoảng cách tới hàng MOSFET vừa đủ cho đoạn chéo dài nhất của các tuyến tải.")
    for index in range(count):
        q, load = CHANNELS[index][0], CHANNELS[index][5]
        offset = offsets[index]
        turn = [] if abs(offset) < 1e-6 else [f"{'se' if offset > 0 else 'sw'} {abs(offset)}"]
        d.r(load, f"{q}.3", f"y={qy + 2.1}", "w=0.8", *turn, f"J3.{index + 2}", w=0.6,
            why="Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm; một đoạn chéo về hoành độ chân connector rồi thẳng xuống chân.")
    run = round(xj3 - (ux - 8.5), 4)
    d.r("+5V", "J1.1", f"y={round(yj3 - 1.4 - run, 4)}", f"se {run}", "J3.1", w=0.8,
        why="Nguồn tải rời chân vuông của header nguồn thẳng xuống dọc cạnh W, chéo một đoạn rồi 0.5 mm thẳng xuống chân 1 của connector tải; 0.8 mm, tách khỏi phần điều khiển.")
    d.zone()
    d.unverify("Dòng tải không có trong topology: track tải 0.8 mm chịu ~2.0 A theo IPC-2221; mỗi chân S chỉ có một via 0.3 mm (~1.5 A) cộng zone F.Cu.")


def T30():
    d, ux, uy, qy, centres = _stm8_mosfets("T30", 2, 20.5, 23.2, "476 mm2 (gợi ý 400). Lõi STM8 ở trên, hai kênh MOSFET ngay dưới chip, connector tải ở cạnh S.")
    _loads(d, ux, uy, qy, centres, ux - 2.75, 2)
    return d


def T31():
    d, ux, uy, qy, centres = _stm8_mosfets("T31", 3, 21.5, 24.0, "516 mm2 (gợi ý 900). Ba kênh cách nhau 3.6 mm; thứ tự kênh W->E trùng thứ tự chân connector tải.")
    _loads(d, ux, uy, qy, centres, ux - 1.95, 3)
    return d


def T32():
    d, ux, uy, qy, centres = _stm8_mosfets("T32", 4, 25.1, 24.8, "622 mm2 (gợi ý 900).")
    _loads(d, ux, uy, qy, centres, ux - 1.15, 4)
    return d


def T33():
    d, ux, uy, qy, centres = _stm8_mosfets("T33", 2, 20.5, 30.4, "623 mm2 (gợi ý 900). Như T30, thêm hai diode dập SMA xếp dọc giữa MOSFET và connector tải.")
    xj3, y1, y2, yj3 = ux - 3.55, qy + 3.75, qy + 7.3, qy + 11.3
    d.at("D1", xj3, y1, 0, "Diode dập kênh 1: anode nằm thẳng dưới chân D của Q1 và thẳng trên chân 2 của connector (LOAD1 là một đường thẳng), cathode quay về trunk +5V phía W; khe 1.18 mm tới chân D.")
    d.at("D2", xj3 + 2.0, y2, 0, "Diode dập kênh 2: lệch đúng 2.0 mm (bước JST) nên anode nằm trên LOAD2, cathode nằm trên đường +5V, và LOAD1 chui giữa hai pad của nó.")
    d.at("J3", xj3, yj3, 0, "Cạnh S; +5V, LOAD1, LOAD2 từ W sang E.")
    d.r("LOAD1", "Q1.3", f"y={qy + 2.1}", "w=0.8", "D1.2", "J3.2", w=0.6,
        why="Một đường thẳng: D (cổ 0.6 mm bằng bề ngang pad, rồi 0.8 mm) -> pad anode D1 -> connector, chui giữa hai pad của D2.")
    d.r("LOAD2", "Q2.3", f"y={qy + 2.1}", "w=0.8", "sw 1.6", "D2.2", "J3.3", w=0.6,
        why="D -> một đoạn chéo 1.6 mm về hoành độ chân 3 của connector (đi ngoài pad anode D1, khe 0.35 mm) -> thẳng xuống pad anode D2 theo trục pad -> connector.")
    d.r("+5V", "J1.1", f"y={y1 - 1.2}", "se 1.2", "D1.1", w=0.8, why="Nguồn tải dọc cạnh W, chéo 1.2 mm rồi 0.5 mm thẳng vào cathode D1 từ phía W theo trục pad.")
    d.r("+5V", "D1.1", f"x={round(xj3 - 0.35, 4)}", "se 0.35", "D2.1", "J3.1", w=0.8,
        why="Từ cathode D1 ra theo trục pad (0.4 mm thẳng), vát 45° rồi chui giữa hai pad của D1, qua cathode D2, xuống chân 1 connector: vòng dập của mỗi kênh nằm gọn giữa diode và connector.")
    d.zone()
    d.accept("D2 cách chân D của Q2 4.7 mm: hai diode SMA không xếp được cạnh nhau trong bước 2.0 mm của connector nên phải xếp dọc.")
    d.unverify("Dòng tải cảm không có trong topology; track tải 0.8 mm chịu ~2.0 A theo IPC-2221.")
    return d


def T39():
    ux, uy = 14.85, 6.4
    d = Design("T39", 23.75, 13.9, "330 mm2 (gợi ý 400). T38 kéo dài 1.0 mm về W cho hai TVS.")
    block = rs485_block(d, ux, uy, DA="D1", DB="D2", trunk_y=-4.445)
    d.at("J1", ux + 7.0, uy - 4.445, 0, "Cạnh E. Thứ tự +3V3, TX, RX, DE, GND từ trên xuống; chân 2 (TX) đúng tung độ chân DI.")
    d.r("+3V3", "J1.1", f"x={block['bias_x'] + 0.3}", "sw 0.3", block["bias"], w=0.5,
        why="Trunk +3V3 rời chân vuông của header theo trục pad, chạy thẳng dọc cạnh N, vát 45° rồi xuống pad 1 của R bias từ phía trên theo trục pad.")
    d.r("RS485_TX", "J1.2", "U1.4", why="Thẳng.")
    d.r("RS485_RX", "J1.3", "d:U1.1", why="Chéo trước rồi thẳng vào chân RO.")
    d.r("RS485_DE", "J1.4", f"x={ux + 1.1}", "nw 0.3", f"y={uy - 0.335}", "ne 0.3", "U1.3", why="DE đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad, thay cho một via.")
    d.r("RS485_DE", "U1.2", f"x={ux + 0.8}", why="RE# nối chữ T vào đoạn dọc của DE.")
    d.zone()
    d.accept("R_DETOUR trên RS485_DE như T38.")
    return d
