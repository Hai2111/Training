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
    d.r("+3V3", "J3.1", "s:R2.1", "R3.1", w=0.4, why="Nút +3V3 của hai pull-up lấy từ chân 1 của J3 trên F.Cu.")
    d.r("+3V3", "J1.1", "s:J2.1", w=0.5, layer="B.Cu",
        why="+3V3 sang cạnh E: cả hai đầu là chân xuyên lỗ nên track B.Cu thẳng dưới module không cần via nào. Vòng quanh module trên F.Cu dài hơn 55 mm.")
    d.r("+3V3", "J2.1", [mx + 12.3, my - 0.55], [mx + 12.3, my + 9.15], "J3.1", w=0.5, layer="B.Cu", why="+3V3 từ J2 sang J3 trên B.Cu, phía W của hàng chân.")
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
    d.at("C3", *P(-12.4, -1.565), rot - 90, "Tụ EN ở cột ngoài (khe 2.4 mm tới chân EN): chỗ sát chân dành cho tụ lọc ADC. Tâm pad 1 thẳng hàng tuyệt đối với pad 2 của R kéo EN.")
    d.at("R1", *P(-14.2, -3.165), rot - 90, "R kéo EN treo dưới đường nguồn: tâm pad 1 nằm đúng trên trunk +3V3, pad 2 thẳng hàng pad 1 của tụ EN.")
    d.at("R3", *P(-14.0, -0.125), rot - 90, "Nhánh dưới của cầu chia: tâm pad 1 cùng hàng với pad 2 của R2 trên đường VIN_ADC, pad GND quay ra xa.")
    d.at("R2", *P(-16.45, -0.95), rot, "Nhánh trên của cầu chia, nối tiếp trên đường VIN -> VIN_ADC. Trunk +3V3 chui giữa hai pad của nó.")
    d.at("J2", *P(-21.25, -0.95), 0, "Cạnh N; chân 1 (VIN) thẳng hàng với cầu chia.")
    d.at("J1", *P(-16.45, 11.75), 0, "Cạnh W; chân 1 (+3V3) thẳng hàng với khe giữa hai pad của R2.")
    d.r("+3V3", "J1.1", P(-16.45, 0.2), "w=0.3", P(-16.45, -2.1), "w=0.5", P(-16.45, -3.59), P(-16.05, -3.99), "R1.1", "C1.1", w=0.5,
        why="+3V3 phải cắt đường VIN -> IO4: thay vì via, trunk thắt còn 0.3 mm trong 2.3 mm và chui giữa hai pad của R2 (khe 0.75 mm), rồi gặp R kéo EN, tụ 10u, tụ 100n, chân 3V3.")
    d.r("EN", "U1.3", "s:C3.1", "R1.2", why="EN đi giữa tụ 100n và tụ lọc ADC ra cột ngoài: tụ EN rồi R kéo, 5.5 mm, không via.")
    d.r("VIN_ADC", "U1.4", "C4.1", f"d:{P(-12.4, -1.565)[0]},{P(-12.4, -1.565)[1]}", P(-13.385, -1.565), "w=0.4", "R3.1", "R2.2", w=0.25,
        why="Chân IO4 -> pad tụ lọc -> chui giữa hai pad của tụ EN -> nút cầu chia. Tụ lọc nằm sát chân ADC, cầu chia ở xa hơn.")
    d.r("VIN", "J2.1", "R2.1", w=0.4, why="Thẳng.")
    d.gv("C4.2", P(-10.6, 1.1), w=0.3, why="Via GND của tụ lọc ADC.")
    d.gv("C3.2", P(-12.4, 0.2), w=0.3, why="Via GND của tụ EN.")
    d.gv("R3.2", P(-14.0, 1.7), w=0.3, why="Via GND của nhánh dưới cầu chia: điểm tham chiếu của phép đo.")
    d.zone()
    d.accept("R kéo EN cách chân EN 4.2 mm (ngưỡng 3.0): nó treo trên trunk +3V3 ở ngoài tụ 10u để không chắn đường VIN_ADC.")
    d.accept("VIN_ADC rộng 0.25 mm trong 4.5 mm đầu (dataset xếp net này vào lớp power; thực tế là đường đo trở kháng cao, dòng vài chục µA).")
    d.accept("VIN_ADC chui giữa hai pad của tụ EN (khe 0.65 mm) với khe hở đúng bằng luật 0.2 mm ở mỗi bên, không còn dư.")
    d.unverify("Tỉ lệ cầu chia 100k/33k và dải VIN: không có trong dataset, không kiểm.")
    return d


