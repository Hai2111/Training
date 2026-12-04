# T30 stm8_nmos_2ch — thiết kế tham chiếu

> STM8 + 2 kênh MOSFET

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.2 · bố trí 100.0 · đi dây 96.7 |
| Board | 20.5 x 23.6 mm = 483.8 mm² (dataset gợi ý 400 mm²; tổng courtyard 212.6 mm²) |
| Track / via | 39 đoạn, 100.9 mm / 23 via ({'gnd': 22, 'sensitive': 1}) |
| Giao cắt ratsnest / HPWL | 7 / 119.4 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 4 |
| Nối đất (`refkit/ground.py`) | 7 pad GND dán, 7 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 22 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.275 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm; track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 43.09 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 36.12 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 22 via GND (8 cạnh pad GND, 7 via chắn, 7 via khâu) và 2 chân xuyên lỗ GND (4.96 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 5 pad có 1 via, 2 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 110.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.32 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 12.5 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 84.5 mm track nguồn và cặp vi sai, 16.5 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 58.0 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 31 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `07ee8e0ee6bbbf47…`, chạy 2026-12-04T03:14:20Z; kèm luật riêng `board.kicad_dru` SHA256 `d4fc2686bc6f4ab9…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 484 mm2 (gợi ý 400). Lõi STM8 ở trên, hai kênh MOSFET ngay dưới chip, connector tải ở cạnh S. Dài hơn bản trước 0.4 mm: hàng MOSFET lùi xuống để đường PWM2 cách góc pad chân 11 0.5 mm.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 6.1 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.1, 6.95 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C2 | C_0603 100n | 5.1, 9.95 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 4.29, 4.1 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.29 mm). Lệch 0.04 mm về E so với bản trước: nhánh +5V lên pad 1 của nó đi cách chân GND tròn của header nguồn 0.515 mm (trước 0.475 mm suốt 0.55 mm). Không hạ R xuống được: courtyard của nó đã sát courtyard header (0.005 mm). |
| J1 | HDR_2 5V | 1.9, 9.175 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 18.6, 1.935 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| Q1 | AO3400A AO3400A | 8.85, 15.9 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R2 | R_0603 100 | 9.8, 12.4 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R3 | R_0603 10k | 7.75, 12.4 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm. |
| Q2 | AO3400A AO3400A | 12.45, 15.9 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R4 | R_0603 100 | 13.4, 12.4 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R5 | R_0603 10k | 11.35, 12.4 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.33 mm; pad GND ở trên, cách R nối tiếp 2.05 mm. |
| J3 | JST_PH_3 LOAD | 7.65, 20.1 | 0° | Cạnh S; chân 1 (+5V) ở phía W, các chân tải theo đúng thứ tự kênh từ W sang E. Khoảng cách tới hàng MOSFET vừa đủ cho đoạn chéo dài nhất của các tuyến tải. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.33 mm | 3.0 / 6.0 mm |  |
| R2 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R3 | gate | Q1.1 | 1.41 mm | 1.5 / 3.0 mm |  |
| R4 | gate | Q2.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R5 | gate | Q2.1 | 1.41 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C2.1` | Nguồn vào thẳng tới pad tụ 100n, vào pad từ phía W theo trục pad. |
| +5V | F.Cu | 0.4 | `U1.9 → z:C2.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `[3.465, 9.175] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R; cách chân GND tròn của header nguồn 0.515 mm và cách pad của hai tụ 0.96 mm. |
| VCAP | F.Cu | 0.25 | `U1.8 → C1.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U1.7 → [6.2, 6.9]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu. |
| GND | via, không track | — | `C2.2 → x=4.0` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → z:R1.2` | Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad. |
| +5V | F.Cu | 0.4 | `R1.1 → y=1.6999999999999995 → ne 0.3 → x=16.765 → se 0.535 → J2.1` | Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. Cuối tuyến chéo xuống hàng chân rồi 0.45 mm thẳng vào chân vuông của header theo trục pad. |
| SWIM | F.Cu | 0.25 | `U1.18 → J2.2` | Thẳng. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.85 → via → d:J2.3` | NRST ở cột trái còn header nạp ở cạnh E; phía nam chip dành cho các đường PWM và phía bắc cho nguồn, nên NRST xuống B.Cu dưới thân chip. Đầu kia là chân xuyên lỗ của header nên không cần via thứ hai. |
| GATE1 | F.Cu | 0.25 | `R2.2 → Q1.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE1 | F.Cu | 0.25 | `R2.2 → R3.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R3.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q1.2 → w 0.82 → n 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| GND | via, không track | — | `Q1.2 → w 0.82 → s 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| GATE2 | F.Cu | 0.25 | `R4.2 → Q2.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE2 | F.Cu | 0.25 | `R4.2 → R5.1` | Sang R kéo xuống, 2.05 mm, thẳng trục hai pad. |
| GND | via, không track | — | `R5.2 → n 0.975` | Via GND của R kéo xuống. |
| GND | via, không track | — | `Q2.2 → w 0.82 → n 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| GND | via, không track | — | `Q2.2 → w 0.82 → s 0.45` | Hai via GND ở phía W của chân S (khe tới mép pad 0.22 mm), không đặt dưới chân S nữa: đồng đổ lùi khỏi track tải 0.8 mm đúng 0.8 mm nên chỗ dưới chân S không còn đồng đổ. Phía W, giữa chân S và chân G của kênh bên cạnh, đồng đổ còn nguyên. Hai via (~3.0 A theo IPC-2221) vì khi các track tải đã đẩy đồng đổ ra, chân S của các kênh giữa nằm trên một đảo đồng riêng: toàn bộ dòng tải hồi về mặt B.Cu qua các via này. |
| PWM1 | F.Cu | 0.25 | `U1.1 → x=9.5 → se 0.3 → R2.1` | PD4 (chân 1) vào đầu trong của pad, chui dưới thân chip xuống thẳng R nối tiếp của kênh 1. |
| PWM2 | F.Cu | 0.25 | `U1.20 → x=11.700000000000001 → sw 0.3 → y=9.0 → se 2.0 → R4.1` | PD3 (chân 20) cũng chui dưới thân chip, ra ở đầu dưới, chéo 2.0 mm sang cột R nối tiếp của kênh 2 (cách góc pad chân 11 0.51 mm, cách via GND của R kéo 0.74 mm) rồi 0.18 mm thẳng xuống pad theo trục pad. Trước đợt hai của lần soát thứ tám đoạn chéo bắt đầu cao hơn 0.4 mm và đi cách góc pad chân 11 0.23 mm: muốn đủ 0.5 mm mà vẫn vào pad theo trục thì cả hàng MOSFET phải lùi xuống 0.4 mm. |
| LOAD1 | F.Cu | 0.6 | `Q1.3 → y=18.0 → w=0.8 → se 0.8 → J3.2` | Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm; một đoạn chéo về hoành độ chân connector rồi thẳng xuống chân. |
| LOAD2 | F.Cu | 0.6 | `Q2.3 → y=18.0 → w=0.8 → sw 0.8 → J3.3` | Rời chân D thẳng theo trục pad với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã cách mép pad 0.43 mm; một đoạn chéo về hoành độ chân connector rồi thẳng xuống chân. |
| +5V | F.Cu | 0.8 | `J1.1 → y=12.95 → se 5.75 → J3.1` | Nguồn tải rời chân vuông của header nguồn thẳng xuống dọc cạnh W, chéo một đoạn rồi 0.5 mm thẳng xuống chân 1 của connector tải; 0.8 mm, tách khỏi phần điều khiển. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.8 mm | 2.03 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.2, VCAP ×1.0, NRST ×1.06, SWIM ×1.0, PWM1 ×1.21, GATE1 ×1.0, LOAD1 ×1.07, PWM2 ×1.3, GATE2 ×1.0, LOAD2 ×1.07.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−3): 1 via trên net tín hiệu, 0 via trên net nguồn.

- Một via trên NRST: mọi hướng cùng lớp quanh chip đã dùng cho nguồn (bắc), SWIM (đông) và PWM (nam).

## Chưa kiểm chứng

- Dòng tải không có trong topology: track tải 0.8 mm chịu ~2.0 A theo IPC-2221; mỗi chân S có hai via 0.3 mm (~3.0 A).
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
