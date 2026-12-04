"""Đợt A: các topology nhỏ không có MCU."""
from common import Design, usb_power, ldo_ap2112, ldo_ams1117


def T02():
    d = Design("T02", 13, 12.9, "Như T01 cộng TVS nằm trên đường nguồn, ngay dưới pad VBUS trái; tụ bulk lùi xuống 0.9 mm nhường chỗ cho TVS nên board dài hơn T01 0.4 mm. Gợi ý 15x15.")
    usb_power(d, 6.5, tvs="D1")
    d.zone()
    return d


def T04():
    d = Design("T04", 15.5, 7.4, "115 mm2; gợi ý 10x10 không chứa nổi JST + SMA + 0805 (courtyard 72 mm2 chưa kể hành lang).")
    d.at("J1", 3.5, 2.7, -90, "Cạnh W; chân 1 (VIN) ở trên, thẳng hàng với diode.")
    d.at("D1", 9.4, 2.7, 180, "Schottky nối tiếp ngay sau connector: anode quay về J1, cathode quay về tụ.")
    d.at("C1", 14.1, 3.65, -90, "Tụ bulk sau diode, pad 1 cùng tung độ cathode; khe 0.73 mm.")
    d.r("VIN", "J1.1", "D1.2", w=0.8, why="Thẳng, 0.8 mm.")
    d.r("+5V", "D1.1", "C1.1", w=0.8, why="Thẳng vào tụ.")
    d.gv("C1.2", "s 1.05")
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
    d.gv("C1.2", "s 1.05")
    d.gv("R1.2", "e 1.05", why="Pad GND của R kéo gate: via ngay cạnh pad (khe 0.28 mm), về phía tụ ra.")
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
    d.gv("C1.2", "s 1.05")
    d.gv("C2.2", "s 1.05")
    d.zone()
    d.unverify("GND hai phía bộ lọc chung một mặt đồng: tách nhiễu vi sai, không tách nhiễu đồng pha.")
    return d


def T08():
    d = Design("T08", 8.8, 7.0, "62 mm2 (gợi ý 100).")
    d.at("J1", 1.9, 2.5, 0, "Cạnh W.")
    d.at("C1", 4.9, 3.45, -90, "Tụ bulk sát chân vào, pad 1 trên đường nguồn; khe 1.43 mm.")
    d.at("C2", 7.4, 3.275, -90, "Tụ 100n tiếp sau trên cùng đường nguồn.")
    d.r("+3V3", "J1.1", "C1.1", "C2.1", w=0.5, why="Thẳng qua hai pad tụ.")
    d.gv("C1.2", "s 1.05")
    d.gv("C2.2", "s 1.0", why="Via hồi riêng của tụ 100n ngay dưới pad GND (khe 0.25 mm): mỗi tụ một via, không dùng chung qua 1.9 mm đồng đổ.")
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
    d.r("+5V", [3.5, 2.55], "y=6.15", "se 0.25", "R1.1", w=0.4,
        why="Nhánh xuống R nạp EN, đi giữa chân GND của header (khe 0.55 mm) và tụ vào (khe 0.525 mm; via GND của tụ 0.7 mm), vát 45° rồi vào pad từ phía W theo trục pad "
            "(0.23 mm thẳng trước mép pad). Trước đợt hai của lần soát thứ tám nó đứng lệch về phía header: 0.45 mm tới chân GND, 0.625 mm tới tụ.")
    d.r("EN_LDO", "R1.2", "C3.1", why="Nút EN: R và C nối thẳng theo trục hai pad.")
    d.r("EN_LDO", "U1.3", "z:C3.1",
        why="Chân EN xuống pad tụ: thẳng ra khỏi pad chân IC, một đoạn chéo 0.56 mm giữa khe 1.18 mm, thẳng vào pad tụ từ phía trên theo trục pad. "
            "Nút EN nằm trong pad tụ, không có chữ T sát mép pad.")
    d.gv("C3.2", "e 1.05")
    d.zone()
    d.unverify("Topology T11 không có connector ra cho +3V3.")
    return d


