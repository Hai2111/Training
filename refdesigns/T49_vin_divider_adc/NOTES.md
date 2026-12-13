# T49 vin_divider_adc — thiết kế tham chiếu

> Cầu chia đo điện áp nguồn vào ADC ESP32 + tụ lọc

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 92.9 · bố trí 89.9 · đi dây 95.4 |
| Board | 20.4 x 33.65 mm = 686.5 mm² (dataset gợi ý 400 mm²; tổng courtyard 1494.0 mm²) |
| Track / via | 17 đoạn, 43.6 mm / 20 via ({'gnd': 19, 'power': 1}) |
| Giao cắt ratsnest / HPWL | 1 / 91.7 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 2 |
| Nối đất (`refkit/ground.py`) | 8 pad GND dán, 8 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 19 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.3 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.251 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 3/3 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 3/3 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 13.89 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 18.28 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 19 via GND (6 cạnh pad GND, 9 via chắn, 4 via khâu) và 14 chân xuyên lỗ GND (4.81 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 1 pad có 0 via, 7 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 100.0 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.54 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 34.9 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 75.4 mm track nguồn và cặp vi sai, 20.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 65.1 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 20 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `18aa97cb450664f4…`, chạy 2026-12-04T03:18:13Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 686 mm2 (gợi ý 20x20 không khả thi). Module xoay -90°: anten nhô ra cạnh E, cạnh N trống cho connector VIN, cạnh W cho header 3V3. Phía bắc hàng chân chia ba cột: nguồn 3V3 (E), EN (giữa), cầu chia ADC (W); không track nào đi giữa hai pad của một linh kiện.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 13.6, 23.55 | -90° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C2 | C_0603 100n | 18.365, 12.95 | 0° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C1 | C_0805 10u | 18.54, 11.15 | 0° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C4 | C_0603 100n | 14.275, 12.95 | -180° | Tụ lọc ADC ngay ngoài chân IO4: pad 1 cùng hàng chân 4, khe 0.63 mm; pad GND quay về W. |
| C3 | C_0603 1u | 15.345, 10.58 | 180° | Tụ EN nằm ngang trong cột EN, hàng thứ hai (khe 2.7 mm tới chân EN): pad 1 nằm trên đường EN, pad GND quay về W, phía trên đường VIN_ADC. Pad 1 lệch 0.2 mm về W so với chân EN để courtyard không chạm courtyard của tụ 10u. Cao hơn bản trước 0.32 mm (cùng R kéo EN, trunk +3V3 và header +3V3): hành lang giữa hàng tụ thứ nhất và tụ EN rộng 1.42 mm, đủ cho đường VIN_ADC 0.4 mm với 0.51 mm mỗi bên (trước: 1.1 mm, 0.33 / 0.38 mm). |
| R1 | R_0603 10k | 16.12, 8.155 | -90° | R kéo EN đứng ngay trên tụ EN, cùng cột: pad 2 nhận đường EN đi thẳng lên từ pad tụ, pad 1 nằm trên trunk +3V3. |
| R3 | R_0603 33k | 11.275, 11.765 | 180° | Nhánh dưới của cầu chia nằm ở cuối đường VIN_ADC, phía W cột EN: pad 1 nhận đường từ tụ lọc, pad GND quay ra xa. Cùng tung độ với đường VIN_ADC chạy giữa hành lang. |
| R2 | R_0603 100k | 12.1, 9.49 | -90° | Nhánh trên của cầu chia đứng ngay trên pad 1 của R3: pad 2 xuống R3, pad 1 (VIN) ở trên, cách trunk +3V3 0.69 mm. |
| J2 | JST_PH_2 VIN | 11.075, 2.3 | 0° | Cạnh N; chân 1 (VIN) thẳng hàng với via của VIN. |
| J1 | HDR_2 3V3 | 1.85, 7.33 | 0° | Cạnh W; chân 1 (+3V3) cùng tung độ với pad 1 của R kéo EN: trunk là một đường thẳng. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | U1.2 | 0.63 mm | 1.5 / 3.0 mm | 1.85 mm |
| R1 | other | U1.3 | 4.67 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 3.0 mm | 3.0 / 6.0 mm |  |
| C4 | decoupling | U1.4 | 0.63 mm | 1.5 / 3.0 mm | 1.85 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `C1.1 → C2.1 → U1.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| GND | via, không track | — | `C2.2 → [18.6, 12.05]` | Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào. |
| GND | via, không track | — | `U1.1 → [18.86, 16.1]` | Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| GND | via, không track | — | `U1.40 → [18.86, 31.0]` | Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| +3V3 | F.Cu | 0.5 | `J1.1 → R1.1 → x=17.19 → se 0.4 → C1.1` | Trunk +3V3 thẳng từ header sang E, đi XUYÊN QUA pad 1 của R kéo EN, vát 45° rồi xuống tụ 10u, tụ 100n, chân 3V3. Rộng 0.5 mm suốt chiều dài: không còn chỗ thắt để lọt giữa hai pad của một điện trở. |
| EN | F.Cu | 0.25 | `U1.3 → z:C3.1 → R1.2` | EN đi thẳng lên giữa tụ 100n và tụ lọc ADC, một đoạn chéo 0.2 mm, vào pad tụ EN từ phía dưới theo trục pad, rời pad thẳng lên pad 2 của R kéo. 4.9 mm, không via. |
| VIN_ADC | F.Cu | 0.4 | `U1.4 → C4.1 → y=11.965 → nw 0.2 → R3.1` | Chân IO4 -> pad tụ lọc (thẳng) -> vát 45° -> chạy về W đúng giữa hàng tụ thứ nhất và tụ EN (khe 0.51 mm mỗi bên; trước đợt hai của lần soát thứ tám: 0.33 và 0.38 mm) -> vào pad 1 của R3 từ phía E theo trục pad. Tụ lọc nằm sát chân ADC, cầu chia ở xa hơn. |
| VIN_ADC | F.Cu | 0.4 | `R3.1 → R2.2` | Từ pad R3 thẳng lên pad 2 của R2, 1.45 mm. |
| VIN | F.Cu | 0.4 | `R2.1 → x=11.075 → via → J2.1` | Trunk +3V3 (W -> E) và đường VIN -> IO4 (N -> S) buộc phải cắt nhau; trước đây trunk luồn giữa hai pad của R2. Nay VIN đi 6.3 mm trên B.Cu: từ chân xuyên lỗ của connector (chỗ đổi lớp sẵn có) thẳng xuống một via cạnh pad 1 của R2 (khe 0.25 mm), chui dưới trunk +3V3; via cách trunk 0.6 mm. |
| GND | via, không track | — | `C4.2 → [12.5, 12.95]` | Via GND của tụ lọc ADC. |
| GND | via, không track | — | `C3.2 → n 1.05` | Via GND của tụ EN, ngay phía trên pad. |
| GND | via, không track | — | `R3.2 → w 1.0` | Via GND của nhánh dưới cầu chia: điểm tham chiếu của phép đo. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.04, EN ×1.01, VIN ×1.15, VIN_ADC ×1.13.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−5.57): R1 (other) cách pad đích U1.3 4.67 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.5): C1 (decoupling) cách pad đích U1.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−2.17): C1 -> U1.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_VIA** (−2): 0 via trên net tín hiệu, 1 via trên net nguồn.

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- R kéo EN cách chân EN 4.4 mm (ngưỡng 3.0): nó đứng trên tụ EN, pad 1 nằm trên trunk +3V3; xa thêm 0.32 mm so với bản trước vì hành lang của đường VIN_ADC được nới.
- Một via trên VIN (R_VIA): VIN vượt trunk +3V3 trên B.Cu thay vì cho trunk luồn giữa hai pad của R2.

## Chưa kiểm chứng

- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Tỉ lệ cầu chia 100k/33k và dải VIN: không có trong dataset, không kiểm.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
