"""Các khối layout viết tay dùng lại giữa nhiều topology.

Mỗi khối là hình học đã được viết và kiểm DRC ở một thiết kế tham chiếu (ghi trong docstring),
rồi tịnh tiến tới vị trí mới. Không khối nào tự tìm đường.
"""
import math

from refkit.author import Design  # noqa: F401  (các file batch dùng lại)


def usb_power(d, cx, J="J1", RA="R1", RB="R2", C="C1", net="VBUS", c_via="east", tvs=None):
    """USB-C chỉ lấy nguồn, miệng ra cạnh N (từ T01). cx: hoành độ tâm connector.

    Hai pad VBUS nối nhau bằng tuyến F.Cu chui dưới thân RB/RA (y=10.45, giữa hai pad của mỗi điện trở). Tụ bulk nằm ngang,
    tâm pad 1 nằm đúng trên tuyến đó: VBUS vào pad tụ từ phía trên và rời pad sang phải, cả hai lần đều vuông góc mép pad và
    đúng trục pad; dòng đi xuyên qua pad tụ, không rẽ nhánh. Mọi chỗ lệch ngang (0.3 mm ở hai điện trở CC, 0.5 mm ở tụ) được
    nuốt bằng một đoạn chéo 45° nằm giữa khe hở giữa hai mép pad, không đoạn chéo nào chạm pad.
    Trả về các điểm lấy nguồn: "left" là pad 1 của tụ bulk (x = cx-2.95), "right" là góc dưới của nhánh phải. (c_via giữ lại cho tương thích.)
    """
    d.at(J, cx, 3.65, 180, "Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695.")
    d.at(RB, cx - 1.45, 10.45, -90, "CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.3 mm về E so với pad B5 để pad 1 cách tuyến VBUS trái 0.33 mm.")
    d.at(RA, cx + 0.95, 10.45, -90, "CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2.")
    d.at(C, cx - 3.9, 10.45, 180, "Tụ bulk nằm ngang dưới pad VBUS trái: tâm pad 1 nằm trên tung độ y=10.45 của tuyến VBUS chui giữa các pad điện trở CC, lệch 0.5 mm về W so với pad VBUS để courtyard không chạm courtyard điện trở CC2; pad GND quay ra mép W.")
    d.r("CC2", f"{J}.B5", f"z:{RB}.1", why="Thẳng ra khỏi pad, một đoạn chéo 0.3 mm nằm giữa khe 0.8 mm, rồi thẳng vào pad theo trục pad.")
    d.r("CC1", f"{J}.A5", f"z:{RA}.1", why="Như CC2, đoạn chéo về phía W.")
    d.r(net, f"{J}.A9", f"z:{C}.1", f"x={cx + 2.25}", "ne 0.2", f"{J}.A4", w=0.4,
        why="Pad VBUS trái thẳng xuống, một đoạn chéo 0.5 mm giữa khe 1.3 mm, vào pad tụ bulk từ phía trên đúng trục; đi XUYÊN QUA pad tụ, rời pad sang phải đúng trục "
            "rồi chui giữa hai pad của hai điện trở CC (khe 0.85 mm) sang pad VBUS phải: không via, không nhánh cụt vào tụ.")
    d.r("GND", f"{RB}.2", f"x={cx - 0.25}", "via", "layer=F.Cu", f"{RA}.2", w=0.4,
        why="Hai pad GND của điện trở CC chung một via nằm chính giữa khe 1.45 mm giữa hai pad: via không đè lên pad nào, track vào hai pad theo trục pad.")
    d.gv(f"{C}.2", "n 1.25", w=0.5, why="Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector.")
    d.r("GND", f"{J}.A12", f"x={J}.SH#3", f"{J}.SH#3", w=0.4, why="Pad GND trái ra ngang theo trục pad sang chân vỏ xuyên lỗ (làm via), rồi lên tâm chân vỏ.")
    d.r("GND", f"{J}.A1", f"x={J}.SH#1", f"{J}.SH#1", w=0.4, why="Pad GND phải ra ngang theo trục pad sang chân vỏ, rồi lên tâm chân vỏ.")
    if tvs:
        d.at(tvs, cx + 3.835, 9.6, 0, "TVS ngay cạnh pad VBUS phải (khe 0.86 mm; tham chiếu IC ESD: 1.66–2.70 mm): anode nằm thẳng dưới trục chân vỏ connector.")
        d.r(net, [cx + 2.45, 9.6], f"{tvs}.1", w=0.3, why="Cathode vào tuyến VBUS, 0.9 mm, thẳng trục pad.")
        d.r("GND", f"{tvs}.2", [cx + 4.32, 7.695], w=0.3,
            why="Anode lên thẳng theo trục pad tới chân vỏ xuyên lỗ, nhập vào track GND của pad A1 ngay trong pad chân vỏ: đường xả ngắn nhất về vỏ connector.")
    d.unverify("Tuyến VBUS 0.4 mm chạy dưới thân hai điện trở CC (0603): qua DRC, chưa kiểm với quy định lắp ráp của nhà sản xuất.")
    return {"left": f"{C}.1", "left_x": round(cx - 2.95, 4), "right": (cx + 2.45, 10.25)}


VBUS_LINK_WHY = ("Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.25 mm (IPC-2221: ~0.9 A cho 10 °C) để chỗ gập nằm cách mép pad "
                 "0.14 mm (không đoạn chéo nào lấn vào pad) mà vẫn cách lỗ định vị 0.28 mm.")


