# Danh sách thiết kế tham chiếu

> Cập nhật 15/12/2026: bản dựng lại theo sổ luật mới (pour nguồn theo dòng, khe = w, một bề rộng trace mồi, lưới via GND 2,4 mm) nằm ở [../refdesigns_rulebook/README.md](../refdesigns_rulebook/README.md) — 50/50 đạt. Danh mục dưới đây là bộ theo quy ước cũ.

Sinh bởi `python refdesigns/_src/catalog.py` từ `score.json` và `plan.json` của từng thiết kế.

**50 / 50 thiết kế PASS** (DRC native KiCad: 0 lỗi, 0 chưa nối). Điểm thấp nhất 86.5, cao nhất 100.0, trung bình 97.5. **50 / 50 không còn lỗi hình học chặn** khi kiểm từng net bằng `python -m refkit.geometry` (đoạn lệch góc, mẩu vụn, track đè, đầu track lệch tâm pad, via trên hoặc sát pad, track vào pad chéo hay lệch trục). Trên cả 50 board có 1262 chỗ trục track cắt mép pad chữ nhật hoặc ô-van: 1262 chỗ vuông góc và đúng trục, 0 chỗ chéo hoặc lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad. **Pad GND không đi dây**: 0 đoạn track GND trên 388 pad GND dán của 48 thiết kế có pad GND dán; mỗi pad nối qua vùng đổ đồng tới một via hoặc chân xuyên lỗ GND nhìn thẳng tới được, xa nhất 0.931 mm tính từ mép pad (766 via GND; `python -m refkit.ground`, quy ước ≤ 1.0 mm). **Khe đồng đổ bằng bề rộng track**: vùng đổ đồng cách track 0.3 mm ít nhất 0.3 mm (51 đoạn), track 0.4 mm ít nhất 0.4 mm (418 đoạn), track 0.5 mm ít nhất 0.5 mm (137 đoạn), track 0.6 mm ít nhất 0.6 mm (38 đoạn), track 0.8 mm ít nhất 0.8 mm (75 đoạn); 0 đoạn có đồng đổ đứng gần hơn bề rộng của nó, 0 via GND bị hở khỏi đồng đổ (`python -m refkit.ground <board> --pour`; luật ở `board.kicad_dru` của từng thiết kế). **Dòng nguồn có thứ tự: nguồn cấp → (TVS) → pad tụ → pad tải**: trên các net nguồn của 43 thiết kế, 95 / 95 tụ, 10 / 10 diode TVS và 3 / 3 chân nguồn IC chống ESD đứng đúng trên đường đồng từ nguồn tới tải (145 / 145 cặp linh kiện–pad phía sau không còn đường đi tắt; 0 linh kiện đứng sai; `python -m refkit.flow --topo Txx --pcb <board> --house`). **Còn chỗ thì giãn ra**: trên 1668.5 mm track nằm ngoài vùng thoát 1.5 mm quanh pad của nó, 0.0 mm (0 đoạn) đứng cách đồng khác net (pad, track, via, mép board) dưới 0.5 mm trong khi phía bên kia còn chỗ; chỗ hành lang hẹp hơn thế thì track đứng giữa hành lang, cặp vi sai tính như một dây. Trong vùng thoát (1399.5 mm track, không tính phần nằm trong pad của chính nó), 0.0 mm (0 đoạn) đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm: ở đó chỉ pad kề bên của chính linh kiện, cùng track và via của các pad đó, mới được đứng gần hơn (`python -m refkit.room <board> --topo Txx --house`). **Via khâu rải đều, hàng via chắn dọc track nguồn**: 771 via GND = 295 đứng cạnh pad GND + 233 via chắn + 243 via khâu. Trên 3703.8 mm² chỗ đặt được một via khâu, 0.0 mm² còn xa mọi chỗ nối hai lớp GND hơn 3.6 mm; dọc hai bên 3876.4 mm track nguồn và cặp vi sai, 517.0 mm đặt được một via chắn và 0.0 mm trong đó không có chỗ nối đất cùng bên trong 2.5 mm; 0 pad GND có quá 2 via, 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm. Tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), phần diện tích board xa mọi chỗ nối đất hơn 3.6 mm là 4.3-68.5 % tuỳ thiết kế, giữa 12.35 % (`python -m refkit.stitch <board> --topo Txx --house`).

