# T26 ch340c_stm8 — thiết kế tham chiếu

> CH340C nối chéo UART với STM8, 1k chống tranh chấp với header ngoài

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 97.9 · bố trí 100.0 · đi dây 96.3 |
| Board | 18.75 x 34.6 mm = 648.8 mm² (dataset gợi ý 900 mm²; tổng courtyard 316.0 mm²) |
| Track / via | 76 đoạn, 161.7 mm / 28 via ({'gnd': 27, 'sensitive': 1}) |
| Giao cắt ratsnest / HPWL | 5 / 174.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 4 |
| Nối đất (`refkit/ground.py`) | 14 pad GND dán, 14 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 27 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.3 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 3/3 tụ, 1/1 TVS đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 13/13 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 78.84 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 52.49 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn; cặp vi sai đang đi cặp: 0.0 / 15.82 mm có đồng khác net cách phía ngoài của cặp dưới 0.5 mm (đứng giữa hành lang), 0.0 mm bị dồn về một phía |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 27 via GND (9 cạnh pad GND, 10 via chắn, 8 via khâu) và 5 chân xuyên lỗ GND (4.93 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 2 pad có 0 via, 10 pad có 1 via, 2 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 125.8 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.5 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 9.6 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 200.3 mm track nguồn và cặp vi sai, 25.6 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 100.0 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 46 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `59e208ded2a2bd45…`, chạy 2026-12-04T03:19:35Z; kèm luật riêng `board.kicad_dru` SHA256 `4f0dfebd33ed2ab2…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 649 mm2 (gợi ý 900). Xếp dọc: USB-C, CH340C, STM8; UART đi xuống dọc cạnh W, +5V đi xuống dọc cạnh E qua header SWIM rồi vòng phía nam chip tới tụ VDD. Rộng hơn bản trước 0.65 mm và dài hơn 0.7 mm: các làn dọc mép board cách mép 0.75 mm và cách pad bên trong 0.5 mm; hai làn UART cách nhau 0.55 mm.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 8.55, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 6.5, 10.65 | -90° | CC2: lệch 0.3 mm về W so với pad B5, khe 1.0 mm tới pad connector. Lệch để cặp D+/D- đi giữa hai điện trở CC cách pad CC2 0.7 mm (đứng thẳng dưới pad B5 thì pad chỉ cách track D+ 0.4 mm, còn phía W của điện trở để trống). |
| R1 | R_0603 5.1k | 9.5, 10.65 | -90° | CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho cột nguồn dưới pad VBUS phải), cách track D- 0.6 mm; khe 1.0 mm tới pad connector: thấp hơn bản trước 0.2 mm để mép trên pad cách nhánh nối hai pad D- 0.5 mm (trước 0.3 mm). |
| U1 | CH340C CH340C | 8.05, 17.7 | 0° | CH340C ngay dưới connector, tâm chip nằm trên trục của cặp D+/D-: cặp đi thẳng xuống giữa kênh dưới thân SOIC, cách hai hàng pad như nhau, rồi rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 3.45, 17.84 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| D1 | TVS_0402 TVS 5V | 11.485, 9.4 | 0° | TVS nằm ngang ngay dưới pad VBUS phải: cathode đúng trục pad VBUS (khe 0.66 mm), nằm TRÊN đường nguồn đi xuống; anode quay ra mép E, dưới chân vỏ connector. |
| C1 | C_0805 10u | 11.95, 10.87 | 0° | Tụ bulk nằm ngang ngay sau TVS: pad 1 thẳng dưới cathode TVS trên đường nguồn đi xuống (khe 0.43 mm), pad GND quay ra mép E. |
| C3 | C_0603 100n | 12.55, 14.03 | -90° | Tụ 100n của VCC đứng ngay ngoài đầu chân 16: pad 1 cùng tung độ chân 16 (khe 0.58 mm), pad GND quay xuống. Nguồn gặp pad tụ trước, rồi mới sang chân. |
| R4 | R_0603 1k | 2.725, 14.525 | 180° | R 1k của TXD ngay trước chân 2, thẳng hàng, khe 0.65 mm. |
| R5 | R_0603 1k | 3.5, 22.325 | 90° | R 1k của PD5_TX đứng nối tiếp trên làn trong, giữa hai chip: CH_RX vào pad 2 từ phía W, UART_TX rời pad 1 xuống chân 2. UART_RX đi vòng phía W của nó (đoạn chéo cách góc pad 1 1.3 mm); không track nào đi giữa hai pad. |
| U2 | STM8S003F3 STM8S003F3P6 | 8.0, 27.85 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C4 | C_0603 1u | 2.7, 28.7 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C5 | C_0603 100n | 2.7, 31.7 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R3 | R_0603 10k | 1.025, 27.4 | 90° | R kéo NRST đứng dọc ở phía W cột tụ, pad 2 (NRST) ở trên, pad 1 (nguồn) ở dưới; cách chân 4 2.8 mm. Nó không còn đứng trước chân 2/3: hai đường UART vào hai chân đó xoè ra thành hai đoạn chéo cách nhau 0.5 mm thay vì lách qua khe 1.3 mm giữa pad R kéo và hàng chân. |
| J2 | HDR_4 SWIM | 16.2, 31.75 | 180° | Cạnh E, xoay 180°: +5V ở dưới cùng (làn +5V dọc cạnh E vào chân này rồi đi tiếp sang MCU ở phía nam chip), rồi SWIM, NRST, GND lên trên. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 1.01 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 1.01 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 0.66 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A4 | 1.72 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.68 mm | 1.5 / 3.0 mm | 2.13 mm |
| C3 | decoupling | U1.16 | 0.58 mm | 1.5 / 3.0 mm | 2.03 mm |
| C4 | decoupling | U2.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C5 | decoupling | U2.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R3 | other | U2.4 | 2.9 mm | 3.0 / 6.0 mm |  |
| R4 | other | U1.2 | 0.65 mm | 3.0 / 6.0 mm |  |
| R5 | other | U2.2 | 1.87 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.835 → x=9.845 → se 0.835 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. Đoạn ngang ở y = 5.675: cách chữ U của đường dữ liệu bên dưới 0.5 mm. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=8.600000000000001 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `[8.3, 8.8] → x=9.100000000000001 → ne 0.2 → J1.B7` | Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.B6 và J1.A7; đường tâm: y=18.035; rồi USB_DP: sw 0.3 → U1.5 | USB_DN: y=19.305 → sw 0.3 → U1.6` | Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. Cặp nằm giữa kênh dưới thân chip, cách đầu pad của hai hàng chân 1.125 mm mỗi bên. D+ (track phía W) rẽ sang W vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6; mỗi đuôi chéo 0.3 mm rồi đi thẳng theo trục pad. |
| V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | via, không track | — | `U1.1 → x=4.000000000000001` | Chân GND của CH340C. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| CC2 | F.Cu | 0.25 | `J1.B5 → y=8.75 → sw 0.3 → R2.1` | Thẳng xuống qua khỏi hàng pad, chéo 0.3 mm về W sang cột điện trở (ra xa cặp D+/D-), 0.38 mm thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → sw 0.3 → R1.1` | Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm trên 0.4 mm: hai track rời hai pad kề nhau của connector), 0.38 mm thẳng vào pad theo trục pad. |
| GND | via, không track | — | `R2.2 → s 0.85` | Via GND của điện trở CC2 ngay dưới pad (khe 0.15 mm), phía trên chân 1 (GND) của CH340C. |
| GND | via, không track | — | `R1.2 → s 0.85` | Via GND của điện trở CC1 ngay dưới pad (khe 0.15 mm); cách pad chân 16 của CH340C 0.33 mm. |
| GND | via, không track | — | `D1.2 → e 0.9` | Anode TVS: via ngay ngoài đầu pad (khe 0.3 mm), thẳng dưới chân vỏ connector: dòng xung xuống mặt GND ngay tại TVS. |
| +5V | F.Cu | 0.4 | `C3.1 → U1.16` | Pad tụ 100n sang chân 16, 0.58 mm, vào đầu ngoài của pad đúng trục: nguồn -> tụ 100n -> chân VCC; tụ nằm trên đường, không treo sau chân. |
| GND | via, không track | — | `C3.2 → e 0.95` | Via hồi của tụ VCC ngay ngoài pad GND (khe 0.18 mm). |
| +5V | F.Cu | 0.5 | `J1.A4 → D1.1 → C1.1 → y=12.05 → se 0.3 → x=12.55` | Cột nguồn: pad VBUS phải -> pad cathode TVS -> pad tụ bulk, mỗi pad được đi XUYÊN (vào mép trên, ra mép dưới, đúng trục); rồi vát 45° sang E thành trunk chạy ngang giữa tụ bulk và chân 16 (cách pad GND của tụ 0.505 mm; pad chân 16 bên dưới cùng net). Trunk đi tiếp về E cho các tải khác của thiết kế. |
| +5V | F.Cu | 0.4 | `[12.55, 12.35] → C3.1` | Nhánh của CH340C tách khỏi trunk bằng chữ T vuông góc (sau pad tụ bulk): thẳng xuống pad tụ 100n, vào mép trên đúng trục. |
| GND | via, không track | — | `C1.2 → e 1.05` | Via hồi của tụ bulk ngay ngoài pad GND. |
| +5V | F.Cu | 0.4 | `U2.9 → z:C5.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `R3.1 → [1.025, 30.925] → C5.1` | Đường dọc ngoài hai tụ nối pad 1 của R kéo NRST xuống ngang pad tụ VDD rồi rẽ vuông góc vào pad tụ từ phía W theo trục pad. Nguồn của thiết kế đến đúng góc này từ phía dưới, nên góc thành chữ T: nguồn -> pad tụ 100n -> chân VDD; R kéo lấy nguồn ở đầu trên đường dọc. |
| VCAP | F.Cu | 0.25 | `U2.8 → C4.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U2.7 → [3.8, 28.65]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu. |
| GND | via, không track | — | `C5.2 → x=3.8 → n 0.075` | Via hồi của tụ 100n ở phía E pad GND (khe 0.33 mm), giữa cột tụ và cột chân: phía W là đường nguồn đi dọc. |
| NRST | F.Cu | 0.25 | `U2.4 → x=3.26 → nw 0.3 → R3.2` | Chân 4 thẳng ra W theo trục pad 1.14 mm, vát 45° lên 0.3 mm (song song với đoạn chéo của track chân 3, cách nó 0.5 mm; cách góc pad GND của tụ VCAP 0.56 mm), rồi chạy ngang vào pad 2 của R kéo từ phía E, vuông góc mép pad và đúng tâm pad. |
| CH_TX | F.Cu | 0.25 | `U1.2 → R4.1` | Thẳng, 0.65 mm. |
| UART_RX | F.Cu | 0.25 | `R4.2 → y=15.2 → sw 0.7 → y=23.745 → se 2.48 → U2.3` | Sau R4 đi thẳng xuống 0.2 mm, chéo 0.7 mm ra làn ngoài (cách mép board 0.825 mm, cách làn CH_RX 0.55 mm), xuống qua khỏi R5, rồi MỘT đoạn chéo 2.5 mm tới hàng chân 3 và 0.72 mm thẳng vào chân 3 (PD6_RX) từ đầu ngoài của pad. Vùng trước chân 2-4 để trống (R kéo NRST đã dời sang phía W cột tụ): đoạn chéo cách track UART_TX và đoạn chéo của NRST 0.5 mm mỗi bên. Làn ngoài ở CH340C (chân 2, phía trên) tới chân thấp hơn ở STM8 (chân 3): hai đường UART lồng nhau, không cần bắt chéo. (Trước đợt hai của lần soát thứ tám: UART_RX lách qua khe 1.3 mm giữa pad R kéo NRST và hàng chân, cách pad 0.25 mm và cách UART_TX 0.2 mm.) |
| CH_RX | F.Cu | 0.25 | `U1.3 → x=2.4000000000000004 → sw 0.4 → y=21.1 → se 0.4 → R5.2` | RXD xuống làn trong (cách làn UART_RX 0.55 mm, cách pad tụ V3 0.85 mm), đi qua khỏi via GND của tụ V3 rồi mới vát 45° và vào pad 2 của R5 từ phía W, vuông góc mép pad và đúng tâm pad. (Đi chéo sớm hơn để vào pad từ phía trên thì đoạn chéo chỉ cách via đó 0.41 mm.) |
| UART_TX | F.Cu | 0.25 | `R5.1 → y=24.975 → se 0.6 → U2.2` | Rời pad 1 của R5 thẳng xuống theo trục linh kiện 1.4 mm, một đoạn chéo 0.6 mm tới hàng chân 2 rồi 0.3 mm thẳng vào chân 2 (PD5_TX) từ đầu ngoài của pad: 2.7 mm. Cuối đoạn thẳng cách đoạn chéo của UART_RX 0.5 mm. |
| +5V | F.Cu | 0.4 | `[12.55, 12.35] → x=17.400000000000002 → se 0.4 → y=31.25 → sw 0.5 → J2.1` | Trunk +5V đi tiếp về E sau chữ T của CH340C, vát 45°, xuống dọc cạnh E phía ngoài header SWIM (cách các chân 0.55 mm, cách mép board 0.75 mm), vát 45° rồi thẳng vào chân 1 của header từ phía E. Mọi tải của STM8 nằm sau pad tụ bulk; không tải nào lấy nguồn từ pad VBUS trái. |
| +5V | F.Cu | 0.4 | `J2.1 → x=6.3 → sw 1.9 → x=1.425 → nw 0.4 → [1.025, 30.925]` | +5V đi XUYÊN qua chân 1 của header SWIM rồi sang MCU: chạy ngang phía nam chip, chéo 1.9 mm xuống dưới pad GND của tụ VDD (khe 0.525 mm; cách mép board 0.75 mm), vòng ra ngoài cột tụ, vát 45° rồi lên dọc mép W tới điểm rẽ vào pad tụ VDD. Phía bắc nút nguồn của MCU bị hai đường UART vây kín, nên nguồn đến từ phía nam. Không via. |
| SWIM | F.Cu | 0.25 | `U2.18 → x=11.9 → d:J2.2` | Ra khỏi hàng pad rồi gập 45° xuống header. |
| NRST | F.Cu | 0.25 | `U2.4 → x=6.5 → via → s:J2.3` | Hai làn dưới thân chip đã dùng cho UART và phía nam dùng cho +5V: NRST xuống B.Cu bằng một via dưới thân chip và đi thẳng tới chân xuyên lỗ của header (không cần via thứ hai). |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.44, CC1 ×1.05, CC2 ×1.05, USB_DP ×1.33, USB_DN ×1.24, V3 ×1.0, VCAP ×1.0, NRST ×1.01, SWIM ×1.08, CH_TX ×1.0, UART_RX ×1.19, UART_TX ×1.27, CH_RX ×1.7.

Cặp vi sai USB_DP/USB_DN: 15.84 mm / 16.45 mm, lệch 0.6 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 10.34 mm = 62.9 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 6.1071 mm trên 16.4471 mm, skew -0.6022 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−3): 1 via trên net tín hiệu, 0 via trên net nguồn.
- **R_DETOUR** (−0.51): net CH_RX: track 10.3 mm so với cây ngắn nhất 6.1 mm (x1.70).
- **R_DETOUR** (−0.18): net +5V: track 67.9 mm so với cây ngắn nhất 47.2 mm (x1.44).
- **R_DETOUR** (−0.04): net USB_DP: track 15.8 mm so với cây ngắn nhất 11.9 mm (x1.33).

- Một via tín hiệu trên NRST.
- R_DETOUR trên +5V: nguồn của STM8 đi vòng cạnh E và phía nam chip (khoảng 46 mm) thay vì làn thẳng dọc cạnh W từ pad VBUS trái. Làn cũ lấy nguồn trước TVS và không qua tụ bulk; đường mới giữ đúng thứ tự pad VBUS -> TVS -> tụ bulk -> tải mà không thêm via nào.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
