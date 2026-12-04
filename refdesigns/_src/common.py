"""Các khối layout viết tay dùng lại giữa nhiều topology.

Mỗi khối là hình học đã được viết và kiểm DRC ở một thiết kế tham chiếu (ghi trong docstring),
rồi tịnh tiến tới vị trí mới. Không khối nào tự tìm đường.
"""
import math

from refkit.author import Design  # noqa: F401  (các file batch dùng lại)


def usb_power(d, cx, J="J1", RA="R1", RB="R2", C="C1", net="VBUS", tvs=None, side="w", bulk_dx=5.35):
    """USB-C chỉ lấy nguồn, miệng ra cạnh N (từ T01). cx: hoành độ tâm connector.

    Dòng nguồn đi MỘT đường, đúng thứ tự, không nhánh rẽ: nguồn cấp -> (TVS) -> pad tụ bulk -> tải (refkit/flow.py kiểm đúng điều này).
    Connector có HAI pad VBUS; chỗ hai pad gặp nhau quyết định thứ tự đó. Hai pad nối nhau phía bắc hàng pad (vbus_link), TRƯỚC mọi linh kiện;
    chỉ MỘT pad có đường đi ra: XUYÊN qua pad cathode của TVS nếu có (TVS không treo trên nhánh), tới pad 1 của tụ bulk; trunk của thiết kế rời pad tụ đi tiếp.
    Dòng của cả hai pad VBUS vì thế đều qua pad TVS rồi pad tụ trước khi tới tải.
    (Bản trước nối hai pad bằng một tuyến vòng phía nam hai điện trở CC và cho trunk tách ra bên dưới pad tụ: dòng của pad phải tới tải mà không qua tụ,
    và TVS treo trên một nhánh 0.9 mm.)
        side="w": tải ở phía nam. Pad VBUS trái đi thẳng xuống: TVS nằm ngang ngay dưới pad (khe 0.66 mm), tụ bulk nằm ngang bên dưới, pad 1 lệch 0.5 mm về W
                  (courtyard không chạm courtyard điện trở CC2), pad GND quay ra mép W; trunk rời pad tụ xuống dưới.
        side="e": tải ở phía đông/bắc (LDO ở góc NE). Pad VBUS phải đi xuống, vát 45° rồi chạy thẳng về E qua pad cathode của TVS tới pad 1 của tụ bulk
                  (cùng hình học với nhánh VBUS của usb_esd); trunk rời pad tụ lên phía bắc, đi phía E chân vỏ connector.
                  bulk_dx: hoành độ tụ bulk so với trục connector; 5.6 để mép trunk 0.5 mm cách chân vỏ 0.53 mm (mặc định 5.35: 0.28 mm).
    Chỗ lệch ngang nào cũng nằm trong một đoạn chéo 45° giữa khe hở hai mép pad.
    Hai pad GND của connector (A1/B12 và A12/B1) không đi dây và không cần via riêng: mỗi pad cách chân vỏ xuyên lỗ cùng net 0.27 mm trên vùng đổ đồng,
    chân vỏ là chỗ nối xuống mặt GND.
    Trả về điểm lấy nguồn: "tap" là pad 1 của tụ bulk, mọi tải của thiết kế lấy nguồn từ pad đó trở đi; "x", "y" là toạ độ pad đó.
    """
    d.at(J, cx, 3.65, 180, "Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695.")
    vbus_link(d, cx, J, net)
    yr, xb = 10.45, round(cx - 1.45, 4)
    if side == "e":
        xc, yc = round(cx + bulk_dx, 4), 9.75
        d.at(RB, xb, yr, -90, "CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.3 mm về E so với pad B5, đối xứng với điện trở CC1.")
        d.at(RA, cx + 0.95, yr, -90, "CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2; cách nhánh VBUS đi xuống 0.83 mm.")
        d.at(C, xc, 10.7, -90, "Tụ bulk ở cuối nhánh VBUS, ngay sau TVS: pad 1 cùng tung độ cathode TVS, pad GND quay xuống.")
        if tvs:
            d.at(tvs, cx + 3.8, 10.235, -90, "TVS: cathode nằm TRÊN nhánh VBUS đi ra, cùng tung độ với pad 1 của tụ bulk; khe 1.27 mm tới pad VBUS phải. Anode quay xuống.")
            d.r(net, f"{J}.A4", "y=9.35", "se 0.4", f"{tvs}.1", f"{C}.1", w=0.4,
                why="Pad VBUS phải thẳng xuống, vát 45°, rồi một đường thẳng về E đi XUYÊN qua pad cathode của TVS tới pad tụ bulk: nguồn -> TVS -> tụ, không nhánh rẽ. Trunk của thiết kế rời pad tụ lên phía bắc.")
            d.gv(f"{tvs}.2", "s 0.9", why="Anode TVS xuống mặt GND ngay dưới pad.")
        else:
            d.r(net, f"{J}.A4", "y=9.35", "se 0.4", f"{C}.1", w=0.4,
                why="Pad VBUS phải thẳng xuống, vát 45°, rồi một đường thẳng về E vào pad tụ bulk: nguồn -> tụ. Trunk của thiết kế rời pad tụ lên phía bắc.")
        d.gv(f"{C}.2", "s 1.05", why="Via hồi của tụ bulk ngay dưới pad GND.")
    elif tvs:
        xc, yc, yr, xb = round(cx - 2.95, 4), 11.35, 10.65, round(cx - 1.25, 4)
        d.at(RB, xb, yr, -90, "CC2: pad 1 quay lên; lệch 0.5 mm về E so với pad B5 để courtyard không chạm courtyard TVS, hạ 0.2 mm cho đoạn chéo 0.5 mm nằm trọn trong khe 0.93 mm.")
        d.at(RA, cx + 0.95, yr, -90, "CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2.")
        d.at(tvs, cx - 2.935, 9.4, 180, "TVS nằm ngang ngay dưới pad VBUS trái: cathode đúng trục pad VBUS (khe 0.66 mm), nằm TRÊN đường nguồn đi xuống; anode quay ra mép W, dưới chân vỏ connector.")
        d.at(C, cx - 3.9, yc, 180, "Tụ bulk nằm ngang ngay sau TVS: pad 1 lệch 0.5 mm về W so với cathode TVS (courtyard không chạm điện trở CC2), khe 0.90 mm vừa đủ cho đoạn chéo; pad GND quay ra mép W.")
        d.r(net, f"{J}.A9", f"{tvs}.1", f"z:{C}.1", w=0.4,
            why="Pad VBUS trái thẳng xuống, đi XUYÊN qua pad cathode của TVS (vào mép trên, ra mép dưới, đúng trục), một đoạn chéo 0.5 mm giữa khe 0.90 mm, rồi vào pad tụ bulk từ phía trên đúng trục: "
                "nguồn -> TVS -> tụ, không nhánh rẽ. Trunk của thiết kế rời pad tụ xuống dưới.")
        d.gv(f"{tvs}.2", "w 0.9", why="Anode TVS: via ngay ngoài đầu pad (khe 0.3 mm), thẳng dưới chân vỏ connector: dòng xung xuống mặt GND ngay tại TVS.")
        d.gv(f"{C}.2", "n 1.25", why="Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector.")
    else:
        xc, yc = round(cx - 2.95, 4), 10.45
        d.at(RB, xb, yr, -90, "CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.3 mm về E so với pad B5 để pad 1 cách tuyến VBUS trái 0.33 mm.")
        d.at(RA, cx + 0.95, yr, -90, "CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2.")
        d.at(C, cx - 3.9, yc, 180, "Tụ bulk nằm ngang dưới pad VBUS trái, lệch 0.5 mm về W so với pad VBUS để courtyard không chạm courtyard điện trở CC2; pad GND quay ra mép W. Pad 1 nằm trên đường nguồn đi xuống.")
        d.r(net, f"{J}.A9", f"z:{C}.1", w=0.4,
            why="Pad VBUS trái thẳng xuống, một đoạn chéo 0.5 mm giữa khe 1.3 mm, vào pad tụ bulk từ phía trên đúng trục; trunk của thiết kế rời pad này xuống dưới: nguồn -> tụ -> tải.")
        d.gv(f"{C}.2", "n 1.25", why="Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector.")
    d.r("CC2", f"{J}.B5", f"z:{RB}.1", why="Thẳng ra khỏi pad, một đoạn chéo nằm giữa khe, rồi thẳng vào pad theo trục pad.")
    d.r("CC1", f"{J}.A5", f"z:{RA}.1", why="Như CC2, đoạn chéo 0.3 mm về phía W.")
    d.gv(f"{RB}.2", f"x={round((xb + cx + 0.95) / 2, 4)}",
         why="Hai pad GND của điện trở CC chung một via nằm chính giữa khe giữa hai pad; hai pad nối với via qua vùng đổ đồng, không track.")
    d.unverify("Đồng F.Cu dưới thân connector USB-C (tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.")
    return {"tap": f"{C}.1", "left": f"{C}.1", "left_x": xc, "x": xc, "y": yc}