def T12():
    d = Design("T12", 24.2, 9.4, "227 mm2 (gợi ý 225). T09 kéo dài về E cho R và LED báo nguồn; cả mạch là một hàng W -> E: header, tụ vào, LDO, tụ ra, R, LED.")
    d.at("J1", 1.9, 6.4, 180, "Cạnh W, xoay 180° như T09.")
    ldo = ldo_ams1117(d, 10.65, 4.1)
    d.at("R1", 18.55, 4.1, 0, "R hạn dòng LED ngay sau tụ ra, cùng hàng với tab và pad 1 của tụ (khe 0.55 mm tới pad tụ).")
    d.at("D1", 21.55, 4.1, 180, "LED: anode quay về R, cathode ra via GND.")
    d.r("+5V", "J1.1", "C1.1", "U1.3", w=0.8, why="Đường vào thẳng: chân header -> pad tụ vào -> chân VIN.")
    d.r("+3V3", ldo["out"], "R1.1", w=0.4, why="Tải (R của LED) lấy +3V3 từ pad tụ ra, không từ tab: tab -> pad tụ ra -> R, một đường thẳng.")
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
    d.gv("D1.2", "e 0.95", why="Anode TVS xuống mặt GND ngay cạnh pad.")
    d.gv("D2.2", "e 0.95", why="Anode TVS xuống mặt GND ngay cạnh pad.")
    d.zone()
    return d


def T34():
    d = Design("T34", 23.9, 12.75, "305 mm2: buzzer đường kính 12 mm quyết định; gợi ý 15x15 không chứa nổi (courtyard 234 mm2).")
    yr = 2.65                            # hàng header - diode: thấp hơn bản trước 0.15 mm để đường +5V dọc cạnh N cách pad diode và cách mép board 0.5 mm
    d.at("J1", 1.9, yr, 0, "Cạnh W.")
    d.at("R1", 5.2, yr + 2.54, 0, "R base thẳng hàng với chân điều khiển; khe 0.6 mm.")
    d.at("Q1", 8.7, yr + 3.49, 0, "B và E quay về phía tín hiệu, C quay về buzzer.")
    d.at("D1", 7.6375, yr, 0, "Diode dập song song buzzer: cathode cùng tung độ với chân +5V của header, anode cùng hoành độ với chân C của transistor, nên cả hai nối bằng một đoạn thẳng vào đúng trục pad.")
    d.at("BZ1", 21.3, 6.35, 180, "Cạnh E; chân - quay về transistor.")
    d.r("BUZ_CTRL", "J1.2", "R1.1", why="Thẳng.")
    d.r("BUZ_B", "R1.2", "Q1.1", why="Thẳng, 1.7 mm.")
    d.r("BUZ_N", "Q1.3", "z:BZ1.2", w=0.5, why="C sang chân - của buzzer: thẳng ra khỏi pad, một đoạn chéo 0.21 mm giữa khe, thẳng vào chân.")
    d.r("BUZ_N", "Q1.3", "D1.2", w=0.5, why="C lên thẳng anode của diode dập (cùng hoành độ): vòng dập ngắn, vào pad đúng trục.")
    d.r("+5V", "J1.1", "D1.1", w=0.5, why="+5V thẳng vào cathode, đúng trục pad.")
    d.r("+5V", "D1.1", f"y={yr - 1.3}", "ne 0.35", "x=18.3", "se 3.0", "BZ1.1", w=0.5,
        why="Từ tâm pad cathode đi thẳng lên theo trục pad, gập 45° cách mép pad 0.4 mm, chạy dọc cạnh N phía trên anode (khe 0.5 mm) và cách mép board 0.75 mm "
            "(trước lần soát thứ tám: 0.6 mm suốt 12 mm, trong đó 7 mm phía nam trống), chéo xuống dưới thân buzzer rồi vào chân + từ phía trên theo trục pad.")
    d.gv("Q1.2", "w 1.3", why="Chân E của transistor: via ngay đầu ngoài của pad (khe 0.26 mm), về phía chân GND của header. Dòng buzzer hồi về qua vùng đổ đồng hai lớp, không track.")
    d.zone()
    return d