def T43():
    sx, yp, yh = 8.9, 9.45, 2.5
    sy = yp + 7.725
    x1 = sx - 6.875
    d = Design("T43", 17.0, 26.1, "444 mm2 (gợi ý 400). Rộng bằng khe thẻ microSD; header ở cạnh N, khe thẻ mở ra cạnh S.")

    def X(offset):
        return sx + offset

    def Y(offset):
        return yp + offset

    d.at("J2", sx, sy, 0, "Cạnh S: hàng pad quay về phía header, thẻ cắm vào từ mép board.")
    d.at("J1", x1, yh, 90, "Cạnh N, chân 1 ở phía W. Dịch ngang để khe giữa chân 3 và 4 nằm đúng trên pad VDD của thẻ.")
    d.at("C1", X(-1.475), Y(-3.65), 180, "Tụ 10u trên đường +3V3 đi xuống VDD, trước tụ 100n; tâm pad 1 nằm đúng trên đường thẳng xuống pad VDD.")
    d.at("C2", X(-1.3), Y(-1.9), 180, "Tụ 100n ngay trên pad VDD (khe 0.83 mm); pad GND nằm trên pad VSS.")
    d.at("R2", X(-3.95), Y(-2.7), -90, "Pull-up DAT0 đứng ngay trên pad DAT0, pad 2 quay xuống.")
    d.at("R3", X(-5.45), Y(-2.7), -90, "Pull-up DAT1; đường D0 chui giữa hai pad của nó.")
    d.at("R1", X(1.65), Y(-2.7), -90, "Pull-up CMD đứng ngay cạnh đường CMD.")
    d.at("R5", X(3.15), Y(-2.7), -90, "Pull-up DAT3 (CS).")
    d.at("R4", X(4.65), Y(-2.7), -90, "Pull-up DAT2; đường CS chui giữa hai pad của nó.")
    d.r("+3V3", "J1.1", [x1, 1.55], [x1 + 0.4, 1.15], [x1 + 8.49, 1.15], [x1 + 8.89, 1.55], [x1 + 8.89, Y(-3.525)], w=0.4,
        why="+3V3 đi làn trong phía bắc header rồi chui xuống giữa chân 4 và 5 (khe 0.84 mm): đưa nguồn vào ô giữa CMD và CS cho ba pull-up phía E mà không cắt tín hiệu nào.")
    d.r("+3V3", [x1 + 6.35, 1.15], [X(-0.525), Y(-3.65)], "C2.1", "J2.4", w=0.4,
        why="Nhánh thứ hai chui giữa chân 3 và 4, thẳng xuống pad VDD: nguồn gặp tụ 10u, tụ 100n rồi mới tới pad.")
    d.r("+3V3", "R1.1", "R5.1", "R4.1", w=0.4, why="Thanh +3V3 của ba pull-up phía E.")
    d.r("+3V3", "J1.1", [x1, Y(-3.925)], [x1 + 0.4, Y(-3.525)], "R3.1", "R2.1", w=0.4, why="Nhánh +3V3 phía W cho pull-up DAT1 và DAT0.")
    d.r("SD_D0", "J1.5", [x1 + 10.16, 0.9], [x1 + 9.76, 0.5], [x1 - 1.05, 0.5], [x1 - 1.45, 0.9], [x1 - 1.45, Y(-3.1)], [x1 - 1.05, Y(-2.7)], [X(-4.775), Y(-2.7)], "R2.2", "d:J2.7",
        why="Thứ tự chân header (CLK, CMD, D0, CS) không khớp thứ tự pad thẻ (D0, CLK, CMD, DAT3): D0 đi làn ngoài phía bắc header, vòng qua đầu W, chui giữa hai pad của pull-up DAT1 rồi tới pad DAT0. Không via.")
    d.r("SD_D1", "R3.2", "d:J2.8", why="Pull-up xuống pad DAT1.")
    d.r("SD_CLK", "J1.3", [X(-1.795), 4.4], [X(-1.325), 4.87], [X(-1.325), Y(-1.3)], "d:J2.5", w=0.2,
        why="CLK thẳng xuống, chui giữa hai pad của tụ 10u và tụ 100n tới pad CLK nằm giữa VSS và VDD. Hai tụ cùng có tâm pad 1 trên đường VDD nên khe chung giữa "
            "pad 1 của tụ 10u và pad GND của tụ 100n rộng đúng 0.6 mm: CLK 0.2 mm đi chính giữa, khe hở 0.2 mm mỗi bên, thay vì lượn thêm một bậc giữa hai tụ.")
    d.r("SD_CMD", "J1.4", [X(0.745), Y(-1.875)], "s:J2.3", why="Thẳng xuống pad CMD.")
    d.r("SD_CMD", [X(0.745), Y(-1.875)], "R1.2", why="Nhánh 0.9 mm sang pad pull-up.")
    d.r("SD_CS", "J1.6", [X(5.825), Y(-3.2)], [X(5.325), Y(-2.7)], [X(3.975), Y(-2.7)], "R5.2", "d:J2.2",
        why="CS xuống phía E, chui giữa hai pad của pull-up DAT2, qua pad pull-up DAT3 rồi chéo vào pad DAT3.")
    d.r("SD_D2", "R4.2", "d:J2.1", w=0.2, why="Pull-up xuống pad DAT2.")
    d.r("GND", "J2.6", "s:C2.2", w=0.3, why="Pad VSS lên pad GND của tụ 100n: vòng decoupling 2 mm.")
    d.r("GND", "C1.2", "s:C2.2", w=0.4, why="Pad GND của hai tụ nối nhau.")
    d.gv("C1.2", f"d:{X(-2.8)},{Y(-4.9)}", w=0.4, why="Via hồi của hai tụ.")
    d.zone()
    d.accept("Tụ 10u cách pad VDD 2.3 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.")
    d.accept("CLK 0.2 mm đi giữa pad 1 của tụ 10u và pad GND của tụ 100n với khe hở đúng bằng luật 0.2 mm ở mỗi bên, không còn dư: "
             "đổi lại CLK chỉ gập hai lần và đường VDD đi qua tâm pad của cả hai tụ.")
    d.unverify("Đồng F.Cu dưới thân khe thẻ: chỉ tránh các vùng cấm có trong footprint KiCad, chưa đối chiếu bản vẽ Hirose DM3AT. Pad 10 và SH nối GND theo dataset (đã sửa ở nhánh này), chưa đối chiếu datasheet.")
    return d