VBUS_LINK_WHY = ("Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị "
                 "(mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) "
                 "mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép.")


def vbus_link(d, cx, J="J1", net="VBUS", data=False):
    """Tuyến nối hai pad VBUS của USB-C phía bắc hàng pad. Hai pad gặp nhau Ở ĐÂY, trước mọi linh kiện: chỉ một pad có đường đi xuống,
    nên TVS và tụ bulk đứng nối tiếp trên đường đó nhận dòng của cả hai pad.

    data=True (connector có D+/D-): ngay phía bắc hàng pad còn chữ U nối hai pad của một đường dữ liệu (đáy chữ U ở y = 6.5). Đoạn ngang của tuyến nối
    lên cao thêm 0.225 mm (y = 5.675 thay cho 5.9) để cách chữ U đó 0.5 mm; ở y = 5.9 hai track chỉ cách nhau 0.275 mm trong khi phía bắc còn trống."""
    rise = 0.835 if data else 0.61
    note = (" Đoạn ngang ở y = 5.675: cách chữ U của đường dữ liệu bên dưới 0.5 mm." if data else "")
    d.r(net, f"{J}.A9", "y=7.17", "w=0.25", "y=6.83", "ne 0.32", "w=0.4", f"ne {rise}", f"x={round(cx + 2.13 - rise, 4)}", f"se {rise}", "w=0.25", "se 0.32", "y=7.17", "w=0.4", f"{J}.A4",
        w=0.4, why=VBUS_LINK_WHY + note)


def ldo_ap2112(d, ux, uy, U="U1", CI="C1", CO="C2", vin="+5V", vout="+3V3", en_tie=True, ci_via=True):
    """AP2112K đi từ W sang E (từ T10). Tụ vào nằm trên đường nguồn, EN nối VIN dưới thân IC."""
    d.at(CI, ux - 3.3, uy - 0.175, -90, "Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm (tham chiếu 0.98): vừa chỗ cho via GND chung của chân GND và tụ vào.")
    d.at(U, ux, uy, 0, "VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra.")
    d.at(CO, ux + 3.1, uy - 0.175, -90, "Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66).")
    if en_tie:
        d.r(vin, f"{U}.1", f"x={ux - 0.275}", "se 0.275", f"y={uy + 0.675}", "sw 0.275", f"{U}.3", w=0.4,
            why="EN nối VIN dưới thân SOT-23-5 (khe 0.95 mm) để không chắn chân GND khỏi tụ vào; mỗi đầu ra khỏi pad 0.2 mm thẳng (nửa bề rộng track) rồi mới vát.")
    if ci_via:
        d.gv(f"{CI}.2", "s 1.05")
    d.gv(f"{U}.2", "w 1.18", "s 0.2",
         why="Chân GND của LDO: via ngay ngoài đầu pad (khe 0.22 mm), giữa chân GND và pad GND của tụ vào (khe 0.21 mm): hai pad chung một đường xuống mặt GND. "
             "Via lệch 0.2 mm về S so với trục pad: đồng đổ lùi khỏi track VIN rộng 0.5 mm đúng 0.5 mm, via đứng đúng trục pad sẽ hở 0.1 mm vành ra ngoài đồng đổ.")
    d.r(vout, f"{U}.5", f"{CO}.1", w=0.5, why="VOUT thẳng vào tụ ra.")
    d.gv(f"{CO}.2", "s 1.05")
    return {"in": (ux - 3.3, uy - 0.95), "pin": f"{U}.1", "out": f"{CO}.1"}


