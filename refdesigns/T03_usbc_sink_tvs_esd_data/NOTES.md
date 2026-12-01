# T03 usbc_sink_tvs_esd_data — thiết kế tham chiếu

> USB-C sink + TVS + ESD array cho D+/D-

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 93.8 · bố trí 100.0 · đi dây 88.8 |
| Board | 12.8 x 15.3 mm = 195.8 mm² (dataset gợi ý 225 mm²; tổng courtyard 130.4 mm²) |
| Track / via | 45 đoạn, 46.8 mm / 7 via ({'gnd': 5, 'power': 2}) |
| Giao cắt ratsnest / HPWL | 4 / 51.9 mm |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `74490b6d43b4a187…`, chạy 2026-12-01T09:57:05Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 193 mm2 (gợi ý 225).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.2, 3.65 | 180° | Miệng USB-C ra cạnh N. Sau khi xoay 180°, hàng pad từ W sang E: GND, VBUS, CC2, SBU1, D+, D-, D+, D-, CC1, SBU2, VBUS, GND. |
| U1 | USBLC6-2SC6 USBLC6-2SC6 | 6.3, 12.2 | 90° | IC ESD xuyên dòng ngay dưới connector (khe 1.98 mm tới pad D+; tham chiếu 1.66–2.70): hàng trên là chân 6 (D+), 5 (VBUS), 4 (D-), khớp thứ tự D+ W / D- E của connector. |
| R2 | R_0603 5.1k | 3.85, 10.875 | -90° | CC2 ở bên trái IC ESD; khe 1.23 mm. |
| R1 | R_0603 5.1k | 8.75, 10.9 | -90° | CC1 ở bên phải IC ESD; khe 1.42 mm. |
| D1 | TVS_0402 TVS 5V | 10.0, 9.9 | -90° | TVS: cathode nằm trên nhánh VBUS đi ra, khe 1.0 mm tới pad VBUS phải. |
| C1 | C_0805 10u | 11.55, 10.7 | -90° | Tụ bulk ở cuối nhánh VBUS, sau TVS. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 1.43 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 1.23 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 1.01 mm | 2.0 / 4.0 mm |  |
| U1 | esd | J1.B6 | 1.98 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A4 | 2.05 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=6.25 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `J1.A7 → y=8.7 → se 0.2 → x=6.75 → ne 0.2 → J1.B7` | Hai pad D- nối bằng chữ U phía nam; hai chữ U lồng nhau thay cho cặp via. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → s:U1.6 → U1.1` | D+ thẳng xuống chân 6, đi tiếp dưới thân IC sang chân 1 (xuyên dòng). |
| USB_DN | F.Cu | 0.25 | `J1.B7 → y=8.95 → se 0.3 → U1.4 → U1.3` | D- lệch 0.3 mm sang E rồi xuống chân 4, đi tiếp dưới thân IC sang chân 3. |
| CC2 | F.Cu | 0.25 | `J1.B5 → y=8.9 → d:R2.1` | Xuống rồi chéo sang điện trở bên trái. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → d:R1.1` | Xuống rồi chéo sang điện trở bên phải. |
| VBUS | F.Cu | 0.35 | `J1.A9 → y=6.9 → ne 1.0 → x=7.65 → se 1.0 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị (như T24). |
| VBUS | F.Cu | 0.4 | `J1.A4 → y=9.0 → s:D1.1 → s:C1.1` | Nhánh VBUS ra phía E: pad TVS rồi pad tụ bulk. |
| VBUS | F.Cu | 0.4 | `[8.65, 9.0] → via → s:6.3,9.95 → via → layer=F.Cu → U1.5` | Chân VBUS của IC ESD nằm giữa D+ và D-: không có đường cùng lớp, phải nhảy 2.5 mm qua B.Cu bằng hai via. |
| GND | F.Cu | 0.3 | `U1.2 → s 1.1625 → via` | Chân GND của IC ESD: via ngay dưới pad, giữa hai đường dữ liệu đi ra. |
| GND | F.Cu | 0.3 | `D1.2 → s 0.9 → via` | Anode TVS xuống mặt GND. |
| GND | F.Cu | 0.4 | `R2.2 → s 0.975 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `R1.2 → s 0.975 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3` | Pad GND trái sang chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1` | Pad GND phải sang chân vỏ. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.35 mm | 1.12 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VBUS ×1.3, CC1 ×1.08, CC2 ×1.07, USB_DP ×1.33, USB_DN ×1.34.

Cặp vi sai USB_DP/USB_DN: 8.84 mm / 8.94 mm, lệch 0.1 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.

## Điểm bị trừ và lý do chấp nhận

- **R_POWER_WIDTH** (−6.98): net nguồn VBUS: 7.3 mm track hẹp hơn 0.4 mm.
- **R_VIA** (−4): 0 via trên net tín hiệu, 2 via trên net nguồn.
- **R_DETOUR** (−0.15): net USB_DN: track 8.9 mm so với cây ngắn nhất 6.7 mm (x1.34).
- **R_DETOUR** (−0.1): net USB_DP: track 8.8 mm so với cây ngắn nhất 6.6 mm (x1.33).
- **R_DETOUR** (−0.01): net VBUS: track 15.7 mm so với cây ngắn nhất 12.0 mm (x1.30).

- Hai via trên VBUS cho chân 5 của USBLC6: chân này bị kẹp giữa hai đường dữ liệu.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến VBUS 0.35 mm): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Topology T03 không có nơi nhận D+/D-: cặp dữ liệu kết thúc tại chân 1 và 3 của IC ESD.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
