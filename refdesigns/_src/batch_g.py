"""Đợt G: các board ghép lớn có USB-C + ESP32-S3 hoặc STM8."""
from common import Design, usb_esd, usb_power, ldo_ams1117, esp32_core, usb_ch340_r0, stm8_west, stm8_east_n, nmos_channel, rs485_block, SD_LANES, SD_LANES_WHY


def T22():
    cx = 5.45
    mx, my = cx + 10.73, 25.0                    # chân IO19 (chân 13) nằm đúng dưới chân 3 của IC ESD: D- thẳng
    ux, uy = mx + 2.25, 3.8                      # LDO dời 0.25 mm về E: tụ vào của nó cách trunk +5V 0.5 mm khi trunk đã cách chân vỏ connector 0.53 mm
    d = Design("T22", 22.93, 40.9, "938 mm2 (gợi ý 900). Module xoay -90°: anten nhô ra cạnh E, xa connector USB ở góc NW; LDO ở góc NE ngay trên chân 3V3; D+/D- đi thẳng 2 mm từ IC ESD xuống IO20/IO19.")
    front = usb_esd(d, cx, net="+5V", bulk_dx=5.6)
    ldo = ldo_ams1117(d, ux, uy, U="U2", CI="C2", CO="C3", co="s")
    d.r("+5V", front["vbus_east"], [cx + 5.6, 6.55], [cx + 6.05, 6.1], "C2.1", "U2.3", w=0.5,
        why="+5V rời pad tụ bulk lên khối LDO (nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN), đi phía E chân vỏ connector, vát 45° rồi 0.3 mm thẳng vào pad tụ vào theo trục pad, tiếp tới chân VIN. "
            "Trunk đứng giữa chân vỏ connector (0.53 mm) và pad GND của tụ vào (0.5 mm); trước đợt hai của lần soát thứ tám nó cách chân vỏ 0.28 mm suốt 1.7 mm.")
    core = esp32_core(d, mx, my, -90, U="U3", CB="C4", CD="C5", RE="R3", CE="C6")
    P = core["P"]
    d.r("+3V3", ldo["out"], [ux + 3.15, my - 15.31], P(-13.9, -3.99), "C4.1", w=0.6,
        why="+3V3 rời pad tụ ra của LDO (tab -> pad tụ ra -> tải) xuống dọc cạnh E tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3.")
    d.r("USB_DP", front["dp"], "z:U3.14",
        why="Chân 1 của IC ESD xuống IO20: thẳng ra khỏi pad, một đoạn chéo 0.63 mm giữa khe (bước chân module 1.27 mm, hai chân IC ESD cách nhau 1.9 mm), thẳng vào pad module theo trục pad.")
    d.r("USB_DN", front["dn"], "U3.13", why="Chân 3 của IC ESD thẳng xuống IO19, 2.2 mm.")
    d.at("SW1", mx - 8.1, my + 12.8, 0, "Cạnh S; pad 1 bên trái nằm thẳng dưới chân IO0 (chân 27, đầu W của hàng chân phía nam).")
    d.r("IO0", "U3.27", "SW1.1#1", "SW1.1#2", why="Thẳng xuống pad nút, rồi nối sang pad cùng số dưới thân nút.")
    d.gv("SW1.2#1", "e 1.3", why="Via GND của nút BOOT.")
    d.gv("SW1.2#2", "w 1.3", why="Pad GND thứ hai của nút: via riêng, đối xứng, dưới thân nút.")
    d.zone()
    d.accept("Cặp D+/D- không đi cặp được sau IC ESD: hai kênh của USBLC6 cách nhau 1.9 mm, từ đó tới chân IO19/IO20 (bước 1.27 mm) chỉ còn 2.2 mm. "
             "Phần đi cặp là 1.0 mm ở hai pad kề nhau của connector, 8.6 % chiều dài.")
    d.accept("R_DECOUPLE_PATH của tụ ra LDO: 4.6 mm đo tâm pad tụ -> tâm tab, trong khi mép tab cách mép pad tụ 1.98 mm: tab SOT-223 dài 3.8 mm và courtyard của nó không cho tụ đứng gần hơn về phía S; phía E là mép board. Bản trước tụ đứng ở phía chân 2 (2.75 mm) nhưng tải lấy nguồn từ tab, không qua tụ.")
    d.unverify("Topology T22 không có connector ra cho +3V3.")
    return d