- *Điểm* chấm bằng `refkit/score.py` với chính thiết kế này làm mốc giao cắt ratsnest (`baselines.json`), nên `P_CROSS` không bị trừ. Điểm cao chỉ nói thiết kế qua mọi phép kiểm hiện có, không nói nó tối ưu.
- *Via*: số via trên net tín hiệu và nguồn / số via GND. Via GND không phải via đổi lớp của một track và không có track nào nối vào: nó đứng cạnh một pad GND (hoặc giữa hai pad GND kề nhau), hoặc là via chắn dọc một track nguồn, hoặc là via khâu nối hai mặt đồng đổ. Via chắn và via khâu do trình biên dịch đặt theo luật `stitch` của `plan.json`.
- *Giao cắt*: số cặp đường ratsnest cắt nhau ở bố trí này (không tính GND). Mỗi giao cắt đã được giải bằng một kỹ thuật đi dây, không phải bằng cách bỏ qua.
- *Chấp nhận / chưa kiểm*: số mục người viết tự khai trong `plan.json` (xem `NOTES.md` của từng thiết kế).
- Cách giải từng loại bài toán: [PROBLEMS.md](PROBLEMS.md).

## Nguồn vào (8)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T01](T01_usbc_sink_5v/NOTES.md) | USB-C sink 5V: CC1/CC2 5.1k, bulk cap ([ảnh](T01_usbc_sink_5v/board.png)) | 4 / 4 | 13.0 x 12.5 | 162 (100) | 99.8 | 0 / 3 | 0 | 0 / 1 | Hai pad VBUS gặp nhau phía bắc hàng pad (0.4 mm, hai cổ 0.25 mm cạnh lỗ định vị); pad trái đi thẳng xuống pad tụ bulk |
| [T02](T02_usbc_sink_tvs/NOTES.md) | USB-C sink + TVS VBUS ([ảnh](T02_usbc_sink_tvs/board.png)) | 5 / 4 | 13.0 x 12.9 | 168 (225) | 100.0 | 0 / 4 | 0 | 0 / 1 | Pad VBUS đi xuyên pad cathode của TVS rồi vào pad tụ bulk: nguồn → TVS → tụ trên một đường thẳng, không nhánh rẽ |
| [T03](T03_usbc_sink_tvs_esd_data/NOTES.md) | USB-C sink + TVS + ESD array cho D+/D- ([ảnh](T03_usbc_sink_tvs_esd_data/board.png)) | 6 / 6 | 12.8 x 15.3 | 196 (225) | 97.7 | 2 / 6 | 4 | 2 / 2 | Hai chữ U lồng nhau cho D+/D-; IC ESD đặt xuyên dòng, D- là một đoạn thẳng từ pad tới chân IC |
| [T04](T04_jst2_schottky_input/NOTES.md) | Nguồn JST2 qua Schottky chống ngược, bulk cap ([ảnh](T04_jst2_schottky_input/board.png)) | 3 / 3 | 15.5 x 7.4 | 115 (100) | 100.0 | 0 / 3 | 0 | 0 / 1 | — |
| [T05](T05_jst2_pmos_reverse_polarity/NOTES.md) | Chống ngược cực bằng P-MOS AO3401 ([ảnh](T05_jst2_pmos_reverse_polarity/board.png)) | 4 / 4 | 13.0 x 7.8 | 101 (100) | 100.0 | 0 / 5 | 0 | 0 / 1 | — |
| [T06](T06_usbc_jst_diode_oring/NOTES.md) | OR nguồn USB-C và JST2 bằng 2 Schottky ([ảnh](T06_usbc_jst_diode_oring/board.png)) | 8 / 6 | 13.5 x 22.9 | 309 (225) | 100.0 | 0 / 7 | 0 | 0 / 2 | Hai Schottky OR xếp song song, cathode cùng phía; VBUS rời pad tụ bulk rồi mới tới anode D1, nút OR nằm ngay trên pad tụ ra |
| [T07](T07_ferrite_pi_filter/NOTES.md) | Lọc pi C-FB-C từ +5V sang +5V_F, có header vào/ra ([ảnh](T07_ferrite_pi_filter/board.png)) | 5 / 3 | 15.8 x 7.0 | 111 (225) | 100.0 | 0 / 5 | 0 | 0 / 1 | Một hàng thẳng: vào, C, FB, C, ra |
| [T08](T08_header_3v3_in_decouple/NOTES.md) | Header 3V3 vào, bulk + decoupling gần đầu vào ([ảnh](T08_header_3v3_in_decouple/board.png)) | 3 / 2 | 8.8 x 7.0 | 62 (100) | 100.0 | 0 / 3 | 0 | 0 / 1 | — |