def T40():
    mx, my = 29.1, 6.75
    ux, uy = mx - 15.0, my + 5.535
    d = Design("T40", 39.2, 26.6, "1043 mm2 (gợi ý 900). Khối RS-485 của T39 đặt phía W module, ngang hàng các chân IO17/IO18/IO8; header nguồn ở góc NW trên cạnh N.")
    core = esp32_core(d, mx, my)
    d.at("J1", mx - 15.2, my - 4.9, -90, "Cạnh N, sát góc NW, xa anten nhất có thể trên cạnh này; chân 1 (+3V3) ở phía E, gần đường nguồn của module.")
    d.r("+3V3", "J1.1", f"d:{core['vin']}", w=0.5, why="Chéo 0.9 mm xuống đường thẳng tụ 10u -> tụ 100n -> chân 3V3.")
    block = rs485_block(d, ux, uy, U="U2", C="C4", J="J2", RT="R2", RU="R3", RD="R4", DA="D1", DB="D2")
    d.r("+3V3", "J1.1", f"y={my + 1.935}", "sw 0.5", f"x={block['bias_x']}", f"d:{block['bias']}", w=0.5,
        why="Nhánh +3V3 thứ hai từ header xuống thẳng khối RS-485: qua điểm rẽ vào VCC (dưới thân SOIC) rồi tới R bias.")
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
    d.at("C5", X(-1.3), Y(-1.9), 180, "Tụ 100n ngay trên pad VDD (khe 0.83 mm); pad GND nằm trên pad VSS.")
    d.at("C4", X(-1.475), Y(-3.65), 180, "Tụ 10u phía trên tụ 100n, tâm pad 1 nằm đúng trên đường thẳng xuống VDD.")
    d.at("R2", X(1.1), Y(-2.7), -90, "Pull-up CMD đứng ngay trên pad CMD.")
    d.at("R6", X(2.6), Y(-2.7), -90, "Pull-up DAT3 (CS).")
    d.at("R5", X(4.1), Y(-2.7), -90, "Pull-up DAT2.")
    d.at("R3", X(-3.95), Y(-2.7), -90, "Pull-up DAT0 đứng ngay trên pad DAT0.")
    d.at("R4", X(-5.45), Y(-2.7), -90, "Pull-up DAT1.")
    lanes = [("SD_CS", "U1.18", "J2.2", 5.2, 1.9, 1.675), ("SD_CMD", "U1.19", "J2.3", 5.65, 2.35, 0.575),
             ("SD_CLK", "U1.20", "J2.5", 6.1, 2.8, -1.625), ("SD_D0", "U1.21", "J2.7", 6.55, 3.25, -3.825)]
    for net, pin, pad, lane, level, pad_x in lanes:
        d.r(net, pin, f"y={my + 13.6}", f"d:{X(lane)},{Y(level - 0.4)}", [X(lane - 0.4), Y(level)], [X(pad_x + 0.4), Y(level)], [X(pad_x), Y(level - 0.4)], pad, w=0.2,
            why="Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via.")
    d.r("SD_CD", "U1.17", [mx - 4.445, my + 13.55], [mx - 4.845, my + 13.95], [X(-6.2), Y(-5.45)], [X(-6.6), Y(-5.05)], [X(-6.6), Y(-1.475)], [X(-5.875), Y(-0.75)], "J2.9", w=0.2,
        why="CD là chân ngoài cùng phía W ở cả module lẫn thẻ: đi thẳng sang W phía trên hàng pull-up rồi xuống pad, không vào bó.")
    d.r("+3V3", "J1.1", f"s:{X(-3.95)},{Y(-4.4)}", "via", w=0.5, layer="B.Cu",
        why="Vùng pull-up bị đường CD và bó SPI vây kín trên F.Cu: +3V3 chui dưới đường CD bằng 5.4 mm B.Cu từ chân xuyên lỗ của header, lên lại bằng một via nằm trên thanh +3V3, cách pad pull-up 0.18 mm (không đè lên pad).")
    d.r("+3V3", "R4.1", "R3.1", [X(-3.95), Y(-4.4)], [X(-3.55), Y(-4.8)], [X(-0.925), Y(-4.8)], [X(-0.525), Y(-4.4)], "C4.1", w=0.4,
        why="Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> lên điểm via -> vòng phía trên pad GND của tụ 10u rồi xuống pad 1 của nó.")
    d.r("+3V3", "C4.1", "C5.1", "J2.4", w=0.4, why="Tụ 10u -> tụ 100n -> pad VDD, một đường thẳng.")
    d.r("+3V3", "C4.1", "s:R2.1", "R6.1", "R5.1", w=0.4, why="Thanh +3V3 của ba pull-up phía E, xuất phát từ tâm pad tụ 10u.")
    d.r("SD_CMD", "R2.2", "d:J2.3", w=0.2, why="Pull-up xuống pad CMD.")
    d.r("SD_CS", "R6.2", "d:J2.2", w=0.2, why="Pull-up xuống pad DAT3.")
    d.r("SD_D2", "R5.2", "d:J2.1", w=0.2, why="Pull-up xuống pad DAT2.")
    d.r("SD_D0", "R3.2", "d:J2.7", w=0.2, why="Pull-up xuống pad DAT0: lệch 0.125 mm ngay trong pad điện trở, rồi thẳng theo trục pad thẻ.")
    d.r("SD_D1", "R4.2", "d:J2.8", w=0.2, why="Pull-up xuống pad DAT1.")
    d.r("GND", "J2.6", "s:C5.2", w=0.3, why="Pad VSS lên pad GND của tụ 100n.")
    d.r("GND", "C4.2", "s:C5.2", w=0.4, why="Pad GND của hai tụ nối nhau.")
    d.gv("C4.2", f"d:{X(-3.1)},{Y(-2.6)}", w=0.4, why="Via hồi của hai tụ và pad VSS: vùng này bị track vây kín trên F.Cu.")
    d.gv("J2.SH#3", "s 1.15", w=0.4, why="Pad vỏ phía E bị bó SPI vây kín trên F.Cu: via riêng xuống mặt GND.")
    boot_button(d, mx, my, drop=32.95)
    d.zone()
    d.accept("Một via trên +3V3 (kèm 5.4 mm B.Cu) để vào vùng pull-up của thẻ; không via nào trên tín hiệu SPI.")
    d.accept("Tụ 10u của thẻ cách pad VDD 2.3 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.")
    d.unverify("Bó SPI và một via GND nằm dưới thân khe thẻ: chỉ tránh các vùng cấm có trong footprint KiCad, chưa đối chiếu bản vẽ Hirose DM3AT.")
    return d
