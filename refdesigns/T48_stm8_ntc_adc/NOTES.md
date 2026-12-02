# T48 stm8_ntc_adc — thiết kế tham chiếu

> STM8 đọc NTC qua cầu phân áp + tụ lọc ADC

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.7 · bố trí 100.0 · đi dây 99.4 |
| Board | 22.9 x 11.7 mm = 267.9 mm² (dataset gợi ý 400 mm²; tổng courtyard 140.2 mm²) |
| Track / via | 36 đoạn, 79.7 mm / 4 via ({'gnd': 4}) |
| Giao cắt ratsnest / HPWL | 2 / 88.9 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 26 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `00922f4e3f0d2208…`, chạy 2026-12-02T06:43:56Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 268 mm2 (gợi ý 400).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 6.1 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.1, 6.95 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ để các đoạn chéo của GND và VDD nằm gọn giữa mép pad chân IC và mép pad tụ. |
| C2 | C_0603 100n | 5.1, 9.95 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 4.25, 4.1 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.33 mm). |
| J1 | HDR_2 5V | 1.9, 9.175 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 21.0, 2.535 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| C3 | C_0603 100n | 15.0, 3.05 | 90° | Tụ lọc ADC ngay tại chân PD2 (chân 19): pad 1 nằm trên đường ADC, khe 0.53 mm. |
| R2 | R_0603 10k | 16.6, 3.0 | -90° | R trên của cầu chia: pad 2 trên đường ADC, pad 1 lên trunk +5V. |
| TH1 | NTC_0603 10k B3950 | 18.2, 3.0 | 90° | NTC: pad 1 trên đường ADC, pad 2 lên via GND. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.37 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.19 | 0.53 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C2.1` | Nguồn vào thẳng tới pad tụ 100n, vào pad từ phía W theo trục pad. |
| +5V | F.Cu | 0.4 | `U1.9 → z:C2.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `[3.425, 9.175] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R. |
| VCAP | F.Cu | 0.25 | `U1.8 → C1.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | F.Cu | 0.25 | `U1.7 → z:C1.2` | VSS về pad GND của tụ VCAP: thẳng ra khỏi pad chân IC, một đoạn chéo 0.9 mm giữa khe, thẳng vào pad tụ theo trục pad. |
| GND | F.Cu | 0.3 | `C1.2 → n 1.025 → via` | Via GND của VSS/tụ VCAP ngay trên pad tụ (dưới thân chip dành cho track tín hiệu). |
| GND | F.Cu | 0.4 | `C2.2 → x=4.0 → via` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → z:R1.2` | Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad. |
| +5V | F.Cu | 0.4 | `R1.1 → y=1.4999999999999993 → ne 0.3 → x=20.75 → se 0.25 → J2.1` | Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. Tuyến chạy phía trên các linh kiện nằm trước header, vát 45° rồi xuống chân vuông từ phía N theo trục pad. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=14.15 → se 0.6 → J2.2` | Gập 45° ngay sau hàng pad để tránh linh kiện của chân 19, rồi thẳng. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → se 0.3 → y=10.6 → se 0.3 → x=19.099999999999998 → ne 0.3 → y=9.215 → d:J2.3` | NRST chui dưới thân TSSOP, ra ở đầu dưới chip, vòng phía nam rồi lên chân 3 của header. Không via. |
| NTC_ADC | F.Cu | 0.25 | `U1.19 → C3.1 → R2.2 → TH1.1` | Một đoạn thẳng 4.7 mm qua ba pad: tụ lọc gần chân nhất. |
| +5V | F.Cu | 0.4 | `R2.1 → y=1.1999999999999993` | R trên của cầu chia lên trunk +5V. |
| GND | F.Cu | 0.3 | `C3.2 → w 1.0 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.3 | `TH1.2 → e 1.0 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.27, VCAP ×1.0, NRST ×1.46, SWIM ×1.03, NTC_ADC ×1.0.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.55): net NRST: track 23.9 mm so với cây ngắn nhất 16.4 mm (x1.46).

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
