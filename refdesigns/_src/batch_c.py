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
    d.gv("D1.1", "s 1.025", why="Cathode LED: via ngay dưới pad (khe 0.25 mm), về phía chân GND của header nguồn.")
    d.zone()
    d.accept("NRST dài (x1.3): chân NRST ở cột trái, header nạp ở cạnh phải; đi dưới thân chip là đường ngắn nhất không via.")
    return d


def T20():
    ux, uy = 10.4, 5.7
    xj, height = ux + 9.55, 19.35
    d = Design("T20", 21.9, height, "424 mm2 (gợi ý 400). Lõi T18 ở trên, nút nhấn ở cạnh S. +5V của header SWIM đi vòng quanh nút theo mép S và E để không cắt cột tín hiệu của nút. "
                                    "Lần soát thứ tám: board cao thêm 0.25 mm (19.1 -> 19.35) để đoạn +5V dọc cạnh S cách hàng pad GND của nút và cách mép board 0.5 mm (trước: 0.4 và 0.35 mm).")
    stm8_west(d, ux, uy)
    stm8_east_t18(d, ux, uy, xj=xj, trunk=4.2, feed=False)
    d.routes = [route for route in d.routes if route.get("net") != "SWIM"]
    d.r("SWIM", "U1.18", f"x={ux + 4.4}", "d:J2.2",
        why="Ra khỏi hàng pad 1.2 mm rồi gập 45° xuống header. Chỗ gập lùi về E 0.5 mm so với lõi T18: đoạn chéo này chạy song song với đoạn chéo của BTN_IN, "
            "ở chỗ cũ hai đoạn cách nhau 0.28 mm, ở đây 0.63 mm.")
    d.at("C3", ux + 4.6, uy + 2.4, -90, "Tụ chống dội ngay tại chân PC3 (chân 13): pad 1 thẳng hàng với chân, khe 0.53 mm.")
    d.at("R3", ux + 7.0, uy + 4.2, 90, "R nối tiếp đứng trên cột của nút: pad 2 (phía MCU) ở trên, pad 1 (phía nút) ở dưới, thẳng trên pad 1 bên phải của nút. Không track nào đi giữa hai pad của nó.")
    d.at("R2", ux + 2.9, uy + 5.025, -90, "Pull-up của nút, phía W của cột tín hiệu: pad 1 là điểm cuối của nhánh +5V đi ra từ tụ VDD, pad 2 xuống đường BTN.")
    d.at("SW1", ux + 3.85, uy + 9.6, 0, "Cạnh S; cặp pad 1 (BTN) quay lên phía MCU, cặp pad 2 (GND) quay ra mép. Pad 1 bên phải nằm thẳng dưới cột R nối tiếp để đường BTN xuống đúng tâm pad.")
    d.r("+5V", [ux - 4.6125, uy + 3.075], "se 1.125", "R2.1", w=0.4,
        why="Nhánh +5V cho pull-up: tách khỏi đoạn thẳng 0.21 mm ngay sau mép pad tụ 100n, chéo xuống dưới hàng chân rồi thẳng tới pad 1 của pull-up và DỪNG ở đó. "
            "Trước đây nó đi tiếp tới header SWIM và chui giữa hai pad của R nối tiếp.")
    d.r("+5V", [ux - 0.9, uy + 4.2], f"y={round(height - 1.35, 4)}", "se 0.4", f"x={round(xj - 0.4, 4)}", "ne 0.4", "J2.1", w=0.4,
        why="+5V sang header SWIM đi vòng ngoài nút: tách vuông góc khỏi nhánh pull-up ở phía W của nút (cách pad nút 0.55 mm), xuống cạnh S, chạy dưới hàng pad GND của nút (khe 0.5 mm, cách mép board 0.75 mm), "
            "lên dọc cạnh E vào chân 1 của header từ phía dưới theo trục pad. Cột tín hiệu của nút không bị cắt, không via.")
    d.r("BTN_IN", "U1.13", "C3.1", f"x={ux + 6.4}", "se 0.6", "R3.2", why="Chân 13 -> pad tụ -> R nối tiếp, 4.4 mm: thẳng qua pad tụ, vát 45° rồi xuống pad R từ phía trên theo trục pad.")
    d.r("BTN", "SW1.1#1", "SW1.1#2", why="Hai pad 1 của nút nối nhau dưới thân nút.")
    d.r("BTN", "R2.2", f"y={uy + 7.7}", why="Pull-up xuống đường BTN.")
    d.r("BTN", "R3.1", "SW1.1#2", why="R nối tiếp thẳng xuống tâm pad 1 bên phải của nút, vào pad theo trục pad.")
    d.gv("SW1.2#1", "n 1.1")
    d.gv("SW1.2#2", "n 1.1", why="Pad GND thứ hai của nút cách pad kia 6.3 mm: via riêng, cùng vị trí dưới thân nút.")
    d.gv("C3.2", "e 1.05")
    d.zone()
    d.accept("NRST dài (x1.3) như T18.")
    d.accept("Đường +5V tới header SWIM dài 27 mm vì đi vòng quanh nút theo mép S và E: header nạp chỉ lấy vài chục mA; đổi lại R nối tiếp không phải vắt ngang đường nguồn và không cần via.")
    return d


