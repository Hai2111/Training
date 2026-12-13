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
| Track / via | 12 đoạn, 36.3 mm / 8 via ({'gnd': 8}) |
| Giao cắt ratsnest / HPWL | 1 / 41.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 1 pad GND dán, 1 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 8 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.262 mm, xa nhất 0.262 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 14.18 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 12.85 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 8 via GND (1 cạnh pad GND, 1 via chắn, 6 via khâu) và 1 chân xuyên lỗ GND (2.95 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 1 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 44.8 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.09 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 33.3 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 48.9 mm track nguồn và cặp vi sai, 0.7 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 8.8 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 10 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `87408c936edf1f3d…`, chạy 2026-12-04T03:12:03Z; kèm luật riêng `board.kicad_dru` SHA256 `560780e3fc70776a…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 305 mm2: buzzer đường kính 12 mm quyết định; gợi ý 15x15 không chứa nổi (courtyard 234 mm2).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_3 IN | 1.9, 2.65 | 0° | Cạnh W. |
| R1 | R_0603 1k | 5.2, 5.19 | 0° | R base thẳng hàng với chân điều khiển; khe 0.6 mm. |
| Q1 | MMBT3904 MMBT3904 | 8.7, 6.14 | 0° | B và E quay về phía tín hiệu, C quay về buzzer. |
| D1 | SS14 SS14 | 7.6375, 2.65 | 0° | Diode dập song song buzzer: cathode cùng tung độ với chân +5V của header, anode cùng hoành độ với chân C của transistor, nên cả hai nối bằng một đoạn thẳng vào đúng trục pad. |
| BZ1 | BUZZER Buzzer | 21.3, 6.35 | 180° | Cạnh E; chân - quay về transistor. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| D1 | other | Q1.3 | 2.29 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| BUZ_CTRL | F.Cu | 0.25 | `J1.2 → R1.1` | Thẳng. |
| BUZ_B | F.Cu | 0.25 | `R1.2 → Q1.1` | Thẳng, 1.7 mm. |
| BUZ_N | F.Cu | 0.5 | `Q1.3 → z:BZ1.2` | C sang chân - của buzzer: thẳng ra khỏi pad, một đoạn chéo 0.21 mm giữa khe, thẳng vào chân. |
| BUZ_N | F.Cu | 0.5 | `Q1.3 → D1.2` | C lên thẳng anode của diode dập (cùng hoành độ): vòng dập ngắn, vào pad đúng trục. |
| +5V | F.Cu | 0.5 | `J1.1 → D1.1` | +5V thẳng vào cathode, đúng trục pad. |
| +5V | F.Cu | 0.5 | `D1.1 → y=1.3499999999999999 → ne 0.35 → x=18.3 → se 3.0 → BZ1.1` | Từ tâm pad cathode đi thẳng lên theo trục pad, gập 45° cách mép pad 0.4 mm, chạy dọc cạnh N phía trên anode (khe 0.5 mm) và cách mép board 0.75 mm (trước lần soát thứ tám: 0.6 mm suốt 12 mm, trong đó 7 mm phía nam trống), chéo xuống dưới thân buzzer rồi vào chân + từ phía trên theo trục pad. |
| GND | via, không track | — | `Q1.2 → w 1.3` | Chân E của transistor: via ngay đầu ngoài của pad (khe 0.26 mm), về phía chân GND của header. Dòng buzzer hồi về qua vùng đổ đồng hai lớp, không track. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.23, BUZ_CTRL ×1.0, BUZ_B ×1.0, BUZ_N ×1.01.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