## Ổn áp (7)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T09](T09_ldo_ams1117/NOTES.md) | AMS1117 5V->3V3 với tụ vào/ra ([ảnh](T09_ldo_ams1117/board.png)) | 4 / 3 | 17.55 x 9.4 | 165 (100) | 100.0 | 0 / 7 | 0 | 0 / 2 | Một hàng W→E: header, tụ vào, LDO, tụ ra đứng phía tab (chân VOUT → tab → pad tụ ra) |
| [T10](T10_ldo_ap2112k/NOTES.md) | AP2112K 5V->3V3, EN nối VIN ([ảnh](T10_ldo_ap2112k/board.png)) | 4 / 3 | 12.5 x 7.2 | 90 (100) | 100.0 | 0 / 5 | 0 | 0 / 1 | Dòng chảy một chiều W -> E: header, tụ vào, LDO, tụ ra |
| [T11](T11_ldo_ap2112k_en_rc/NOTES.md) | AP2112K có trễ EN bằng RC ([ảnh](T11_ldo_ap2112k_en_rc/board.png)) | 6 / 4 | 12.5 x 7.5 | 94 (225) | 100.0 | 0 / 6 | 0 | 0 / 1 | T10 cộng hàng RC của EN phía dưới |
| [T12](T12_ldo_ams1117_power_led/NOTES.md) | AMS1117 + LED báo nguồn ([ảnh](T12_ldo_ams1117_power_led/board.png)) | 6 / 4 | 24.2 x 9.4 | 228 (225) | 100.0 | 0 / 11 | 0 | 0 / 1 | Một hàng W→E theo chiều dòng: header, tụ vào, LDO, tab → pad tụ ra → R → LED |
| [T13](T13_usbc_tvs_ams1117/NOTES.md) | USB-C + TVS -> AMS1117 3V3 ([ảnh](T13_usbc_tvs_ams1117/board.png)) | 8 / 5 | 15.6 x 20.2 | 315 (225) | 100.0 | 0 / 11 | 0 | 0 / 3 | Một trunk +5V thẳng dọc cạnh W: pad VBUS → TVS → tụ bulk → pad tụ vào → chân VIN; tụ ra đứng phía tab |
| [T14](T14_usbc_ap2112k/NOTES.md) | USB-C -> AP2112K 3V3 ([ảnh](T14_usbc_ap2112k/board.png)) | 7 / 5 | 13.0 x 16.2 | 211 (225) | 99.8 | 0 / 7 | 0 | 0 / 2 | Khối USB-C ở trên, khối LDO xếp ngang ngay dưới; +5V rời pad tụ bulk rồi mới sang pad tụ vào và chân VIN |
| [T15](T15_dual_ldo_rails/NOTES.md) | Hai rail 3V3 và 3V3_AUX tách decoupling ([ảnh](T15_dual_ldo_rails/board.png)) | 11 / 6 | 15.6 x 23.9 | 373 (400) | 100.0 | 0 / 15 | 0 | 0 / 3 | Một trunk +5V dọc cạnh W: TVS → tụ bulk → xuyên pad tụ vào của AMS1117 → xuống AP2112K; mỗi LDO có tụ vào riêng nằm trên đường của nó |

## Bảo vệ (2)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T16](T16_uart_header_series_r/NOTES.md) | Header UART + điện trở nối tiếp bảo vệ TX/RX ([ảnh](T16_uart_header_series_r/board.png)) | 4 / 5 | 13.4 x 9.3 | 125 (100) | 100.0 | 0 / 2 | 0 | 0 / 0 | — |
| [T17](T17_header_signal_tvs/NOTES.md) | TVS trên 2 đường tín hiệu ngoài + R nối tiếp ([ảnh](T17_header_signal_tvs/board.png)) | 6 / 5 | 15.4 x 9.3 | 143 (225) | 100.0 | 0 / 4 | 0 | 0 / 0 | — |

