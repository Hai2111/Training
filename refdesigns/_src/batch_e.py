"""Đợt E: USB-UART CH340C."""
from common import Design, usb_esd, ldo_ap2112, ch340_r180, vbus_link, usb_shield_gnd


def T25():
    cx, cy = 6.8, 19.5
    chip_x = cx - 0.15
    d = Design("T25", 14.2, 30.5, "433 mm2 (gợi ý 400). Xếp dọc: USB-C, TVS + IC ESD, CH340C, connector UART.")
    front = usb_esd(d, cx, net="+5V")
    d.r("USB_DP", front["dp"], "y=14.2", "se 0.7", why="D+ rời chân 1 của IC ESD thẳng 0.2 mm rồi chéo 0.7 mm vào trong: hai đường dữ liệu chụm lại đối xứng quanh trục IC.")
    d.r("USB_DN", front["dn"], "y=14.2", "sw 0.7", why="D- đối xứng với D+ qua trục IC; sau đoạn chéo hai track cách nhau đúng bước cặp 0.5 mm.")
    yj = ch340_r180(d, chip_x, cy, "U2", "J2", [cx - 0.45, 14.9], [cx + 0.05, 14.9])
    d.at("C3", chip_x - 4.45, cy + 5.22, -90, "Tụ 100n của VCC đứng ở góc dưới W: pad 1 cùng tung độ chân 16, khe 0.53 mm; +5V gặp pad tụ trước khi vào chân.")
    d.at("C2", chip_x + 5.2, cy + 0.635, 0, "Tụ 100n của V3 thẳng hàng với chân 4, khe 0.58 mm.")
    d.r("+5V", "J1.A9", "y=8.65", "sw 2.15", "C3.1", "U2.16", w=0.4,
        why="VCC (chân 16) ở góc dưới W: +5V rời pad VBUS trái thẳng theo trục pad, chéo 2.15 mm sang cột của tụ, xuống dọc cạnh W, vào pad tụ từ phía trên theo trục pad rồi sang chân 16.")
    d.r("V3", "U2.4", "C2.1", w=0.3, why="Thẳng.")
    d.gv("C3.2", "s 1.05")
    d.gv("C2.2", "s 1.0")
    d.zone()
    d.accept("Cặp D+/D- chỉ ghép được 3.6 mm sau IC ESD: hai kênh của USBLC6 cách nhau 1.9 mm, và từ connector tới IC chỉ có 2 mm.")
    return d


def T28():
    cx, cy = 7.0, 17.7
    chip_x = cx + 0.25
    d = Design("T28", 18.3, 28.6, "523 mm2 (gợi ý 400: không khả thi, courtyard 276 mm2 = 69%). Khối LDO nằm ngang bên phải connector; CH340C bên dưới.")
    d.at("J1", cx, 3.65, 180, "Miệng USB-C ra cạnh N.")
    d.at("R2", cx - 1.75, 10.45, -90, "CC2: thẳng dưới pad B5, khe 0.8 mm.")
    d.at("R1", cx + 1.25, 10.675, -90, "CC1: thẳng dưới pad A5, hạ thấp 0.2 mm để nhường chỗ cho chỗ gập của cặp D+/D-; khe 1.03 mm.")
    d.at("C1", cx - 4.2, 10.4, 180, "Tụ bulk nằm ngang dưới pad VBUS trái: pad 1 lệch 0.8 mm về W (courtyard không chạm điện trở CC2), mép trên pad cách pad connector 1.26 mm, vừa đủ cho đoạn chéo của +5V; pad GND quay ra mép W.")
    d.r("USB_DN", "J1.A7", "y=6.7", "ne 0.2", f"x={cx + 0.55}", "se 0.2", "J1.B7", why="Hai pad D- nối bằng chữ U phía bắc hàng pad, dưới thân connector.")
    d.r("USB_DP", "J1.B6", "y=8.6", "se 0.2", [cx + 0.25, 8.8],
        why="Pad D+ thứ hai (B6) nối vào đường D+ bằng một nhánh ở phía nam hàng pad, đi dưới pad D- A7 (ngược với T24): chữ U dài nằm bên D-, bù cho D+ là track phía ngoài ở chỗ cặp gập sang E.")
    yj = ch340_r180(d, chip_x, cy, "U2", "J2", "J1.A6", "J1.B7", "y=8.95", "sw 0.4")
    d.r("CC2", "J1.B5", "R2.1", why="Thẳng.")
    d.r("CC1", "J1.A5", "R1.1", why="Thẳng.")
    vbus_link(d, cx, net="+5V")
    d.r("+5V", "J1.A9", "z:C1.1", w=0.4, why="Pad VBUS trái xuống tụ bulk: thẳng ra khỏi pad, một đoạn chéo 0.8 mm giữa khe 1.26 mm, rồi thẳng vào pad tụ từ phía trên theo trục pad.")
    ux, uy = cx + 6.8, 10.6
    ldo_ap2112(d, ux, uy, U="U1", CI="C2", CO="C3")
    d.at("C3", ux + 3.1, uy - 1.725, 90, "Tụ ra của LDO: pad 1 cùng tung độ chân VOUT, pad GND quay LÊN để đường +3V3 đi tiếp xuống phía dưới không bị chắn; khe 0.83 mm.")
    d.routes = [route for route in d.routes if route["path"][0] != "C3.2"]
    d.gv("C3.2", "n 1.05", w=0.5)
    d.r("+5V", "J1.A4", "y=9.35", "se 0.3", "C2.1", "U1.1", w=0.5, why="Pad VBUS phải -> vát 45° -> pad tụ vào (0.28 mm thẳng trước mép pad) -> chân VIN của LDO.")
    d.at("C4", chip_x - 5.2, cy + 4.445, 180, "Tụ 100n của VCC (chân 16, góc dưới W): pad 1 thẳng hàng với chân, khe 0.55 mm.")
    d.r("+3V3", "C3.1", f"y={cy + 0.335}", "sw 0.3", "U2.4", w=0.4, why="+3V3 từ tụ ra của LDO xuống dọc phía E rồi vào chân V3 (chân 4).")
    d.r("+3V3", "U2.4", f"x={cx - 0.3}", "sw 0.3", f"y={cy + 5.15}", "sw 0.4", f"x={chip_x - 4.025}", "nw 0.4", "C4.1", "U2.16", w=0.4,
        why="V3 nối VCC: từ đầu trong của chân 4 chui dưới thân SOIC (phía dưới chỗ cặp USB kết thúc), ra khỏi gầm chip ở đầu dưới, gặp pad tụ 100n TRƯỚC rồi mới vào chân 16. Không via, tụ không treo sau chân.")
    d.gv("C4.2", "s 1.05")
    d.gv("R2.2", "s 0.975")
    d.gv("R1.2", "s 0.975")
    d.gv("C1.2", "n 1.25", w=0.5, why="Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector.")
    usb_shield_gnd(d)
    d.zone()
    d.unverify("Đồng F.Cu dưới thân connector USB-C: chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.")
    return d
