# T09 ldo_ams1117 — thiết kế tham chiếu

> AMS1117 5V->3V3 với tụ vào/ra

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 15.35 x 9.4 mm = 144.3 mm² (dataset gợi ý 100 mm²; tổng courtyard 98.2 mm²) |
| Track / via | 10 đoạn, 22.4 mm / 1 via ({'gnd': 1}) |
| Giao cắt ratsnest / HPWL | 0 / 26.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 12 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `b52eb755f87435a6…`, chạy 2026-12-02T07:33:51Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: Gợi ý 10x10 không khả thi: tổng courtyard 98–102 mm2 trên 100 mm2 board. 15.35x9.4 giữ được 0.5 mm quanh courtyard.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 5V | 1.9, 6.4 | 180° | Cạnh W, xoay 180° để +5V (chân 1) ở dưới, GND (chân 2) ở trên: trùng thứ tự VIN dưới / GND trên của ba chân SOT-223. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 10.65, 4.1 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C1 | C_0805 10u | 4.75, 7.35 | -90° | Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm. |
| C2 | C_0805 22u | 4.75, 3.15 | 90° | Tụ ra: pad 1 cùng tung độ chân VOUT, pad GND cùng phía chân GND; khe 1.03 mm (tham chiếu 0.93): đủ chỗ để đoạn chéo 0.4 mm của đường GND rộng 0.6 mm nằm gọn giữa hai mép pad. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | ldo_cap | U1.3 | 1.03 mm | 2.0 / 4.0 mm | 2.75 mm |
| C2 | ldo_cap | U1.2 | 1.03 mm | 2.0 / 4.0 mm | 2.75 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.8 | `C2.1 → U1.2#1 → U1.2#2` | Tụ ra -> chân VOUT -> tab; đoạn dưới thân cũng là đồng tản nhiệt. |
| GND | F.Cu | 0.6 | `U1.1 → z:C2.2` | Chân GND về pad GND của tụ ra: thẳng ra khỏi pad chân IC, một đoạn chéo 0.4 mm giữa khe (bước chân SOT-223 2.3 mm, bước pad 0805 1.9 mm), rồi thẳng vào pad tụ theo trục pad. |
| GND | F.Cu | 0.6 | `C1.2 → x=6.050000000000001 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.8 | `J1.1 → C1.1 → U1.3` | Đường vào thẳng, 0.8 mm (IPC-2221: ~2 A ở 10 °C, lớp ngoài 35 µm). |
| GND | F.Cu | 0.6 | `C2.2 → s:J1.2` | Về chân GND của header: ra khỏi pad tụ theo trục pad, rồi chéo vào chân tròn xuyên lỗ. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.6 mm | 1.65 A |
| 0.8 mm | 2.03 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.0, +3V3 ×1.0.

## Chưa kiểm chứng

- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Topology T09 không có connector cho +3V3: rail ra chỉ nối tới tụ C2.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
