"""Đợt E: USB-UART CH340C."""
from common import Design, usb_esd, ldo_ap2112, ch340_r180, vbus_link


def T25():
    cx, cy = 6.8, 19.5
    chip_x = cx - 0.15
    xl = cx + 6.95                              # làn +5V dọc cạnh E, ngoài tụ bulk, tụ V3 và chân 3 của connector UART (khe 0.2 mm)
    d = Design("T25", 14.5, 30.5, "442 mm2 (gợi ý 400). Xếp dọc: USB-C, TVS + IC ESD, CH340C, connector UART; +5V của chip đi vòng cạnh E và cạnh S tới chân VCC ở góc dưới W "
                                  "(rộng hơn bản trước 0.3 mm cho làn đó đi ngoài connector UART).")
    front = usb_esd(d, cx, net="+5V")
    d.r("USB_DP", front["dp"], "y=14.2", "se 0.7", why="D+ rời chân 1 của IC ESD thẳng 0.2 mm rồi chéo 0.7 mm vào trong: hai đường dữ liệu chụm lại đối xứng quanh trục IC.")
    d.r("USB_DN", front["dn"], "y=14.2", "sw 0.7", why="D- đối xứng với D+ qua trục IC; sau đoạn chéo hai track cách nhau đúng bước cặp 0.5 mm.")
    yj = ch340_r180(d, chip_x, cy, "U2", "J2", [cx - 0.45, 14.9], [cx + 0.05, 14.9])
    d.at("C3", chip_x - 4.45, cy + 3.67, 90, "Tụ 100n của VCC đứng ở góc dưới W: pad 1 cùng tung độ chân 16 (khe 0.53 mm), pad GND quay LÊN vì +5V đến từ phía nam: nguồn vào pad 1 từ mép dưới rồi sang chân.")
    d.at("C2", chip_x + 5.2, cy + 0.635, 0, "Tụ 100n của V3 thẳng hàng với chân 4, khe 0.58 mm.")
    d.r("+5V", front["vbus_east"], f"x={round(xl - 0.3, 4)}", "se 0.3", f"y={round(yj + 1.1, 4)}", "sw 0.4", f"x={round(chip_x - 4.05, 4)}", "nw 0.4", "C3.1", "U2.16", w=0.4,
        why="+5V đi XUYÊN qua pad tụ bulk (vào mép W, ra mép E), vát 45°, xuống dọc cạnh E phía ngoài tụ bulk và tụ V3, vòng phía nam connector UART (cách chân 0.45 mm), lên dọc cạnh W, "
            "vào pad tụ 100n từ mép dưới đúng trục rồi sang chân 16: pad VBUS -> TVS -> tụ bulk -> tụ 100n -> chân VCC, không via. "
            "(Bản trước lấy +5V cho chip từ pad VBUS trái bằng một track dọc cạnh W: không qua TVS, không qua tụ bulk.) Chip giữ hướng xoay 180° vì hướng đó cho cặp D+/D- lệch nhau 0.01 mm; "
            "xoay chip để VCC nằm cạnh tụ bulk thì cặp lệch 2.6 mm.")
    d.r("V3", "U2.4", "C2.1", w=0.3, why="Thẳng.")
    d.gv("C3.2", "n 1.05", why="Via hồi của tụ VCC ngay phía trên pad GND.")
    d.gv("C2.2", "s 1.0")
    d.zone()
    d.accept("Cặp D+/D- chỉ ghép được 3.6 mm sau IC ESD: hai kênh của USBLC6 cách nhau 1.9 mm, và từ connector tới IC chỉ có 2 mm.")
    d.accept("R_DETOUR trên +5V: nguồn của CH340C đi vòng cạnh E và cạnh S (khoảng 36 mm) để giữ thứ tự pad VBUS -> TVS -> tụ bulk -> tải mà không thêm via và không đổi hướng chip.")
    return d


