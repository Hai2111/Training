# T07 ferrite_pi_filter — thiết kế tham chiếu

> Lọc pi C-FB-C từ +5V sang +5V_F, có header vào/ra

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 15.8 x 7.0 mm = 110.6 mm² (dataset gợi ý 225 mm²; tổng courtyard 60.8 mm²) |
| Track / via | 12 đoạn, 19.1 mm / 2 via ({'gnd': 2}) |
| Giao cắt ratsnest / HPWL | 0 / 23.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 12 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `25f0ea5143ac96ef…`, chạy 2026-12-02T06:21:26Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 111 mm2 (gợi ý 225). Một hàng thẳng: vào, C, FB, C, ra.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 IN | 1.9, 2.5 | 0° | Cạnh W. |
| C1 | C_0805 10u | 4.9, 3.45 | -90° | Tụ đầu vào của bộ lọc pi, pad 1 nằm trên đường nguồn. |
| FB1 | FB_0603 600R@100MHz | 7.9, 2.5 | 0° | Ferrite nối tiếp, thẳng hàng với hai chân nguồn. |
| C2 | C_0805 10u | 10.9, 3.45 | -90° | Tụ đầu ra của bộ lọc pi. |
| J2 | HDR_2 OUT | 13.9, 2.5 | 0° | Cạnh E, cùng tung độ với J1. |

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C1.1 → FB1.1` | Thẳng: header -> pad tụ -> ferrite. |
| +5V_F | F.Cu | 0.5 | `FB1.2 → C2.1 → J2.1` | Thẳng: ferrite -> pad tụ -> header ra. |
| GND | F.Cu | 0.5 | `C1.2 → z:J1.2` | Tụ vào về GND của header vào: ra khỏi pad theo trục pad, một đoạn chéo 0.64 mm giữa khe, thẳng vào chân header. |
| GND | F.Cu | 0.5 | `C2.2 → z:J2.2` | Tụ ra về GND của header ra, đối xứng. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.5 | `C2.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.0, +5V_F ×1.0.

## Chưa kiểm chứng

- GND hai phía bộ lọc chung một mặt đồng: tách nhiễu vi sai, không tách nhiễu đồng pha.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