def T36():
    d = Design("T36", 21.9, 9.6, "210 mm2 (gợi ý 225). Dòng đi một chiều từ W sang E: header -> R base -> NPN -> R kéo gate -> P-MOS -> connector tải, mỗi linh kiện một ô riêng; "
                                 "chân D quay về connector tải nên không track nào phải đi dưới thân MOSFET hay giữa hai pad của một điện trở. Rộng hơn bản trước 4.4 mm.")
    d.at("J1", 1.9, 7.6, 180, "Cạnh W, xoay 180°: +5V ở dưới cùng (cùng phía với chân S của P-MOS), điều khiển ở giữa, GND ở trên.")
    d.at("R2", 5.25, 4.5, 0, "R base nằm ngang, thẳng hàng với chân B của NPN; khe 0.6 mm tới pad B.")
    d.at("Q2", 8.75, 5.45, 0, "NPN không xoay: B và E quay về header điều khiển, C quay về phía gate; C cùng tung độ với pad 2 của R kéo gate.")
    d.at("R1", 11.5, 6.275, 90, "R kéo gate đứng giữa NPN và P-MOS: pad 1 nằm trên hàng +5V (cùng tung độ chân S), pad 2 nhận chân C của NPN từ phía W và đi tiếp sang chân G ở phía E.")
    d.at("Q1", 14.3, 6.15, 0, "P-MOS không xoay: G và S quay về phía điều khiển/nguồn (W), D quay về connector tải (E). S cùng tung độ với pad 1 của R kéo gate.")
    d.at("J2", 18.5, 6.15, 90, "Cạnh E; chân 1 (tải) cùng tung độ chân D, chân GND ở trên.")
    d.r("+5V", "J1.1", "x=9.2", "ne 0.5", "R1.1", "Q1.2", w=0.6,
        why="Nguồn chạy dọc cạnh S, phía dưới NPN (cách pad E 0.6 mm), vát 45° lên hàng +5V, đi XUYÊN QUA pad 1 của R kéo gate rồi thẳng vào chân S: mọi pad được cắt vuông góc, đúng trục.")
    d.r("LOAD_HS", "Q1.3", "J2.1", w=0.6, why="Chân D thẳng ra connector tải, không đi qua linh kiện nào; rộng 0.6 mm (trước đây 0.4 mm vì phải lọt khe giữa hai pad 0603).")
    d.r("HS_G", "Q2.3", "R1.2", why="Chân C của NPN thẳng sang pad 2 của R kéo gate, vào pad từ phía W theo trục pad.")
    d.r("HS_G", "R1.2", "z:Q1.1", why="Từ pad R sang chân G: thẳng ra khỏi pad, một đoạn chéo 0.25 mm giữa khe 0.65 mm (bước pad 0603 1.65 mm, bước chân SOT-23 1.9 mm), thẳng vào pad G theo trục pad.")
    d.r("HS_CTRL", "J1.2", "z:R2.1", why="Ra khỏi chân header theo phương ngang, một đoạn chéo 0.56 mm giữa khe, thẳng vào pad R base theo trục pad.")
    d.r("HS_B", "R2.2", "Q2.1", why="Thẳng.")
    d.gv("Q2.2", "w 1.2875", why="Chân E của NPN: via ngay ngoài đầu pad (khe 0.25 mm), về phía chân GND của header.")
    d.zone()
    return d


