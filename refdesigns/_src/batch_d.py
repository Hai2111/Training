"""Đợt D: STM8 + kênh MOSFET, và RS-485 có TVS."""
from common import Design, stm8_west, stm8_north, stm8_east_n, stm8_nrst_bcu, nmos_channel, rs485_block

CHANNELS = [("Q1", "R2", "R3", "PWM1", "GATE1", "LOAD1"), ("Q2", "R4", "R5", "PWM2", "GATE2", "LOAD2"),
            ("Q3", "R6", "R7", "PWM3", "GATE3", "LOAD3"), ("Q4", "R8", "R9", "PWM4", "GATE4", "LOAD4")]


def _stm8_mosfets(tid, count, width, height, why):
    ux, uy = 10.4, 6.1
    qy = uy + 9.8                            # hàng MOSFET thấp hơn bản trước 0.4 mm: đoạn chéo của PWM2 cách góc pad chân 11 0.51 mm (trước 0.23 mm)
    d = Design(tid, width, height, why)
    stm8_west(d, ux, uy)
    stm8_east_n(d, ux, uy, xj=ux + {2: 8.2, 3: 9.2, 4: 12.75}[count])
    stm8_nrst_bcu(d, ux, uy)
    centres = [ux - 1.55 + 3.6 * index for index in range(count)]
    taps = []
    for (q, rs, rp, pwm, gate, load), qx in zip(CHANNELS, centres):
        taps.append(nmos_channel(d, qx, qy, q, rs, rp, pwm, gate))
    d.r("PWM1", "U1.1", f"x={ux - 0.9}", "se 0.3", "R2.1",
        why="PD4 (chân 1) vào đầu trong của pad, chui dưới thân chip xuống thẳng R nối tiếp của kênh 1.")
    d.r("PWM2", "U1.20", f"x={ux + 1.3}", "sw 0.3", f"y={uy + 2.9}", "se 2.0", "R4.1",
        why="PD3 (chân 20) cũng chui dưới thân chip, ra ở đầu dưới, chéo 2.0 mm sang cột R nối tiếp của kênh 2 (cách góc pad chân 11 0.51 mm, cách via GND của R kéo 0.74 mm) "
            "rồi 0.18 mm thẳng xuống pad theo trục pad. Trước đợt hai của lần soát thứ tám đoạn chéo bắt đầu cao hơn 0.4 mm và đi cách góc pad chân 11 0.23 mm: "
            "muốn đủ 0.5 mm mà vẫn vào pad theo trục thì cả hàng MOSFET phải lùi xuống 0.4 mm.")
    if count >= 3:
        x6 = round(centres[2] + 0.95, 4)                     # cột R nối tiếp của kênh 3
        d.r("PWM3", "U1.10", f"x={round(ux - 1.65, 4)}", "via", "se 0.275", f"x={round(x6 - 0.8, 4)}", "se 0.8", "via", "R6.1",
            why="PA3 (chân 10) nằm ở phía W của PWM1 và PWM2 nhưng kênh 3 ở phía E của hai kênh kia: với chip ở hướng này, thứ tự chân và thứ tự kênh không khớp, "
                "phải có một chỗ bắt chéo. PWM3 xuống B.Cu bằng một via ở đầu trong của pad (cách pad 0.18 mm), đi 8.7 mm dưới PWM1 và PWM2, "
                "lên lại ở via phía trên pad 1 của R nối tiếp kênh 3 rồi 1.08 mm thẳng vào pad theo trục linh kiện. "
                "Trước đây đường này chạy trên F.Cu, chui giữa hai pad của bốn điện trở.")
        d.accept("Hai via tín hiệu trên PWM3: TIM2_CH3 (PA3) ở chân 10, bên trái của chân 1 và chân 20 khi nhìn từ hàng kênh, nên nó phải bắt chéo PWM1 và PWM2 để tới kênh 3.")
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
    d.unverify("Dòng tải không có trong topology: track tải 0.8 mm chịu ~2.0 A theo IPC-2221; mỗi chân S có hai via 0.3 mm (~3.0 A).")


def T30():
    d, ux, uy, qy, centres = _stm8_mosfets("T30", 2, 20.5, 23.6, "484 mm2 (gợi ý 400). Lõi STM8 ở trên, hai kênh MOSFET ngay dưới chip, connector tải ở cạnh S. "
                                                             "Dài hơn bản trước 0.4 mm: hàng MOSFET lùi xuống để đường PWM2 cách góc pad chân 11 0.5 mm.")
    _loads(d, ux, uy, qy, centres, ux - 2.75, 2)
    return d


