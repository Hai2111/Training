"""Đợt H: tám thiết kế gốc mà các khối dùng lại được rút ra (T01, T09, T10, T14, T18, T24, T29, T38).

Ban đầu tám plan này được viết thẳng bằng tay. Khi rà lại cách track vào pad (refkit.geometry: pad_entry), hình học của các khối
được sửa ở common.py; để tám thiết kế gốc không lệch khỏi khối đã sửa, chúng được viết lại bằng chính các khối đó.
"""
from common import Design, usb_power, ldo_ap2112, ldo_ams1117, stm8_west, stm8_east_t18, usb_ch340_r0, rs485_block


def T01():
    d = Design("T01", 13, 13, "Kích thước gợi ý 10x10 của dataset không khả thi: riêng courtyard của J1 đã rộng 10.73 mm. "
                              "13x13 là nhỏ nhất còn giữ được 0.3 mm đồng–mép và hàng vệ tinh phía sau connector.")
    usb_power(d, 6.5)
    d.zone()
    d.accept("R_DETOUR trên VBUS: hai pad VBUS nằm hai bên hàng CC; tuyến nối vòng dưới thân R2/R1 đổi lấy không via và mặt GND B.Cu nguyên vẹn dưới connector.")
    return d


def T09():
    d = Design("T09", 15.35, 9.4, "Gợi ý 10x10 không khả thi: tổng courtyard 98–102 mm2 trên 100 mm2 board. 15.35x9.4 giữ được 0.5 mm quanh courtyard.")
    d.at("J1", 1.9, 6.4, 180, "Cạnh W, xoay 180° để +5V (chân 1) ở dưới, GND (chân 2) ở trên: trùng thứ tự VIN dưới / GND trên của ba chân SOT-223.")
    ldo_ams1117(d, 10.65, 4.1)
    d.r("+5V", "J1.1", "C1.1", "U1.3", w=0.8, why="Đường vào thẳng, 0.8 mm (IPC-2221: ~2 A ở 10 °C, lớp ngoài 35 µm).")
    d.r("GND", "C2.2", "s:J1.2", w=0.6, why="Về chân GND của header: ra khỏi pad tụ theo trục pad, rồi chéo vào chân tròn xuyên lỗ.")
    d.zone()
    d.unverify("Topology T09 không có connector cho +3V3: rail ra chỉ nối tới tụ C2.")
    return d


def T10():
    d = Design("T10", 12.5, 7.2, "90 mm2 < 100 mm2 gợi ý. Dòng chảy một chiều W -> E: header, tụ vào, LDO, tụ ra.")
    d.at("J1", 1.9, 2.55, 0, "Cạnh W; chân 1 (+5V) đặt cùng tung độ y=2.55 với chân VIN của U1 để đường nguồn là một đoạn thẳng.")
    ldo_ap2112(d, 8.0, 3.5)
    d.r("+5V", "J1.1", "C1.1", "U1.1", w=0.5, why="Một đoạn thẳng 0.5 mm: header -> pad tụ -> VIN.")
    d.r("GND", "C1.2", "z:J1.2", w=0.4,
        why="Đường hồi về chân GND của header (chân xuyên lỗ, nối luôn xuống mặt B.Cu): ra khỏi pad tụ theo trục pad, một đoạn chéo 0.99 mm giữa khe 1.48 mm, thẳng vào chân.")
    d.zone()
    d.unverify("Topology T10 không có connector cho +3V3: rail ra chỉ nối tới tụ C2.")
    return d


def T14():
    d = Design("T14", 13.0, 17.0, "221 mm2 (gợi ý 225). Khối USB-C của T01 ở trên, khối LDO của T10 xếp ngang ngay dưới: hai khối giữ nguyên hình học đã kiểm chứng.")
    taps = usb_power(d, 6.5, net="+5V")
    ldo_ap2112(d, 8.7, 14.55, U="U1", CI="C2", CO="C3")
    d.r("+5V", taps["left"], "y=13.1", "se 0.5", "C2.1", "U1.1", w=0.5,
        why="+5V rời pad tụ bulk xuống dưới theo trục pad, đi giữa tụ bulk và R2, vát 45° rồi vào pad tụ vào của LDO từ phía W theo trục pad, tiếp tới chân VIN.")
    d.zone()
    d.accept("R_DETOUR trên +5V: như T01, tuyến nối hai pad VBUS vòng dưới R2/R1.")
    d.unverify("Topology T14 không có connector cho +3V3.")
    return d


