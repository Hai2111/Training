# T24 ch340c_usb_uart — thiết kế tham chiếu

> USB-C -> CH340C -> header TX/RX

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 95.4 · bố trí 100.0 · đi dây 91.6 |
| Board | 13.5 x 28.6 mm = 386.1 mm² (dataset gợi ý 225 mm²; tổng courtyard 248.9 mm²) |
| Track / via | 45 đoạn, 86.7 mm / 6 via ({'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 5 / 100.2 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 2 |
| Nối đất (`refkit/ground.py`) | 10 pad GND dán, 10 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 6 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.3 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.3 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Track vào pad | 29 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `9e868ec1ee07f261…`, chạy 2026-12-03T08:11:03Z; kèm luật riêng `board.kicad_dru` SHA256 `4f0dfebd33ed2ab2…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: Gợi ý 15x15 không khả thi (tổng courtyard khoảng 250 mm2 > 225 mm2). Xếp dọc theo dòng tín hiệu N -> S: USB-C, CC/bulk, CH340C, connector UART; 386 mm2.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.0, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 5.25, 10.45 | -90° | CC2: thẳng dưới pad B5, khe 0.8 mm. |
| R1 | R_0603 5.1k | 7.95, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho linh kiện của nhánh VBUS phải); khe 0.8 mm. |
| C1 | C_0805 10u | 2.8, 10.4 | 180° | Tụ bulk nằm ngang dưới pad VBUS trái: pad 1 lệch 0.8 mm về W (courtyard không chạm điện trở CC2), mép trên pad cách pad connector 1.26 mm, vừa đủ cho đoạn chéo của VBUS; pad GND quay ra mép W. |
| U1 | CH340C CH340C | 7.25, 17.7 | 0° | CH340C ngay dưới connector: cặp D+/D- đi thẳng xuống, chui dưới thân SOIC và rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 2.65, 17.84 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| C3 | C_0603 100n | 10.5, 11.6 | 0° | Tụ 100n của VCC: tâm pad 1 nằm thẳng trên tâm pad chân 16, +5V đi xuyên qua pad tụ rồi thẳng xuống chân (khe 0.88 mm). |
| J2 | JST_PH_3 UART | 2.9, 25.2 | 0° | Cạnh S; thứ tự GND, TX, RX từ W sang E khớp với TXD (ngoài) / RXD (trong) đi xuống dọc cạnh W. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A9 | 1.26 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.68 mm | 1.5 / 3.0 mm | 2.13 mm |
| C3 | decoupling | U1.16 | 0.88 mm | 1.5 / 3.0 mm | 1.65 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.25 | `J1.A9 → y=6.83 → ne 0.93 → x=8.52 → se 0.93 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.25 mm (IPC-2221: ~0.9 A cho 10 °C) để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà vẫn cách lỗ định vị 0.28 mm. |
| +5V | F.Cu | 0.4 | `J1.A9 → z:C1.1` | Pad VBUS trái xuống tụ bulk: thẳng ra khỏi pad, một đoạn chéo 0.8 mm giữa khe 1.26 mm, rồi thẳng vào pad tụ từ phía trên theo trục pad. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=7.05 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `[6.75, 8.8] → x=7.55 → ne 0.2 → J1.B7` | Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.B6 và J1.A7; đường tâm: y=18.035; rồi USB_DP: sw 0.3 → U1.5 | USB_DN: y=19.305 → sw 0.3 → U1.6` | Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. Hàng chân nằm dọc ngay bên cạnh cặp nên D+ (track phía W) rẽ vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6. |
| CC2 | F.Cu | 0.25 | `J1.B5 → R2.1` | Thẳng. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → sw 0.3 → R1.1` | Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm), 0.18 mm thẳng vào pad theo trục pad. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | via, không track | — | `U1.1 → x=3.2` | Chân GND của CH340C. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R2.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R1.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| +5V | F.Cu | 0.5 | `J1.A4 → z:C3.1 → U1.16` | Pad VBUS phải xuống pad tụ 100n: thẳng ra khỏi pad, một đoạn chéo 0.275 mm giữa khe 2.7 mm, thẳng vào pad tụ theo trục pad; rồi thẳng xuống tâm pad chân VCC. |
| UART_TX | F.Cu | 0.25 | `U1.2 → x=1.45 → sw 0.3 → y=22.5 → se 1.0 → x=4.3 → se 0.6 → J2.2` | TXD ra phía W, xuống dọc mép board, vòng trên chân GND của connector, chéo 0.6 mm rồi thẳng xuống chân 2. |
| UART_RX | F.Cu | 0.25 | `U1.3 → x=1.95 → sw 0.3 → y=22.2 → se 0.8 → x=6.2 → se 0.7 → J2.3` | RXD song song phía trong TXD, cách 0.25 mm, chéo 0.7 mm rồi thẳng xuống chân 3. |
| GND | via, không track | — | `C3.2 → x=12.275` | Via hồi của tụ VCC. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.21, CC1 ×1.05, CC2 ×1.0, USB_DP ×1.29, USB_DN ×1.2, V3 ×1.0, UART_TX ×1.59, UART_RX ×1.73.

Cặp vi sai USB_DP/USB_DN: 15.09 mm / 15.7 mm, lệch 0.6 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 10.34 mm = 65.9 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 5.3571 mm trên 15.6971 mm, skew -0.6022 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_POWER_WIDTH** (−6.89): net nguồn +5V: 7.4 mm track hẹp hơn 0.4 mm.
- **R_DETOUR** (−0.91): net UART_RX: track 16.7 mm so với cây ngắn nhất 9.6 mm (x1.73).
- **R_DETOUR** (−0.6): net UART_TX: track 16.9 mm so với cây ngắn nhất 10.7 mm (x1.59).

- R_POWER_WIDTH: tuyến nối hai pad VBUS chỉ rộng 0.25 mm vì phải lách giữa hai lỗ định vị của connector mà không lấn vào pad; IPC-2221 cho ~0.9 A, CH340C tiêu thụ cỡ chục mA. Dòng chính vào chân VCC đi từ pad VBUS phải bằng track 0.5 mm, không qua tuyến này.
- R_DETOUR trên UART_TX/RX: chân TXD/RXD ở phía trên cột trái còn connector UART ở cạnh S; hai track đi vòng mép W để không cắt cặp USB.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến VBUS 0.25 mm): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Cặp D+/D- rộng 0.25 mm, khe 0.25 mm trên board 2 lớp 1.6 mm: trở kháng vi sai ước lượng khoảng 150 Ω (IPC-2141), không phải 90 Ω của chuẩn USB, và chồng lớp này không cho phép kiểm soát nó. Đường dài 15 mm (trễ khoảng 0.1 ns) ngắn về điện so với cạnh 4–20 ns của USB full-speed nên dùng được cho CH340C; không dùng cho high-speed.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