## Lõi MCU (6)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T18](T18_stm8_min/NOTES.md) | STM8S003 tối thiểu: VCAP, VDD, NRST, SWIM ([ảnh](T18_stm8_min/board.png)) | 6 / 5 | 20.5 x 11.6 | 238 (225) | 100.0 | 0 / 10 | 1 | 1 / 1 | NRST đi giữa hai hàng chân của chính TSSOP ra phía bắc; nguồn vòng phía nam |
| [T19](T19_stm8_led/NOTES.md) | STM8 tối thiểu + 1 LED ([ảnh](T19_stm8_led/board.png)) | 8 / 7 | 20.5 x 11.6 | 238 (225) | 100.0 | 0 / 11 | 1 | 1 / 0 | — |
| [T20](T20_stm8_button/NOTES.md) | STM8 + nút nhấn có pull-up và RC chống dội ([ảnh](T20_stm8_button/board.png)) | 10 / 7 | 21.9 x 19.35 | 424 (400) | 98.7 | 0 / 19 | 1 | 2 / 0 | R nối tiếp đứng thẳng trên cột của nút; +5V của header SWIM đi vòng quanh nút theo mép S và E thay vì cắt ngang cột đó |
| [T21](T21_esp32s3_min/NOTES.md) | ESP32-S3 module tối thiểu: decoupling, EN RC, BOOT ([ảnh](T21_esp32s3_min/board.png)) | 7 / 4 | 27.4 x 26.6 | 729 (225) | 95.5 | 0 / 19 | 0 | 2 / 1 | Anten nhô khỏi mép board; cột 100n/tụ EN sát chân, cột 10u/R kéo ở ngoài |
| [T22](T22_esp32s3_native_usb/NOTES.md) | ESP32-S3 USB native: USB-C + ESD + AMS1117 ([ảnh](T22_esp32s3_native_usb/board.png)) | 15 / 9 | 22.93 x 40.9 | 938 (900) | 93.8 | 2 / 24 | 4 | 5 / 4 | Module xoay -90° để anten xa USB; D- thẳng một đường từ pad USB qua IC ESD xuống chân IO19 |
| [T23](T23_esp32s3_uart_header/NOTES.md) | ESP32-S3 + header UART0 lập trình ([ảnh](T23_esp32s3_uart_header/board.png)) | 7 / 6 | 28.2 x 26.6 | 750 (225) | 91.8 | 2 / 18 | 0 | 4 / 1 | Mỗi net UART một via, đầu kia của đoạn B.Cu là chân xuyên lỗ của header |

## USB-UART (5)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T24](T24_ch340c_usb_uart/NOTES.md) | USB-C -> CH340C -> header TX/RX ([ảnh](T24_ch340c_usb_uart/board.png)) | 8 / 9 | 14.35 x 28.75 | 413 (225) | 99.0 | 0 / 10 | 5 | 1 / 2 | Cặp USB đi cặp (khe 0.25 mm) từ hai pad kề nhau của connector xuống ĐÚNG GIỮA kênh dưới thân SOIC-16 (1.1 mm tới đầu pad mỗi bên), lần lượt rẽ vào đầu trong của pad chân 5 và 6; cột nguồn dưới pad VBUS phải: tụ bulk → tụ 100n đứng ngoài đầu chân 16 → chân 16; hai làn UART cạnh W cách nhau và cách mép board 0.5 mm |
| [T25](T25_ch340c_esd/NOTES.md) | CH340C + ESD array + TVS ([ảnh](T25_ch340c_esd/board.png)) | 10 / 9 | 15.0 x 30.5 | 458 (400) | 96.8 | 2 / 19 | 5 | 3 / 1 | CH340C xoay 180° để nhận cặp USB đúng thứ tự; sau IC ESD hai đường chụm lại, đi cặp rồi toả đối xứng vào chân 5 và 6; +5V rời pad tụ bulk, vòng cạnh E và cạnh S tới tụ 100n (không via), cách pad connector UART và mép board 0.5 mm |
| [T26](T26_ch340c_stm8/NOTES.md) | CH340C nối chéo UART với STM8, 1k chống tranh chấp với header ngoài ([ảnh](T26_ch340c_stm8/board.png)) | 15 / 14 | 18.75 x 34.6 | 649 (900) | 97.9 | 1 / 27 | 5 | 2 / 1 | UART vào chân 2/3 của STM8 từ phía ngoài: làn ngoài ở CH340C tới chân thấp hơn, hai đường lồng nhau, không bắt chéo, không via; +5V sau tụ bulk đi cạnh E, xuyên chân 1 của header SWIM, vòng phía nam chip tới tụ VDD (không via) |
| [T27](T27_ch340c_esp32_autoprog/NOTES.md) | CH340C + 2 NPN DTR/RTS tự nạp ESP32-S3 ([ảnh](T27_ch340c_esp32_autoprog/board.png)) | 20 / 15 | 25.0 x 46.3 | 1158 (900) | 88.1 | 6 / 28 | 13 | 8 / 3 | Hai chỗ bắt chéo bắt buộc (TXD/RXD và mạch tự nạp DTR/RTS): mỗi chỗ một jumper B.Cu 3 mm ngay cạnh chip, không dùng thân điện trở làm cầu; ba làn UART0/IO0 dọc cạnh W cách nhau 0.5 mm, IO0 đi giữa hàng chân của chip và của module |
| [T28](T28_ch340c_3v3_supply/NOTES.md) | CH340C chạy 3V3 (V3 nối VCC) sau LDO ([ảnh](T28_ch340c_3v3_supply/board.png)) | 10 / 9 | 19.3 x 28.6 | 552 (400) | 99.2 | 0 / 22 | 0 | 0 / 1 | V3 nối VCC bằng track dưới thân SOIC, gặp pad tụ 100n trước chân 16; cặp USB đi cặp dưới thân chip, gập 45° rồi toả đối xứng vào chân 5 và 6; pad VBUS → tụ bulk → tụ vào → chân VIN trên một cột |