def vbus_link(d, cx, J="J1", net="VBUS"):
    """Tuyến nối hai pad VBUS của USB-C phía bắc hàng pad (dùng khi phía nam hàng pad dành cho cặp dữ liệu)."""
    d.r(net, f"{J}.A9", "y=6.83", "ne 0.93", f"x={cx + 1.52}", "se 0.93", f"{J}.A4", w=0.25, why=VBUS_LINK_WHY)


def usb_shield_gnd(d, J="J1"):
    """Hai pad GND của USB-C ra ngang theo trục pad sang chân vỏ xuyên lỗ (làm via), rồi lên tâm chân vỏ."""
    d.r("GND", f"{J}.A12", f"x={J}.SH#3", f"{J}.SH#3", w=0.4, why="Pad GND trái ra ngang theo trục pad sang chân vỏ, rồi lên tâm chân vỏ.")
    d.r("GND", f"{J}.A1", f"x={J}.SH#1", f"{J}.SH#1", w=0.4, why="Pad GND phải ra ngang theo trục pad sang chân vỏ, rồi lên tâm chân vỏ.")


def ldo_ap2112(d, ux, uy, U="U1", CI="C1", CO="C2", vin="+5V", vout="+3V3", en_tie=True, ci_via=True):
    """AP2112K đi từ W sang E (từ T10). Tụ vào nằm trên đường nguồn, EN nối VIN dưới thân IC."""
    d.at(CI, ux - 3.3, uy - 0.175, -90, "Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm (tham chiếu 0.98): đủ chỗ để đoạn chéo 0.6 mm của đường GND nằm gọn giữa hai mép pad.")
    d.at(U, ux, uy, 0, "VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra.")
    d.at(CO, ux + 3.1, uy - 0.175, -90, "Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66).")
    if en_tie:
        d.r(vin, f"{U}.1", f"x={ux - 0.275}", "se 0.275", f"y={uy + 0.675}", "sw 0.275", f"{U}.3", w=0.4,
            why="EN nối VIN dưới thân SOT-23-5 (khe 0.95 mm) để không chắn chân GND khỏi tụ vào; mỗi đầu ra khỏi pad 0.2 mm thẳng (nửa bề rộng track) rồi mới vát.")
    d.r("GND", f"{U}.2", f"z:{CI}.2", w=0.4,
        why="Chân GND về pad GND của tụ vào: thẳng ra khỏi pad chân IC, một đoạn chéo 0.6 mm giữa khe (bước chân SOT-23 0.95 mm, bước pad 0603 1.55 mm), rồi thẳng vào pad tụ theo trục pad.")
    if ci_via:
        d.gv(f"{CI}.2", "s 1.05", w=0.5)
    d.r(vout, f"{U}.5", f"{CO}.1", w=0.5, why="VOUT thẳng vào tụ ra.")
    d.gv(f"{CO}.2", "s 1.05", w=0.5)
    return {"in": (ux - 3.3, uy - 0.95), "pin": f"{U}.1", "out": f"{CO}.1"}


def ldo_ams1117(d, ux, uy, U="U1", CI="C1", CO="C2", vin="+5V", vout="+3V3"):
    """AMS1117 SOT-223 (từ T09): ba chân quay về W, tab quay về E. VIN ở dưới (y=uy+2.3), GND ở trên."""
    d.at(U, ux, uy, 0, "Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải.")
    d.at(CI, ux - 5.9, uy + 3.25, -90, "Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm.")
    d.at(CO, ux - 5.9, uy - 0.95, 90, "Tụ ra: pad 1 cùng tung độ chân VOUT, pad GND cùng phía chân GND; khe 1.03 mm (tham chiếu 0.93): đủ chỗ để đoạn chéo 0.4 mm của đường GND rộng 0.6 mm nằm gọn giữa hai mép pad.")
    d.r(vout, f"{CO}.1", f"{U}.2#1", f"{U}.2#2", w=0.8, why="Tụ ra -> chân VOUT -> tab; đoạn dưới thân cũng là đồng tản nhiệt.")
    d.r("GND", f"{U}.1", f"z:{CO}.2", w=0.6,
        why="Chân GND về pad GND của tụ ra: thẳng ra khỏi pad chân IC, một đoạn chéo 0.4 mm giữa khe (bước chân SOT-223 2.3 mm, bước pad 0805 1.9 mm), rồi thẳng vào pad tụ theo trục pad.")
    d.gv(f"{CI}.2", f"x={ux - 4.6}", w=0.6)
    d.unverify("Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.")
    return {"in": f"{CI}.1", "pin": f"{U}.3", "tab": (ux + 3.15, uy)}