def T28():
    cx, cy = 7.0, 17.7
    chip_x = cx + 0.25
    d = Design("T28", 19.3, 28.6, "552 mm2 (gợi ý 400: không khả thi, courtyard 276 mm2 = 69%). Khối LDO nằm ngang bên phải connector, dưới tụ bulk; CH340C bên dưới. "
                                  "Rộng hơn bản trước 1.0 mm: tụ bulk chuyển sang cột dưới pad VBUS phải, khối LDO lùi xuống 2.0 mm và sang E 1.2 mm để tụ vào đứng ngoài courtyard của CH340C.")
    d.at("J1", cx, 3.65, 180, "Miệng USB-C ra cạnh N.")
    d.at("R2", cx - 1.75, 10.45, -90, "CC2: thẳng dưới pad B5, khe 0.8 mm.")
    d.at("R1", cx + 1.25, 10.675, -90, "CC1: thẳng dưới pad A5, hạ thấp 0.2 mm để nhường chỗ cho chỗ gập của cặp D+/D-; khe 1.03 mm.")
    d.at("C1", cx + 3.7, 9.92, 0, "Tụ bulk nằm ngang ngay dưới pad VBUS phải: pad 1 nằm trên đường +5V đi xuống, lệch 0.3 mm về E so với pad VBUS (courtyard cách courtyard điện trở CC1 0.02 mm), pad GND quay ra E.")
    d.r("USB_DN", "J1.A7", "y=6.7", "ne 0.2", f"x={cx + 0.55}", "se 0.2", "J1.B7", why="Hai pad D- nối bằng chữ U phía bắc hàng pad, dưới thân connector.")
    d.r("USB_DP", "J1.B6", "y=8.6", "se 0.2", [cx + 0.25, 8.8],
        why="Pad D+ thứ hai (B6) nối vào đường D+ bằng một nhánh ở phía nam hàng pad, đi dưới pad D- A7 (ngược với T24): chữ U dài nằm bên D-, bù cho D+ là track phía ngoài ở chỗ cặp gập sang E.")
    yj = ch340_r180(d, chip_x, cy, "U2", "J2", "J1.A6", "J1.B7", "y=8.95", "sw 0.4")
    d.r("CC2", "J1.B5", "R2.1", why="Thẳng.")
    d.r("CC1", "J1.A5", "R1.1", why="Thẳng.")
    vbus_link(d, cx, net="+5V")
    ux, uy = cx + 8.0, 12.6
    yrow = round(uy - 0.95, 4)
    ldo_ap2112(d, ux, uy, U="U1", CI="C2", CO="C3")
    d.at("C3", ux + 3.1, uy - 1.725, 90, "Tụ ra của LDO: pad 1 cùng tung độ chân VOUT, pad GND quay LÊN để đường +3V3 đi tiếp xuống phía dưới không bị chắn; khe 0.83 mm.")
    d.routes = [route for route in d.routes if (route.get("path") or route.get("via_at") or route.get("from"))[0] != "C3.2"]
    d.gv("C3.2", "n 1.05")
    d.r("+5V", "J1.A4", "z:C1.1", "w=0.5", f"y={round(yrow - 0.3, 4)}", "se 0.3", "C2.1", "U1.1", w=0.4,
        why="Pad VBUS phải thẳng xuống, một đoạn chéo 0.3 mm giữa khe 0.78 mm, vào pad tụ bulk từ phía trên đúng trục và đi XUYÊN qua pad (ra mép dưới); rồi vát 45° sang E, "
            "vào pad tụ vào của LDO từ phía W đúng trục, tiếp tới chân VIN: pad VBUS -> tụ bulk -> tụ vào -> chân VIN, không nhánh rẽ. "
            "(Bản trước tụ bulk treo ở pad VBUS trái, LDO lấy nguồn từ pad VBUS phải: dòng tới LDO không qua tụ bulk.)")
    d.gv("C1.2", "e 1.05", why="Via hồi của tụ bulk ngay ngoài pad GND.")
    d.at("C4", chip_x - 5.2, cy + 4.445, 180, "Tụ 100n của VCC (chân 16, góc dưới W): pad 1 thẳng hàng với chân, khe 0.55 mm.")
    d.r("+3V3", "C3.1", f"y={cy + 0.335}", "sw 0.3", "U2.4", w=0.4, why="+3V3 rời pad tụ ra của LDO xuống dọc phía E rồi vào chân V3 (chân 4): chân VOUT -> pad tụ ra -> tải.")
    d.r("+3V3", "U2.4", f"x={cx - 0.3}", "sw 0.3", f"y={cy + 5.15}", "sw 0.4", f"x={chip_x - 4.025}", "nw 0.4", "C4.1", "U2.16", w=0.4,
        why="V3 nối VCC: từ đầu trong của chân 4 chui dưới thân SOIC (phía dưới chỗ cặp USB kết thúc), ra khỏi gầm chip ở đầu dưới, gặp pad tụ 100n TRƯỚC rồi mới vào chân 16. Không via, tụ không treo sau chân.")
    d.gv("C4.2", "s 1.05")
    d.gv("R2.2", "s 0.975")
    d.gv("R1.2", "s 0.975")
    d.zone()
    d.unverify("Đồng F.Cu dưới thân connector USB-C: chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.")
    return d
