# T19 stm8_led — thiết kế tham chiếu

> STM8 tối thiểu + 1 LED

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 20.5 x 11.6 mm = 237.8 mm² (dataset gợi ý 225 mm²; tổng courtyard 135.9 mm²) |
| Track / via | 33 đoạn, 64.6 mm / 2 via ({'gnd': 2}) |
| Giao cắt ratsnest / HPWL | 1 / 78.0 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 21 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `911bb9bc33f3b8df…`, chạy 2026-12-02T06:39:14Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 238 mm2 (gợi ý 225): nguyên board T18, LED nằm ở góc trên trái còn trống.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 5.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.1, 6.55 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ĐÚNG tung độ chân VCAP nên VCAP là một đoạn thẳng (khe 1.23 mm; tham chiếu TLDR STM8S003: 2.68 mm), pad GND ở phía trên. Khe 1.23 mm là chỗ để các đoạn chéo của GND và VDD nằm gọn giữa mép pad chân IC và mép pad tụ. |
| C2 | C_0603 100n | 5.1, 9.55 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên, thấp hơn chân 9 0.8 mm (khe 1.23 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 4.25, 3.7 | 0° | R kéo NRST nằm ngang phía trên cột tụ: pad 2 quay về chân 4 (khe 1.33 mm). |
| J1 | HDR_2 5V | 1.9, 8.775 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 18.6, 9.6 | 180° | Cạnh E, xoay 180°: NRST đến từ phía trên chip, nguồn đến từ phía dưới chip, không net nào bắt chéo. |
| R2 | R_0603 1k | 4.65, 2.2 | 180° | R của LED: pad 1 quay về chân 1 (PD4), ngay trên R kéo NRST; khe 0.93 mm. |
| D1 | LED_0603 LED | 1.65, 2.2 | 0° | LED thẳng hàng sau R, cathode quay ra phía header nguồn. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 1.23 mm | 1.5 / 3.0 mm | 2.44 mm |
| C2 | decoupling | U1.9 | 1.23 mm | 1.5 / 3.0 mm | 2.77 mm |
| R1 | other | U1.4 | 1.37 mm | 3.0 / 6.0 mm |  |
| R2 | other | U1.1 | 0.92 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C2.1` | Nguồn vào thẳng tới pad tụ 100n, vào pad từ phía W theo trục pad. |
| +5V | F.Cu | 0.4 | `U1.9 → z:C2.1` | Chân VDD ra tụ 100n: thẳng ra khỏi pad chân IC, một đoạn chéo 0.8 mm giữa khe, thẳng vào pad tụ theo trục pad. Rộng 0.4 mm, bằng bề cao pad TSSOP; cách track VCAP 0.33 mm. |
| +5V | F.Cu | 0.4 | `[3.425, 8.775] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R. |
| VCAP | F.Cu | 0.25 | `U1.8 → C1.1` | Một đoạn thẳng 2.4 mm, không nhánh, không via. |
| GND | F.Cu | 0.25 | `U1.7 → z:C1.2` | VSS về pad GND của tụ VCAP: thẳng ra khỏi pad chân IC, một đoạn chéo 0.9 mm giữa khe, thẳng vào pad tụ theo trục pad. |
| GND | F.Cu | 0.3 | `U1.7 → x=9.200000000000001 → via` | Via GND dưới thân chip: VSS xuống mặt B.Cu ngay tại chân. |
| GND | F.Cu | 0.4 | `C2.2 → x=4.0 → via` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → z:R1.2` | Chân 4 sang R kéo: thẳng ra khỏi pad chân IC, một đoạn chéo 1.03 mm giữa khe, thẳng vào pad R theo trục pad. |
| +5V | F.Cu | 0.4 | `[5.7875, 8.775] → se 0.825 → x=J2.1` | Nguồn sang header SWIM vòng dưới chip: tách khỏi đoạn thẳng 0.21 mm ngay sau mép pad tụ 100n (lấy từ pad tụ chứ không từ chân IC), chéo xuống dưới hàng chân rồi thẳng tới chân vuông của header theo trục pad. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → ne 0.3 → y=2.1 → ne 0.3 → x=14.63 → se 2.72 → J2.3` | NRST chui dưới thân TSSOP (khe 4.25 mm), ra ở đầu trên chip, chạy dọc cạnh N, chéo xuống rồi 0.4 mm thẳng vào chân header. Không via. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=14.3 → d:J2.2` | Ra khỏi hàng pad 0.7 mm rồi gập 45° xuống header. |
| LED1 | F.Cu | 0.25 | `U1.1 → z:R2.1` | Chân 1 sang R: thẳng ra khỏi pad chân IC, một đoạn chéo 0.58 mm giữa khe, thẳng vào pad R theo trục pad. |
| LED1_A | F.Cu | 0.25 | `R2.2 → D1.2` | Thẳng. |
| GND | F.Cu | 0.4 | `D1.1 → z:J1.2` | Cathode xuống chân GND của header nguồn: thẳng ra khỏi pad, một đoạn chéo 1.04 mm giữa khe, thẳng vào chân. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.09, VCAP ×1.0, NRST ×1.29, SWIM ×1.07, LED1 ×1.07, LED1_A ×1.0.

- NRST dài (x1.3): chân NRST ở cột trái, header nạp ở cạnh phải; đi dưới thân chip là đường ngắn nhất không via.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