def usb_esd(d, cx, J="J1", RA="R1", RB="R2", C="C1", D="D1", U="U1", net="VBUS"):
    """USB-C có D+/D-, TVS trên VBUS và USBLC6-2SC6 trên cặp dữ liệu, miệng ra cạnh N.

    Hai pad D- nối bằng chữ U phía bắc hàng pad, hai pad D+ bằng chữ U phía nam (như T28).
    USBLC6 xoay 90° đặt xuyên dòng ngay dưới connector: D+ vào chân 6 ra chân 1, D- vào chân 4 ra chân 3.
    IC lệch 0.2 mm về W so với trục connector để chân 4 nằm đúng dưới pad B7: D- là một đoạn thẳng; D+ rời đáy chữ U
    bằng một đoạn chéo. D- dài hơn ở đoạn này 0.9 mm, bù cho các khối phía sau nơi D+ thường dài hơn.
    Trả về tên pad nơi cặp dữ liệu đi tiếp.
    """
    ux, uy = round(cx - 0.2, 4), 12.2
    d.at(J, cx, 3.65, 180, "Miệng USB-C ra cạnh N. Sau khi xoay 180°, hàng pad từ W sang E: GND, VBUS, CC2, SBU1, D+, D-, D+, D-, CC1, SBU2, VBUS, GND.")
    d.at(U, ux, uy, 90, "IC ESD xuyên dòng ngay dưới connector (khe 1.98 mm tới pad D-; tham chiếu 1.66–2.70): hàng trên là chân 6 (D+), 5 (VBUS), 4 (D-), khớp thứ tự D+ W / D- E của connector; chân 4 nằm đúng dưới pad B7.")
    d.at(RB, cx - 2.65, 11.45, -90, "CC2 ở bên trái IC ESD; khe 1.81 mm tới pad CC2 (tham chiếu 1.26–2.40).")
    d.at(RA, cx + 2.55, 11.45, -90, "CC1 ở bên phải IC ESD, cùng tung độ với điện trở CC2; khe 1.81 mm, nhường chỗ cho nhánh VBUS chạy thẳng phía trên.")
    d.at(D, cx + 3.8, 10.235, -90, "TVS: cathode nằm trên nhánh VBUS đi ra, cùng tung độ với pad 1 của tụ bulk; khe 1.27 mm tới pad VBUS phải.")
    d.at(C, cx + 5.35, 10.7, -90, "Tụ bulk ở cuối nhánh VBUS, sau TVS.")
    d.r("USB_DN", f"{J}.A7", "y=6.7", "ne 0.2", f"x={cx + 0.55}", "se 0.2", f"{J}.B7",
        why="Hai pad D- nối bằng chữ U phía bắc hàng pad, dưới thân connector.")
    d.r("USB_DP", f"{J}.B6", "y=8.7", "se 0.2", f"x={cx + 0.05}", "ne 0.2", f"{J}.A6",
        why="Hai pad D+ nối bằng chữ U phía nam; hai chữ U lồng nhau thay cho cặp via.")
    d.r("USB_DN", f"{J}.B7", f"{U}.4", f"{U}.3", why="D- thẳng xuống chân 4, đi tiếp dưới thân IC sang chân 3 (xuyên dòng): một đường thẳng.")
    d.r("USB_DP", [cx - 0.75, 8.7], "sw 0.4", f"{U}.6", f"{U}.1",
        why="D+ tách khỏi chữ U ở cuối nhánh xuống từ pad B6 (không vẽ đè lên nhánh đó, không gập ngược hướng): chéo 0.4 mm sang cột chân 6, xuống chân 6 rồi đi tiếp dưới thân IC sang chân 1.")
    d.r("CC2", f"{J}.B5", f"z:{RB}.1", why="Thẳng ra khỏi pad, một đoạn chéo 0.9 mm sang trái nằm giữa khe 1.8 mm, rồi thẳng xuống pad điện trở theo trục pad.")
    d.r("CC1", f"{J}.A5", "y=10.0", "se 0.625", f"{RA}.1",
        why="Thẳng xuống dọc IC ESD, vát 45° rồi vào pad điện trở từ phía W theo trục pad (0.2 mm thẳng trước mép pad): "
            "đi chéo sớm hơn sẽ áp sát nhánh VBUS phía trên.")
    d.r(net, f"{J}.A9", "y=6.83", "ne 0.93", f"x={cx + 1.52}", "se 0.93", f"{J}.A4", w=0.25,
        why="Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị (như T24). Rộng 0.25 mm (IPC-2221: ~0.9 A cho 10 °C) "
            "để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà vẫn cách lỗ định vị 0.28 mm.")
    d.r(net, f"{J}.A4", "y=9.35", "se 0.4", f"{D}.1", f"{C}.1", w=0.4, why="Nhánh VBUS ra phía E: xuống, vát 45°, rồi một đoạn thẳng qua pad TVS tới pad tụ bulk.")
    d.r(net, [cx + 2.45, 9.0], "via", f"s:{ux},{uy - 2.25}", "via", "layer=F.Cu", f"{U}.5", w=0.4,
        why="Chân VBUS của IC ESD nằm giữa D+ và D-: không có đường cùng lớp, phải nhảy 3.0 mm qua B.Cu bằng hai via; via đầu nằm trên đoạn VBUS đi xuống, ngay dưới pad.")
    d.gv(f"{U}.2", f"y={round(uy + 0.05, 4)}", w=0.3,
         why="Chân GND của IC ESD: via nằm dưới thân IC, giữa pad GND (khe 0.13 mm) và pad VBUS (khe 0.23 mm), để trục giữa hai đường dữ liệu phía sau IC trống cho cặp D+/D- chụm lại.")
    d.gv(f"{D}.2", "s 0.9", w=0.3, why="Anode TVS xuống mặt GND.")
    d.gv(f"{RB}.2", "s 0.975")
    d.gv(f"{RA}.2", "s 0.975")
    d.gv(f"{C}.2", "s 1.05", w=0.5)
    d.r("GND", f"{J}.A12", f"x={J}.SH#3", f"{J}.SH#3", w=0.4, why="Pad GND trái ra ngang theo trục pad sang chân vỏ, rồi lên tâm chân vỏ.")
    d.r("GND", f"{J}.A1", f"x={J}.SH#1", f"{J}.SH#1", w=0.4, why="Pad GND phải ra ngang theo trục pad sang chân vỏ, rồi lên tâm chân vỏ.")
    d.unverify("Đồng F.Cu dưới thân connector USB-C (chữ U của D- và tuyến VBUS 0.25 mm): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.")
    d.accept("Hai via trên VBUS cho chân 5 của USBLC6: chân này bị kẹp giữa hai đường dữ liệu.")
    return {"dp": f"{U}.1", "dn": f"{U}.3", "x_dp": ux - 0.95, "x_dn": ux + 0.95, "vbus_east": f"{C}.1"}


