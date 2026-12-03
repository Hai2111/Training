"""Đợt F: các board ESP32-S3-WROOM-1 và microSD."""
from common import Design, esp32_core, boot_button, rs485_block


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
    d.r("I2C_SDA", "U1.39", [mx + 10.6, my - 3.99], [mx + 11.0, my - 3.59], [mx + 11.0, my + 1.6], [mx + 11.4, my + 2.0], "J2.3",
        why="IO1 ra E, xuống làn ngoài, vào chân 3 của J2 từ phía W.")
    d.r("I2C_SDA", "J2.3", [xj + 1.0, my + 2.0], [xj + 1.4, my + 2.4], "R2.2", [xj + 1.4, my + 14.2], [xj + 1.0, my + 14.6], "J3.3",
        why="SDA sang J3 theo làn phía E của hai connector, qua pad pull-up; SCL đi làn phía W nên hai net không bắt chéo.")
    d.r("I2C_SCL", "U1.38", [mx + 10.1, my - 2.72], [mx + 10.5, my - 2.32], [mx + 10.5, my + 3.6], [mx + 10.9, my + 4.0], "J2.4",
        why="IO2 ra E, xuống làn trong (cách SDA 0.5 mm), vào chân 4 của J2.")
    d.r("I2C_SCL", [mx + 10.5, my + 3.6], "R3.2", [mx + 10.5, my + 16.2], [mx + 10.9, my + 16.6], "J3.4",
        why="Làn SCL chạy tiếp xuống J3, qua pad pull-up.")
    d.r("+3V3", "J3.1", "z:R2.1", "R3.1", w=0.4,
        why="Nút +3V3 của hai pull-up lấy từ chân 1 của J3 trên F.Cu: thẳng lên khỏi chân, một đoạn chéo 0.25 mm giữa khe 2.2 mm, thẳng vào pad 1 của R2 theo trục pad, rồi sang pad 1 của R3.")
    d.r("+3V3", "J1.1", f"x={mx + 12.0}", "se 0.3", f"y={my + 10.3}", "se 0.3", "J3.1", w=0.5, layer="B.Cu",
        why="+3V3 sang cạnh E trên B.Cu: cả hai đầu là chân xuyên lỗ nên không cần via nào (vòng quanh module trên F.Cu dài hơn 55 mm). "
            "Thẳng dưới module, vát 45°, xuống làn phía W của hai hàng chân, vát 45° rồi vào chân 1 của J3 theo trục chân.")
    d.r("+3V3", "J2.1", [mx + 12.3, my - 2.0], w=0.5, layer="B.Cu", why="Chân 1 của J2 nối ngang 1.45 mm vào làn +3V3 trên B.Cu, vuông góc với làn.")
    boot_button(d, mx, my)
    d.zone()
    d.accept("Track +3V3 trên B.Cu dài 29 mm cắt mặt GND dưới hàng chân trên của module; không via nào trên net nguồn.")
    return d


