# T31 stm8_nmos_rgb3 — thiết kế tham chiếu

> STM8 + 3 kênh RGB (topology singleRgbCtrl rút gọn)

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.0 · bố trí 100.0 · đi dây 96.4 |
| Board | 19.0 x 27.0 mm = 513.0 mm² (dataset gợi ý 900 mm²; tổng courtyard 241.8 mm²) |
| Track / via | 51 đoạn, 128.1 mm / 9 via ({'gnd': 8, 'signal': 1}) |
| Giao cắt ratsnest / HPWL | 5 / 144.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 2 |
| Nối đất (`refkit/ground.py`) | 9 pad GND dán, 9 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 8 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.35 mm, xa nhất 0.5 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Track vào pad | 38 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `6cbbd58e8e25a780…`, chạy 2026-12-03T05:53:44Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 513 mm2 (gợi ý 900). Chip xoay -90°: nhìn từ hàng kênh, ba chân PWM nằm theo thứ tự PA3 - PD3 - PD4, nên ba kênh xếp 3-2-1 từ W sang E và connector tải xoay 180°. Không đường PWM nào phải bắt chéo.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.5, 9.0 | -90° | Chip xoay -90°: chân 1 ở góc NE, chân 10 ở góc NW, chân 11-20 quay xuống hàng linh kiện phía S. |
| C1 | C_0603 1u | 9.65, 3.7 | 0° | Tụ VCAP nằm ngang phía trên chân 7-8: pad 1 ĐÚNG hoành độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm), pad GND về phía E. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C2 | C_0603 100n | 6.65, 3.7 | 180° | Tụ 100n của VDD cạnh tụ VCAP, pad 1 quay về E, lệch 0.8 mm về W so với chân 9 (khe 1.23 mm). |
| R1 | R_0603 10k | 12.5, 2.85 | -90° | R kéo NRST đứng phía trên hàng tụ: pad 2 quay xuống chân 4 (khe 1.33 mm), pad 1 nằm trên đường nguồn. |
| J1 | HDR_2 5V | 1.9, 2.425 | 0° | Cạnh W; chân 1 (+5V) ở trên, ngang đường nguồn vào tụ VDD, GND ở dưới. |
| J2 | HDR_4 SWIM | 17.0, 2.025 | 0° | Cạnh E: chân 1 (+5V) ngang đường nguồn chạy phía N chip; SWIM, NRST, GND ở dưới. |
| J3 | JST_PH_4 LOAD | 13.55, 24.5 | 180° | Cạnh S, xoay 180°: chân 4-3-2 (LOAD3, LOAD2, LOAD1) từ W sang E trùng thứ tự ba kênh, chân 1 (+5V) ở đầu E. |
| Q1 | AO3400A AO3400A | 13.375, 19.2 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R2 | R_0603 100 | 14.325, 15.7 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R3 | R_0603 10k | 12.275, 15.7 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm. |
| Q2 | AO3400A AO3400A | 9.55, 19.2 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R4 | R_0603 100 | 10.5, 15.7 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R5 | R_0603 10k | 8.45, 15.7 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm. |
| Q3 | AO3400A AO3400A | 5.725, 19.2 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R6 | R_0603 100 | 6.675, 15.7 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R7 | R_0603 10k | 4.625, 15.7 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.37 mm | 3.0 / 6.0 mm |  |
| R2 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R3 | gate | Q1.1 | 1.41 mm | 1.5 / 3.0 mm |  |
| R4 | gate | Q2.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R5 | gate | Q2.1 | 1.41 mm | 1.5 / 3.0 mm |  |
| R6 | gate | Q3.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R7 | gate | Q3.1 | 1.41 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.4 | `U1.9 → z:C2.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề ngang pad TSSOP. |
| +5V | F.Cu | 0.4 | `R1.1 → x=7.825 → sw 0.4 → C2.1` | Đường nguồn chạy ngang phía trên hai tụ, nối pad 1 của R kéo NRST với pad tụ VDD: vát 45° rồi xuống pad tụ từ phía N theo trục pad. |
| VCAP | F.Cu | 0.25 | `U1.8 → C1.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U1.7 → [9.7, 4.8]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa hàng tụ và hàng chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. |
| GND | via, không track | — | `C2.2 → w 1.1` | Via hồi của tụ 100n, phía W của pad GND (phía N để trống cho đường nguồn vào). |
| NRST | F.Cu | 0.25 | `U1.4 → z:R1.2` | Chân 4 lên R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad. |
| GATE1 | F.Cu | 0.25 | `R2.2 → Q1.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE1 | F.Cu | 0.25 | `R2.2 → R3.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R3.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q1.2 → s 1.5375` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATE2 | F.Cu | 0.25 | `R4.2 → Q2.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE2 | F.Cu | 0.25 | `R4.2 → R5.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R5.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q2.2 → s 1.5375` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATE3 | F.Cu | 0.25 | `R6.2 → Q3.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE3 | F.Cu | 0.25 | `R6.2 → R7.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R7.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q3.2 → s 1.5375` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| PWM3 | F.Cu | 0.25 | `U1.10 → x=7.075 → sw 0.4 → R6.1` | PA3 (chân 10, góc NW): rời pad sang W vuông góc cạnh dài và đúng tâm, vát 45° rồi thẳng xuống dọc đầu W của chip tới pad 1 của R nối tiếp kênh 3. Không đi dưới thân chip, không đi giữa hai pad của linh kiện nào, không via. |
| PWM1 | F.Cu | 0.25 | `U1.1 → x=13.925 → se 0.4 → R2.1` | PD4 (chân 1, góc NE): đối xứng với PWM3, thẳng xuống dọc đầu E của chip tới R nối tiếp kênh 1. |
| PWM2 | F.Cu | 0.25 | `U1.20 → y=12.8 → sw 0.4 → x=10.9 → sw 0.4 → R4.1` | PD3 (chân 20, góc SE) rời pad thẳng xuống, chạy ngang 2.1 mm ngay dưới hàng chân (khe 0.48 mm) về cột R nối tiếp của kênh 2 ở giữa, rồi thẳng xuống pad theo trục linh kiện. |
| LOAD1 | F.Cu | 0.6 | `Q1.3 → y=21.3 → w=0.8 → sw 1.825 → J3.2` | Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm; một đoạn chéo về hoành độ chân connector rồi thẳng xuống chân. |
| LOAD2 | F.Cu | 0.6 | `Q2.3 → y=21.3 → w=0.8 → J3.3` | Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm; một đoạn chéo về hoành độ chân connector rồi thẳng xuống chân. |
| LOAD3 | F.Cu | 0.6 | `Q3.3 → y=21.3 → w=0.8 → se 1.825 → J3.4` | Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm; một đoạn chéo về hoành độ chân connector rồi thẳng xuống chân. |
| +5V | F.Cu | 0.5 | `J1.1 → [7.425, 2.425]` | Nguồn vào thẳng từ chân vuông của header tới điểm ngay trên pad tụ 100n, gặp đường nguồn của khối chip tại chỗ nó gập xuống pad tụ. |
| +5V | F.Cu | 0.4 | `R1.1 → J2.1` | Đường nguồn phía N chip đi tiếp thẳng tới chân 1 của header SWIM, qua tâm pad 1 của R kéo NRST. |
| +5V | F.Cu | 0.8 | `[3.5, 2.425] → y=25.8 → se 0.4 → x=13.15 → ne 0.4 → J3.1` | Nguồn tải tách vuông góc khỏi đường nguồn vào ngay sau header, xuống dọc cạnh W (ngoài kênh 3), chạy dưới hàng chân của connector tải (dưới thân nhựa JST, cách pad 0.43 mm) rồi lên chân 1 ở đầu E từ phía dưới. 0.8 mm, tách khỏi phần điều khiển; không cắt đường tải hay đường PWM nào. |
| NRST | F.Cu | 0.25 | `R1.2 → x=14.5 → se 0.4 → y=6.705 → se 0.4 → J2.3` | Từ pad 2 của R kéo sang E (vuông góc cạnh dài, đúng tâm), xuống giữa chip và header (cách làn PWM1 0.32 mm) rồi vào chân 3 của header từ phía W. Không via. |
| SWIM | F.Cu | 0.25 | `U1.18 → y=10.55 → via → y=7.0 → ne 2.435 → J2.2` | PD1 (chân 18) nằm ở hàng dưới, giữa PWM2 và các kênh: muốn tới header SWIM ở cạnh E trên F.Cu phải cắt PWM2 và PWM1. SWIM vào đầu trong của pad, xuống B.Cu bằng một via dưới thân chip (cách đầu pad 0.28 mm) và đi tới chân xuyên lỗ của header: một via. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.8 mm | 2.03 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.46, VCAP ×1.0, NRST ×1.25, SWIM ×1.22, PWM1 ×1.07, GATE1 ×1.0, LOAD1 ×1.08, PWM2 ×1.3, GATE2 ×1.0, LOAD2 ×1.0, PWM3 ×1.07, GATE3 ×1.0, LOAD3 ×1.08.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−3): 1 via trên net tín hiệu, 0 via trên net nguồn.
- **R_DETOUR** (−0.21): net +5V: track 54.4 mm so với cây ngắn nhất 37.2 mm (x1.46).

- Một via tín hiệu trên SWIM: chân 18 nằm giữa hai đường PWM, header nạp ở cạnh E; đầu kia của đoạn B.Cu là chân xuyên lỗ nên không cần via thứ hai.
- Đường +5V của tải dài 34 mm và nằm dưới thân nhựa của connector JST (lớp F.Cu, có solder mask): chân 1 của connector ở đầu E khi connector xoay 180° cho khớp thứ tự kênh.

## Chưa kiểm chứng

- Dòng tải không có trong topology: track tải 0.8 mm chịu ~2.0 A theo IPC-2221; mỗi chân S chỉ có một via 0.3 mm (~1.5 A) cộng zone F.Cu.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
