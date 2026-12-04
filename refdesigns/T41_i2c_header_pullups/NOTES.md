# T41 i2c_header_pullups — thiết kế tham chiếu

> Header I2C 4 chân + pull-up 4.7k + decoupling

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.6 · bố trí 100.0 · đi dây 97.4 |
| Board | 14.0 x 12.5 mm = 175.0 mm² (dataset gợi ý 225 mm²; tổng courtyard 112.4 mm²) |
| Track / via | 15 đoạn, 45.1 mm / 7 via ({'power': 1, 'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 2 / 50.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 1 pad GND dán, 1 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 6 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.3 mm, xa nhất 0.3 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 3/3 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 13.82 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 22.14 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 6 via GND (1 cạnh pad GND, 4 via chắn, 1 via khâu) và 2 chân xuyên lỗ GND (4.57 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 1 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 7.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 2.97 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 18.1 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 50.5 mm track nguồn và cặp vi sai, 7.8 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 35.9 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 12 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `67cb3435c516fd1b…`, chạy 2026-12-04T03:12:17Z; kèm luật riêng `board.kicad_dru` SHA256 `699b9d41295c769f…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 175 mm2 (gợi ý 225). Cao hơn bản trước 0.6 mm: pull-up SCL treo PHÍA DƯỚI đường SCL thay vì đứng trong hành lang 2.54 mm giữa SDA và SCL, nơi pad +3V3 của nó chỉ cách đường SDA 0.37 mm.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_4 MCU | 1.9, 2.2 | 0° | Cạnh W: +3V3, GND, SDA, SCL từ trên xuống. |
| C1 | C_0603 100n | 4.45, 2.975 | -90° | Tụ 100n trên đường +3V3 ngay sau header. |
| R1 | R_0603 4.7k | 5.65, 6.455 | -90° | Pull-up SDA: pad 1 treo dưới trunk +3V3, pad 2 nằm trên đường SDA. Lệch 0.25 mm về E so với bản trước: nhánh +3V3 xuống pad 1 cách pad GND của tụ 100n 0.525 mm (trước 0.275 mm). |
| R2 | R_0603 4.7k | 6.95, 10.645 | 90° | Pull-up SCL treo phía dưới đường SCL: pad 2 nằm trên đường SCL, pad 1 (+3V3) quay xuống mép S (cách mép 0.63 mm). Hành lang giữa SDA và SCL để trống: đứng trong hành lang đó thì pad 1 chỉ cách đường SDA 0.37 mm (bước chân header 2.54 mm, R 0603 dài 2.45 mm tính cả pad). Không linh kiện nào vắt ngang một track. |
| J2 | JST_PH_4 I2C | 11.7, 3.28 | -90° | Cạnh E, cùng thứ tự chân; SDA thẳng hàng với chân 3 của J1. |

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.4 | `J1.1 → C1.1 → x=8.9 → se 1.08 → J2.1` | Trunk +3V3 dọc cạnh N; sau nhánh pull-up SDA mới chéo 1.08 mm xuống hàng chân của JST, rồi 0.85 mm thẳng vào chân vuông theo trục pad. |
| +3V3 | F.Cu | 0.4 | `[5.65, 2.2] → R1.1` | Nhánh xuống pull-up SDA, cách pad GND của tụ 100n 0.525 mm và via của nó 0.7 mm. |
| +3V3 | F.Cu | 0.4 | `R2.1 → x=7.975 → via → [7.975, 5.58] → [10.275, 3.28] → J2.1` | Pull-up SCL nằm phía nam hai đường I2C còn +3V3 ở phía bắc: đường SDA và SCL nối hai connector chia board làm ba dải, nên trên một lớp chỉ có cách cho track luồn giữa hai pad của một điện trở. Thay vào đó +3V3 của pull-up này đi 10.6 mm trên B.Cu, cắt vuông góc dưới SCL và SDA: một via cạnh pad 1 (khe 0.25 mm, ngoài courtyard của JST), lên phía bắc, vát 45° rồi vào chân xuyên lỗ +3V3 của JST (chân xuyên lỗ là chỗ đổi lớp, không cần via thứ hai). Dài hơn bản trước 3.3 mm vì pull-up đã dời xuống dưới đường SCL. |
| I2C_SDA | F.Cu | 0.25 | `J1.3 → R1.2 → J2.3` | Thẳng, qua pad 2 của pull-up SDA. |
| I2C_SCL | F.Cu | 0.25 | `J1.4 → R2.2 → x=9.5 → ne 0.54 → J2.4` | Thẳng qua pad 2 của pull-up SCL, chéo 0.54 mm (bước 2.54 mm bên này, 2.0 mm bên kia), rồi 0.8 mm thẳng vào chân. |
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.35, I2C_SDA ×1.0, I2C_SCL ×1.02.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−2): 0 via trên net tín hiệu, 1 via trên net nguồn.
- **R_DETOUR** (−0.3): net +3V3: track 25.3 mm so với cây ngắn nhất 18.7 mm (x1.35).

- Một via trên +3V3 (R_VIA): nhánh cấp cho pull-up SCL phải vượt đường SDA; trước đây đường SDA luồn giữa hai pad của điện trở này.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