def ldo_ams1117(d, ux, uy, U="U1", CI="C1", CO="C2", vin="+5V", vout="+3V3", ci="row", co="e"):
    """AMS1117 SOT-223 (từ T09): ba chân quay về W (phía nguồn vào), tab (VOUT) quay về E (phía tải). VIN ở dưới (y=uy+2.3), GND ở trên.

    Dòng đi một chiều, đúng thứ tự: nguồn vào -> pad tụ vào -> chân VIN | chân VOUT -> tab -> pad tụ ra -> tải.
    Tụ ra đứng ở PHÍA TAB, pad 1 nằm trên đường từ tab ra tải: tải lấy nguồn từ pad tụ, không lấy từ tab.
    (Bản trước đặt tụ ra ở phía W, trên một nhánh 2.75 mm rời chân 2, còn tải lấy nguồn từ tab: dòng tới tải không qua tụ.)
        co="e": tải ở phía E (hoặc chưa có tải): tụ đứng ngay ngoài tab, pad 1 cùng tung độ tâm tab, pad GND quay lên; tải rời pad tụ về E hoặc về S.
        co="s": LDO sát mép E, tải ở phía S: tụ nằm ngang ngay dưới tab, pad 1 nằm trên làn đi xuống, pad GND quay về W; tải rời pad tụ xuống dưới.
    Tụ vào:
        ci="row": nguồn đến từ W theo hàng ngang: tụ treo dưới đường nguồn, pad 1 cùng tung độ chân VIN.
        ci="trunk": nguồn đến theo một trunk đi dọc N -> S ở x = ux-5.15: tụ nằm ngang, pad 1 nằm trên trunk; trunk đi xuyên pad (vào mép trên, có thể đi tiếp qua mép dưới),
                    nhánh sang chân VIN rời pad về E.
    Trả về "in" (pad 1 tụ vào), "pin" (chân VIN), "out" (pad 1 tụ ra: nơi mọi tải lấy nguồn).
    """
    d.at(U, ux, uy, 0, "Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải.")
    if ci == "row":
        d.at(CI, ux - 5.9, uy + 3.25, -90, "Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm.")
        d.gv(f"{CI}.2", f"x={ux - 4.6}")
    else:
        d.at(CI, ux - 6.1, uy + 2.3, 180, "Tụ vào nằm ngang: pad 1 (phía E) nằm trên trunk nguồn đi dọc, cùng tung độ chân VIN (khe 0.50 mm); pad GND quay ra mép W.")
        d.gv(f"{CI}.2", "n 1.25", why="Via hồi của tụ vào ngay phía trên pad GND.")
    if co == "e":
        d.at(CO, ux + 5.4, uy - 0.95, 90, "Tụ ra đứng ngay ngoài tab, giữa tab và tải: pad 1 cùng tung độ tâm tab (khe 0.53 mm; tham chiếu ngoài 0.93), pad GND quay lên. Courtyard cách courtyard SOT-223 0.02 mm.")
        d.r(vout, f"{U}.2#1", f"{U}.2#2", f"{CO}.1", w=0.8,
            why="Chân VOUT -> tab (đoạn dưới thân cũng là đồng tản nhiệt) -> pad tụ ra, một đường thẳng. Tải lấy nguồn từ pad tụ ra trở đi: nguồn -> tụ -> tải.")
        d.gv(f"{CO}.2", "n 1.05", why="Via hồi của tụ ra ngay phía trên pad GND.")
    else:
        d.at(CO, ux + 2.2, uy + 4.6, 180, "Tụ ra nằm ngang ngay dưới tab: pad 1 (phía E) nằm trên làn đi xuống tải, khe 1.98 mm tới tab (courtyard chạm courtyard SOT-223); pad GND quay về W.")
        d.r(vout, f"{U}.2#1", f"{U}.2#2", f"{CO}.1", w=0.8,
            why="Chân VOUT -> tab (đoạn dưới thân cũng là đồng tản nhiệt) -> thẳng xuống pad tụ ra, vào mép trên đúng trục. Tải lấy nguồn từ pad tụ ra trở xuống: nguồn -> tụ -> tải.")
        d.gv(f"{CO}.2", "s 1.225", why="Via hồi của tụ ra ngay phía dưới pad GND.")
    if ci == "row":
        d.gv(f"{U}.1", "w 1.5", why="Chân GND của LDO: via ngay ngoài đầu pad (khe 0.20 mm).")
    else:
        d.gv(f"{U}.1", "n 1.25", why="Chân GND của LDO: via ngay phía trên pad (khe 0.20 mm); phía W của chân là trunk nguồn đi dọc.")
    d.unverify("Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân và đoạn sang tụ ra; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.")
    return {"in": f"{CI}.1", "pin": f"{U}.3", "out": f"{CO}.1"}


def usb_esd(d, cx, J="J1", RA="R1", RB="R2", C="C1", D="D1", U="U1", net="VBUS", bulk_dx=5.35):
    """USB-C có D+/D-, TVS trên VBUS và USBLC6-2SC6 trên cặp dữ liệu, miệng ra cạnh N.

    Hai pad D- nối bằng chữ U phía bắc hàng pad, hai pad D+ bằng chữ U phía nam (như T28).
    USBLC6 xoay 90° đặt xuyên dòng ngay dưới connector: D+ vào chân 6 ra chân 1, D- vào chân 4 ra chân 3.
    IC lệch 0.2 mm về W so với trục connector để chân 4 nằm đúng dưới pad B7: D- là một đoạn thẳng; D+ rời đáy chữ U
    bằng một đoạn chéo. D- dài hơn ở đoạn này 0.9 mm, bù cho các khối phía sau nơi D+ thường dài hơn.
    bulk_dx: hoành độ tụ bulk so với trục connector. Mặc định 5.35; thiết kế cho trunk rời pad tụ lên phía bắc, đi phía E chân vỏ connector, dùng 5.6
             để mép trunk 0.5 mm cách chân vỏ 0.53 mm (ở 5.35 chỉ 0.28 mm).
    Trả về tên pad nơi cặp dữ liệu đi tiếp.
    """
    ux, uy = round(cx - 0.2, 4), 12.2
    d.at(J, cx, 3.65, 180, "Miệng USB-C ra cạnh N. Sau khi xoay 180°, hàng pad từ W sang E: GND, VBUS, CC2, SBU1, D+, D-, D+, D-, CC1, SBU2, VBUS, GND.")
    d.at(U, ux, uy, 90, "IC ESD xuyên dòng ngay dưới connector (khe 1.98 mm tới pad D-; tham chiếu 1.66–2.70): hàng trên là chân 6 (D+), 5 (VBUS), 4 (D-), khớp thứ tự D+ W / D- E của connector; chân 4 nằm đúng dưới pad B7.")
    d.at(RB, cx - 2.65, 11.7, -90, "CC2 ở bên trái IC ESD; khe 2.06 mm tới pad CC2 (tham chiếu 1.26–2.40).")
    d.at(RA, cx + 2.55, 11.7, -90, "CC1 ở bên phải IC ESD, cùng tung độ với điện trở CC2; khe 2.06 mm: mép trên pad 1 cách nhánh VBUS chạy ngang phía trên 0.525 mm "
                                   "(trước đợt hai của lần soát thứ tám: 0.275 mm suốt 0.95 mm).")
    d.at(D, cx + 3.8, 10.235, -90, "TVS: cathode nằm trên nhánh VBUS đi ra, cùng tung độ với pad 1 của tụ bulk; khe 1.27 mm tới pad VBUS phải.")
    d.at(C, round(cx + bulk_dx, 4), 10.7, -90, "Tụ bulk ở cuối nhánh VBUS, sau TVS.")
    d.r("USB_DN", f"{J}.A7", "y=6.7", "ne 0.2", f"x={cx + 0.55}", "se 0.2", f"{J}.B7",
        why="Hai pad D- nối bằng chữ U phía bắc hàng pad, dưới thân connector.")
    d.r("USB_DP", f"{J}.B6", "y=8.7", "se 0.2", f"x={cx + 0.05}", "ne 0.2", f"{J}.A6",
        why="Hai pad D+ nối bằng chữ U phía nam; hai chữ U lồng nhau thay cho cặp via.")
    d.r("USB_DN", f"{J}.B7", f"{U}.4", f"{U}.3", why="D- thẳng xuống chân 4, đi tiếp dưới thân IC sang chân 3 (xuyên dòng): một đường thẳng.")
    d.r("USB_DP", [cx - 0.75, 8.7], "sw 0.4", f"{U}.6", f"{U}.1",
        why="D+ tách khỏi chữ U ở cuối nhánh xuống từ pad B6 (không vẽ đè lên nhánh đó, không gập ngược hướng): chéo 0.4 mm sang cột chân 6, xuống chân 6 rồi đi tiếp dưới thân IC sang chân 1.")
    d.r("CC2", f"{J}.B5", f"z:{RB}.1", why="Thẳng ra khỏi pad, một đoạn chéo 0.9 mm sang trái nằm giữa khe 1.8 mm, rồi thẳng xuống pad điện trở theo trục pad.")
    d.r("CC1", f"{J}.A5", "y=8.6", "se 0.26", "y=9.6", "se 0.18", "y=10.655", "se 0.22", f"{RA}.1",
        why="Rời pad 0.18 mm rồi lệch ngay 0.26 mm về E, vào giữa hành lang giữa track D- và nhánh VBUS (0.51 mm mỗi bên; đi thẳng dưới pad thì chạy cách D- 0.25 mm suốt 1.6 mm). "
            "Khi nhánh VBUS đã rẽ về E, lệch thêm 0.18 mm để đi dọc pad chân 4 của IC ESD ở khe 0.515 mm (trước 0.3 mm), rồi vát 45° và vào pad điện trở từ phía W theo trục pad "
            "(0.17 mm thẳng trước mép pad). Ba chỗ lệch nhỏ, mỗi chỗ một lý do: pad connector bước 0.5 mm, via VBUS, pad IC ESD.")
    vbus_link(d, cx, J, net, data=True)
    d.r(net, f"{J}.A4", "y=9.35", "se 0.4", f"{D}.1", f"{C}.1", w=0.4, why="Nhánh VBUS ra phía E: xuống, vát 45°, rồi một đoạn thẳng qua pad TVS tới pad tụ bulk.")
    d.r(net, [cx + 2.45, 9.0], "via", f"s:{ux},{uy - 2.25}", "via", "layer=F.Cu", f"{U}.5", w=0.4,
        why="Chân VBUS của IC ESD nằm giữa D+ và D-: không có đường cùng lớp, phải nhảy 3.0 mm qua B.Cu bằng hai via; via đầu nằm trên đoạn VBUS đi xuống, ngay dưới pad.")
    d.gv(f"{U}.2", f"y={round(uy + 0.05, 4)}",
         why="Chân GND của IC ESD: via nằm dưới thân IC, giữa pad GND (khe 0.13 mm) và pad VBUS (khe 0.23 mm), để trục giữa hai đường dữ liệu phía sau IC trống cho cặp D+/D- chụm lại.")
    d.gv(f"{D}.2", "s 0.9", why="Anode TVS xuống mặt GND.")
    d.gv(f"{RB}.2", "s 0.975")
    d.gv(f"{RA}.2", "s 0.975")
    d.gv(f"{C}.2", "s 1.05")
    d.unverify("Đồng F.Cu dưới thân connector USB-C (chữ U của D- và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.")
    d.accept("Hai via trên VBUS cho chân 5 của USBLC6: chân này bị kẹp giữa hai đường dữ liệu.")
    return {"dp": f"{U}.1", "dn": f"{U}.3", "x_dp": ux - 0.95, "x_dn": ux + 0.95, "vbus_east": f"{C}.1"}


