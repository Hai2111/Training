"""Đợt F: các board ESP32-S3-WROOM-1 và microSD."""
from common import Design, esp32_core, boot_button, rs485_block, SD_LANES, SD_LANES_WHY


def T21():
    mx, my = 17.3, 6.75
    d = Design("T21", 27.4, 26.6, "729 mm2 trên board (gợi ý 15x15 không khả thi: riêng thân module đã 18 x 19.5 mm trên board). Header nguồn cạnh W thẳng hàng chân 3V3; nút BOOT cạnh S ngay dưới chân IO0.")
    core = esp32_core(d, mx, my)
    d.at("J1", mx - 15.5, my - 3.99, 0, "Cạnh W; chân 1 (+3V3) cùng tung độ với chân 3V3 của module nên đường nguồn là một đoạn thẳng.")
    d.r("+3V3", "J1.1", core["vin"], w=0.5, why="Thẳng từ header tới pad tụ 10u.")
    boot_button(d, mx, my)
    d.zone()
    return d


def T23():
    mx, my = 17.3, 6.75
    d = Design("T23", 28.2, 26.6, "750 mm2 (gợi ý 15x15 không khả thi). Như T21, rộng thêm 0.8 mm ở cạnh E cho hai via của UART0.")
    core = esp32_core(d, mx, my)
    d.at("J1", mx - 15.5, my - 3.99, 0, "Cạnh W; +3V3 thẳng hàng chân 3V3 của module, rồi GND, TX, RX xuống dưới.")
    d.r("+3V3", "J1.1", core["vin"], w=0.5, why="Thẳng từ header tới pad tụ 10u.")
    d.r("UART0_TX", "U1.37", [mx + 10.2, my - 1.45], "via", [mx - 4.0, my - 1.45], [mx - 6.54, my + 1.09], "J1.3",
        why="TXD0 ở cột chân E còn header ở cạnh W: một via ngay ngoài thân module, rồi B.Cu băng dưới module tới thẳng chân xuyên lỗ của header (không cần via thứ hai).")
    d.r("UART0_RX", "U1.36", [mx + 10.2, my - 0.18], "via", [mx - 4.0, my - 0.18], [mx - 7.81, my + 3.63], "J1.4",
        why="RXD0 song song TXD0 trên B.Cu, cách 1.27 mm rồi 0.9 mm ở đoạn chéo; cả hai đi phía bắc pad GND giữa module để không cắt các via tản nhiệt.")
    boot_button(d, mx, my)
    d.zone()
    d.accept("Hai via tín hiệu (một cho TX, một cho RX): đi vòng quanh module trên F.Cu dài khoảng 70 mm và phải cắt đường IO0.")
    d.accept("Hai track B.Cu dài 17 mm cắt mặt GND dưới module theo hướng E-W; GND F.Cu dưới module và 12 via của pad giữa nối hai nửa.")
    return d


