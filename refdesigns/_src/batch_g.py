"""Đợt G: các board ghép lớn có USB-C + ESP32-S3 hoặc STM8."""
from common import Design, usb_esd, usb_power, ldo_ams1117, esp32_core, usb_ch340_r0, stm8_west, stm8_east_n, nmos_channel, rs485_block


def T22():
    cx = 5.45
    mx, my = cx + 10.73, 25.0                    # chân IO19 (chân 13) nằm đúng dưới chân 3 của IC ESD: D- thẳng
    ux, uy = mx + 2.0, 3.8
    d = Design("T22", 22.93, 40.9, "938 mm2 (gợi ý 900). Module xoay -90°: anten nhô ra cạnh E, xa connector USB ở góc NW; LDO ở góc NE ngay trên chân 3V3; D+/D- đi thẳng 2 mm từ IC ESD xuống IO20/IO19.")
    front = usb_esd(d, cx, net="+5V")
    ldo = ldo_ams1117(d, ux, uy, U="U2", CI="C2", CO="C3", co="s")
    d.r("+5V", front["vbus_east"], [cx + 5.35, 6.6], [cx + 5.85, 6.1], "C2.1", "U2.3", w=0.5,
        why="+5V rời pad tụ bulk lên khối LDO (nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN), đi phía E chân vỏ connector, vát 45° rồi 0.26 mm thẳng vào pad tụ vào theo trục pad, tiếp tới chân VIN.")
    core = esp32_core(d, mx, my, -90, U="U3", CB="C4", CD="C5", RE="R3", CE="C6")
    P = core["P"]
    d.r("+3V3", ldo["out"], [ux + 3.15, my - 15.06], P(-13.9, -3.99), "C4.1", w=0.6,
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
    cx, cy = 7.3, 19.0
    mx, my = 16.9, 34.5
    yk = 9.69                                   # tung độ đường +5V chạy ngang qua pad TVS và pad tụ bulk
    d = Design("T27", 23.65, 46.3, "1095 mm2 (gợi ý 900). USB-C và CH340C ở nửa trên; module xoay -90° ở nửa dưới, anten nhô ra cạnh E; LDO ở góc NE; hai transistor tự nạp nằm giữa chip và chân EN. "
                                  "Chip và nửa dưới lùi xuống 1.3 mm so với bản trước để tụ bulk đứng được trên đường +5V, giữa TVS và tụ vào của LDO, mà tụ VCC vẫn nằm ngay trên chân 16.")
    chip_x = usb_ch340_r0(d, cx, cy, v3_dx=-4.45, v3_net="+3V3", power=None)["chip_x"]
    # --- nguồn: TVS -> tụ bulk -> tụ vào -> AMS1117, một đường
    d.at("D1", cx + 2.45, yk + 0.485, -90, "TVS đứng ngay dưới pad VBUS phải: cathode đúng trục pad VBUS (khe 0.97 mm), nằm TRÊN đường +5V; anode quay xuống.")
    d.at("C1", 11.22, yk + 0.95, -90, "Tụ bulk treo dưới đường +5V, ngay sau TVS: pad 1 nằm trên đường (khe 0.43 mm tới pad cathode), pad GND quay xuống. Courtyard chạm courtyard connector và courtyard TVS.")
    d.at("U2", 19.1, 7.115, 0, "AMS1117 ở góc NE: ba chân quay về connector, tab (VOUT) quay ra cạnh E, ngay trên làn +3V3 đi xuống module.")
    d.at("C4", 13.65, 8.465, 90, "Tụ vào treo phía trên đường +5V: tâm pad 1 nằm trên đường, cùng tung độ chân VIN, khe 0.58 mm tới chân VIN.")
    d.at("C5", 21.3, 11.75, 180, "Tụ ra 22u ngay dưới tab: pad 1 nằm trên làn +3V3 đi xuống (khe 2.01 mm tới tab).")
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
    d.r("+3V3", "U2.2#2", "C5.1", [22.25, my - 15.26], P(-13.9, -3.99), "C6.1", w=0.6,
        why="+3V3 từ tab thẳng xuống dọc cạnh E: XUYÊN qua pad tụ ra của LDO rồi tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3 của module. Mọi tải +3V3 lấy nguồn sau pad tụ ra.")
    # --- CH340C chạy 3V3: VCC + V3
    d.at("C3", 10.6, round(cy - 5.93, 4), 180, "Tụ 100n của VCC ngay trên chân 16: pad 1 phía E, khe 0.73 mm; nằm giữa tụ bulk (phía trên) và chip.")
    d.r("+3V3", [22.25, 12.9], "x=18.4", "nw 1.3", "x=13.0", "sw 0.4", f"y={round(cy - 6.33, 4)}", "sw 0.4", "C3.1", f"y={round(cy - 4.595, 4)}", "sw 0.15", "U1.16", w=0.4,
        why="Nhánh +3V3 sang CH340C tách khỏi làn dọc cạnh E bằng chữ T vuông góc 0.43 mm BÊN DƯỚI pad tụ ra (bản trước tách ở phía trên pad tụ: dòng tới chip không qua tụ ra), "
            "đi dưới pad GND của tụ ra, chéo 1.3 mm lên hành lang giữa LDO và transistor Q1, chạy về W, rẽ xuống phía E tụ bulk rồi vào pad tụ 100n từ phía E theo trục pad; "
            "rời pad tụ thẳng xuống, vát 45° rồi vào chân VCC từ đầu ngoài của pad theo trục pad.")
    d.r("+3V3", "U1.16", f"x={chip_x + 0.9}", "via", f"d:{round(chip_x - 5.35, 4)},{cy - 0.635}", "via", "C2.1", w=0.4,
        why="V3 (cột W) phải nối VCC (cột E) khi chip chạy 3.3 V. Phía bắc bị cặp USB chắn, phía đông bị DTR/RTS chắn: nhảy 8.8 mm qua B.Cu dưới thân chip; via thứ hai nằm phía NGOÀI pad tụ V3, "
            "nên dòng đi via -> pad tụ V3 -> chân 4 trên một đường thẳng (bản trước via đáp giữa chân và tụ: tụ treo sau một nhánh 0.95 mm).")
    # --- mạch tự nạp: Q1 phía trên đường RTS, Q2 phía dưới đường DTR; không track nào đi giữa hai pad của một linh kiện
    xb = 15.805                      # cột E: chân E của Q1, R5, chân B của Q2
    xl = round(xb - 1.9, 4)          # cột W: chân B của Q1, pad 2 của R4, chân E của Q2
    xv = round(xl - 1.65, 4)         # cột pad 1 của R4 và hai via của DTR
    rail = cy - 1.4                  # đường RTS
    d.at("R4", round(xl - 0.825, 4), cy - 2.22, 0, "R base của Q1 nằm ngang, hẳn phía trên đường RTS (khe 0.22 mm): pad 2 thẳng dưới chân B của Q1, pad 1 quay về chip.")
    d.at("R5", xb, rail + 0.825, -90, "R base của Q2 đứng ở cuối đường RTS: pad 1 nằm trên đường, pad 2 thẳng trên chân B của Q2.")
    d.at("Q1", xb - 0.95, cy - 4.9, 90, "Q1 phía trên: B và E quay xuống hai cột, C quay lên (EN).")
    d.at("Q2", xb - 0.95, cy + 2.9, -90, "Q2 phía dưới: E và B quay lên đúng hai cột đó, C quay xuống (IO0).")
    d.r("RTS", "U1.14", [chip_x + 3.65, cy - 1.905], [chip_x + 4.155, rail], "R5.1", why="RTS# ra E, hạ 0.5 mm bằng một đoạn 45° rồi chạy thẳng dưới R4 tới pad 1 của R5.")
    d.r("RTS", "Q1.2", "R5.1", why="Emitter Q1 thẳng xuống pad 1 của R5: 2.6 mm, cùng một cột.")
    d.r("DTR", "U1.13", [xv, cy - 0.635], f"se {round(xl - xv, 4)}", "Q2.2", why="DTR# thẳng ra E tới via, chéo 1.65 mm sang cột W rồi thẳng xuống emitter Q2.")
    d.r("DTR", [xv, cy - 0.635], "via", [xv, cy - 3.27], "via", "R4.1",
        why="Nhánh DTR lên R base của Q1 phải cắt đường RTS: nhảy 2.6 mm qua B.Cu ngay dưới đường RTS, lên lại ở via phía trên pad 1 của R4 rồi 1.05 mm thẳng vào pad "
            "(vuông góc cạnh dài, đúng tâm). Trước đây đường RTS chui giữa hai pad của R4 để khỏi dùng hai via này.")
    d.r("Q1_B", "R4.2", "Q1.1", why="1.7 mm, thẳng.")
    d.r("Q2_B", "R5.2", "Q2.1", why="1.7 mm, thẳng.")
    d.r("EN", "Q1.3", [xb + 0.595, cy - 5.8375], [xb + 0.995, cy - 5.4375], [xb + 0.995, my - 11.9], [xb + 1.395, my - 11.5], [mx + 2.475, my - 11.5],
        why="Collector Q1 xuống phía E của hai transistor rồi vào nút EN từ phía W, giữa pad R kéo và pad tụ EN (khe 0.85 mm): không cắt nhánh +3V3 bao quanh R kéo.")
    d.r("IO0", "Q2.3", [xb - 0.95, cy + 5.1], [xb - 1.35, cy + 5.5], [2.7, cy + 5.5], [2.3, cy + 5.9], [2.3, my + 9.8], [2.7, my + 10.2], [mx - 11.65, my + 10.2], [mx - 11.25, my + 9.8], "U3.27",
        why="IO0 ở hàng chân phía nam của module: collector Q2 đi về W giữa chip và module, xuống hành lang cạnh W (làn trong cùng) rồi vào chân 27.")
    # --- UART: bắt chéo một lần
    d.r("UART0_RX", "U1.2", f"x={chip_x - 4.05}", "via", f"d:{round(chip_x - 6.0, 4)},{round(cy - 1.225, 4)}", "via", [chip_x - 6.0, my + 10.3], [chip_x - 5.6, my + 10.7], [mx - 0.22, my + 10.7], [mx + 0.18, my + 10.3], "U3.36",
        why="TXD của CH340C -> RXD0. Thứ tự TXD/RXD trên chip ngược chiều với RXD0/TXD0 trên module ở mọi cách xoay: TXD nhảy 2.8 mm qua B.Cu (một đoạn chéo 45°) chui dưới nhánh RXD ngay cạnh chip, "
            "rồi đi làn giữa của hành lang cạnh W. Via thứ hai nằm phía trên hàng chân 4, cách via +3V3 của tụ V3 0.28 mm.")
    d.r("UART0_TX", "U1.3", f"x={chip_x - 6.25}", "sw 0.4", f"y={my + 10.8}", "se 0.4", f"x={mx + 1.05}", "ne 0.4", "U3.37",
        why="RXD của CH340C -> TXD0: làn ngoài cùng, không via.")
    d.zone()
    d.accept("Hai via tín hiệu trên UART0_RX: TXD/RXD của CH340C và RXD0/TXD0 của module ngược chiều nhau ở mọi cách xoay phẳng, phải có một chỗ bắt chéo.")
    d.accept("Hai via nguồn (+3V3) nối V3 với VCC dưới thân CH340C; đoạn B.Cu 8.8 mm cắt ngang dưới cặp USB.")
    d.accept("R_DECOUPLE_PATH của tụ ra LDO: 4.6 mm đo tâm pad tụ -> tâm tab, trong khi mép tab cách mép pad tụ 2.0 mm: tab SOT-223 dài 3.8 mm và courtyard của nó không cho tụ đứng gần hơn về phía S; phía E là mép board.")
    d.accept("Hai via tín hiệu trên DTR. Mạch tự nạp bắt chéo không vẽ phẳng được: quanh hai net DTR và RTS có ba linh kiện (CH340C, Q1, Q2) cùng phải nối ra module, mà thứ tự chân B-C-E của SOT-23 và thứ tự chân 13/14 của CH340C chỉ cho hai trong ba linh kiện đó quay về cùng một phía. Một chỗ bắt chéo là bắt buộc; nó nằm trên DTR (net được chip kéo, trở kháng thấp), không nằm trên EN hay trên nút base.")
    d.accept("UART0 và IO0 dài 35–50 mm vì đi vòng quanh module tới hàng chân phía nam: chấp nhận ở 115200–921600 baud.")
    d.unverify("Topology T27 không có nút BOOT/RESET hay connector nào ngoài USB; mạch tự nạp DTR/RTS chưa mô phỏng thời gian.")
    return d


def T26():
    cx, cy = 7.6, 17.7
    ux, uy = 7.8, 27.85
    yn = uy - 5.85
    xe = 17.5                                   # làn +5V dọc cạnh E, ngoài header SWIM
    d = Design("T26", 18.1, 33.9, "614 mm2 (gợi ý 900). Xếp dọc: USB-C, CH340C, STM8; UART đi xuống dọc cạnh W, +5V đi xuống dọc cạnh E qua header SWIM rồi vòng phía nam chip tới tụ VDD.")
    taps = usb_ch340_r0(d, cx, cy, tvs="D1", east=True)
    chip_x = taps["chip_x"]
    d.at("R4", chip_x - 5.325, cy - 3.175, 180, "R 1k của TXD ngay trước chân 2, thẳng hàng, khe 0.65 mm.")
    d.at("R5", 3.3, yn + 0.825, 90, "R 1k của PD5_TX đứng nối tiếp trên làn trong, giữa hai chip: CH_RX vào pad 2 từ phía trên, UART_TX rời pad 1 xuống chân 2. "
                                    "UART_RX đi vòng phía W của nó; không track nào đi giữa hai pad.")
    stm8_west(d, ux, uy, U="U2", CV="C4", CD="C5", RN="R3", J=None, nrst="south", feed="south")
    d.r("CH_TX", "U1.2", "R4.1", why="Thẳng, 0.65 mm.")
    d.r("UART_RX", "R4.2", f"y={yn + 1.45}", "se 1.55", f"y={uy - 1.9}", "se 0.275", "U2.3",
        why="Sau R4 đi xuống làn ngoài, vòng phía W rồi phía S của R5 (cách pad 0.27 mm), xuống khe giữa R kéo NRST và cột chân, vát 45° rồi vào chân 3 (PD6_RX) từ đầu ngoài của pad theo trục pad. "
            "Làn ngoài ở CH340C (chân 2, phía trên) tới chân thấp hơn ở STM8 (chân 3): hai đường UART lồng nhau, không cần bắt chéo.")
    d.r("CH_RX", "U1.3", f"x={chip_x - 5.2}", "sw 0.4", f"y={yn - 1.7}", "se 1.05", "R5.2",
        why="RXD xuống làn trong, chéo 1.05 mm về cột của R5 rồi 0.25 mm thẳng vào pad 2 từ phía trên theo trục linh kiện.")
    d.r("UART_TX", "R5.1", f"y={yn + 2.2}", "se 0.4", f"y={uy - 2.55}", "se 0.275", "U2.2",
        why="Rời pad 1 của R5 thẳng xuống theo trục linh kiện, lệch 0.4 mm sang E để nhường làn cho UART_RX, vát 45° rồi vào chân 2 (PD5_TX) từ đầu ngoài của pad theo trục pad: 2.6 mm.")
    xj = ux + 8.2
    d.at("J2", xj, uy + 3.9, 180, "Cạnh E, xoay 180°: +5V ở dưới cùng (làn +5V dọc cạnh E vào chân này rồi đi tiếp sang MCU ở phía nam chip), rồi SWIM, NRST, GND lên trên.")
    d.r("+5V", taps["east"], f"x={xe - 0.4}", "se 0.4", f"y={round(uy + 3.5, 4)}", "sw 0.4", "J2.1", w=0.4,
        why="Trunk +5V đi tiếp về E sau chữ T của CH340C, vát 45°, xuống dọc cạnh E phía ngoài header SWIM (khe 0.45 mm tới các chân), vát 45° rồi 0.25 mm thẳng vào chân 1 của header từ phía E. "
            "Mọi tải của STM8 nằm sau pad tụ bulk; không tải nào lấy nguồn từ pad VBUS trái.")
    d.r("+5V", "J2.1", f"x={round(ux - 1.7, 4)}", "sw 1.575", f"x={round(ux - 6.575, 4)}", "nw 0.4", [round(ux - 6.975, 4), round(uy + 3.075, 4)], w=0.4,
        why="+5V đi XUYÊN qua chân 1 của header SWIM rồi sang MCU: chạy ngang phía nam chip, chéo 1.575 mm xuống dưới pad GND của tụ VDD (khe 0.2 mm), vòng ra ngoài cột tụ, "
            "vát 45° rồi lên dọc mép W tới điểm rẽ vào pad tụ VDD. Phía bắc nút nguồn của MCU bị hai đường UART vây kín, nên nguồn đến từ phía nam. Không via.")
    d.r("SWIM", "U2.18", f"x={ux + 3.9}", "d:J2.2", why="Ra khỏi hàng pad rồi gập 45° xuống header.")
    d.r("NRST", "U2.4", f"x={ux - 1.5}", "via", "s:J2.3",
        why="Hai làn dưới thân chip đã dùng cho UART và phía nam dùng cho +5V: NRST xuống B.Cu bằng một via dưới thân chip và đi thẳng tới chân xuyên lỗ của header (không cần via thứ hai).")
    d.zone()
    d.accept("Một via tín hiệu trên NRST.")
    d.accept("R_DETOUR trên +5V: nguồn của STM8 đi vòng cạnh E và phía nam chip (khoảng 45 mm) thay vì làn thẳng dọc cạnh W từ pad VBUS trái. Làn cũ lấy nguồn trước TVS và không qua tụ bulk; "
             "đường mới giữ đúng thứ tự pad VBUS -> TVS -> tụ bulk -> tải mà không thêm via nào.")
    return d


def T37():
    cx, cy = 7.9, 17.7
    ux, uy = 12.05, 30.2
    qy, xj = uy + 9.5, ux + 9.2
    xrx, xtx = 1.4, 2.1                     # hai làn dọc cạnh W: UART_RX, UART_TX
    xh = 2.6                                # header UART: hai làn ngoài đi phía W của nó, UART_TX đi phía E
    xe = 3.8                                # làn của UART_TX phía E header
    yr = round(uy - 2.85, 4)                # UART_RX chạy ngang sang MCU, ngay trên R kéo NRST (khe 0.25 mm); cũng là tung độ chân 3 của header
    yt = round(yr - 0.45, 4)                # UART_TX chạy ngang phía trên nó
    d = Design("T37", 23.25, 47.3, "1100 mm2 (gợi ý 900). Xếp dọc: USB-C + CH340C, header UART ở cạnh W, lõi STM8, ba kênh MOSFET, connector RGB ở cạnh S; header SWIM ở cạnh E. "
                                  "UART đi hết trên F.Cu và vào chân 2/3 của STM8 từ phía ngoài; mọi nhánh +5V tách khỏi một trunk chạy ngang ngay sau tụ bulk.")
    taps = usb_ch340_r0(d, cx, cy, tvs="D1", east=True)
    chip_x = taps["chip_x"]
    stm8_west(d, ux, uy, U="U2", CV="C4", CD="C5", RN="R3", J=None, nrst="south")
    stm8_east_n(d, ux, uy, U="U2", RN="R3", J2="J2", xj=xj, feed=False)
    centres = [ux - 1.45 + 3.6 * index for index in range(3)]
    nmos_channel(d, centres[0], qy, "Q3", "R8", "R9", "PWMB", "GATEB")
    nmos_channel(d, centres[1], qy, "Q2", "R6", "R7", "PWMG", "GATEG")
    nmos_channel(d, centres[2], qy, "Q1", "R4", "R5", "PWMR", "GATER")
    d.r("PWMB", "U2.1", f"x={ux - 0.8}", "se 0.3", "R8.1",
        why="PD4 (chân 1) vào đầu trong của pad, đi dưới thân chip xuống thẳng R nối tiếp của kênh B.")
    d.r("PWMG", "U2.20", f"x={ux + 1.3}", "sw 0.3", f"y={uy + 2.5}", "se 2.1", "R6.1",
        why="PD3 (chân 20) cũng đi dưới thân chip, ra ở đầu dưới, chéo 2.1 mm sang cột R nối tiếp của kênh G rồi 0.18 mm thẳng xuống pad theo trục pad.")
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
    trunk_x = xj + 1.35
    ytr = taps["yt"]                        # tung độ trunk +5V chạy ngang phía trên chân 16 của CH340C
    xm = 14.6                               # làn +5V của MCU, dọc phía E CH340C (cách via GND của tụ VCC 1.0 mm)
    ya = round(yt - 0.9, 4)                 # làn đó chạy ngang về W, phía trên hai đường UART
    xa = round(xe + 0.8, 4)                 # via xuống B.Cu, cách làn UART_TX phía E header 0.375 mm
    d.r("+5V", taps["east"], [trunk_x - 0.4, ytr], [trunk_x, ytr + 0.4], [trunk_x, qy - 0.4], "sw 4.4", "J4.1", w=0.5,
        why="Trunk +5V đi tiếp về E sau chữ T của CH340C, rồi xuống dọc cạnh E (ngoài header SWIM), chéo 4.4 mm về cột chân 1 của connector RGB và thẳng xuống chân: "
            "pad VBUS -> TVS -> tụ bulk -> tải LED. Dòng LED không đi qua vùng MCU.")
    d.r("+5V", [trunk_x, uy - 4.165], "J2.1", w=0.5, why="Nhánh 1.35 mm vào chân 1 của header SWIM.")
    d.r("+5V", [xm, ytr], f"y={round(ya - 0.4, 4)}", "sw 0.4", f"x={xa}", "via", f"s:{round(ux - 8.15, 4)},{round(uy - 0.75, 4)}", "via", [ux - 6.975, uy - 0.75], w=0.4,
        why="+5V của MCU tách khỏi trunk bằng chữ T vuông góc ngay sau tụ bulk (không chung đoạn nào với dòng LED), xuống dọc phía E CH340C, chạy ngang về W phía trên hai đường UART, "
            "rồi nhảy 3.7 mm qua B.Cu dưới hai đường UART và lên lại ở phía W nhánh dọc nối R kéo NRST với tụ VDD, gặp nhánh đó vuông góc. "
            "Nút nguồn của MCU bị vây kín trên F.Cu: bắc là hai đường UART, đông là cột chân, nam là các đường PWM; làn cũ dọc mép W chỉ tới được vì nó lấy nguồn ở pad VBUS trái, trước TVS và không qua tụ bulk.")
    # --- UART: F.Cu, qua header UART, vào chân 2/3 của STM8 từ phía ngoài
    d.at("J3", xh, round(yr - 5.08, 4), 0, "Cạnh W; GND, UART_TX, UART_RX từ trên xuống. Chân 3 nằm đúng trên đường UART_RX chạy ngang sang MCU; hai đường UART đi hai bên header nên không bắt chéo.")
    d.r("UART_RX", "U1.2", f"x={xrx + 0.4}", "sw 0.4", f"y={round(yr - (xh - xrx), 4)}", "J3.3", f"x={round(ux - 4.75, 4)}", "se 0.2", f"y={round(uy - 1.9, 4)}", "se 0.275", "U2.3",
        why="TXD của CH340C xuống làn giữa dọc cạnh W, chéo vào tâm chân 3 (pad tròn) của header, đi tiếp sang E ngay trên R kéo NRST (khe 0.25 mm), "
            "rẽ xuống khe giữa R kéo và cột chân rồi vào chân 3 (PD6_RX) từ đầu ngoài của pad theo trục pad. Không via.")
    d.r("UART_TX", "U1.3", f"x={xtx + 0.4}", "sw 0.4", "y=19.3", f"se {round(xe - xtx, 4)}", f"y={round(yt - 0.4, 4)}", "se 0.4", f"x={round(ux - 4.3, 4)}", "se 0.2", f"y={round(uy - 2.55, 4)}", "se 0.275", "U2.2",
        why="RXD của CH340C xuống làn trong (cạnh tụ V3), chéo sang phía E của header UART giữa via GND của tụ V3 và chân 1 của header, xuống tới hàng UART, "
            "đi ngang phía trên UART_RX, rẽ xuống làn trong của khe rồi vào chân 2 (PD5_TX) từ đầu ngoài của pad. Làn ngoài ở CH340C tới chân thấp hơn ở STM8: hai đường lồng nhau, không bắt chéo, không via.")
    d.r("UART_TX", [xe, round(yr - 2.54, 4)], "J3.2", why="Nhánh 1.2 mm từ làn UART_TX vào chân 2 của header, vuông góc với làn.")
    d.r("NRST", "U2.4", f"s:{ux - 1.3},{uy - 0.8}", "via", "d:J2.3", why="NRST cũng xuống B.Cu dưới thân chip và đi thẳng tới chân xuyên lỗ của header SWIM: một via.")
    d.zone()
    d.accept("Ba via tín hiệu: một trên NRST (đầu kia của đoạn B.Cu là chân xuyên lỗ của header SWIM) và hai trên PWMR (bắt chéo PWMB và PWMG).")
    d.accept("Hai via nguồn trên nhánh +5V của MCU (nhảy dưới hai đường UART): đổi lấy thứ tự pad VBUS -> TVS -> tụ bulk -> tải cho MCU mà không phải cho nguồn MCU đi chung trunk với dòng LED. "
             "Hai cách không via đều kém hơn: lấy nguồn MCU ở cuối trunk LED (chung 45 mm với dòng PWM của LED) hoặc một làn riêng 100 mm vòng quanh board.")
    d.accept("Board cao hơn 2.5 mm so với bản trước: header UART phải nằm hẳn phía trên R kéo NRST để hai đường UART đi trên F.Cu vào chân 2/3 từ phía ngoài; đổi lại bỏ được hai via UART.")
    d.unverify("Dòng LED RGB không có trong topology: trunk +5V 0.5 mm (~1.4 A theo IPC-2221) và track tải 0.8 mm; mỗi chân S hai via 0.3 mm (~3.0 A).")
    return d


def T50():
    mx, my = 29.4, 30.0
    cx = mx - 10.9
    lx, ly = mx + 2.0, 3.8
    ux, uy = 14.85, my - 13.2
    sx, yp = mx - 21.4, my + 1.25
    sy = yp + 7.725
    d = Design("T50", 36.15, 47.9, "1732 mm2 (gợi ý 1600). Module xoay -90°, anten nhô ra cạnh E. Trên: USB-C và LDO; dải giữa phía W: RS-485; dưới: khe thẻ (W) và nút BOOT cùng trên cạnh S.")

    def X(offset):
        return sx + offset

    def Y(offset):
        return yp + offset

    # --- nguồn
    taps = usb_power(d, cx, J="J1", RA="R1", RB="R2", C="C1", net="+5V", tvs="D1", side="e")
    ldo = ldo_ams1117(d, lx, ly, U="U1", CI="C2", CO="C3", co="s")
    d.r("+5V", taps["tap"], [cx + 5.35, 6.6], [cx + 5.85, 6.1], "C2.1", "U1.3", w=0.5,
        why="+5V rời pad tụ bulk lên khối LDO (nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN), đi phía E chân vỏ connector, vát 45° rồi thẳng vào pad tụ vào theo trục pad, tiếp tới chân VIN.")
    core = esp32_core(d, mx, my, -90, U="U2", CB="C4", CD="C5", RE="R3", CE="C6")
    P = core["P"]
    d.r("+3V3", ldo["out"], [lx + 3.15, my - 15.06], P(-13.9, -3.99), "C4.1", w=0.6,
        why="+3V3 rời pad tụ ra của LDO (tab -> pad tụ ra -> tải) xuống dọc cạnh E tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3.")
    # --- RS-485
    block = rs485_block(d, ux, uy, U="U3", C="C7", J="J2", RT="R4", RU="R5", RD="R6", DA="D2", DB="D3")
    d.r("+3V3", [lx + 3.15, uy - 3.1], f"x={ux - 6.325}", "sw 0.45", block["bias"], w=0.5,
        why="Thanh +3V3 tách từ làn dọc cạnh E, chạy về W phía bắc các đường RS-485: qua điểm rẽ vào VCC (dưới thân SOIC), chéo 0.45 mm rồi 0.25 mm thẳng vào pad 1 của R bias từ phía E theo trục pad.")
    d.r("RS485_TX", "U2.10", [mx - 6.17, uy - 1.505], [mx - 6.57, uy - 1.905], "U3.4", why="IO17 lên bắc rồi sang W vào chân DI: đường trên cùng.")
    d.r("RS485_RX", "U2.11", [mx - 7.44, uy + 2.305], [mx - 7.84, uy + 1.905], "U3.1", why="IO18 lên rồi sang W vào chân RO.")
    d.r("RS485_DE", "U2.12", [mx - 8.71, uy + 3.52], [mx - 9.11, uy + 3.12], f"x={ux + 1.1}", "nw 0.3", f"y={uy - 0.335}", "ne 0.3", "U3.3",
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
    lanes = [("SD_CS", "U2.18", "J3.2", 5.2, 1.9, 1.675, -3.175), ("SD_CMD", "U2.19", "J3.3", 5.65, 2.35, 0.575, -1.905),
             ("SD_CLK", "U2.20", "J3.5", 6.1, 2.8, -1.625, -0.635), ("SD_D0", "U2.21", "J3.7", 6.55, 3.25, -3.825, 0.635)]
    for net, pin, pad, lane, level, pad_x, pin_dy in lanes:
        d.r(net, pin, [X(lane) + 0.4, my + pin_dy], [X(lane), my + pin_dy + 0.4], [X(lane), Y(level - 0.4)], [X(lane - 0.4), Y(level)], [X(pad_x + 0.4), Y(level)], [X(pad_x), Y(level - 0.4)], pad, w=0.2,
            why="Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via.")
    d.r("SD_CD", "U2.17", [X(-6.2), Y(-5.695)], [X(-6.6), Y(-5.295)], [X(-6.6), Y(-1.475)], [X(-5.875), Y(-0.75)], "J3.9", w=0.2,
        why="CD là chân ngoài cùng ở cả hai đầu: đi thẳng sang W phía trên hàng pull-up rồi xuống pad.")
    d.r("+3V3", "C7.1", [ux - 2.475, uy + 5.8], [ux - 2.875, uy + 6.2], [X(-4.3), uy + 6.2], [X(-4.7), uy + 6.6], [X(-4.7), Y(-6.5)], "via", f"s:{X(-4.075)},{Y(-4.85)}", "via", w=0.4,
        why="+3V3 của thẻ lấy từ pad tụ VCC của SP3485 (đã ở phía nam cặp A/B): rời pad tụ xuống dưới theo trục pad, rồi chui dưới đường CD bằng 1.8 mm B.Cu, lên lại bằng một via nằm trên thanh +3V3, "
            "cách pad pull-up 0.18 mm (không đè lên pad): vùng pull-up bị CD và bó SPI vây kín trên F.Cu.")
    d.r("+3V3", "R9.1", "R8.1", [X(-4.075), Y(-4.85)], "ne 0.3", f"x={X(-0.525 - 0.2)}", "se 0.2", "C8.1", w=0.4,
        why="Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> thẳng lên điểm via -> vát 45°, vòng phía trên pad GND của tụ 10u (khe 0.25 mm), vát 45° rồi 0.25 mm thẳng xuống pad 1 của tụ từ phía trên theo trục pad.")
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
    d.at("SW1", mx - 8.1, my + 14.55, 0, "Cạnh S, bên phải khe thẻ; pad 1 bên trái nằm thẳng dưới chân IO0.")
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
