# T35 stm8_led_x4 — thiết kế tham chiếu

> STM8 + 4 LED báo trạng thái lặp lại

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.3 · bố trí 96.4 · đi dây 99.8 |
| Board | 27.75 x 11.95 mm = 331.6 mm² (dataset gợi ý 400 mm²; tổng courtyard 161.8 mm²) |
| Track / via | 41 đoạn, 108.1 mm / 11 via ({'gnd': 11}) |
| Giao cắt ratsnest / HPWL | 4 / 129.9 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 1 |
| Nối đất (`refkit/ground.py`) | 7 pad GND dán, 7 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 11 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.238 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 52.93 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 37.95 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 11 via GND (4 cạnh pad GND, 6 via chắn, 1 via khâu) và 2 chân xuyên lỗ GND (3.92 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 7 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 20.2 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.52 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 19.0 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 72.2 mm track nguồn và cặp vi sai, 12.8 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 41.8 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 29 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 12 cảnh báo {'warning:silk_overlap': 12} |
| DRC thuộc đúng file này | có (SHA256 `15cb8b7a1719c999…`, chạy 2026-12-04T03:13:51Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 332 mm2 (gợi ý 400). Bốn hàng R+LED nằm trong túi giữa SWIM (bắc), NRST (nam, đông) và chip (tây). Lần soát thứ tám: bốn hàng lùi xuống 0.175 mm để hàng trên cùng cách đường SWIM 0.5 mm (trước 0.325 mm, phía bắc SWIM trống), đoạn NRST phía nam cách hàng dưới cùng và cách mép board 0.5 mm; board cao thêm 0.25 mm (11.7 -> 11.95). Đợt hai: header SWIM dời 0.44 mm về E và board rộng thêm 0.45 mm (27.3 -> 27.75) để làn NRST đi lên giữa các via GND của LED và hàng chân header cách mỗi bên 0.5 mm (trước: 0.29 mm tới via, 0.33 mm tới pad header). Lần soát thứ chín: bốn cathode dùng chung hai via thay cho bốn.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 6.0 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.1, 6.85 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C2 | C_0603 100n | 5.1, 9.85 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 4.29, 4.0 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.29 mm). Lệch 0.04 mm về E so với bản trước: nhánh +5V lên pad 1 của nó đi cách chân GND tròn của header nguồn 0.515 mm (trước 0.475 mm suốt 0.55 mm). Không hạ R xuống được: courtyard của nó đã sát courtyard header (0.005 mm). |
| J1 | HDR_2 5V | 1.9, 9.075 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 25.84, 1.735 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| R5 | R_0603 1k | 17.45, 5.475 | 0° | R của LED4: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất. |
| D4 | LED_0603 LED | 21.7, 5.475 | 180° | LED cùng hàng với R, anode quay về R, cathode ra via GND. |
| R4 | R_0603 1k | 17.9, 6.975 | 0° | R của LED3: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất. |
| D3 | LED_0603 LED | 21.7, 6.975 | 180° | LED cùng hàng với R, anode quay về R, cathode ra via GND. |
| R3 | R_0603 1k | 18.3, 8.475 | 0° | R của LED2: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất. |
| D2 | LED_0603 LED | 21.7, 8.475 | 180° | LED cùng hàng với R, anode quay về R, cathode ra via GND. |
| R2 | R_0603 1k | 18.6, 9.975 | 0° | R của LED1: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất. |
| D1 | LED_0603 LED | 21.7, 9.975 | 180° | LED cùng hàng với R, anode quay về R, cathode ra via GND. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.33 mm | 3.0 / 6.0 mm |  |
| R2 | other | U1.14 | 4.1 mm | 3.0 / 6.0 mm |  |
| R3 | other | U1.15 | 3.41 mm | 3.0 / 6.0 mm |  |
| R4 | other | U1.16 | 2.75 mm | 3.0 / 6.0 mm |  |
| R5 | other | U1.17 | 2.23 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C2.1` | Nguồn vào thẳng tới pad tụ 100n, vào pad từ phía W theo trục pad. |
| +5V | F.Cu | 0.4 | `U1.9 → z:C2.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `[3.465, 9.075] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R; cách chân GND tròn của header nguồn 0.515 mm và cách pad của hai tụ 0.96 mm. |
| VCAP | F.Cu | 0.25 | `U1.8 → C1.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U1.7 → [6.2, 6.8]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu. |
| GND | via, không track | — | `C2.2 → x=4.0` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → z:R1.2` | Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad. |
| +5V | F.Cu | 0.4 | `R1.1 → y=1.5999999999999999 → ne 0.3 → x=24.105 → se 0.435 → J2.1` | Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. Cuối tuyến chéo xuống hàng chân rồi 0.45 mm thẳng vào chân vuông của header theo trục pad. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → se 0.3 → y=10.775 → se 0.3 → x=24.04 → ne 0.3 → y=8.315000000000001 → d:J2.3` | NRST chui dưới thân TSSOP, ra ở đầu dưới chip, vòng phía nam rồi lên chân 3 của header. Không via. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=14.15 → ne 0.1 → J2.2` | SWIM (chân 18) nằm ngay trên LED4 (chân 17, bước 0.65 mm): ra khỏi pad 0.15 mm thì nhích lên 0.1 mm rồi đi thẳng tới chân 2 của header (header cao hơn 0.1 mm). Hai đường cách nhau 0.5 mm thay cho 0.4 mm suốt 1.4 mm; phía bắc SWIM còn 1.1 mm trống. |
| LED4 | F.Cu | 0.25 | `U1.17 → x=15.46 → d:R5.1` | Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó, ít nhất 0.18 mm thẳng trước mép pad R; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt; bốn đoạn chéo cách nhau 0.5 mm. |
| LED4_A | F.Cu | 0.25 | `R5.2 → D4.2` | Thẳng. |
| LED3 | F.Cu | 0.25 | `U1.16 → x=15.04 → d:R4.1` | Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó, ít nhất 0.18 mm thẳng trước mép pad R; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt; bốn đoạn chéo cách nhau 0.5 mm. |
| LED3_A | F.Cu | 0.25 | `R4.2 → D3.2` | Thẳng. |
| LED2 | F.Cu | 0.25 | `U1.15 → x=14.620000000000001 → d:R3.1` | Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó, ít nhất 0.18 mm thẳng trước mép pad R; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt; bốn đoạn chéo cách nhau 0.5 mm. |
| LED2_A | F.Cu | 0.25 | `R3.2 → D2.2` | Thẳng. |
| LED1 | F.Cu | 0.25 | `U1.14 → x=14.2 → d:R2.1` | Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó, ít nhất 0.18 mm thẳng trước mép pad R; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt; bốn đoạn chéo cách nhau 0.5 mm. |
| LED1_A | F.Cu | 0.25 | `R2.2 → D1.2` | Thẳng. |
| GND | via, không track | — | `D4.1 → e 0.9 → s 0.75` | Một via GND chung cho cathode của D4 và D3, đứng giữa hai hàng, cách mép mỗi pad 0.24 mm. Trước lần soát thứ chín mỗi LED một via: bốn via thành một cột bước 1.5 mm, và pad của hai LED ở giữa có ba via trong 1.0 mm quanh nó. Mỗi pad GND chỉ cần một, hai via; hai via GND không cùng một pad thì đứng cách nhau từ 1.6 mm. |
| GND | via, không track | — | `D2.1 → e 0.9 → s 0.75` | Một via GND chung cho cathode của D2 và D1, đứng giữa hai hàng, cách mép mỗi pad 0.24 mm. Trước lần soát thứ chín mỗi LED một via: bốn via thành một cột bước 1.5 mm, và pad của hai LED ở giữa có ba via trong 1.0 mm quanh nó. Mỗi pad GND chỉ cần một, hai via; hai via GND không cùng một pad thì đứng cách nhau từ 1.6 mm. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.18, VCAP ×1.0, NRST ×1.43, SWIM ×1.0, LED1 ×1.06, LED1_A ×1.0, LED2 ×1.08, LED2_A ×1.0, LED3 ×1.08, LED3_A ×1.0, LED4 ×1.05, LED4_A ×1.0.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−2.62): R2 (other) cách pad đích U1.14 4.10 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−0.98): R3 (other) cách pad đích U1.15 3.41 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **R_DETOUR** (−0.18): net NRST: track 30.1 mm so với cây ngắn nhất 21.0 mm (x1.43).

- R của LED cách chân MCU 2.2–4.0 mm: bốn chân cách nhau 0.65 mm phải tách ra bốn hàng cách nhau 1.5 mm.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
