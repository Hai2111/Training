# T20 stm8_button — thiết kế tham chiếu

> STM8 + nút nhấn có pull-up và RC chống dội

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.7 · bố trí 99.4 · đi dây 98.0 |
| Board | 21.9 x 19.35 mm = 423.8 mm² (dataset gợi ý 400 mm²; tổng courtyard 191.2 mm²) |
| Track / via | 33 đoạn, 91.9 mm / 19 via ({'gnd': 19}) |
| Giao cắt ratsnest / HPWL | 1 / 100.4 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 4 |
| Nối đất (`refkit/ground.py`) | 6 pad GND dán, 6 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 19 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.3 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 44.65 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 32.59 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 19 via GND (5 cạnh pad GND, 8 via chắn, 6 via khâu) và 2 chân xuyên lỗ GND (4.96 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 6 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 81.2 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.55 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 9.0 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 92.0 mm track nguồn và cặp vi sai, 19.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 72.0 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 22 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `d8753defe5609f32…`, chạy 2026-12-04T03:13:41Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 424 mm2 (gợi ý 400). Lõi T18 ở trên, nút nhấn ở cạnh S. +5V của header SWIM đi vòng quanh nút theo mép S và E để không cắt cột tín hiệu của nút. Lần soát thứ tám: board cao thêm 0.25 mm (19.1 -> 19.35) để đoạn +5V dọc cạnh S cách hàng pad GND của nút và cách mép board 0.5 mm (trước: 0.4 và 0.35 mm).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 5.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.1, 6.55 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C2 | C_0603 100n | 5.1, 9.55 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 4.29, 3.7 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.29 mm). Lệch 0.04 mm về E so với bản trước: nhánh +5V lên pad 1 của nó đi cách chân GND tròn của header nguồn 0.515 mm (trước 0.475 mm suốt 0.55 mm). Không hạ R xuống được: courtyard của nó đã sát courtyard header (0.005 mm). |
| J1 | HDR_2 5V | 1.9, 8.775 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 19.95, 9.9 | 180° | Cạnh E, xoay 180°: NRST đến từ phía trên chip, nguồn đến từ phía dưới, không net nào bắt chéo. |
| C3 | C_0603 100n | 15.0, 8.1 | -90° | Tụ chống dội ngay tại chân PC3 (chân 13): pad 1 thẳng hàng với chân, khe 0.53 mm. |
| R3 | R_0603 1k | 17.4, 9.9 | 90° | R nối tiếp đứng trên cột của nút: pad 2 (phía MCU) ở trên, pad 1 (phía nút) ở dưới, thẳng trên pad 1 bên phải của nút. Không track nào đi giữa hai pad của nó. |
| R2 | R_0603 10k | 13.3, 10.725 | -90° | Pull-up của nút, phía W của cột tín hiệu: pad 1 là điểm cuối của nhánh +5V đi ra từ tụ VDD, pad 2 xuống đường BTN. |
| SW1 | BTN_6x6 BTN | 14.25, 15.3 | 0° | Cạnh S; cặp pad 1 (BTN) quay lên phía MCU, cặp pad 2 (GND) quay ra mép. Pad 1 bên phải nằm thẳng dưới cột R nối tiếp để đường BTN xuống đúng tâm pad. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.33 mm | 3.0 / 6.0 mm |  |
| R3 | other | U1.13 | 3.14 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.13 | 0.53 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C2.1` | Nguồn vào thẳng tới pad tụ 100n, vào pad từ phía W theo trục pad. |
| +5V | F.Cu | 0.4 | `U1.9 → z:C2.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `[3.465, 8.775] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R; cách chân GND tròn của header nguồn 0.515 mm và cách pad của hai tụ 0.96 mm. |
| VCAP | F.Cu | 0.25 | `U1.8 → C1.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U1.7 → [6.2, 6.5]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu. |
| GND | via, không track | — | `C2.2 → x=4.0` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → z:R1.2` | Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → ne 0.3 → y=2.1 → ne 0.3 → x=15.68 → se 3.02 → J2.3` | NRST chui dưới thân TSSOP (khe 4.25 mm), ra ở đầu trên chip, chạy dọc cạnh N, chéo xuống rồi 0.4 mm thẳng vào chân header. Không via. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=14.8 → d:J2.2` | Ra khỏi hàng pad 1.2 mm rồi gập 45° xuống header. Chỗ gập lùi về E 0.5 mm so với lõi T18: đoạn chéo này chạy song song với đoạn chéo của BTN_IN, ở chỗ cũ hai đoạn cách nhau 0.28 mm, ở đây 0.63 mm. |
| +5V | F.Cu | 0.4 | `[5.7875, 8.775] → se 1.125 → R2.1` | Nhánh +5V cho pull-up: tách khỏi đoạn thẳng 0.21 mm ngay sau mép pad tụ 100n, chéo xuống dưới hàng chân rồi thẳng tới pad 1 của pull-up và DỪNG ở đó. Trước đây nó đi tiếp tới header SWIM và chui giữa hai pad của R nối tiếp. |
| +5V | F.Cu | 0.4 | `[9.5, 9.9] → y=18.0 → se 0.4 → x=19.55 → ne 0.4 → J2.1` | +5V sang header SWIM đi vòng ngoài nút: tách vuông góc khỏi nhánh pull-up ở phía W của nút (cách pad nút 0.55 mm), xuống cạnh S, chạy dưới hàng pad GND của nút (khe 0.5 mm, cách mép board 0.75 mm), lên dọc cạnh E vào chân 1 của header từ phía dưới theo trục pad. Cột tín hiệu của nút không bị cắt, không via. |
| BTN_IN | F.Cu | 0.25 | `U1.13 → C3.1 → x=16.8 → se 0.6 → R3.2` | Chân 13 -> pad tụ -> R nối tiếp, 4.4 mm: thẳng qua pad tụ, vát 45° rồi xuống pad R từ phía trên theo trục pad. |
| BTN | F.Cu | 0.25 | `SW1.1#1 → SW1.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN | F.Cu | 0.25 | `R2.2 → y=13.4` | Pull-up xuống đường BTN. |
| BTN | F.Cu | 0.25 | `R3.1 → SW1.1#2` | R nối tiếp thẳng xuống tâm pad 1 bên phải của nút, vào pad theo trục pad. |
| GND | via, không track | — | `SW1.2#1 → n 1.1` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `SW1.2#2 → n 1.1` | Pad GND thứ hai của nút cách pad kia 6.3 mm: via riêng, cùng vị trí dưới thân nút. |
| GND | via, không track | — | `C3.2 → e 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.93, VCAP ×1.0, NRST ×1.27, SWIM ×1.08, BTN ×1.11, BTN_IN ×1.18.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−1.76): net +5V: track 46.0 mm so với cây ngắn nhất 23.8 mm (x1.93).
- **P_SAT_GAP** (−0.48): R3 (other) cách pad đích U1.13 3.14 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_EDGE** (−0.08): SW1 cách cạnh S 1.05 mm.

- NRST dài (x1.3) như T18.
- Đường +5V tới header SWIM dài 27 mm vì đi vòng quanh nút theo mép S và E: header nạp chỉ lấy vài chục mA; đổi lại R nối tiếp không phải vắt ngang đường nguồn và không cần via.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
