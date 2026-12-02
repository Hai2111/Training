# T02 usbc_sink_tvs — thiết kế tham chiếu

> USB-C sink + TVS VBUS

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 13.0 x 13.0 mm = 169.0 mm² (dataset gợi ý 225 mm²; tổng courtyard 117.3 mm²) |
| Track / via | 22 đoạn, 24.6 mm / 2 via ({'gnd': 2}) |
| Giao cắt ratsnest / HPWL | 0 / 30.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `278b4859597ffb96…`, chạy 2026-12-02T05:30:46Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: Như T01 (13x13) cộng TVS ở góc phải dưới connector; gợi ý 15x15.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.55, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.8 mm về E để nhường cột VBUS cho tụ bulk. |
| R1 | R_0603 5.1k | 7.45, 10.45 | -90° | CC1: đối xứng với điện trở CC2 qua trục connector. |
| C1 | C_0805 10u | 3.1, 9.95 | 180° | Tụ bulk nằm ngang ngay dưới pad VBUS trái: pad 1 nằm TRÊN đường VBUS đi xuống (khe 0.8 mm tới pad connector), pad GND quay ra mép W. |
| D1 | TVS_0402 TVS 5V | 10.1, 9.6 | 0° | TVS ngay cạnh pad VBUS phải (khe 0.86 mm; tham chiếu IC ESD: 1.66–2.70 mm), anode quay ra chân vỏ. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.82 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 0.86 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 0.8 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| CC2 | F.Cu | 0.25 | `J1.B5 → s:R2.1` | Thẳng xuống rồi chéo 45° vào pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → s:R1.1` | Đối xứng CC2. |
| VBUS | F.Cu | 0.4 | `J1.A9 → C1.1 → y=10.25 → se 0.2 → x=8.75 → ne 0.2 → J1.A4` | Pad VBUS trái thẳng xuống, đi XUYÊN QUA pad tụ bulk, rồi nối sang pad VBUS phải bằng tuyến chui dưới thân hai điện trở CC (khe 0.85 mm giữa hai pad 0603): không via, không nhánh cụt vào tụ. |
| GND | F.Cu | 0.4 | `R2.2 → x=6.5 → via → layer=F.Cu → R1.2` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe 0.95 mm giữa hai pad: via không đè lên pad nào. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.25 → via` | Via hồi của tụ bulk, ngay dưới pad GND. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3 → J1.SH#3` | Pad GND trái sang chân vỏ xuyên lỗ (làm via), kết thúc ở tâm chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1 → J1.SH#1` | Pad GND phải sang chân vỏ, kết thúc ở tâm chân vỏ. |
| VBUS | F.Cu | 0.3 | `[8.95, 9.6] → D1.1` | Cathode vào tuyến VBUS, 0.5 mm. |
| GND | F.Cu | 0.3 | `D1.2 → d:J1.SH#1@0,0.615` | Anode lên thẳng chân vỏ xuyên lỗ theo trục của chân vỏ, nhập vào track GND của pad A1 ngay trong pad: đường xả ngắn nhất về vỏ connector. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VBUS ×1.18, CC1 ×1.05, CC2 ×1.08.

- R_DETOUR trên VBUS: tuyến nối hai pad VBUS vòng dưới điện trở CC, đổi lấy không via.

## Chưa kiểm chứng

- Tuyến VBUS 0.4 mm chạy dưới thân hai điện trở CC (0603): qua DRC, chưa kiểm với quy định lắp ráp của nhà sản xuất.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
