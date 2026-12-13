# T47 opto_input_pc817 — thiết kế tham chiếu

> Ngõ vào cách ly PC817 -> pull-up về MCU

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 24.2 x 9.2 mm = 222.6 mm² (dataset gợi ý 225 mm²; tổng courtyard 133.7 mm²) |
| Track / via | 10 đoạn, 19.7 mm / 2 via ({'gnd': 2}) |
| Giao cắt ratsnest / HPWL | 0 / 24.7 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 1 pad GND dán, 1 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 2 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.25 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 1.94 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 9.62 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 2 via GND (1 cạnh pad GND, 1 via chắn, 0 via khâu) và 1 chân xuyên lỗ GND (1.35 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 1 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 6.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.2 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 68.5 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 6.6 mm track nguồn và cặp vi sai, 0.6 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 2.5 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 11 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `d079f862c4a2292d…`, chạy 2026-12-04T03:12:32Z; kèm luật riêng `board.kicad_dru` SHA256 `699b9d41295c769f…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 223 mm2 (gợi ý 225). Phía vào ở W, phía MCU ở E, opto ở giữa làm hàng rào.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | JST_PH_2 IN | 3.5, 4.53 | -90° | Cạnh W; chân 1 thẳng hàng với anode. |
| R1 | R_0603 2.2k | 7.3, 4.53 | 0° | R hạn dòng LED của opto, thẳng hàng giữa connector và anode; khe 0.57 mm. |
| U1 | PC817 PC817 | 13.9, 5.8 | 0° | Chân 1-2 (LED) quay về phía vào, chân 3-4 (transistor) quay về MCU. |
| R2 | R_0603 10k | 19.75, 3.705 | -90° | Pull-up: pad 2 nằm trên đường ra của collector; khe 0.57 mm. |
| J2 | HDR_3 MCU | 22.3, 1.99 | 0° | Cạnh E: +3V3, OUT, GND; OUT và GND thẳng hàng với chân 4 và 3 của opto (cùng bước 2.54 mm). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | other | U1.1 | 0.56 mm | 3.0 / 6.0 mm |  |
| R2 | other | U1.4 | 0.56 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| IN_P | F.Cu | 0.25 | `J1.1 → R1.1` | Thẳng. |
| OPTO_A | F.Cu | 0.25 | `R1.2 → U1.1` | Thẳng. |
| IN_N | F.Cu | 0.25 | `J1.2 → z:U1.2` | Thẳng, một đoạn chéo 0.54 mm giữa khe (bước 2.0 mm bên connector, 2.54 mm bên opto), thẳng vào pad cathode theo trục pad. |
| OPTO_OUT | F.Cu | 0.25 | `U1.4 → R2.2 → J2.2` | Thẳng qua pad pull-up. |
| +3V3 | F.Cu | 0.4 | `J2.1 → x=19.95 → sw 0.2 → R2.1` | Ra khỏi chân vuông +3V3 theo trục pad, vát 45° rồi xuống pad trên của pull-up theo trục pad (0.29 mm thẳng trước mép pad). |
| GND | via, không track | — | `U1.3 → e 1.55` | Chân E của opto (GND phía MCU): via ngay đầu ngoài của pad (khe 0.25 mm), giữa opto và chân GND của header. |
| GND | zone F.Cu, B.Cu | — | toàn board | Zone GND chỉ đổ ở phía MCU (x > 15.5 mm). Phía vào và vùng dưới thân opto không có đồng đổ để giữ khoảng cách cách ly. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: IN_P ×1.0, OPTO_A ×1.0, IN_N ×1.03, +3V3 ×1.23, OPTO_OUT ×1.0.

## Chưa kiểm chứng

- Khoảng cách cách ly (creepage/clearance) theo tiêu chuẩn an toàn chưa được xét: cần biết điện áp phía vào và tiêu chuẩn áp dụng.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