def T42():
    mx, my = 17.3, 6.75
    xj = mx + 13.75
    d = Design("T42", 33.4, 26.6, "888 mm2 (gợi ý 20x20 không khả thi). Như T21 cộng một dải 6 mm ở cạnh E cho hai connector I2C.")
    core = esp32_core(d, mx, my)
    d.at("J1", mx - 15.5, my - 3.99, 0, "Cạnh W; chân 1 (+3V3) thẳng hàng chân 3V3 của module.")
    d.r("+3V3", "J1.1", core["vin"], w=0.5, why="Thẳng từ header tới pad tụ 10u.")
    d.at("J2", xj, my - 2.0, -90, "Cạnh E, chân 1 ở trên: +3V3, GND, SDA, SCL từ trên xuống, cùng thứ tự SDA (bắc) / SCL (nam) của chân IO1/IO2.")
    d.at("J3", xj, my + 10.6, -90, "Cổng I2C thứ hai, lặp lại y hệt J2, dịch 12.6 mm xuống dưới.")
    d.at("R3", mx + 11.325, my + 7.3, 180, "Pull-up SCL nằm giữa hai connector: tâm pad 2 nằm đúng trên làn SCL chạy dọc phía W (x = mx+10.5).")
    d.at("R2", mx + 14.325, my + 7.3, 0, "Pull-up SDA: tâm pad 2 nằm đúng trên làn SDA chạy dọc phía E (x = xj+1.4); pad 1 chung nút +3V3 với R3.")
    d.r("I2C_SDA", "U1.39", [mx + 10.85, my - 3.99], [mx + 11.25, my - 3.59], [mx + 11.25, my + 1.6], [mx + 11.65, my + 2.0], "J2.3",
        why="IO1 ra E, xuống làn ngoài, vào chân 3 của J2 từ phía W. Làn SDA cách làn SCL 0.5 mm và cách pad của J2 1.5 mm (trước lần soát thứ tám: 0.25 mm với SCL suốt 4.8 mm, phía J2 còn 1.75 mm).")
    d.r("I2C_SDA", "J2.3", [xj + 1.0, my + 2.0], [xj + 1.4, my + 2.4], "R2.2", [xj + 1.4, my + 14.2], [xj + 1.0, my + 14.6], "J3.3",
        why="SDA sang J3 theo làn phía E của hai connector, qua pad pull-up; SCL đi làn phía W nên hai net không bắt chéo.")
    d.r("I2C_SCL", "U1.38", [mx + 10.1, my - 2.72], [mx + 10.5, my - 2.32], [mx + 10.5, my + 3.6], [mx + 10.9, my + 4.0], "J2.4",
        why="IO2 ra E, xuống làn trong (khe 0.5 mm tới làn SDA, 0.88 mm tới cột chân E của module), vào chân 4 của J2.")
    d.r("I2C_SCL", [mx + 10.5, my + 3.6], "R3.2", [mx + 10.5, my + 16.2], [mx + 10.9, my + 16.6], "J3.4",
        why="Làn SCL chạy tiếp xuống J3, qua pad pull-up.")
    d.r("+3V3", "J3.1", "z:R2.1", "R3.1", w=0.4,
        why="Nút +3V3 của hai pull-up lấy từ chân 1 của J3 trên F.Cu: thẳng lên khỏi chân, một đoạn chéo 0.25 mm giữa khe 2.2 mm, thẳng vào pad 1 của R2 theo trục pad, rồi sang pad 1 của R3.")
    d.r("+3V3", "J1.1", f"x={mx - 14.1}", "se 0.3", f"x={mx + 11.8}", "se 0.3", f"y={my + 10.3}", "se 0.3", "J3.1", w=0.5, layer="B.Cu",
        why="+3V3 sang cạnh E trên B.Cu: cả hai đầu là chân xuyên lỗ nên không cần via nào (vòng quanh module trên F.Cu dài hơn 55 mm). "
            "Rời chân vuông theo trục pad, hạ 0.3 mm bằng một đoạn 45° (cách via GND chung của hai tụ nguồn 0.76 mm; đi thẳng thì 0.46 mm), thẳng dưới module, vát 45°, "
            "xuống làn phía W của hai hàng chân (cách pad của J2 0.525 mm; trước lần soát thứ tám 0.325 mm, phía W trống), vát 45° rồi vào chân 1 của J3 theo trục chân.")
    d.r("+3V3", "J2.1", [mx + 12.1, my - 2.0], w=0.5, layer="B.Cu", why="Chân 1 của J2 nối ngang 1.65 mm vào làn +3V3 trên B.Cu, vuông góc với làn.")
    boot_button(d, mx, my)
    d.zone()
    d.accept("Track +3V3 trên B.Cu dài 29 mm cắt mặt GND dưới hàng chân trên của module; không via nào trên net nguồn.")
    return d


