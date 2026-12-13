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
| Track / via | 3 đoạn, 7.6 mm / 5 via ({'gnd': 5}) |
| Giao cắt ratsnest / HPWL | 0 / 18.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 2 pad GND dán, 2 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 5 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.275 mm, xa nhất 0.275 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.251 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 0/0 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 5 via GND (2 cạnh pad GND, 2 via chắn, 1 via khâu) và 1 chân xuyên lỗ GND (5.92 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 2 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 8.8 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 2.03 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 10.6 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 12.3 mm track nguồn và cặp vi sai, 1.4 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 8.8 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 6 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `0d468a4fcda3c018…`, chạy 2026-12-04T03:11:04Z; kèm luật riêng `board.kicad_dru` SHA256 `ed6d14c45c4b13bf…`) |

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
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R1.2 → e 1.05` | Pad GND của R kéo gate: via ngay cạnh pad (khe 0.28 mm), về phía tụ ra. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.6 mm | 1.65 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VIN ×1.0, +5V ×1.0, PMOS_G ×1.0.

## Chưa kiểm chứng

- Topology T05 không có connector ra cho +5V.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