def T27():
    cx, cy = 8.65, 19.0
    W, H = 25.0, 46.3
    mx, my = round(W - 6.75, 4), 34.5           # mép vùng cấm anten của module trùng cạnh E của board
    yk = 9.69                                   # tung độ đường +5V chạy ngang qua pad TVS và pad tụ bulk
    xc4 = round(cx + 6.35, 4)                   # tụ vào của LDO: courtyard vừa ra khỏi courtyard connector
    xu = round(xc4 + 5.45, 4)                   # AMS1117
    xe = round(xu + 3.15, 4)                    # làn +3V3 dọc cạnh E = trục tab của LDO
    d = Design("T27", W, H, "1158 mm2 (gợi ý 900). USB-C và CH340C ở nửa trên; module xoay -90° ở nửa dưới, anten nhô ra cạnh E; LDO ở góc NE; hai transistor tự nạp nằm giữa chip và chân EN. "
                            "Lần soát thứ tám: board rộng thêm 1.35 mm (23.65 -> 25.0). Tâm chip dời sang trục cặp D+/D- nên phía W của chip (hai làn UART0, via +3V3 của V3, tụ V3) cần 8.15 mm tính từ cạnh W, "
                            "mỗi thứ cách thứ bên cạnh 0.5 mm; connector đứng lệch 0.5 mm về E so với chip, kéo theo cả hàng TVS - tụ bulk - tụ vào - LDO và module.")
    chip_x = usb_ch340_r0(d, cx, cy, v3_dx=-4.45, v3_net="+3V3", power=None)["chip_x"]
    # --- nguồn: TVS -> tụ bulk -> tụ vào -> AMS1117, một đường
    d.at("D1", cx + 2.45, yk + 0.485, -90, "TVS đứng ngay dưới pad VBUS phải: cathode đúng trục pad VBUS (khe 0.97 mm), nằm TRÊN đường +5V; anode quay xuống.")
    d.at("C1", round(cx + 3.92, 4), yk + 0.95, -90, "Tụ bulk treo dưới đường +5V, ngay sau TVS: pad 1 nằm trên đường (khe 0.43 mm tới pad cathode), pad GND quay xuống. Courtyard chạm courtyard connector và courtyard TVS.")
    d.at("U2", xu, 7.115, 0, "AMS1117 ở góc NE: ba chân quay về connector, tab (VOUT) quay ra cạnh E, ngay trên làn +3V3 đi xuống module.")
    d.at("C4", xc4, 8.465, 90, "Tụ vào treo phía trên đường +5V: tâm pad 1 nằm trên đường, cùng tung độ chân VIN, khe 0.58 mm tới chân VIN.")
    d.at("C5", round(xu + 2.2, 4), 11.75, 180, "Tụ ra 22u ngay dưới tab: pad 1 nằm trên làn +3V3 đi xuống (khe 2.01 mm tới tab).")
    d.r("+5V", "J1.A4", "D1.1", "C1.1", "z:C4.1", "U2.3", w=0.4,
        why="Pad VBUS phải thẳng xuống vào pad cathode của TVS (mép trên, đúng trục), rời pad về E, đi XUYÊN qua pad 1 của tụ bulk, một đoạn chéo 0.275 mm giữa khe 0.98 mm, "
            "xuyên qua pad tụ vào của LDO rồi vào chân VIN: nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN, không nhánh rẽ.")
    d.r("+3V3", "U2.2#1", "U2.2#2", w=0.8, why="Chân VOUT nối tab dưới thân SOT-223.")
    d.gv("D1.2", "s 0.9", why="Via chung của anode TVS (khe 0.31 mm) và pad GND của tụ bulk (khe 0.45 mm), ngay dưới anode: dòng xung và dòng hồi của tụ xuống mặt GND tại cùng một chỗ.")
    d.gv("U2.1", "w 1.6", why="Chân GND của LDO.")
    d.gv("C4.2", "n 1.0")
    d.gv("C5.2", "n 1.225", why="Via hồi của tụ ra ở phía trên pad GND: phía dưới pad là nhánh +3V3 sang CH340C.")
    # --- module
    core = esp32_core(d, mx, my, -90, U="U3", CB="C6", CD="C7", RE="R3", CE="C8")
    P = core["P"]
    d.r("+3V3", "U2.2#2", "C5.1", [xe, my - 15.26], P(-13.9, -3.99), "C6.1", w=0.6,
        why="+3V3 từ tab thẳng xuống dọc cạnh E: XUYÊN qua pad tụ ra của LDO rồi tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3 của module. Mọi tải +3V3 lấy nguồn sau pad tụ ra.")
    # --- mạch tự nạp: Q1 phía trên đường RTS, Q2 phía dưới đường DTR; không track nào đi giữa hai pad của một linh kiện
    xb = round(mx - 1.75, 4)         # cột E: chân E của Q1, R5, chân B của Q2
    xl = round(xb - 1.9, 4)          # cột W: chân B của Q1, pad 2 của R4, chân E của Q2
    xv = round(xl - 1.65, 4)         # cột pad 1 của R4 và hai via của DTR
    rail = cy - 1.4                  # đường RTS
    yq1 = cy - 5.18                  # Q1 và R4 đứng cao hơn bản trước 0.28 mm để R4 cách đường RTS 0.5 mm
    # --- CH340C chạy 3V3: VCC + V3
    xc3 = round(chip_x + 3.05, 4)
    y3 = round(cy - 5.93, 4)
    xd = round(cx + 5.55, 4)         # đoạn +3V3 đi xuống giữa pad GND của tụ bulk (khe 0.71 mm) và chân C của Q1
    xh = round(xc3 + 2.05, 4)        # via của nhánh V3, trên đoạn thẳng vào pad tụ VCC
    d.at("C3", xc3, y3, 180, "Tụ 100n của VCC ngay trên chân 16: pad 1 phía E, khe 0.73 mm; nằm dưới pad GND của tụ bulk (khe 0.5 mm) và ngay trên chip.")
    d.r("+3V3", [xe, 13.175], f"x={round(xu - 0.7, 4)}", "nw 1.775", f"x={round(xd + 0.6, 4)}", "sw 0.6", f"y={round(y3 - 0.4, 4)}", "sw 0.4", "C3.1", f"y={round(cy - 4.595, 4)}", "sw 0.15", "U1.16", w=0.4,
        why="Nhánh +3V3 sang CH340C tách khỏi làn dọc cạnh E bằng chữ T vuông góc 0.5 mm BÊN DƯỚI pad tụ ra (lần soát thứ tám: trước là 0.225 mm dưới hai pad của tụ ra trong khi phía dưới còn trống), "
            "đi dưới pad GND của tụ ra, chéo 1.775 mm lên hành lang giữa LDO và transistor Q1 (cách chân C của Q1 0.55 mm, cách chân VIN của LDO 1.04 mm), chạy về W, rẽ xuống giữa pad GND của tụ bulk và chân C của Q1 "
            "rồi vào pad tụ 100n từ phía E theo trục pad; rời pad tụ thẳng xuống, vát 45° rồi vào chân VCC từ đầu ngoài của pad theo trục pad.")
    d.r("+3V3", [xh, y3], "via", f"d:{round(chip_x - 5.35, 4)},{cy - 0.635}", "via", "C2.1", w=0.4,
        why="V3 (cột W) phải nối VCC (cột E) khi chip chạy 3.3 V. Phía bắc bị cặp USB chắn, phía đông bị DTR/RTS chắn: nhảy 12.6 mm qua B.Cu dưới thân chip. Via đầu nằm NGOÀI chip, trên đoạn thẳng vào pad tụ VCC "
            "(lần soát thứ tám: trước nó nằm trong kênh dưới thân chip, nơi bây giờ cặp D+/D- đi đúng giữa; để lại đó thì via cách D- 0.23 mm). Via thứ hai nằm phía NGOÀI pad tụ V3, "
            "nên dòng đi via -> pad tụ V3 -> chân 4 trên một đường thẳng.")
    d.at("R4", round(xl - 0.825, 4), cy - 2.5, 0, "R base của Q1 nằm ngang, hẳn phía trên đường RTS (khe 0.5 mm; trước lần soát thứ tám là 0.22 mm): pad 2 thẳng dưới chân B của Q1, pad 1 quay về chip. "
                                                  "Courtyard chạm courtyard Q1: Q1 lên theo 0.28 mm.")
    d.at("R5", xb, rail + 0.825, -90, "R base của Q2 đứng ở cuối đường RTS: pad 1 nằm trên đường, pad 2 thẳng trên chân B của Q2.")
    d.at("Q1", xb - 0.95, yq1, 90, "Q1 phía trên: B và E quay xuống hai cột, C quay lên (EN).")
    d.at("Q2", xb - 0.95, cy + 2.9, -90, "Q2 phía dưới: E và B quay lên đúng hai cột đó, C quay xuống (IO0).")
    d.r("RTS", "U1.14", [chip_x + 3.65, cy - 1.905], [chip_x + 4.155, rail], "R5.1", why="RTS# ra E, hạ 0.5 mm bằng một đoạn 45° rồi chạy thẳng dưới R4 (khe 0.5 mm) tới pad 1 của R5.")
    d.r("RTS", "Q1.2", "R5.1", why="Emitter Q1 thẳng xuống pad 1 của R5: 2.8 mm, cùng một cột.")
    d.r("DTR", "U1.13", [xv, cy - 0.635], "se 0.2", f"se {round(xl - xv - 0.2, 4)}", "Q2.2",
        why="DTR# thẳng ra E, chéo 1.65 mm sang cột W rồi thẳng xuống emitter Q2; via của nhánh lên R4 nằm trên đoạn chéo, 0.2 mm sau chỗ gập.")
    d.r("DTR", [round(xv + 0.2, 4), round(cy - 0.435, 4)], "via", f"d:{xv},{round(cy - 3.83, 4)}", "via", "R4.1",
        why="Nhánh DTR lên R base của Q1 phải cắt đường RTS: nhảy 3.5 mm qua B.Cu ngay dưới đường RTS, lên lại ở via phía trên pad 1 của R4 rồi 1.05 mm thẳng vào pad "
            "(vuông góc cạnh dài, đúng tâm). Via dưới nằm trên đoạn chéo của DTR, thấp hơn chỗ gập 0.2 mm: mép via cách đường RTS 0.54 mm (đặt ngay ở chỗ gập thì chỉ 0.34 mm, "
            "trong khi phía dưới via trống). Trước đây đường RTS chui giữa hai pad của R4 để khỏi dùng hai via này.")
    d.r("Q1_B", "R4.2", "Q1.1", why="1.5 mm, thẳng.")
    d.r("Q2_B", "R5.2", "Q2.1", why="1.7 mm, thẳng.")
    d.r("EN", "Q1.3", [xb + 0.7, round(yq1 - 0.9375, 4)], [xb + 1.1, round(yq1 - 0.5375, 4)], [xb + 1.1, my - 11.9], [xb + 1.5, my - 11.5], [mx + 2.475, my - 11.5],
        why="Collector Q1 xuống phía E của hai transistor (cách pad của R5 0.5 mm; trước lần soát thứ tám là 0.4 mm) rồi vào nút EN từ phía W, giữa pad R kéo và pad tụ EN (khe 0.85 mm, track đứng giữa): "
            "không cắt nhánh +3V3 bao quanh R kéo. Chỗ rẽ vào khe cách góc pad +3V3 của R kéo 0.5 mm.")
    ym = round(cy + 5.3725, 4)       # giữa hàng chân dưới của chip (mép 23.745) và hàng chân bắc của module (mép 25.0): 0.5 mm mỗi bên
    xi, xr, xt = 2.6, 1.85, 0.9      # ba làn cạnh W: IO0, UART0_RX, UART0_TX
    d.r("IO0", "Q2.3", [xb - 0.95, ym - 0.4], [xb - 1.35, ym], [xi + 0.4, ym], [xi, ym + 0.4], [xi, my + 8.35], [xi + 0.4, my + 8.75], "U3.27",
        why="IO0 ở đầu hàng chân phía nam của module: collector Q2 đi về W đúng giữa hàng chân dưới của chip và hàng chân bắc của module (0.5 mm mỗi bên; trước lần soát thứ tám là 0.375 mm phía module), "
            "xuống làn trong cùng của hành lang cạnh W rồi vào chân 27 từ phía W, vuông góc cạnh dài của pad, đúng tâm (trước: vòng xuống dưới hàng chân rồi mới lên).")
    # --- UART: bắt chéo một lần
    d.r("UART0_RX", "U1.2", f"x={round(chip_x - 4.3, 4)}", "via", f"d:{xr},{round(cy - 0.95, 4)}", "via", f"y={my + 9.725}", "se 0.4", f"x={round(mx - 0.22, 4)}", "ne 0.4", "U3.36",
        why="TXD của CH340C -> RXD0. Thứ tự TXD/RXD trên chip ngược chiều với RXD0/TXD0 trên module ở mọi cách xoay: TXD nhảy 3.1 mm qua B.Cu (một đoạn chéo 45°) chui dưới nhánh RXD ngay cạnh chip, "
            "rồi đi làn giữa của hành lang cạnh W. Via thứ hai cách đoạn ngang và làn dọc của UART0_TX 0.5 mm, cách via +3V3 của tụ V3 0.4 mm; làn đi thẳng từ via xuống, cách via +3V3 0.5 mm. "
            "Dưới hàng chân nam của module nó cách hàng pad 0.5 mm.")
    d.r("UART0_TX", "U1.3", f"x={xt + 0.4}", "sw 0.4", f"y={my + 10.475}", "se 0.4", f"x={round(mx + 1.05, 4)}", "ne 0.4", "U3.37",
        why="RXD của CH340C -> TXD0: làn ngoài cùng, không via; cách mép board, cách làn UART0_RX 0.5 mm trở lên suốt đường đi (trước lần soát thứ tám: 0.25 mm với UART0_RX dưới hàng chân nam, 0.225 mm với mép board).")
    d.zone()
    d.accept("Hai via tín hiệu trên UART0_RX: TXD/RXD của CH340C và RXD0/TXD0 của module ngược chiều nhau ở mọi cách xoay phẳng, phải có một chỗ bắt chéo.")
    d.accept("Hai via nguồn (+3V3) nối V3 với VCC; đoạn B.Cu 12.6 mm đi dưới thân CH340C, cắt ngang dưới cặp USB.")
    d.accept("R_DECOUPLE_PATH của tụ ra LDO: 4.6 mm đo tâm pad tụ -> tâm tab, trong khi mép tab cách mép pad tụ 2.0 mm: tab SOT-223 dài 3.8 mm và courtyard của nó không cho tụ đứng gần hơn về phía S; phía E là mép board.")
    d.accept("Hai via tín hiệu trên DTR. Mạch tự nạp bắt chéo không vẽ phẳng được: quanh hai net DTR và RTS có ba linh kiện (CH340C, Q1, Q2) cùng phải nối ra module, mà thứ tự chân B-C-E của SOT-23 và thứ tự chân 13/14 của CH340C chỉ cho hai trong ba linh kiện đó quay về cùng một phía. Một chỗ bắt chéo là bắt buộc; nó nằm trên DTR (net được chip kéo, trở kháng thấp), không nằm trên EN hay trên nút base.")
    d.accept("UART0 và IO0 dài 35–50 mm vì đi vòng quanh module tới hàng chân phía nam: chấp nhận ở 115200–921600 baud.")
    d.accept("Board rộng 25.0 mm (trước lần soát thứ tám 23.65 mm): cái giá của việc cho cặp D+/D- đi giữa kênh dưới chip và cho hai làn UART0, via +3V3 và tụ V3 ở phía W của chip cách nhau 0.5 mm. Giữa làn IO0 và cột chân W của module còn 2.3 mm trống: module không dời về W được vì mép vùng cấm anten phải trùng cạnh E.")
    d.unverify("Topology T27 không có nút BOOT/RESET hay connector nào ngoài USB; mạch tự nạp DTR/RTS chưa mô phỏng thời gian.")
    return d

