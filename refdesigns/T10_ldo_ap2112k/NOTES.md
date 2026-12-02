# T10 ldo_ap2112k — thiết kế tham chiếu

> AP2112K 5V->3V3, EN nối VIN

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 12.5 x 7.2 mm = 90.0 mm² (dataset gợi ý 100 mm²; tổng courtyard 42.6 mm²) |
| Track / via | 16 đoạn, 18.5 mm / 2 via ({'gnd': 2}) |
| Giao cắt ratsnest / HPWL | 0 / 19.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 13 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `0ffdc4e24a4e5a2d…`, chạy 2026-12-02T07:50:59Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 90 mm2 < 100 mm2 gợi ý. Dòng chảy một chiều W -> E: header, tụ vào, LDO, tụ ra.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 5V | 1.9, 2.55 | 0° | Cạnh W; chân 1 (+5V) đặt cùng tung độ y=2.55 với chân VIN của U1 để đường nguồn là một đoạn thẳng. |
| C1 | C_0603 1u | 4.7, 3.325 | -90° | Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm (tham chiếu 0.98): đủ chỗ để đoạn chéo 0.6 mm của đường GND nằm gọn giữa hai mép pad. |
| U1 | AP2112K-3.3 AP2112K-3.3 | 8.0, 3.5 | 0° | VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra. |
| C2 | C_0603 1u | 11.1, 3.325 | -90° | Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | ldo_cap | U1.1 | 1.03 mm | 2.0 / 4.0 mm | 2.16 mm |
| C2 | ldo_cap | U1.5 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.4 | `U1.1 → x=7.725 → se 0.275 → y=4.175 → sw 0.275 → U1.3` | EN nối VIN dưới thân SOT-23-5 (khe 0.95 mm) để không chắn chân GND khỏi tụ vào; mỗi đầu ra khỏi pad 0.2 mm thẳng (nửa bề rộng track) rồi mới vát. |
| GND | F.Cu | 0.4 | `U1.2 → z:C1.2` | Chân GND về pad GND của tụ vào: thẳng ra khỏi pad chân IC, một đoạn chéo 0.6 mm giữa khe (bước chân SOT-23 0.95 mm, bước pad 0603 1.55 mm), rồi thẳng vào pad tụ theo trục pad. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.5 | `U1.5 → C2.1` | VOUT thẳng vào tụ ra. |
| GND | F.Cu | 0.5 | `C2.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.5 | `J1.1 → C1.1 → U1.1` | Một đoạn thẳng 0.5 mm: header -> pad tụ -> VIN. |
| GND | F.Cu | 0.4 | `C1.2 → z:J1.2` | Đường hồi về chân GND của header (chân xuyên lỗ, nối luôn xuống mặt B.Cu): ra khỏi pad tụ theo trục pad, một đoạn chéo 0.99 mm giữa khe 1.48 mm, thẳng vào chân. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.28, +3V3 ×1.0.

## Chưa kiểm chứng

- Topology T10 không có connector cho +3V3: rail ra chỉ nối tới tụ C2.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