def stm8_west(d, ux, uy, U="U1", CV="C1", CD="C2", RN="R1", J="J1", vdd="+5V", nrst="z", feed="north", pull="n", pull_x=-6.975):
    """Nửa W của lõi STM8S003 (từ T18): header nguồn, tụ VCAP, tụ VDD, R kéo NRST. Chip không xoay, tâm (ux, uy).

    nrst="z": chân 4 sang R kéo bằng một đoạn chéo qua khe giữa R kéo và cột chân.
    nrst="south": NRST đi thẳng ra W ở hàng chân 4 rồi lên pad R kéo từ phía dưới, để khe giữa R kéo và cột chân trống cho hai track đi vào chân 2/3 từ phía W.
    feed (khi không có header nguồn J): nguồn của thiết kế đến nhánh dọc R kéo NRST - tụ VDD từ đâu.
        "north": đến pad 1 của R kéo từ phía bắc; nhánh đi xuống, vát 45° rồi vào pad tụ VDD từ phía W.
        "south": đến từ phía nam, dọc theo chính đường dọc đó: nhánh rẽ vuông góc vào pad tụ VDD tại điểm (ux-6.975, uy+3.075), thiết kế nối nguồn vào đúng điểm ấy từ bên dưới;
                 via hồi của tụ VDD chuyển sang phía E pad GND để nhường đường dọc. Ở cả hai kiểu, dòng tới chân VDD đi qua pad tụ 100n trước.
    pull="n": R kéo NRST nằm ngang phía trên cột tụ, pad 2 cách chân 4 1.29 mm. Nó đứng ngay trước chân 2 và 3: thiết kế dùng hai chân đó (UART) phải cho hai track
              lách qua khe 1.3 mm giữa pad R kéo và hàng chân, cách nhau 0.2 mm.
    pull="sw": R kéo đứng DỌC ở phía W cột tụ (tâm tại ux + pull_x), pad 2 (NRST) ở trên, pad 1 (nguồn) ở dưới: vùng trước chân 1-4 để trống. NRST rời chân 4 về W,
              vát 45° lên 0.3 mm rồi chạy ngang vào pad 2 (cách chân 4 2.8 mm; mức "good" của bộ chấm là 3.0 mm). Ba track vào chân 2, 3, 4 xoè ra thành ba đoạn chéo
              song song cách nhau 0.5 mm: điểm gập của chân 2 cách mép pad 0.3 mm, chân 3 0.72 mm, chân 4 1.14 mm (thiết kế tự vẽ hai track vào chân 2/3 tới các điểm đó).
    """
    d.at(U, ux, uy, 0, "Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn.")
    d.at(CV, ux - 5.3, uy + 0.85, 90, "Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. "
                                      "Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP.")
    d.at(CD, ux - 5.3, uy + 3.85, -90, "Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34).")
    if pull == "sw":
        d.at(RN, round(ux + pull_x, 4), round(uy - 0.45, 4), 90,
             "R kéo NRST đứng dọc ở phía W cột tụ, pad 2 (NRST) ở trên, pad 1 (nguồn) ở dưới; cách chân 4 2.8 mm. Nó không còn đứng trước chân 2/3: "
             "hai đường UART vào hai chân đó xoè ra thành hai đoạn chéo cách nhau 0.5 mm thay vì lách qua khe 1.3 mm giữa pad R kéo và hàng chân.")
    else:
        d.at(RN, round(ux - 6.11, 4), uy - 2.0, 0, "R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.29 mm). Lệch 0.04 mm về E so với bản trước: "
                                                    "nhánh +5V lên pad 1 của nó đi cách chân GND tròn của header nguồn 0.515 mm (trước 0.475 mm suốt 0.55 mm). "
                                                    "Không hạ R xuống được: courtyard của nó đã sát courtyard header (0.005 mm).")
    if J:
        d.at(J, ux - 8.5, uy + 3.075, 180, "Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên.")
        d.r(vdd, f"{J}.1", f"{CD}.1", w=0.5, why="Nguồn vào thẳng tới pad tụ 100n, vào pad từ phía W theo trục pad.")
    d.r(vdd, f"{U}.9", f"z:{CD}.1", w=0.4,
        why="Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm.")
    if J:
        d.r(vdd, [round(ux - 6.935, 4), round(uy + 3.075, 4)], f"{RN}.1", w=0.4,
            why="Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R; cách chân GND tròn của header nguồn 0.515 mm và cách pad của hai tụ 0.96 mm.")
    elif feed == "south":
        d.r(vdd, f"{RN}.1", [round(ux - 6.975, 4), round(uy + 3.075, 4)], f"{CD}.1", w=0.4,
            why="Đường dọc ngoài hai tụ nối pad 1 của R kéo NRST xuống ngang pad tụ VDD rồi rẽ vuông góc vào pad tụ từ phía W theo trục pad. "
                "Nguồn của thiết kế đến đúng góc này từ phía dưới, nên góc thành chữ T: nguồn -> pad tụ 100n -> chân VDD; R kéo lấy nguồn ở đầu trên đường dọc.")
    else:
        d.r(vdd, f"{RN}.1", f"y={uy + 2.675}", "se 0.4", f"{CD}.1", w=0.4,
            why="Nhánh nối pad 1 của R kéo NRST với pad tụ VDD, đi ngoài hai tụ, vát 45° rồi vào pad tụ từ phía W theo trục pad.")
    d.r("VCAP", f"{U}.8", f"{CV}.1", why="Một đoạn thẳng 2.4 mm, không nhánh, không via.")
    d.gv(f"{U}.7", [round(ux - 4.2, 4), round(uy + 0.8, 4)],
         why="Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, "
             "pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu.")
    if feed == "south" and not J:
        d.gv(f"{CD}.2", f"x={round(ux - 4.2, 4)}", "n 0.075", why="Via hồi của tụ 100n ở phía E pad GND (khe 0.33 mm), giữa cột tụ và cột chân: phía W là đường nguồn đi dọc.")
    else:
        d.gv(f"{CD}.2", f"x={ux - 6.4}", why="Via hồi của tụ 100n.")
    if pull == "sw":
        d.r("NRST", f"{U}.4", f"x={round(ux - 4.74, 4)}", "nw 0.3", f"{RN}.2",
            why="Chân 4 thẳng ra W theo trục pad 1.14 mm, vát 45° lên 0.3 mm (song song với đoạn chéo của track chân 3, cách nó 0.5 mm; cách góc pad GND của tụ VCAP 0.56 mm), "
                "rồi chạy ngang vào pad 2 của R kéo từ phía E, vuông góc mép pad và đúng tâm pad.")
    elif nrst == "south":
        d.r("NRST", f"{U}.4", f"x={round(ux - 5.05, 4)}", "nw 0.275", f"{RN}.2",
            why="Chân 4 thẳng ra W theo trục pad, vát 45° rồi lên pad R kéo từ phía dưới, vuông góc cạnh dài và đúng tâm pad. "
                "Đi dưới hàng chân 3 nên không cắt hai đường UART vào chân 2/3 từ phía W.")
    else:
        d.r("NRST", f"{U}.4", f"z:{RN}.2", why="Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad.")