def stm8_west(d, ux, uy, U="U1", CV="C1", CD="C2", RN="R1", J="J1", vdd="+5V", under_via=True):
    """Nửa W của lõi STM8S003 (từ T18): header nguồn, tụ VCAP, tụ VDD, R kéo NRST. Chip không xoay, tâm (ux, uy)."""
    d.at(U, ux, uy, 0, "Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn.")
    d.at(CV, ux - 5.3, uy + 0.85, 90, "Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. "
                                      "Khe 1.23 mm là chỗ để các đoạn chéo của GND và VDD nằm gọn giữa mép pad chân IC và mép pad tụ.")
    d.at(CD, ux - 5.3, uy + 3.85, -90, "Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34).")
    d.at(RN, ux - 6.15, uy - 2.0, 0, "R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.33 mm).")
    if J:
        d.at(J, ux - 8.5, uy + 3.075, 180, "Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên.")
        d.r(vdd, f"{J}.1", f"{CD}.1", w=0.5, why="Nguồn vào thẳng tới pad tụ 100n, vào pad từ phía W theo trục pad.")
    d.r(vdd, f"{U}.9", f"z:{CD}.1", w=0.4,
        why="Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm.")
    if J:
        d.r(vdd, [ux - 6.975, uy + 3.075], f"{RN}.1", w=0.4, why="Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R.")
    else:
        d.r(vdd, f"{RN}.1", f"y={uy + 2.675}", "se 0.4", f"{CD}.1", w=0.4,
            why="Nhánh nối pad 1 của R kéo NRST với pad tụ VDD, đi ngoài hai tụ, vát 45° rồi vào pad tụ từ phía W theo trục pad.")
    d.r("VCAP", f"{U}.8", f"{CV}.1", why="Một đoạn thẳng 2.4 mm, không nhánh, không via.")
    d.r("GND", f"{U}.7", f"z:{CV}.2", why="VSS về pad GND của tụ VCAP: thẳng ra khỏi pad chân IC, một đoạn chéo 0.9 mm giữa khe, thẳng vào pad tụ theo trục pad.")
    if under_via:
        d.gv(f"{U}.7", f"x={ux - 1.2}", w=0.3, why="Via GND dưới thân chip: VSS xuống mặt B.Cu ngay tại chân.")
    else:
        d.gv(f"{CV}.2", "n 1.025", w=0.3, why="Via GND của VSS/tụ VCAP ngay trên pad tụ (dưới thân chip dành cho track tín hiệu).")
    d.gv(f"{CD}.2", f"x={ux - 6.4}", why="Via hồi của tụ 100n.")
    d.r("NRST", f"{U}.4", f"z:{RN}.2", why="Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad.")


def stm8_east_t18(d, ux, uy, U="U1", CD="C2", J2="J2", xj=None, trunk=3.9, vdd="+5V"):
    """Nửa E kiểu T18: header SWIM xoay 180° (GND, NRST, SWIM, nguồn từ trên xuống); NRST chui dưới thân chip ra phía bắc, nguồn vòng phía nam."""
    xj = ux + 8.2 if xj is None else xj
    d.at(J2, xj, uy + trunk, 180, "Cạnh E, xoay 180°: NRST đến từ phía trên chip, nguồn đến từ phía dưới chip, không net nào bắt chéo.")
    d.r(vdd, [ux - 4.6125, uy + 3.075], f"se {round(trunk - 3.075, 4)}", f"x={J2}.1", w=0.4,
        why="Nguồn sang header SWIM vòng dưới chip: tách khỏi đoạn thẳng 0.21 mm ngay sau mép pad tụ 100n (lấy từ pad tụ chứ không từ chân IC), chéo xuống dưới hàng chân rồi thẳng tới chân vuông của header theo trục pad.")
    d.r("NRST", f"{U}.4", f"x={ux - 1.8}", "ne 0.3", f"y={uy - 3.6}", "ne 0.3", f"x={round(xj - 0.07 - trunk, 4)}", f"se {round(trunk - 1.18, 4)}", f"{J2}.3",
        why="NRST chui dưới thân TSSOP (khe 4.25 mm), ra ở đầu trên chip, chạy dọc cạnh N, chéo xuống rồi 0.4 mm thẳng vào chân header. Không via.")
    d.r("SWIM", f"{U}.18", f"x={ux + 3.9}", f"d:{J2}.2", why="Ra khỏi hàng pad 0.7 mm rồi gập 45° xuống header.")