def T18():
    ux, uy = 10.4, 5.7
    d = Design("T18", 20.5, 11.6, "238 mm2 (gợi ý 225). Nguồn vào cạnh W vì VSS/VCAP/VDD (chân 7-8-9) nằm ở cột trái của TSSOP; SWIM ra cạnh E vì PD1 (chân 18) ở cột phải.")
    stm8_west(d, ux, uy)
    stm8_east_t18(d, ux, uy)
    d.zone()
    d.accept("NRST dài (x1.3): chân NRST ở cột trái còn header nạp ở cạnh phải; đi dưới thân chip là đường ngắn nhất không cần via.")
    d.unverify("Track NRST chạy dưới thân TSSOP-20 và via GND dưới thân: hợp lệ về DRC; chưa kiểm nhiễu ghép vào NRST (net reset có R kéo 10k, không có tụ trong topology).")
    return d


def T24():
    cx, cy = 7.0, 17.7
    d = Design("T24", 13.5, 28.6, "Gợi ý 15x15 không khả thi (tổng courtyard khoảng 250 mm2 > 225 mm2). Xếp dọc theo dòng tín hiệu N -> S: USB-C, CC/bulk, CH340C, connector UART; 386 mm2.")
    chip_x = usb_ch340_r0(d, cx, cy)
    d.at("C3", cx + 3.5, 11.6, 0, "Tụ 100n của VCC: tâm pad 1 nằm thẳng trên tâm pad chân 16, +5V đi xuyên qua pad tụ rồi thẳng xuống chân (khe 0.88 mm).")
    d.at("J2", chip_x - 4.35, cy + 7.5, 0, "Cạnh S; thứ tự GND, TX, RX từ W sang E khớp với TXD (ngoài) / RXD (trong) đi xuống dọc cạnh W.")
    d.r("+5V", "J1.A4", "z:C3.1", "U1.16", w=0.5,
        why="Pad VBUS phải xuống pad tụ 100n: thẳng ra khỏi pad, một đoạn chéo 0.275 mm giữa khe 2.7 mm, thẳng vào pad tụ theo trục pad; rồi thẳng xuống tâm pad chân VCC.")
    d.r("UART_TX", "U1.2", "x=1.45", "sw 0.3", "y=22.5", "se 1.0", "x=4.3", "se 0.6", "J2.2",
        why="TXD ra phía W, xuống dọc mép board, vòng trên chân GND của connector, chéo 0.6 mm rồi thẳng xuống chân 2.")
    d.r("UART_RX", "U1.3", "x=1.95", "sw 0.3", "y=22.2", "se 0.8", "x=6.2", "se 0.7", "J2.3",
        why="RXD song song phía trong TXD, cách 0.25 mm, chéo 0.7 mm rồi thẳng xuống chân 3.")
    d.gv("C3.2", f"x={cx + 5.275}", why="Via hồi của tụ VCC.")
    d.zone()
    d.accept("R_POWER_WIDTH: tuyến nối hai pad VBUS chỉ rộng 0.25 mm vì phải lách giữa hai lỗ định vị của connector mà không lấn vào pad; IPC-2221 cho ~0.9 A, CH340C tiêu thụ cỡ chục mA. "
             "Dòng chính vào chân VCC đi từ pad VBUS phải bằng track 0.5 mm, không qua tuyến này.")
    d.accept("R_DETOUR trên UART_TX/RX: chân TXD/RXD ở phía trên cột trái còn connector UART ở cạnh S; hai track đi vòng mép W để không cắt cặp USB.")
    d.unverify("Cặp D+/D- rộng 0.25 mm, khe 0.25 mm trên board 2 lớp 1.6 mm: trở kháng vi sai ước lượng khoảng 150 Ω (IPC-2141), không phải 90 Ω của chuẩn USB, "
               "và chồng lớp này không cho phép kiểm soát nó. Đường dài 15 mm (trễ khoảng 0.1 ns) ngắn về điện so với cạnh 4–20 ns của USB full-speed "
               "nên dùng được cho CH340C; không dùng cho high-speed.")
    return d


