# T24 ch340c_usb_uart — thiết kế tham chiếu

> USB-C -> CH340C -> header TX/RX

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 95.5 · bố trí 100.0 · đi dây 91.8 |
| Board | 13.5 x 28.6 mm = 386.1 mm² (dataset gợi ý 225 mm²; tổng courtyard 248.9 mm²) |
| Track / via | 55 đoạn, 96.2 mm / 6 via ({'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 5 / 100.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `4352e4f5ac3fbb8c…`, chạy 2026-12-02T05:35:09Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: Gợi ý 15x15 không khả thi (tổng courtyard khoảng 250 mm2 > 225 mm2). Xếp dọc theo dòng tín hiệu N -> S: USB-C, CC/bulk, CH340C, connector UART; 386 mm2.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.0, 3.65 | 180° | Miệng ra cạnh N. Sau khi xoay 180°, hàng pad từ W sang E là GND, VBUS, CC2, SBU1, D+, D-, D+, D-, CC1, SBU2, VBUS, GND. |
| R2 | R_0603 5.1k | 5.25, 10.45 | -90° | CC2: thẳng dưới pad B5 (x=5.25), khe 0.8 mm. |
| R1 | R_0603 5.1k | 7.95, 10.45 | -90° | CC1: lệch 0.3 mm về phía W so với pad A5 để còn 0.78 mm tới đường +5V bên phải; khe 0.8 mm. |
| C1 | C_0805 10u | 3.1, 10.7 | -90° | Tụ bulk dưới pad VBUS trái. |
| U1 | CH340C CH340C | 7.25, 17.7 | 0° | Đặt thẳng dưới connector, KHÔNG xoay: cặp D+/D- đi thẳng xuống, chui dưới thân SOIC-16 và vào chân 5/6 từ đầu trong của pad. Chỉ cách này cho thứ tự D+ (W) / D- (E) của connector khớp với UD+ (trên) / UD- (dưới) mà không bắt chéo, không via. |
| C3 | C_0603 100n | 10.225, 11.6 | 0° | Tụ 100n của VCC: pad 1 nằm trên đường +5V đi xuống từ pad VBUS phải, cách chân 16 0.88 mm (tham chiếu ez-uart-adapter: 0.95). |
| C2 | C_0603 100n | 2.65, 17.84 | -90° | Tụ 100n của V3: pad 1 cùng tung độ chân 4, khe 0.68 mm (tham chiếu: 0.71); pad GND quay xuống để không chắn đường thoát của TXD/RXD ở phía trên. |
| J2 | JST_PH_3 UART | 2.9, 25.2 | 0° | Cạnh S; thứ tự GND, TX, RX từ W sang E khớp với TXD (ngoài) / RXD (trong) đi xuống dọc cạnh W. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A9 | 0.93 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.68 mm | 1.5 / 3.0 mm | 2.13 mm |
| C3 | decoupling | U1.16 | 0.88 mm | 1.5 / 3.0 mm | 1.77 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=7.05 → se 0.2 → J1.A6` | Hai pad D+ (B6, A6) nối nhau bằng chữ U phía BẮC hàng pad, dưới thân connector; pad D- ở giữa thoát về phía nam. Bản vẽ vùng cấm đồng của connector chưa được đối chiếu. |
| USB_DN | F.Cu | 0.25 | `J1.A7 → y=8.7 → se 0.2 → x=7.55 → ne 0.2 → J1.B7` | Hai pad D- (A7, B7) nối nhau bằng chữ U phía NAM hàng pad. Hai chữ U lồng nhau thay cho cặp via thường dùng. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=18.035 → sw 0.3 → U1.5` | D+ thẳng từ pad B6 xuống dưới thân CH340C rồi rẽ vào chân 5. 15.1 mm. |
| USB_DN | F.Cu | 0.25 | `[7.0, 8.9] → y=19.305 → sw 0.3 → U1.6` | D- từ đáy chữ U thẳng xuống, song song D+ cách 0.5 mm, rẽ vào chân 6. 15.9 mm: lệch 0.8 mm so với D+. |
| CC2 | F.Cu | 0.25 | `J1.B5 → R2.1` | Thẳng. |
| CC1 | F.Cu | 0.25 | `J1.A5 → s:R1.1` | Thẳng rồi chéo vào pad. |
| +5V | F.Cu | 0.35 | `J1.A9 → y=6.9 → ne 1.0 → x=8.45 → se 1.0 → J1.A4` | Nối hai pad VBUS: cặp D+/D- chiếm lối phía nam nên tuyến này đi phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị (0.27 mm tới lỗ). Phương án B.Cu cần 2 via và cắt mặt GND ngay dưới cặp USB. 0.35 mm là bề rộng lớn nhất còn đủ khoảng hở. |
| +5V | F.Cu | 0.4 | `J1.A9 → y=8.6 → d:C1.1` | Pad VBUS trái xuống tụ bulk. |
| +5V | F.Cu | 0.5 | `J1.A4 → C3.1 → s:U1.16` | Pad VBUS phải thẳng xuống pad tụ 100n rồi vào chân VCC. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Thẳng, 2.1 mm. |
| UART_TX | F.Cu | 0.25 | `U1.2 → x=1.45 → sw 0.3 → y=22.7 → se 1.0 → x=3.4 → d:J2.2` | TXD ra phía W, xuống dọc mép board, vòng trên chân GND của connector rồi vào chân 2. |
| UART_RX | F.Cu | 0.25 | `U1.3 → x=1.95 → sw 0.3 → y=22.4 → se 0.8 → x=4.9 → d:J2.3` | RXD song song phía trong TXD, cách 0.25 mm. |
| GND | F.Cu | 0.4 | `U1.1 → x=3.2 → via` | Chân GND của CH340C xuống mặt B.Cu ngay cạnh pad. |
| GND | F.Cu | 0.4 | `C2.2 → s 1.05 → via` | Via hồi của tụ V3. |
| GND | F.Cu | 0.4 | `C3.2 → x=12.0 → via` | Via hồi của tụ VCC. |
| GND | F.Cu | 0.4 | `R2.2 → x=4.25 → via` | Via GND của R2. |
| GND | F.Cu | 0.4 | `R1.2 → s 0.975 → via` | Via GND của R1. |
| GND | F.Cu | 0.5 | `C1.2 → x=1.85 → via` | Via hồi của tụ bulk. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3 → J1.SH#3` | Pad GND trái sang chân vỏ. Kết thúc ở tâm chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1 → J1.SH#1` | Pad GND phải sang chân vỏ. Kết thúc ở tâm chân vỏ. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu không có track tín hiệu nên là mặt hồi liền. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.35 mm | 1.12 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.22, CC1 ×1.05, CC2 ×1.0, USB_DP ×1.29, USB_DN ×1.22, V3 ×1.0, UART_TX ×1.54, UART_RX ×1.66.

Cặp vi sai USB_DP/USB_DN: 15.09 mm / 15.93 mm, lệch 0.83 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.

## Điểm bị trừ và lý do chấp nhận

- **R_POWER_WIDTH** (−6.92): net nguồn +5V: 7.3 mm track hẹp hơn 0.4 mm.
- **R_DETOUR** (−0.74): net UART_RX: track 16.0 mm so với cây ngắn nhất 9.6 mm (x1.66).
- **R_DETOUR** (−0.49): net UART_TX: track 16.4 mm so với cây ngắn nhất 10.7 mm (x1.54).

- R_POWER_WIDTH: tuyến nối hai pad VBUS dài 7.3 mm chỉ rộng 0.35 mm vì phải lách giữa hai lỗ định vị của connector; IPC-2221 cho ~1.1 A, CH340C tiêu thụ cỡ chục mA. Dòng chính vào chân VCC đi từ pad VBUS phải bằng track 0.5 mm, không qua tuyến này.
- R_DETOUR trên UART_TX/RX: chân TXD/RXD ở phía trên cột trái còn connector UART ở cạnh S; hai track đi vòng mép W để không cắt cặp USB.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U nối hai pad D+ và tuyến VBUS 0.35 mm): CHƯA đối chiếu với bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12. Nếu datasheet cấm, phải chuyển hai tuyến này sang B.Cu bằng via.
- Cặp D+/D- cách nhau 0.5 mm, không kiểm soát trở kháng (board 2 lớp 1.6 mm). Đủ cho USB full-speed của CH340C; không dùng cho high-speed.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
