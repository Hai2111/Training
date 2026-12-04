# T48 stm8_ntc_adc — thiết kế tham chiếu

> STM8 đọc NTC qua cầu phân áp + tụ lọc ADC

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.7 · bố trí 100.0 · đi dây 99.5 |
| Board | 22.9 x 11.7 mm = 267.9 mm² (dataset gợi ý 400 mm²; tổng courtyard 140.2 mm²) |
| Track / via | 29 đoạn, 73.5 mm / 9 via ({'gnd': 9}) |
| Giao cắt ratsnest / HPWL | 3 / 89.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 1 |
| Nối đất (`refkit/ground.py`) | 5 pad GND dán, 5 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 9 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.3 mm, xa nhất 0.383 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 32.72 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 27.63 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 9 via GND (4 cạnh pad GND, 4 via chắn, 1 via khâu) và 2 chân xuyên lỗ GND (4.11 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 5 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 22.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.51 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 13.2 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 68.0 mm track nguồn và cặp vi sai, 11.8 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 46.2 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 20 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `fab96d1038d9890a…`, chạy 2026-12-04T03:14:01Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 268 mm2 (gợi ý 400).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 6.1 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.1, 6.95 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ cho đoạn chéo của VDD và cho via GND chung của chân VSS và tụ VCAP. |
| C2 | C_0603 100n | 5.1, 9.95 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 4.29, 4.1 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.29 mm). Lệch 0.04 mm về E so với bản trước: nhánh +5V lên pad 1 của nó đi cách chân GND tròn của header nguồn 0.515 mm (trước 0.475 mm suốt 0.55 mm). Không hạ R xuống được: courtyard của nó đã sát courtyard header (0.005 mm). |
| J1 | HDR_2 5V | 1.9, 9.175 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 21.1, 2.535 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| C3 | C_0603 100n | 15.32, 3.05 | 90° | Tụ lọc ADC tại chân PD2 (chân 19): pad 1 nằm trên đường ADC, khe 0.85 mm. Xa chân hơn bản trước 0.32 mm: đoạn chéo của đường SWIM (chân 18, ngay bên dưới) đi qua góc pad 1 ở khe 0.5 mm (trước 0.28 mm). |
| R2 | R_0603 10k | 16.92, 3.0 | -90° | R trên của cầu chia: pad 2 trên đường ADC, pad 1 lên trunk +5V. |
| TH1 | NTC_0603 10k B3950 | 18.52, 3.0 | 90° | NTC: pad 1 trên đường ADC, pad 2 lên via GND. Ba linh kiện của đường ADC dời 0.32 mm về E, header SWIM dời 0.1 mm (courtyard cách nhau 0.08 mm); kích thước board không đổi. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.33 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.19 | 0.85 mm | 3.0 / 6.0 mm |  |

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
| +5V | F.Cu | 0.4 | `R1.1 → y=1.3499999999999999 → ne 0.3 → x=20.85 → se 0.25 → J2.1` | Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. Tuyến chạy phía trên các linh kiện nằm trước header, vát 45° rồi xuống chân vuông từ phía N theo trục pad. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=14.15 → se 0.6 → J2.2` | Gập 45° ngay sau hàng pad để tránh linh kiện của chân 19, rồi thẳng. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → se 0.3 → y=10.5 → se 0.3 → x=19.099999999999998 → ne 0.3 → y=9.315000000000001 → d:J2.3` | NRST chui dưới thân TSSOP, ra ở đầu dưới chip, vòng phía nam rồi lên chân 3 của header. Không via. |
| NTC_ADC | F.Cu | 0.25 | `U1.19 → C3.1 → R2.2 → TH1.1` | Một đoạn thẳng 5.0 mm qua ba pad: tụ lọc gần chân nhất. |
| +5V | F.Cu | 0.4 | `R2.1 → y=1.0499999999999998` | R trên của cầu chia lên trunk +5V. Trunk đi cao hơn bản trước 0.15 mm: cách pad GND của tụ lọc và của NTC 0.53-0.58 mm, cách mép board 0.6 mm (trước lần soát thứ tám: 0.38-0.43 mm tới hai pad đó, phía mép board còn 0.75 mm). |
| GND | via, không track | — | `C3.2 → w 1.0` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `TH1.2 → e 1.0` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.28, VCAP ×1.0, NRST ×1.45, SWIM ×1.03, NTC_ADC ×1.0.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.49): net NRST: track 23.7 mm so với cây ngắn nhất 16.4 mm (x1.45).

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
