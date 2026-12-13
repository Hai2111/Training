"""Đợt H: tám thiết kế gốc mà các khối dùng lại được rút ra (T01, T09, T10, T14, T18, T24, T29, T38).

Ban đầu tám plan này được viết thẳng bằng tay. Khi rà lại cách track vào pad (refkit.geometry: pad_entry), hình học của các khối
được sửa ở common.py; để tám thiết kế gốc không lệch khỏi khối đã sửa, chúng được viết lại bằng chính các khối đó.
"""
from common import Design, usb_power, ldo_ap2112, ldo_ams1117, stm8_west, stm8_east_t18, usb_ch340_r0, rs485_block


def T01():
    d = Design("T01", 13, 12.5, "Kích thước gợi ý 10x10 của dataset không khả thi: riêng courtyard của J1 đã rộng 10.73 mm. "
                                "13 mm ngang là nhỏ nhất còn giữ được 0.3 mm đồng–mép; 12.5 mm dọc giữ 0.57 mm dưới courtyard của hai điện trở CC "
                                "(ngắn hơn bản trước 1.1 mm: không còn tuyến VBUS vòng phía nam hai điện trở).")
    usb_power(d, 6.5)
    d.zone()
    return d


def T09():
    d = Design("T09", 17.55, 9.4, "Gợi ý 10x10 không khả thi: tổng courtyard 98–102 mm2 trên 100 mm2 board. 17.55x9.4 giữ được 0.5 mm quanh courtyard; "
                                  "dài hơn bản trước 2.2 mm vì tụ ra chuyển sang phía tab, nơi tải sẽ lấy nguồn.")
    d.at("J1", 1.9, 6.4, 180, "Cạnh W, xoay 180° để +5V (chân 1) ở dưới, GND (chân 2) ở trên: trùng thứ tự VIN dưới / GND trên của ba chân SOT-223.")
    ldo_ams1117(d, 10.65, 4.1)
    d.r("+5V", "J1.1", "C1.1", "U1.3", w=0.8, why="Đường vào thẳng, 0.8 mm (IPC-2221: ~2 A ở 10 °C, lớp ngoài 35 µm): chân header -> pad tụ vào -> chân VIN.")
    d.zone()
    d.unverify("Topology T09 không có connector cho +3V3: rail ra chỉ nối tới tụ C2.")
    return d


def T10():
    d = Design("T10", 12.5, 7.2, "90 mm2 < 100 mm2 gợi ý. Dòng chảy một chiều W -> E: header, tụ vào, LDO, tụ ra.")
    d.at("J1", 1.9, 2.55, 0, "Cạnh W; chân 1 (+5V) đặt cùng tung độ y=2.55 với chân VIN của U1 để đường nguồn là một đoạn thẳng.")
    ldo_ap2112(d, 8.0, 3.5)
    d.r("+5V", "J1.1", "C1.1", "U1.1", w=0.5, why="Một đoạn thẳng 0.5 mm: header -> pad tụ -> VIN.")
    d.zone()
    d.unverify("Topology T10 không có connector cho +3V3: rail ra chỉ nối tới tụ C2.")
    return d


def T14():
    d = Design("T14", 13.0, 16.2, "211 mm2 (gợi ý 225). Khối USB-C của T01 ở trên, khối LDO của T10 xếp ngang ngay dưới (courtyard cách courtyard hai điện trở CC 0.12 mm).")
    taps = usb_power(d, 6.5, net="+5V")
    ldo_ap2112(d, 8.7, 13.75, U="U1", CI="C2", CO="C3")
    d.r("+5V", taps["left"], "y=12.3", "se 0.5", "C2.1", "U1.1", w=0.5,
        why="+5V rời pad tụ bulk xuống dưới theo trục pad (nguồn -> pad tụ bulk -> tải), đi giữa tụ bulk và R2, vát 45° rồi vào pad tụ vào của LDO từ phía W theo trục pad, tiếp tới chân VIN.")
    d.zone()
    d.unverify("Topology T14 không có connector cho +3V3.")
    return d


def T18():
    ux, uy = 10.4, 5.7
    d = Design("T18", 20.5, 11.6, "238 mm2 (gợi ý 225). Nguồn vào cạnh W vì VSS/VCAP/VDD (chân 7-8-9) nằm ở cột trái của TSSOP; SWIM ra cạnh E vì PD1 (chân 18) ở cột phải.")
    stm8_west(d, ux, uy)
    stm8_east_t18(d, ux, uy)
    d.zone()
    d.accept("NRST dài (x1.3): chân NRST ở cột trái còn header nạp ở cạnh phải; đi dưới thân chip là đường ngắn nhất không cần via.")
    d.unverify("Track NRST chạy dưới thân TSSOP-20: hợp lệ về DRC; chưa kiểm nhiễu ghép vào NRST (net reset có R kéo 10k, không có tụ trong topology).")
    return d
