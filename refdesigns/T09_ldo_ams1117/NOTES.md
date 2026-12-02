# T09 ldo_ams1117 — thiết kế tham chiếu

> AMS1117 5V->3V3 với tụ vào/ra

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 15.0 x 9.4 mm = 141.0 mm² (dataset gợi ý 100 mm²; tổng courtyard 98.2 mm²) |
| Track / via | 9 đoạn, 21.4 mm / 1 via ({'gnd': 1}) |
| Giao cắt ratsnest / HPWL | 0 / 25.7 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `439128f2c00e3a73…`, chạy 2026-12-01T04:31:25Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: Gợi ý 10x10 không khả thi: tổng courtyard 98–102 mm2 trên 100 mm2 board. 15x9.4 giữ được 0.5 mm quanh courtyard.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 5V | 1.9, 6.4 | 180° | Cạnh W, xoay 180° để +5V (chân 1) ở dưới, GND (chân 2) ở trên: trùng thứ tự VIN dưới / GND trên của SOT-223, không net nào bắt chéo. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 10.3, 4.1 | 0° | Ba chân quay về phía header; tab (VOUT) quay ra cạnh E. |
| C1 | C_0805 10u | 4.75, 7.35 | -90° | Tụ vào 10u nằm trên đường +5V, pad 1 cùng tung độ chân VIN (y=6.4); khe 0.68 mm. |
| C2 | C_0805 22u | 4.75, 3.15 | 90° | Tụ ra 22u: pad 1 cùng tung độ chân VOUT (y=4.1), pad GND quay lên cùng phía chân GND của IC. Khe 0.68 mm (tham chiếu HeyPCB: 0.93). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | ldo_cap | U1.3 | 0.68 mm | 2.0 / 4.0 mm | 2.4 mm |
| C2 | ldo_cap | U1.2 | 0.68 mm | 2.0 / 4.0 mm | 2.4 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.8 | `J1.1 → C1.1 → U1.3` | Đường vào thẳng, 0.8 mm (IPC-2221: ~2 A ở 10 °C, lớp ngoài 35 µm). |
| +3V3 | F.Cu | 0.8 | `C2.1 → U1.2#1 → U1.2#2` | Tụ ra -> chân VOUT -> tab: chân 2 và tab phải nối nhau trên board; đoạn dưới thân SOT-223 cũng là đồng tản nhiệt. |
| GND | F.Cu | 0.6 | `U1.1 → s:C2.2` | Chân GND/ADJ về pad GND của tụ ra. |
| GND | F.Cu | 0.6 | `C2.2 → s:J1.2` | Về chân GND của header. |
| GND | F.Cu | 0.6 | `C1.2 → x=6.05 → via` | Via hồi của tụ vào xuống mặt B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu không có track tín hiệu nên là mặt hồi liền. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.6 mm | 1.65 A |
| 0.8 mm | 2.03 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.0, +3V3 ×1.0.

## Chưa kiểm chứng

- Tản nhiệt AMS1117: tab chỉ có pad của nó cộng đoạn track 0.8 mm dưới thân. Với (5 − 3.3) V × I, ví dụ 0.3 A là 0.51 W; nhiệt trở thật trên diện tích đồng này chưa tính và chưa đo.
- Topology T09 không có connector cho +3V3: rail ra chỉ nối tới tụ C2.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