def T35():
    ux, uy = 10.4, 6.0
    d = Design("T35", 27.75, 11.95, "332 mm2 (gợi ý 400). Bốn hàng R+LED nằm trong túi giữa SWIM (bắc), NRST (nam, đông) và chip (tây). "
                                    "Lần soát thứ tám: bốn hàng lùi xuống 0.175 mm để hàng trên cùng cách đường SWIM 0.5 mm (trước 0.325 mm, phía bắc SWIM trống), "
                                    "đoạn NRST phía nam cách hàng dưới cùng và cách mép board 0.5 mm; board cao thêm 0.25 mm (11.7 -> 11.95). "
                                    "Đợt hai: header SWIM dời 0.44 mm về E và board rộng thêm 0.45 mm (27.3 -> 27.75) để làn NRST đi lên giữa các via GND của LED và hàng chân header "
                                    "cách mỗi bên 0.5 mm (trước: 0.29 mm tới via, 0.33 mm tới pad header). Lần soát thứ chín: bốn cathode dùng chung hai via thay cho bốn.")
    stm8_west(d, ux, uy)
    stm8_east_n(d, ux, uy, xj=ux + 15.44, loop_x=ux + 13.94, south=5.075, drop=-0.1)
    d.routes = [route for route in d.routes if route.get("net") != "SWIM"]
    d.r("SWIM", "U1.18", f"x={ux + 3.75}", "ne 0.1", "J2.2",
        why="SWIM (chân 18) nằm ngay trên LED4 (chân 17, bước 0.65 mm): ra khỏi pad 0.15 mm thì nhích lên 0.1 mm rồi đi thẳng tới chân 2 của header (header cao hơn 0.1 mm). "
            "Hai đường cách nhau 0.5 mm thay cho 0.4 mm suốt 1.4 mm; phía bắc SWIM còn 1.1 mm trống.")
    # (chân, net, R, LED, hàng, chỗ gập, tâm R). Chỗ gập so le 0.42 mm: bốn đoạn chéo cách nhau 0.51 mm, và đường LED4 rời hàng chân trước khi ra khỏi
    # vùng thoát 1.5 mm của đường SWIM (hai chân kề nhau, bước 0.65 mm: đi cạnh nhau thì khe chỉ 0.4 mm).
    rows = [(17, "LED4", "R5", "D4", -0.525, 5.06, 7.05), (16, "LED3", "R4", "D3", 0.975, 4.64, 7.5),
            (15, "LED2", "R3", "D2", 2.475, 4.22, 7.9), (14, "LED1", "R2", "D1", 3.975, 3.8, 8.2)]
    for pin, net, res, led, row, turn, rx in rows:
        d.at(res, ux + rx, uy + row, 0, f"R của {net}: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất.")
        d.at(led, ux + 11.3, uy + row, 180, "LED cùng hàng với R, anode quay về R, cathode ra via GND.")
        d.r(net, f"U1.{pin}", f"x={ux + turn}", f"d:{res}.1",
            why="Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó, ít nhất 0.18 mm thẳng trước mép pad R; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt; bốn đoạn chéo cách nhau 0.5 mm.")
        d.r(net + "_A", f"{res}.2", f"{led}.2", why="Thẳng.")
    for led, other in (("D4", "D3"), ("D2", "D1")):
        d.gv(f"{led}.1", "e 0.9", "s 0.75",
             why=f"Một via GND chung cho cathode của {led} và {other}, đứng giữa hai hàng, cách mép mỗi pad 0.24 mm. Trước lần soát thứ chín mỗi LED một via: bốn via thành một cột "
                 "bước 1.5 mm, và pad của hai LED ở giữa có ba via trong 1.0 mm quanh nó. Mỗi pad GND chỉ cần một, hai via; hai via GND không cùng một pad thì đứng cách nhau từ 1.6 mm.")
    d.zone()
    d.accept("R của LED cách chân MCU 2.2–4.0 mm: bốn chân cách nhau 0.65 mm phải tách ra bốn hàng cách nhau 1.5 mm.")
    return d