def T49():
    mx, my = 13.6, 23.55
    rot = -90
    d = Design("T49", 20.4, 33.65, "686 mm2 (gợi ý 20x20 không khả thi). Module xoay -90°: anten nhô ra cạnh E, cạnh N trống cho connector VIN, cạnh W cho header 3V3. "
                                   "Phía bắc hàng chân chia ba cột: nguồn 3V3 (E), EN (giữa), cầu chia ADC (W); không track nào đi giữa hai pad của một linh kiện.")
    core = esp32_core(d, mx, my, rot, en=False)
    P = core["P"]
    d.at("C4", *P(-10.6, -0.675), rot - 90, "Tụ lọc ADC ngay ngoài chân IO4: pad 1 cùng hàng chân 4, khe 0.63 mm; pad GND quay về W.")
    d.at("C3", 15.345, 10.58, 180, "Tụ EN nằm ngang trong cột EN, hàng thứ hai (khe 2.7 mm tới chân EN): pad 1 nằm trên đường EN, pad GND quay về W, phía trên đường VIN_ADC. "
                                   "Pad 1 lệch 0.2 mm về W so với chân EN để courtyard không chạm courtyard của tụ 10u. Cao hơn bản trước 0.32 mm (cùng R kéo EN, trunk +3V3 và header +3V3): "
                                   "hành lang giữa hàng tụ thứ nhất và tụ EN rộng 1.42 mm, đủ cho đường VIN_ADC 0.4 mm với 0.51 mm mỗi bên (trước: 1.1 mm, 0.33 / 0.38 mm).")
    d.at("R1", 16.12, 8.155, -90, "R kéo EN đứng ngay trên tụ EN, cùng cột: pad 2 nhận đường EN đi thẳng lên từ pad tụ, pad 1 nằm trên trunk +3V3.")
    d.at("R3", 11.275, 11.765, 180, "Nhánh dưới của cầu chia nằm ở cuối đường VIN_ADC, phía W cột EN: pad 1 nhận đường từ tụ lọc, pad GND quay ra xa. Cùng tung độ với đường VIN_ADC chạy giữa hành lang.")
    d.at("R2", 12.1, 9.49, -90, "Nhánh trên của cầu chia đứng ngay trên pad 1 của R3: pad 2 xuống R3, pad 1 (VIN) ở trên, cách trunk +3V3 0.69 mm.")
    d.at("J2", 11.075, 2.3, 0, "Cạnh N; chân 1 (VIN) thẳng hàng với via của VIN.")
    d.at("J1", 1.85, 7.33, 0, "Cạnh W; chân 1 (+3V3) cùng tung độ với pad 1 của R kéo EN: trunk là một đường thẳng.")
    d.r("+3V3", "J1.1", "R1.1", "x=17.19", "se 0.4", "C1.1", w=0.5,
        why="Trunk +3V3 thẳng từ header sang E, đi XUYÊN QUA pad 1 của R kéo EN, vát 45° rồi xuống tụ 10u, tụ 100n, chân 3V3. Rộng 0.5 mm suốt chiều dài: không còn chỗ thắt để lọt giữa hai pad của một điện trở.")
    d.r("EN", "U1.3", "z:C3.1", "R1.2",
        why="EN đi thẳng lên giữa tụ 100n và tụ lọc ADC, một đoạn chéo 0.2 mm, vào pad tụ EN từ phía dưới theo trục pad, rời pad thẳng lên pad 2 của R kéo. 4.9 mm, không via.")
    d.r("VIN_ADC", "U1.4", "C4.1", "y=11.965", "nw 0.2", "R3.1", w=0.4,
        why="Chân IO4 -> pad tụ lọc (thẳng) -> vát 45° -> chạy về W đúng giữa hàng tụ thứ nhất và tụ EN (khe 0.51 mm mỗi bên; trước đợt hai của lần soát thứ tám: 0.33 và 0.38 mm) "
            "-> vào pad 1 của R3 từ phía E theo trục pad. Tụ lọc nằm sát chân ADC, cầu chia ở xa hơn.")
    d.r("VIN_ADC", "R3.1", "R2.2", w=0.4, why="Từ pad R3 thẳng lên pad 2 của R2, 1.45 mm.")
    d.r("VIN", "R2.1", "x=11.075", "via", "J2.1", w=0.4,
        why="Trunk +3V3 (W -> E) và đường VIN -> IO4 (N -> S) buộc phải cắt nhau; trước đây trunk luồn giữa hai pad của R2. Nay VIN đi 6.3 mm trên B.Cu: từ chân xuyên lỗ của connector "
            "(chỗ đổi lớp sẵn có) thẳng xuống một via cạnh pad 1 của R2 (khe 0.25 mm), chui dưới trunk +3V3; via cách trunk 0.6 mm.")
    d.gv("C4.2", P(-10.6, 1.1), why="Via GND của tụ lọc ADC.")
    d.gv("C3.2", "n 1.05", why="Via GND của tụ EN, ngay phía trên pad.")
    d.gv("R3.2", "w 1.0", why="Via GND của nhánh dưới cầu chia: điểm tham chiếu của phép đo.")
    d.zone()
    d.accept("R kéo EN cách chân EN 4.4 mm (ngưỡng 3.0): nó đứng trên tụ EN, pad 1 nằm trên trunk +3V3; xa thêm 0.32 mm so với bản trước vì hành lang của đường VIN_ADC được nới.")
    d.accept("Một via trên VIN (R_VIA): VIN vượt trunk +3V3 trên B.Cu thay vì cho trunk luồn giữa hai pad của R2.")
    d.unverify("Tỉ lệ cầu chia 100k/33k và dải VIN: không có trong dataset, không kiểm.")
    return d