## Mạch lái (9)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T29](T29_nmos_lowside_1ch/NOTES.md) | 1 kênh AO3400 low-side: R gate nối tiếp + pulldown, tải JST2 ([ảnh](T29_nmos_lowside_1ch/board.png)) | 5 / 5 | 16.3 x 9.6 | 156 (225) | 100.0 | 0 / 6 | 0 | 0 / 1 | Tín hiệu đi W -> E: header, R nối tiếp, gate; tải ra cạnh E |
| [T30](T30_stm8_nmos_2ch/NOTES.md) | STM8 + 2 kênh MOSFET ([ảnh](T30_stm8_nmos_2ch/board.png)) | 13 / 11 | 20.5 x 23.6 | 484 (400) | 98.2 | 1 / 22 | 7 | 1 / 1 | PWM đi giữa hai hàng chân của chính TSSOP xuống kênh MOSFET |
| [T31](T31_stm8_nmos_rgb3/NOTES.md) | STM8 + 3 kênh RGB (topology singleRgbCtrl rút gọn) ([ảnh](T31_stm8_nmos_rgb3/board.png)) | 16 / 14 | 19.0 x 27.45 | 522 (900) | 98.0 | 1 / 24 | 5 | 3 / 1 | Chip xoay -90° để thứ tự ba chân PWM (PA3, PD3, PD4) khớp thứ tự ba kênh: không đường PWM nào bắt chéo, không via PWM |
| [T32](T32_stm8_nmos_4ch/NOTES.md) | STM8 + 4 kênh MOSFET lặp ([ảnh](T32_stm8_nmos_4ch/board.png)) | 19 / 17 | 25.1 x 25.2 | 632 (900) | 94.5 | 3 / 29 | 10 | 2 / 1 | Bốn kênh lặp lại cách nhau 3.6 mm; không hướng xoay nào của chip khớp cả bốn kênh nên PWM3 nhảy 8.7 mm qua B.Cu |
| [T33](T33_stm8_nmos_2ch_flyback/NOTES.md) | 2 kênh tải cảm (motor/solenoid) có diode dập ([ảnh](T33_stm8_nmos_2ch_flyback/board.png)) | 15 / 11 | 20.5 x 30.8 | 631 (900) | 98.2 | 1 / 28 | 7 | 2 / 1 | D1 và D2 nằm ngang cùng một hàng, anode thẳng dưới chân D của Q1 và Q2: hai đường tải đi xuyên pad anode; +5V của D2 vòng phía nam hàng chân connector |
| [T34](T34_npn_buzzer/NOTES.md) | NPN MMBT3904 lái buzzer + diode dập ([ảnh](T34_npn_buzzer/board.png)) | 5 / 5 | 23.9 x 12.75 | 305 (225) | 100.0 | 0 / 8 | 1 | 0 / 0 | — |
| [T35](T35_stm8_led_x4/NOTES.md) | STM8 + 4 LED báo trạng thái lặp lại ([ảnh](T35_stm8_led_x4/board.png)) | 14 / 13 | 27.75 x 11.95 | 332 (400) | 98.3 | 0 / 11 | 4 | 1 / 0 | Bốn hàng R+LED nằm trong túi giữa SWIM (bắc), NRST (nam, đông) và chip (tây): hàng trên cùng cách đường SWIM 0.5 mm, đoạn NRST phía nam cách hàng dưới cùng và cách mép board 0.5 mm; bốn đường LED lồng nhau, chéo 45° cách nhau 0.5 mm; làn NRST đi lên giữa hai via GND của LED và hàng chân header SWIM; bốn cathode dùng chung hai via |
| [T36](T36_pmos_highside_switch/NOTES.md) | Công tắc high-side AO3401 lái bằng NPN ([ảnh](T36_pmos_highside_switch/board.png)) | 6 / 6 | 21.9 x 9.6 | 210 (225) | 100.0 | 0 / 7 | 0 | 0 / 0 | Chuỗi thẳng W→E theo chiều dòng: header, R base, NPN, R kéo gate, P-MOS, connector tải; chân D quay về tải |
| [T37](T37_stm8_rgb_full/NOTES.md) | Tham chiếu singleRgbCtrl: USB-C+TVS, CH340C, STM8, 3 MOSFET, J2 RGB, SWIM, UART ([ảnh](T37_stm8_rgb_full/board.png)) | 24 / 21 | 24.35 x 47.7 | 1162 (900) | 92.5 | 5 / 61 | 15 | 5 / 2 | UART đi F.Cu vào chân 2/3 từ phía ngoài: hai làn cách nhau 0.5 mm ở phía W header UART, mỗi đường đi xuyên chân của nó; sau tụ bulk trunk +5V chia ba chữ T (CH340C, MCU, LED): dòng LED đi cạnh E, nhánh MCU nhảy 5.2 mm qua B.Cu dưới hai đường UART; R kéo NRST đứng phía W cột tụ để hai đường UART và NRST xoè so le vào chân 2/3/4; PWMR nhảy B.Cu |

