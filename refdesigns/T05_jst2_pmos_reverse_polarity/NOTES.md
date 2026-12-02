# T05 jst2_pmos_reverse_polarity — thiết kế tham chiếu

> Chống ngược cực bằng P-MOS AO3401

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 13.0 x 7.8 mm = 101.4 mm² (dataset gợi ý 100 mm²; tổng courtyard 58.5 mm²) |
| Track / via | 7 đoạn, 14.9 mm / 1 via ({'gnd': 1}) |
| Giao cắt ratsnest / HPWL | 0 / 18.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 9 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `a69f76a4dbf416d0…`, chạy 2026-12-02T08:02:06Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 101 mm2 (gợi ý 100).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | JST_PH_2 PWR | 3.5, 2.7 | -90° | Cạnh W; VIN ở trên. |
| Q1 | AO3401A AO3401A | 8.0, 2.7 | 180° | P-MOS chống ngược: xoay 180° để D quay về nguồn vào, S và G quay về phía tải. |
| C1 | C_0805 10u | 11.5, 2.7 | -90° | Tụ sau MOSFET, pad 1 cùng tung độ chân S; khe 1.1 mm. |
| R1 | R_0603 10k | 8.9375, 5.9 | -90° | R kéo gate xuống GND ngay dưới chân G; khe 0.73 mm (tham chiếu 0.53–1.08). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | gate | Q1.1 | 0.72 mm | 1.5 / 3.0 mm |  |
| C1 | bulk | Q1.2 | 1.1 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| VIN | F.Cu | 0.6 | `J1.1 → Q1.3` | Thẳng vào D. |
| +5V | F.Cu | 0.6 | `Q1.2 → C1.1` | S thẳng vào tụ. |
| PMOS_G | F.Cu | 0.25 | `Q1.1 → R1.1` | Thẳng xuống, 1.1 mm. |
| GND | F.Cu | 0.5 | `J1.2 → x=4.75 → se 2.025 → R1.2` | GND của connector tới chân dưới của R gate: rời pad ô-van theo trục dài của pad (0.38 mm thẳng sau mép pad), một đoạn chéo 2.0 mm, rồi thẳng vào pad điện trở theo trục pad. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VIN ×1.0, +5V ×1.0, PMOS_G ×1.0.

## Chưa kiểm chứng

- Topology T05 không có connector ra cho +5V.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
