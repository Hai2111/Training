# T26 ch340c_stm8 — thiết kế tham chiếu

> CH340C nối chéo UART với STM8, 1k chống tranh chấp với header ngoài

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 97.0 · bố trí 100.0 · đi dây 94.5 |
| Board | 17.9 x 33.7 mm = 603.2 mm² (dataset gợi ý 900 mm²; tổng courtyard 316.0 mm²) |
| Track / via | 72 đoạn, 147.6 mm / 10 via ({'gnd': 9, 'sensitive': 1}) |
| Giao cắt ratsnest / HPWL | 5 / 171.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: acute_branch 1, under_own 4 |
| Nối đất (`refkit/ground.py`) | 14 pad GND dán, 14 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 9 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.275 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.3 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Track vào pad | 47 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `f1f729618a19d2f7…`, chạy 2026-12-03T08:09:27Z; kèm luật riêng `board.kicad_dru` SHA256 `4f0dfebd33ed2ab2…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 603 mm2 (gợi ý 900). Xếp dọc: USB-C, CH340C, STM8; UART và +5V đi xuống dọc cạnh W, header SWIM ở cạnh E.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.6, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 5.85, 10.45 | -90° | CC2: thẳng dưới pad B5, khe 0.8 mm. |
| R1 | R_0603 5.1k | 8.55, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho linh kiện của nhánh VBUS phải); khe 0.8 mm. |
| C1 | C_0805 10u | 3.4, 10.4 | 180° | Tụ bulk nằm ngang dưới pad VBUS trái: pad 1 lệch 0.8 mm về W (courtyard không chạm điện trở CC2), mép trên pad cách pad connector 1.26 mm, vừa đủ cho đoạn chéo của VBUS; pad GND quay ra mép W. |
| U1 | CH340C CH340C | 7.85, 17.7 | 0° | CH340C ngay dưới connector: cặp D+/D- đi thẳng xuống, chui dưới thân SOIC và rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 3.25, 17.84 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| C3 | C_0603 100n | 11.1, 11.6 | 0° | Tụ 100n của VCC: tâm pad 1 nằm thẳng trên tâm pad chân 16, +5V đi xuyên qua pad tụ rồi thẳng xuống chân. |
| D1 | TVS_0402 TVS 5V | 11.4, 9.9 | -90° | TVS: cathode cách pad VBUS phải 1.0 mm, anode quay xuống. |
| R4 | R_0603 1k | 2.525, 14.525 | 180° | R 1k của TXD ngay trước chân 2, thẳng hàng, khe 0.65 mm. |
| R5 | R_0603 1k | 3.3, 22.825 | 90° | R 1k của PD5_TX đứng nối tiếp trên làn trong, giữa hai chip: CH_RX vào pad 2 từ phía trên, UART_TX rời pad 1 xuống chân 2. UART_RX đi vòng phía W của nó; không track nào đi giữa hai pad. |
| U2 | STM8S003F3 STM8S003F3P6 | 7.8, 27.85 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C4 | C_0603 1u | 2.5, 28.7 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C5 | C_0603 100n | 2.5, 31.7 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R3 | R_0603 10k | 1.65, 25.85 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.33 mm). |
| J2 | HDR_4 SWIM | 16.0, 31.75 | 180° | Cạnh E, xoay 180°: +5V ở dưới cùng (đến từ phía nam chip), rồi SWIM, NRST, GND lên trên. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 1.01 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 1.26 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.68 mm | 1.5 / 3.0 mm | 2.12 mm |
| C3 | decoupling | U1.16 | 0.88 mm | 1.5 / 3.0 mm | 1.65 mm |
| C4 | decoupling | U2.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C5 | decoupling | U2.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R3 | other | U2.4 | 1.37 mm | 3.0 / 6.0 mm |  |
| R4 | other | U1.2 | 0.65 mm | 3.0 / 6.0 mm |  |
| R5 | other | U2.2 | 1.39 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.25 | `J1.A9 → y=6.83 → ne 0.93 → x=9.12 → se 0.93 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.25 mm (IPC-2221: ~0.9 A cho 10 °C) để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà vẫn cách lỗ định vị 0.28 mm. |
| +5V | F.Cu | 0.4 | `J1.A9 → z:C1.1` | Pad VBUS trái xuống tụ bulk: thẳng ra khỏi pad, một đoạn chéo 0.8 mm giữa khe 1.26 mm, rồi thẳng vào pad tụ từ phía trên theo trục pad. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=7.6499999999999995 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `[7.35, 8.8] → x=8.15 → ne 0.2 → J1.B7` | Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.B6 và J1.A7; đường tâm: y=18.035; rồi USB_DP: sw 0.3 → U1.5 | USB_DN: y=19.305 → sw 0.3 → U1.6` | Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. Hàng chân nằm dọc ngay bên cạnh cặp nên D+ (track phía W) rẽ vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6. |
| CC2 | F.Cu | 0.25 | `J1.B5 → R2.1` | Thẳng. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → sw 0.3 → R1.1` | Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm), 0.18 mm thẳng vào pad theo trục pad. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | via, không track | — | `U1.1 → x=3.8` | Chân GND của CH340C. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R2.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R1.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| +5V | F.Cu | 0.5 | `J1.A4 → z:C3.1 → U1.16` | Pad VBUS phải xuống pad tụ 100n: thẳng ra khỏi pad, một đoạn chéo 0.275 mm giữa khe 2.7 mm, thẳng vào pad tụ theo trục pad; rồi thẳng xuống tâm pad chân VCC (vào cạnh dài của pad, đúng trục). |
| GND | via, không track | — | `C3.2 → x=12.875` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `D1.2 → e 0.9 → s 0.2` | Anode TVS xuống mặt GND. Via lệch 0.2 mm về S: ở thiết kế có trunk +5V rộng 0.5 mm rời cathode sang E, đồng đổ lùi khỏi trunk 0.5 mm. |
| +5V | F.Cu | 0.3 | `[10.05, 9.0] → d:D1.1` | Nhánh 1.5 mm sang cathode TVS. |
| +5V | F.Cu | 0.4 | `U2.9 → z:C5.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `R3.1 → y=30.525000000000002 → se 0.4 → C5.1` | Nhánh nối pad 1 của R kéo NRST với pad tụ VDD, đi ngoài hai tụ, vát 45° rồi vào pad tụ từ phía W theo trục pad. |
| VCAP | F.Cu | 0.25 | `U2.8 → C4.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U2.7 → [3.6, 28.65]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu. |
| GND | via, không track | — | `C5.2 → x=1.3999999999999995` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U2.4 → x=2.75 → nw 0.275 → R3.2` | Chân 4 thẳng ra W theo trục pad, vát 45° rồi lên pad R kéo từ phía dưới, vuông góc cạnh dài và đúng tâm pad. Đi dưới hàng chân 3 nên không cắt hai đường UART vào chân 2/3 từ phía W. |
| +5V | F.Cu | 0.4 | `C1.1 → y=11.6 → sw 0.4 → x=1.225 → sw 0.4 → R3.1` | +5V cho STM8 rời pad 1 của tụ bulk xuống dưới theo trục pad, vát 45°, chạy ngang dưới pad GND của tụ ra làn ngoài cùng dọc cạnh W, rồi thẳng xuống pad 1 của R kéo NRST theo trục pad; từ đó theo nhánh của khối STM8 xuống tụ VDD. |
| CH_TX | F.Cu | 0.25 | `U1.2 → R4.1` | Thẳng, 0.65 mm. |
| UART_RX | F.Cu | 0.25 | `R4.2 → y=23.45 → se 1.55 → y=25.950000000000003 → se 0.275 → U2.3` | Sau R4 đi xuống làn ngoài, vòng phía W rồi phía S của R5 (cách pad 0.27 mm), xuống khe giữa R kéo NRST và cột chân, vát 45° rồi vào chân 3 (PD6_RX) từ đầu ngoài của pad theo trục pad. Làn ngoài ở CH340C (chân 2, phía trên) tới chân thấp hơn ở STM8 (chân 3): hai đường UART lồng nhau, không cần bắt chéo. |
| CH_RX | F.Cu | 0.25 | `U1.3 → x=2.6499999999999995 → sw 0.4 → y=20.3 → se 1.05 → R5.2` | RXD xuống làn trong, chéo 1.05 mm về cột của R5 rồi 0.25 mm thẳng vào pad 2 từ phía trên theo trục linh kiện. |
| UART_TX | F.Cu | 0.25 | `R5.1 → y=24.2 → se 0.4 → y=25.3 → se 0.275 → U2.2` | Rời pad 1 của R5 thẳng xuống theo trục linh kiện, lệch 0.4 mm sang E để nhường làn cho UART_RX, vát 45° rồi vào chân 2 (PD5_TX) từ đầu ngoài của pad theo trục pad: 2.6 mm. |
| +5V | F.Cu | 0.4 | `[3.1875, 30.925] → se 0.825 → x=J2.1` | +5V sang header SWIM vòng dưới chip: tách khỏi đoạn thẳng 0.21 mm ngay sau mép pad tụ VDD, chéo xuống dưới hàng chân rồi thẳng tới chân vuông của header theo trục pad. |
| SWIM | F.Cu | 0.25 | `U2.18 → x=11.7 → d:J2.2` | Ra khỏi hàng pad rồi gập 45° xuống header. |
| NRST | F.Cu | 0.25 | `U2.4 → x=6.3 → via → s:J2.3` | Hai làn dưới thân chip đã dùng cho UART và phía nam dùng cho +5V: NRST xuống B.Cu bằng một via dưới thân chip và đi thẳng tới chân xuyên lỗ của header (không cần via thứ hai). |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.2, CC1 ×1.05, CC2 ×1.0, USB_DP ×1.29, USB_DN ×1.2, V3 ×1.0, VCAP ×1.0, NRST ×1.05, SWIM ×1.07, CH_TX ×1.0, UART_RX ×1.14, UART_TX ×1.25, CH_RX ×1.46.

Cặp vi sai USB_DP/USB_DN: 15.09 mm / 15.7 mm, lệch 0.6 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 10.34 mm = 65.9 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 5.3571 mm trên 15.6971 mm, skew -0.6022 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−3): 1 via trên net tín hiệu, 0 via trên net nguồn.
- **R_POWER_WIDTH** (−2.28): net nguồn +5V: 8.9 mm track hẹp hơn 0.4 mm.
- **R_DETOUR** (−0.2): net CH_RX: track 9.5 mm so với cây ngắn nhất 6.5 mm (x1.46).

- Một via tín hiệu trên NRST.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến VBUS 0.25 mm): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