## Giao tiếp (8)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T38](T38_rs485_sp3485/NOTES.md) | SP3485 + termination 120R + bias 680R ([ảnh](T38_rs485_sp3485/board.png)) | 7 / 7 | 22.75 x 13.9 | 316 (225) | 98.8 | 0 / 17 | 4 | 3 / 1 | DE đi giữa hai hàng chân của chính SOIC-8; A/B đối xứng |
| [T39](T39_rs485_tvs/NOTES.md) | SP3485 + TVS trên A/B ([ảnh](T39_rs485_tvs/board.png)) | 9 / 7 | 23.75 x 13.9 | 330 (400) | 98.8 | 0 / 19 | 4 | 2 / 0 | TVS đứng ngay sau connector, trước mọi linh kiện khác |
| [T40](T40_esp32_rs485/NOTES.md) | ESP32-S3 + SP3485 điều khiển DE/RE ([ảnh](T40_esp32_rs485/board.png)) | 15 / 9 | 39.95 x 26.6 | 1063 (900) | 96.4 | 0 / 36 | 3 | 4 / 2 | Khối RS-485 đặt ngang hàng các chân IO17/IO18/IO8 |
| [T41](T41_i2c_header_pullups/NOTES.md) | Header I2C 4 chân + pull-up 4.7k + decoupling ([ảnh](T41_i2c_header_pullups/board.png)) | 5 / 4 | 14.0 x 12.5 | 175 (225) | 98.6 | 1 / 6 | 2 | 1 / 0 | Pull-up SDA treo dưới trunk +3V3, pull-up SCL treo phía dưới đường SCL: hành lang 2.54 mm giữa SDA và SCL để trống; +3V3 của pull-up SCL đi 10.6 mm trên B.Cu từ một via cạnh pad tới chân xuyên lỗ của JST |
| [T42](T42_esp32_i2c_two_ports/NOTES.md) | ESP32-S3 + 2 cổng I2C song song (lặp) ([ảnh](T42_esp32_i2c_two_ports/board.png)) | 11 / 6 | 33.4 x 26.6 | 888 (400) | 95.5 | 0 / 21 | 5 | 3 / 1 | +3V3 sang cạnh E bằng B.Cu giữa hai chân xuyên lỗ: không via |
| [T43](T43_microsd_spi/NOTES.md) | microSD SPI + pull-up + decoupling, header MCU ([ảnh](T43_microsd_spi/board.png)) | 9 / 8 | 17.25 x 28.6 | 493 (400) | 86.5 | 1 / 13 | 6 | 4 / 1 | Mỗi đường một làn riêng giữa các linh kiện: CLK vòng ngoài pad GND của hai tụ (0.5 mm mỗi bên), D0 đi B.Cu từ chân xuyên lỗ của header |
| [T44](T44_esp32_microsd/NOTES.md) | ESP32-S3 + microSD SPI ([ảnh](T44_esp32_microsd/board.png)) | 15 / 11 | 27.4 x 43.45 | 1190 (900) | 89.9 | 1 / 34 | 16 | 4 / 2 | Bó SPI ngược thứ tự: vòng qua đầu hàng pad, vào pad từ phía nam dưới khe thẻ; bốn track cách nhau 0.5 mm |
| [T45](T45_spi_header_series_r/NOTES.md) | Header SPI 6 chân, 33R nối tiếp SCK/MOSI gần nguồn phát ([ảnh](T45_spi_header_series_r/board.png)) | 4 / 8 | 10.4 x 16.9 | 176 (100) | 100.0 | 0 / 3 | 0 | 0 / 0 | — |

