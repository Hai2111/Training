# T37 stm8_rgb_full — thiết kế tham chiếu

> Tham chiếu singleRgbCtrl: USB-C+TVS, CH340C, STM8, 3 MOSFET, J2 RGB, SWIM, UART

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 94.0 · bố trí 100.0 · đi dây 89.1 |
| Board | 21.8 x 44.3 mm = 965.7 mm² (dataset gợi ý 900 mm²; tổng courtyard 452.4 mm²) |
| Track / via | 125 đoạn, 282.3 mm / 18 via ({'gnd': 15, 'signal': 2, 'sensitive': 1}) |
| Giao cắt ratsnest / HPWL | 22 / 251.7 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: acute_branch 1 |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `aec535181d820f71…`, chạy 2026-12-02T05:34:20Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 966 mm2 (gợi ý 900). Xếp dọc: USB-C + CH340C, lõi STM8, ba kênh MOSFET, connector RGB ở cạnh S; header UART ở cạnh W, header SWIM ở cạnh E.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.3, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 5.55, 10.45 | -90° | CC2: thẳng dưới pad B5, khe 0.8 mm. |
| R1 | R_0603 5.1k | 8.25, 10.45 | -90° | CC1: lệch 0.3 mm khỏi pad A5 để nhường làn cho D-; khe 0.8 mm. |
| C1 | C_0805 10u | 3.4, 10.7 | -90° | Tụ bulk dưới pad VBUS trái. |
| U1 | CH340C CH340C | 7.55, 17.7 | 0° | CH340C ngay dưới connector: cặp D+/D- đi thẳng xuống, chui dưới thân SOIC và rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 2.95, 17.84 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| C3 | C_0603 100n | 10.525, 11.6 | 0° | Tụ 100n của VCC nằm ngay trên đường +5V từ pad VBUS phải xuống chân 16. |
| D1 | TVS_0402 TVS 5V | 11.1, 9.9 | -90° | TVS: cathode cách pad VBUS phải 1.0 mm, anode quay xuống. |
| U2 | STM8S003F3 STM8S003F3P6 | 10.6, 27.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C4 | C_0603 1u | 5.85, 28.7 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ngang chân VCAP (khe 0.68 mm), pad GND ngang chân VSS. Tham chiếu TLDR STM8S003: 2.68 mm. |
| C5 | C_0603 100n | 5.85, 31.7 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên chân 9 (khe 0.74 mm; tham chiếu 1.34). |
| R3 | R_0603 10k | 5.25, 25.8 | 0° | R kéo NRST: pad 2 quay về chân 4 (khe 0.58 mm). |
| J2 | HDR_4 SWIM | 19.8, 23.535 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| Q3 | AO3400A AO3400A | 9.05, 36.7 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R8 | R_0603 100 | 10.0, 33.2 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R9 | R_0603 10k | 8.1, 33.2 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.28 mm; pad GND ở trên. |
| Q2 | AO3400A AO3400A | 12.65, 36.7 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R6 | R_0603 100 | 13.6, 33.2 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R7 | R_0603 10k | 11.7, 33.2 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.28 mm; pad GND ở trên. |
| Q1 | AO3400A AO3400A | 16.25, 36.7 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R4 | R_0603 100 | 17.2, 33.2 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R5 | R_0603 10k | 15.3, 33.2 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.28 mm; pad GND ở trên. |
| J4 | JST_PH_4 RGB | 16.65, 42.0 | 180° | Cạnh S, xoay 180°: chân 4-3-2 (B, G, R) từ W sang E trùng thứ tự ba kênh, chân 1 (+5V) ở đầu E, phía trunk nguồn. |
| J3 | HDR_3 UART_DEBUG | 1.9, 22.885 | 0° | Cạnh W; GND, UART_TX, UART_RX từ trên xuống. Hai đường UART đi hai bên header nên không bắt chéo. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 1.01 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 0.93 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.67 mm | 1.5 / 3.0 mm | 2.12 mm |
| C3 | decoupling | U1.16 | 0.88 mm | 1.5 / 3.0 mm | 1.77 mm |
| C4 | decoupling | U2.8 | 0.68 mm | 1.5 / 3.0 mm | 1.95 mm |
| C5 | decoupling | U2.9 | 0.74 mm | 1.5 / 3.0 mm | 2.28 mm |
| R3 | other | U2.4 | 0.58 mm | 3.0 / 6.0 mm |  |
| R4 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R5 | gate | Q1.1 | 1.27 mm | 1.5 / 3.0 mm |  |
| R6 | gate | Q2.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R7 | gate | Q2.1 | 1.28 mm | 1.5 / 3.0 mm |  |
| R8 | gate | Q3.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R9 | gate | Q3.1 | 1.28 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=7.35 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `J1.A7 → y=8.7 → se 0.2 → x=7.85 → ne 0.2 → J1.B7` | Hai pad D- nối bằng chữ U phía nam; hai chữ U lồng nhau thay cho cặp via. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=18.035 → sw 0.3 → U1.5` | D+ thẳng xuống dưới thân chip rồi rẽ vào chân 5. |
| USB_DN | F.Cu | 0.25 | `[7.3, 8.9] → y=19.305 → sw 0.3 → U1.6` | D- song song D+ cách 0.75 mm, rẽ vào chân 6. |
| CC2 | F.Cu | 0.25 | `J1.B5 → R2.1` | Thẳng. |
| CC1 | F.Cu | 0.25 | `J1.A5 → s:R1.1` | Thẳng rồi chéo 0.3 mm. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | F.Cu | 0.4 | `U1.1 → x=3.5 → via` | Chân GND của CH340C. |
| GND | F.Cu | 0.4 | `C2.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `R2.2 → x=4.55 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `R1.2 → s 0.975 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.5 | `C1.2 → x=2.1499999999999995 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3 → J1.SH#3` | Pad GND trái sang chân vỏ, kết thúc ở tâm chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1 → J1.SH#1` | Pad GND phải sang chân vỏ, kết thúc ở tâm chân vỏ. |
| +5V | F.Cu | 0.35 | `J1.A9 → y=6.9 → ne 1.0 → x=8.75 → se 1.0 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector (như T24). |
| +5V | F.Cu | 0.4 | `J1.A9 → y=8.6 → d:C1.1` | Pad VBUS trái xuống tụ bulk. |
| +5V | F.Cu | 0.5 | `J1.A4 → C3.1 → s:U1.16` | Pad VBUS phải thẳng xuống pad tụ 100n rồi vào chân VCC. |
| GND | F.Cu | 0.4 | `C3.2 → x=12.3 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.3 | `D1.2 → e 0.9 → via` | Anode TVS xuống mặt GND. |
| +5V | F.Cu | 0.3 | `U2.9 → x=6.8 → w=0.4 → d:C5.1` | Cổ 0.3 mm tại pad TSSOP rồi mở ra 0.4 mm, chéo 45° vào đúng tâm pad tụ. |
| +5V | F.Cu | 0.4 | `R3.1 → [4.425, 30.525] → [4.825, 30.925] → C5.1` | Nhánh nối pad 1 của R kéo NRST với pad tụ VDD, đi ngoài hai tụ. |
| VCAP | F.Cu | 0.25 | `U2.8 → s:C4.1` | 1.9 mm, không nhánh, không via. |
| GND | F.Cu | 0.25 | `U2.7 → x=6.6 → d:C4.2` | VSS về thẳng pad GND của tụ VCAP. |
| GND | F.Cu | 0.3 | `C4.2 → n 1.025 → via` | Via GND của VSS/tụ VCAP ngay trên pad tụ (dưới thân chip dành cho track tín hiệu). |
| GND | F.Cu | 0.4 | `C5.2 → x=4.75 → via` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U2.4 → x=6.85 → d:R3.2` | Chân 4 sang R kéo, 1.5 mm. |
| +5V | F.Cu | 0.4 | `R3.1 → y=23.3 → ne 0.3 → s:J2.1` | Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. |
| SWIM | F.Cu | 0.25 | `U2.18 → J2.2` | Thẳng. |
| GATEB | F.Cu | 0.25 | `R8.2 → Q3.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATEB | F.Cu | 0.25 | `R8.2 → R9.1` | Sang R kéo xuống, 1.9 mm. |
| GND | F.Cu | 0.3 | `R9.2 → n 0.975 → via` | Via GND của R kéo xuống. |
| GND | F.Cu | 0.5 | `Q3.2 → s 1.5375 → via` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATEG | F.Cu | 0.25 | `R6.2 → Q2.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATEG | F.Cu | 0.25 | `R6.2 → R7.1` | Sang R kéo xuống, 1.9 mm. |
| GND | F.Cu | 0.3 | `R7.2 → n 0.975 → via` | Via GND của R kéo xuống. |
| GND | F.Cu | 0.5 | `Q2.2 → s 1.5375 → via` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATER | F.Cu | 0.25 | `R4.2 → Q1.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATER | F.Cu | 0.25 | `R4.2 → R5.1` | Sang R kéo xuống, 1.9 mm. |
| GND | F.Cu | 0.3 | `R5.2 → n 0.975 → via` | Via GND của R kéo xuống. |
| GND | F.Cu | 0.5 | `Q1.2 → s 1.5375 → via` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| PWMB | F.Cu | 0.25 | `U2.1 → x=9.7 → se 0.3 → R8.1` | PD4 (chân 1) vào đầu trong của pad, chui dưới thân chip xuống thẳng R nối tiếp của kênh B. |
| PWMG | F.Cu | 0.25 | `U2.20 → x=11.9 → sw 0.3 → y=30.375 → d:R6.1` | PD3 (chân 20) cũng chui dưới thân chip, ra ở đầu dưới rồi chéo sang kênh G. |
| PWMR | F.Cu | 0.25 | `U2.10 → x=8.7 → se 0.3 → y=32.900000000000006 → se 0.3 → x=15.9 → ne 0.825 → R4.1` | PA3 (chân 10) ra ở phía W nhưng kênh R ở phía E: chạy ngang, chui dưới thân bốn điện trở của hai kênh kia (như T31). |
| LED_B | F.Cu | 0.6 | `Q3.3 → se 0.5 → w=0.8 → d:J4.4` | Rời chân D với bề rộng bằng pad (0.6 mm) rồi mở ra 0.8 mm khi đã ra khỏi pad, chéo về hoành độ chân connector và thẳng xuống. |
| LED_G | F.Cu | 0.6 | `Q2.3 → s 0.7 → w=0.8 → J4.3` | Chân connector nằm ngay dưới chân D: thẳng, cổ 0.6 mm trong 0.7 mm đầu. |
| LED_R | F.Cu | 0.6 | `Q1.3 → sw 0.5 → w=0.8 → d:J4.2` | Như kênh B, đối xứng. |
| +5V | F.Cu | 0.5 | `[9.75, 9.0] → d:D1.1 → [20.75, 9.415] → [21.15, 9.815] → [21.15, 37.5] → J4.1` | Trunk +5V: pad VBUS phải -> pad TVS -> dọc cạnh E (ngoài header SWIM) -> chân 1 của connector RGB. Dòng LED không đi qua vùng MCU. |
| +5V | F.Cu | 0.5 | `[21.15, 23.535] → J2.1` | Nhánh 1.35 mm vào chân 1 của header SWIM; từ đó khối STM8 lấy +5V qua đường vòng phía bắc chip. |
| UART_RX | F.Cu | 0.25 | `U1.2 → x=0.9 → sw 0.4 → [0.5, 27.565] → [0.9, 27.965] → J3.3` | TXD của CH340C xuống làn sát mép W, đi phía ngoài header rồi vào chân 3. |
| UART_TX | F.Cu | 0.25 | `U1.3 → x=1.95 → sw 0.3 → [1.65, 20.3] → [3.3, 21.95] → [3.3, 25.025] → [2.9, 25.425] → J3.2` | RXD của CH340C xuống làn trong, đi phía E của header rồi vào chân 2. |
| UART_TX | F.Cu | 0.25 | `U2.2 → x=9.299999999999999 → via → J3.2` | Phía W chân 2/3 của STM8 là R kéo NRST và đường +5V vòng phía bắc: UART vào đầu trong của pad, xuống B.Cu bằng một via dưới thân chip, rồi đi thẳng tới chân xuyên lỗ của header UART. |
| UART_RX | F.Cu | 0.25 | `U2.3 → x=8.799999999999999 → via → s:J3.3` | Như UART_TX; hai via so le 0.5 mm, via này cách đầu trong của pad 0.03 mm (không đè lên pad). |
| NRST | F.Cu | 0.25 | `U2.4 → s:9.299999999999999,26.9 → via → d:J2.3` | NRST cũng xuống B.Cu dưới thân chip và đi thẳng tới chân xuyên lỗ của header SWIM: một via. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.35 mm | 1.12 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.41, CC1 ×1.05, CC2 ×1.0, USB_DP ×1.29, USB_DN ×1.22, V3 ×1.0, VCAP ×1.03, NRST ×1.06, SWIM ×1.0, UART_TX ×1.5, UART_RX ×1.54, PWMR ×1.25, GATER ×1.0, LED_R ×1.08, PWMG ×1.33, GATEG ×1.0, LED_G ×1.0, PWMB ×1.22, GATEB ×1.0, LED_B ×1.08.