def T26():
    cx, cy = 8.55, 17.7
    ux, uy = 8.0, 27.85
    yn = uy - 5.85
    xe = 17.8                                   # làn +5V dọc cạnh E, ngoài header SWIM: cách pad header 0.55 mm, cách mép board 0.75 mm
    ys = uy + 5.8                               # làn +5V phía nam chip: cách pad GND của tụ VDD 0.525 mm
    d = Design("T26", 18.75, 34.6, "649 mm2 (gợi ý 900). Xếp dọc: USB-C, CH340C, STM8; UART đi xuống dọc cạnh W, +5V đi xuống dọc cạnh E qua header SWIM rồi vòng phía nam chip tới tụ VDD. "
                                   "Rộng hơn bản trước 0.65 mm và dài hơn 0.7 mm: các làn dọc mép board cách mép 0.75 mm và cách pad bên trong 0.5 mm; hai làn UART cách nhau 0.55 mm.")
    taps = usb_ch340_r0(d, cx, cy, tvs="D1", east=True)
    chip_x = taps["chip_x"]
    d.at("R4", chip_x - 5.325, cy - 3.175, 180, "R 1k của TXD ngay trước chân 2, thẳng hàng, khe 0.65 mm.")
    d.at("R5", ux - 4.5, yn + 0.325, 90, "R 1k của PD5_TX đứng nối tiếp trên làn trong, giữa hai chip: CH_RX vào pad 2 từ phía W, UART_TX rời pad 1 xuống chân 2. "
                                         "UART_RX đi vòng phía W của nó (đoạn chéo cách góc pad 1 1.3 mm); không track nào đi giữa hai pad.")
    stm8_west(d, ux, uy, U="U2", CV="C4", CD="C5", RN="R3", J=None, feed="south", pull="sw")
    y2, y3 = round(uy - 2.275, 4), round(uy - 1.625, 4)     # chân 2 (PD5_TX) và chân 3 (PD6_RX) của STM8
    xt, xr = round(ux - 3.9, 4), round(ux - 4.32, 4)        # điểm gập cuối của UART_TX và UART_RX trước hàng chân: so le 0.42 mm để hai đoạn chéo cách nhau 0.5 mm
    xl = round(chip_x - 6.85, 4)                            # làn ngoài của UART_RX dọc cạnh W
    d.r("CH_TX", "U1.2", "R4.1", why="Thẳng, 0.65 mm.")
    d.r("UART_RX", "R4.2", f"y={cy - 2.5}", "sw 0.7", f"y={round(y3 - (xr - xl), 4)}", f"se {round(xr - xl, 4)}", "U2.3",
        why="Sau R4 đi thẳng xuống 0.2 mm, chéo 0.7 mm ra làn ngoài (cách mép board 0.825 mm, cách làn CH_RX 0.55 mm), xuống qua khỏi R5, rồi MỘT đoạn chéo 2.5 mm tới hàng chân 3 "
            "và 0.72 mm thẳng vào chân 3 (PD6_RX) từ đầu ngoài của pad. Vùng trước chân 2-4 để trống (R kéo NRST đã dời sang phía W cột tụ): đoạn chéo cách track UART_TX và đoạn chéo của NRST 0.5 mm mỗi bên. "
            "Làn ngoài ở CH340C (chân 2, phía trên) tới chân thấp hơn ở STM8 (chân 3): hai đường UART lồng nhau, không cần bắt chéo. "
            "(Trước đợt hai của lần soát thứ tám: UART_RX lách qua khe 1.3 mm giữa pad R kéo NRST và hàng chân, cách pad 0.25 mm và cách UART_TX 0.2 mm.)")
    d.r("CH_RX", "U1.3", f"x={chip_x - 5.65}", "sw 0.4", f"y={yn - 0.9}", "se 0.4", "R5.2",
        why="RXD xuống làn trong (cách làn UART_RX 0.55 mm, cách pad tụ V3 0.85 mm), đi qua khỏi via GND của tụ V3 rồi mới vát 45° và vào pad 2 của R5 từ phía W, vuông góc mép pad và đúng tâm pad. "
            "(Đi chéo sớm hơn để vào pad từ phía trên thì đoạn chéo chỉ cách via đó 0.41 mm.)")
    d.r("UART_TX", "R5.1", f"y={round(y2 - (xt - (ux - 4.5)), 4)}", f"se {round(xt - (ux - 4.5), 4)}", "U2.2",
        why="Rời pad 1 của R5 thẳng xuống theo trục linh kiện 1.4 mm, một đoạn chéo 0.6 mm tới hàng chân 2 rồi 0.3 mm thẳng vào chân 2 (PD5_TX) từ đầu ngoài của pad: 2.7 mm. "
            "Cuối đoạn thẳng cách đoạn chéo của UART_RX 0.5 mm.")
    xj = ux + 8.2
    d.at("J2", xj, uy + 3.9, 180, "Cạnh E, xoay 180°: +5V ở dưới cùng (làn +5V dọc cạnh E vào chân này rồi đi tiếp sang MCU ở phía nam chip), rồi SWIM, NRST, GND lên trên.")
    d.r("+5V", taps["east"], f"x={xe - 0.4}", "se 0.4", f"y={round(uy + 3.4, 4)}", "sw 0.5", "J2.1", w=0.4,
        why="Trunk +5V đi tiếp về E sau chữ T của CH340C, vát 45°, xuống dọc cạnh E phía ngoài header SWIM (cách các chân 0.55 mm, cách mép board 0.75 mm), vát 45° rồi thẳng vào chân 1 của header từ phía E. "
            "Mọi tải của STM8 nằm sau pad tụ bulk; không tải nào lấy nguồn từ pad VBUS trái.")
    d.r("+5V", "J2.1", f"x={round(ux - 1.7, 4)}", "sw 1.9", f"x={round(ux - 6.575, 4)}", "nw 0.4", [round(ux - 6.975, 4), round(uy + 3.075, 4)], w=0.4,
        why="+5V đi XUYÊN qua chân 1 của header SWIM rồi sang MCU: chạy ngang phía nam chip, chéo 1.9 mm xuống dưới pad GND của tụ VDD (khe 0.525 mm; cách mép board 0.75 mm), vòng ra ngoài cột tụ, "
            "vát 45° rồi lên dọc mép W tới điểm rẽ vào pad tụ VDD. Phía bắc nút nguồn của MCU bị hai đường UART vây kín, nên nguồn đến từ phía nam. Không via.")
    d.r("SWIM", "U2.18", f"x={ux + 3.9}", "d:J2.2", why="Ra khỏi hàng pad rồi gập 45° xuống header.")
    d.r("NRST", "U2.4", f"x={ux - 1.5}", "via", "s:J2.3",
        why="Hai làn dưới thân chip đã dùng cho UART và phía nam dùng cho +5V: NRST xuống B.Cu bằng một via dưới thân chip và đi thẳng tới chân xuyên lỗ của header (không cần via thứ hai).")
    d.zone()
    d.accept("Một via tín hiệu trên NRST.")
    d.accept("R_DETOUR trên +5V: nguồn của STM8 đi vòng cạnh E và phía nam chip (khoảng 46 mm) thay vì làn thẳng dọc cạnh W từ pad VBUS trái. Làn cũ lấy nguồn trước TVS và không qua tụ bulk; "
             "đường mới giữ đúng thứ tự pad VBUS -> TVS -> tụ bulk -> tải mà không thêm via nào.")
    return d


