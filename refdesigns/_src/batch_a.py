"""Đợt A: các topology nhỏ không có MCU."""
from common import Design, usb_power, ldo_ap2112, ldo_ams1117


def T02():
    d = Design("T02", 13, 13, "Như T01 (13x13) cộng TVS ở góc phải dưới connector; gợi ý 15x15.")
    usb_power(d, 6.5, tvs="D1")
    d.zone()
    d.accept("R_DETOUR trên VBUS: tuyến nối hai pad VBUS vòng dưới điện trở CC, đổi lấy không via.")
    return d


def T04():
    d = Design("T04", 15.5, 7.4, "115 mm2; gợi ý 10x10 không chứa nổi JST + SMA + 0805 (courtyard 72 mm2 chưa kể hành lang).")
    d.at("J1", 3.5, 2.7, -90, "Cạnh W; chân 1 (VIN) ở trên, thẳng hàng với diode.")
    d.at("D1", 9.4, 2.7, 180, "Schottky nối tiếp ngay sau connector: anode quay về J1, cathode quay về tụ.")
    d.at("C1", 14.1, 3.65, -90, "Tụ bulk sau diode, pad 1 cùng tung độ cathode; khe 0.73 mm.")
    d.r("VIN", "J1.1", "D1.2", w=0.8, why="Thẳng, 0.8 mm.")
    d.r("+5V", "D1.1", "C1.1", w=0.8, why="Thẳng vào tụ.")
    d.gv("C1.2", "s 1.05", w=0.5)
    d.r("GND", "J1.2", "e 1.2", "se 0.95", "x=14.1", w=0.6,
        why="Đường hồi chạy song song ngay dưới đường đi (vòng dòng hẹp) và kết thúc ở via của tụ, thẳng dưới pad GND: chân JST cách nhau 2.0 mm còn pad 0805 cách nhau 1.9 mm, "
            "nên đi thẳng vào pad sẽ lệch trục 0.1 mm; vào qua via thì pad tụ chỉ có một track, đúng trục.")
    d.zone()
    d.unverify("Topology T04 không có connector ra cho +5V.")
    return d


def T05():
    d = Design("T05", 13.0, 7.8, "101 mm2 (gợi ý 100).")
    d.at("J1", 3.5, 2.7, -90, "Cạnh W; VIN ở trên.")
    d.at("Q1", 8.0, 2.7, 180, "P-MOS chống ngược: xoay 180° để D quay về nguồn vào, S và G quay về phía tải.")
    d.at("C1", 11.5, 2.7, -90, "Tụ sau MOSFET, pad 1 cùng tung độ chân S; khe 1.1 mm.")
    d.at("R1", 8.9375, 5.9, -90, "R kéo gate xuống GND ngay dưới chân G; khe 0.73 mm (tham chiếu 0.53–1.08).")
    d.r("VIN", "J1.1", "Q1.3", w=0.6, why="Thẳng vào D.")
    d.r("+5V", "Q1.2", "C1.1", w=0.6, why="S thẳng vào tụ.")
    d.r("PMOS_G", "Q1.1", "R1.1", why="Thẳng xuống, 1.1 mm.")
    d.r("GND", "J1.2", "x=4.75", "se 2.025", "R1.2", w=0.5,
        why="GND của connector tới chân dưới của R gate: rời pad ô-van theo trục dài của pad (0.38 mm thẳng sau mép pad), một đoạn chéo 2.0 mm, rồi thẳng vào pad điện trở theo trục pad.")
    d.gv("C1.2", "s 1.05", w=0.5)
    d.zone()
    d.unverify("Topology T05 không có connector ra cho +5V.")
    return d