def T48():
    ux, uy = 10.4, 6.1
    d = Design("T48", 22.9, 11.7, "268 mm2 (gợi ý 400).")
    stm8_west(d, ux, uy)
    stm8_east_n(d, ux, uy, xj=ux + 10.7, top=-5.05, loop_x=ux + 9.0, drop=0.6, entry="n")
    d.at("C3", ux + 4.92, uy - 3.05, 90, "Tụ lọc ADC tại chân PD2 (chân 19): pad 1 nằm trên đường ADC, khe 0.85 mm. Xa chân hơn bản trước 0.32 mm: đoạn chéo của đường SWIM (chân 18, ngay bên dưới) "
                                         "đi qua góc pad 1 ở khe 0.5 mm (trước 0.28 mm).")
    d.at("R2", ux + 6.52, uy - 3.1, -90, "R trên của cầu chia: pad 2 trên đường ADC, pad 1 lên trunk +5V.")
    d.at("TH1", ux + 8.12, uy - 3.1, 90, "NTC: pad 1 trên đường ADC, pad 2 lên via GND. Ba linh kiện của đường ADC dời 0.32 mm về E, header SWIM dời 0.1 mm (courtyard cách nhau 0.08 mm); kích thước board không đổi.")
    d.r("NTC_ADC", "U1.19", "C3.1", "R2.2", "TH1.1", why="Một đoạn thẳng 5.0 mm qua ba pad: tụ lọc gần chân nhất.")
    d.r("+5V", "R2.1", f"y={uy - 5.05}", w=0.4, why="R trên của cầu chia lên trunk +5V. Trunk đi cao hơn bản trước 0.15 mm: cách pad GND của tụ lọc và của NTC 0.53-0.58 mm, cách mép board 0.6 mm "
                                                    "(trước lần soát thứ tám: 0.38-0.43 mm tới hai pad đó, phía mép board còn 0.75 mm).")
    d.gv("C3.2", "w 1.0")
    d.gv("TH1.2", "e 1.0")
    d.zone()
    return d