def stm8_east_n(d, ux, uy, U="U1", RN="R1", J2="J2", xj=None, top=-4.7, loop_x=None, vdd="+5V", drop=0.0, entry="w"):
    """Nửa E kiểu N: header SWIM không xoay (nguồn, SWIM, NRST, GND từ trên xuống); nguồn đi vòng phía bắc, SWIM thẳng.

    loop_x: hoành độ đoạn dọc của NRST khi nó đi vòng phía nam rồi lên header (None: không đi dây NRST ở đây).
    drop:   hạ header xuống bấy nhiêu mm so với chân 18 (SWIM gập 45° một lần) khi chân 19 có linh kiện ngay cạnh.
    entry:  "w" - nguồn chéo xuống hàng chân rồi vào chân vuông từ phía W; "n" - đi tiếp tới trên chân rồi xuống từ phía N
            (dùng khi có linh kiện nằm ngay trước chân 1 của header).
    """
    d.at(J2, xj, uy - 4.165 + drop, 0, "Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới.")
    if entry == "n":
        d.r(vdd, f"{RN}.1", f"y={uy + top + 0.3}", "ne 0.3", f"x={round(xj - 0.25, 4)}", "se 0.25", f"{J2}.1", w=0.4,
            why="Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. "
                "Tuyến chạy phía trên các linh kiện nằm trước header, vát 45° rồi xuống chân vuông từ phía N theo trục pad.")
    else:
        d.r(vdd, f"{RN}.1", f"y={uy + top + 0.3}", "ne 0.3", f"x={round(xj - 1.3 - (-4.165 + drop - top), 4)}", f"se {round(-4.165 + drop - top, 4)}", f"{J2}.1", w=0.4,
            why="Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. "
                "Cuối tuyến chéo xuống hàng chân rồi 0.45 mm thẳng vào chân vuông của header theo trục pad.")
    if drop:
        d.r("SWIM", f"{U}.18", f"x={ux + 3.75}", f"se {drop}", f"{J2}.2", why="Gập 45° ngay sau hàng pad để tránh linh kiện của chân 19, rồi thẳng.")
    else:
        d.r("SWIM", f"{U}.18", f"{J2}.2", why="Thẳng.")
    if loop_x is not None:
        d.r("NRST", f"{U}.4", f"x={ux - 1.8}", "se 0.3", f"y={uy + 4.5}", "se 0.3", f"x={loop_x - 0.3}", "ne 0.3", f"y={uy + 0.915 + drop + (xj - loop_x)}", f"d:{J2}.3",
            why="NRST chui dưới thân TSSOP, ra ở đầu dưới chip, vòng phía nam rồi lên chân 3 của header. Không via.")


def nmos_channel(d, qx, qy, Q, RS, RP, pwm, gate):
    """Một kênh MOSFET low-side đi từ N xuống S (xoay từ T29). Tâm MOSFET (qx, qy); PWM vào ở pad 1 của RS tại (qx+0.95, qy-4.325).

    Hai điện trở đứng song song phía trên MOSFET; một track có thể chạy ngang y = qy-3.5 chui dưới thân cả hai (khe 0.85 mm).
    """
    d.at(Q, qx, qy, -90, "MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải.")
    d.at(RS, qx + 0.95, qy - 3.5, -90, "R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08).")
    d.at(RP, qx - 1.1, qy - 3.5, 90, "R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên. "
                                     "Cách R nối tiếp 2.05 mm để một track 0.25 mm chui giữa hai điện trở còn đủ 0.2 mm thẳng trước mép pad.")
    d.r(gate, f"{RS}.2", f"{Q}.1", why="R nối tiếp thẳng xuống chân G, 1.6 mm.")
    d.r(gate, f"{RS}.2", f"{RP}.1", why="Sang R kéo xuống, 2.05 mm, thẳng trục hai pad.")
    d.gv(f"{RP}.2", "n 0.975", w=0.3, why="Via GND của R kéo xuống.")
    d.gv(f"{Q}.2", "s 1.5375", w=0.5, why="Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu.")
    return {"pwm": f"{RS}.1", "drain": f"{Q}.3"}


def stm8_nrst_bcu(d, ux, uy, U="U1", J2="J2"):
    """NRST nhảy qua B.Cu: một via dưới thân chip tại đầu trong của chân 4, rồi B.Cu đi thẳng tới chân xuyên lỗ số 3 của header."""
    d.r("NRST", f"{U}.4", f"x={ux - 1.5}", "via", f"d:{J2}.3",
        why="NRST ở cột trái còn header nạp ở cạnh E; phía nam chip dành cho các đường PWM và phía bắc cho nguồn, nên NRST xuống B.Cu dưới thân chip. Đầu kia là chân xuyên lỗ của header nên không cần via thứ hai.")
    d.accept("Một via trên NRST: mọi hướng cùng lớp quanh chip đã dùng cho nguồn (bắc), SWIM (đông) và PWM (nam).")