def T29():
    d = Design("T29", 16.3, 9.6, "156 mm2 < 225 mm2 gợi ý. Tín hiệu đi W -> E: header, R nối tiếp, gate; tải ra cạnh E.")
    d.at("J1", 1.9, 2.5, 0, "Cạnh W. Chân 2 (PWM) ở y=5.04 là trục của R1 và chân gate.")
    d.at("R1", 5.2, 5.04, 0, "R nối tiếp gate nằm thẳng hàng giữa chân PWM và chân G; khe tới pad G 0.60 mm (tham chiếu: 0.53–1.08).")
    d.at("R2", 6.025, 7.25, -90, "R kéo xuống: pad 1 ngay dưới pad 2 của R1 (cùng nút gate), pad 2 nằm TRÊN đường GND của chân S về header.")
    d.at("Q1", 8.7, 5.99, 0, "G và S quay về phía tín hiệu/GND (W), D quay ra connector tải (E).")
    d.at("J2", 14.0, 3.99, -90, "Cạnh E; chân 2 (LOAD) cùng tung độ chân D (y=5.99), chân 1 (+5V) ở trên, cùng phía với +5V của header.")
    d.r("PWM1", "J1.2", "R1.1", why="Thẳng, 2.5 mm.")
    d.r("GATE1", "R1.2", "Q1.1", why="Nút gate ngắn nhất có thể: 1.7 mm.")
    d.r("GATE1", "R1.2", "R2.1", why="Nhánh thẳng xuống R kéo, 1.4 mm.")
    d.r("LOAD1", "Q1.3", "e 0.7", "w=0.8", "J2.2", w=0.6, why="Dòng tải: thẳng từ D ra connector, 0.8 mm. Rời chân D với bề rộng bằng pad (0.6 mm) trong 0.7 mm đầu.")
    d.r("+5V", "J1.1", "x=11.0", "se 1.49", "J2.1", w=0.8, why="Dòng tải vào: dọc cạnh N, tách khỏi nút gate; chéo 1.49 mm xuống hàng chân của connector rồi 0.64 mm thẳng vào chân 1 theo trục pad.")
    d.r("GND", "Q1.2", "y=7.675", "sw 0.4", "via", "layer=F.Cu", "R2.2", "x=3.9", "nw 0.495", "J1.3", w=0.8,
        why="Đường hồi của dòng tải, 0.8 mm: rời chân S xuống dưới theo trục pad, vát 45° (via xuống mặt B.Cu nằm ngay cuối đoạn vát, cách pad S 0.54 mm), "
            "đi ngang xuyên qua pad GND của R kéo theo trục pad, chéo 0.5 mm rồi thẳng vào chân GND của header.")
    d.zone()
    d.unverify("Dòng tải không có trong topology. Track tải 0.8 mm chịu ~2.0 A theo IPC-2221; AO3400A chịu được nhiều hơn track.")
    return d


def T38():
    ux, uy = 13.85, 6.4
    d = Design("T38", 22.75, 13.9, "316 mm2 (gợi ý 225 nhưng header 1x5 dài 13.8 mm quyết định chiều cao). Bus ra cạnh W, MCU ở cạnh E, IC ở giữa.")
    block = rs485_block(d, ux, uy, trunk_y=-4.445)
    d.at("J1", ux + 7.0, uy - 4.445, 0, "Cạnh E. Thứ tự +3V3, TX, RX, DE, GND từ trên xuống; TX thẳng hàng với chân DI.")
    d.r("+3V3", "J1.1", f"x={block['bias_x'] + 0.3}", "sw 0.3", block["bias"], w=0.5,
        why="Trunk +3V3 rời chân vuông của header theo trục pad, chạy thẳng dọc cạnh N, vát 45° rồi xuống pad 1 của R bias từ phía trên theo trục pad.")
    d.r("RS485_TX", "J1.2", "U1.4", why="Thẳng.")
    d.r("RS485_RX", "J1.3", "d:U1.1", why="Chéo trước rồi thẳng vào chân RO để tránh góc pad RE#.")
    d.r("RS485_DE", "J1.4", f"x={ux + 1.1}", "nw 0.3", f"y={uy - 0.335}", "ne 0.3", "U1.3",
        why="DE/RE# nằm giữa DI và RO còn chân DE của header nằm dưới RX: đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad, thay cho một via.")
    d.r("RS485_DE", "U1.2", f"x={ux + 0.8}", why="RE# nối chữ T vào đoạn dọc của DE.")
    d.zone()
    d.accept("R_DETOUR trên RS485_DE: chân DE/RE# nằm giữa DI và RO trong khi chân DE của header nằm dưới RX; track đi vòng dưới chân RO rồi chui dưới thân SOIC thay cho một via.")
    d.accept("Các giao cắt ratsnest là do thứ tự chân của header J1 và R bias A kéo lên +3V3 ở phía đối diện chân VCC; tất cả được giải bằng hai tuyến dưới thân SOIC, không via.")
    d.unverify("Tuyến +3V3 và DE chạy dưới thân SOIC-8: hợp lệ về DRC; chưa kiểm ghép nhiễu giữa nhánh nguồn và cặp A/B.")
    return d
