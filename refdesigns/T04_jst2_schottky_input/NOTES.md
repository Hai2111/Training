# T04 jst2_schottky_input — thiết kế tham chiếu

> Nguồn JST2 qua Schottky chống ngược, bulk cap

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 15.5 x 7.4 mm = 114.7 mm² (dataset gợi ý 100 mm²; tổng courtyard 69.1 mm²) |
| Track / via | 2 đoạn, 6.6 mm / 3 via ({'gnd': 3}) |
| Giao cắt ratsnest / HPWL | 0 / 17.3 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 1 pad GND dán, 1 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 3 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.25 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 0/0 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 3 via GND (1 cạnh pad GND, 1 via chắn, 1 via khâu) và 1 chân xuyên lỗ GND (3.49 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 1 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 15.0 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.21 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 19.4 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 13.2 mm track nguồn và cặp vi sai, 0.9 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 8.4 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 4 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `219e2eca19dca68e…`, chạy 2026-12-04T03:10:53Z; kèm luật riêng `board.kicad_dru` SHA256 `cd123ae4768f6ea3…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 115 mm2; gợi ý 10x10 không chứa nổi JST + SMA + 0805 (courtyard 72 mm2 chưa kể hành lang).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | JST_PH_2 PWR | 3.5, 2.7 | -90° | Cạnh W; chân 1 (VIN) ở trên, thẳng hàng với diode. |
| D1 | SS14 SS14 | 9.4, 2.7 | 180° | Schottky nối tiếp ngay sau connector: anode quay về J1, cathode quay về tụ. |
| C1 | C_0805 10u | 14.1, 3.65 | -90° | Tụ bulk sau diode, pad 1 cùng tung độ cathode; khe 0.73 mm. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| D1 | esd | J1.1 | 1.78 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | D1.1 | 0.72 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| VIN | F.Cu | 0.8 | `J1.1 → D1.2` | Thẳng, 0.8 mm. |
| +5V | F.Cu | 0.8 | `D1.1 → C1.1` | Thẳng vào tụ. |
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.8 mm | 2.03 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VIN ×1.0, +5V ×1.0.

## Chưa kiểm chứng

- Topology T04 không có connector ra cho +5V.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
