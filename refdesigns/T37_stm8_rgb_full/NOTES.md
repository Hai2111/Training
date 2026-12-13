# T37 stm8_rgb_full — thiết kế tham chiếu

> Tham chiếu singleRgbCtrl: USB-C+TVS, CH340C, STM8, 3 MOSFET, J2 RGB, SWIM, UART

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 92.5 · bố trí 99.6 · đi dây 86.7 |
| Board | 24.35 x 47.7 mm = 1161.5 mm² (dataset gợi ý 900 mm²; tổng courtyard 452.4 mm²) |
| Track / via | 109 đoạn, 271.1 mm / 66 via ({'gnd': 61, 'power': 2, 'signal': 2, 'sensitive': 1}) |
| Giao cắt ratsnest / HPWL | 15 / 271.2 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 8 |
| Nối đất (`refkit/ground.py`) | 20 pad GND dán, 20 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 61 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.3 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm; track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 3/3 tụ, 1/1 TVS đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 15/15 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 142.5 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 81.38 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn; cặp vi sai đang đi cặp: 0.0 / 15.82 mm có đồng khác net cách phía ngoài của cặp dưới 0.5 mm (đứng giữa hành lang), 0.0 mm bị dồn về một phía |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 61 via GND (18 cạnh pad GND, 28 via chắn, 15 via khâu) và 6 chân xuyên lỗ GND (5.77 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 2 pad có 0 via, 13 pad có 1 via, 5 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 367.8 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.55 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 8.7 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 261.6 mm track nguồn và cặp vi sai, 67.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 157.8 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 67 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `cbb46b90d886c4c5…`, chạy 2026-12-04T03:19:51Z; kèm luật riêng `board.kicad_dru` SHA256 `3f2b24d1991bd15e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1161 mm2 (gợi ý 900). Xếp dọc: USB-C + CH340C, header UART ở cạnh W, lõi STM8, ba kênh MOSFET, connector RGB ở cạnh S; header SWIM ở cạnh E. UART đi hết trên F.Cu và vào chân 2/3 của STM8 từ phía ngoài; mọi nhánh +5V tách khỏi một trunk chạy ngang ngay sau tụ bulk. Rộng hơn bản trước 1.1 mm và dài hơn 0.4 mm: header UART lùi vào 0.525 mm để hai làn UART đi phía W của nó (CH340C và lõi STM8 dời 0.5 mm về E theo), trunk +5V cạnh E cách pad header SWIM và cách mép board 0.5 mm, hàng MOSFET lùi xuống 0.4 mm cho PWMG.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 9.15, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 7.1, 10.65 | -90° | CC2: lệch 0.3 mm về W so với pad B5, khe 1.0 mm tới pad connector. Lệch để cặp D+/D- đi giữa hai điện trở CC cách pad CC2 0.7 mm (đứng thẳng dưới pad B5 thì pad chỉ cách track D+ 0.4 mm, còn phía W của điện trở để trống). |
| R1 | R_0603 5.1k | 10.1, 10.65 | -90° | CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho cột nguồn dưới pad VBUS phải), cách track D- 0.6 mm; khe 1.0 mm tới pad connector: thấp hơn bản trước 0.2 mm để mép trên pad cách nhánh nối hai pad D- 0.5 mm (trước 0.3 mm). |
| U1 | CH340C CH340C | 8.65, 17.7 | 0° | CH340C ngay dưới connector, tâm chip nằm trên trục của cặp D+/D-: cặp đi thẳng xuống giữa kênh dưới thân SOIC, cách hai hàng pad như nhau, rồi rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 4.05, 17.84 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| D1 | TVS_0402 TVS 5V | 12.085, 9.4 | 0° | TVS nằm ngang ngay dưới pad VBUS phải: cathode đúng trục pad VBUS (khe 0.66 mm), nằm TRÊN đường nguồn đi xuống; anode quay ra mép E, dưới chân vỏ connector. |
| C1 | C_0805 10u | 12.55, 10.87 | 0° | Tụ bulk nằm ngang ngay sau TVS: pad 1 thẳng dưới cathode TVS trên đường nguồn đi xuống (khe 0.43 mm), pad GND quay ra mép E. |
| C3 | C_0603 100n | 13.15, 14.03 | -90° | Tụ 100n của VCC đứng ngay ngoài đầu chân 16: pad 1 cùng tung độ chân 16 (khe 0.58 mm), pad GND quay xuống. Nguồn gặp pad tụ trước, rồi mới sang chân. |
| U2 | STM8S003F3 STM8S003F3P6 | 12.55, 30.2 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C4 | C_0603 1u | 7.25, 31.05 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C5 | C_0603 100n | 7.25, 34.05 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R3 | R_0603 10k | 5.7, 29.75 | 90° | R kéo NRST đứng dọc ở phía W cột tụ, pad 2 (NRST) ở trên, pad 1 (nguồn) ở dưới; cách chân 4 2.8 mm. Nó không còn đứng trước chân 2/3: hai đường UART vào hai chân đó xoè ra thành hai đoạn chéo cách nhau 0.5 mm thay vì lách qua khe 1.3 mm giữa pad R kéo và hàng chân. |
| J2 | HDR_4 SWIM | 21.75, 26.035 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| Q3 | AO3400A AO3400A | 11.1, 40.1 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R8 | R_0603 100 | 12.05, 36.6 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R9 | R_0603 10k | 10.0, 36.6 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm. |
| Q2 | AO3400A AO3400A | 14.7, 40.1 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R6 | R_0603 100 | 15.65, 36.6 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R7 | R_0603 10k | 13.6, 36.6 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm. |
| Q1 | AO3400A AO3400A | 18.3, 40.1 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R4 | R_0603 100 | 19.25, 36.6 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R5 | R_0603 10k | 17.2, 36.6 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm. |
| J4 | JST_PH_4 RGB | 18.7, 45.4 | 180° | Cạnh S, xoay 180°: chân 4-3-2 (B, G, R) từ W sang E trùng thứ tự ba kênh, chân 1 (+5V) ở đầu E, phía trunk nguồn. |
| J3 | HDR_3 UART_DEBUG | 3.125, 21.97 | 0° | Cạnh W; GND, UART_TX, UART_RX từ trên xuống. Hai làn UART đi xuống ở phía W của header; mỗi đường rẽ vào chân của nó từ phía W, đi xuyên pad và rời pad về phía E sang MCU: hai đường không bắt chéo, không đường nào phải lách giữa header và chip. Header lùi vào 0.525 mm so với bản trước để hai làn có chỗ: courtyard cách mép board 1.36 mm. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 1.01 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 1.01 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 0.66 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A4 | 1.72 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.68 mm | 1.5 / 3.0 mm | 2.13 mm |
| C3 | decoupling | U1.16 | 0.58 mm | 1.5 / 3.0 mm | 2.03 mm |
| C4 | decoupling | U2.8 | 1.22 mm | 1.5 / 3.0 mm | 2.44 mm |
| C5 | decoupling | U2.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R3 | other | U2.4 | 2.77 mm | 3.0 / 6.0 mm |  |
| R4 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R5 | gate | Q1.1 | 1.41 mm | 1.5 / 3.0 mm |  |
| R6 | gate | Q2.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R7 | gate | Q2.1 | 1.41 mm | 1.5 / 3.0 mm |  |
| R8 | gate | Q3.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R9 | gate | Q3.1 | 1.41 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.835 → x=10.445 → se 0.835 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. Đoạn ngang ở y = 5.675: cách chữ U của đường dữ liệu bên dưới 0.5 mm. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=9.200000000000001 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `[8.9, 8.8] → x=9.700000000000001 → ne 0.2 → J1.B7` | Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.B6 và J1.A7; đường tâm: y=18.035; rồi USB_DP: sw 0.3 → U1.5 | USB_DN: y=19.305 → sw 0.3 → U1.6` | Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. Cặp nằm giữa kênh dưới thân chip, cách đầu pad của hai hàng chân 1.125 mm mỗi bên. D+ (track phía W) rẽ sang W vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6; mỗi đuôi chéo 0.3 mm rồi đi thẳng theo trục pad. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | via, không track | — | `U1.1 → x=4.6000000000000005` | Chân GND của CH340C. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| CC2 | F.Cu | 0.25 | `J1.B5 → y=8.75 → sw 0.3 → R2.1` | Thẳng xuống qua khỏi hàng pad, chéo 0.3 mm về W sang cột điện trở (ra xa cặp D+/D-), 0.38 mm thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → sw 0.3 → R1.1` | Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm trên 0.4 mm: hai track rời hai pad kề nhau của connector), 0.38 mm thẳng vào pad theo trục pad. |
| GND | via, không track | — | `R2.2 → s 0.85` | Via GND của điện trở CC2 ngay dưới pad (khe 0.15 mm), phía trên chân 1 (GND) của CH340C. |
| GND | via, không track | — | `R1.2 → s 0.85` | Via GND của điện trở CC1 ngay dưới pad (khe 0.15 mm); cách pad chân 16 của CH340C 0.33 mm. |
| GND | via, không track | — | `D1.2 → e 0.9` | Anode TVS: via ngay ngoài đầu pad (khe 0.3 mm), thẳng dưới chân vỏ connector: dòng xung xuống mặt GND ngay tại TVS. |
| +5V | F.Cu | 0.4 | `C3.1 → U1.16` | Pad tụ 100n sang chân 16, 0.58 mm, vào đầu ngoài của pad đúng trục: nguồn -> tụ 100n -> chân VCC; tụ nằm trên đường, không treo sau chân. |
| GND | via, không track | — | `C3.2 → e 0.95` | Via hồi của tụ VCC ngay ngoài pad GND (khe 0.18 mm). |
| +5V | F.Cu | 0.5 | `J1.A4 → D1.1 → C1.1 → y=12.05 → se 0.3 → x=13.15` | Cột nguồn: pad VBUS phải -> pad cathode TVS -> pad tụ bulk, mỗi pad được đi XUYÊN (vào mép trên, ra mép dưới, đúng trục); rồi vát 45° sang E thành trunk chạy ngang giữa tụ bulk và chân 16 (cách pad GND của tụ 0.505 mm; pad chân 16 bên dưới cùng net). Trunk đi tiếp về E cho các tải khác của thiết kế. |
| +5V | F.Cu | 0.4 | `[13.15, 12.35] → C3.1` | Nhánh của CH340C tách khỏi trunk bằng chữ T vuông góc (sau pad tụ bulk): thẳng xuống pad tụ 100n, vào mép trên đúng trục. |
| GND | via, không track | — | `C1.2 → e 1.05` | Via hồi của tụ bulk ngay ngoài pad GND. |
| +5V | F.Cu | 0.4 | `U2.9 → z:C5.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `R3.1 → y=32.875 → se 0.4 → C5.1` | Nhánh nối pad 1 của R kéo NRST với pad tụ VDD, đi ngoài hai tụ, vát 45° rồi vào pad tụ từ phía W theo trục pad. |
| VCAP | F.Cu | 0.25 | `U2.8 → C4.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U2.7 → [8.35, 31.0]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu. |
| GND | via, không track | — | `C5.2 → x=6.15` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U2.4 → x=7.81 → nw 0.3 → R3.2` | Chân 4 thẳng ra W theo trục pad 1.14 mm, vát 45° lên 0.3 mm (song song với đoạn chéo của track chân 3, cách nó 0.5 mm; cách góc pad GND của tụ VCAP 0.56 mm), rồi chạy ngang vào pad 2 của R kéo từ phía E, vuông góc mép pad và đúng tâm pad. |
| SWIM | F.Cu | 0.25 | `U2.18 → J2.2` | Thẳng. |
| GATEB | F.Cu | 0.25 | `R8.2 → Q3.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATEB | F.Cu | 0.25 | `R8.2 → R9.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R9.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q3.2 → w 0.82 → n 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| GND | via, không track | — | `Q3.2 → w 0.82 → s 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| GATEG | F.Cu | 0.25 | `R6.2 → Q2.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATEG | F.Cu | 0.25 | `R6.2 → R7.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R7.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q2.2 → w 0.82 → n 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| GND | via, không track | — | `Q2.2 → w 0.82 → s 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| GATER | F.Cu | 0.25 | `R4.2 → Q1.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATER | F.Cu | 0.25 | `R4.2 → R5.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R5.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q1.2 → w 0.82 → n 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| GND | via, không track | — | `Q1.2 → w 0.82 → s 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| PWMB | F.Cu | 0.25 | `U2.1 → x=11.75 → se 0.3 → R8.1` | PD4 (chân 1) vào đầu trong của pad, đi dưới thân chip xuống thẳng R nối tiếp của kênh B. |
| PWMG | F.Cu | 0.25 | `U2.20 → x=13.850000000000001 → sw 0.3 → y=33.1 → se 2.1 → R6.1` | PD3 (chân 20) cũng đi dưới thân chip, ra ở đầu dưới (cách góc pad chân 11 0.5 mm; bản trước 0.23 mm), chéo 2.1 mm sang cột R nối tiếp của kênh G rồi 0.18 mm thẳng xuống pad theo trục pad. |
| PWMR | F.Cu | 0.25 | `U2.10 → x=10.9 → via → se 0.275 → x=18.35 → se 0.9 → via → R4.1` | PA3 (chân 10) nằm ở phía W của PWMB và PWMG nhưng kênh R ở phía E: thứ tự chân và thứ tự kênh không khớp, phải có một chỗ bắt chéo. PWMR xuống B.Cu bằng một via ở đầu trong của pad (cách pad 0.18 mm), đi 8.6 mm dưới PWMB và PWMG, lên lại ở via phía trên pad 1 của R nối tiếp kênh R rồi 1.08 mm thẳng vào pad theo trục linh kiện. Trước đây đường này chạy trên F.Cu, chui giữa hai pad của bốn điện trở. |
| LED_B | F.Cu | 0.6 | `Q3.3 → y=42.2 → w=0.8 → se 1.6 → J4.4` | Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm, một đoạn chéo 1.6 mm về hoành độ chân connector rồi thẳng xuống chân. |
| LED_G | F.Cu | 0.6 | `Q2.3 → y=42.2 → w=0.8 → J4.3` | Chân connector nằm ngay dưới chân D: một đường thẳng, cổ 0.6 mm tới khi cách mép pad 0.43 mm. |
| LED_R | F.Cu | 0.6 | `Q1.3 → y=42.2 → w=0.8 → sw 1.6 → J4.2` | Như kênh B, đối xứng. |
| +5V | F.Cu | 0.5 | `[13.15, 12.35] → [22.95, 12.35] → [23.35, 12.75] → [23.35, 39.45] → sw 4.65 → J4.1` | Trunk +5V đi tiếp về E sau chữ T của CH340C, rồi xuống dọc cạnh E (ngoài header SWIM), chéo 4.4 mm về cột chân 1 của connector RGB và thẳng xuống chân: pad VBUS -> TVS -> tụ bulk -> tải LED. Dòng LED không đi qua vùng MCU. |
| +5V | F.Cu | 0.5 | `[23.35, 26.035] → J2.1` | Nhánh 1.6 mm vào chân 1 của header SWIM. |
| +5V | F.Cu | 0.4 | `[15.6, 12.35] → y=24.9 → sw 0.4 → x=7.4 → via → s:4.3,29.2 → via → y=30.175 → se 0.4 → R3.1` | +5V của MCU tách khỏi trunk bằng chữ T vuông góc ngay sau tụ bulk (không chung đoạn nào với dòng LED), xuống dọc phía E CH340C, chạy ngang về W phía trên hai đường UART, rồi nhảy 5.2 mm qua B.Cu dưới hai đường UART (via trên cách đoạn chéo của UART_TX 0.55 mm; đoạn B.Cu cắt hai đường UART gần vuông góc) và lên lại ở via phía W R kéo NRST, ngay ngoài courtyard của header UART. Từ via xuống 1 mm, vát 45° rồi vào pad 1 của R kéo từ phía W đúng tâm pad; nhánh xuống tụ VDD rời chính pad đó (khối stm8_west). Nút nguồn của MCU bị vây kín trên F.Cu: bắc là hai đường UART, đông là cột chân, nam là các đường PWM; làn cũ dọc mép W chỉ tới được vì nó lấy nguồn ở pad VBUS trái, trước TVS và không qua tụ bulk. |
| UART_RX | F.Cu | 0.25 | `U1.2 → x=1.3 → sw 0.4 → y=26.55 → se 0.5 → J3.3 → x=6.705 → se 1.525 → U2.3` | TXD của CH340C xuống làn ngoài dọc cạnh W (cách mép board 0.525 mm, cách làn UART_TX 0.5 mm), qua khỏi chân 2 của header, vát 45° rồi vào chân 3 từ phía W đúng tâm pad; rời pad về E, chạy ngang 2.7 mm, một đoạn chéo 1.5 mm xuống hàng chân 3 rồi 0.72 mm thẳng vào chân 3 (PD6_RX) từ đầu ngoài của pad. Không via. Vùng trước chân 2-4 để trống (R kéo NRST đã dời sang phía W cột tụ): đoạn chéo này cách đoạn chéo của UART_TX và của NRST 0.5 mm mỗi bên. |
| UART_TX | F.Cu | 0.25 | `U1.3 → x=2.05 → sw 0.4 → y=24.11 → se 0.4 → J3.2 → x=5.235 → se 3.415 → U2.2` | RXD của CH340C xuống làn trong (cách pad tụ V3 1.8 mm, cách chân GND của header 0.5 mm), vát 45° rồi vào chân 2 của header từ phía W đúng tâm pad; rời pad về E 1.3 mm, rồi MỘT đoạn chéo 3.4 mm xuống hàng chân 2 và 0.3 mm thẳng vào chân 2 (PD5_TX) từ đầu ngoài của pad. Đoạn chéo cách chỗ UART_RX bắt đầu chéo và cách via +5V 0.5 mm. Làn ngoài ở CH340C tới chân thấp hơn ở header và ở STM8: hai đường lồng nhau, không bắt chéo, không via. (Trước lần soát thứ tám: hai đường đi hai bên header, sát pad header 0.225 mm, rồi chạy cách nhau 0.2 mm tới MCU. Sau đợt một của lần soát đó chúng vẫn chụm lại 0.2 mm trong khe 1.3 mm giữa pad R kéo NRST và hàng chân.) |
| NRST | F.Cu | 0.25 | `U2.4 → s:11.100000000000001,29.4 → via → d:J2.3` | NRST cũng xuống B.Cu dưới thân chip và đi thẳng tới chân xuyên lỗ của header SWIM: một via, đặt cách track PWMB 0.525 mm (bản trước 0.38 mm). |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.56, CC1 ×1.05, CC2 ×1.05, USB_DP ×1.33, USB_DN ×1.24, V3 ×1.0, VCAP ×1.0, NRST ×1.05, SWIM ×1.0, UART_TX ×1.34, UART_RX ×1.36, PWMR ×1.16, GATER ×1.0, LED_R ×1.08, PWMG ×1.3, GATEG ×1.0, LED_G ×1.0, PWMB ×1.21, GATEB ×1.0, LED_B ×1.08.

Cặp vi sai USB_DP/USB_DN: 15.84 mm / 16.45 mm, lệch 0.6 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 10.34 mm = 62.9 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 6.1071 mm trên 16.4471 mm, skew -0.6022 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−13): 3 via trên net tín hiệu, 2 via trên net nguồn.
- **P_EDGE** (−0.44): J3 cách cạnh W 1.35 mm.
- **R_DETOUR** (−0.22): net +5V: track 98.5 mm so với cây ngắn nhất 63.0 mm (x1.56).
- **R_DETOUR** (−0.05): net UART_RX: track 26.7 mm so với cây ngắn nhất 19.6 mm (x1.36).
- **R_DETOUR** (−0.03): net USB_DP: track 15.8 mm so với cây ngắn nhất 11.9 mm (x1.33).
- **R_DETOUR** (−0.03): net UART_TX: track 22.2 mm so với cây ngắn nhất 16.6 mm (x1.34).
- **R_DETOUR** (−0.0): net PWMG: track 11.1 mm so với cây ngắn nhất 8.5 mm (x1.30).

- Ba via tín hiệu: một trên NRST (đầu kia của đoạn B.Cu là chân xuyên lỗ của header SWIM) và hai trên PWMR (bắt chéo PWMB và PWMG).
- Hai via nguồn trên nhánh +5V của MCU (nhảy 5.2 mm dưới hai đường UART): đổi lấy thứ tự pad VBUS -> TVS -> tụ bulk -> tải cho MCU mà không phải cho nguồn MCU đi chung trunk với dòng LED. Hai cách không via đều kém hơn: lấy nguồn MCU ở cuối trunk LED (chung 45 mm với dòng PWM của LED) hoặc một làn riêng 100 mm vòng quanh board.
- Header UART nằm phía trên hàng chân 2/3 để hai đường UART đi trên F.Cu vào hai chân đó từ phía ngoài; đổi lại bỏ được hai via UART.
- R kéo NRST cách chân 4 2.8 mm (trước 1.37 mm) và nguồn của MCU đi xuyên pad 1 của nó: đổi lấy vùng trước chân 2-4 trống cho hai đường UART và NRST xoè ra cách nhau 0.5 mm.
- P_EDGE: courtyard của header UART cách cạnh W 1.36 mm (quá mức 1.0 mm): hai làn UART đi giữa header và mép board với khe 0.5 mm mỗi phía cần 2.275 mm tới mép pad.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Dòng LED RGB không có trong topology: trunk +5V 0.5 mm (~1.4 A theo IPC-2221) và track tải 0.8 mm; mỗi chân S hai via 0.3 mm (~3.0 A).
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
