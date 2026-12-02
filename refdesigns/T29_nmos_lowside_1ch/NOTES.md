# T29 nmos_lowside_1ch — thiết kế tham chiếu

> 1 kênh AO3400 low-side: R gate nối tiếp + pulldown, tải JST2

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 16.3 x 9.6 mm = 156.5 mm² (dataset gợi ý 225 mm²; tổng courtyard 86.6 mm²) |
| Track / via | 12 đoạn, 30.5 mm / 1 via ({'gnd': 1}) |
| Giao cắt ratsnest / HPWL | 0 / 30.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `20f979ddc5284b66…`, chạy 2026-12-02T05:35:14Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 156 mm2 < 225 mm2 gợi ý. Tín hiệu đi W -> E: header, R nối tiếp, gate; tải ra cạnh E.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_3 IN | 1.9, 2.5 | 0° | Cạnh W. Chân 2 (PWM) ở y=5.04 là trục của R1 và chân gate. |
| R1 | R_0603 100 | 5.2, 5.04 | 0° | R nối tiếp gate nằm thẳng hàng giữa chân PWM và chân G; khe tới pad G 0.60 mm (tham chiếu: 0.53–1.08). |
| R2 | R_0603 10k | 6.025, 7.25 | -90° | R kéo xuống: pad 1 ngay dưới pad 2 của R1 (cùng nút gate), pad 2 nằm trên đường GND của chân S. Khe tới pad G 0.86 mm. |
| Q1 | AO3400A AO3400A | 8.7, 5.99 | 0° | G và S quay về phía tín hiệu/GND (W), D quay ra connector tải (E). |
| J2 | JST_PH_2 LOAD | 14.0, 3.99 | -90° | Cạnh E; chân 2 (LOAD) cùng tung độ chân D (y=5.99), chân 1 (+5V) ở trên, cùng phía với +5V của J1. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R2 | gate | Q1.1 | 0.86 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| PWM1 | F.Cu | 0.25 | `J1.2 → R1.1` | Thẳng, 2.5 mm. |
| GATE1 | F.Cu | 0.25 | `R1.2 → Q1.1` | Nút gate ngắn nhất có thể: 1.7 mm. |
| GATE1 | F.Cu | 0.25 | `R1.2 → R2.1` | Nhánh xuống R kéo, 1.4 mm. |
| LOAD1 | F.Cu | 0.6 | `Q1.3 → e 0.7 → w=0.8 → J2.2` | Dòng tải: thẳng từ D ra connector, 0.8 mm. Rời chân D với bề rộng bằng pad (0.6 mm) trong 0.7 mm rồi mở ra 0.8 mm. |
| +5V | F.Cu | 0.8 | `J1.1 → s:J2.1` | Dòng tải vào: dọc cạnh N, tách khỏi nút gate. |
| GND | F.Cu | 0.8 | `Q1.2 → d:R2.2 → x=2.395 → J1.3` | Đường hồi của dòng tải từ S về chân GND của header, 0.8 mm, đi qua pad GND của R2 nên R kéo không cần nhánh riêng. |
| GND | F.Cu | 0.6 | `Q1.2 → s 1.3 → via` | Via ngay tại chân S để dòng hồi có thêm đường qua mặt B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu không có track tín hiệu nên là mặt hồi liền. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.6 mm | 1.65 A |
| 0.8 mm | 2.03 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.04, PWM1 ×1.0, GATE1 ×1.0, LOAD1 ×1.0.

## Chưa kiểm chứng

- Dòng tải không có trong topology. Track tải 0.8 mm chịu ~2.0 A theo IPC-2221; AO3400A chịu được nhiều hơn track.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
