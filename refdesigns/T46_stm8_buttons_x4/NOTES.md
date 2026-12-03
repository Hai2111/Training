# T46 stm8_buttons_x4 — thiết kế tham chiếu

> STM8 + 4 nút nhấn RC lặp lại

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 89.4 · bố trí 76.5 · đi dây 100.0 |
| Board | 38.5 x 19.5 mm = 750.8 mm² (dataset gợi ý 900 mm²; tổng courtyard 383.1 mm²) |
| Track / via | 65 đoạn, 179.6 mm / 14 via ({'gnd': 14}) |
| Giao cắt ratsnest / HPWL | 1 / 227.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 15 pad GND dán, 15 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 14 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.3 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Track vào pad | 60 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `daf263d3a89aae5f…`, chạy 2026-12-02T11:06:46Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 751 mm2 (gợi ý 900). Chiều rộng do bốn nút 8.5 mm xếp một hàng ở cạnh S quyết định.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 5.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.1, 6.55 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C2 | C_0603 100n | 5.1, 9.55 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 4.25, 3.7 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.33 mm). |
| J1 | HDR_2 5V | 1.9, 8.775 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 30.9, 10.4 | 180° | Cạnh E, xoay 180°: NRST đến từ phía trên chip, nguồn đến từ phía dưới chip, không net nào bắt chéo. |
| C3 | C_0603 100n | 15.775, 8.15 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R3 | R_0603 1k | 15.0, 10.4 | 90° | R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. |
| R2 | R_0603 10k | 16.5, 11.225 | -90° | Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút. |
| SW1 | BTN_6x6 BTN1 | 7.85, 16.3 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. Nút 2 và 3 đặt sao cho một pad 1 nằm thẳng dưới pull-up của nó. |
| C4 | C_0603 100n | 18.775, 8.15 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R5 | R_0603 1k | 18.0, 10.4 | 90° | R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. |
| R4 | R_0603 10k | 19.5, 11.225 | -90° | Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút. |
| SW2 | BTN_6x6 BTN2 | 16.35, 16.3 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. Nút 2 và 3 đặt sao cho một pad 1 nằm thẳng dưới pull-up của nó. |
| C5 | C_0603 100n | 21.775, 8.15 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R7 | R_0603 1k | 21.0, 10.4 | 90° | R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. |
| R6 | R_0603 10k | 22.5, 11.225 | -90° | Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút. |
| SW3 | BTN_6x6 BTN3 | 25.65, 16.3 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. Nút 2 và 3 đặt sao cho một pad 1 nằm thẳng dưới pull-up của nó. |
| C6 | C_0603 100n | 24.775, 8.15 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E; mép trên pad cách hàng chân 13 0.35 mm để đoạn vát 0.2 mm của cột đầu tiên kết thúc 0.15 mm trước mép pad. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R9 | R_0603 1k | 24.0, 10.4 | 90° | R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. |
| R8 | R_0603 10k | 25.5, 11.225 | -90° | Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút. |
| SW4 | BTN_6x6 BTN4 | 34.15, 16.3 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. Nút 2 và 3 đặt sao cho một pad 1 nằm thẳng dưới pull-up của nó. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.37 mm | 3.0 / 6.0 mm |  |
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
| +5V | F.Cu | 0.4 | `[3.425, 8.775] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R. |
| VCAP | F.Cu | 0.25 | `U1.8 → C1.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | via, không track | — | `U1.7 → [6.2, 6.5]` | Via GND chung của chân VSS và tụ VCAP, nằm trong khe 1.23 mm giữa cột tụ và cột chân IC: cách đầu pad VSS 0.30 mm, pad GND của tụ VCAP 0.38 mm, pad chân 6 0.35 mm và track VCAP 0.40 mm. Vòng VCAP -> tụ -> VSS khép kín trên vùng đổ đồng F.Cu ngay tại hai pad, via đưa cả hai xuống mặt B.Cu; gầm chip để trống cho tín hiệu. |
| GND | via, không track | — | `C2.2 → x=4.0` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → z:R1.2` | Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad. |
| +5V | F.Cu | 0.4 | `[5.7875, 8.775] → se 1.625 → x=J2.1` | Nguồn sang header SWIM vòng dưới chip: tách khỏi đoạn thẳng 0.21 mm ngay sau mép pad tụ 100n (lấy từ pad tụ chứ không từ chân IC), chéo xuống dưới hàng chân rồi thẳng tới chân vuông của header theo trục pad. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → ne 0.3 → y=2.1 → ne 0.3 → x=26.13 → se 3.52 → J2.3` | NRST chui dưới thân TSSOP (khe 4.25 mm), ra ở đầu trên chip, chạy dọc cạnh N, chéo xuống rồi 0.4 mm thẳng vào chân header. Không via. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=25.865 → se 3.785 → J2.2` | Thẳng ra E phía trên bốn cột RC, chéo xuống rồi 0.4 mm thẳng vào chân header. |
| BTN1_IN | F.Cu | 0.25 | `U1.13 → x=14.8 → se 0.2 → C3.1 → R3.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. |
| BTN1 | F.Cu | 0.25 | `R3.1 → y=11.75 → se 0.3 → R2.2` | Nối R nối tiếp với pull-up phía dưới trunk: thẳng xuống khỏi pad R nối tiếp, vát 45° rồi vào pad pull-up từ phía W theo trục pad. |
| BTN1 | F.Cu | 0.25 | `SW1.1#1 → SW1.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN1 | F.Cu | 0.25 | `R2.2 → y=13.100000000000001 → sw 0.3 → x=11.3 → sw 0.3 → SW1.1#2` | Nút 1 nằm lệch về W: đường nút đi ngang phía trên nút 2 rồi xuống pad theo trục pad. |
| GND | via, không track | — | `C3.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| BTN2_IN | F.Cu | 0.25 | `U1.14 → x=17.8 → se 0.2 → C4.1 → R5.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. |
| BTN2 | F.Cu | 0.25 | `R5.1 → y=11.75 → se 0.3 → R4.2` | Nối R nối tiếp với pull-up phía dưới trunk: thẳng xuống khỏi pad R nối tiếp, vát 45° rồi vào pad pull-up từ phía W theo trục pad. |
| BTN2 | F.Cu | 0.25 | `SW2.1#1 → SW2.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN2 | F.Cu | 0.25 | `R4.2 → SW2.1#2` | Thẳng xuống tâm pad 1 của nút, vào pad theo trục pad. |
| GND | via, không track | — | `C4.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| BTN3_IN | F.Cu | 0.25 | `U1.15 → x=20.8 → se 0.2 → C5.1 → R7.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. |
| BTN3 | F.Cu | 0.25 | `R7.1 → y=11.75 → se 0.3 → R6.2` | Nối R nối tiếp với pull-up phía dưới trunk: thẳng xuống khỏi pad R nối tiếp, vát 45° rồi vào pad pull-up từ phía W theo trục pad. |
| BTN3 | F.Cu | 0.25 | `SW3.1#1 → SW3.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN3 | F.Cu | 0.25 | `R6.2 → SW3.1#1` | Thẳng xuống tâm pad 1 của nút, vào pad theo trục pad. |
| GND | via, không track | — | `C5.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| BTN4_IN | F.Cu | 0.25 | `U1.16 → x=23.8 → se 0.2 → C6.1 → R9.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. |
| BTN4 | F.Cu | 0.25 | `R9.1 → y=11.75 → se 0.3 → R8.2` | Nối R nối tiếp với pull-up phía dưới trunk: thẳng xuống khỏi pad R nối tiếp, vát 45° rồi vào pad pull-up từ phía W theo trục pad. |
| BTN4 | F.Cu | 0.25 | `SW4.1#1 → SW4.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN4 | F.Cu | 0.25 | `R8.2 → y=13.100000000000001 → se 0.3 → x=30.7 → se 0.3 → SW4.1#1` | Nút 4 nằm lệch về E: đối xứng với nút 1. |
| GND | via, không track | — | `C6.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.06, VCAP ×1.0, NRST ×1.16, SWIM ×1.06, BTN1 ×1.22, BTN1_IN ×1.16, BTN2 ×1.1, BTN2_IN ×1.18, BTN3 ×1.04, BTN3_IN ×1.18, BTN4 ×1.14, BTN4_IN ×1.18.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−4.55): R7 (other) cách pad đích U1.15 7.16 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): C5 (cap_signal) cách pad đích U1.15 6.71 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): R9 (other) cách pad đích U1.16 10.18 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): C6 (cap_signal) cách pad đích U1.16 9.78 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_EDGE** (−2.5): J2 cách cạnh E 5.83 mm.
- **P_SAT_GAP** (−1.83): R5 (other) cách pad đích U1.14 4.21 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−0.97): C4 (cap_signal) cách pad đích U1.14 3.64 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).

- Tụ và R nối tiếp của nút 2–4 cách chân MCU 3.6–9.7 mm: bốn chân PC3–PC6 cách nhau 0.65 mm, mỗi cột R+pull-up cần 3.0 mm; chỉ cột đầu tiên ở sát chân.
- NRST dài như T18.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
