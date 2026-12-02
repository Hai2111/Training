# T34 npn_buzzer — thiết kế tham chiếu

> NPN MMBT3904 lái buzzer + diode dập

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 23.9 x 12.75 mm = 304.7 mm² (dataset gợi ý 225 mm²; tổng courtyard 190.2 mm²) |
| Track / via | 13 đoạn, 41.0 mm / 0 via ({}) |
| Giao cắt ratsnest / HPWL | 1 / 42.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `53fb70b237a4fdb4…`, chạy 2026-12-01T09:37:21Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 305 mm2: buzzer đường kính 12 mm quyết định; gợi ý 15x15 không chứa nổi (courtyard 234 mm2).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_3 IN | 1.9, 2.5 | 0° | Cạnh W. |
| R1 | R_0603 1k | 5.2, 5.04 | 0° | R base thẳng hàng với chân điều khiển; khe 0.6 mm. |
| Q1 | MMBT3904 MMBT3904 | 8.7, 5.99 | 0° | B và E quay về phía tín hiệu, C quay về buzzer. |
| D1 | SS14 SS14 | 8.0, 2.2 | 0° | Diode dập song song buzzer: anode ngay trên chân C, cathode nhận +5V thẳng từ header. |
| BZ1 | BUZZER Buzzer | 21.3, 6.35 | 180° | Cạnh E; chân - quay về transistor. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| D1 | other | Q1.3 | 2.59 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| BUZ_CTRL | F.Cu | 0.25 | `J1.2 → R1.1` | Thẳng. |
| BUZ_B | F.Cu | 0.25 | `R1.2 → Q1.1` | Thẳng, 1.7 mm. |
| BUZ_N | F.Cu | 0.5 | `Q1.3 → s:BZ1.2` | C thẳng sang chân - của buzzer. |
| BUZ_N | F.Cu | 0.5 | `Q1.3 → s:D1.2` | C lên thẳng anode của diode dập: vòng dập ngắn. |
| +5V | F.Cu | 0.5 | `J1.1 → s:D1.1` | +5V thẳng vào cathode. |
| +5V | F.Cu | 0.5 | `D1.1 → ne 1.5 → x=15.65 → d:BZ1.1` | Từ cathode vòng phía trên anode rồi sang chân + của buzzer, đi dưới thân buzzer. |
| GND | F.Cu | 0.5 | `Q1.2 → s:J1.3` | E về chân GND của header. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.13, BUZ_CTRL ×1.0, BUZ_B ×1.0, BUZ_N ×1.03.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
