"""Đợt C: STM8S003 với ngoại vi nhỏ."""
from common import Design, stm8_west, stm8_east_t18, stm8_east_n


def T19():
    ux, uy = 10.4, 5.7
    d = Design("T19", 20.5, 11.6, "238 mm2 (gợi ý 225): nguyên board T18, LED nằm ở góc trên trái còn trống.")
    stm8_west(d, ux, uy)
    stm8_east_t18(d, ux, uy)
    d.at("R2", ux - 5.75, uy - 3.5, 180, "R của LED: pad 1 quay về chân 1 (PD4), ngay trên R kéo NRST; khe 0.93 mm.")
    d.at("D1", ux - 8.75, uy - 3.5, 0, "LED thẳng hàng sau R, cathode quay ra phía header nguồn.")
    d.r("LED1", "U1.1", "z:R2.1", why="Chân 1 sang R: thẳng ra khỏi pad chân IC, một đoạn chéo 0.58 mm giữa khe, thẳng vào pad R theo trục pad.")
    d.r("LED1_A", "R2.2", "D1.2", why="Thẳng.")
    d.r("GND", "D1.1", "z:J1.2", w=0.4, why="Cathode xuống chân GND của header nguồn: thẳng ra khỏi pad, một đoạn chéo 1.04 mm giữa khe, thẳng vào chân.")
    d.zone()
    d.accept("NRST dài (x1.3): chân NRST ở cột trái, header nạp ở cạnh phải; đi dưới thân chip là đường ngắn nhất không via.")
    return d


def T20():
    ux, uy = 10.4, 5.7
    d = Design("T20", 21.9, 18.5, "392 mm2 (gợi ý 400). Lõi T18 ở trên, nút nhấn ở cạnh S.")
    stm8_west(d, ux, uy)
    stm8_east_t18(d, ux, uy, xj=ux + 9.55, trunk=4.2)
    d.at("C3", ux + 4.6, uy + 2.4, -90, "Tụ chống dội ngay tại chân PC3 (chân 13): pad 1 thẳng hàng với chân, khe 0.53 mm.")
    d.at("R3", ux + 7.0, uy + 4.2, 90, "R nối tiếp đặt VẮT NGANG trunk +5V: pad 2 (phía MCU) ở trên trunk, pad 1 (phía nút) ở dưới; trunk 0.4 mm chui giữa hai pad.")
    d.at("R2", ux + 2.9, uy + 5.025, -90, "Pull-up của nút: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường BTN.")
    d.at("SW1", ux + 3.85, uy + 9.6, 0, "Cạnh S; cặp pad 1 (BTN) quay lên phía MCU, cặp pad 2 (GND) sát mép. Pad 1 bên phải nằm thẳng dưới cột R nối tiếp để đường BTN xuống đúng tâm pad.")
    d.r("BTN_IN", "U1.13", "C3.1", f"x={ux + 6.4}", "se 0.6", "R3.2", why="Chân 13 -> pad tụ -> R nối tiếp, 4.4 mm: thẳng qua pad tụ, vát 45° rồi xuống pad R từ phía trên theo trục pad.")
    d.r("BTN", "SW1.1#1", "SW1.1#2", why="Hai pad 1 của nút nối nhau dưới thân nút.")
    d.r("BTN", "R2.2", f"y={uy + 7.7}", why="Pull-up xuống đường BTN.")
    d.r("BTN", "R3.1", "SW1.1#2", why="R nối tiếp thẳng xuống tâm pad 1 bên phải của nút, vào pad theo trục pad.")
    d.r("GND", "SW1.2#1", "SW1.2#2", w=0.4, why="Hai pad GND của nút nối nhau.")
    d.gv("SW1.2#1", "n 1.1")
    d.gv("C3.2", "e 1.05", w=0.3)
    d.zone()
    d.accept("NRST dài (x1.3) như T18.")
    return d


def T35():
    ux, uy = 10.4, 6.1
    d = Design("T35", 27.3, 11.7, "319 mm2 (gợi ý 400). Bốn hàng R+LED nằm trong túi giữa SWIM (bắc), NRST (nam, đông) và chip (tây).")
    stm8_west(d, ux, uy, under_via=False)
    stm8_east_n(d, ux, uy, xj=ux + 15.0, loop_x=ux + 13.7)
    rows = [(17, "LED4", "R5", "D4", -0.7, 5.35, 7.025), (16, "LED3", "R4", "D3", 0.8, 4.8, 7.325),
            (15, "LED2", "R3", "D2", 2.3, 4.35, 7.725), (14, "LED1", "R2", "D1", 3.8, 3.8, 8.025)]
    for pin, net, res, led, row, turn, rx in rows:
        d.at(res, ux + rx, uy + row, 0, f"R của {net}: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất.")
        d.at(led, ux + 11.3, uy + row, 180, "LED cùng hàng với R, anode quay về R, cathode ra via GND.")
        d.r(net, f"U1.{pin}", f"x={ux + turn}", f"d:{res}.1",
            why="Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó, 0.18 mm thẳng trước mép pad R; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt.")
        d.r(net + "_A", f"{res}.2", f"{led}.2", why="Thẳng.")
        d.gv(f"{led}.1", "e 0.9", w=0.3, why="Via GND của cathode.")
    d.zone()
    d.accept("R của LED cách chân MCU 2.2–4.0 mm: bốn chân cách nhau 0.65 mm phải tách ra bốn hàng cách nhau 1.5 mm.")
    return d


