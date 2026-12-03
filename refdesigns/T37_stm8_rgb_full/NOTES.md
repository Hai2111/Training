# T37 stm8_rgb_full — thiết kế tham chiếu

> Tham chiếu singleRgbCtrl: USB-C+TVS, CH340C, STM8, 3 MOSFET, J2 RGB, SWIM, UART

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 94.1 · bố trí 100.0 · đi dây 89.3 |
| Board | 22.6 x 44.8 mm = 1012.5 mm² (dataset gợi ý 900 mm²; tổng courtyard 452.4 mm²) |
| Track / via | 105 đoạn, 267.0 mm / 18 via ({'gnd': 15, 'signal': 2, 'sensitive': 1}) |
| Giao cắt ratsnest / HPWL | 19 / 258.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: acute_branch 1 |
| Nối đất (`refkit/ground.py`) | 20 pad GND dán, 20 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 15 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.275 mm, xa nhất 0.5 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Track vào pad | 69 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 3 cảnh báo {'warning:track_dangling': 1, 'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `3afc925a08c2c2b1…`, chạy 2026-12-02T11:09:25Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1012 mm2 (gợi ý 900). Xếp dọc: USB-C + CH340C, lõi STM8, ba kênh MOSFET, connector RGB ở cạnh S; header UART ở cạnh W, header SWIM ở cạnh E.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.3, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 5.55, 10.45 | -90° | CC2: thẳng dưới pad B5, khe 0.8 mm. |
| R1 | R_0603 5.1k | 8.25, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho linh kiện của nhánh VBUS phải); khe 0.8 mm. |
| C1 | C_0805 10u | 3.1, 10.4 | 180° | Tụ bulk nằm ngang dưới pad VBUS trái: pad 1 lệch 0.8 mm về W (courtyard không chạm điện trở CC2), mép trên pad cách pad connector 1.26 mm, vừa đủ cho đoạn chéo của VBUS; pad GND quay ra mép W. |
| U1 | CH340C CH340C | 7.55, 17.7 | 0° | CH340C ngay dưới connector: cặp D+/D- đi thẳng xuống, chui dưới thân SOIC và rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 2.95, 17.84 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| C3 | C_0603 100n | 10.8, 11.6 | 0° | Tụ 100n của VCC: tâm pad 1 nằm thẳng trên tâm pad chân 16, +5V đi xuyên qua pad tụ rồi thẳng xuống chân. |
| D1 | TVS_0402 TVS 5V | 11.1, 9.9 | -90° | TVS: cathode cách pad VBUS phải 1.0 mm, anode quay xuống. |
| U2 | STM8S003F3 STM8S003F3P6 | 11.4, 27.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C4 | C_0603 1u | 6.1, 28.55 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C5 | C_0603 100n | 6.1, 31.55 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R3 | R_0603 10k | 5.25, 25.7 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.33 mm). |
| J2 | HDR_4 SWIM | 20.6, 23.535 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| Q3 | AO3400A AO3400A | 9.95, 37.2 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R8 | R_0603 100 | 10.9, 33.7 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R9 | R_0603 10k | 8.85, 33.7 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên. Cách R nối tiếp 2.05 mm để một track 0.25 mm chui giữa hai điện trở còn đủ 0.2 mm thẳng trước mép pad. |
| Q2 | AO3400A AO3400A | 13.55, 37.2 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R6 | R_0603 100 | 14.5, 33.7 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R7 | R_0603 10k | 12.45, 33.7 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên. Cách R nối tiếp 2.05 mm để một track 0.25 mm chui giữa hai điện trở còn đủ 0.2 mm thẳng trước mép pad. |
| Q1 | AO3400A AO3400A | 17.15, 37.2 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R4 | R_0603 100 | 18.1, 33.7 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R5 | R_0603 10k | 16.05, 33.7 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên. Cách R nối tiếp 2.05 mm để một track 0.25 mm chui giữa hai điện trở còn đủ 0.2 mm thẳng trước mép pad. |
| J4 | JST_PH_4 RGB | 17.55, 42.5 | 180° | Cạnh S, xoay 180°: chân 4-3-2 (B, G, R) từ W sang E trùng thứ tự ba kênh, chân 1 (+5V) ở đầu E, phía trunk nguồn. |
| J3 | HDR_3 UART_DEBUG | 1.9, 22.885 | 0° | Cạnh W; GND, UART_TX, UART_RX từ trên xuống. Hai đường UART đi hai bên header nên không bắt chéo. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 1.01 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 1.26 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.67 mm | 1.5 / 3.0 mm | 2.12 mm |
| C3 | decoupling | U1.16 | 0.88 mm | 1.5 / 3.0 mm | 1.65 mm |
| C4 | decoupling | U2.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C5 | decoupling | U2.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R3 | other | U2.4 | 1.37 mm | 3.0 / 6.0 mm |  |
| R4 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R5 | gate | Q1.1 | 1.41 mm | 1.5 / 3.0 mm |  |
| R6 | gate | Q2.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R7 | gate | Q2.1 | 1.41 mm | 1.5 / 3.0 mm |  |
| R8 | gate | Q3.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R9 | gate | Q3.1 | 1.41 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.25 | `J1.A9 → y=6.83 → ne 0.93 → x=8.82 → se 0.93 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.25 mm (IPC-2221: ~0.9 A cho 10 °C) để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà vẫn cách lỗ định vị 0.28 mm. |
| +5V | F.Cu | 0.4 | `J1.A9 → z:C1.1` | Pad VBUS trái xuống tụ bulk: thẳng ra khỏi pad, một đoạn chéo 0.8 mm giữa khe 1.26 mm, rồi thẳng vào pad tụ từ phía trên theo trục pad. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=7.35 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `[7.05, 8.8] → x=7.85 → ne 0.2 → J1.B7` | Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.B6 và J1.A7; đường tâm: y=18.035; rồi USB_DP: sw 0.3 → U1.5 | USB_DN: y=19.305 → sw 0.3 → U1.6` | Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. Hàng chân nằm dọc ngay bên cạnh cặp nên D+ (track phía W) rẽ vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6. |
| CC2 | F.Cu | 0.25 | `J1.B5 → R2.1` | Thẳng. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → sw 0.3 → R1.1` | Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm), 0.18 mm thẳng vào pad theo trục pad. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | via, không track | — | `U1.1 → x=3.5` | Chân GND của CH340C. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R2.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R1.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| +5V | F.Cu | 0.5 | `J1.A4 → z:C3.1 → U1.16` | Pad VBUS phải xuống pad tụ 100n: thẳng ra khỏi pad, một đoạn chéo 0.275 mm giữa khe 2.7 mm, thẳng vào pad tụ theo trục pad; rồi thẳng xuống tâm pad chân VCC (vào cạnh dài của pad, đúng trục). |
| GND | via, không track | — | `C3.2 → x=12.575` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `D1.2 → e 0.9` | Anode TVS xuống mặt GND. |
| +5V | F.Cu | 0.4 | `U2.9 → z:C5.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `R3.1 → y=30.375 → se 0.4 → C5.1` | Nhánh nối pad 1 của R kéo NRST với pad tụ VDD, đi ngoài hai tụ, vát 45° rồi vào pad tụ từ phía W theo trục pad. |
| VCAP | F.Cu | 0.25 | `U2.8 → C4.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U2.7 → [7.2, 28.5]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu. |
| GND | via, không track | — | `C5.2 → x=5.0` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U2.4 → z:R3.2` | Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad. |
| +5V | F.Cu | 0.4 | `R3.1 → y=23.3 → ne 0.3 → x=18.765 → se 0.535 → J2.1` | Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. Cuối tuyến chéo xuống hàng chân rồi 0.45 mm thẳng vào chân vuông của header theo trục pad. |
| SWIM | F.Cu | 0.25 | `U2.18 → J2.2` | Thẳng. |
| GATEB | F.Cu | 0.25 | `R8.2 → Q3.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATEB | F.Cu | 0.25 | `R8.2 → R9.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R9.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q3.2 → s 1.5375` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATEG | F.Cu | 0.25 | `R6.2 → Q2.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATEG | F.Cu | 0.25 | `R6.2 → R7.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R7.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q2.2 → s 1.5375` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATER | F.Cu | 0.25 | `R4.2 → Q1.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATER | F.Cu | 0.25 | `R4.2 → R5.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R5.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q1.2 → s 1.5375` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| PWMB | F.Cu | 0.25 | `U2.1 → x=10.6 → se 0.3 → R8.1` | PD4 (chân 1) vào đầu trong của pad, chui dưới thân chip xuống thẳng R nối tiếp của kênh B. Làn dọc này cách cột pad 1.5 mm: vừa chỗ cho hai via UART so le, mỗi via cách pad của nó 0.18 mm trở lên. |
| PWMG | F.Cu | 0.25 | `U2.20 → x=12.700000000000001 → sw 0.3 → y=30.2 → se 2.1 → R6.1` | PD3 (chân 20) cũng chui dưới thân chip, ra ở đầu dưới, chéo 2.1 mm sang cột R nối tiếp của kênh G rồi 0.18 mm thẳng xuống pad theo trục pad. |
| PWMR | F.Cu | 0.25 | `U2.10 → x=9.5 → se 0.3 → y=33.400000000000006 → se 0.3 → x=16.6 → ne 0.825 → R4.1` | PA3 (chân 10) ra ở phía W nhưng kênh R ở phía E: chạy ngang, chui dưới thân các điện trở của hai kênh kia (như T31), chéo lên giữa hai điện trở của kênh R rồi 0.2 mm thẳng vào pad theo trục pad. |
| LED_B | F.Cu | 0.6 | `Q3.3 → y=39.300000000000004 → w=0.8 → se 1.6 → J4.4` | Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm, một đoạn chéo 1.6 mm về hoành độ chân connector rồi thẳng xuống chân. |
| LED_G | F.Cu | 0.6 | `Q2.3 → y=39.300000000000004 → w=0.8 → J4.3` | Chân connector nằm ngay dưới chân D: một đường thẳng, cổ 0.6 mm tới khi cách mép pad 0.43 mm. |
| LED_R | F.Cu | 0.6 | `Q1.3 → y=39.300000000000004 → w=0.8 → sw 1.6 → J4.2` | Như kênh B, đối xứng. |
| +5V | F.Cu | 0.5 | `[9.75, 9.0] → d:D1.1 → [21.55, 9.415] → [21.95, 9.815] → [21.95, 36.8] → sw 4.4 → J4.1` | Trunk +5V: pad VBUS phải -> pad TVS -> dọc cạnh E (ngoài header SWIM) -> chéo 4.4 mm về cột chân 1 của connector RGB -> thẳng xuống chân. Dòng LED không đi qua vùng MCU. |
| +5V | F.Cu | 0.5 | `[21.95, 23.535] → J2.1` | Nhánh 1.35 mm vào chân 1 của header SWIM; từ đó khối STM8 lấy +5V qua đường vòng phía bắc chip. |
| UART_RX | F.Cu | 0.25 | `U1.2 → x=0.9 → sw 0.4 → [0.5, 27.565] → [0.9, 27.965] → J3.3` | TXD của CH340C xuống làn sát mép W, đi phía ngoài header rồi vào chân 3. |
| UART_TX | F.Cu | 0.25 | `U1.3 → x=1.95 → sw 0.3 → [1.65, 20.3] → [3.3, 21.95] → [3.3, 25.025] → [2.9, 25.425] → J3.2` | RXD của CH340C xuống làn trong, đi phía E của header rồi vào chân 2. |
| UART_TX | F.Cu | 0.25 | `U2.2 → x=10.25 → via → J3.2` | Phía W chân 2/3 của STM8 là R kéo NRST và đường +5V vòng phía bắc: UART vào đầu trong của pad, xuống B.Cu bằng một via dưới thân chip, rồi đi thẳng tới chân xuyên lỗ của header UART. |
| UART_RX | F.Cu | 0.25 | `U2.3 → x=9.75 → via → s:J3.3` | Như UART_TX; hai via so le 0.5 mm (khe đồng–đồng 0.22 mm), via này cách đầu trong của pad 0.18 mm. |
| NRST | F.Cu | 0.25 | `U2.4 → s:10.1,26.9 → via → d:J2.3` | NRST cũng xuống B.Cu dưới thân chip và đi thẳng tới chân xuyên lỗ của header SWIM: một via. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.43, CC1 ×1.05, CC2 ×1.0, USB_DP ×1.29, USB_DN ×1.2, V3 ×1.0, VCAP ×1.0, NRST ×1.06, SWIM ×1.0, UART_TX ×1.48, UART_RX ×1.52, PWMR ×1.29, GATER ×1.0, LED_R ×1.08, PWMG ×1.32, GATEG ×1.0, LED_G ×1.0, PWMB ×1.22, GATEB ×1.0, LED_B ×1.08.

Cặp vi sai USB_DP/USB_DN: 15.09 mm / 15.7 mm, lệch 0.6 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 10.34 mm = 65.9 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 5.3571 mm trên 15.6971 mm, skew -0.6022 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−9): 3 via trên net tín hiệu, 0 via trên net nguồn.
- **R_POWER_WIDTH** (−1.2): net nguồn +5V: 7.4 mm track hẹp hơn 0.4 mm.
- **R_DETOUR** (−0.18): net UART_RX: track 28.8 mm so với cây ngắn nhất 19.0 mm (x1.52).
- **R_DETOUR** (−0.15): net UART_TX: track 24.8 mm so với cây ngắn nhất 16.8 mm (x1.48).
- **R_DETOUR** (−0.11): net +5V: track 92.7 mm so với cây ngắn nhất 64.7 mm (x1.43).
- **R_DETOUR** (−0.01): net PWMG: track 10.7 mm so với cây ngắn nhất 8.1 mm (x1.32).

- Ba via tín hiệu (UART_TX, UART_RX, NRST), mỗi net một via: đầu kia của đoạn B.Cu là chân xuyên lỗ của header.
- R_DETOUR trên PWMR như T31.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến VBUS 0.25 mm): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Dòng LED RGB không có trong topology: trunk +5V 0.5 mm (~1.4 A theo IPC-2221) và track tải 0.8 mm; mỗi chân S một via 0.3 mm.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
