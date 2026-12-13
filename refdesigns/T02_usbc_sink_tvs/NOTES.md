# T02 usbc_sink_tvs — thiết kế tham chiếu

> USB-C sink + TVS VBUS

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 13.0 x 12.9 mm = 167.7 mm² (dataset gợi ý 225 mm²; tổng courtyard 117.3 mm²) |
| Track / via | 19 đoạn, 15.9 mm / 4 via ({'gnd': 4}) |
| Giao cắt ratsnest / HPWL | 0 / 32.2 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 8 pad GND dán, 8 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 4 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.325 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ, 1/1 TVS đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 2.28 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 7.75 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 4 via GND (3 cạnh pad GND, 0 via chắn, 1 via khâu) và 4 chân xuyên lỗ GND (4.77 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 2 pad có 0 via, 4 pad có 1 via, 2 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 8.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 2.89 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 8.9 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 22.5 mm track nguồn và cặp vi sai, 0.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 10.3 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 13 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `e2bd1c85971ae8ae…`, chạy 2026-12-04T03:10:43Z; kèm luật riêng `board.kicad_dru` SHA256 `699b9d41295c769f…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: Như T01 cộng TVS nằm trên đường nguồn, ngay dưới pad VBUS trái; tụ bulk lùi xuống 0.9 mm nhường chỗ cho TVS nên board dài hơn T01 0.4 mm. Gợi ý 15x15.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.25, 10.65 | -90° | CC2: pad 1 quay lên; lệch 0.5 mm về E so với pad B5 để courtyard không chạm courtyard TVS, hạ 0.2 mm cho đoạn chéo 0.5 mm nằm trọn trong khe 0.93 mm. |
| R1 | R_0603 5.1k | 7.45, 10.65 | -90° | CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2. |
| D1 | TVS_0402 TVS 5V | 3.565, 9.4 | 180° | TVS nằm ngang ngay dưới pad VBUS trái: cathode đúng trục pad VBUS (khe 0.66 mm), nằm TRÊN đường nguồn đi xuống; anode quay ra mép W, dưới chân vỏ connector. |
| C1 | C_0805 10u | 2.6, 11.35 | 180° | Tụ bulk nằm ngang ngay sau TVS: pad 1 lệch 0.5 mm về W so với cathode TVS (courtyard không chạm điện trở CC2), khe 0.90 mm vừa đủ cho đoạn chéo; pad GND quay ra mép W. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 1.01 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 1.01 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A9 | 0.66 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 2.21 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| VBUS | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.61 → x=8.02 → se 0.61 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. |
| VBUS | F.Cu | 0.4 | `J1.A9 → D1.1 → z:C1.1` | Pad VBUS trái thẳng xuống, đi XUYÊN qua pad cathode của TVS (vào mép trên, ra mép dưới, đúng trục), một đoạn chéo 0.5 mm giữa khe 0.90 mm, rồi vào pad tụ bulk từ phía trên đúng trục: nguồn -> TVS -> tụ, không nhánh rẽ. Trunk của thiết kế rời pad tụ xuống dưới. |
| GND | via, không track | — | `D1.2 → w 0.9` | Anode TVS: via ngay ngoài đầu pad (khe 0.3 mm), thẳng dưới chân vỏ connector: dòng xung xuống mặt GND ngay tại TVS. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo nằm giữa khe, rồi thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → z:R1.1` | Như CC2, đoạn chéo 0.3 mm về phía W. |
| GND | via, không track | — | `R2.2 → x=6.35` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe giữa hai pad; hai pad nối với via qua vùng đổ đồng, không track. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VBUS ×1.31, CC1 ×1.05, CC2 ×1.07.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.04): net VBUS: track 11.3 mm so với cây ngắn nhất 8.6 mm (x1.31).

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
