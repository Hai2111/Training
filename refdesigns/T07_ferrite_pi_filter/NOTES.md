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
| Track / via | 4 đoạn, 10.4 mm / 5 via ({'gnd': 5}) |
| Giao cắt ratsnest / HPWL | 0 / 23.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 2 pad GND dán, 2 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 5 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.25 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 2/2 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 2/2 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 5 via GND (2 cạnh pad GND, 0 via chắn, 3 via khâu) và 2 chân xuyên lỗ GND (6.33 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 2 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 9.8 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.6 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 7.6 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 20.9 mm track nguồn và cặp vi sai, 0.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 16.0 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 8 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `86589c118886e7d0…`, chạy 2026-12-04T03:11:15Z; kèm luật riêng `board.kicad_dru` SHA256 `560780e3fc70776a…`) |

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
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.0, +5V_F ×1.0.

## Chưa kiểm chứng

- GND hai phía bộ lọc chung một mặt đồng: tách nhiễu vi sai, không tách nhiễu đồng pha.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
