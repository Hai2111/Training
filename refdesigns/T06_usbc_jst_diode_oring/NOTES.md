# T06 usbc_jst_diode_oring — thiết kế tham chiếu

> OR nguồn USB-C và JST2 bằng 2 Schottky

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 13.5 x 22.9 mm = 309.1 mm² (dataset gợi ý 225 mm²; tổng courtyard 209.2 mm²) |
| Track / via | 24 đoạn, 29.2 mm / 7 via ({'gnd': 7}) |
| Giao cắt ratsnest / HPWL | 0 / 54.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 8 pad GND dán, 8 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 7 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.425 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 2/2 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 2.28 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 14.49 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 7 via GND (3 cạnh pad GND, 1 via chắn, 3 via khâu) và 5 chân xuyên lỗ GND (3.88 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 4 pad có 0 via, 4 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 28.0 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 2.54 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 10.0 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 42.5 mm track nguồn và cặp vi sai, 1.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 23.5 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 19 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `c1145fc2c6581bd5…`, chạy 2026-12-04T03:12:51Z; kèm luật riêng `board.kicad_dru` SHA256 `ada769173bea0a7c…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 309 mm2; gợi ý 15x15 không khả thi (courtyard 216 mm2 = 96%). Ngắn hơn bản trước 1.2 mm: không còn tuyến VBUS vòng phía nam hai điện trở CC, nên D1 đứng ngay dưới khối USB.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.05, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.3 mm về E so với pad B5 để pad 1 cách tuyến VBUS trái 0.33 mm. |
| R1 | R_0603 5.1k | 7.45, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2. |
| C1 | C_0805 10u | 2.6, 10.45 | 180° | Tụ bulk nằm ngang dưới pad VBUS trái, lệch 0.5 mm về W so với pad VBUS để courtyard không chạm courtyard điện trở CC2; pad GND quay ra mép W. Pad 1 nằm trên đường nguồn đi xuống. |
| D1 | SS14 SS14 | 6.6, 14.0 | 180° | Schottky của nhánh USB nằm ngay dưới khối USB (courtyard cách courtyard hai điện trở CC 0.32 mm): anode nhận VBUS đi xuống từ pad tụ bulk, cathode quay về E. Thấp hơn bản trước 0.3 mm để đoạn chéo của VBUS vào anode cách góc pad GND của điện trở CC2 0.53 mm (trước 0.32 mm). |
| C2 | C_0805 22u | 11.3, 13.05 | 90° | Tụ 22u tại nút OR, pad GND quay lên: pad 1 cùng tung độ cathode D1 (khe 0.73 mm) và cùng hoành độ cathode D2, nên cả hai cathode vào pad tụ bằng đoạn thẳng đúng trục. |
| J2 | JST_PH_2 EXT | 3.5, 18.2 | -90° | Cạnh W; chân 1 (VEXT) thẳng hàng với D2. |
| D2 | SS14 SS14 | 9.3, 18.2 | 180° | Schottky của nhánh ngoài, song song dưới D1, cathode cùng phía và thẳng dưới pad 1 của tụ. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A9 | 1.3 mm | 3.5 / 6.0 mm |  |
| C2 | bulk | D1.1 | 0.73 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| VBUS | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.61 → x=8.02 → se 0.61 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. |
| VBUS | F.Cu | 0.4 | `J1.A9 → z:C1.1` | Pad VBUS trái thẳng xuống, một đoạn chéo 0.5 mm giữa khe 1.3 mm, vào pad tụ bulk từ phía trên đúng trục; trunk của thiết kế rời pad này xuống dưới: nguồn -> tụ -> tải. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo nằm giữa khe, rồi thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → z:R1.1` | Như CC2, đoạn chéo 0.3 mm về phía W. |
| GND | via, không track | — | `R2.2 → x=6.25` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe giữa hai pad; hai pad nối với via qua vùng đổ đồng, không track. |
| VBUS | F.Cu | 0.5 | `C1.1 → y=11.75 → se 1.05 → D1.2` | VBUS rời pad tụ bulk xuống dưới theo trục pad (nguồn -> pad tụ -> tải), một đoạn chéo 1.05 mm (cách góc pad GND của điện trở CC2 0.53 mm) rồi 0.3 mm thẳng vào anode D1 từ phía trên theo trục pad. |
| +5V | F.Cu | 0.6 | `D1.1 → C2.1` | Cathode D1 thẳng vào tụ. |
| +5V | F.Cu | 0.5 | `D2.1 → C2.1` | Cathode D2 thẳng lên pad 1 của tụ: nút OR nằm ngay trên pad tụ, 3.1 mm. |
| VEXT | F.Cu | 0.6 | `J2.1 → D2.2` | Thẳng. |
| GND | via, không track | — | `C2.2 → n 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VBUS ×1.26, CC1 ×1.05, CC2 ×1.05, VEXT ×1.0, +5V ×1.0.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Topology T06 không có connector ra cho +5V.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