def T07():
    d = Design("T07", 15.8, 7.0, "111 mm2 (gợi ý 225). Một hàng thẳng: vào, C, FB, C, ra.")
    d.at("J1", 1.9, 2.5, 0, "Cạnh W.")
    d.at("C1", 4.9, 3.45, -90, "Tụ đầu vào của bộ lọc pi, pad 1 nằm trên đường nguồn.")
    d.at("FB1", 7.9, 2.5, 0, "Ferrite nối tiếp, thẳng hàng với hai chân nguồn.")
    d.at("C2", 10.9, 3.45, -90, "Tụ đầu ra của bộ lọc pi.")
    d.at("J2", 13.9, 2.5, 0, "Cạnh E, cùng tung độ với J1.")
    d.r("+5V", "J1.1", "C1.1", "FB1.1", w=0.5, why="Thẳng: header -> pad tụ -> ferrite.")
    d.r("+5V_F", "FB1.2", "C2.1", "J2.1", w=0.5, why="Thẳng: ferrite -> pad tụ -> header ra.")
    d.r("GND", "C1.2", "z:J1.2", w=0.5, why="Tụ vào về GND của header vào: ra khỏi pad theo trục pad, một đoạn chéo 0.64 mm giữa khe, thẳng vào chân header.")
    d.r("GND", "C2.2", "z:J2.2", w=0.5, why="Tụ ra về GND của header ra, đối xứng.")
    d.gv("C1.2", "s 1.05", w=0.5)
    d.gv("C2.2", "s 1.05", w=0.5)
    d.zone()
    d.unverify("GND hai phía bộ lọc chung một mặt đồng: tách nhiễu vi sai, không tách nhiễu đồng pha.")
    return d


def T08():
    d = Design("T08", 8.8, 7.0, "62 mm2 (gợi ý 100).")
    d.at("J1", 1.9, 2.5, 0, "Cạnh W.")
    d.at("C1", 4.9, 3.45, -90, "Tụ bulk sát chân vào, pad 1 trên đường nguồn; khe 1.43 mm.")
    d.at("C2", 7.4, 3.275, -90, "Tụ 100n tiếp sau trên cùng đường nguồn.")
    d.r("+3V3", "J1.1", "C1.1", "C2.1", w=0.5, why="Thẳng qua hai pad tụ.")
    d.r("GND", "C1.2", "z:J1.2", w=0.5, why="Về chân GND của header: ra khỏi pad theo trục pad, một đoạn chéo 0.64 mm giữa khe, thẳng vào chân header.")
    d.r("GND", "C2.2", "z:C1.2", w=0.4, why="Hai pad GND nối nhau; pad 0603 và 0805 lệch nhau 0.35 mm, đoạn chéo nằm giữa khe 1.3 mm giữa hai pad.")
    d.gv("C1.2", "s 1.05", w=0.5)
    d.zone()
    d.unverify("Topology T08 không có tải: +3V3 chỉ tới hai tụ.")
    return d


def T11():
    d = Design("T11", 12.5, 7.5, "94 mm2 (gợi ý 225). T10 cộng hàng RC của EN phía dưới.")
    d.at("J1", 1.9, 2.55, 0, "Cạnh W; chân 1 cùng tung độ chân VIN.")
    ldo_ap2112(d, 8.0, 3.5, en_tie=False)
    d.at("R1", 5.2, 6.4, 0, "R nạp EN: pad 2 quay về nút EN; sát courtyard của header (khe 0.05 mm) nên không dịch về W được nữa.")
    d.at("C3", 8.2, 6.4, 0, "Tụ trễ EN: pad 1 chếch dưới chân EN (lệch 0.56 mm về E, khe 1.18 mm).")
    d.r("+5V", "J1.1", "C1.1", "U1.1", w=0.5, why="Header -> pad tụ -> VIN.")
    d.r("+5V", [3.4, 2.55], "y=6.15", "se 0.25", "R1.1", w=0.4,
        why="Nhánh xuống R nạp EN, đi ngoài tụ vào và via của nó, vát 45° rồi vào pad từ phía W theo trục pad (0.33 mm thẳng trước mép pad).")
    d.r("EN_LDO", "R1.2", "C3.1", why="Nút EN: R và C nối thẳng theo trục hai pad.")
    d.r("EN_LDO", "U1.3", "z:C3.1",
        why="Chân EN xuống pad tụ: thẳng ra khỏi pad chân IC, một đoạn chéo 0.56 mm giữa khe 1.18 mm, thẳng vào pad tụ từ phía trên theo trục pad. "
            "Nút EN nằm trong pad tụ, không có chữ T sát mép pad.")
    d.gv("C3.2", "e 1.05")
    d.zone()
    d.unverify("Topology T11 không có connector ra cho +3V3.")
    return d