def T31():
    ux, uy = 10.5, 9.0
    qy = uy + 10.2
    pitch = 3.825                            # bước kênh: R nối tiếp của kênh 3 và kênh 1 nằm thẳng dưới hai làn dọc hai đầu chip
    centres = {3: round(ux - 0.95 - pitch, 4), 2: ux - 0.95, 1: round(ux - 0.95 + pitch, 4)}
    xj, xj3, yj3 = ux + 6.5, ux + 3.05, qy + 5.3
    xt, xw = 3.65, 1.15                      # trunk +5V của tải: tách khỏi đường nguồn vào ở xt (cách chân GND của header 0.5 mm), rồi dạt ra làn cạnh W ở xw (mép track cách mép board 0.75 mm)
    d = Design("T31", 19.0, 27.45, "522 mm2 (gợi ý 900). Chip xoay -90°: nhìn từ hàng kênh, ba chân PWM nằm theo thứ tự PA3 - PD3 - PD4, "
                                   "nên ba kênh xếp 3-2-1 từ W sang E và connector tải xoay 180°. Không đường PWM nào phải bắt chéo. "
                                   "Lần soát thứ tám: board cao thêm 0.45 mm (27.0 -> 27.45) để trunk +5V của tải dưới connector cách hàng pad 0.5 mm và cách mép board 0.75 mm (trước: 0.43 mm và 0.4 mm suốt 11 mm); "
                                   "làn của nó dọc cạnh W dời vào 0.15 mm.")
    stm8_north(d, ux, uy)
    d.at("J1", 1.9, uy - 6.575, 0, "Cạnh W; chân 1 (+5V) ở trên, ngang đường nguồn vào tụ VDD, GND ở dưới.")
    d.at("J2", xj, uy - 6.975, 0, "Cạnh E: chân 1 (+5V) ngang đường nguồn chạy phía N chip; SWIM, NRST, GND ở dưới.")
    d.at("J3", xj3, yj3, 180, "Cạnh S, xoay 180°: chân 4-3-2 (LOAD3, LOAD2, LOAD1) từ W sang E trùng thứ tự ba kênh, chân 1 (+5V) ở đầu E.")
    for number, (q, rs, rp, pwm, gate, load) in zip((1, 2, 3), CHANNELS):
        nmos_channel(d, centres[number], qy, q, rs, rp, pwm, gate, via="e" if number == 1 else "n")     # kênh 1: phía trên R kéo là đường PWM2 chạy ngang
    # --- PWM: ba chân ở ba góc chip, mỗi đường đi thẳng xuống kênh của nó
    d.r("PWM3", "U1.10", f"x={round(ux - 3.425, 4)}", "sw 0.4", "R6.1",
        why="PA3 (chân 10, góc NW): rời pad sang W vuông góc cạnh dài và đúng tâm, vát 45° rồi thẳng xuống dọc đầu W của chip tới pad 1 của R nối tiếp kênh 3. "
            "Không đi dưới thân chip, không đi giữa hai pad của linh kiện nào, không via.")
    d.r("PWM1", "U1.1", f"x={round(ux + 3.425, 4)}", "se 0.4", "R2.1",
        why="PD4 (chân 1, góc NE): đối xứng với PWM3, thẳng xuống dọc đầu E của chip tới R nối tiếp kênh 1.")
    d.r("PWM2", "U1.20", f"y={round(uy + 3.85, 4)}", "sw 0.4", f"x={round(centres[2] + 0.95 + 0.4, 4)}", "sw 0.4", "R4.1",
        why="PD3 (chân 20, góc SE) rời pad thẳng xuống, chạy ngang 2.1 mm dưới hàng chân (khe 0.525 mm) về cột R nối tiếp của kênh 2 ở giữa, rồi thẳng xuống pad theo trục linh kiện. "
            "Via GND của R kéo kênh 1 không còn nằm ngay dưới đoạn chạy ngang này (trước đợt hai của lần soát thứ tám: via cách track 0.28 mm, hàng chân cách 0.475 mm).")
    # --- tải
    for number, (q, rs, rp, pwm, gate, load) in zip((1, 2, 3), CHANNELS):
        offset = round((xj3 - 2.0 * number) - centres[number], 4)
        turn = [] if abs(offset) < 1e-6 else [f"{'se' if offset > 0 else 'sw'} {abs(offset)}"]
        d.r(load, f"{q}.3", f"y={qy + 2.1}", "w=0.8", *turn, f"J3.{number + 1}", w=0.6,
            why="Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm; một đoạn chéo về hoành độ chân connector rồi thẳng xuống chân.")
    # --- nguồn
    d.r("+5V", "J1.1", [ux - 3.075, uy - 6.575], w=0.5,
        why="Nguồn vào thẳng từ chân vuông của header tới điểm ngay trên pad tụ 100n, gặp đường nguồn của khối chip tại chỗ nó gập xuống pad tụ.")
    d.r("+5V", "R1.1", "J2.1", w=0.4, why="Đường nguồn phía N chip đi tiếp thẳng tới chân 1 của header SWIM, qua tâm pad 1 của R kéo NRST.")
    d.r("+5V", [xt, uy - 6.575], f"y={round(uy - 3.3, 4)}", f"sw {round(xt - xw, 4)}", f"y={round(yj3 + 1.375, 4)}", "se 0.4", f"x={round(xj3 - 0.4, 4)}", "ne 0.4", "J3.1", w=0.8,
        why="Nguồn tải tách vuông góc khỏi đường nguồn vào ngay sau header, xuống qua chân GND của header (khe 0.5 mm, cả ở đoạn chéo; trước lần soát thứ tám: 0.35 và 0.26 mm) rồi chéo ra làn cạnh W "
            "(tâm cách mép board 1.15 mm, mép track cách mép board 0.75 mm; trước: 0.6 mm): "
            "đồng đổ phải cách track 0.8 mm này đúng 0.8 mm, nên trunk đứng cạnh kênh 3 sẽ lấy mất đồng đổ dưới pad GND của R kéo và chân S. "
            "Ở làn cạnh W, dải lùi của đồng đổ dừng ở x = 2.35 mm, cách các via GND của kênh 3 1.3 mm. Sau đó chạy dưới hàng chân của connector tải "
            "(cách pad 0.5 mm, cách mép board 0.75 mm) rồi lên chân 1 ở đầu E từ phía dưới; không cắt đường tải hay đường PWM nào.")
    # --- NRST trên F.Cu, SWIM một via
    d.r("NRST", "R1.2", f"x={round(ux + 4.4, 4)}", "se 0.4", f"y={round(uy - 2.295, 4)}", "se 0.4", "J2.3",
        why="Từ pad 2 của R kéo sang E (vuông góc cạnh dài, đúng tâm), xuống giữa chip và header, đúng giữa làn PWM1 và hàng pad của header (0.725 mm mỗi bên; trước: cách làn PWM1 0.32 mm), "
            "rồi vào chân 3 của header từ phía W. Không via.")
    d.r("SWIM", "U1.18", f"y={round(uy + 1.55, 4)}", "via", f"y={round(uy - 2.0, 4)}", "ne 2.435", "J2.2",
        why="PD1 (chân 18) nằm ở hàng dưới, giữa PWM2 và các kênh: muốn tới header SWIM ở cạnh E trên F.Cu phải cắt PWM2 và PWM1. "
            "SWIM vào đầu trong của pad, xuống B.Cu bằng một via dưới thân chip (cách đầu pad 0.28 mm) và đi tới chân xuyên lỗ của header: một via.")
    d.zone()
    d.accept("Một via tín hiệu trên SWIM: chân 18 nằm giữa hai đường PWM, header nạp ở cạnh E; đầu kia của đoạn B.Cu là chân xuyên lỗ nên không cần via thứ hai.")
    d.accept("Trunk +5V của tải đi qua phía E chân GND của header nguồn (khe 0.5 mm) trước khi dạt ra mép: phía đó của chân không còn đồng đổ (dải lùi 0.8 mm); "
             "chân vẫn chạm vùng đổ F.Cu ở phía W và nối mặt B.Cu bằng chính lỗ mạ.")
    d.accept("Đường +5V của tải dài 36 mm và nằm dưới thân nhựa của connector JST (lớp F.Cu, có solder mask): chân 1 của connector ở đầu E khi connector xoay 180° cho khớp thứ tự kênh.")
    d.unverify("Dòng tải không có trong topology: track tải 0.8 mm chịu ~2.0 A theo IPC-2221; mỗi chân S có hai via 0.3 mm (~3.0 A).")
    return d