def T43():
    sx, yp, yh = 8.9, 11.95, 2.5
    sy = yp + 7.725
    x1 = sx - 6.875
    top = round(yp - 0.6, 4)             # mép trên của hàng pad thẻ
    d = Design("T43", 17.25, 28.6, "493 mm2 (gợi ý 400). Rộng bằng khe thẻ microSD; header ở cạnh N, khe thẻ mở ra cạnh S. "
                                   "Hàng pad của thẻ lùi xuống để mỗi đường có làn riêng giữa các linh kiện, không đường nào đi giữa hai pad của một điện trở hay tụ. "
                                   "Lần soát thứ tám: rộng thêm 0.25 mm (17.0 -> 17.25) để làn +3V3 dọc cạnh E cách chân 6 của header và cách mép board 0.5 mm (trước 0.43 / 0.35 mm); "
                                   "hai pull-up phía W dời 0.3 mm về W để làn CLK cách chúng và cách pad GND của tụ 10u 0.5 mm (trước 0.4 / 0.24 mm).")

    def X(offset):
        return round(sx + offset, 4)

    d.at("J2", sx, sy, 0, "Cạnh S: hàng pad quay về phía header, thẻ cắm vào từ mép board.")
    d.at("J1", x1, yh, 90, "Cạnh N, chân 1 ở phía W. Dịch ngang để khe giữa chân 3 và 4 nằm đúng trên pad VDD của thẻ.")
    # --- cột VDD (x = pad VDD): tụ 10u -> pad 1 của pull-up CMD -> tụ 100n -> pad VDD
    d.at("C1", X(-1.475), round(top - 5.185, 4), 180, "Tụ 10u trên cột VDD, trước pull-up CMD và tụ 100n; pad GND quay về W.")
    d.at("R1", X(0.3), round(top - 3.455, 4), 0, "Pull-up CMD nằm ngang như một bậc thang giữa cột VDD và đường CMD: cột VDD đi xuyên qua pad 1, đường CMD đi xuyên qua pad 2, cả hai theo trục pad. "
                                                 "Pad 2 cách pad CMD 2.98 mm.")
    d.at("C2", X(-1.3), round(top - 1.975, 4), 180, "Tụ 100n ngay trên pad VDD (khe 1.5 mm, chừa chỗ cho đoạn CLK quay về E); pad GND quay về W.")
    # --- cụm W: pull-up DAT1 và DAT0 đứng cạnh nhau, pad 1 trên cùng một thanh +3V3
    d.at("R3", X(-6.075), round(top - 3.075, 4), -90, "Pull-up DAT1 đứng chếch trên pad DAT1 (lệch 1.15 mm), pad 1 quay lên thanh +3V3.")
    d.at("R2", X(-4.6), round(top - 3.075, 4), -90, "Pull-up DAT0 đứng cạnh pull-up DAT1 (bước 1.475 mm); pad 2 xuống via của D0 rồi pad DAT0. Mép E của pad cách làn CLK 0.5 mm.")
    # --- cụm E: pull-up CS là bậc thang giữa đường CS và thanh +3V3 phía E; pull-up DAT2 đứng chếch trên pad DAT2
    d.at("R5", X(3.325), 6.65, 180, "Pull-up DAT3 (CS) nằm ngang: đường CS đi xuyên qua pad 2 theo trục pad, pad 1 ở cuối thanh +3V3 phía E. Nằm trên pull-up CMD và pull-up DAT2 nên cách pad DAT3 4.2 mm.")
    d.at("R4", X(3.6), round(top - 2.45, 4), -90, "Pull-up DAT2 đứng chếch trên pad DAT2 (lệch 0.825 mm về E, nhường làn cho đường CS).")
    lane, xe = 0.95, 16.3                # làn +3V3 phía bắc header và dọc cạnh E: cách pad header và cách dải 0.25 mm sát mép board 0.5 mm
    d.r("+3V3", "J1.1", [x1, lane + 0.35], [x1 + 0.35, lane], [xe - 0.4, lane], [xe, lane + 0.4], [xe, 6.25], [xe - 0.4, 6.65], "R5.1", w=0.4,
        why="+3V3 rời chân vuông theo trục pad, chạy một làn phía bắc header (giữa hàng chân và mép N, 0.5 mm mỗi bên), vòng qua đầu E của header, xuống dọc cạnh E "
            "(cách chân 6 của header 0.525 mm, cách mép board 0.75 mm) rồi sang W tới pad 1 của pull-up CS. Nó đi phía ngoài đường CS nên không cắt đường nào.")
    d.r("+3V3", [X(5.0), 6.65], f"y={round(top - 3.675, 4)}", "sw 0.4", "R4.1", w=0.4,
        why="Nhánh từ thanh +3V3 phía E xuống pad 1 của pull-up DAT2: chữ T vuông góc, vát 45°, vào pad từ phía E theo trục pad.")
    d.r("+3V3", [x1 + 6.35, lane], "C1.1", "R1.1", "C2.1", "J2.4", w=0.4,
        why="Cột VDD: tách khỏi làn bắc bằng chữ T, chui giữa chân 3 và 4 của header (khe 0.84 mm), MỘT đường thẳng xuống pad VDD: qua tụ 10u, pad 1 của pull-up CMD, tụ 100n rồi mới tới pad.")
    d.r("+3V3", "J1.1", "z:R3.1", "R2.1", w=0.4,
        why="Nhánh +3V3 phía W: từ chân vuông thẳng xuống, một đoạn chéo 1.1 mm, vào pad 1 của pull-up DAT1 từ phía trên theo trục pad, rồi sang pad 1 của pull-up DAT0: một thanh thẳng qua hai pad.")
    d.r("SD_CLK", "J1.3", "sw 1.73", f"y={round(top - 1.0, 4)}", "se 0.2", f"x={X(-2.025)}", "se 0.4", "J2.5", w=0.2,
        why="Pad CLK nằm ngay dưới pad GND của hai tụ VDD. Thay vì luồn giữa hai pad của tụ, CLK rời chân tròn của header chéo 1.73 mm sang W, xuống một làn riêng giữa cụm pull-up W và pad GND của hai tụ "
            "(cách pad pull-up DAT0 0.5 mm, cách pad GND của tụ 10u 0.5 mm; trước lần soát thứ tám: 0.4 và 0.24 mm, góc pad tụ 0.19 mm), rồi quay về E giữa pad GND của tụ 100n và hàng pad thẻ "
            "(0.6 và 0.7 mm; trước: 0.2 mm dưới via GND của tụ 100n, via đó nay nằm phía trên pad) và vào pad CLK từ phía trên theo trục pad. Dài hơn đường thẳng 5 mm.")
    d.r("SD_CMD", "J1.4", "z:R1.2", f"y={round(top - 0.85, 4)}", "sw 0.55", "J2.3",
        why="CMD xuống, một đoạn chéo 0.38 mm, đi xuyên qua pad 2 của pull-up (bậc thang với cột VDD), thẳng xuống rồi chéo 0.55 mm về pad CMD; 0.3 mm thẳng trước mép pad.")
    d.r("SD_CS", "J1.6", "y=4.1", "sw 0.3", f"x={X(2.8)}", "sw 0.3", "R5.2", f"y={round(top - 1.125, 4)}", "sw 0.825", "J2.2",
        why="CS xuống, vát 45°, đi ngang dưới header, vát 45° rồi xuống một làn riêng giữa pull-up CMD và pull-up DAT2, xuyên qua pad 2 của pull-up CS theo trục pad; cuối làn chéo 0.825 mm về pad DAT3, 0.3 mm thẳng trước mép pad.")
    d.r("SD_D2", "R4.2", "z:J2.1", w=0.2, why="Pull-up xuống pad DAT2: thẳng ra khỏi pad, một đoạn chéo 0.825 mm giữa khe, thẳng vào pad thẻ theo trục pad.")
    d.r("SD_D1", "R3.2", "z:J2.8", why="Pull-up xuống pad DAT1: thẳng ra khỏi pad, một đoạn chéo 0.85 mm giữa khe 1.85 mm, thẳng vào pad thẻ theo trục pad.")
    d.r("SD_D0", "R2.2", [X(-4.6), round(top - 1.3, 4)], "via", "layer=F.Cu", f"y={round(top - 1.0, 4)}", "se 0.775", "J2.7",
        why="Pull-up DAT0 thẳng xuống via của D0 (khe 0.25 mm tới pad), 0.3 mm thẳng, một đoạn chéo 0.775 mm rồi thẳng vào pad DAT0; đoạn chéo cách chỗ CLK quay về E 0.29 mm.")
    d.r("SD_D0", "J1.5", "layer=B.Cu", "y=3.7", "sw 0.3", "x=8.3", "sw 4.0", [X(-4.6), round(top - 1.3, 4)], w=0.25,
        why="Thứ tự chân header (CLK, CMD, D0, CS) không khớp thứ tự pad thẻ (D0, CLK, VDD, CMD, DAT3): D0 phải cắt CMD, cột VDD và CLK. Trước đây nó vòng 33 mm quanh đầu W của header rồi luồn giữa hai pad "
            "của một pull-up. Nay D0 đi 12 mm trên B.Cu: rời chân xuyên lỗ của header (chỗ đổi lớp sẵn có), sang W ngay dưới hàng chân, chéo 45° rồi xuống via cạnh pull-up của nó.")
    d.gv("C1.2", "n 1.715",
         why="Via hồi của tụ 10u phía TRÊN pad GND (khe 0.69 mm), trong khe giữa đoạn chéo của CLK (F.Cu, cách 0.53 mm) và đoạn chéo của D0 (B.Cu, cách 0.55 mm). "
             "Trước lần soát thứ chín nó nằm ngay dưới pad, cách via của tụ 100n 1.02 mm tâm - tâm: hai via GND không cùng một pad thì đứng cách nhau từ 1.6 mm. "
             "Đã cân một via chung đứng giữa hai pad (0.7 mm tới mỗi pad): bỏ, vì đảo đồng F.Cu của hai tụ khi đó chỉ còn một chỗ nối xuống mặt GND.")
    d.gv("C2.2", "n 1.075", why="Via hồi của tụ 100n ngay phía trên pad GND (khe 0.3 mm), giữa pad GND của hai tụ, cách via của tụ 10u 3.9 mm. "
                                "(Trước lần soát thứ tám nó nằm dưới pad: đoạn CLK quay về E phải lách giữa via và hàng pad thẻ, cách via 0.2 mm.)")
    d.gv("J2.6", "s 1.15", why="Pad VSS của thẻ nằm dưới đoạn CLK quay về E nên via của nó ở phía nam pad, dưới thân khe thẻ (khe 0.25 mm), như via của các pad vỏ.")
    d.gv("J2.SH#1", "e 1.2", why="Pad vỏ phía W của khe thẻ: via riêng ngay cạnh pad về phía trong khe thẻ (khe 0.4 mm), không track.")
    d.gv("J2.10", "n 1.1", why="Pad 10 (tiếp điểm công tắc phát hiện thẻ, nối GND): via ngay phía trên pad (khe 0.4 mm). Phía E của pad, cách mép pad 0.2 mm, là một dải cấm đồng rộng 0.7 mm của footprint, nên via nằm dọc theo cạnh khe thẻ, giữa hai vùng cấm.")
    d.gv("J2.SH#2", "e 1.2", why="Pad vỏ dài phía W: via ngay cạnh pad (khe 0.4 mm).")
    d.gv("J2.SH#3", "s 1.15", why="Pad vỏ ở đầu E của hàng pad: via ngay dưới pad (khe 0.25 mm), cùng vị trí với T44.")
    d.gv("J2.SH#4", "n 1.5", why="Pad vỏ ở góc SE: via ngay phía trên pad (khe 0.25 mm). Phía W của pad là vùng cấm đồng của footprint.")
    d.zone()
    d.accept("Một via trên SD_D0 (R_VIA): D0 vượt CMD, cột VDD và CLK trên B.Cu thay vì vòng quanh header và luồn giữa hai pad của một pull-up.")
    d.accept("Tụ 10u cách pad VDD 4.5 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n và pull-up CMD.")
    d.accept("Pull-up CS cách pad DAT3 4.2 mm (ngưỡng 3.0): ba pad CMD, DAT3, DAT2 cách nhau 1.1 mm, chỉ đủ chỗ cho hai điện trở đứng gần hàng pad.")
    d.accept("CLK dài hơn đường thẳng 5 mm vì đi vòng phía W pad GND của hai tụ VDD; SPI của thẻ SD ở 25 MHz không nhạy với 5 mm.")
    d.unverify("Đồng F.Cu và sáu via GND dưới thân khe thẻ (cạnh các pad vỏ, pad 10 và pad VSS): chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT. "
               "Pad 10 và SH nối GND theo dataset (đã sửa ở nhánh này), chưa đối chiếu datasheet.")
    return d