def T12():
    d = Design("T12", 22.25, 9.4, "209 mm2 (gợi ý 225). T09 kéo dài về E cho R và LED báo nguồn.")
    d.at("J1", 1.9, 6.4, 180, "Cạnh W, xoay 180° như T09.")
    ldo_ams1117(d, 10.65, 4.1)
    d.at("R1", 16.65, 4.1, 0, "R hạn dòng LED nối thẳng từ tab VOUT.")
    d.at("D1", 19.65, 4.1, 180, "LED: anode quay về R, cathode ra via GND.")
    d.r("+5V", "J1.1", "C1.1", "U1.3", w=0.8, why="Đường vào thẳng.")
    d.r("GND", "C2.2", "s:J1.2", w=0.6, why="Về chân GND của header.")
    d.r("+3V3", "U1.2#2", "R1.1", w=0.4, why="Từ tab sang R LED.")
    d.r("PWR_LED", "R1.2", "D1.2", why="Thẳng.")
    d.gv("D1.1", "e 1.05")
    d.zone()
    return d


def T16():
    d = Design("T16", 13.4, 9.3, "125 mm2 (gợi ý 100: không chứa nổi JST 3 chân + header 3 chân).")
    d.at("J1", 3.5, 2.7, -90, "Cạnh W (phía ngoài).")
    d.at("R1", 7.3, 4.7, 0, "R nối tiếp TX thẳng hàng với chân 2 của J1; khe 1.7 mm.")
    d.at("R2", 7.3, 6.7, 0, "R nối tiếp RX thẳng hàng với chân 3.")
    d.at("J2", 11.5, 2.16, 0, "Cạnh E (phía MCU), cùng thứ tự GND/TX/RX; chân 2 (bước 2.54 mm) đặt đúng tung độ chân 2 của J1 (bước 2.0 mm) để TX là một đoạn thẳng.")
    d.r("UART_TX_EXT", "J1.2", "R1.1", why="Thẳng.")
    d.r("UART_TX", "R1.2", "J2.2", why="Thẳng.")
    d.r("UART_RX_EXT", "J1.3", "R2.1", why="Thẳng.")
    d.r("UART_RX", "R2.2", "z:J2.3", why="Thẳng, một đoạn chéo 0.54 mm giữa khe, thẳng vào chân header (bước 2.0 mm bên này, 2.54 mm bên kia).")
    d.r("GND", "J1.1", "z:J2.1", w=0.5, why="GND đi kèm hai tín hiệu; đoạn chéo 0.54 mm nằm giữa hai connector, vào chân vuông của header theo trục pad.")
    d.zone()
    return d


def T17():
    d = Design("T17", 15.4, 9.3, "143 mm2 (gợi ý 225).")
    d.at("J1", 3.5, 2.7, -90, "Cạnh W (phía ngoài).")
    d.at("D1", 6.4, 5.185, -90, "TVS đứng ngay sau chân 2: cathode nằm trên đường tín hiệu, khe 1.7 mm; xung ESD gặp TVS trước R.")
    d.at("D2", 6.4, 7.185, -90, "TVS của chân 3, cùng cách đặt.")
    d.at("R1", 9.3, 4.7, 0, "R nối tiếp sau TVS.")
    d.at("R2", 9.3, 6.7, 0, "R nối tiếp sau TVS.")
    d.at("J2", 13.5, 2.16, 0, "Cạnh E (phía MCU); chân 2 đặt đúng tung độ chân 2 của J1 để IO2 là một đoạn thẳng.")
    d.r("IO2_EXT", "J1.2", "D1.1", "R1.1", why="Chân ngoài -> pad TVS -> R.")
    d.r("IO2", "R1.2", "J2.2", why="Thẳng.")
    d.r("IO3_EXT", "J1.3", "D2.1", "R2.1", why="Chân ngoài -> pad TVS -> R.")
    d.r("IO3", "R2.2", "z:J2.3", why="Thẳng, một đoạn chéo 0.54 mm giữa khe, thẳng vào chân header.")
    d.r("GND", "J1.1", "z:J2.1", w=0.5, why="GND đi kèm; đoạn chéo 0.54 mm nằm giữa hai connector, vào chân vuông của header theo trục pad.")
    d.gv("D1.2", "e 0.95", w=0.3, why="Anode TVS xuống mặt GND ngay cạnh pad.")
    d.gv("D2.2", "e 0.95", w=0.3, why="Anode TVS xuống mặt GND ngay cạnh pad.")
    d.zone()
    return d