def rs485_block(d, ux, uy, U="U1", C="C1", J="J2", RT="R1", RU="R2", RD="R3", DA=None, DB=None, vcc="+3V3", trunk_y=-3.1):
    """SP3485 + đầu cuối 120R + bias, connector bus ở phía W (từ T38). Tâm IC (ux, uy), IC xoay 180°.

    Chân A/B của IC cách nhau 1.27 mm, chân connector 2.0 mm. Mỗi đường rời pad IC thẳng theo trục pad, lệch 0.365 mm bằng MỘT đoạn
    chéo 45° nằm ngoài mọi pad, rồi chạy thẳng ở y = uy -/+ 1.0 xuyên qua pad bias (và pad TVS) tới connector. Điện trở 120R nằm ngang
    giữa hai đường, mỗi pad nối với đường của nó bằng một nhánh thẳng vào đúng trục pad: không track nào cắt mép pad lệch trục hay chéo.
    DA/DB: TVS trên A và B đặt đứng ngay sau connector. trunk_y: tung độ (so với uy) của trunk nguồn mà nhánh VCC tách ra.
    Trả về toạ độ các điểm phía MCU.
    """
    shift = 1.0 if DA else 0.0
    d.at(U, ux, uy, 180, "Xoay 180°: cột chân 5-8 (GND, A, B, VCC) quay về connector bus, cột 1-4 (RO, RE#, DE, DI) quay về MCU.")
    d.at(J, ux - 10.45 - shift, uy - 1.0, -90, "Connector bus phía W; A ở trên, B ở dưới, đối xứng qua trục giữa chân A/B của IC.")
    d.at(RT, ux - 5.25, uy, 0, "Điện trở đầu cuối 120R nằm ngang GIỮA hai đường A và B ngay sau chân IC (khe 1.3 mm): pad 1 nối lên đường A, pad 2 nối xuống đường B, mỗi nhánh thẳng 1.0 mm vào đúng trục pad.")
    d.at(RU, ux - 7.5, uy - 1.825, -90, "Bias A lên nguồn: pad 2 nằm trên đường A.")
    d.at(RD, ux - 7.5, uy + 1.825, -90, "Bias B xuống GND: đối xứng với bias A.")
    d.at(C, ux - 3.25, uy + 3.5, 180, "Tụ 100n ngay dưới chân VCC (chân 8): pad 1 nằm thẳng dưới tâm pad chân 8, khe 0.82 mm (tham chiếu 0.0–1.48); đường nguồn đi ra từ gầm chip vào pad 1 từ phía E.")
    a_path = [f"{U}.6", f"x={ux - 3.65}", "nw 0.365", f"{RU}.2"] + ([f"{DA}.1"] if DA else []) + [f"{J}.1"]
    b_path = [f"{U}.7", f"x={ux - 3.65}", "sw 0.365", f"{RD}.1"] + ([f"{DB}.1"] if DB else []) + [f"{J}.2"]
    d.r("RS485_A", *a_path, w=0.3,
        why="A: chân 6 -> 0.2 mm thẳng -> một đoạn chéo 0.365 mm -> thẳng xuyên qua pad bias -> (pad TVS) -> connector, một lớp, không via. "
            "Mọi pad trên đường đều được cắt vuông góc, đúng trục.")
    d.r("RS485_B", *b_path, w=0.3, why="B: ảnh gương của A nên hai net dài bằng nhau.")
    d.r("RS485_A", [ux - 6.075, uy - 1.0], f"{RT}.1", w=0.3, why="Nhánh 1.0 mm từ đường A xuống pad 1 của 120R, vào pad từ phía trên theo trục pad.")
    d.r("RS485_B", [ux - 4.425, uy + 1.0], f"{RT}.2", w=0.3, why="Nhánh 1.0 mm từ đường B lên pad 2 của 120R, vào pad từ phía dưới theo trục pad.")
    d.accept("RS485_A/RS485_B không đi sát nhau như một cặp: hai đường song song, khe 1.7 mm, hai bên điện trở đầu cuối 120R nằm ngang giữa chúng "
             "(connector bước 2.0 mm, chân IC bước 1.27 mm); chúng là ảnh gương của nhau nên lệch chiều dài 0.00 mm. "
             "KiCad không coi hai net này là cặp vi sai vì tên không có hậu tố P/N hay +/-.")
    if DA:
        d.at(DA, ux - 8.75, uy - 1.485, 90, "TVS của A đứng ngay sau connector: cathode trên đường A, khe 1.7 mm; xung gặp TVS trước mọi linh kiện khác.")
        d.at(DB, ux - 8.75, uy + 1.485, -90, "TVS của B, đối xứng.")
        d.gv(f"{DA}.2", "n 0.9", w=0.3, why="Anode TVS của A xuống mặt GND.")
        d.r("GND", f"{DB}.2", "s 0.68", w=0.3, why="Anode TVS của B xuống thẳng track GND của connector.")
    d.r(vcc, [ux - 0.7, uy + trunk_y], f"y={uy + 3.1}", "sw 0.4", f"{C}.1", f"{U}.8", w=0.4,
        why="VCC nằm ở góc dưới phía bus: nhánh nguồn chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, vát 45° rồi vào pad tụ 100n từ phía E theo trục pad, "
            "gặp pad tụ TRƯỚC rồi mới lên thẳng tâm pad chân VCC (1.6 mm). Vào ngang, ra dọc: không tạo góc nhọn tại pad tụ.")
    d.gv(f"{C}.2", "s 1.05")
    d.gv(f"{U}.5", f"x={ux - 4.0}")
    d.r("GND", f"{RD}.2", f"z:{J}.3", w=0.4, why="R bias về chân GND của connector bus: thẳng ra khỏi pad, một đoạn chéo 0.35 mm giữa khe, thẳng vào chân.")
    return {"trunk_y": uy + trunk_y, "bias": f"{RU}.1", "bias_x": ux - 7.5, "DI": f"{U}.4", "DE": f"{U}.3", "RE": f"{U}.2", "RO": f"{U}.1"}