def T49():
    mx, my = 13.6, 23.55
    rot = -90
    d = Design("T49", 20.4, 33.65, "686 mm2 (gợi ý 20x20 không khả thi). Module xoay -90°: anten nhô ra cạnh E, cạnh N trống cho connector VIN, cạnh W cho header 3V3.")
    core = esp32_core(d, mx, my, rot, en=False)
    P = core["P"]
    d.at("C4", *P(-10.6, -0.675), rot - 90, "Tụ lọc ADC ngay ngoài chân IO4: pad 1 cùng hàng chân 4, khe 0.63 mm.")
    d.at("C3", *P(-12.4, -1.2), rot - 90, "Tụ EN ở cột ngoài (khe 2.4 mm tới chân EN): chỗ sát chân dành cho tụ lọc ADC. Khe giữa hai pad của nó lệch 0.25 mm so với chân IO4 và pad 1 lệch 0.365 mm so với pad 2 của R kéo EN: "
                                     "cả ba chỗ lệch (EN vào tụ, tụ lên R, VIN_ADC vào khe) đều đủ lớn để là một đoạn chéo 45° rõ ràng nằm ngoài pad, thay cho lệch 0.115 mm ngay trong pad.")
    d.at("R1", *P(-14.2, -3.165), rot - 90, "R kéo EN treo dưới đường nguồn: tâm pad 1 nằm đúng trên trunk +3V3, pad 2 thẳng hàng pad 1 của tụ EN.")
    d.at("R3", *P(-14.0, -0.125), rot - 90, "Nhánh dưới của cầu chia: tâm pad 1 cùng hàng với pad 2 của R2 trên đường VIN_ADC, pad GND quay ra xa.")
    d.at("R2", *P(-16.45, -0.95), rot, "Nhánh trên của cầu chia, nối tiếp trên đường VIN -> VIN_ADC. Trunk +3V3 chui giữa hai pad của nó.")
    d.at("J2", *P(-21.25, -0.95), 0, "Cạnh N; chân 1 (VIN) thẳng hàng với cầu chia.")
    d.at("J1", *P(-16.45, 11.75), 0, "Cạnh W; chân 1 (+3V3) thẳng hàng với khe giữa hai pad của R2.")
    d.r("+3V3", "J1.1", P(-16.45, 0.2), "w=0.3", P(-16.45, -2.1), "w=0.5", P(-16.45, -3.59), P(-16.05, -3.99), "R1.1", "C1.1", w=0.5,
        why="+3V3 phải cắt đường VIN -> IO4: thay vì via, trunk thắt còn 0.3 mm trong 2.3 mm và chui giữa hai pad của R2 (khe 0.75 mm), rồi gặp R kéo EN, tụ 10u, tụ 100n, chân 3V3.")
    d.r("EN", "U1.3", f"y={P(-10.95, 0)[1]}", "nw 0.745", "C3.1", "z:R1.2",
        why="EN đi thẳng giữa tụ 100n và tụ lọc ADC, qua khỏi pad tụ lọc mới chéo 0.745 mm sang cột của tụ EN, vào pad tụ từ phía dưới theo trục pad; "
            "rời pad tụ thẳng lên, một đoạn chéo 0.365 mm giữa khe 0.85 mm, vào pad 2 của R kéo theo trục pad. 5.7 mm, không via.")
    d.r("VIN_ADC", "U1.4", "C4.1", f"y={P(-11.375, 0)[1]}", "nw 0.25", f"y={P(-13.02, 0)[1]}", "nw 0.25", "R3.1", "w=0.4", "R2.2", w=0.25,
        why="Chân IO4 -> pad tụ lọc (thẳng) -> chéo 0.25 mm -> chui giữa hai pad của tụ EN -> chéo 0.25 mm -> thẳng vào pad 1 của R3 theo trục pad -> R2. Tụ lọc nằm sát chân ADC, cầu chia ở xa hơn.")
    d.r("VIN", "J2.1", "R2.1", w=0.4, why="Thẳng.")
    d.gv("C4.2", P(-10.6, 1.1), why="Via GND của tụ lọc ADC.")
    d.gv("C3.2", P(-12.4, 0.55), why="Via GND của tụ EN.")
    d.gv("R3.2", P(-14.0, 1.7), why="Via GND của nhánh dưới cầu chia: điểm tham chiếu của phép đo.")
    d.zone()
    d.accept("R kéo EN cách chân EN 4.2 mm (ngưỡng 3.0): nó treo trên trunk +3V3 ở ngoài tụ 10u để không chắn đường VIN_ADC.")
    d.accept("VIN_ADC rộng 0.25 mm trong 4.5 mm đầu (dataset xếp net này vào lớp power; thực tế là đường đo trở kháng cao, dòng vài chục µA).")
    d.accept("VIN_ADC chui giữa hai pad của tụ EN (khe 0.65 mm) với khe hở đúng bằng luật 0.2 mm ở mỗi bên, không còn dư.")
    d.unverify("Tỉ lệ cầu chia 100k/33k và dải VIN: không có trong dataset, không kiểm.")
    return d