def T34():
    d = Design("T34", 23.9, 12.75, "305 mm2: buzzer đường kính 12 mm quyết định; gợi ý 15x15 không chứa nổi (courtyard 234 mm2).")
    d.at("J1", 1.9, 2.5, 0, "Cạnh W.")
    d.at("R1", 5.2, 5.04, 0, "R base thẳng hàng với chân điều khiển; khe 0.6 mm.")
    d.at("Q1", 8.7, 5.99, 0, "B và E quay về phía tín hiệu, C quay về buzzer.")
    d.at("D1", 7.6375, 2.5, 0, "Diode dập song song buzzer: cathode cùng tung độ với chân +5V của header, anode cùng hoành độ với chân C của transistor, nên cả hai nối bằng một đoạn thẳng vào đúng trục pad.")
    d.at("BZ1", 21.3, 6.35, 180, "Cạnh E; chân - quay về transistor.")
    d.r("BUZ_CTRL", "J1.2", "R1.1", why="Thẳng.")
    d.r("BUZ_B", "R1.2", "Q1.1", why="Thẳng, 1.7 mm.")
    d.r("BUZ_N", "Q1.3", "z:BZ1.2", w=0.5, why="C sang chân - của buzzer: thẳng ra khỏi pad, một đoạn chéo 0.36 mm giữa khe, thẳng vào chân.")
    d.r("BUZ_N", "Q1.3", "D1.2", w=0.5, why="C lên thẳng anode của diode dập (cùng hoành độ): vòng dập ngắn, vào pad đúng trục.")
    d.r("+5V", "J1.1", "D1.1", w=0.5, why="+5V thẳng vào cathode, đúng trục pad.")
    d.r("+5V", "D1.1", "y=1.2", "ne 0.35", "x=18.3", "se 3.0", "BZ1.1", w=0.5,
        why="Từ tâm pad cathode đi thẳng lên theo trục pad, gập 45° cách mép pad 0.4 mm, chạy dọc cạnh N phía trên anode (khe 0.5 mm), chéo xuống dưới thân buzzer rồi vào chân + từ phía trên theo trục pad.")
    d.r("GND", "Q1.2", "z:J1.3", w=0.5, why="E về chân GND của header: thẳng ra khỏi pad, một đoạn chéo 0.64 mm giữa khe, thẳng vào chân.")
    d.zone()
    return d


