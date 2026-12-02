# T14 usbc_ap2112k — thiết kế tham chiếu

> USB-C -> AP2112K 3V3

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.8 · bố trí 100.0 · đi dây 99.7 |
| Board | 13.0 x 17.0 mm = 221.0 mm² (dataset gợi ý 225 mm²; tổng courtyard 136.5 mm²) |
| Track / via | 34 đoạn, 38.3 mm / 4 via ({'gnd': 4}) |
| Giao cắt ratsnest / HPWL | 0 / 41.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `34537d3b79d746a7…`, chạy 2026-12-02T05:34:59Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 221 mm2 (gợi ý 225). Khối USB-C của T01 ở trên, khối LDO của T10 xếp ngang ngay dưới: hai khối giữ nguyên hình học đã kiểm chứng.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Như T01: miệng ra cạnh N, mặt trước thân trùng mép board. |
| R2 | R_0603 5.1k | 5.55, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2; lệch 0.8 mm về E để nhường cột VBUS cho tụ bulk. |
| R1 | R_0603 5.1k | 7.45, 10.45 | -90° | Như T01: CC1, khe 0.8 mm. |
| C1 | C_0805 10u | 3.1, 9.95 | 180° | Tụ bulk nằm ngang ngay dưới pad VBUS trái: pad 1 nằm TRÊN đường VBUS đi xuống (khe 0.8 mm tới pad connector), pad GND quay ra mép W. |
| C2 | C_0603 1u | 5.6, 14.375 | -90° | Tụ vào của LDO nằm trên đường +5V đi xuống từ khối USB, pad 1 cùng tung độ chân VIN (y=13.6), khe 0.83 mm. |
| U1 | AP2112K-3.3 AP2112K-3.3 | 8.7, 14.55 | 0° | Như T10: VIN/GND/EN quay về phía nguồn vào (W), VOUT quay về tụ ra (E). |
| C3 | C_0603 1u | 11.8, 14.375 | -90° | Tụ ra cùng tung độ chân VOUT, khe 0.83 mm. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.82 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A9 | 0.8 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U1.1 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |
| C3 | ldo_cap | U1.5 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| CC2 | F.Cu | 0.25 | `J1.B5 → s:R2.1` | Như T01. |
| CC1 | F.Cu | 0.25 | `J1.A5 → s:R1.1` | Như T01. |
| +5V | F.Cu | 0.4 | `J1.A9 → C1.1 → y=10.25 → se 0.2 → x=8.75 → ne 0.2 → J1.A4` | Pad VBUS trái thẳng xuống, đi XUYÊN QUA pad tụ bulk, rồi nối sang pad VBUS phải bằng tuyến chui dưới thân hai điện trở CC: không via, không nhánh cụt vào tụ. |
| +5V | F.Cu | 0.5 | `[4.05, 10.25] → y=13.1 → se 0.5 → C2.1 → U1.1` | +5V xuống khối LDO đi giữa C1 và R2 (0.28 mm tới pad GND của R2), qua pad tụ vào rồi mới tới chân VIN. |
| +5V | F.Cu | 0.4 | `U1.1 → x=8.4 → se 0.3 → y=15.2 → sw 0.3 → U1.3` | Như T10: EN nối VIN dưới thân SOT-23-5. |
| +3V3 | F.Cu | 0.5 | `U1.5 → C3.1` | Như T10. |
| GND | F.Cu | 0.4 | `U1.2 → x=6.6 → d:C2.2` | Như T10: chân GND về pad GND của tụ vào. |
| GND | F.Cu | 0.5 | `C2.2 → s 1.05 → via` | Via hồi của tụ vào. |
| GND | F.Cu | 0.5 | `C3.2 → s 1.05 → via` | Via hồi của tụ ra. |
| GND | F.Cu | 0.4 | `R2.2 → x=6.5 → via → layer=F.Cu → R1.2` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe 0.95 mm giữa hai pad: via không đè lên pad nào. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.25 → via` | Via hồi của tụ bulk, ngay dưới pad GND. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3 → J1.SH#3` | Như T01. Kết thúc ở tâm chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1 → J1.SH#1` | Như T01. Kết thúc ở tâm chân vỏ. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu không có track tín hiệu nên là mặt hồi liền. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.37, CC1 ×1.05, CC2 ×1.08, +3V3 ×1.0.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.3): net +5V: track 20.6 mm so với cây ngắn nhất 15.0 mm (x1.37).

- R_DETOUR trên +5V: như T01, tuyến nối hai pad VBUS vòng dưới R2/R1.

## Chưa kiểm chứng

- Tuyến VBUS 0.4 mm chạy dưới thân R1/R2 (0603), như T01.
- Topology T14 không có connector cho +3V3.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