## Ngõ vào (4)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T46](T46_stm8_buttons_x4/NOTES.md) | STM8 + 4 nút nhấn RC lặp lại ([ảnh](T46_stm8_buttons_x4/board.png)) | 22 / 13 | 41.15 x 21.35 | 879 (900) | 89.9 | 0 / 31 | 4 | 3 / 0 | +5V là một thanh cái dọc mép W-S-E, cách pad nút và mép board 0.5 mm; bước nút 9.6 mm để ba ngón đi thẳng lên đúng giữa khe của hai nút kề nhau (0.6 mm mỗi bên) tới pull-up nằm ngay trên pad nút |
| [T47](T47_opto_input_pc817/NOTES.md) | Ngõ vào cách ly PC817 -> pull-up về MCU ([ảnh](T47_opto_input_pc817/board.png)) | 5 / 6 | 24.2 x 9.2 | 223 (225) | 100.0 | 0 / 2 | 0 | 0 / 1 | Phía vào ở W, phía MCU ở E, opto ở giữa làm hàng rào |
| [T48](T48_stm8_ntc_adc/NOTES.md) | STM8 đọc NTC qua cầu phân áp + tụ lọc ADC ([ảnh](T48_stm8_ntc_adc/board.png)) | 9 / 6 | 22.9 x 11.7 | 268 (400) | 99.7 | 0 / 9 | 3 | 0 / 0 | — |
| [T49](T49_vin_divider_adc/NOTES.md) | Cầu chia đo điện áp nguồn vào ADC ESP32 + tụ lọc ([ảnh](T49_vin_divider_adc/board.png)) | 10 / 5 | 20.4 x 33.65 | 686 (400) | 92.9 | 1 / 19 | 1 | 4 / 2 | Phía bắc hàng chân chia ba cột (3V3, EN, cầu chia ADC); VIN lấy từ chân xuyên lỗ của connector qua một via |

## Hệ thống (1)

| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |
|---|---|---|---|---|---|---|---|---|---|
| [T50](T50_esp32_rs485_sd_logger/NOTES.md) | Mini logger: USB-C nguồn, AMS1117, ESP32-S3, RS485, microSD, LED, nút ([ảnh](T50_esp32_rs485_sd_logger/board.png)) | 32 / 21 | 36.15 x 48.4 | 1750 (1600) | 92.7 | 2 / 54 | 20 | 6 / 5 | Ghép các khối đã kiểm: USB+LDO, RS-485, microSD, lõi ESP32 |

## Cặp vi sai

Công cụ Route Differential Pair của KiCad (menu Route, phím 6) chỉ chạy tương tác bằng chuột; `kicad-cli`, pcbnew Python và IPC API không gọi được nó. Ở đây cặp được viết bằng một đường tâm trong `plan.json` (`refkit/route_lang.py`, `expand_pair`): hai track song song, khe không đổi, gập cùng lúc. Kết quả được đo lại bằng đúng phép đo cặp vi sai của DRC KiCad (`python -m refkit.diffpair`), và với các cặp KiCad nhận ra theo tên net thì bằng chính `kicad-cli pcb drc` với luật dò `diff_pair_gap` / `diff_pair_uncoupled` / `skew` (`pairs.json` của từng thiết kế).

- *Đi cặp*: tổng chiều dài hai net chạy song song với khe đồng–đồng ≤ 0.3 mm, so với net dài hơn. Ngưỡng 0.3 mm lấy từ 9 cặp USB trên 6 board ngoài (khe chính 0.20–0.30 mm; đi cặp 7–87 % chiều dài, trung vị 56 %): `evidence/external/pairs.json`.
- *DRC KiCad*: chiều dài không ghép cặp và skew do KiCad 10.0.4 in ra trên chính file board; `refkit.reference check` kiểm rằng phép đo Python cho cùng con số.
- KiCad chỉ coi hai net là cặp vi sai khi tên có hậu tố `+`/`-` hoặc `P`/`N`. `RS485_A`/`RS485_B` (tên do dataset đặt) không được nhận, nên công cụ cặp vi sai và các ràng buộc `diff_pair_*` của KiCad không áp dụng cho bốn thiết kế RS-485.