def T36():
    d = Design("T36", 17.5, 9.6, "168 mm2 (gợi ý 225).")
    d.at("J1", 1.9, 2.5, 0, "Cạnh W: +5V trên, điều khiển giữa, GND dưới.")
    d.at("Q1", 7.8, 3.45, 180, "P-MOS xoay 180°: S ở góc trên phải nhận +5V thẳng từ header, G ngay dưới S, D quay về W.")
    d.at("R1", 10.7, 3.45, -90, "R kéo gate lên nguồn đứng ngay cạnh cột S/G: pad 1 ngang S, pad 2 ngang G; khe 0.75 mm. Bước pad 0603 (1.65 mm) hẹp hơn bước chân SOT-23 (1.9 mm) 0.25 mm, "
                                "chia đều 0.125 mm cho hai phía để tuyến tải chui đúng giữa hai pad của R.")
    d.at("Q2", 8.7375, 7.1, 90, "NPN ngay dưới chân G: C quay lên G, B và E quay xuống.")
    d.at("R2", 5.2, 8.0375, 0, "R base thẳng hàng với chân B; khe 1.06 mm.")
    d.at("J2", 15.2, 3.45, -90, "Cạnh E; chân 1 (tải) cùng tung độ chân D.")
    d.r("+5V", "J1.1", "Q1.2", w=0.6, why="Thẳng vào S, đi trên pad D 0.35 mm.")
    d.r("+5V", "Q1.2", "z:R1.1", w=0.4, why="S sang R kéo gate: thẳng ra khỏi pad S, một đoạn chéo 0.125 mm nằm giữa khe 0.75 mm, thẳng vào pad R theo trục pad.")
    d.r("LOAD_HS", "Q1.3", "J2.1", w=0.4, why="D ở phía W nên tuyến tải chui giữa pad S và G rồi dưới thân R1 để ra connector; 0.4 mm là bề rộng lọt khe 0.85 mm của 0603.")
    d.r("HS_G", "Q1.1", "z:R1.2", why="G sang R kéo: thẳng ra khỏi pad G, một đoạn chéo 0.125 mm giữa khe, thẳng vào pad R theo trục pad.")
    d.r("HS_G", "Q1.1", "Q2.3", why="G xuống C của NPN, 1.8 mm.")
    d.r("HS_CTRL", "J1.2", "x=3.2", "se 1.175", "R2.1", why="Ra khỏi chân header theo phương ngang, chéo 45° rồi thẳng xuống pad R base theo trục pad.")
    d.r("HS_B", "R2.2", "Q2.1", why="Thẳng.")
    d.r("GND", "Q2.2", "x=14.3", "ne 0.9", "J2.2", w=0.5, why="E sang phía dưới connector tải, vát 45° rồi lên thẳng chân GND theo trục chân.")
    d.zone()
    d.accept("Tuyến tải chỉ rộng 0.4 mm (IPC-2221: ~1.2 A): giới hạn bởi khe giữa hai pad 0603 và giữa pad S/G.")
    return d


def T41():
    d = Design("T41", 14.0, 11.9, "167 mm2 (gợi ý 225).")
    d.at("J1", 1.9, 2.2, 0, "Cạnh W: +3V3, GND, SDA, SCL từ trên xuống.")
    d.at("C1", 4.45, 2.975, -90, "Tụ 100n trên đường +3V3 ngay sau header.")
    d.at("R1", 6.0, 6.455, -90, "Pull-up SDA: pad 2 nằm trên đường SDA.")
    d.at("R2", 7.6, 7.28, -90, "Pull-up SCL đặt vắt ngang đường SDA: SDA chui giữa hai pad, pad 2 xuống SCL.")
    d.at("J2", 11.7, 3.28, -90, "Cạnh E, cùng thứ tự chân; SDA thẳng hàng với chân 3 của J1.")
    d.r("+3V3", "J1.1", "C1.1", "x=8.9", "se 1.08", "J2.1", w=0.4,
        why="Trunk +3V3 dọc cạnh N; sau hai nhánh pull-up mới chéo 1.08 mm xuống hàng chân của JST, rồi 0.85 mm thẳng vào chân vuông theo trục pad.")
    d.r("+3V3", [6.0, 2.2], "R1.1", w=0.4, why="Nhánh xuống pull-up SDA.")
    d.r("+3V3", [7.6, 2.2], "R2.1", w=0.4, why="Nhánh xuống pull-up SCL.")
    d.r("I2C_SDA", "J1.3", "R1.2", "J2.3", why="Thẳng; chui dưới thân R2.")
    d.r("I2C_SCL", "J1.4", "x=9.5", "ne 0.54", "J2.4", why="Thẳng, chéo 0.54 mm (bước 2.54 mm bên này, 2.0 mm bên kia), rồi 0.8 mm thẳng vào chân.")
    d.r("I2C_SCL", "R2.2", "y=9.82", why="Pull-up SCL xuống đường SCL.")
    d.gv("C1.2", "s 1.05")
    d.zone()
    d.accept("GND giữa hai connector đi bằng zone (hai chân GND đều xuyên lỗ): để dành lớp F.Cu cho hai nhánh pull-up.")
    return d