def T43():
    sx, yp, yh = 8.9, 10.05, 2.5
    sy = yp + 7.725
    x1 = sx - 6.875
    run = round(yp - 2.7, 4)             # tung độ các đoạn ngang chui giữa hai pad của pull-up đứng
    d = Design("T43", 17.0, 26.7, "454 mm2 (gợi ý 400). Rộng bằng khe thẻ microSD; header ở cạnh N, khe thẻ mở ra cạnh S.")

    def X(offset):
        return round(sx + offset, 4)

    def Y(offset):
        return round(yp + offset, 4)

    d.at("J2", sx, sy, 0, "Cạnh S: hàng pad quay về phía header, thẻ cắm vào từ mép board.")
    d.at("J1", x1, yh, 90, "Cạnh N, chân 1 ở phía W. Dịch ngang để khe giữa chân 3 và 4 nằm đúng trên pad VDD của thẻ.")
    d.at("C1", X(-1.475), Y(-3.775), 180, "Tụ 10u trên đường +3V3 đi xuống VDD, trước tụ 100n; tâm pad 1 nằm đúng trên đường thẳng xuống pad VDD.")
    d.at("C2", X(-1.3), Y(-2.025), 180, "Tụ 100n ngay trên pad VDD (khe 0.95 mm); pad GND nằm chếch trên pad VSS, hai pad nối nhau qua vùng đổ đồng, mỗi pad có via ngay cạnh.")
    d.at("R3", X(-5.55), run, -90, "Pull-up DAT1 đứng chếch trên pad DAT1 (lệch 0.63 mm); đường D0 chui giữa hai pad của nó.")
    d.at("R2", X(-4.075), run - 0.825, -90, "Pull-up DAT0 đứng cao hơn pull-up DAT1 0.83 mm: tâm pad 2 nằm đúng trên đoạn ngang của D0, nên D0 vào pad từ phía W và rời pad xuống dưới, cả hai lần đúng trục pad.")
    d.at("R1", X(1.4), Y(-4.275), -90, "Pull-up CMD đứng bên phải đường CMD, phía trên đoạn ngang của CS: pad 2 nối vào đường CMD bằng một nhánh ngang 0.35 mm.")
    d.at("R4", X(3.025), run, -90, "Pull-up DAT2 đứng chếch trên pad DAT2 (lệch 0.25 mm); đường CS chui giữa hai pad của nó.")
    d.at("R5", X(4.5), run - 0.825, -90, "Pull-up DAT3 (CS): tâm pad 2 nằm đúng trên đoạn ngang của CS, CS đi xuyên qua pad theo trục pad.")
    d.r("+3V3", "J1.1", [x1, 1.45], [x1 + 0.35, 1.1], [x1 + 8.54, 1.1], [x1 + 8.89, 1.45], [x1 + 8.89, 3.9], w=0.4,
        why="+3V3 rời chân vuông theo trục pad, đi làn trong phía bắc header rồi chui xuống giữa chân 4 và 5 (khe 0.84 mm), nối chữ T vào thanh +3V3 của ba pull-up phía E.")
    d.r("+3V3", "R1.1", "y=4.2", "ne 0.3", f"x={X(4.5 - 0.3)}", "se 0.3", "R5.1", w=0.4,
        why="Thanh +3V3 phía E chạy ngang ngay dưới header: hai đầu vát 45° rồi xuống pad 1 của pull-up CMD và pull-up CS từ phía trên theo trục pad.")
    d.r("+3V3", [X(3.025), 3.9], "R4.1", w=0.4, why="Nhánh thẳng từ thanh +3V3 xuống pad 1 của pull-up DAT2, vuông góc với thanh.")
    d.r("+3V3", [x1 + 6.35, 1.1], "C1.1", "C2.1", "J2.4", w=0.4,
        why="Nhánh thứ hai chui giữa chân 3 và 4, MỘT đường thẳng xuống pad VDD: nguồn gặp tụ 10u, tụ 100n rồi mới tới pad.")
    d.r("+3V3", "J1.1", [x1, run - 1.225], [x1 + 0.4, run - 0.825], "R3.1", f"x={X(-4.075 - 0.2)}", "ne 0.2", "R2.1", w=0.4,
        why="Nhánh +3V3 phía W: xuống dọc cạnh W, vát 45°, đi ngang xuyên qua pad 1 của pull-up DAT1, vát 45° rồi lên pad 1 của pull-up DAT0 từ phía dưới theo trục pad.")
    d.r("SD_D0", "J1.5", [x1 + 10.16, 0.9], [x1 + 9.76, 0.5], [x1 - 1.05, 0.5], [x1 - 1.45, 0.9], [x1 - 1.45, run - 0.4], [x1 - 1.05, run], "R2.2", "z:J2.7",
        why="Thứ tự chân header (CLK, CMD, D0, CS) không khớp thứ tự pad thẻ (D0, CLK, CMD, DAT3): D0 đi làn ngoài phía bắc header, vòng qua đầu W, chui giữa hai pad của pull-up DAT1, "
            "vào pad 2 của pull-up DAT0 từ phía W theo trục pad, rời pad xuống dưới, một đoạn chéo 0.25 mm rồi thẳng vào pad DAT0. Không via.")
    d.r("SD_D1", "R3.2", "z:J2.8", why="Pull-up xuống pad DAT1: thẳng ra khỏi pad, một đoạn chéo 0.63 mm giữa khe 0.88 mm, thẳng vào pad thẻ theo trục pad.")
    d.r("SD_CLK", "J1.3", [X(-1.795), 4.0], [X(-1.325), 4.47], [X(-1.325), Y(-1.35)], "sw 0.3", "J2.5", w=0.2,
        why="CLK xuống, chéo 0.47 mm sang hành lang giữa hai pad của tụ 10u và tụ 100n, rồi chéo 0.3 mm về pad CLK nằm giữa VSS và VDD. Hai tụ cùng có tâm pad 1 trên đường VDD nên khe chung giữa "
            "pad 1 của tụ 10u và pad GND của tụ 100n rộng đúng 0.6 mm: CLK 0.2 mm đi chính giữa, khe hở 0.2 mm mỗi bên.")
    d.r("SD_CMD", "J1.4", "y=3.7", "sw 0.17", "J2.3",
        why="CMD xuống, một đoạn chéo 0.17 mm (bước chân header 2.54 mm, hai pad thẻ cách nhau 2.2 mm) rồi thẳng xuống pad CMD.")
    d.r("SD_CMD", [X(0.575), Y(-3.45)], "R1.2", why="Nhánh ngang 0.35 mm từ đường CMD vào pad 2 của pull-up theo trục pad.")
    d.r("SD_CS", "J1.6", f"y={run - 0.3}", "sw 0.3", "R5.2", f"x={X(1.675 + 0.3)}", "sw 0.3", "J2.2",
        why="CS xuống dọc cạnh E, vát 45°, đi ngang xuyên qua pad 2 của pull-up CS rồi chui giữa hai pad của pull-up DAT2, vát 45° và thẳng xuống pad DAT3.")
    d.r("SD_D2", "R4.2", "z:J2.1", w=0.2, why="Pull-up xuống pad DAT2: thẳng ra khỏi pad, một đoạn chéo 0.25 mm giữa khe, thẳng vào pad thẻ theo trục pad.")
    d.gv("C1.2", "n 1.25", why="Via hồi của tụ 10u, ngay phía trên pad GND.")
    d.gv("C2.2", [X(-3.05), Y(-1.3)], why="Via hồi chung của tụ 100n và pad VSS của thẻ: nằm chếch giữa pad GND của tụ (khe 0.28 mm) và pad VSS (khe 0.40 mm), cách đường D0 0.38 mm.")
    d.gv("J2.SH#1", "e 1.2", why="Pad vỏ phía W của khe thẻ: via riêng ngay cạnh pad về phía trong khe thẻ (khe 0.4 mm), không track.")
    d.gv("J2.10", "n 1.1", why="Pad 10 (tiếp điểm công tắc phát hiện thẻ, nối GND): via ngay phía trên pad (khe 0.4 mm). Phía E của pad, cách mép pad 0.2 mm, là một dải cấm đồng rộng 0.7 mm của footprint, nên via nằm dọc theo cạnh khe thẻ, giữa hai vùng cấm.")
    d.gv("J2.SH#2", "e 1.2", why="Pad vỏ dài phía W: via ngay cạnh pad (khe 0.4 mm).")
    d.gv("J2.SH#3", "s 1.15", why="Pad vỏ ở đầu E của hàng pad: via ngay dưới pad (khe 0.25 mm), cùng vị trí với T44.")
    d.gv("J2.SH#4", "n 1.5", why="Pad vỏ ở góc SE: via ngay phía trên pad (khe 0.25 mm). Phía W của pad là vùng cấm đồng của footprint.")
    d.zone()
    d.accept("Tụ 10u cách pad VDD 2.4 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.")
    d.accept("CLK 0.2 mm đi giữa pad 1 của tụ 10u và pad GND của tụ 100n với khe hở đúng bằng luật 0.2 mm ở mỗi bên, không còn dư: "
             "đổi lại đường VDD đi thẳng qua tâm pad của cả hai tụ.")
    d.unverify("Đồng F.Cu và năm via GND dưới thân khe thẻ (cạnh các pad vỏ và pad 10): chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT. "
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
    sx, yp = mx - 6.6, my + 19.4
    sy = yp + 7.725
    d = Design("T44", 27.4, 42.8, "1173 mm2 (gợi ý 900). Như T21, kéo dài xuống dưới 16 mm cho khe thẻ; khe thẻ và nút BOOT cùng nằm trên cạnh S.")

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
    lanes = [("SD_CS", "U1.18", "J2.2", 5.2, 1.9, 1.675), ("SD_CMD", "U1.19", "J2.3", 5.65, 2.35, 0.575),
             ("SD_CLK", "U1.20", "J2.5", 6.1, 2.8, -1.625), ("SD_D0", "U1.21", "J2.7", 6.55, 3.25, -3.825)]
    for net, pin, pad, lane, level, pad_x in lanes:
        d.r(net, pin, f"y={my + 13.6}", f"d:{X(lane)},{Y(level - 0.4)}", [X(lane - 0.4), Y(level)], [X(pad_x + 0.4), Y(level)], [X(pad_x), Y(level - 0.4)], pad, w=0.2,
            why="Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via.")
    d.r("SD_CD", "U1.17", [mx - 4.445, my + 13.4], [mx - 4.745, my + 13.7], [X(-6.2), Y(-5.7)], [X(-6.6), Y(-5.3)], [X(-6.6), Y(-1.475)], [X(-5.875), Y(-0.75)], "J2.9", w=0.2,
        why="CD là chân ngoài cùng phía W ở cả module lẫn thẻ: đi thẳng sang W phía trên hàng pull-up rồi xuống pad, không vào bó.")
    d.r("+3V3", "J1.1", f"s:{X(-4.075)},{Y(-4.85)}", "via", w=0.5, layer="B.Cu",
        why="Vùng pull-up bị đường CD và bó SPI vây kín trên F.Cu: +3V3 chui dưới đường CD bằng 4.9 mm B.Cu từ chân xuyên lỗ của header, lên lại bằng một via nằm trên thanh +3V3, cách pad pull-up 0.18 mm (không đè lên pad).")
    d.r("+3V3", "R4.1", "R3.1", [X(-4.075), Y(-4.85)], "ne 0.3", f"x={X(-0.525 - 0.2)}", "se 0.2", "C4.1", w=0.4,
        why="Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> thẳng lên điểm via -> vát 45°, vòng phía trên pad GND của tụ 10u (khe 0.25 mm), vát 45° rồi 0.25 mm thẳng xuống pad 1 của tụ từ phía trên theo trục pad.")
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
    boot_button(d, mx, my, drop=32.95)
    d.zone()
    d.accept("Một via trên +3V3 (kèm 5.4 mm B.Cu) để vào vùng pull-up của thẻ; không via nào trên tín hiệu SPI.")
    d.accept("Tụ 10u của thẻ cách pad VDD 2.5 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.")
    d.unverify("Bó SPI và năm via GND (cạnh các pad vỏ và pad 10) nằm dưới thân khe thẻ: chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT.")
    return d