def T24():
    cx, cy = 7.85, 17.7
    d = Design("T24", 14.35, 28.75, "Gợi ý 15x15 không khả thi (tổng courtyard khoảng 250 mm2 > 225 mm2). Xếp dọc theo dòng tín hiệu N -> S: USB-C, CC/bulk, CH340C, connector UART; 413 mm2. "
                                    "Rộng hơn bản trước 0.85 mm: tâm chip dời sang trục của cặp D+/D-, và hai làn UART ở cạnh W cách nhau, cách tụ V3 và cách mép board 0.5 mm.")
    chip_x = usb_ch340_r0(d, cx, cy)["chip_x"]
    yj = cy + 7.65
    d.at("J2", chip_x - 4.45, yj, 0, "Cạnh S; thứ tự GND, TX, RX từ W sang E khớp với TXD (ngoài) / RXD (trong) đi xuống dọc cạnh W. "
                                      "Mép trên của pad cách hàng chân dưới của CH340C 2.03 mm: vừa đủ cho hai đoạn ngang của UART với ba khe 0.5 mm.")
    d.r("UART_TX", "U1.2", "x=1.2", "sw 0.3", f"y={round(yj - 2.33, 4)}", "se 0.8", "x=4.4", "se 0.5", "J2.2",
        why="TXD ra phía W, xuống dọc cạnh W ở làn ngoài (cách mép board 0.775 mm), vòng trên chân GND của connector (khe 0.53 mm), chéo 0.5 mm rồi thẳng xuống chân 2.")
    d.r("UART_RX", "U1.3", "x=1.95", "sw 0.3", f"y={round(yj - 3.08, 4)}", "se 0.8", "x=6.2", "se 0.7", "J2.3",
        why="RXD ở làn trong, cách làn TXD 0.5 mm và cách pad tụ V3 0.5 mm; đoạn ngang đi giữa hàng chân dưới của chip và đoạn ngang của TXD, cách mỗi bên 0.5 mm; chéo 0.7 mm rồi thẳng xuống chân 3. "
            "(Bản trước hai làn cách nhau 0.25 mm suốt 15 mm trong khi phía ngoài còn chỗ.)")
    d.zone()
    d.accept("R_DETOUR trên UART_TX/RX: chân TXD/RXD ở phía trên cột trái còn connector UART ở cạnh S; hai track đi vòng mép W để không cắt cặp USB.")
    d.unverify("Cặp D+/D- rộng 0.25 mm, khe 0.25 mm trên board 2 lớp 1.6 mm: trở kháng vi sai ước lượng khoảng 150 Ω (IPC-2141), không phải 90 Ω của chuẩn USB, "
               "và chồng lớp này không cho phép kiểm soát nó. Đường dài 15 mm (trễ khoảng 0.1 ns) ngắn về điện so với cạnh 4–20 ns của USB full-speed "
               "nên dùng được cho CH340C; không dùng cho high-speed.")
    return d


def T29():
    d = Design("T29", 16.3, 9.6, "156 mm2 < 225 mm2 gợi ý. Tín hiệu đi W -> E: header, R nối tiếp, gate; tải ra cạnh E.")
    d.at("J1", 1.9, 2.5, 0, "Cạnh W. Chân 2 (PWM) ở y=5.04 là trục của R1 và chân gate.")
    d.at("R1", 5.2, 5.04, 0, "R nối tiếp gate nằm thẳng hàng giữa chân PWM và chân G; khe tới pad G 0.60 mm (tham chiếu: 0.53–1.08).")
    d.at("R2", 6.025, 7.25, -90, "R kéo xuống: pad 1 ngay dưới pad 2 của R1 (cùng nút gate), pad 2 (GND) nằm cạnh via hồi của chân S (khe 0.56 mm): hai pad GND chung một via.")
    d.at("Q1", 8.7, 5.99, 0, "G và S quay về phía tín hiệu/GND (W), D quay ra connector tải (E).")
    d.at("J2", 14.0, 3.99, -90, "Cạnh E; chân 2 (LOAD) cùng tung độ chân D (y=5.99), chân 1 (+5V) ở trên, cùng phía với +5V của header.")
    d.r("PWM1", "J1.2", "R1.1", why="Thẳng, 2.5 mm.")
    d.r("GATE1", "R1.2", "Q1.1", why="Nút gate ngắn nhất có thể: 1.7 mm.")
    d.r("GATE1", "R1.2", "R2.1", why="Nhánh thẳng xuống R kéo, 1.4 mm.")
    d.r("LOAD1", "Q1.3", "e 0.7", "w=0.8", "J2.2", w=0.6, why="Dòng tải: thẳng từ D ra connector, 0.8 mm. Rời chân D với bề rộng bằng pad (0.6 mm) trong 0.7 mm đầu.")
    d.r("+5V", "J1.1", "x=11.0", "se 1.49", "J2.1", w=0.8, why="Dòng tải vào: dọc cạnh N, tách khỏi nút gate; chéo 1.49 mm xuống hàng chân của connector rồi 0.64 mm thẳng vào chân 1 theo trục pad.")
    d.gv("Q1.2", "y=7.675", "sw 0.4", why="Via hồi của dòng tải ngay dưới chân S, cách mép pad 0.54 mm: dòng tải về chân GND của header qua mặt B.Cu và vùng đổ đồng F.Cu, không track.")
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