def ch340_r180(d, chip_x, cy, U, J2, start_p, start_n, *path, tx="UART_TX", rx="UART_RX"):
    """CH340C xoay 180° đặt dưới connector USB: chân 1-8 ở cột E, VCC (chân 16) ở góc dưới W.

    start_p, start_n: hai điểm đầu của cặp D+/D- (cách nhau 0.5 mm, D+ ở phía W); path: token thêm cho đường tâm trước khi vào gầm chip.
    Cặp đi dưới thân chip như một cặp, gập 45° sang E tại đường giữa chân 6 và chân 5, rồi tách đối xứng vào đầu trong của hai pad.
    TXD/RXD ra phía E rồi xuống connector UART ở cạnh S.
    """
    yj = cy + 7.5
    d.at(U, chip_x, cy, 180, "CH340C xoay 180°: UD+/UD- ở cột E nhận cặp dữ liệu từ dưới thân chip đúng thứ tự (D+ làn W -> chân dưới, D- làn E -> chân trên), không via.")
    d.at(J2, chip_x + 2.05, yj, 0, "Cạnh S; GND, TX, RX từ W sang E, khớp TXD (trong) / RXD (ngoài) đi xuống ở phía E chip.")
    d.pair("USB_DP", "USB_DN", start_p, start_n, *path, f"y={round(cy - 1.77, 4)}", "se 0.5", f"x={round(chip_x + 0.915, 4)}",
           tail_p=["se 0.385", f"{U}.5"], tail_n=["ne 0.385", f"{U}.6"],
           why="Cặp D+/D- đi như một cặp (hai track 0.25 mm, khe 0.25 mm) dưới thân chip, gập 45° sang E tại đường giữa chân 6 và chân 5, "
               "rồi tách đối xứng: mỗi track chéo ra 0.385 mm và vào đầu trong của pad theo trục pad (0.2 mm thẳng trước mép pad). D- ở phía trong chỗ gập nên vào chân 6 (trên), D+ vào chân 5.")
    d.gv(f"{U}.1", f"x={chip_x + 0.9}", why="Chân GND của CH340C: via dưới thân chip ngay tại đầu trong của pad.")
    d.r(tx, f"{U}.2", f"x={chip_x + 3.75}", "se 0.3", f"{J2}.2", why="TXD ra E, gập xuống thẳng chân 2 của connector.")
    d.r(rx, f"{U}.3", f"x={chip_x + 4.25}", "se 0.3", f"y={yj - 2.7}", "se 1.5", f"{J2}.3",
        why="RXD song song phía ngoài TXD, cách 0.25 mm, chéo 1.5 mm sang cột chân 3 rồi 0.3 mm thẳng xuống chân.")
    return yj


def frame(mx, my, rot):
    """Hệ toạ độ gắn với một linh kiện tâm (mx, my) xoay rot độ: trả về hàm đổi điểm cục bộ -> điểm trên board."""
    cos, sin = math.cos(math.radians(rot)), math.sin(math.radians(rot))

    def point(px, py):
        return [round(mx + px * cos + py * sin, 4), round(my - px * sin + py * cos, 4)]

    return point


def esp32_core(d, mx, my, rot=0, U="U1", CB="C1", CD="C2", RE="R1", CE="C3", en=True, en_feed=True):
    """ESP32-S3-WROOM-1 + tụ 10u/100n ở chân 3V3 + RC của EN. Toạ độ cục bộ: gốc ở tâm module, module không xoay.

    Anten nhô ra ngoài mép board (mép board trùng đường y cục bộ = -6.75), nên vùng cấm quanh anten nằm ngoài board.
    Bốn linh kiện đứng thành hai cột ngay ngoài cột chân 1-4 (GND, 3V3, EN):
        cột trong: tụ 100n (pad 1 ngang chân 3V3, pad GND ngang chân 1) và tụ EN (pad 1 ngang chân EN)
        cột ngoài: tụ 10u và R kéo EN.
    Nguồn đi một đường thẳng: điểm vào -> pad 10u -> pad 100n -> chân 2. Trả về hàm đổi toạ độ và điểm vào.
    """
    P = frame(mx, my, rot)
    d.rules["min_through_hole_diameter"] = 0.2
    d.at(U, mx, my, rot, "Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten.")
    d.at(CD, *P(-10.6, -4.765), rot + 90, "Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND).")
    d.at(CB, *P(-12.4, -4.94), rot + 90, "Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm).")
    d.r("+3V3", f"{CB}.1", f"{CD}.1", f"{U}.2", w=0.5, why="Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via.")
    if en:
        d.at(CE, *P(-10.6, -1.7), rot - 90, "Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3.")
        d.at(RE, *P(-12.4, -1.65), rot + 90, "R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm).")
        if en_feed:                                   # en_feed=False: thiết kế tự cấp +3V3 cho pad 1 của R kéo EN (trả về ở "re1")
            d.r("+3V3", P(-13.9, -3.99), P(-13.9, -1.225), P(-13.5, -0.825), f"{RE}.1", w=0.4, why="Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN.")
        d.r("EN", f"{U}.3", f"z:{CE}.1", f"{RE}.2",
            why="Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. Thẳng ra khỏi pad module, một đoạn chéo 0.245 mm giữa khe 0.63 mm, thẳng vào pad tụ theo trục pad.")
        d.gv(f"{CE}.2", P(-10.6, 0.1), w=0.3, why="Via GND của tụ EN.")
    d.r("GND", f"{U}.1", f"z:{CD}.2", w=0.3,
        why="Chân 1 (GND) của module về pad GND của tụ 100n: thẳng ra khỏi pad, một đoạn chéo 0.28 mm giữa khe 0.63 mm (bước chân module 1.27 mm, bước pad 0603 1.55 mm), thẳng vào pad tụ theo trục pad.")
    d.r("GND", f"{CB}.2", f"z:{CD}.2", w=0.25,
        why="Pad GND của tụ 10u sang pad GND của tụ 100n: đoạn chéo 0.35 mm nằm giữa khe 0.6 mm; 0.25 mm là bề rộng còn đủ 0.125 mm thẳng ở mỗi đầu (đường hồi chính của tụ 10u là via ngay cạnh pad).")
    d.gv(f"{CB}.2", P(-13.7, -5.89), w=0.5, why="Via hồi của tụ 10u/100n.")
    d.accept("Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.")
    d.unverify("Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).")
    return {"P": P, "vin": f"{CB}.1", "entry": P(-13.9, -3.99), "re1": f"{RE}.1", "re1_at": P(-12.4, -0.825)}