def T40():
    mx, my = 29.85, 6.75
    ux, uy = mx - 15.0, my + 5.535
    d = Design("T40", 39.95, 26.6, "1063 mm2 (gợi ý 900). Khối RS-485 của T39 đặt phía W module, ngang hàng các chân IO17/IO18/IO8; header nguồn ở góc NW trên cạnh N.")
    core = esp32_core(d, mx, my, en_feed=False)
    d.at("J1", mx - 15.4, my - 4.9, -90, "Cạnh N, sát góc NW, xa anten nhất có thể trên cạnh này; chân 1 (+3V3) ở phía E, gần đường nguồn của module.")
    d.r("+3V3", "J1.1", f"z:{core['vin']}", w=0.5,
        why="Ra khỏi chân vuông của header theo trục pad, một đoạn chéo 0.91 mm giữa khe 1.43 mm, rồi thẳng vào pad tụ 10u trên đường thẳng tụ 10u -> tụ 100n -> chân 3V3.")
    block = rs485_block(d, ux, uy, U="U2", C="C4", J="J2", RT="R2", RU="R3", RD="R4", DA="D1", DB="D2")
    d.r("+3V3", "J1.1", f"y={uy - 3.4}", "sw 0.3", f"x={ux - 6.325}", "sw 0.45", block["bias"], w=0.5,
        why="Nhánh +3V3 thứ hai từ header xuống thẳng khối RS-485: qua điểm rẽ vào VCC (dưới thân SOIC), chạy ngang phía trên IC, chéo 0.45 mm rồi 0.25 mm thẳng vào pad 1 của R bias từ phía E theo trục pad.")
    d.r("+3V3", [mx - 15.4, core["re1_at"][1]], core["re1"], w=0.4,
        why="Nhánh sang R kéo EN tách vuông góc khỏi đoạn dọc của nhánh thứ hai, thẳng 2.5 mm vào pad 1 của R theo trục pad.")
    d.r("RS485_TX", "U1.10", [mx - 9.9, my + 6.17], [mx - 10.3, my + 5.77], [mx - 10.3, my + 4.13], [mx - 10.8, my + 3.63], "U2.4",
        why="IO17 ra W, lên 2.5 mm theo làn giữa hai linh kiện rồi vào chân DI.")
    d.r("RS485_RX", "U1.11", "U2.1", why="IO18 thẳng hàng chân RO: 2 mm.")
    d.r("RS485_DE", "U1.12", f"x={ux + 1.1}", "nw 0.3", f"y={uy - 0.335}", "ne 0.3", "U2.3",
        why="IO8 nằm dưới IO18 nhưng DE nằm trên RO: DE đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad (như T38), không via.")
    d.r("RS485_DE", "U2.2", f"x={ux + 0.8}", why="RE# nối chữ T vào đoạn dọc của DE.")
    boot_button(d, mx, my)
    d.zone()
    d.accept("R_DETOUR trên RS485_DE như T38.")
    d.unverify("Header nguồn J1 nằm trên cạnh N cùng phía với anten (cách vùng cấm anten theo footprint nhưng chân header cao 8 mm ở gần anten): ảnh hưởng RF chưa đánh giá.")
    return d


