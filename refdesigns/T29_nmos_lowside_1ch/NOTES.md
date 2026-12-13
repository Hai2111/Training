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
| Track / via | 8 đoạn, 22.7 mm / 6 via ({'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 0 / 30.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 2 pad GND dán, 2 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 6 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.562 mm, xa nhất 0.562 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm; track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 7.68 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 8.5 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 6 via GND (1 cạnh pad GND, 4 via chắn, 1 via khâu) và 1 chân xuyên lỗ GND (4.47 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 2 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 5.2 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 2.82 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 17.9 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 25.4 mm track nguồn và cặp vi sai, 7.7 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 18.6 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 9 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `11a8c88537c74e0f…`, chạy 2026-12-04T03:21:33Z; kèm luật riêng `board.kicad_dru` SHA256 `e7b9943c68b8f22c…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 156 mm2 < 225 mm2 gợi ý. Tín hiệu đi W -> E: header, R nối tiếp, gate; tải ra cạnh E.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_3 IN | 1.9, 2.5 | 0° | Cạnh W. Chân 2 (PWM) ở y=5.04 là trục của R1 và chân gate. |
| R1 | R_0603 100 | 5.2, 5.04 | 0° | R nối tiếp gate nằm thẳng hàng giữa chân PWM và chân G; khe tới pad G 0.60 mm (tham chiếu: 0.53–1.08). |
| R2 | R_0603 10k | 6.025, 7.25 | -90° | R kéo xuống: pad 1 ngay dưới pad 2 của R1 (cùng nút gate), pad 2 (GND) nằm cạnh via hồi của chân S (khe 0.56 mm): hai pad GND chung một via. |
| Q1 | AO3400A AO3400A | 8.7, 5.99 | 0° | G và S quay về phía tín hiệu/GND (W), D quay ra connector tải (E). |
| J2 | JST_PH_2 LOAD | 14.0, 3.99 | -90° | Cạnh E; chân 2 (LOAD) cùng tung độ chân D (y=5.99), chân 1 (+5V) ở trên, cùng phía với +5V của header. |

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
| GATE1 | F.Cu | 0.25 | `R1.2 → R2.1` | Nhánh thẳng xuống R kéo, 1.4 mm. |
| LOAD1 | F.Cu | 0.6 | `Q1.3 → e 0.7 → w=0.8 → J2.2` | Dòng tải: thẳng từ D ra connector, 0.8 mm. Rời chân D với bề rộng bằng pad (0.6 mm) trong 0.7 mm đầu. |
| +5V | F.Cu | 0.8 | `J1.1 → x=11.0 → se 1.49 → J2.1` | Dòng tải vào: dọc cạnh N, tách khỏi nút gate; chéo 1.49 mm xuống hàng chân của connector rồi 0.64 mm thẳng vào chân 1 theo trục pad. |
| GND | via, không track | — | `Q1.2 → y=7.675 → sw 0.4` | Via hồi của dòng tải ngay dưới chân S, cách mép pad 0.54 mm: dòng tải về chân GND của header qua mặt B.Cu và vùng đổ đồng F.Cu, không track. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.8 mm | 2.03 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.04, PWM1 ×1.0, GATE1 ×1.0, LOAD1 ×1.0.

## Chưa kiểm chứng

- Dòng tải không có trong topology. Track tải 0.8 mm chịu ~2.0 A theo IPC-2221; AO3400A chịu được nhiều hơn track.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
