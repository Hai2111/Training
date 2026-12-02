# T08 header_3v3_in_decouple — thiết kế tham chiếu

> Header 3V3 vào, bulk + decoupling gần đầu vào

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 8.8 x 7.0 mm = 61.6 mm² (dataset gợi ý 100 mm²; tổng courtyard 32.5 mm²) |
| Track / via | 9 đoạn, 12.5 mm / 1 via ({'gnd': 1}) |
| Giao cắt ratsnest / HPWL | 0 / 12.0 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 8 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `6583d4405315bf64…`, chạy 2026-12-02T06:21:32Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 62 mm2 (gợi ý 100).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 3V3 | 1.9, 2.5 | 0° | Cạnh W. |
| C1 | C_0805 10u | 4.9, 3.45 | -90° | Tụ bulk sát chân vào, pad 1 trên đường nguồn; khe 1.43 mm. |
| C2 | C_0603 100n | 7.4, 3.275 | -90° | Tụ 100n tiếp sau trên cùng đường nguồn. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | bulk | J1.1 | 1.43 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `J1.1 → C1.1 → C2.1` | Thẳng qua hai pad tụ. |
| GND | F.Cu | 0.5 | `C1.2 → z:J1.2` | Về chân GND của header: ra khỏi pad theo trục pad, một đoạn chéo 0.64 mm giữa khe, thẳng vào chân header. |
| GND | F.Cu | 0.4 | `C2.2 → z:C1.2` | Hai pad GND nối nhau; pad 0603 và 0805 lệch nhau 0.35 mm, đoạn chéo nằm giữa khe 1.3 mm giữa hai pad. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.0.

## Chưa kiểm chứng

- Topology T08 không có tải: +3V3 chỉ tới hai tụ.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
