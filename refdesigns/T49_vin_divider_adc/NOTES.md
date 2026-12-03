# T49 vin_divider_adc — thiết kế tham chiếu

> Cầu chia đo điện áp nguồn vào ADC ESP32 + tụ lọc

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 92.7 · bố trí 91.4 · đi dây 93.8 |
| Board | 20.4 x 33.65 mm = 686.5 mm² (dataset gợi ý 400 mm²; tổng courtyard 1494.0 mm²) |
| Track / via | 22 đoạn, 40.2 mm / 6 via ({'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 1 / 88.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 8 pad GND dán, 8 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 6 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.3 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Track vào pad | 20 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `5ad695b132903560…`, chạy 2026-12-02T11:15:15Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 686 mm2 (gợi ý 20x20 không khả thi). Module xoay -90°: anten nhô ra cạnh E, cạnh N trống cho connector VIN, cạnh W cho header 3V3.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 13.6, 23.55 | -90° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C2 | C_0603 100n | 18.365, 12.95 | 0° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C1 | C_0805 10u | 18.54, 11.15 | 0° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C4 | C_0603 100n | 14.275, 12.95 | -180° | Tụ lọc ADC ngay ngoài chân IO4: pad 1 cùng hàng chân 4, khe 0.63 mm. |
| C3 | C_0603 1u | 14.8, 11.15 | -180° | Tụ EN ở cột ngoài (khe 2.4 mm tới chân EN): chỗ sát chân dành cho tụ lọc ADC. Khe giữa hai pad của nó lệch 0.25 mm so với chân IO4 và pad 1 lệch 0.365 mm so với pad 2 của R kéo EN: cả ba chỗ lệch (EN vào tụ, tụ lên R, VIN_ADC vào khe) đều đủ lớn để là một đoạn chéo 45° rõ ràng nằm ngoài pad, thay cho lệch 0.115 mm ngay trong pad. |
| R1 | R_0603 10k | 16.765, 9.35 | -180° | R kéo EN treo dưới đường nguồn: tâm pad 1 nằm đúng trên trunk +3V3, pad 2 thẳng hàng pad 1 của tụ EN. |
| R3 | R_0603 33k | 13.725, 9.55 | -180° | Nhánh dưới của cầu chia: tâm pad 1 cùng hàng với pad 2 của R2 trên đường VIN_ADC, pad GND quay ra xa. |
| R2 | R_0603 100k | 14.55, 7.1 | -90° | Nhánh trên của cầu chia, nối tiếp trên đường VIN -> VIN_ADC. Trunk +3V3 chui giữa hai pad của nó. |
| J2 | JST_PH_2 VIN | 14.55, 2.3 | 0° | Cạnh N; chân 1 (VIN) thẳng hàng với cầu chia. |
| J1 | HDR_2 3V3 | 1.85, 7.1 | 0° | Cạnh W; chân 1 (+3V3) thẳng hàng với khe giữa hai pad của R2. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | U1.2 | 0.63 mm | 1.5 / 3.0 mm | 1.85 mm |
| R1 | other | U1.3 | 4.23 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 2.43 mm | 3.0 / 6.0 mm |  |
| C4 | decoupling | U1.4 | 0.63 mm | 1.5 / 3.0 mm | 1.85 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `C1.1 → C2.1 → U1.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| GND | via, không track | — | `C2.2 → [18.6, 12.05]` | Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào. |
| GND | via, không track | — | `U1.1 → [18.86, 16.1]` | Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| GND | via, không track | — | `U1.40 → [18.86, 31.0]` | Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| +3V3 | F.Cu | 0.5 | `J1.1 → [13.4, 7.1] → w=0.3 → [15.7, 7.1] → w=0.5 → [17.19, 7.1] → [17.59, 7.5] → R1.1 → C1.1` | +3V3 phải cắt đường VIN -> IO4: thay vì via, trunk thắt còn 0.3 mm trong 2.3 mm và chui giữa hai pad của R2 (khe 0.75 mm), rồi gặp R kéo EN, tụ 10u, tụ 100n, chân 3V3. |
| EN | F.Cu | 0.25 | `U1.3 → y=12.6 → nw 0.745 → C3.1 → z:R1.2` | EN đi thẳng giữa tụ 100n và tụ lọc ADC, qua khỏi pad tụ lọc mới chéo 0.745 mm sang cột của tụ EN, vào pad tụ từ phía dưới theo trục pad; rời pad tụ thẳng lên, một đoạn chéo 0.365 mm giữa khe 0.85 mm, vào pad 2 của R kéo theo trục pad. 5.7 mm, không via. |
| VIN_ADC | F.Cu | 0.25 | `U1.4 → C4.1 → y=12.175 → nw 0.25 → y=10.53 → nw 0.25 → R3.1 → w=0.4 → R2.2` | Chân IO4 -> pad tụ lọc (thẳng) -> chéo 0.25 mm -> chui giữa hai pad của tụ EN -> chéo 0.25 mm -> thẳng vào pad 1 của R3 theo trục pad -> R2. Tụ lọc nằm sát chân ADC, cầu chia ở xa hơn. |
| VIN | F.Cu | 0.4 | `J2.1 → R2.1` | Thẳng. |
| GND | via, không track | — | `C4.2 → [12.5, 12.95]` | Via GND của tụ lọc ADC. |
| GND | via, không track | — | `C3.2 → [13.05, 11.15]` | Via GND của tụ EN. |
| GND | via, không track | — | `R3.2 → [11.9, 9.55]` | Via GND của nhánh dưới cầu chia: điểm tham chiếu của phép đo. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.09, EN ×1.06, VIN ×1.0, VIN_ADC ×1.02.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−4.5): C1 (decoupling) cách pad đích U1.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **P_SAT_GAP** (−4.08): R1 (other) cách pad đích U1.3 4.23 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **R_POWER_WIDTH** (−2.41): net nguồn VIN_ADC: 5.5 mm track hẹp hơn 0.4 mm.
- **R_DECOUPLE_PATH** (−2.17): C1 -> U1.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_POWER_WIDTH** (−1.01): net nguồn +3V3: 2.3 mm track hẹp hơn 0.4 mm.

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- R kéo EN cách chân EN 4.2 mm (ngưỡng 3.0): nó treo trên trunk +3V3 ở ngoài tụ 10u để không chắn đường VIN_ADC.
- VIN_ADC rộng 0.25 mm trong 4.5 mm đầu (dataset xếp net này vào lớp power; thực tế là đường đo trở kháng cao, dòng vài chục µA).
- VIN_ADC chui giữa hai pad của tụ EN (khe 0.65 mm) với khe hở đúng bằng luật 0.2 mm ở mỗi bên, không còn dư.

## Chưa kiểm chứng

- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Tỉ lệ cầu chia 100k/33k và dải VIN: không có trong dataset, không kiểm.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