def boot_button(d, mx, my, SW="SW1", U="U1", drop=16.5):
    """Nút BOOT ở cạnh S, pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27) của module không xoay."""
    d.at(SW, mx + 5.6, my + drop, 0, "Cạnh S; pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27).")
    d.r("IO0", f"{U}.27", f"{SW}.1#2", f"{SW}.1#1",
        why="Thẳng xuống pad nút; rồi nối sang pad cùng số ở phía bên kia, dưới thân nút (hai pad 1 thông nhau trong nút nhưng DRC cần đồng).")
    d.gv(f"{SW}.2#1", "e 1.3", why="Via GND của nút BOOT, dưới thân nút.")


def usb_ch340_r0(d, cx, cy=17.7, J="J1", RA="R1", RB="R2", C="C1", U="U1", CV3="C2", v3_dx=-4.6, v3_net="V3", vbus="+5V"):
    """USB-C + CH340C không xoay, cặp D+/D- chui dưới thân chip vào chân 5/6 (từ T24). Không gồm VCC, TXD/RXD, DTR/RTS.

    Gồm cả tuyến nối hai pad VBUS và tụ bulk ở pad VBUS trái. Sau khối này: chân 2 (TXD), 3 (RXD) ở cột W; chân 16 (VCC), 14 (RTS#),
    13 (DTR#) ở cột E. Pad VBUS phải (A4) còn để ngỏ cho nhánh nguồn của thiết kế.
    """
    chip_x = cx + 0.25
    d.at(J, cx, 3.65, 180, "Miệng USB-C ra cạnh N.")
    d.at(RB, cx - 1.75, 10.45, -90, "CC2: thẳng dưới pad B5, khe 0.8 mm.")
    d.at(RA, cx + 0.95, 10.45, -90, "CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho linh kiện của nhánh VBUS phải); khe 0.8 mm.")
    d.at(C, cx - 4.2, 10.4, 180, "Tụ bulk nằm ngang dưới pad VBUS trái: pad 1 lệch 0.8 mm về W (courtyard không chạm điện trở CC2), mép trên pad cách pad connector 1.26 mm, vừa đủ cho đoạn chéo của VBUS; pad GND quay ra mép W.")
    vbus_link(d, cx, J, vbus)
    d.r(vbus, f"{J}.A9", f"z:{C}.1", w=0.4, why="Pad VBUS trái xuống tụ bulk: thẳng ra khỏi pad, một đoạn chéo 0.8 mm giữa khe 1.26 mm, rồi thẳng vào pad tụ từ phía trên theo trục pad.")
    d.at(U, chip_x, cy, 0, "CH340C ngay dưới connector: cặp D+/D- đi thẳng xuống, chui dưới thân SOIC và rẽ vào chân 5/6 từ đầu trong của pad.")
    d.at(CV3, chip_x + v3_dx, cy + 0.14, -90, "Tụ 100n của V3: pad 1 thẳng hàng chân 4.")
    d.r("USB_DP", f"{J}.B6", "y=6.7", "ne 0.2", f"x={cx + 0.05}", "se 0.2", f"{J}.A6", why="Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector.")
    d.r("USB_DN", [cx - 0.25, 8.8], f"x={cx + 0.55}", "ne 0.2", f"{J}.B7",
        why="Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via.")
    d.pair("USB_DP", "USB_DN", f"{J}.B6", f"{J}.A7", f"y={cy + 0.335}", tail_p=["sw 0.3", f"{U}.5"], tail_n=[f"y={cy + 1.605}", "sw 0.3", f"{U}.6"],
           why="Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. "
               "Hàng chân nằm dọc ngay bên cạnh cặp nên D+ (track phía W) rẽ vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6.")
    d.r("CC2", f"{J}.B5", f"{RB}.1", why="Thẳng.")
    d.r("CC1", f"{J}.A5", "y=8.75", "sw 0.3", f"{RA}.1",
        why="Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm), 0.18 mm thẳng vào pad theo trục pad.")
    d.r(v3_net, f"{U}.4", f"{CV3}.1", w=0.3, why="Chân V3 ra tụ 100n, thẳng.")
    d.gv(f"{U}.1", f"x={chip_x - 4.05}", why="Chân GND của CH340C.")
    d.gv(f"{CV3}.2", "s 1.05")
    d.gv(f"{RB}.2", "s 0.975")
    d.gv(f"{RA}.2", "s 0.975")
    d.gv(f"{C}.2", "n 1.25", w=0.5, why="Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector.")
    usb_shield_gnd(d, J)
    d.unverify("Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến VBUS 0.25 mm): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.")
    return chip_x