def T37():
    cx, cy = 9.15, 17.7
    ux, uy = 12.55, 30.2
    qy, xj = uy + 9.9, ux + 9.2
    xrx, xtx = 0.9, 1.65                    # hai làn UART dọc cạnh W, CẢ HAI ở phía W của header: cách mép board 0.525 mm, cách nhau 0.5 mm, cách pad header 0.5 mm
    xh = 3.125                              # header UART: mỗi đường UART vào chân của nó từ phía W, đi xuyên pad rồi ra phía E sang MCU
    yr = round(uy - 3.15, 4)                # chân 3 của header = tung độ UART_RX rời header về E
    yh = round(yr - 2.54, 4)                # chân 2 của header: UART_TX rời pad về E ở tung độ này
    y2, y3 = round(uy - 2.275, 4), round(uy - 1.625, 4)     # chân 2 (PD5_TX) và chân 3 (PD6_RX) của STM8
    xt, xr = round(ux - 3.9, 4), round(ux - 4.32, 4)        # điểm gập cuối của UART_TX và UART_RX trước hàng chân: so le 0.42 mm để hai đoạn chéo cách nhau 0.5 mm
    d = Design("T37", 24.35, 47.7, "1161 mm2 (gợi ý 900). Xếp dọc: USB-C + CH340C, header UART ở cạnh W, lõi STM8, ba kênh MOSFET, connector RGB ở cạnh S; header SWIM ở cạnh E. "
                                  "UART đi hết trên F.Cu và vào chân 2/3 của STM8 từ phía ngoài; mọi nhánh +5V tách khỏi một trunk chạy ngang ngay sau tụ bulk. "
                                  "Rộng hơn bản trước 1.1 mm và dài hơn 0.4 mm: header UART lùi vào 0.525 mm để hai làn UART đi phía W của nó (CH340C và lõi STM8 dời 0.5 mm về E theo), "
                                  "trunk +5V cạnh E cách pad header SWIM và cách mép board 0.5 mm, hàng MOSFET lùi xuống 0.4 mm cho PWMG.")
    taps = usb_ch340_r0(d, cx, cy, tvs="D1", east=True)
    chip_x = taps["chip_x"]
    stm8_west(d, ux, uy, U="U2", CV="C4", CD="C5", RN="R3", J=None, pull="sw", pull_x=-6.85)
    stm8_east_n(d, ux, uy, U="U2", RN="R3", J2="J2", xj=xj, feed=False)
    centres = [ux - 1.45 + 3.6 * index for index in range(3)]
    nmos_channel(d, centres[0], qy, "Q3", "R8", "R9", "PWMB", "GATEB")
    nmos_channel(d, centres[1], qy, "Q2", "R6", "R7", "PWMG", "GATEG")
    nmos_channel(d, centres[2], qy, "Q1", "R4", "R5", "PWMR", "GATER")
    d.r("PWMB", "U2.1", f"x={ux - 0.8}", "se 0.3", "R8.1",
        why="PD4 (chân 1) vào đầu trong của pad, đi dưới thân chip xuống thẳng R nối tiếp của kênh B.")
    d.r("PWMG", "U2.20", f"x={ux + 1.3}", "sw 0.3", f"y={uy + 2.9}", "se 2.1", "R6.1",
        why="PD3 (chân 20) cũng đi dưới thân chip, ra ở đầu dưới (cách góc pad chân 11 0.5 mm; bản trước 0.23 mm), chéo 2.1 mm sang cột R nối tiếp của kênh G rồi 0.18 mm thẳng xuống pad theo trục pad.")
    x4 = round(centres[2] + 0.95, 4)                        # cột R nối tiếp của kênh R
    d.r("PWMR", "U2.10", f"x={round(ux - 1.65, 4)}", "via", "se 0.275", f"x={round(x4 - 0.9, 4)}", "se 0.9", "via", "R4.1",
        why="PA3 (chân 10) nằm ở phía W của PWMB và PWMG nhưng kênh R ở phía E: thứ tự chân và thứ tự kênh không khớp, phải có một chỗ bắt chéo. "
            "PWMR xuống B.Cu bằng một via ở đầu trong của pad (cách pad 0.18 mm), đi 8.6 mm dưới PWMB và PWMG, lên lại ở via phía trên pad 1 của R nối tiếp kênh R "
            "rồi 1.08 mm thẳng vào pad theo trục linh kiện. Trước đây đường này chạy trên F.Cu, chui giữa hai pad của bốn điện trở.")
    d.at("J4", ux + 6.15, qy + 5.3, 180, "Cạnh S, xoay 180°: chân 4-3-2 (B, G, R) từ W sang E trùng thứ tự ba kênh, chân 1 (+5V) ở đầu E, phía trunk nguồn.")
    d.r("LED_B", "Q3.3", f"y={qy + 2.1}", "w=0.8", "se 1.6", "J4.4", w=0.6,
        why="Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm, một đoạn chéo 1.6 mm về hoành độ chân connector rồi thẳng xuống chân.")
    d.r("LED_G", "Q2.3", f"y={qy + 2.1}", "w=0.8", "J4.3", w=0.6, why="Chân connector nằm ngay dưới chân D: một đường thẳng, cổ 0.6 mm tới khi cách mép pad 0.43 mm.")
    d.r("LED_R", "Q1.3", f"y={qy + 2.1}", "w=0.8", "sw 1.6", "J4.2", w=0.6, why="Như kênh B, đối xứng.")
    # --- +5V: trunk chạy ngang ngay sau tụ bulk; ba nhánh (CH340C, MCU, LED) đều tách ra SAU pad tụ bulk
    trunk_x = xj + 1.6                      # trunk 0.5 mm: cách pad header SWIM 0.5 mm, cách mép board 0.75 mm
    ytr = taps["yt"]                        # tung độ trunk +5V chạy ngang phía trên chân 16 của CH340C
    xm = round(cx + 6.45, 4)                # làn +5V của MCU, dọc phía E CH340C (cách via GND của tụ bulk 0.55 mm)
    ya = round(yr - 1.75, 4)                # làn đó chạy ngang về W, phía trên hai đường UART
    xa = round(ux - 5.15, 4)                # via xuống B.Cu ở cuối làn: cách đoạn chéo của UART_TX 0.55 mm
    xb, yb = round(ux - 8.25, 4), round(uy - 1.0, 4)        # via lên lại F.Cu ở phía W R kéo NRST, ngay ngoài courtyard của header UART
    d.r("+5V", taps["east"], [trunk_x - 0.4, ytr], [trunk_x, ytr + 0.4], [trunk_x, qy - 0.65], "sw 4.65", "J4.1", w=0.5,
        why="Trunk +5V đi tiếp về E sau chữ T của CH340C, rồi xuống dọc cạnh E (ngoài header SWIM), chéo 4.4 mm về cột chân 1 của connector RGB và thẳng xuống chân: "
            "pad VBUS -> TVS -> tụ bulk -> tải LED. Dòng LED không đi qua vùng MCU.")
    d.r("+5V", [trunk_x, uy - 4.165], "J2.1", w=0.5, why="Nhánh 1.6 mm vào chân 1 của header SWIM.")
    d.r("+5V", [xm, ytr], f"y={round(ya - 0.4, 4)}", "sw 0.4", f"x={xa}", "via", f"s:{xb},{yb}", "via", f"y={round(uy - 0.025, 4)}", "se 0.4", "R3.1", w=0.4,
        why="+5V của MCU tách khỏi trunk bằng chữ T vuông góc ngay sau tụ bulk (không chung đoạn nào với dòng LED), xuống dọc phía E CH340C, chạy ngang về W phía trên hai đường UART, "
            "rồi nhảy 5.2 mm qua B.Cu dưới hai đường UART (via trên cách đoạn chéo của UART_TX 0.55 mm; đoạn B.Cu cắt hai đường UART gần vuông góc) và lên lại ở via phía W R kéo NRST, "
            "ngay ngoài courtyard của header UART. Từ via xuống 1 mm, vát 45° rồi vào pad 1 của R kéo từ phía W đúng tâm pad; nhánh xuống tụ VDD rời chính pad đó (khối stm8_west). "
            "Nút nguồn của MCU bị vây kín trên F.Cu: bắc là hai đường UART, đông là cột chân, nam là các đường PWM; làn cũ dọc mép W chỉ tới được vì nó lấy nguồn ở pad VBUS trái, trước TVS và không qua tụ bulk.")
    # --- UART: F.Cu, qua header UART, vào chân 2/3 của STM8 từ phía ngoài
    d.at("J3", xh, round(yr - 5.08, 4), 0, "Cạnh W; GND, UART_TX, UART_RX từ trên xuống. Hai làn UART đi xuống ở phía W của header; mỗi đường rẽ vào chân của nó từ phía W, đi xuyên pad "
                                              "và rời pad về phía E sang MCU: hai đường không bắt chéo, không đường nào phải lách giữa header và chip. "
                                              "Header lùi vào 0.525 mm so với bản trước để hai làn có chỗ: courtyard cách mép board 1.36 mm.")
    d.r("UART_RX", "U1.2", f"x={xrx + 0.4}", "sw 0.4", f"y={round(yr - 0.5, 4)}", "se 0.5", "J3.3", f"x={round(xr - (y3 - yr), 4)}", f"se {round(y3 - yr, 4)}", "U2.3",
        why="TXD của CH340C xuống làn ngoài dọc cạnh W (cách mép board 0.525 mm, cách làn UART_TX 0.5 mm), qua khỏi chân 2 của header, vát 45° rồi vào chân 3 từ phía W đúng tâm pad; "
            "rời pad về E, chạy ngang 2.7 mm, một đoạn chéo 1.5 mm xuống hàng chân 3 rồi 0.72 mm thẳng vào chân 3 (PD6_RX) từ đầu ngoài của pad. Không via. "
            "Vùng trước chân 2-4 để trống (R kéo NRST đã dời sang phía W cột tụ): đoạn chéo này cách đoạn chéo của UART_TX và của NRST 0.5 mm mỗi bên.")
    d.r("UART_TX", "U1.3", f"x={xtx + 0.4}", "sw 0.4", f"y={round(yh - 0.4, 4)}", "se 0.4", "J3.2", f"x={round(xt - (y2 - yh), 4)}", f"se {round(y2 - yh, 4)}", "U2.2",
        why="RXD của CH340C xuống làn trong (cách pad tụ V3 1.8 mm, cách chân GND của header 0.5 mm), vát 45° rồi vào chân 2 của header từ phía W đúng tâm pad; rời pad về E 1.3 mm, "
            "rồi MỘT đoạn chéo 3.4 mm xuống hàng chân 2 và 0.3 mm thẳng vào chân 2 (PD5_TX) từ đầu ngoài của pad. Đoạn chéo cách chỗ UART_RX bắt đầu chéo và cách via +5V 0.5 mm. "
            "Làn ngoài ở CH340C tới chân thấp hơn ở header và ở STM8: hai đường lồng nhau, không bắt chéo, không via. "
            "(Trước lần soát thứ tám: hai đường đi hai bên header, sát pad header 0.225 mm, rồi chạy cách nhau 0.2 mm tới MCU. Sau đợt một của lần soát đó chúng vẫn chụm lại 0.2 mm "
            "trong khe 1.3 mm giữa pad R kéo NRST và hàng chân.)")
    d.r("NRST", "U2.4", f"s:{ux - 1.45},{uy - 0.8}", "via", "d:J2.3",
        why="NRST cũng xuống B.Cu dưới thân chip và đi thẳng tới chân xuyên lỗ của header SWIM: một via, đặt cách track PWMB 0.525 mm (bản trước 0.38 mm).")
    d.zone()
    d.accept("Ba via tín hiệu: một trên NRST (đầu kia của đoạn B.Cu là chân xuyên lỗ của header SWIM) và hai trên PWMR (bắt chéo PWMB và PWMG).")
    d.accept("Hai via nguồn trên nhánh +5V của MCU (nhảy 5.2 mm dưới hai đường UART): đổi lấy thứ tự pad VBUS -> TVS -> tụ bulk -> tải cho MCU mà không phải cho nguồn MCU đi chung trunk với dòng LED. "
             "Hai cách không via đều kém hơn: lấy nguồn MCU ở cuối trunk LED (chung 45 mm với dòng PWM của LED) hoặc một làn riêng 100 mm vòng quanh board.")
    d.accept("Header UART nằm phía trên hàng chân 2/3 để hai đường UART đi trên F.Cu vào hai chân đó từ phía ngoài; đổi lại bỏ được hai via UART.")
    d.accept("R kéo NRST cách chân 4 2.8 mm (trước 1.37 mm) và nguồn của MCU đi xuyên pad 1 của nó: đổi lấy vùng trước chân 2-4 trống cho hai đường UART và NRST xoè ra cách nhau 0.5 mm.")
    d.accept("P_EDGE: courtyard của header UART cách cạnh W 1.36 mm (quá mức 1.0 mm): hai làn UART đi giữa header và mép board với khe 0.5 mm mỗi phía cần 2.275 mm tới mép pad.")
    d.unverify("Dòng LED RGB không có trong topology: trunk +5V 0.5 mm (~1.4 A theo IPC-2221) và track tải 0.8 mm; mỗi chân S hai via 0.3 mm (~3.0 A).")
    return d