def stm8_north(d, ux, uy, U="U1", CV="C1", CD="C2", RN="R1", vdd="+5V"):
    """Lõi STM8S003 xoay -90° (khối stm8_west quay theo chip): hàng chân 1-10 quay lên N, chân 10 ở góc NW và chân 1 ở góc NE;
    hàng chân 11-20 quay xuống S, chân 11 ở góc SW và chân 20 ở góc SE.

    Dùng khi hàng linh kiện phía S cần các chân theo thứ tự 10 - (11..20) - 1 từ W sang E: chân 10 và chân 1 ở hai góc trên rời pad sang ngang,
    đi xuống dọc hai đầu chip, còn các chân hàng dưới đi thẳng xuống. Tụ VCAP, tụ VDD và R kéo NRST nằm phía N của chip như trong stm8_west.
    Nguồn vào ở điểm (ux-3.075, uy-6.575), ngay trên pad 1 của tụ VDD; pad 1 của R kéo NRST là đầu E của đường nguồn.
    """
    d.at(U, ux, uy, -90, "Chip xoay -90°: chân 1 ở góc NE, chân 10 ở góc NW, chân 11-20 quay xuống hàng linh kiện phía S.")
    d.at(CV, ux - 0.85, uy - 5.3, 0, "Tụ VCAP nằm ngang phía trên chân 7-8: pad 1 ĐÚNG hoành độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm), pad GND về phía E. "
                                     "Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP.")
    d.at(CD, ux - 3.85, uy - 5.3, 180, "Tụ 100n của VDD cạnh tụ VCAP, pad 1 quay về E, lệch 0.8 mm về W so với chân 9 (khe 1.23 mm).")
    d.at(RN, ux + 2.0, uy - 6.15, -90, "R kéo NRST đứng phía trên hàng tụ: pad 2 quay xuống chân 4 (khe 1.33 mm), pad 1 nằm trên đường nguồn.")
    d.r(vdd, f"{U}.9", f"z:{CD}.1", w=0.4,
        why="Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề ngang pad TSSOP.")
    d.r(vdd, f"{RN}.1", f"x={round(ux - 2.675, 4)}", "sw 0.4", f"{CD}.1", w=0.4,
        why="Đường nguồn chạy ngang phía trên hai tụ, nối pad 1 của R kéo NRST với pad tụ VDD: vát 45° rồi xuống pad tụ từ phía N theo trục pad.")
    d.r("VCAP", f"{U}.8", f"{CV}.1", why="Một đoạn thẳng 2.4 mm, không nhánh, không via.")
    d.gv(f"{U}.7", [round(ux - 0.8, 4), round(uy - 4.2, 4)],
         why="Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa hàng tụ và hàng chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, "
             "pad chân 6 0.35 mm và track VCAP 0.40 mm.")
    d.gv(f"{CD}.2", "s 1.05", why="Via hồi của tụ 100n ngay dưới pad GND (khe 0.28 mm): phía N để trống cho đường nguồn vào, phía W nằm trong dải đồng đổ đã lùi khỏi trunk +5V của tải.")
    d.r("NRST", f"{U}.4", f"z:{RN}.2", why="Chân 4 lên R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad.")


def stm8_east_t18(d, ux, uy, U="U1", CD="C2", J2="J2", xj=None, trunk=3.9, vdd="+5V", feed=True):
    """Nửa E kiểu T18: header SWIM xoay 180° (GND, NRST, SWIM, nguồn từ trên xuống); NRST chui dưới thân chip ra phía bắc, nguồn vòng phía nam.

    feed=False: không vẽ tuyến nguồn chạy ngang phía nam chip tới chân 1 của header. Dùng khi phía nam chip có cột tín hiệu đi xuống cạnh S
    (nút nhấn): tuyến nguồn ngang sẽ cắt các cột đó, nên thiết kế tự đưa nguồn vòng theo mép board.
    """
    xj = ux + 8.2 if xj is None else xj
    d.at(J2, xj, uy + trunk, 180, "Cạnh E, xoay 180°: NRST đến từ phía trên chip, nguồn đến từ phía dưới, không net nào bắt chéo.")
    if feed:
        d.r(vdd, [ux - 4.6125, uy + 3.075], f"se {round(trunk - 3.075, 4)}", f"x={J2}.1", w=0.4,
            why="Nguồn sang header SWIM vòng dưới chip: tách khỏi đoạn thẳng 0.21 mm ngay sau mép pad tụ 100n (lấy từ pad tụ chứ không từ chân IC), chéo xuống dưới hàng chân rồi thẳng tới chân vuông của header theo trục pad.")
    d.r("NRST", f"{U}.4", f"x={ux - 1.8}", "ne 0.3", f"y={uy - 3.6}", "ne 0.3", f"x={round(xj - 0.07 - trunk, 4)}", f"se {round(trunk - 1.18, 4)}", f"{J2}.3",
        why="NRST chui dưới thân TSSOP (khe 4.25 mm), ra ở đầu trên chip, chạy dọc cạnh N, chéo xuống rồi 0.4 mm thẳng vào chân header. Không via.")
    d.r("SWIM", f"{U}.18", f"x={ux + 3.9}", f"d:{J2}.2", why="Ra khỏi hàng pad 0.7 mm rồi gập 45° xuống header.")