def T46():
    ux, uy, trunk = 10.4, 5.7, 4.7
    sy = 17.3                                # tâm hàng nút
    yu = sy - 3.75                           # hàng pull-up, ngay trên hàng nút
    yl = yu - 1.1                            # làn ngang của đường nút 1 và nút 4
    bus = sy + 3.1                           # thanh cái +5V dọc cạnh S: cách hàng pad GND của nút 0.5 mm
    first, pitch = 6.7, 9.6                  # tâm nút 1 và bước nút: khe 1.6 mm giữa pad của hai nút kề nhau; tâm khe trùng cột pad 1 của pull-up nên ngón +5V là một đường thẳng
    xr = round(first + 3 * pitch + 4.0 + 0.7, 4)   # đoạn +5V dọc cạnh E: cách pad của nút 4 0.5 mm
    width, height = round(xr + 0.95, 4), round(bus + 0.95, 4)   # track 0.4 mm của +5V cách mép board 0.75 mm (0.5 mm tính từ dải 0.25 mm sát mép)
    xj = round(width - 2.55, 4)              # header SWIM sát cạnh E
    d = Design("T46", width, height, "879 mm2 (gợi ý 900). Chiều rộng do bốn nút xếp một hàng ở cạnh S quyết định; các nút cách nhau 9.6 mm để ngón +5V đi lên giữa chúng. "
                                     "Lần soát thứ tám: board 39.8 x 20.9 -> 40.25 x 21.35 mm để thanh cái +5V cạnh S và đoạn +5V cạnh E cách pad của nút và cách mép board 0.5 mm "
                                     "(trước: 0.3 mm tới pad, 0.25 mm tới mép, suốt 46 mm). Đợt hai: bước nút 9.3 -> 9.6 mm (board 40.25 -> 41.15 mm): ngón +5V cách pad nút 0.6 mm mỗi bên "
                                     "và đi thẳng một mạch vào pad 1 của pull-up (trước: 0.45 mm mỗi bên rồi lệch 0.15 mm sang cột pull-up, cách góc pad nút 0.42 mm).")
    stm8_west(d, ux, uy)
    stm8_east_t18(d, ux, uy, xj=xj, trunk=trunk, feed=False)
    d.routes = [route for route in d.routes if route.get("net") != "SWIM"]
    d.r("SWIM", "U1.18", f"x={round(xj - 1.25 - (trunk - 0.915), 4)}", f"se {round(trunk - 0.915, 4)}", "J2.2",
        why="Thẳng ra E phía trên bốn cột RC, chéo xuống rồi 0.4 mm thẳng vào chân header.")
    buttons = [(13, "BTN1", "SW1", "R2", "R3", "C3"), (14, "BTN2", "SW2", "R4", "R5", "C4"),
               (15, "BTN3", "SW3", "R6", "R7", "C5"), (16, "BTN4", "SW4", "R8", "R9", "C6")]
    col = ux + 4.6
    for index, (pin, net, switch, pull, series, cap) in enumerate(buttons):
        x = col + 3.0 * index
        sx = round(first + pitch * index, 4)
        xt = round(sx - 3.15, 4)             # cột pad 1 bên trái của nút = pad 2 của pull-up
        xf = round(xt - 1.65, 4)             # ngón +5V = pad 1 của pull-up
        d.at(cap, x + 0.775, uy + 2.45, 0, "Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. "
                                          "Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân.")
        d.at(series, x, uy + trunk, 90, "R nối tiếp đứng trên cột tín hiệu của nó: pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. Không track nào đi giữa hai pad.")
        d.at(pull, round(xt - 0.825, 4), yu, 0, "Pull-up nằm ngang ngay trên pad 1 bên trái của nút: pad 2 thẳng trên pad nút, pad 1 nằm trên ngón +5V đi lên từ thanh cái cạnh S.")
        d.at(switch, sx, sy, 0, "Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) quay ra mép. Khe 1.6 mm tới pad của nút bên cạnh là làn của ngón +5V.")
        rise = (0.0, 0.0, 0.2, 0.4)[index]   # đường của nút 3 và nút 4 nhích lên: bốn đường cách nhau 0.6 mm thay cho 0.4 mm của bước chân 0.65 mm
        start = [f"U1.{pin}"] + ([f"x={(0.0, 0.0, ux + 4.1, ux + 3.8)[index]}", f"ne {rise}"] if rise else [])
        d.r(net + "_IN", *start, f"x={x - 0.2}", "se 0.2", f"{cap}.1", f"{series}.2",
            why="Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. "
                "Phía trên chân 16 còn 1.3 mm trống tới đường SWIM: đường của nút 3 nhích lên 0.2 mm, của nút 4 nhích lên 0.4 mm ngay ngoài hàng pad, "
                "để ba đường dài cách nhau và cách SWIM 0.6-0.65 mm (trước lần soát thứ tám: 0.4 mm suốt 5.8 mm, phía trên còn 1.05 mm).")
        if index == 0:
            d.r(net, f"{series}.1", f"y={round(yl - 0.4, 4)}", "sw 0.4", f"x={round(xt + 0.4, 4)}", "sw 0.4", f"{pull}.2", f"{switch}.1#1",
                why="Nút 1 ở xa nhất về W: rời R nối tiếp thẳng xuống, chạy ngang ở làn trên (phía trên pull-up của nút 2, khe 0.5 mm), vát 45° rồi thẳng xuống qua pad 2 của pull-up tới pad nút.")
        elif index == 1:
            d.r(net, f"{series}.1", f"y={round(yu - 0.4, 4)}", "sw 0.4", f"{pull}.2", f"{switch}.1#1",
                why="Nút 2: xuống tới hàng pull-up, vát 45° rồi chạy ngang vào pad 2 của pull-up theo trục linh kiện; từ pad đó thẳng xuống pad nút.")
        elif index == 2:
            d.r(net, f"{series}.1", f"y={round(yl - 0.4, 4)}", "se 0.4", f"x={round(xt - 0.4, 4)}", "se 0.4", f"{pull}.2", f"{switch}.1#1",
                why="Nút 3 lệch 1.75 mm về E so với cột của nó (bước nút 9.6 mm): như nút 4, rời R nối tiếp thẳng xuống, chạy ngang 0.95 mm ở làn trên (phía trên pad 1 của pull-up, khe 0.5 mm), "
                    "vát 45° rồi thẳng xuống qua pad 2 của pull-up tới pad nút. (Với bước 9.3 mm độ lệch là 1.15 mm, vừa một đoạn chéo.)")
        else:
            d.r(net, f"{series}.1", f"y={round(yl - 0.4, 4)}", "se 0.4", f"x={round(xt - 0.4, 4)}", "se 0.4", f"{pull}.2", f"{switch}.1#1",
                why="Nút 4 ở xa nhất về E: đối xứng với nút 1, chạy ngang ở làn trên rồi xuống qua pad 2 của pull-up tới pad nút.")
        d.r(net, f"{switch}.1#1", f"{switch}.1#2", why="Hai pad 1 của nút nối nhau dưới thân nút.")
        if index:
            d.r("+5V", [xf, bus], f"{pull}.1", w=0.4,
                why="Ngón +5V: tách khỏi thanh cái cạnh S và đi MỘT ĐƯỜNG THẲNG lên pad 1 của pull-up, đúng giữa khe 1.6 mm giữa pad của hai nút kề nhau (0.6 mm mỗi bên). "
                    "Trước lần soát thứ tám: 0.3 mm bên này, 0.6 mm bên kia; sau đợt một: 0.45 mm mỗi bên rồi lệch 0.15 mm sang cột pull-up.")
        d.gv(f"{cap}.2", "s 0.975")
    d.r("+5V", "J1.1", "R2.1", f"y={round(bus - 0.4, 4)}", "se 0.4", f"x={round(xr - 0.4, 4)}", "ne 0.4", f"y={round(uy + trunk + 0.4, 4)}", "nw 0.4", "J2.1", w=0.4,
        why="+5V đi vòng ngoài thay cho đường ngang giữa chip và nút: từ chân vuông của header nguồn thẳng xuống dọc cạnh W qua pad 1 của pull-up nút 1, "
            "chạy dọc cạnh S dưới hàng pad GND của nút (thanh cái cho ba ngón; cách pad 0.5 mm, cách mép board 0.75 mm), lên dọc cạnh E (cách pad nút 4 0.5 mm) rồi vào chân 1 của header SWIM theo trục pad. "
            "Không cắt cột tín hiệu nào, không via.")
    for switch in ("SW1", "SW2", "SW3", "SW4"):
        d.gv(f"{switch}.2#1", "n 1.1")
        d.gv(f"{switch}.2#2", "n 1.1", why="Mỗi pad GND của nút một via ngay phía trên pad, dưới thân nút (hai pad cách nhau 6.3 mm).")
    d.zone()
    d.accept("Tụ và R nối tiếp của nút 2–4 cách chân MCU 3.6–9.7 mm: bốn chân PC3–PC6 cách nhau 0.65 mm, mỗi cột R cần 3.0 mm; chỉ cột đầu tiên ở sát chân.")
    d.accept("NRST và SWIM dài 31 mm: header SWIM nằm sát cạnh E của board rộng 41.15 mm.")
    d.accept("Board rộng hơn 2.2 mm và cao hơn 1.4 mm so với bản có R nối tiếp vắt ngang đường +5V: ba khe giữa các nút mở từ 0.5 lên 1.6 mm cho ngón +5V, "
             "và hàng pull-up cùng thanh cái cạnh S cần thêm chiều cao. Đổi lại không track nào đi giữa hai pad của một linh kiện và không cần via.")
    return d