def T50():
    mx, my = 29.4, 30.0
    cx = mx - 10.9
    lx, ly = mx + 2.1, 3.8                      # LDO dời 0.1 mm về E: tụ vào của nó cách trunk +5V 0.525 mm khi trunk đã cách chân vỏ connector 0.53 mm
    ux, uy = 14.85, my - 13.2
    sx, yp = mx - 21.4, my + 1.755            # đường CD (chân 17 của module) nằm 6.2 mm phía trên tâm hàng pad của khe thẻ, như T44
    sy = yp + 7.725
    d = Design("T50", 36.15, 48.4, "1750 mm2 (gợi ý 1600). Module xoay -90°, anten nhô ra cạnh E. Trên: USB-C và LDO; dải giữa phía W: RS-485; dưới: khe thẻ (W) và nút BOOT cùng trên cạnh S. "
                                   "Lần soát thứ tám: khối thẻ và nút BOOT lùi xuống 0.5 mm (board 47.9 -> 48.4) để đường CD cách thanh +3V3 của thẻ 0.5 mm và thanh đó cách pad GND của tụ 10u 0.5 mm; "
                                   "bốn đường của bó SPI cách nhau 0.5 mm, lấp vừa hành lang 3.3 mm giữa pad vỏ của khe thẻ và cột chân W của module (trước: bốn đường chụm lại, cách nhau 0.25 mm).")

    def X(offset):
        return sx + offset

    def Y(offset):
        return yp + offset

    # --- nguồn
    taps = usb_power(d, cx, J="J1", RA="R1", RB="R2", C="C1", net="+5V", tvs="D1", side="e", bulk_dx=5.6)
    ldo = ldo_ams1117(d, lx, ly, U="U1", CI="C2", CO="C3", co="s")
    d.r("+5V", taps["tap"], [cx + 5.6, 6.55], [cx + 6.05, 6.1], "C2.1", "U1.3", w=0.5,
        why="+5V rời pad tụ bulk lên khối LDO (nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN), đi phía E chân vỏ connector, vát 45° rồi thẳng vào pad tụ vào theo trục pad, tiếp tới chân VIN. "
            "Trunk đứng giữa chân vỏ connector (0.53 mm) và pad GND của tụ vào (0.525 mm); trước đợt hai của lần soát thứ tám nó cách chân vỏ 0.28 mm suốt 1.7 mm.")
    core = esp32_core(d, mx, my, -90, U="U2", CB="C4", CD="C5", RE="R3", CE="C6")
    P = core["P"]
    d.r("+3V3", ldo["out"], [lx + 3.15, my - 15.16], P(-13.9, -3.99), "C4.1", w=0.6,
        why="+3V3 rời pad tụ ra của LDO (tab -> pad tụ ra -> tải) xuống dọc cạnh E tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3.")
    # --- RS-485
    block = rs485_block(d, ux, uy, U="U3", C="C7", J="J2", RT="R4", RU="R5", RD="R6", DA="D2", DB="D3", trunk_y=-3.0)
    d.r("+3V3", [lx + 3.15, uy - 3.0], f"x={ux - 6.325}", "sw 0.35", block["bias"], w=0.5,
        why="Thanh +3V3 tách từ làn dọc cạnh E, chạy về W phía bắc các đường RS-485: qua điểm rẽ vào VCC (dưới thân SOIC), chéo 0.35 mm rồi 0.35 mm thẳng vào pad 1 của R bias từ phía E theo trục pad. "
            "Thấp hơn bản trước 0.1 mm: cách via GND của tụ bulk 0.55 mm và cách hàng chân trên của SP3485 0.55 mm (trước lần soát thứ tám: 0.45 và 0.65 mm).")
    d.r("RS485_TX", "U2.10", [mx - 6.17, uy - 1.505], [mx - 6.57, uy - 1.905], "U3.4", why="IO17 lên bắc rồi sang W vào chân DI: đường trên cùng.")
    d.r("RS485_RX", "U2.11", [mx - 7.44, uy + 2.305], [mx - 7.84, uy + 1.905], "U3.1", why="IO18 lên rồi sang W vào chân RO.")
    d.r("RS485_DE", "U2.12", [mx - 8.71, uy + 3.45], [mx - 9.11, uy + 3.05], f"x={ux + 1.1}", "nw 0.3", f"y={uy - 0.335}", "ne 0.3", "U3.3",
        why="IO8 là chân trong cùng nên DE là đường dưới cùng: đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad (như T38).")
    d.r("RS485_DE", "U3.2", f"x={ux + 0.8}", why="RE# nối chữ T vào đoạn dọc của DE.")
    # --- microSD (hình học của T44, bó SPI đến từ cột chân W của module)
    d.at("J3", sx, sy, 0, "Cạnh S, góc SW: hàng pad quay lên; bó SPI từ cột chân W của module đi xuống ngay cạnh đầu E của hàng pad.")
    d.at("C9", X(-1.3), Y(-2.025), 180, "Tụ 100n ngay trên pad VDD (khe 0.95 mm); pad GND nằm chếch trên pad VSS, hai pad nối nhau qua vùng đổ đồng, mỗi pad có via ngay cạnh.")
    d.at("C8", X(-1.475), Y(-3.975), 180, "Tụ 10u phía trên tụ 100n: tâm pad 1 nằm đúng trên đường thẳng xuống VDD và cùng tung độ với pad 1 của ba pull-up phía E, nên thanh +3V3 của chúng vào pad này đúng trục.")
    d.at("R7", X(0.97), Y(-3.15), -90, "Pull-up CMD: gần cột tụ nhất mà courtyard không chạm tụ 10u; pad 2 lệch pad CMD 0.4 mm.")
    d.at("R11", X(2.43), Y(-3.15), -90, "Pull-up DAT3 (CS), cách pull-up CMD 1.46 mm; pad 2 lệch pad DAT3 0.76 mm.")
    d.at("R10", X(3.89), Y(-3.15), -90, "Pull-up DAT2; pad 2 lệch pad DAT2 1.12 mm. Hàng pull-up cách hàng pad thẻ 1.33 mm: vừa đủ cho đoạn chéo dài nhất này cộng 0.1 mm thẳng ở mỗi đầu.")
    d.at("R8", X(-4.075), Y(-3.15), -90, "Pull-up DAT0; pad 2 lệch pad DAT0 0.25 mm.")
    d.at("R9", X(-5.55), Y(-3.15), -90, "Pull-up DAT1; pad 2 lệch pad DAT1 0.63 mm.")
    for (net, pin_number, pad_number, lane, level, pad_x), pin_dy in zip(SD_LANES, (-3.175, -1.905, -0.635, 0.635)):
        pin, pad = f"U2.{pin_number}", f"J3.{pad_number}"
        d.r(net, pin, [X(lane) + 0.4, my + pin_dy], [X(lane), my + pin_dy + 0.4], [X(lane), Y(level - 0.4)], [X(lane - 0.4), Y(level)], [X(pad_x + 0.4), Y(level)], [X(pad_x), Y(level - 0.4)], pad, w=0.2,
            why="Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. " + SD_LANES_WHY
                + " Làn ngoài cùng cách cột chân W của module 0.5 mm.")
    d.r("SD_CD", "U2.17", [X(-6.25), Y(-6.2)], [X(-6.65), Y(-5.8)], [X(-6.65), Y(-1.525)], [X(-5.875), Y(-0.75)], "J3.9", w=0.2,
        why="CD là chân ngoài cùng ở cả hai đầu: đi thẳng sang W phía trên hàng pull-up rồi xuống pad. Cách thanh +3V3 của thẻ 0.5 mm, làn dọc cách pad pull-up DAT1 0.525 mm (trước lần soát thứ tám: 0.245 và 0.475 mm).")
    d.r("+3V3", "C7.1", [ux - 2.475, uy + 5.8], [ux - 2.875, uy + 6.2], [X(-4.3), uy + 6.2], [X(-4.7), uy + 6.6], [X(-4.7), Y(-7.15)], "via", f"s:{X(-4.075)},{Y(-5.1)}", "via", w=0.4,
        why="+3V3 của thẻ lấy từ pad tụ VCC của SP3485 (đã ở phía nam cặp A/B): rời pad tụ xuống dưới theo trục pad, rồi chui dưới đường CD bằng 2.3 mm B.Cu, lên lại bằng một via nằm trên thanh +3V3, "
            "cách pad pull-up 0.43 mm (không đè lên pad): vùng pull-up bị CD và bó SPI vây kín trên F.Cu. Via đầu cách đường CD 0.55 mm.")
    d.r("+3V3", "R9.1", "R8.1", [X(-4.075), Y(-5.1)], "ne 0.3", f"x={X(-0.525 - 0.4)}", "se 0.4", "C8.1", w=0.4,
        why="Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> thẳng lên điểm via -> vát 45°, vòng phía trên pad GND của tụ 10u (khe 0.5 mm; trước lần soát thứ tám 0.25 mm), vát 45° rồi 0.3 mm thẳng xuống pad 1 của tụ từ phía trên theo trục pad.")
    d.r("+3V3", "C8.1", "C9.1", "J3.4", w=0.4, why="Tụ 10u -> tụ 100n -> pad VDD, một đường thẳng.")
    d.r("+3V3", "R10.1", "R11.1", "R7.1", "C8.1", w=0.4,
        why="Thanh +3V3 của ba pull-up phía E: một đường thẳng qua tâm pad 1 của ba điện trở, vào pad 1 của tụ 10u từ phía E theo trục pad và kết thúc ở tâm pad, trên đường VDD đi dọc.")
    d.r("SD_CMD", "R7.2", "z:J3.3", w=0.2, why="Pull-up xuống pad CMD: thẳng ra khỏi pad, một đoạn chéo 0.4 mm giữa khe, thẳng vào pad thẻ theo trục pad.")
    d.r("SD_CS", "R11.2", "z:J3.2", w=0.2, why="Pull-up xuống pad DAT3: đoạn chéo 0.76 mm, song song với hai đoạn chéo bên cạnh.")
    d.r("SD_D2", "R10.2", "z:J3.1", w=0.2, why="Pull-up xuống pad DAT2: đoạn chéo 1.12 mm, 0.1 mm thẳng ở mỗi đầu.")
    d.r("SD_D0", "R8.2", "z:J3.7", w=0.2, why="Pull-up xuống pad DAT0: thẳng ra khỏi pad, một đoạn chéo 0.25 mm giữa khe, thẳng vào pad thẻ theo trục pad.")
    d.r("SD_D1", "R9.2", "z:J3.8", w=0.2, why="Pull-up xuống pad DAT1: đoạn chéo 0.63 mm.")
    d.gv("C9.2", f"x={X(-3.05)}", why="Via hồi của hai tụ, ngay cạnh pad GND của tụ 100n (khe 0.23 mm) và chếch dưới pad GND của tụ 10u (khe 0.93 mm).")
    d.gv("J3.6", [X(-2.775), Y(-1.15)], why="Pad VSS của thẻ: via riêng ngay trên pad (khe 0.25 mm), lệch 0.05 mm về W để cách pad GND của tụ 100n 0.17 mm; như T44.")
    d.gv("J3.SH#1", "e 1.2", why="Pad vỏ phía W của khe thẻ: via riêng ngay cạnh pad về phía trong khe thẻ (khe 0.4 mm), không track.")
    d.gv("J3.10", "n 1.1", why="Pad 10 (tiếp điểm công tắc phát hiện thẻ, nối GND): via ngay phía trên pad (khe 0.4 mm). Phía E của pad, cách mép pad 0.2 mm, là một dải cấm đồng rộng 0.7 mm của footprint, nên via nằm dọc theo cạnh khe thẻ, giữa hai vùng cấm.")
    d.gv("J3.SH#2", "e 1.2", why="Pad vỏ dài phía W: via ngay cạnh pad (khe 0.4 mm).")
    d.gv("J3.SH#3", "s 1.15", why="Pad vỏ phía E bị bó SPI vây kín trên F.Cu: via riêng.")
    d.gv("J3.SH#4", "n 1.5", why="Pad vỏ ở góc SE: via ngay phía trên pad (khe 0.25 mm). Phía W của pad là vùng cấm đồng của footprint.")
    # --- nút BOOT và LED
    d.at("SW1", mx - 8.1, my + 15.05, 0, "Cạnh S, bên phải khe thẻ; pad 1 bên trái nằm thẳng dưới chân IO0.")
    d.r("IO0", "U2.27", "SW1.1#1", "SW1.1#2", why="Thẳng xuống pad nút, rồi nối sang pad cùng số dưới thân nút.")
    d.gv("SW1.2#1", "e 1.3", why="Via GND của nút BOOT.")
    d.gv("SW1.2#2", "w 1.3", why="Pad GND thứ hai của nút: via riêng, đối xứng, dưới thân nút.")
    d.at("R12", mx - 5.345, my + 10.6, 0, "R của LED nằm ngang giữa module và nút BOOT, pad 1 thẳng dưới chân IO38 (khe 0.63 mm).")
    d.at("D4", mx - 2.3, my + 10.6, 180, "LED nối tiếp ngay sau R, cathode quay về E.")
    d.r("LED_STAT", "U2.31", "R12.1", why="Thẳng xuống, 1.85 mm.")
    d.r("LED_STAT_A", "R12.2", "D4.2", why="Thẳng.")
    d.gv("D4.1", "e 1.0", why="Cathode LED xuống mặt GND.")
    d.zone()
    d.accept("Hai via nguồn (+3V3) để vào vùng pull-up của thẻ; +3V3 của thẻ đi qua đoạn 0.4 mm dưới thân SP3485.")
    d.accept("R_DECOUPLE_PATH của tụ ra LDO: 4.6 mm đo tâm pad tụ -> tâm tab, trong khi mép tab cách mép pad tụ 1.98 mm: tab SOT-223 dài 3.8 mm và courtyard của nó không cho tụ đứng gần hơn về phía S; phía E là mép board. Bản trước tụ đứng ở phía chân 2 (2.75 mm) nhưng tải lấy nguồn từ tab, không qua tụ.")
    d.accept("Tụ 10u của module và của thẻ cách chân nguồn hơn 2 mm: chỗ sát chân dành cho tụ 100n.")
    d.unverify("Bó SPI và năm via GND (cạnh các pad vỏ và pad 10) nằm dưới thân khe thẻ: chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT.")
    d.unverify("Dòng tiêu thụ của thẻ SD và module khi phát Wi-Fi qua AMS1117 (tản nhiệt chỉ có tab + track): chưa tính.")
    return d