def stm8_east_n(d, ux, uy, U="U1", RN="R1", J2="J2", xj=None, top=-4.7, loop_x=None, vdd="+5V", drop=0.0, entry="w", feed=True, south=4.7):
    """Nửa E kiểu N: header SWIM không xoay (nguồn, SWIM, NRST, GND từ trên xuống); nguồn đi vòng phía bắc, SWIM thẳng.

    loop_x: hoành độ đoạn dọc của NRST khi nó đi vòng phía nam rồi lên header (None: không đi dây NRST ở đây).
    drop:   hạ header xuống bấy nhiêu mm so với chân 18 (SWIM gập 45° một lần) khi chân 19 có linh kiện ngay cạnh.
    entry:  "w" - nguồn chéo xuống hàng chân rồi vào chân vuông từ phía W; "n" - đi tiếp tới trên chân rồi xuống từ phía N
            (dùng khi có linh kiện nằm ngay trước chân 1 của header).
    feed:   False - không vẽ tuyến nguồn vòng phía bắc chip (thiết kế cấp nguồn cho lõi STM8 và cho header từ hai phía khác nhau).
    south:  tung độ (so với uy) của đoạn NRST chạy ngang phía nam chip. Mặc định 4.7: trên board cao uy + 5.6 nó cách dải 0.25 mm sát mép S 0.5 mm
            (trước lần soát thứ tám là 4.8: cách dải đó 0.425 mm suốt 7-10 mm trong khi phía chip còn 1.8 mm).
    """
    d.at(J2, xj, uy - 4.165 + drop, 0, "Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới.")
    if not feed:
        pass
    elif entry == "n":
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
        d.r("NRST", f"{U}.4", f"x={ux - 1.8}", "se 0.3", f"y={round(uy + south - 0.3, 4)}", "se 0.3", f"x={loop_x - 0.3}", "ne 0.3", f"y={uy + 0.915 + drop + (xj - loop_x)}", f"d:{J2}.3",
            why="NRST chui dưới thân TSSOP, ra ở đầu dưới chip, vòng phía nam rồi lên chân 3 của header. Không via.")


def nmos_channel(d, qx, qy, Q, RS, RP, pwm, gate, via="n"):
    """Một kênh MOSFET low-side đi từ N xuống S (xoay từ T29). Tâm MOSFET (qx, qy); PWM vào ở pad 1 của RS tại (qx+0.95, qy-4.325).

    Hai điện trở đứng song song phía trên MOSFET, cách nhau 2.05 mm. Không track nào được đi giữa hai pad của chúng: tín hiệu của kênh khác phải đi vòng
    ngoài cả kênh hoặc đổi lớp.
    via: via GND của R kéo xuống. "n" - ngay phía trên pad GND; "e" - phía E pad GND, giữa hai điện trở (khe 0.2 mm tới pad GND, 0.3 mm tới pad PWM của R nối tiếp):
         dùng khi có một track của kênh khác chạy ngang ngay phía trên hàng điện trở.
    """
    d.at(Q, qx, qy, -90, "MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải.")
    d.at(RS, qx + 0.95, qy - 3.5, -90, "R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08).")
    d.at(RP, qx - 1.1, qy - 3.5, 90, "R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm.")
    d.r(gate, f"{RS}.2", f"{Q}.1", why="R nối tiếp thẳng xuống chân G, 1.6 mm.")
    d.r(gate, f"{RS}.2", f"{RP}.1", why="Sang R kéo xuống, 2.05 mm, thẳng trục hai pad.")
    if via == "e":
        d.gv(f"{RP}.2", "e 0.975", why="Via GND của R kéo xuống ở phía E pad GND, giữa hai điện trở của kênh (khe 0.2 mm tới pad GND, 0.3 mm tới pad PWM của R nối tiếp): "
                                       "phía trên hàng điện trở để trống cho track PWM của kênh bên cạnh chạy ngang.")
    else:
        d.gv(f"{RP}.2", "n 0.975", why="Via GND của R kéo xuống.")
    for step in ("n 0.45", "s 0.45"):
        d.gv(f"{Q}.2", "w 0.82", step,
             why="Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S "
                 "không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy "
                 "đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này.")
    return {"pwm": f"{RS}.1", "drain": f"{Q}.3"}