def T45():
    d = Design("T45", 10.4, 16.9, "176 mm2; gợi ý 10x10 ngắn hơn header 1x6 (16.3 mm).")
    d.at("J1", 1.9, 2.2, 0, "Cạnh W (phía MCU, nguồn phát).")
    d.at("R1", 5.2, 7.28, 0, "33R của SCK sát chân phát; khe 1.23 mm.")
    d.at("R2", 5.2, 9.82, 0, "33R của MOSI sát chân phát.")
    d.at("J2", 8.5, 2.2, 0, "Cạnh E, cùng hàng với J1.")
    d.r("+3V3", "J1.1", "J2.1", w=0.5, why="Thẳng.")
    d.r("GND", "J1.2", "J2.2", w=0.5, why="Thẳng.")
    d.r("SPI_SCK_SRC", "J1.3", "R1.1", why="Thẳng.")
    d.r("SPI_SCK", "R1.2", "J2.3", why="Thẳng.")
    d.r("SPI_MOSI_SRC", "J1.4", "R2.1", why="Thẳng.")
    d.r("SPI_MOSI", "R2.2", "J2.4", why="Thẳng.")
    d.r("SPI_MISO", "J1.5", "J2.5", why="Thẳng.")
    d.r("SPI_CS", "J1.6", "J2.6", why="Thẳng.")
    d.zone()
    return d


def T47():
    d = Design("T47", 24.2, 9.2, "223 mm2 (gợi ý 225). Phía vào ở W, phía MCU ở E, opto ở giữa làm hàng rào.")
    d.at("J1", 3.5, 4.53, -90, "Cạnh W; chân 1 thẳng hàng với anode.")
    d.at("R1", 7.3, 4.53, 0, "R hạn dòng LED của opto, thẳng hàng giữa connector và anode; khe 0.57 mm.")
    d.at("U1", 13.9, 5.8, 0, "Chân 1-2 (LED) quay về phía vào, chân 3-4 (transistor) quay về MCU.")
    d.at("R2", 19.75, 3.705, -90, "Pull-up: pad 2 nằm trên đường ra của collector; khe 0.57 mm.")
    d.at("J2", 22.3, 1.99, 0, "Cạnh E: +3V3, OUT, GND; OUT và GND thẳng hàng với chân 4 và 3 của opto (cùng bước 2.54 mm).")
    d.r("IN_P", "J1.1", "R1.1", why="Thẳng.")
    d.r("OPTO_A", "R1.2", "U1.1", why="Thẳng.")
    d.r("IN_N", "J1.2", "z:U1.2", why="Thẳng, một đoạn chéo 0.54 mm giữa khe (bước 2.0 mm bên connector, 2.54 mm bên opto), thẳng vào pad cathode theo trục pad.")
    d.r("OPTO_OUT", "U1.4", "R2.2", "J2.2", why="Thẳng qua pad pull-up.")
    d.r("+3V3", "J2.1", "x=19.95", "sw 0.2", "R2.1", w=0.4, why="Ra khỏi chân vuông +3V3 theo trục pad, vát 45° rồi xuống pad trên của pull-up theo trục pad (0.29 mm thẳng trước mép pad).")
    d.r("GND", "U1.3", "J2.3", w=0.4, why="Emitter thẳng về GND.")
    d.zone(rect=(15.5, 0, 24.2, 9.2), why="Zone GND chỉ đổ ở phía MCU (x > 15.5 mm). Phía vào và vùng dưới thân opto không có đồng đổ để giữ khoảng cách cách ly.")
    d.unverify("Khoảng cách cách ly (creepage/clearance) theo tiêu chuẩn an toàn chưa được xét: cần biết điện áp phía vào và tiêu chuẩn áp dụng.")
    return d
