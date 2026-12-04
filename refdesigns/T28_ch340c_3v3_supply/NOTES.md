# T28 ch340c_3v3_supply — thiết kế tham chiếu

> CH340C chạy 3V3 (V3 nối VCC) sau LDO

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.2 · bố trí 100.0 · đi dây 98.6 |
| Board | 19.3 x 28.6 mm = 552.0 mm² (dataset gợi ý 400 mm²; tổng courtyard 265.6 mm²) |
| Track / via | 67 đoạn, 97.4 mm / 22 via ({'gnd': 22}) |
| Giao cắt ratsnest / HPWL | 0 / 123.9 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 5 |
| Nối đất (`refkit/ground.py`) | 12 pad GND dán, 12 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 22 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.3 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 4/4 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 6/6 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 31.86 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 42.15 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn; cặp vi sai đang đi cặp: 0.0 / 13.24 mm có đồng khác net cách phía ngoài của cặp dưới 0.5 mm (đứng giữa hành lang), 0.0 mm bị dồn về một phía |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 22 via GND (8 cạnh pad GND, 7 via chắn, 7 via khâu) và 5 chân xuyên lỗ GND (4.89 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 4 pad có 0 via, 7 pad có 1 via, 1 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 151.2 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.51 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 7.2 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 157.9 mm track nguồn và cặp vi sai, 16.8 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 78.4 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 36 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `4939adb59a272249…`, chạy 2026-12-04T03:15:34Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 552 mm2 (gợi ý 400: không khả thi, courtyard 276 mm2 = 69%). Khối LDO nằm ngang bên phải connector, dưới tụ bulk; CH340C bên dưới. Rộng hơn bản trước 1.0 mm: tụ bulk chuyển sang cột dưới pad VBUS phải, khối LDO lùi xuống 2.0 mm và sang E 1.2 mm để tụ vào đứng ngoài courtyard của CH340C.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.0, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 5.25, 10.45 | -90° | CC2: thẳng dưới pad B5, khe 0.8 mm. |
| R1 | R_0603 5.1k | 8.4, 11.005 | -90° | CC1: lệch 0.15 mm về E so với pad A5 và thấp hơn CC2 0.555 mm: đoạn chéo của cặp D+/D- đi qua góc pad 1 ở khe 0.515 mm, rồi cặp đi dọc pad ở khe 0.65 mm. Courtyard cách courtyard CH340C 0.015 mm. (Trước lần soát thứ tám: R1 ở y = 10.675, cặp đi cách pad của nó 0.3 mm trong khi phía R2 còn 1.0 mm; sau đợt một: thẳng dưới pad A5, đoạn chéo của cặp cách góc pad 0.39 mm.) |
| C1 | C_0805 10u | 10.85, 10.02 | 0° | Tụ bulk nằm ngang ngay dưới pad VBUS phải: pad 1 nằm trên đường +5V đi xuống, lệch 0.45 mm về E so với pad VBUS (courtyard cách courtyard điện trở CC1 0.02 mm), pad GND quay ra E. Thấp hơn bản trước 0.1 mm để khe tới pad VBUS (0.875 mm) đủ cho đoạn chéo 0.45 mm. |
| U2 | CH340C CH340C | 7.25, 17.7 | 180° | CH340C xoay 180°: UD+/UD- ở cột E nhận cặp dữ liệu từ dưới thân chip đúng thứ tự (D+ làn W -> chân dưới, D- làn E -> chân trên), không via. |
| J2 | JST_PH_3 UART | 9.3, 25.2 | 0° | Cạnh S; GND, TX, RX từ W sang E, khớp TXD (trong) / RXD (ngoài) đi xuống ở phía E chip. |
| C2 | C_0603 1u | 11.7, 12.525 | -90° | Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm (tham chiếu 0.98): vừa chỗ cho via GND chung của chân GND và tụ vào. |
| U1 | AP2112K-3.3 AP2112K-3.3 | 15.0, 12.7 | 0° | VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra. |
| C3 | C_0603 1u | 18.1, 10.975 | 90° | Tụ ra của LDO: pad 1 cùng tung độ chân VOUT, pad GND quay LÊN để đường +3V3 đi tiếp xuống phía dưới không bị chắn; khe 0.83 mm. |
| C4 | C_0603 100n | 2.05, 22.145 | 180° | Tụ 100n của VCC (chân 16, góc dưới W): pad 1 thẳng hàng với chân, khe 0.55 mm. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 1.36 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A4 | 0.88 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U1.1 | 1.03 mm | 2.0 / 4.0 mm | 2.16 mm |
| C3 | ldo_cap | U1.5 | 0.82 mm | 2.0 / 4.0 mm | 1.96 mm |
| C4 | decoupling | U2.16 | 0.53 mm | 1.5 / 3.0 mm | 1.95 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| USB_DN | F.Cu | 0.25 | `J1.A7 → y=6.7 → ne 0.2 → x=7.55 → se 0.2 → J1.B7` | Hai pad D- nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=8.6 → se 0.2 → [7.25, 8.8]` | Pad D+ thứ hai (B6) nối vào đường D+ bằng một nhánh ở phía nam hàng pad, đi dưới pad D- A7 (ngược với T24): chữ U dài nằm bên D-, bù cho D+ là track phía ngoài ở chỗ cặp gập sang E. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.A6 và J1.B7; đường tâm: y=8.95 → sw 0.6 → y=15.93 → se 0.5 → x=8.165; rồi USB_DP: se 0.385 → U2.5 | USB_DN: ne 0.385 → U2.6` | Cặp D+/D- đi như một cặp (hai track 0.25 mm, khe 0.25 mm) dưới thân chip, gập 45° sang E tại đường giữa chân 6 và chân 5, rồi tách đối xứng: mỗi track chéo ra 0.385 mm và vào đầu trong của pad theo trục pad (0.2 mm thẳng trước mép pad). D- ở phía trong chỗ gập nên vào chân 6 (trên), D+ vào chân 5. |
| GND | via, không track | — | `U2.1 → x=8.15` | Chân GND của CH340C: via dưới thân chip ngay tại đầu trong của pad. |
| UART_TX | F.Cu | 0.25 | `U2.2 → x=11.0 → se 0.3 → J2.2` | TXD ra E, gập xuống thẳng chân 2 của connector. |
| UART_RX | F.Cu | 0.25 | `U2.3 → x=11.75 → se 0.3 → y=22.75 → se 1.25 → J2.3` | RXD song song phía ngoài TXD, cách 0.5 mm (trước lần soát thứ tám: 0.25 mm suốt 2 mm trong khi phía E còn trống), chéo 1.25 mm sang cột chân 3 rồi thẳng xuống chân. |
| CC2 | F.Cu | 0.25 | `J1.B5 → R2.1` | Thẳng. |
| CC1 | F.Cu | 0.25 | `J1.A5 → z:R1.1` | Thẳng ra khỏi pad, một đoạn chéo 0.15 mm giữa khe, rồi thẳng vào pad điện trở theo trục pad. |
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.835 → x=8.295 → se 0.835 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. Đoạn ngang ở y = 5.675: cách chữ U của đường dữ liệu bên dưới 0.5 mm. |
| +5V | F.Cu | 0.4 | `U1.1 → x=14.725 → se 0.275 → y=13.375 → sw 0.275 → U1.3` | EN nối VIN dưới thân SOT-23-5 (khe 0.95 mm) để không chắn chân GND khỏi tụ vào; mỗi đầu ra khỏi pad 0.2 mm thẳng (nửa bề rộng track) rồi mới vát. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U1.2 → w 1.18 → s 0.2` | Chân GND của LDO: via ngay ngoài đầu pad (khe 0.22 mm), giữa chân GND và pad GND của tụ vào (khe 0.21 mm): hai pad chung một đường xuống mặt GND. Via lệch 0.2 mm về S so với trục pad: đồng đổ lùi khỏi track VIN rộng 0.5 mm đúng 0.5 mm, via đứng đúng trục pad sẽ hở 0.1 mm vành ra ngoài đồng đổ. |
| +3V3 | F.Cu | 0.5 | `U1.5 → C3.1` | VOUT thẳng vào tụ ra. |
| GND | via, không track | — | `C3.2 → n 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.4 | `J1.A4 → z:C1.1 → w=0.5 → y=11.45 → se 0.3 → C2.1 → U1.1` | Pad VBUS phải thẳng xuống, một đoạn chéo 0.45 mm giữa khe 0.875 mm, vào pad tụ bulk từ phía trên đúng trục và đi XUYÊN qua pad (ra mép dưới); rồi vát 45° sang E, vào pad tụ vào của LDO từ phía W đúng trục, tiếp tới chân VIN: pad VBUS -> tụ bulk -> tụ vào -> chân VIN, không nhánh rẽ. (Bản trước tụ bulk treo ở pad VBUS trái, LDO lấy nguồn từ pad VBUS phải: dòng tới LDO không qua tụ bulk.) |
| GND | via, không track | — | `C1.2 → e 1.05` | Via hồi của tụ bulk ngay ngoài pad GND. |
| +3V3 | F.Cu | 0.4 | `C3.1 → y=18.035 → sw 0.3 → U2.4` | +3V3 rời pad tụ ra của LDO xuống dọc phía E rồi vào chân V3 (chân 4): chân VOUT -> pad tụ ra -> tải. |
| +3V3 | F.Cu | 0.4 | `U2.4 → x=7.1 → sw 0.3 → y=22.85 → sw 0.4 → x=3.2249999999999996 → nw 0.4 → C4.1 → U2.16` | V3 nối VCC: từ đầu trong của chân 4 chui dưới thân SOIC (phía dưới chỗ cặp USB kết thúc), ra khỏi gầm chip ở đầu dưới, gặp pad tụ 100n TRƯỚC rồi mới vào chân 16. Không via, tụ không treo sau chân. Đoạn dọc dưới thân chip đứng giữa đầu pad cột W và via GND của chân 1, 0.85 mm mỗi bên (trước lần soát thứ tám: cách đầu pad cột W 0.45 mm, phía kia trống). |
| GND | via, không track | — | `C4.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R2.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R1.2 → [8.15, 12.7]` | Via GND của CC1 ở phía dưới pad, lệch 0.25 mm về W: cách pad chân 8 của CH340C 0.35 mm, cách track D- 0.575 mm. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.41, CC1 ×1.02, CC2 ×1.0, USB_DP ×1.32, USB_DN ×1.54, +3V3 ×1.6, UART_TX ×1.24, UART_RX ×1.24.

Cặp vi sai USB_DP/USB_DN: 14.08 mm / 14.42 mm, lệch 0.34 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 9.13 mm = 63.3 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 5.2894 mm trên 14.4165 mm, skew -0.3394 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.63): net +3V3: track 31.0 mm so với cây ngắn nhất 19.4 mm (x1.60).
- **R_DETOUR** (−0.51): net USB_DN: track 14.4 mm so với cây ngắn nhất 9.3 mm (x1.54).
- **R_DETOUR** (−0.22): net +5V: track 19.5 mm so với cây ngắn nhất 13.8 mm (x1.41).
- **R_DETOUR** (−0.03): net USB_DP: track 14.1 mm so với cây ngắn nhất 10.7 mm (x1.32).

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C: chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