def stm8_nrst_bcu(d, ux, uy, U="U1", J2="J2"):
    """NRST nhảy qua B.Cu: một via dưới thân chip tại đầu trong của chân 4, rồi B.Cu đi thẳng tới chân xuyên lỗ số 3 của header."""
    d.r("NRST", f"{U}.4", f"x={round(ux - 1.55, 4)}", "via", f"d:{J2}.3",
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
        d.gv(f"{DA}.2", "n 0.9", why="Anode TVS của A xuống mặt GND.")
        d.gv(f"{DB}.2", "s 0.9", why="Anode TVS của B xuống mặt GND, đối xứng với TVS của A; via này cũng là via của pad GND của R bias B (khe 0.48 mm).")
    else:
        d.gv(f"{RD}.2", "s 0.95", why="Pad GND của R bias B: via ngay dưới pad (khe 0.25 mm).")
    d.r(vcc, [ux - 0.7, uy + trunk_y], f"y={uy + 3.1}", "sw 0.4", f"{C}.1", f"{U}.8", w=0.4,
        why="VCC nằm ở góc dưới phía bus: nhánh nguồn chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, vát 45° rồi vào pad tụ 100n từ phía E theo trục pad, "
            "gặp pad tụ TRƯỚC rồi mới lên thẳng tâm pad chân VCC (1.6 mm). Vào ngang, ra dọc: không tạo góc nhọn tại pad tụ.")
    d.gv(f"{C}.2", "s 1.05")
    d.gv(f"{U}.5", f"x={ux - 4.0}")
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
    d.r(rx, f"{U}.3", f"x={chip_x + 4.5}", "se 0.3", f"y={yj - 2.45}", "se 1.25", f"{J2}.3",
        why="RXD song song phía ngoài TXD, cách 0.5 mm (trước lần soát thứ tám: 0.25 mm suốt 2 mm trong khi phía E còn trống), chéo 1.25 mm sang cột chân 3 rồi thẳng xuống chân.")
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
        d.gv(f"{CE}.2", P(-10.6, 0.1), why="Via GND của tụ EN.")
    d.gv(f"{CD}.2", P(-11.5, -5.0),
         why="Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. "
             "Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). "
             "Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào.")
    d.gv(f"{U}.1", P(-7.45, -5.26), why="Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm).")
    d.gv(f"{U}.40", P(7.45, -5.26), why="Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm).")
    d.accept("Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.")
    d.accept("Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).")
    d.unverify("Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).")
    return {"P": P, "vin": f"{CB}.1", "entry": P(-13.9, -3.99), "re1": f"{RE}.1", "re1_at": P(-12.4, -0.825)}



# Bó SPI của khe thẻ microSD (T44, T50): (net, chân module, pad thẻ, làn dọc, mức ngang, hoành độ pad), tính từ tâm hàng pad của khe thẻ.
# Bốn track 0.2 mm cách nhau 0.505 mm: làn trong cùng cách pad vỏ phía E của khe thẻ 0.505 mm; ở T50 làn ngoài cùng cách cột chân W của module cũng 0.505 mm
# (hành lang giữa pad vỏ và cột chân rộng 3.325 mm, vừa cho bốn track và năm khe). Mức ngang trên cùng cách via GND của pad vỏ 0.5 mm.
SD_LANES = [("SD_CS", 18, 2, 5.43, 2.05, 1.675), ("SD_CMD", 19, 3, 6.135, 2.755, 0.575),
            ("SD_CLK", 20, 5, 6.84, 3.46, -1.625), ("SD_D0", 21, 7, 7.545, 4.165, -3.825)]
SD_LANES_WHY = ("Bốn track cách nhau 0.5 mm suốt đường đi (trước lần soát thứ tám: 0.25 mm suốt 16 mm, trong khi phía ngoài bó còn trống); "
                "làn trong cùng cách pad vỏ của khe thẻ 0.5 mm, mức ngang trên cùng cách via GND của pad vỏ 0.5 mm.")


def boot_button(d, mx, my, SW="SW1", U="U1", drop=16.5):
    """Nút BOOT ở cạnh S, pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27) của module không xoay."""
    d.at(SW, mx + 5.6, my + drop, 0, "Cạnh S; pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27).")
    d.r("IO0", f"{U}.27", f"{SW}.1#2", f"{SW}.1#1",
        why="Thẳng xuống pad nút; rồi nối sang pad cùng số ở phía bên kia, dưới thân nút (hai pad 1 thông nhau trong nút nhưng DRC cần đồng).")
    d.gv(f"{SW}.2#1", "e 1.3", why="Via GND của nút BOOT, dưới thân nút.")
    d.gv(f"{SW}.2#2", "w 1.3", why="Pad GND thứ hai của nút (hai pad cách nhau 4.9 mm): via riêng, đối xứng, dưới thân nút.")


def ch340_r0(d, chip_x, cy, U, CV3, start_p, start_n, v3_dx=-4.6, v3_net="V3", pair_why=""):
    """CH340C không xoay (chân 1-8 ở cột W, 9-16 ở cột E) nhận cặp D+/D- từ phía bắc, cùng tụ 100n của V3.

    start_p, start_n: hai điểm đầu của cặp (cách nhau 0.5 mm, D+ ở phía W, tại x = chip_x-0.25 và chip_x+0.25). Cặp đi thẳng xuống ĐÚNG GIỮA kênh dưới thân chip
    (kênh giữa hai hàng pad rộng 2.99 mm; mỗi track cách đầu trong của hàng pad bên nó 1.125 mm) và rẽ vào chân 5/6 từ đầu trong của pad.
    (Trước lần soát thứ tám cặp đi ở x = chip_x-1.0 / chip_x-0.5: D+ cách đầu pad chân 1-4, trong đó có TXD và RXD, chỉ 0.375 mm suốt 4.4 mm.)
    """
    d.at(U, chip_x, cy, 0, "CH340C ngay dưới connector, tâm chip nằm trên trục của cặp D+/D-: cặp đi thẳng xuống giữa kênh dưới thân SOIC, cách hai hàng pad như nhau, rồi rẽ vào chân 5/6 từ đầu trong của pad.")
    d.at(CV3, chip_x + v3_dx, cy + 0.14, -90, "Tụ 100n của V3: pad 1 thẳng hàng chân 4.")
    d.pair("USB_DP", "USB_DN", start_p, start_n, f"y={cy + 0.335}", tail_p=["sw 0.3", f"{U}.5"], tail_n=[f"y={cy + 1.605}", "sw 0.3", f"{U}.6"],
           why=pair_why + "Cặp nằm giữa kênh dưới thân chip, cách đầu pad của hai hàng chân 1.125 mm mỗi bên. D+ (track phía W) rẽ sang W vào chân 5 trước, "
                          "D- đi tiếp 1.27 mm rồi rẽ vào chân 6; mỗi đuôi chéo 0.3 mm rồi đi thẳng theo trục pad.")
    d.r(v3_net, f"{U}.4", f"{CV3}.1", w=0.3, why="Chân V3 ra tụ 100n, thẳng.")
    d.gv(f"{U}.1", f"x={chip_x - 4.05}", why="Chân GND của CH340C.")
    d.gv(f"{CV3}.2", "s 1.05")


def ch340_vcc_cap(d, chip_x, cy, U, CV, net):
    """Tụ 100n của VCC đứng ngay ngoài đầu chân 16 của CH340C không xoay, pad 1 cùng tung độ chân 16, pad GND quay xuống; pad tụ -> chân 16 là một đoạn 0.58 mm.

    Nguồn của thiết kế phải vào pad 1 của tụ từ phía trên (mép N) rồi mới sang chân: nguồn -> tụ 100n -> chân VCC. Trả về hoành độ pad tụ.
    """
    xv = round(chip_x + 4.5, 4)
    d.at(CV, xv, cy - 3.67, -90, "Tụ 100n của VCC đứng ngay ngoài đầu chân 16: pad 1 cùng tung độ chân 16 (khe 0.58 mm), pad GND quay xuống. Nguồn gặp pad tụ trước, rồi mới sang chân.")
    d.r(net, f"{CV}.1", f"{U}.16", w=0.4, why="Pad tụ 100n sang chân 16, 0.58 mm, vào đầu ngoài của pad đúng trục: nguồn -> tụ 100n -> chân VCC; tụ nằm trên đường, không treo sau chân.")
    d.gv(f"{CV}.2", "e 0.95", why="Via hồi của tụ VCC ngay ngoài pad GND (khe 0.18 mm).")
    return xv


def usb_ch340_r0(d, cx, cy=17.7, J="J1", RA="R1", RB="R2", C="C1", U="U1", CV3="C2", v3_dx=-4.6, v3_net="V3", vbus="+5V", tvs=None, CV="C3", power="vcc", east=False):
    """USB-C + CH340C không xoay, cặp D+/D- chui dưới thân chip vào chân 5/6 (từ T24). Không gồm TXD/RXD, DTR/RTS.

    Nguồn đi MỘT đường, đúng thứ tự, không nhánh rẽ vào linh kiện nào: hai pad VBUS nối nhau phía bắc hàng pad (vbus_link); chỉ pad VBUS phải đi xuống:
    XUYÊN qua pad cathode của TVS nếu có (khe 0.66 mm tới pad connector) -> XUYÊN qua pad 1 của tụ bulk -> vát 45° sang E thành trunk chạy ngang phía trên chân 16.
        power="vcc" (chip chạy 5 V, T24/T26/T37): từ trunk một đoạn thẳng đi xuống pad 1 của tụ 100n đứng ngay ngoài đầu chân 16 (VCC), rồi từ pad tụ sang W vào chân 16
            qua đầu ngoài của pad: nguồn -> TVS -> tụ bulk -> tụ 100n -> chân VCC. east=True: trunk đi tiếp về E cho các tải khác của thiết kế (trả về điểm "east");
            chỗ rẽ xuống tụ 100n là một chữ T vuông góc trên trunk, SAU pad tụ bulk.
        power=None (chip chạy 3.3 V, T27): khối chỉ đặt connector, hai điện trở CC, tuyến nối hai pad VBUS, chip và tụ V3; thiết kế tự vẽ đường +5V sang LDO và tự cấp VCC.
    (Bản trước: tụ bulk treo ở pad VBUS trái, còn chân VCC lấy nguồn từ pad VBUS phải: dòng tới chip không qua tụ bulk; TVS treo trên một nhánh 1.5 mm.)
    Sau khối này: chân 2 (TXD), 3 (RXD) ở cột W; chân 16 (VCC), 14 (RTS#), 13 (DTR#) ở cột E. Trả về chip_x và các điểm lấy nguồn.
    """
    chip_x = cx - 0.5
    d.at(J, cx, 3.65, 180, "Miệng USB-C ra cạnh N.")
    d.at(RB, cx - 2.05, 10.65, -90, "CC2: lệch 0.3 mm về W so với pad B5, khe 1.0 mm tới pad connector. Lệch để cặp D+/D- đi giữa hai điện trở CC cách pad CC2 0.7 mm "
                                    "(đứng thẳng dưới pad B5 thì pad chỉ cách track D+ 0.4 mm, còn phía W của điện trở để trống).")
    d.at(RA, cx + 0.95, 10.65, -90, "CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho cột nguồn dưới pad VBUS phải), cách track D- 0.6 mm; khe 1.0 mm tới pad connector: "
                                    "thấp hơn bản trước 0.2 mm để mép trên pad cách nhánh nối hai pad D- 0.5 mm (trước 0.3 mm).")
    vbus_link(d, cx, J, vbus, data=True)
    d.r("USB_DP", f"{J}.B6", "y=6.7", "ne 0.2", f"x={cx + 0.05}", "se 0.2", f"{J}.A6", why="Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector.")
    d.r("USB_DN", [cx - 0.25, 8.8], f"x={cx + 0.55}", "ne 0.2", f"{J}.B7",
        why="Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via.")
    ch340_r0(d, chip_x, cy, U, CV3, f"{J}.B6", f"{J}.A7", v3_dx=v3_dx, v3_net=v3_net,
             pair_why="Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. ")
    d.r("CC2", f"{J}.B5", "y=8.75", "sw 0.3", f"{RB}.1",
        why="Thẳng xuống qua khỏi hàng pad, chéo 0.3 mm về W sang cột điện trở (ra xa cặp D+/D-), 0.38 mm thẳng vào pad theo trục pad.")
    d.r("CC1", f"{J}.A5", "y=8.75", "sw 0.3", f"{RA}.1",
        why="Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm trên 0.4 mm: hai track rời hai pad kề nhau của connector), "
            "0.38 mm thẳng vào pad theo trục pad.")
    d.gv(f"{RB}.2", "s 0.85", why="Via GND của điện trở CC2 ngay dưới pad (khe 0.15 mm), phía trên chân 1 (GND) của CH340C.")
    d.gv(f"{RA}.2", "s 0.85", why="Via GND của điện trở CC1 ngay dưới pad (khe 0.15 mm); cách pad chân 16 của CH340C 0.33 mm.")
    d.unverify("Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.")
    taps = {"chip_x": chip_x}
    if power != "vcc":
        return taps
    yt = round(cy - 5.35, 4)                # trunk 0.5 mm: mép trên cách pad GND của tụ bulk 0.505 mm (trước lần soát thứ tám, đợt hai: 0.405 mm suốt 1 mm)
    yc = 10.87 if tvs else 9.92
    start = [f"{J}.A4"]
    if tvs:
        d.at(tvs, cx + 2.935, 9.4, 0, "TVS nằm ngang ngay dưới pad VBUS phải: cathode đúng trục pad VBUS (khe 0.66 mm), nằm TRÊN đường nguồn đi xuống; anode quay ra mép E, dưới chân vỏ connector.")
        d.gv(f"{tvs}.2", "e 0.9", why="Anode TVS: via ngay ngoài đầu pad (khe 0.3 mm), thẳng dưới chân vỏ connector: dòng xung xuống mặt GND ngay tại TVS.")
        start.append(f"{tvs}.1")
        d.at(C, cx + 3.4, yc, 0, "Tụ bulk nằm ngang ngay sau TVS: pad 1 thẳng dưới cathode TVS trên đường nguồn đi xuống (khe 0.43 mm), pad GND quay ra mép E.")
    else:
        d.at(C, cx + 3.4, yc, 0, "Tụ bulk nằm ngang ngay dưới pad VBUS phải: pad 1 đúng trục pad VBUS, nằm trên đường nguồn đi xuống (khe 0.78 mm), pad GND quay ra mép E.")
    xv = ch340_vcc_cap(d, chip_x, cy, U, CV, vbus)
    chain = ("pad VBUS phải -> pad cathode TVS -> pad tụ bulk" if tvs else "pad VBUS phải -> pad tụ bulk")
    if east:
        d.r(vbus, *start, f"{C}.1", f"y={round(yt - 0.3, 4)}", "se 0.3", f"x={xv}", w=0.5,
            why=f"Cột nguồn: {chain}, mỗi pad được đi XUYÊN (vào mép trên, ra mép dưới, đúng trục); rồi vát 45° sang E thành trunk chạy ngang giữa tụ bulk và chân 16 "
                "(cách pad GND của tụ 0.505 mm; pad chân 16 bên dưới cùng net). Trunk đi tiếp về E cho các tải khác của thiết kế.")
        d.r(vbus, [xv, yt], f"{CV}.1", w=0.4,
            why="Nhánh của CH340C tách khỏi trunk bằng chữ T vuông góc (sau pad tụ bulk): thẳng xuống pad tụ 100n, vào mép trên đúng trục.")
    else:
        d.r(vbus, *start, f"{C}.1", f"y={round(yt - 0.3, 4)}", "se 0.3", f"x={round(xv - 0.2, 4)}", "se 0.2", f"{CV}.1", w=0.5,
            why=f"Cột nguồn: {chain}, mỗi pad được đi XUYÊN (vào mép trên, ra mép dưới, đúng trục); rồi vát 45° sang E, chạy ngang giữa tụ bulk và chân 16 "
                "(cách pad GND của tụ bulk 0.505 mm), vát 45° xuống pad tụ 100n và vào mép trên đúng trục.")
    d.gv(f"{C}.2", "e 1.05", why="Via hồi của tụ bulk ngay ngoài pad GND.")
    taps.update({"bulk": f"{C}.1", "east": [xv, yt], "yt": yt, "xv": xv})
    return taps
