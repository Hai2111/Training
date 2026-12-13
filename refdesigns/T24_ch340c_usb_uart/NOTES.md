# T24 ch340c_usb_uart — thiết kế tham chiếu

> USB-C -> CH340C -> header TX/RX

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.0 · bố trí 100.0 · đi dây 98.3 |
| Board | 14.35 x 28.75 mm = 412.6 mm² (dataset gợi ý 225 mm²; tổng courtyard 248.9 mm²) |
| Track / via | 51 đoạn, 90.2 mm / 10 via ({'gnd': 10}) |
| Giao cắt ratsnest / HPWL | 5 / 103.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 2 |
| Nối đất (`refkit/ground.py`) | 10 pad GND dán, 10 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 10 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.3 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.3 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 2/2 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 2/2 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 44.14 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 27.48 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn; cặp vi sai đang đi cặp: 0.0 / 15.82 mm có đồng khác net cách phía ngoài của cặp dưới 0.5 mm (đứng giữa hành lang), 0.0 mm bị dồn về một phía |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 10 via GND (6 cạnh pad GND, 0 via chắn, 4 via khâu) và 5 chân xuyên lỗ GND (3.64 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 4 pad có 0 via, 5 pad có 1 via, 1 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 63.8 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.22 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 15.2 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 97.4 mm track nguồn và cặp vi sai, 0.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 36.7 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 28 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `9dd4a8db0fe99d64…`, chạy 2026-12-04T03:21:19Z; kèm luật riêng `board.kicad_dru` SHA256 `4f0dfebd33ed2ab2…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: Gợi ý 15x15 không khả thi (tổng courtyard khoảng 250 mm2 > 225 mm2). Xếp dọc theo dòng tín hiệu N -> S: USB-C, CC/bulk, CH340C, connector UART; 413 mm2. Rộng hơn bản trước 0.85 mm: tâm chip dời sang trục của cặp D+/D-, và hai làn UART ở cạnh W cách nhau, cách tụ V3 và cách mép board 0.5 mm.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.85, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 5.8, 10.65 | -90° | CC2: lệch 0.3 mm về W so với pad B5, khe 1.0 mm tới pad connector. Lệch để cặp D+/D- đi giữa hai điện trở CC cách pad CC2 0.7 mm (đứng thẳng dưới pad B5 thì pad chỉ cách track D+ 0.4 mm, còn phía W của điện trở để trống). |
| R1 | R_0603 5.1k | 8.8, 10.65 | -90° | CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho cột nguồn dưới pad VBUS phải), cách track D- 0.6 mm; khe 1.0 mm tới pad connector: thấp hơn bản trước 0.2 mm để mép trên pad cách nhánh nối hai pad D- 0.5 mm (trước 0.3 mm). |
| U1 | CH340C CH340C | 7.35, 17.7 | 0° | CH340C ngay dưới connector, tâm chip nằm trên trục của cặp D+/D-: cặp đi thẳng xuống giữa kênh dưới thân SOIC, cách hai hàng pad như nhau, rồi rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 2.75, 17.84 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| C1 | C_0805 10u | 11.25, 9.92 | 0° | Tụ bulk nằm ngang ngay dưới pad VBUS phải: pad 1 đúng trục pad VBUS, nằm trên đường nguồn đi xuống (khe 0.78 mm), pad GND quay ra mép E. |
| C3 | C_0603 100n | 11.85, 14.03 | -90° | Tụ 100n của VCC đứng ngay ngoài đầu chân 16: pad 1 cùng tung độ chân 16 (khe 0.58 mm), pad GND quay xuống. Nguồn gặp pad tụ trước, rồi mới sang chân. |
| J2 | JST_PH_3 UART | 2.9, 25.35 | 0° | Cạnh S; thứ tự GND, TX, RX từ W sang E khớp với TXD (ngoài) / RXD (trong) đi xuống dọc cạnh W. Mép trên của pad cách hàng chân dưới của CH340C 2.03 mm: vừa đủ cho hai đoạn ngang của UART với ba khe 0.5 mm. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 1.01 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 1.01 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A4 | 0.78 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.67 mm | 1.5 / 3.0 mm | 2.12 mm |
| C3 | decoupling | U1.16 | 0.58 mm | 1.5 / 3.0 mm | 2.03 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.835 → x=9.145 → se 0.835 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. Đoạn ngang ở y = 5.675: cách chữ U của đường dữ liệu bên dưới 0.5 mm. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=7.8999999999999995 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `[7.6, 8.8] → x=8.4 → ne 0.2 → J1.B7` | Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.B6 và J1.A7; đường tâm: y=18.035; rồi USB_DP: sw 0.3 → U1.5 | USB_DN: y=19.305 → sw 0.3 → U1.6` | Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. Cặp nằm giữa kênh dưới thân chip, cách đầu pad của hai hàng chân 1.125 mm mỗi bên. D+ (track phía W) rẽ sang W vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6; mỗi đuôi chéo 0.3 mm rồi đi thẳng theo trục pad. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | via, không track | — | `U1.1 → x=3.3` | Chân GND của CH340C. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| CC2 | F.Cu | 0.25 | `J1.B5 → y=8.75 → sw 0.3 → R2.1` | Thẳng xuống qua khỏi hàng pad, chéo 0.3 mm về W sang cột điện trở (ra xa cặp D+/D-), 0.38 mm thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → sw 0.3 → R1.1` | Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm trên 0.4 mm: hai track rời hai pad kề nhau của connector), 0.38 mm thẳng vào pad theo trục pad. |
| GND | via, không track | — | `R2.2 → s 0.85` | Via GND của điện trở CC2 ngay dưới pad (khe 0.15 mm), phía trên chân 1 (GND) của CH340C. |
| GND | via, không track | — | `R1.2 → s 0.85` | Via GND của điện trở CC1 ngay dưới pad (khe 0.15 mm); cách pad chân 16 của CH340C 0.33 mm. |
| +5V | F.Cu | 0.4 | `C3.1 → U1.16` | Pad tụ 100n sang chân 16, 0.58 mm, vào đầu ngoài của pad đúng trục: nguồn -> tụ 100n -> chân VCC; tụ nằm trên đường, không treo sau chân. |
| GND | via, không track | — | `C3.2 → e 0.95` | Via hồi của tụ VCC ngay ngoài pad GND (khe 0.18 mm). |
| +5V | F.Cu | 0.5 | `J1.A4 → C1.1 → y=12.05 → se 0.3 → x=11.65 → se 0.2 → C3.1` | Cột nguồn: pad VBUS phải -> pad tụ bulk, mỗi pad được đi XUYÊN (vào mép trên, ra mép dưới, đúng trục); rồi vát 45° sang E, chạy ngang giữa tụ bulk và chân 16 (cách pad GND của tụ bulk 0.505 mm), vát 45° xuống pad tụ 100n và vào mép trên đúng trục. |
| GND | via, không track | — | `C1.2 → e 1.05` | Via hồi của tụ bulk ngay ngoài pad GND. |
| UART_TX | F.Cu | 0.25 | `U1.2 → x=1.2 → sw 0.3 → y=23.02 → se 0.8 → x=4.4 → se 0.5 → J2.2` | TXD ra phía W, xuống dọc cạnh W ở làn ngoài (cách mép board 0.775 mm), vòng trên chân GND của connector (khe 0.53 mm), chéo 0.5 mm rồi thẳng xuống chân 2. |
| UART_RX | F.Cu | 0.25 | `U1.3 → x=1.95 → sw 0.3 → y=22.27 → se 0.8 → x=6.2 → se 0.7 → J2.3` | RXD ở làn trong, cách làn TXD 0.5 mm và cách pad tụ V3 0.5 mm; đoạn ngang đi giữa hàng chân dưới của chip và đoạn ngang của TXD, cách mỗi bên 0.5 mm; chéo 0.7 mm rồi thẳng xuống chân 3. (Bản trước hai làn cách nhau 0.25 mm suốt 15 mm trong khi phía ngoài còn chỗ.) |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.31, CC1 ×1.05, CC2 ×1.05, USB_DP ×1.33, USB_DN ×1.24, V3 ×1.0, UART_TX ×1.65, UART_RX ×1.74.

Cặp vi sai USB_DP/USB_DN: 15.84 mm / 16.45 mm, lệch 0.6 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 10.34 mm = 62.9 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 6.1071 mm trên 16.4471 mm, skew -0.6022 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.91): net UART_RX: track 17.0 mm so với cây ngắn nhất 9.8 mm (x1.74).
- **R_DETOUR** (−0.73): net UART_TX: track 17.9 mm so với cây ngắn nhất 10.8 mm (x1.65).
- **R_DETOUR** (−0.07): net USB_DP: track 15.8 mm so với cây ngắn nhất 11.9 mm (x1.33).
- **R_DETOUR** (−0.03): net +5V: track 16.4 mm so với cây ngắn nhất 12.5 mm (x1.31).

- R_DETOUR trên UART_TX/RX: chân TXD/RXD ở phía trên cột trái còn connector UART ở cạnh S; hai track đi vòng mép W để không cắt cặp USB.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Cặp D+/D- rộng 0.25 mm, khe 0.25 mm trên board 2 lớp 1.6 mm: trở kháng vi sai ước lượng khoảng 150 Ω (IPC-2141), không phải 90 Ω của chuẩn USB, và chồng lớp này không cho phép kiểm soát nó. Đường dài 15 mm (trễ khoảng 0.1 ns) ngắn về điện so với cạnh 4–20 ns của USB full-speed nên dùng được cho CH340C; không dùng cho high-speed.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
