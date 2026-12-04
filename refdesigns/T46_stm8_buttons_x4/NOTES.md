# T46 stm8_buttons_x4 — thiết kế tham chiếu

> STM8 + 4 nút nhấn RC lặp lại

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 89.9 · bố trí 78.8 · đi dây 98.9 |
| Board | 41.15 x 21.35 mm = 878.6 mm² (dataset gợi ý 900 mm²; tổng courtyard 383.1 mm²) |
| Track / via | 76 đoạn, 264.6 mm / 31 via ({'gnd': 31}) |
| Giao cắt ratsnest / HPWL | 4 / 261.4 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 13 |
| Nối đất (`refkit/ground.py`) | 15 pad GND dán, 15 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 31 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.3 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 156.95 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 73.11 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 31 via GND (14 cạnh pad GND, 4 via chắn, 13 via khâu) và 2 chân xuyên lỗ GND (3.76 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 15 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 139.2 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.57 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 9.0 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 184.8 mm track nguồn và cặp vi sai, 9.9 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 111.4 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 58 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `19038fffa73ed0bc…`, chạy 2026-12-04T03:14:10Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 879 mm2 (gợi ý 900). Chiều rộng do bốn nút xếp một hàng ở cạnh S quyết định; các nút cách nhau 9.6 mm để ngón +5V đi lên giữa chúng. Lần soát thứ tám: board 39.8 x 20.9 -> 40.25 x 21.35 mm để thanh cái +5V cạnh S và đoạn +5V cạnh E cách pad của nút và cách mép board 0.5 mm (trước: 0.3 mm tới pad, 0.25 mm tới mép, suốt 46 mm). Đợt hai: bước nút 9.3 -> 9.6 mm (board 40.25 -> 41.15 mm): ngón +5V cách pad nút 0.6 mm mỗi bên và đi thẳng một mạch vào pad 1 của pull-up (trước: 0.45 mm mỗi bên rồi lệch 0.15 mm sang cột pull-up, cách góc pad nút 0.42 mm).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 5.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.1, 6.55 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C2 | C_0603 100n | 5.1, 9.55 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 4.29, 3.7 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.29 mm). Lệch 0.04 mm về E so với bản trước: nhánh +5V lên pad 1 của nó đi cách chân GND tròn của header nguồn 0.515 mm (trước 0.475 mm suốt 0.55 mm). Không hạ R xuống được: courtyard của nó đã sát courtyard header (0.005 mm). |
| J1 | HDR_2 5V | 1.9, 8.775 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 38.6, 10.4 | 180° | Cạnh E, xoay 180°: NRST đến từ phía trên chip, nguồn đến từ phía dưới, không net nào bắt chéo. |
| C3 | C_0603 100n | 15.775, 8.15 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R3 | R_0603 1k | 15.0, 10.4 | 90° | R nối tiếp đứng trên cột tín hiệu của nó: pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. Không track nào đi giữa hai pad. |
| R2 | R_0603 10k | 2.725, 13.55 | 0° | Pull-up nằm ngang ngay trên pad 1 bên trái của nút: pad 2 thẳng trên pad nút, pad 1 nằm trên ngón +5V đi lên từ thanh cái cạnh S. |
| SW1 | BTN_6x6 BTN1 | 6.7, 17.3 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) quay ra mép. Khe 1.6 mm tới pad của nút bên cạnh là làn của ngón +5V. |
| C4 | C_0603 100n | 18.775, 8.15 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R5 | R_0603 1k | 18.0, 10.4 | 90° | R nối tiếp đứng trên cột tín hiệu của nó: pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. Không track nào đi giữa hai pad. |
| R4 | R_0603 10k | 12.325, 13.55 | 0° | Pull-up nằm ngang ngay trên pad 1 bên trái của nút: pad 2 thẳng trên pad nút, pad 1 nằm trên ngón +5V đi lên từ thanh cái cạnh S. |
| SW2 | BTN_6x6 BTN2 | 16.3, 17.3 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) quay ra mép. Khe 1.6 mm tới pad của nút bên cạnh là làn của ngón +5V. |
| C5 | C_0603 100n | 21.775, 8.15 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R7 | R_0603 1k | 21.0, 10.4 | 90° | R nối tiếp đứng trên cột tín hiệu của nó: pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. Không track nào đi giữa hai pad. |
| R6 | R_0603 10k | 21.925, 13.55 | 0° | Pull-up nằm ngang ngay trên pad 1 bên trái của nút: pad 2 thẳng trên pad nút, pad 1 nằm trên ngón +5V đi lên từ thanh cái cạnh S. |
| SW3 | BTN_6x6 BTN3 | 25.9, 17.3 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) quay ra mép. Khe 1.6 mm tới pad của nút bên cạnh là làn của ngón +5V. |
| C6 | C_0603 100n | 24.775, 8.15 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R9 | R_0603 1k | 24.0, 10.4 | 90° | R nối tiếp đứng trên cột tín hiệu của nó: pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. Không track nào đi giữa hai pad. |
| R8 | R_0603 10k | 31.525, 13.55 | 0° | Pull-up nằm ngang ngay trên pad 1 bên trái của nút: pad 2 thẳng trên pad nút, pad 1 nằm trên ngón +5V đi lên từ thanh cái cạnh S. |
| SW4 | BTN_6x6 BTN4 | 35.5, 17.3 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) quay ra mép. Khe 1.6 mm tới pad của nút bên cạnh là làn của ngón +5V. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.33 mm | 3.0 / 6.0 mm |  |
| R3 | other | U1.13 | 1.73 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.13 | 0.57 mm | 3.0 / 6.0 mm |  |
| R5 | other | U1.14 | 4.21 mm | 3.0 / 6.0 mm |  |
| C4 | cap_signal | U1.14 | 3.64 mm | 3.0 / 6.0 mm |  |
| R7 | other | U1.15 | 7.16 mm | 3.0 / 6.0 mm |  |
| C5 | cap_signal | U1.15 | 6.71 mm | 3.0 / 6.0 mm |  |
| R9 | other | U1.16 | 10.18 mm | 3.0 / 6.0 mm |  |
| C6 | cap_signal | U1.16 | 9.78 mm | 3.0 / 6.0 mm |  |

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
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → ne 0.3 → y=2.1 → ne 0.3 → x=33.83 → se 3.52 → J2.3` | NRST chui dưới thân TSSOP (khe 4.25 mm), ra ở đầu trên chip, chạy dọc cạnh N, chéo xuống rồi 0.4 mm thẳng vào chân header. Không via. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=33.565 → se 3.785 → J2.2` | Thẳng ra E phía trên bốn cột RC, chéo xuống rồi 0.4 mm thẳng vào chân header. |
| BTN1_IN | F.Cu | 0.25 | `U1.13 → x=14.8 → se 0.2 → C3.1 → R3.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. Phía trên chân 16 còn 1.3 mm trống tới đường SWIM: đường của nút 3 nhích lên 0.2 mm, của nút 4 nhích lên 0.4 mm ngay ngoài hàng pad, để ba đường dài cách nhau và cách SWIM 0.6-0.65 mm (trước lần soát thứ tám: 0.4 mm suốt 5.8 mm, phía trên còn 1.05 mm). |
| BTN1 | F.Cu | 0.25 | `R3.1 → y=12.05 → sw 0.4 → x=3.95 → sw 0.4 → R2.2 → SW1.1#1` | Nút 1 ở xa nhất về W: rời R nối tiếp thẳng xuống, chạy ngang ở làn trên (phía trên pull-up của nút 2, khe 0.5 mm), vát 45° rồi thẳng xuống qua pad 2 của pull-up tới pad nút. |
| BTN1 | F.Cu | 0.25 | `SW1.1#1 → SW1.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| GND | via, không track | — | `C3.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| BTN2_IN | F.Cu | 0.25 | `U1.14 → x=17.8 → se 0.2 → C4.1 → R5.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. Phía trên chân 16 còn 1.3 mm trống tới đường SWIM: đường của nút 3 nhích lên 0.2 mm, của nút 4 nhích lên 0.4 mm ngay ngoài hàng pad, để ba đường dài cách nhau và cách SWIM 0.6-0.65 mm (trước lần soát thứ tám: 0.4 mm suốt 5.8 mm, phía trên còn 1.05 mm). |
| BTN2 | F.Cu | 0.25 | `R5.1 → y=13.15 → sw 0.4 → R4.2 → SW2.1#1` | Nút 2: xuống tới hàng pull-up, vát 45° rồi chạy ngang vào pad 2 của pull-up theo trục linh kiện; từ pad đó thẳng xuống pad nút. |
| BTN2 | F.Cu | 0.25 | `SW2.1#1 → SW2.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| +5V | F.Cu | 0.4 | `[11.5, 20.4] → R4.1` | Ngón +5V: tách khỏi thanh cái cạnh S và đi MỘT ĐƯỜNG THẲNG lên pad 1 của pull-up, đúng giữa khe 1.6 mm giữa pad của hai nút kề nhau (0.6 mm mỗi bên). Trước lần soát thứ tám: 0.3 mm bên này, 0.6 mm bên kia; sau đợt một: 0.45 mm mỗi bên rồi lệch 0.15 mm sang cột pull-up. |
| GND | via, không track | — | `C4.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| BTN3_IN | F.Cu | 0.25 | `U1.15 → x=14.5 → ne 0.2 → x=20.8 → se 0.2 → C5.1 → R7.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. Phía trên chân 16 còn 1.3 mm trống tới đường SWIM: đường của nút 3 nhích lên 0.2 mm, của nút 4 nhích lên 0.4 mm ngay ngoài hàng pad, để ba đường dài cách nhau và cách SWIM 0.6-0.65 mm (trước lần soát thứ tám: 0.4 mm suốt 5.8 mm, phía trên còn 1.05 mm). |
| BTN3 | F.Cu | 0.25 | `R7.1 → y=12.05 → se 0.4 → x=22.35 → se 0.4 → R6.2 → SW3.1#1` | Nút 3 lệch 1.75 mm về E so với cột của nó (bước nút 9.6 mm): như nút 4, rời R nối tiếp thẳng xuống, chạy ngang 0.95 mm ở làn trên (phía trên pad 1 của pull-up, khe 0.5 mm), vát 45° rồi thẳng xuống qua pad 2 của pull-up tới pad nút. (Với bước 9.3 mm độ lệch là 1.15 mm, vừa một đoạn chéo.) |
| BTN3 | F.Cu | 0.25 | `SW3.1#1 → SW3.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| +5V | F.Cu | 0.4 | `[21.1, 20.4] → R6.1` | Ngón +5V: tách khỏi thanh cái cạnh S và đi MỘT ĐƯỜNG THẲNG lên pad 1 của pull-up, đúng giữa khe 1.6 mm giữa pad của hai nút kề nhau (0.6 mm mỗi bên). Trước lần soát thứ tám: 0.3 mm bên này, 0.6 mm bên kia; sau đợt một: 0.45 mm mỗi bên rồi lệch 0.15 mm sang cột pull-up. |
| GND | via, không track | — | `C5.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| BTN4_IN | F.Cu | 0.25 | `U1.16 → x=14.2 → ne 0.4 → x=23.8 → se 0.2 → C6.1 → R9.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. Phía trên chân 16 còn 1.3 mm trống tới đường SWIM: đường của nút 3 nhích lên 0.2 mm, của nút 4 nhích lên 0.4 mm ngay ngoài hàng pad, để ba đường dài cách nhau và cách SWIM 0.6-0.65 mm (trước lần soát thứ tám: 0.4 mm suốt 5.8 mm, phía trên còn 1.05 mm). |
| BTN4 | F.Cu | 0.25 | `R9.1 → y=12.05 → se 0.4 → x=31.95 → se 0.4 → R8.2 → SW4.1#1` | Nút 4 ở xa nhất về E: đối xứng với nút 1, chạy ngang ở làn trên rồi xuống qua pad 2 của pull-up tới pad nút. |
| BTN4 | F.Cu | 0.25 | `SW4.1#1 → SW4.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| +5V | F.Cu | 0.4 | `[30.7, 20.4] → R8.1` | Ngón +5V: tách khỏi thanh cái cạnh S và đi MỘT ĐƯỜNG THẲNG lên pad 1 của pull-up, đúng giữa khe 1.6 mm giữa pad của hai nút kề nhau (0.6 mm mỗi bên). Trước lần soát thứ tám: 0.3 mm bên này, 0.6 mm bên kia; sau đợt một: 0.45 mm mỗi bên rồi lệch 0.15 mm sang cột pull-up. |
| GND | via, không track | — | `C6.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.4 | `J1.1 → R2.1 → y=20.0 → se 0.4 → x=39.8 → ne 0.4 → y=10.8 → nw 0.4 → J2.1` | +5V đi vòng ngoài thay cho đường ngang giữa chip và nút: từ chân vuông của header nguồn thẳng xuống dọc cạnh W qua pad 1 của pull-up nút 1, chạy dọc cạnh S dưới hàng pad GND của nút (thanh cái cho ba ngón; cách pad 0.5 mm, cách mép board 0.75 mm), lên dọc cạnh E (cách pad nút 4 0.5 mm) rồi vào chân 1 của header SWIM theo trục pad. Không cắt cột tín hiệu nào, không via. |
| GND | via, không track | — | `SW1.2#1 → n 1.1` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `SW1.2#2 → n 1.1` | Mỗi pad GND của nút một via ngay phía trên pad, dưới thân nút (hai pad cách nhau 6.3 mm). |
| GND | via, không track | — | `SW2.2#1 → n 1.1` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `SW2.2#2 → n 1.1` | Mỗi pad GND của nút một via ngay phía trên pad, dưới thân nút (hai pad cách nhau 6.3 mm). |
| GND | via, không track | — | `SW3.2#1 → n 1.1` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `SW3.2#2 → n 1.1` | Mỗi pad GND của nút một via ngay phía trên pad, dưới thân nút (hai pad cách nhau 6.3 mm). |
| GND | via, không track | — | `SW4.2#1 → n 1.1` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `SW4.2#2 → n 1.1` | Mỗi pad GND của nút một via ngay phía trên pad, dưới thân nút (hai pad cách nhau 6.3 mm). |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.83, VCAP ×1.0, NRST ×1.13, SWIM ×1.05, BTN1 ×1.45, BTN1_IN ×1.16, BTN2 ×1.3, BTN2_IN ×1.18, BTN3 ×1.06, BTN3_IN ×1.21, BTN4 ×1.09, BTN4_IN ×1.23.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−4.55): R7 (other) cách pad đích U1.15 7.16 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): C5 (cap_signal) cách pad đích U1.15 6.71 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): R9 (other) cách pad đích U1.16 10.18 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): C6 (cap_signal) cách pad đích U1.16 9.78 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−1.83): R5 (other) cách pad đích U1.14 4.21 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−0.97): C4 (cap_signal) cách pad đích U1.14 3.64 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **R_DETOUR** (−0.74): net +5V: track 92.4 mm so với cây ngắn nhất 50.4 mm (x1.83).
- **R_DETOUR** (−0.21): net BTN1: track 21.5 mm so với cây ngắn nhất 14.8 mm (x1.45).
- **P_EDGE** (−0.04): SW1 cách cạnh S 1.05 mm.
- **P_EDGE** (−0.04): SW2 cách cạnh S 1.05 mm.
- **P_EDGE** (−0.04): SW3 cách cạnh S 1.05 mm.
- **P_EDGE** (−0.04): SW4 cách cạnh S 1.05 mm.

- Tụ và R nối tiếp của nút 2–4 cách chân MCU 3.6–9.7 mm: bốn chân PC3–PC6 cách nhau 0.65 mm, mỗi cột R cần 3.0 mm; chỉ cột đầu tiên ở sát chân.
- NRST và SWIM dài 31 mm: header SWIM nằm sát cạnh E của board rộng 41.15 mm.
- Board rộng hơn 2.2 mm và cao hơn 1.4 mm so với bản có R nối tiếp vắt ngang đường +5V: ba khe giữa các nút mở từ 0.5 lên 1.6 mm cho ngón +5V, và hàng pull-up cùng thanh cái cạnh S cần thêm chiều cao. Đổi lại không track nào đi giữa hai pad của một linh kiện và không cần via.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
