# T36 pmos_highside_switch — thiết kế tham chiếu

> Công tắc high-side AO3401 lái bằng NPN

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 21.9 x 9.6 mm = 210.2 mm² (dataset gợi ý 225 mm²; tổng courtyard 96.2 mm²) |
| Track / via | 13 đoạn, 23.2 mm / 7 via ({'gnd': 7}) |
| Giao cắt ratsnest / HPWL | 0 / 44.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 1 pad GND dán, 1 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 7 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.25 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 5.46 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 8.46 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 7 via GND (1 cạnh pad GND, 2 via chắn, 4 via khâu) và 2 chân xuyên lỗ GND (4.28 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 1 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 45.8 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.43 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 12.2 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 23.3 mm track nguồn và cặp vi sai, 4.9 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 11.8 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 13 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `266aaf31862befe4…`, chạy 2026-12-04T03:12:11Z; kèm luật riêng `board.kicad_dru` SHA256 `ed6d14c45c4b13bf…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 210 mm2 (gợi ý 225). Dòng đi một chiều từ W sang E: header -> R base -> NPN -> R kéo gate -> P-MOS -> connector tải, mỗi linh kiện một ô riêng; chân D quay về connector tải nên không track nào phải đi dưới thân MOSFET hay giữa hai pad của một điện trở. Rộng hơn bản trước 4.4 mm.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_3 IN | 1.9, 7.6 | 180° | Cạnh W, xoay 180°: +5V ở dưới cùng (cùng phía với chân S của P-MOS), điều khiển ở giữa, GND ở trên. |
| R2 | R_0603 1k | 5.25, 4.5 | 0° | R base nằm ngang, thẳng hàng với chân B của NPN; khe 0.6 mm tới pad B. |
| Q2 | MMBT3904 MMBT3904 | 8.75, 5.45 | 0° | NPN không xoay: B và E quay về header điều khiển, C quay về phía gate; C cùng tung độ với pad 2 của R kéo gate. |
| R1 | R_0603 10k | 11.5, 6.275 | 90° | R kéo gate đứng giữa NPN và P-MOS: pad 1 nằm trên hàng +5V (cùng tung độ chân S), pad 2 nhận chân C của NPN từ phía W và đi tiếp sang chân G ở phía E. |
| Q1 | AO3401A AO3401A | 14.3, 6.15 | 0° | P-MOS không xoay: G và S quay về phía điều khiển/nguồn (W), D quay về connector tải (E). S cùng tung độ với pad 1 của R kéo gate. |
| J2 | JST_PH_2 LOAD | 18.5, 6.15 | 90° | Cạnh E; chân 1 (tải) cùng tung độ chân D, chân GND ở trên. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | gate | Q1.1 | 0.65 mm | 1.5 / 3.0 mm |  |
| R2 | gate | Q2.1 | 0.6 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.6 | `J1.1 → x=9.2 → ne 0.5 → R1.1 → Q1.2` | Nguồn chạy dọc cạnh S, phía dưới NPN (cách pad E 0.6 mm), vát 45° lên hàng +5V, đi XUYÊN QUA pad 1 của R kéo gate rồi thẳng vào chân S: mọi pad được cắt vuông góc, đúng trục. |
| LOAD_HS | F.Cu | 0.6 | `Q1.3 → J2.1` | Chân D thẳng ra connector tải, không đi qua linh kiện nào; rộng 0.6 mm (trước đây 0.4 mm vì phải lọt khe giữa hai pad 0603). |
| HS_G | F.Cu | 0.25 | `Q2.3 → R1.2` | Chân C của NPN thẳng sang pad 2 của R kéo gate, vào pad từ phía W theo trục pad. |
| HS_G | F.Cu | 0.25 | `R1.2 → z:Q1.1` | Từ pad R sang chân G: thẳng ra khỏi pad, một đoạn chéo 0.25 mm giữa khe 0.65 mm (bước pad 0603 1.65 mm, bước chân SOT-23 1.9 mm), thẳng vào pad G theo trục pad. |
| HS_CTRL | F.Cu | 0.25 | `J1.2 → z:R2.1` | Ra khỏi chân header theo phương ngang, một đoạn chéo 0.56 mm giữa khe, thẳng vào pad R base theo trục pad. |
| HS_B | F.Cu | 0.25 | `R2.2 → Q2.1` | Thẳng. |
| GND | via, không track | — | `Q2.2 → w 1.2875` | Chân E của NPN: via ngay ngoài đầu pad (khe 0.25 mm), về phía chân GND của header. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.6 mm | 1.65 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.02, HS_CTRL ×1.07, HS_B ×1.0, HS_G ×1.02, LOAD_HS ×1.0.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