def T41():
    d = Design("T41", 14.0, 12.5, "175 mm2 (gợi ý 225). Cao hơn bản trước 0.6 mm: pull-up SCL treo PHÍA DƯỚI đường SCL thay vì đứng trong hành lang 2.54 mm giữa SDA và SCL, "
                                  "nơi pad +3V3 của nó chỉ cách đường SDA 0.37 mm.")
    d.at("J1", 1.9, 2.2, 0, "Cạnh W: +3V3, GND, SDA, SCL từ trên xuống.")
    d.at("C1", 4.45, 2.975, -90, "Tụ 100n trên đường +3V3 ngay sau header.")
    d.at("R1", 5.65, 6.455, -90, "Pull-up SDA: pad 1 treo dưới trunk +3V3, pad 2 nằm trên đường SDA. Lệch 0.25 mm về E so với bản trước: nhánh +3V3 xuống pad 1 cách pad GND của tụ 100n 0.525 mm (trước 0.275 mm).")
    d.at("R2", 6.95, 10.645, 90, "Pull-up SCL treo phía dưới đường SCL: pad 2 nằm trên đường SCL, pad 1 (+3V3) quay xuống mép S (cách mép 0.63 mm). Hành lang giữa SDA và SCL để trống: "
                                 "đứng trong hành lang đó thì pad 1 chỉ cách đường SDA 0.37 mm (bước chân header 2.54 mm, R 0603 dài 2.45 mm tính cả pad). Không linh kiện nào vắt ngang một track.")
    d.at("J2", 11.7, 3.28, -90, "Cạnh E, cùng thứ tự chân; SDA thẳng hàng với chân 3 của J1.")
    d.r("+3V3", "J1.1", "C1.1", "x=8.9", "se 1.08", "J2.1", w=0.4,
        why="Trunk +3V3 dọc cạnh N; sau nhánh pull-up SDA mới chéo 1.08 mm xuống hàng chân của JST, rồi 0.85 mm thẳng vào chân vuông theo trục pad.")
    d.r("+3V3", [5.65, 2.2], "R1.1", w=0.4, why="Nhánh xuống pull-up SDA, cách pad GND của tụ 100n 0.525 mm và via của nó 0.7 mm.")
    d.r("+3V3", "R2.1", "x=7.975", "via", [7.975, 5.58], [10.275, 3.28], "J2.1", w=0.4,
        why="Pull-up SCL nằm phía nam hai đường I2C còn +3V3 ở phía bắc: đường SDA và SCL nối hai connector chia board làm ba dải, nên trên một lớp chỉ có cách cho track luồn giữa hai pad của một điện trở. "
            "Thay vào đó +3V3 của pull-up này đi 10.6 mm trên B.Cu, cắt vuông góc dưới SCL và SDA: một via cạnh pad 1 (khe 0.25 mm, ngoài courtyard của JST), lên phía bắc, vát 45° rồi vào chân xuyên lỗ +3V3 của JST "
            "(chân xuyên lỗ là chỗ đổi lớp, không cần via thứ hai). Dài hơn bản trước 3.3 mm vì pull-up đã dời xuống dưới đường SCL.")
    d.r("I2C_SDA", "J1.3", "R1.2", "J2.3", why="Thẳng, qua pad 2 của pull-up SDA.")
    d.r("I2C_SCL", "J1.4", "R2.2", "x=9.5", "ne 0.54", "J2.4", why="Thẳng qua pad 2 của pull-up SCL, chéo 0.54 mm (bước 2.54 mm bên này, 2.0 mm bên kia), rồi 0.8 mm thẳng vào chân.")
    d.gv("C1.2", "s 1.05")
    d.zone()
    d.accept("Một via trên +3V3 (R_VIA): nhánh cấp cho pull-up SCL phải vượt đường SDA; trước đây đường SDA luồn giữa hai pad của điện trở này.")
    return d


def T45():
    d = Design("T45", 10.4, 16.9, "176 mm2; gợi ý 10x10 ngắn hơn header 1x6 (16.3 mm).")
    d.at("J1", 1.9, 2.2, 0, "Cạnh W (phía MCU, nguồn phát).")
    d.at("R1", 5.2, 7.28, 0, "33R của SCK sát chân phát; khe 1.23 mm.")
    d.at("R2", 5.2, 9.82, 0, "33R của MOSI sát chân phát.")
    d.at("J2", 8.5, 2.2, 0, "Cạnh E, cùng hàng với J1.")
    d.r("+3V3", "J1.1", "J2.1", w=0.5, why="Thẳng.")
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
    d.gv("U1.3", "e 1.55", why="Chân E của opto (GND phía MCU): via ngay đầu ngoài của pad (khe 0.25 mm), giữa opto và chân GND của header.")
    d.zone(rect=(15.5, 0, 24.2, 9.2), why="Zone GND chỉ đổ ở phía MCU (x > 15.5 mm). Phía vào và vùng dưới thân opto không có đồng đổ để giữ khoảng cách cách ly.")
    d.unverify("Khoảng cách cách ly (creepage/clearance) theo tiêu chuẩn an toàn chưa được xét: cần biết điện áp phía vào và tiêu chuẩn áp dụng.")
    return d