def T44():
    mx, my = 17.3, 6.75
    sx, yp = mx - 6.6, my + 20.05
    sy = yp + 7.725
    d = Design("T44", 27.4, 43.45, "1191 mm2 (gợi ý 900). Như T21, kéo dài xuống dưới 16.7 mm cho khe thẻ; khe thẻ và nút BOOT cùng nằm trên cạnh S. "
                                   "Lần soát thứ tám: khối thẻ lùi xuống 0.65 mm (board 42.8 -> 43.45) để hành lang giữa hàng chân nam của module và tụ 10u đủ chỗ cho đường CD và thanh +3V3, "
                                   "mỗi thứ cách thứ bên cạnh 0.5 mm (trước: 0.35 / 0.25 / 0.25 mm trong hành lang 1.45 mm); bốn đường của bó SPI cách nhau 0.5 mm (trước 0.25 mm suốt 16 mm, phía ngoài trống).")

    def X(offset):
        return sx + offset

    def Y(offset):
        return yp + offset

    core = esp32_core(d, mx, my)
    d.at("J1", mx - 15.5, my + 13.9, 0, "Cạnh W, ngang vùng pull-up của thẻ: từ đây +3V3 lên module trên F.Cu và sang thẻ bằng 5.4 mm B.Cu.")
    d.r("+3V3", "J1.1", [mx - 15.5, my - 3.49], [mx - 15.0, my - 3.99], core["vin"], w=0.5, why="Trunk +3V3 lên dọc cạnh W tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3.")
    d.at("J2", sx, sy, 0, "Cạnh S, lệch về W để nút BOOT nằm cạnh bên phải; hàng pad quay lên module.")
    d.at("C5", X(-1.3), Y(-2.025), 180, "Tụ 100n ngay trên pad VDD (khe 0.95 mm); pad GND nằm chếch trên pad VSS, hai pad nối nhau qua vùng đổ đồng, mỗi pad có via ngay cạnh.")
    d.at("C4", X(-1.475), Y(-3.975), 180, "Tụ 10u phía trên tụ 100n: tâm pad 1 nằm đúng trên đường thẳng xuống VDD và cùng tung độ với pad 1 của ba pull-up phía E, nên thanh +3V3 của chúng vào pad này đúng trục.")
    d.at("R2", X(0.97), Y(-3.15), -90, "Pull-up CMD: gần cột tụ nhất mà courtyard không chạm tụ 10u; pad 2 lệch pad CMD 0.4 mm.")
    d.at("R6", X(2.43), Y(-3.15), -90, "Pull-up DAT3 (CS), cách pull-up CMD 1.46 mm; pad 2 lệch pad DAT3 0.76 mm.")
    d.at("R5", X(3.89), Y(-3.15), -90, "Pull-up DAT2; pad 2 lệch pad DAT2 1.12 mm. Hàng pull-up cách hàng pad thẻ 1.33 mm: vừa đủ cho đoạn chéo dài nhất này cộng 0.1 mm thẳng ở mỗi đầu.")
    d.at("R3", X(-4.075), Y(-3.15), -90, "Pull-up DAT0; pad 2 lệch pad DAT0 0.25 mm.")
    d.at("R4", X(-5.55), Y(-3.15), -90, "Pull-up DAT1; pad 2 lệch pad DAT1 0.63 mm.")
    lanes = SD_LANES
    for net, pin_number, pad_number, lane, level, pad_x in lanes:
        pin, pad = f"U1.{pin_number}", f"J2.{pad_number}"
        d.r(net, pin, f"y={my + 13.6}", f"d:{X(lane)},{Y(level - 0.4)}", [X(lane - 0.4), Y(level)], [X(pad_x + 0.4), Y(level)], [X(pad_x), Y(level - 0.4)], pad, w=0.2,
            why="Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. "
                + SD_LANES_WHY)
    d.r("SD_CD", "U1.17", [mx - 4.445, my + 13.45], [mx - 4.845, my + 13.85], [X(-6.25), Y(-6.2)], [X(-6.65), Y(-5.8)], [X(-6.65), Y(-1.525)], [X(-5.875), Y(-0.75)], "J2.9", w=0.2,
        why="CD là chân ngoài cùng phía W ở cả module lẫn thẻ: đi thẳng sang W phía trên hàng pull-up rồi xuống pad, không vào bó. "
            "Đoạn ngang cách hàng chân nam của module 0.5 mm và cách thanh +3V3 bên dưới 0.5 mm; làn dọc cách pad pull-up DAT1 0.525 mm (trước lần soát thứ tám: 0.35, 0.25 và 0.475 mm).")
    d.r("+3V3", "J1.1", f"s:{X(-4.075)},{Y(-5.1)}", "via", w=0.5, layer="B.Cu",
        why="Vùng pull-up bị đường CD và bó SPI vây kín trên F.Cu: +3V3 chui dưới đường CD bằng 5.3 mm B.Cu từ chân xuyên lỗ của header, lên lại bằng một via nằm trên thanh +3V3, cách pad pull-up 0.43 mm (không đè lên pad).")
    d.r("+3V3", "R4.1", "R3.1", [X(-4.075), Y(-5.1)], "ne 0.3", f"x={X(-0.525 - 0.4)}", "se 0.4", "C4.1", w=0.4,
        why="Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> thẳng lên điểm via -> vát 45°, vòng phía trên pad GND của tụ 10u (khe 0.5 mm; trước lần soát thứ tám 0.25 mm), vát 45° rồi 0.3 mm thẳng xuống pad 1 của tụ từ phía trên theo trục pad.")
    d.r("+3V3", "C4.1", "C5.1", "J2.4", w=0.4, why="Tụ 10u -> tụ 100n -> pad VDD, một đường thẳng.")
    d.r("+3V3", "R5.1", "R6.1", "R2.1", "C4.1", w=0.4,
        why="Thanh +3V3 của ba pull-up phía E: một đường thẳng qua tâm pad 1 của ba điện trở, vào pad 1 của tụ 10u từ phía E theo trục pad và kết thúc ở tâm pad, trên đường VDD đi dọc.")
    d.r("SD_CMD", "R2.2", "z:J2.3", w=0.2, why="Pull-up xuống pad CMD: thẳng ra khỏi pad, một đoạn chéo 0.4 mm giữa khe, thẳng vào pad thẻ theo trục pad.")
    d.r("SD_CS", "R6.2", "z:J2.2", w=0.2, why="Pull-up xuống pad DAT3: đoạn chéo 0.76 mm, song song với hai đoạn chéo bên cạnh.")
    d.r("SD_D2", "R5.2", "z:J2.1", w=0.2, why="Pull-up xuống pad DAT2: đoạn chéo 1.12 mm, 0.1 mm thẳng ở mỗi đầu.")
    d.r("SD_D0", "R3.2", "z:J2.7", w=0.2, why="Pull-up xuống pad DAT0: thẳng ra khỏi pad, một đoạn chéo 0.25 mm giữa khe, thẳng vào pad thẻ theo trục pad.")
    d.r("SD_D1", "R4.2", "z:J2.8", w=0.2, why="Pull-up xuống pad DAT1: đoạn chéo 0.63 mm.")
    d.gv("C5.2", f"x={X(-3.05)}", why="Via hồi của hai tụ, ngay cạnh pad GND của tụ 100n (khe 0.23 mm) và chếch dưới pad GND của tụ 10u (khe 0.93 mm): vùng này bị track vây kín trên F.Cu.")
    d.gv("J2.6", [X(-2.775), Y(-1.15)], why="Pad VSS của thẻ: via riêng ngay trên pad (khe 0.25 mm), lệch 0.05 mm về W để cách pad GND của tụ 100n 0.17 mm. "
                                             "Via của hai tụ cách pad này 1.13 mm; khoảng giữa pad GND của tụ 10u và pad VSS dài 2.65 mm, một via không gần được cả hai.")
    d.gv("J2.SH#1", "e 1.2", why="Pad vỏ phía W của khe thẻ: via riêng ngay cạnh pad về phía trong khe thẻ (khe 0.4 mm), không track.")
    d.gv("J2.10", "n 1.1", why="Pad 10 (tiếp điểm công tắc phát hiện thẻ, nối GND): via ngay phía trên pad (khe 0.4 mm). Phía E của pad, cách mép pad 0.2 mm, là một dải cấm đồng rộng 0.7 mm của footprint, nên via nằm dọc theo cạnh khe thẻ, giữa hai vùng cấm.")
    d.gv("J2.SH#2", "e 1.2", why="Pad vỏ dài phía W: via ngay cạnh pad (khe 0.4 mm).")
    d.gv("J2.SH#3", "s 1.15", why="Pad vỏ phía E bị bó SPI vây kín trên F.Cu: via riêng xuống mặt GND.")
    d.gv("J2.SH#4", "n 1.5", why="Pad vỏ ở góc SE: via ngay phía trên pad (khe 0.25 mm). Phía W của pad là vùng cấm đồng của footprint.")
    boot_button(d, mx, my, drop=33.6)
    d.zone()
    d.accept("Một via trên +3V3 (kèm 5.3 mm B.Cu) để vào vùng pull-up của thẻ; không via nào trên tín hiệu SPI.")
    d.accept("Tụ 10u của thẻ cách pad VDD 2.5 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.")
    d.unverify("Bó SPI và năm via GND (cạnh các pad vỏ và pad 10) nằm dưới thân khe thẻ: chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT.")
    return d