Cặp vi sai USB_DP/USB_DN: 15.09 mm / 15.93 mm, lệch 0.83 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−9): 3 via trên net tín hiệu, 0 via trên net nguồn.
- **R_POWER_WIDTH** (−1.39): net nguồn +5V: 8.3 mm track hẹp hơn 0.4 mm.
- **R_DETOUR** (−0.2): net UART_RX: track 27.7 mm so với cây ngắn nhất 18.0 mm (x1.54).
- **R_DETOUR** (−0.16): net UART_TX: track 23.7 mm so với cây ngắn nhất 15.8 mm (x1.50).
- **R_DETOUR** (−0.09): net +5V: track 89.8 mm so với cây ngắn nhất 63.7 mm (x1.41).
- **R_DETOUR** (−0.03): net PWMG: track 10.1 mm so với cây ngắn nhất 7.6 mm (x1.33).

- Ba via tín hiệu (UART_TX, UART_RX, NRST), mỗi net một via: đầu kia của đoạn B.Cu là chân xuyên lỗ của header.
- R_DETOUR trên PWMR như T31.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến VBUS 0.35 mm): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Dòng LED RGB không có trong topology: trunk +5V 0.5 mm (~1.4 A theo IPC-2221) và track tải 0.8 mm; mỗi chân S một via 0.3 mm.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
