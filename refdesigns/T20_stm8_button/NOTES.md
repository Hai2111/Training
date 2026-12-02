# T20 stm8_button — thiết kế tham chiếu

> STM8 + nút nhấn có pull-up và RC chống dội

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.8 · bố trí 99.5 · đi dây 100.0 |
| Board | 21.9 x 18.5 mm = 405.1 mm² (dataset gợi ý 400 mm²; tổng courtyard 191.2 mm²) |
| Track / via | 33 đoạn, 83.3 mm / 4 via ({'gnd': 4}) |
| Giao cắt ratsnest / HPWL | 1 / 99.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `8fab36e721da6d17…`, chạy 2026-12-02T05:32:19Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 392 mm2 (gợi ý 400). Lõi T18 ở trên, nút nhấn ở cạnh S.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 5.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.65, 6.7 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ngang chân VCAP (khe 0.68 mm), pad GND ngang chân VSS. Tham chiếu TLDR STM8S003: 2.68 mm. |
| C2 | C_0603 100n | 5.65, 9.7 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên chân 9 (khe 0.74 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 5.05, 3.8 | 0° | R kéo NRST: pad 2 quay về chân 4 (khe 0.58 mm). |
| J1 | HDR_2 5V | 1.9, 8.925 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 19.95, 9.9 | 180° | Cạnh E, xoay 180°: NRST đến từ phía trên chip, nguồn đến từ phía dưới chip, không net nào bắt chéo. |
| C3 | C_0603 100n | 15.0, 8.1 | -90° | Tụ chống dội ngay tại chân PC3 (chân 13): pad 1 thẳng hàng với chân, khe 0.53 mm. |
| R3 | R_0603 1k | 17.4, 9.9 | 90° | R nối tiếp đặt VẮT NGANG trunk +5V: pad 2 (phía MCU) ở trên trunk, pad 1 (phía nút) ở dưới; trunk 0.4 mm chui giữa hai pad. |
| R2 | R_0603 10k | 13.3, 10.725 | -90° | Pull-up của nút: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường BTN. |
| SW1 | BTN_6x6 BTN | 15.0, 15.3 | 0° | Cạnh S; cặp pad 1 (BTN) quay lên phía MCU, cặp pad 2 (GND) sát mép. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 0.68 mm | 1.5 / 3.0 mm | 1.95 mm |
| C2 | decoupling | U1.9 | 0.74 mm | 1.5 / 3.0 mm | 2.28 mm |
| R1 | other | U1.4 | 0.58 mm | 3.0 / 6.0 mm |  |
| R3 | other | U1.13 | 3.14 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.13 | 0.53 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C2.1` | Nguồn vào thẳng tới pad tụ 100n. |
| +5V | F.Cu | 0.3 | `U1.9 → x=6.6000000000000005 → w=0.4 → d:C2.1` | Cổ 0.3 mm tại pad TSSOP rồi mở ra 0.4 mm, chéo 45° vào đúng tâm pad tụ. |
| +5V | F.Cu | 0.4 | `[4.225, 8.925] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R. |
| VCAP | F.Cu | 0.25 | `U1.8 → s:C1.1` | 1.9 mm, không nhánh, không via. |
| GND | F.Cu | 0.25 | `U1.7 → x=6.4 → d:C1.2` | VSS về thẳng pad GND của tụ VCAP. |
| GND | F.Cu | 0.3 | `U1.7 → x=9.200000000000001 → via` | Via GND dưới thân chip: VSS xuống mặt B.Cu ngay tại chân. |
| GND | F.Cu | 0.4 | `C2.2 → x=4.550000000000001 → via` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → x=6.65 → d:R1.2` | Chân 4 sang R kéo, 1.5 mm. |
| +5V | F.Cu | 0.4 | `C2.1 → se 0.9750000000000001 → x=J2.1` | Nguồn sang header SWIM vòng dưới chip, lấy từ pad tụ chứ không từ chân IC. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → ne 0.3 → y=2.1 → ne 0.3 → s:J2.3` | NRST chui dưới thân TSSOP (khe 4.25 mm), ra ở đầu trên chip rồi chạy dọc cạnh N. Không via. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=14.3 → d:J2.2` | Ra khỏi hàng pad 0.7 mm rồi gập 45° xuống header. |
| BTN_IN | F.Cu | 0.25 | `U1.13 → C3.1 → s:R3.2` | Chân 13 -> pad tụ -> R nối tiếp, 4.2 mm. |
| BTN | F.Cu | 0.25 | `SW1.1#1 → SW1.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN | F.Cu | 0.25 | `R2.2 → y=13.4` | Pull-up xuống đường BTN. |
| BTN | F.Cu | 0.25 | `R3.1 → y=13.4` | R nối tiếp xuống đường BTN. |
| GND | F.Cu | 0.4 | `SW1.2#1 → SW1.2#2` | Hai pad GND của nút nối nhau. |
| GND | F.Cu | 0.4 | `SW1.2#1 → n 1.1 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.3 | `C3.2 → e 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.08, VCAP ×1.03, NRST ×1.28, SWIM ×1.08, BTN ×1.16, BTN_IN ×1.03.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−0.48): R3 (other) cách pad đích U1.13 3.14 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).

- NRST dài (x1.3) như T18.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