def T32():
    d, ux, uy, qy, centres = _stm8_mosfets("T32", 4, 25.1, 25.2, "633 mm2 (gợi ý 900). Dài hơn bản trước 0.4 mm: hàng MOSFET lùi xuống để đường PWM2 cách góc pad chân 11 0.5 mm.")
    _loads(d, ux, uy, qy, centres, ux - 1.15, 4)
    return d


def T33():
    d, ux, uy, qy, centres = _stm8_mosfets("T33", 2, 20.5, 30.8, "631 mm2 (gợi ý 900). Như T30, thêm hai diode dập SMA giữa MOSFET và connector tải: D1 nằm ngang giữa đường +5V và LOAD1, "
                                                             "D2 nằm ngang cùng hàng với D1, anode thẳng dưới chân D của Q2, cathode quay ra E. Dài hơn bản trước 0.4 mm (hàng MOSFET lùi xuống cho đường PWM2).")
    xj3, y1, yj3 = ux - 3.55, qy + 3.75, qy + 11.3
    x2, y2 = centres[1], y1                  # D2: anode cùng cột với chân D của Q2, cùng hàng với D1 (hai courtyard cách nhau 0.6 mm theo chiều ngang)
    ys = yj3 + 1.775                         # đường +5V vòng phía nam hàng chân connector, cách hàng pad 0.5 mm
    d.at("D1", xj3, y1, 0, "Diode dập kênh 1: anode nằm thẳng dưới chân D của Q1 và thẳng trên chân 2 của connector (LOAD1 là một đường thẳng), cathode quay về trunk +5V phía W; khe 1.18 mm tới chân D.")
    d.at("D2", round(x2 + 2.0, 4), y2, 180, "Diode dập kênh 2 nằm ngang, cùng hàng với D1: anode thẳng dưới chân D của Q2 (khe 1.18 mm; LOAD2 đi XUYÊN pad anode, vào mép trên, ra mép dưới), cathode quay ra E, nơi đường +5V của nó đi xuống. "
                                            "(Trước lần soát thứ tám D2 đứng dọc dưới chân D: LOAD2 phải rẽ 90° trong pad anode rồi lách xuống giữa pad anode của D1 và pad cathode của D2, cách hai pad 0.35 và 0.3 mm.)")
    d.at("J3", xj3, yj3, 0, "Cạnh S; +5V, LOAD1, LOAD2 từ W sang E.")
    d.r("LOAD1", "Q1.3", f"y={qy + 2.1}", "w=0.8", "D1.2", "J3.2", w=0.6,
        why="Một đường thẳng: D (cổ 0.6 mm bằng bề ngang pad, rồi 0.8 mm) -> pad anode D1 -> connector. D2 nằm hẳn về phía E nên không linh kiện nào nằm vắt qua đường này.")
    d.r("LOAD2", "Q2.3", f"y={qy + 2.1}", "w=0.8", "D2.2", f"y={round(y2 + 1.32, 4)}", "sw 1.6", "J3.3", w=0.6,
        why="D thẳng xuống (cổ 0.6 mm bằng bề ngang pad D, rồi 0.8 mm), đi XUYÊN pad anode D2 theo trục ngắn của pad, 0.42 mm thẳng sau mép pad rồi chéo 1.6 mm về cột chân 3 của connector và thẳng xuống chân. "
            "Suốt đường đi nó cách LOAD1 và mọi pad khác net ít nhất 1.2 mm.")
    d.r("+5V", "J1.1", f"y={y1 - 1.2}", "se 1.2", "D1.1", w=0.8, why="Nguồn tải dọc cạnh W, chéo 1.2 mm rồi 0.5 mm thẳng vào cathode D1 từ phía W theo trục pad.")
    d.r("+5V", "D1.1", f"y={yj3 - 3.5}", "se 2.0", "J3.1", w=0.8,
        why="Rời cathode D1 thẳng xuống qua cạnh dưới của pad (không đi vào khe giữa hai pad của D1), chéo 2.0 mm về cột chân 1 rồi 0.6 mm thẳng xuống chân.")
    d.r("+5V", "D2.1", f"y={round(ys - 0.4, 4)}", "sw 0.4", f"x={round(xj3 + 0.4, 4)}", "nw 0.4", "J3.1", w=0.8,
        why="Cathode D2 về +5V: LOAD1 và LOAD2 chắn giữa nó và chân 1 nên đường này rời pad cathode thẳng xuống ở phía E của connector, đi vòng phía nam hàng chân connector "
            "(cách pad 0.5 mm; trước lần soát thứ tám 0.43 mm) rồi lên chân 1 từ phía dưới. Vòng dập kênh 2 (chân 3 -> D2 -> chân 1) khép kín quanh connector, không via.")
    d.zone()
    d.accept("Đường +5V của D2 dài 20 mm (trước lần soát thứ tám 12 mm), một phần nằm dưới thân nhựa của connector JST (lớp F.Cu, có solder mask): đổi lại không track nào đi giữa hai pad của diode và không cần via.")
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
