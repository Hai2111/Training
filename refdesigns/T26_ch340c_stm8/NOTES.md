# T26 ch340c_stm8 — thiết kế tham chiếu

> CH340C nối chéo UART với STM8, 1k chống tranh chấp với header ngoài

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 95.9 · bố trí 100.0 · đi dây 92.6 |
| Board | 17.1 x 33.7 mm = 576.3 mm² (dataset gợi ý 900 mm²; tổng courtyard 316.0 mm²) |
| Track / via | 89 đoạn, 167.7 mm / 10 via ({'sensitive': 1, 'gnd': 9}) |
| Giao cắt ratsnest / HPWL | 4 / 166.9 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: acute_branch 1 |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `768ff4f0113e6767…`, chạy 2026-12-02T05:34:14Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 576 mm2 (gợi ý 900). Xếp dọc: USB-C, CH340C, STM8; UART và +5V đi xuống dọc cạnh W, header SWIM ở cạnh E.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.6, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 5.85, 10.45 | -90° | CC2: thẳng dưới pad B5, khe 0.8 mm. |
| R1 | R_0603 5.1k | 8.55, 10.45 | -90° | CC1: lệch 0.3 mm khỏi pad A5 để nhường làn cho D-; khe 0.8 mm. |
| C1 | C_0805 10u | 3.7, 10.7 | -90° | Tụ bulk dưới pad VBUS trái. |
| U1 | CH340C CH340C | 7.85, 17.7 | 0° | CH340C ngay dưới connector: cặp D+/D- đi thẳng xuống, chui dưới thân SOIC và rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 3.25, 17.84 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| C3 | C_0603 100n | 10.825, 11.6 | 0° | Tụ 100n của VCC nằm ngay trên đường +5V từ pad VBUS phải xuống chân 16. |
| D1 | TVS_0402 TVS 5V | 11.4, 9.9 | -90° | TVS: cathode cách pad VBUS phải 1.0 mm, anode quay xuống. |
| R4 | R_0603 1k | 2.525, 14.525 | 180° | R 1k của TXD ngay trước chân 2, thẳng hàng, khe 0.65 mm. |
| R5 | R_0603 1k | 3.3, 22.825 | 90° | R 1k của PD5_TX nằm ở chỗ hai đường UART rẽ sang STM8: pad 2 là điểm cuối của CH_RX, pad 1 đi tiếp tới chân 2; đường UART_RX chui giữa hai pad của nó. |
| U2 | STM8S003F3 STM8S003F3P6 | 7.0, 27.85 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C4 | C_0603 1u | 2.25, 28.85 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ngang chân VCAP (khe 0.68 mm), pad GND ngang chân VSS. Tham chiếu TLDR STM8S003: 2.68 mm. |
| C5 | C_0603 100n | 2.25, 31.85 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên chân 9 (khe 0.74 mm; tham chiếu 1.34). |
| R3 | R_0603 10k | 1.65, 25.95 | 0° | R kéo NRST: pad 2 quay về chân 4 (khe 0.58 mm). |
| J2 | HDR_4 SWIM | 15.2, 31.75 | 180° | Cạnh E, xoay 180°: +5V ở dưới cùng (đến từ phía nam chip), rồi SWIM, NRST, GND lên trên. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 1.01 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 0.93 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.68 mm | 1.5 / 3.0 mm | 2.12 mm |
| C3 | decoupling | U1.16 | 0.88 mm | 1.5 / 3.0 mm | 1.77 mm |
| C4 | decoupling | U2.8 | 0.68 mm | 1.5 / 3.0 mm | 1.95 mm |
| C5 | decoupling | U2.9 | 0.74 mm | 1.5 / 3.0 mm | 2.28 mm |
| R3 | other | U2.4 | 0.58 mm | 3.0 / 6.0 mm |  |
| R4 | other | U1.2 | 0.65 mm | 3.0 / 6.0 mm |  |
| R5 | other | U2.2 | 1.33 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=7.6499999999999995 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `J1.A7 → y=8.7 → se 0.2 → x=8.15 → ne 0.2 → J1.B7` | Hai pad D- nối bằng chữ U phía nam; hai chữ U lồng nhau thay cho cặp via. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=18.035 → sw 0.3 → U1.5` | D+ thẳng xuống dưới thân chip rồi rẽ vào chân 5. |
| USB_DN | F.Cu | 0.25 | `[7.6, 8.9] → y=19.305 → sw 0.3 → U1.6` | D- song song D+ cách 0.75 mm, rẽ vào chân 6. |
| CC2 | F.Cu | 0.25 | `J1.B5 → R2.1` | Thẳng. |
| CC1 | F.Cu | 0.25 | `J1.A5 → s:R1.1` | Thẳng rồi chéo 0.3 mm. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | F.Cu | 0.4 | `U1.1 → x=3.8 → via` | Chân GND của CH340C. |
| GND | F.Cu | 0.4 | `C2.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `R2.2 → x=4.85 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `R1.2 → s 0.975 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.5 | `C1.2 → x=2.4499999999999993 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3 → J1.SH#3` | Pad GND trái sang chân vỏ, kết thúc ở tâm chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1 → J1.SH#1` | Pad GND phải sang chân vỏ, kết thúc ở tâm chân vỏ. |
| +5V | F.Cu | 0.35 | `J1.A9 → y=6.9 → ne 1.0 → x=9.049999999999999 → se 1.0 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector (như T24). |
| +5V | F.Cu | 0.4 | `J1.A9 → y=8.6 → d:C1.1` | Pad VBUS trái xuống tụ bulk. |
| +5V | F.Cu | 0.5 | `J1.A4 → C3.1 → s:U1.16` | Pad VBUS phải thẳng xuống pad tụ 100n rồi vào chân VCC. |
| GND | F.Cu | 0.4 | `C3.2 → x=12.6 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.3 | `D1.2 → e 0.9 → via` | Anode TVS xuống mặt GND. |
| +5V | F.Cu | 0.3 | `[10.05, 9.0] → d:D1.1` | Nhánh 1.5 mm sang cathode TVS. |
| +5V | F.Cu | 0.3 | `U2.9 → x=3.2 → w=0.4 → d:C5.1` | Cổ 0.3 mm tại pad TSSOP rồi mở ra 0.4 mm, chéo 45° vào đúng tâm pad tụ. |
| +5V | F.Cu | 0.4 | `R3.1 → [0.825, 30.675] → [1.225, 31.075] → C5.1` | Nhánh nối pad 1 của R kéo NRST với pad tụ VDD, đi ngoài hai tụ. |
| VCAP | F.Cu | 0.25 | `U2.8 → s:C4.1` | 1.9 mm, không nhánh, không via. |
| GND | F.Cu | 0.25 | `U2.7 → x=3.0 → d:C4.2` | VSS về thẳng pad GND của tụ VCAP. |
| GND | F.Cu | 0.3 | `U2.7 → x=5.8 → via` | Via GND dưới thân chip: VSS xuống mặt B.Cu ngay tại chân. |
| GND | F.Cu | 0.4 | `C5.2 → x=1.1500000000000004 → via` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U2.4 → x=3.25 → d:R3.2` | Chân 4 sang R kéo, 1.5 mm. |
| +5V | F.Cu | 0.4 | `C1.1 → [1.225, 9.75] → [0.825, 10.15] → R3.1` | +5V cho STM8 đi từ tụ bulk xuống làn ngoài cùng dọc cạnh W, tới pad 1 của R kéo NRST rồi theo nhánh của khối STM8 xuống tụ VDD. |
| CH_TX | F.Cu | 0.25 | `U1.2 → R4.1` | Thẳng, 0.65 mm. |
| UART_RX | F.Cu | 0.25 | `R4.2 → [1.7, 22.425] → [2.1, 22.825] → [5.6, 22.825] → [6.0, 23.225] → [6.0, 25.825] → [5.6, 26.225] → U2.3` | Sau R4 đi xuống làn giữa, rẽ sang E chui giữa hai pad của R5, vào dưới thân TSSOP từ đầu trên rồi rẽ vào đầu trong của chân 3 (PD6_RX). |
| CH_RX | F.Cu | 0.25 | `U1.3 → x=2.6499999999999995 → sw 0.4 → y=21.6 → se 0.4 → R5.2` | RXD xuống làn trong, kết thúc ở pad 2 của R5. |
| UART_TX | F.Cu | 0.25 | `R5.1 → [5.1, 23.65] → [5.5, 24.05] → [5.5, 25.175] → [5.1, 25.575] → U2.2` | Từ pad 1 của R5 vào dưới thân TSSOP, rẽ vào đầu trong của chân 2 (PD5_TX). Nhờ R5 vắt ngang, hai net UART đổi chỗ mà không cần via. |
| +5V | F.Cu | 0.4 | `C5.1 → se 0.675 → x=J2.1` | +5V sang header SWIM vòng dưới chip, lấy từ pad tụ VDD. |
| SWIM | F.Cu | 0.25 | `U2.18 → x=10.9 → d:J2.2` | Ra khỏi hàng pad rồi gập 45° xuống header. |
| NRST | F.Cu | 0.25 | `U2.4 → x=5.5 → via → s:J2.3` | Hai làn dưới thân chip đã dùng cho UART và phía nam dùng cho +5V: NRST xuống B.Cu bằng một via dưới thân chip và đi thẳng tới chân xuyên lỗ của header (không cần via thứ hai). |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.2, CC1 ×1.05, CC2 ×1.0, USB_DP ×1.29, USB_DN ×1.22, V3 ×1.0, VCAP ×1.03, NRST ×1.02, SWIM ×1.08, CH_TX ×1.0, UART_RX ×1.44, UART_TX ×2.39, CH_RX ×1.51.

Cặp vi sai USB_DP/USB_DN: 15.09 mm / 15.93 mm, lệch 0.83 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−3): 1 via trên net tín hiệu, 0 via trên net nguồn.
- **R_POWER_WIDTH** (−2.53): net nguồn +5V: 9.8 mm track hẹp hơn 0.4 mm.
- **R_DETOUR** (−1.4): net UART_TX: track 5.0 mm so với cây ngắn nhất 2.1 mm (x2.39).
- **R_DETOUR** (−0.28): net CH_RX: track 9.9 mm so với cây ngắn nhất 6.5 mm (x1.51).
- **R_DETOUR** (−0.17): net UART_RX: track 17.2 mm so với cây ngắn nhất 12.0 mm (x1.44).

- Một via tín hiệu trên NRST.
- R5 cách chân PD5_TX khoảng 1.2 mm theo khe hở nhưng đường đồng dài 5 mm vì đi qua làn dưới thân chip.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến VBUS 0.35 mm): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