def T48():
    ux, uy = 10.4, 6.1
    d = Design("T48", 22.9, 11.7, "268 mm2 (gợi ý 400).")
    stm8_west(d, ux, uy, under_via=False)
    stm8_east_n(d, ux, uy, xj=ux + 10.6, top=-4.9, loop_x=ux + 9.0, drop=0.6, entry="n")
    d.at("C3", ux + 4.6, uy - 3.05, 90, "Tụ lọc ADC ngay tại chân PD2 (chân 19): pad 1 nằm trên đường ADC, khe 0.53 mm.")
    d.at("R2", ux + 6.2, uy - 3.1, -90, "R trên của cầu chia: pad 2 trên đường ADC, pad 1 lên trunk +5V.")
    d.at("TH1", ux + 7.8, uy - 3.1, 90, "NTC: pad 1 trên đường ADC, pad 2 lên via GND.")
    d.r("NTC_ADC", "U1.19", "C3.1", "R2.2", "TH1.1", why="Một đoạn thẳng 4.7 mm qua ba pad: tụ lọc gần chân nhất.")
    d.r("+5V", "R2.1", f"y={uy - 4.9}", w=0.4, why="R trên của cầu chia lên trunk +5V.")
    d.gv("C3.2", "w 1.0", w=0.3)
    d.gv("TH1.2", "e 1.0", w=0.3)
    d.zone()
    return d


def T46():
    ux, uy, trunk = 10.4, 5.7, 4.7
    d = Design("T46", 38.5, 19.5, "751 mm2 (gợi ý 900). Chiều rộng do bốn nút 8.5 mm xếp một hàng ở cạnh S quyết định.")
    stm8_west(d, ux, uy)
    stm8_east_t18(d, ux, uy, xj=ux + 20.5, trunk=trunk)
    d.routes = [route for route in d.routes if route["net"] != "SWIM"]
    d.r("SWIM", "U1.18", f"x={round(ux + 20.5 - 1.25 - (trunk - 0.915), 4)}", f"se {round(trunk - 0.915, 4)}", "J2.2",
        why="Thẳng ra E phía trên bốn cột RC, chéo xuống rồi 0.4 mm thẳng vào chân header.")
    buttons = [(13, "BTN1", "SW1", "R2", "R3", "C3"), (14, "BTN2", "SW2", "R4", "R5", "C4"),
               (15, "BTN3", "SW3", "R6", "R7", "C5"), (16, "BTN4", "SW4", "R8", "R9", "C6")]
    sy = uy + 10.6
    col = ux + 4.6
    switch_x = [col - 7.15, col + 1.35, col + 10.65, col + 19.15]      # nút 2 và 3: một pad 1 nằm thẳng dưới pull-up của nó
    for index, (pin, net, switch, pull, series, cap) in enumerate(buttons):
        x = col + 3.0 * index
        pin_y = uy + 1.625 - 0.65 * index
        sx = switch_x[index]
        d.at(cap, x + 0.775, uy + 2.45, 0, "Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. "
                                          "Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân.")
        d.at(series, x, uy + trunk, 90, "R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới.")
        d.at(pull, x + 1.5, uy + trunk + 0.825, -90, "Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút.")
        d.at(switch, sx, sy, 0, "Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. Nút 2 và 3 đặt sao cho một pad 1 nằm thẳng dưới pull-up của nó.")
        d.r(net + "_IN", f"U1.{pin}", f"x={x - 0.2}", "se 0.2", f"{cap}.1", f"{series}.2",
            why="Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau.")
        d.r(net, f"{series}.1", f"y={round(uy + trunk + 1.35, 4)}", "se 0.3", f"{pull}.2",
            why="Nối R nối tiếp với pull-up phía dưới trunk: thẳng xuống khỏi pad R nối tiếp, vát 45° rồi vào pad pull-up từ phía W theo trục pad.")
        d.r(net, f"{switch}.1#1", f"{switch}.1#2", why="Hai pad 1 của nút nối nhau dưới thân nút.")
        if index == 0:
            d.r(net, f"{pull}.2", f"y={uy + 7.4}", "sw 0.3", f"x={sx + 3.45}", "sw 0.3", f"{switch}.1#2", why="Nút 1 nằm lệch về W: đường nút đi ngang phía trên nút 2 rồi xuống pad theo trục pad.")
        elif index == 3:
            d.r(net, f"{pull}.2", f"y={uy + 7.4}", "se 0.3", f"x={sx - 3.45}", "se 0.3", f"{switch}.1#1", why="Nút 4 nằm lệch về E: đối xứng với nút 1.")
        else:
            d.r(net, f"{pull}.2", f"{switch}.1#{2 if index == 1 else 1}", why="Thẳng xuống tâm pad 1 của nút, vào pad theo trục pad.")
        d.gv(f"{cap}.2", "s 0.975", w=0.3)
    d.r("GND", "SW1.2#1", "SW4.2#2", w=0.4, why="Một track GND chạy dọc cạnh S nối tám pad GND của bốn nút.")
    for switch in ("SW1", "SW2", "SW3", "SW4"):
        d.gv(f"{switch}.2#1", "n 1.1")
    d.zone()
    d.accept("Tụ và R nối tiếp của nút 2–4 cách chân MCU 3.6–9.7 mm: bốn chân PC3–PC6 cách nhau 0.65 mm, mỗi cột R+pull-up cần 3.0 mm; chỉ cột đầu tiên ở sát chân.")
    d.accept("NRST dài như T18.")
    return d