| ID | Cặp | Dài (mm) | Lệch (mm) | Đi cặp | Khe (mm) | DRC KiCad: không ghép cặp / skew (mm) | Cách đi |
|---|---|---|---|---|---|---|---|
| [T03](T03_usbc_sink_tvs_esd_data/NOTES.md) | USB_DP / USB_DN | 7.98 / 8.8 | 0.82 | 1.0 mm = 11.4 % | 0.25 | 7.7932 / -0.8193 | Topology không có nơi nhận D+/D-: cặp kết thúc ở IC ESD, hai kênh của IC cách nhau 1.9 mm. Phần đi cặp là 1 mm ở hai pad kề nhau của connector |
| [T22](T22_esp32s3_native_usb/NOTES.md) | USB_DP / USB_DN | 11.15 / 11.71 | 0.56 | 1.0 mm = 8.6 % | 0.25 | 10.7057 / -0.5584 | Sau IC ESD chỉ còn 2.2 mm tới chân IO19/IO20 (bước chân module 1.27 mm): không có đoạn nào để chụm lại |
| [T24](T24_ch340c_usb_uart/NOTES.md) | USB_DP / USB_DN | 15.84 / 16.45 | 0.6 | 10.34 mm = 62.9 % | 0.25 | 6.1071 / -0.6022 | Đi cặp một đoạn thẳng 10.3 mm từ hai pad kề nhau B6/A7 xuống đúng giữa kênh dưới thân chip; D+ rẽ vào chân 5, D- đi tiếp 1.27 mm rồi rẽ vào chân 6 |
| [T25](T25_ch340c_esd/NOTES.md) | USB_DP / USB_DN | 15.97 / 15.96 | 0.01 | 4.59 mm = 28.8 % | 0.25 | 11.3743 / -0.0092 | IC ESD tách hai đường ra 1.9 mm; sau đó chúng chụm lại, đi cặp 3.6 mm, toả đối xứng vào chân 5/6 |
| [T26](T26_ch340c_stm8/NOTES.md) | USB_DP / USB_DN | 15.84 / 16.45 | 0.6 | 10.34 mm = 62.9 % | 0.25 | 6.1071 / -0.6022 | Cùng khối USB + CH340C với T24 |
| [T27](T27_ch340c_esp32_autoprog/NOTES.md) | USB_DP / USB_DN | 17.14 / 17.75 | 0.6 | 11.64 mm = 65.6 % | 0.25 | 6.1071 / -0.6022 | Cùng khối USB + CH340C với T24 |
| [T28](T28_ch340c_3v3_supply/NOTES.md) | USB_DP / USB_DN | 14.08 / 14.42 | 0.34 | 9.13 mm = 63.3 % | 0.25 | 5.2894 / -0.3394 | Đi cặp ngay từ hai pad kề nhau A6/B7: chéo 0.6 mm vào giữa hai điện trở CC (cách mỗi pad từ 0.5 mm), xuống dưới thân chip, gập 45° rồi toả đối xứng vào chân 5/6 |
| [T37](T37_stm8_rgb_full/NOTES.md) | USB_DP / USB_DN | 15.84 / 16.45 | 0.6 | 10.34 mm = 62.9 % | 0.25 | 6.1071 / -0.6022 | Cùng khối USB + CH340C với T24 |
| [T38](T38_rs485_sp3485/NOTES.md) | RS485_A / RS485_B | 9.13 / 9.13 | 0.0 | 0 | — | KiCad không nhận tên cặp | A và B là ảnh gương của nhau: song song, khe 1.7 mm, hai bên điện trở đầu cuối 120 Ω; chụm về khe 0.97 mm ở chân 6/7 của SP3485 |
| [T39](T39_rs485_tvs/NOTES.md) | RS485_A / RS485_B | 10.13 / 10.13 | 0.0 | 0 | — | KiCad không nhận tên cặp | Như T38, thêm hai TVS ngay sau connector |
| [T40](T40_esp32_rs485/NOTES.md) | RS485_A / RS485_B | 10.13 / 10.13 | 0.0 | 0 | — | KiCad không nhận tên cặp | Như T39 |
| [T50](T50_esp32_rs485_sd_logger/NOTES.md) | RS485_A / RS485_B | 10.13 / 10.13 | 0.0 | 0 | — | KiCad không nhận tên cặp | Như T39 |
