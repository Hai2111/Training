# T46 stm8_buttons_x4 — thiết kế tham chiếu

> STM8 + 4 nút nhấn RC lặp lại

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 89.5 · bố trí 76.6 · đi dây 100.0 |
| Board | 38.4 x 19.4 mm = 745.0 mm² (dataset gợi ý 900 mm²; tổng courtyard 383.1 mm²) |
| Track / via | 72 đoạn, 221.4 mm / 10 via ({'gnd': 10}) |
| Giao cắt ratsnest / HPWL | 1 / 224.4 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `d39f8c10402b0555…`, chạy 2026-12-02T05:32:36Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 745 mm2 (gợi ý 900). Chiều rộng do bốn nút 8.5 mm xếp một hàng ở cạnh S quyết định.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 5.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.65, 6.7 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ngang chân VCAP (khe 0.68 mm), pad GND ngang chân VSS. Tham chiếu TLDR STM8S003: 2.68 mm. |
| C2 | C_0603 100n | 5.65, 9.7 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên chân 9 (khe 0.74 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 5.05, 3.8 | 0° | R kéo NRST: pad 2 quay về chân 4 (khe 0.58 mm). |
| J1 | HDR_2 5V | 1.9, 8.925 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 30.9, 10.3 | 180° | Cạnh E, xoay 180°: NRST đến từ phía trên chip, nguồn đến từ phía dưới chip, không net nào bắt chéo. |
| C3 | C_0603 100n | 15.775, 8.0 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R3 | R_0603 1k | 15.0, 10.3 | 90° | R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. |
| R2 | R_0603 10k | 16.5, 11.125 | -90° | Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút. |
| SW1 | BTN_6x6 BTN1 | 8.1, 16.2 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. |
| C4 | C_0603 100n | 18.775, 8.0 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R5 | R_0603 1k | 18.0, 10.3 | 90° | R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. |
| R4 | R_0603 10k | 19.5, 11.125 | -90° | Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút. |
| SW2 | BTN_6x6 BTN2 | 16.7, 16.2 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. |
| C5 | C_0603 100n | 21.775, 8.0 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R7 | R_0603 1k | 21.0, 10.3 | 90° | R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. |
| R6 | R_0603 10k | 22.5, 11.125 | -90° | Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút. |
| SW3 | BTN_6x6 BTN3 | 25.3, 16.2 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. |
| C6 | C_0603 100n | 24.775, 8.0 | 0° | Tụ chống dội: pad 1 nằm trên đoạn dọc của tín hiệu, pad GND quay về E. Bốn chân cách nhau 0.65 mm nên chỉ tụ đầu tiên ở sát chân. |
| R9 | R_0603 1k | 24.0, 10.3 | 90° | R nối tiếp đặt vắt ngang trunk +5V (như T20): pad 2 phía MCU ở trên, pad 1 phía nút ở dưới. |
| R8 | R_0603 10k | 25.5, 11.125 | -90° | Pull-up: pad 1 nằm ngay trên trunk +5V, pad 2 xuống đường nút. |
| SW4 | BTN_6x6 BTN4 | 33.9, 16.2 | 0° | Cạnh S; cặp pad 1 (tín hiệu) quay lên, cặp pad 2 (GND) sát mép. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 0.68 mm | 1.5 / 3.0 mm | 1.95 mm |
| C2 | decoupling | U1.9 | 0.74 mm | 1.5 / 3.0 mm | 2.28 mm |
| R1 | other | U1.4 | 0.58 mm | 3.0 / 6.0 mm |  |
| R3 | other | U1.13 | 1.64 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.13 | 0.55 mm | 3.0 / 6.0 mm |  |
| R5 | other | U1.14 | 4.16 mm | 3.0 / 6.0 mm |  |
| C4 | cap_signal | U1.14 | 3.61 mm | 3.0 / 6.0 mm |  |
| R7 | other | U1.15 | 7.12 mm | 3.0 / 6.0 mm |  |
| C5 | cap_signal | U1.15 | 6.68 mm | 3.0 / 6.0 mm |  |
| R9 | other | U1.16 | 10.15 mm | 3.0 / 6.0 mm |  |
| C6 | cap_signal | U1.16 | 9.75 mm | 3.0 / 6.0 mm |  |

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
| +5V | F.Cu | 0.4 | `C2.1 → se 1.3749999999999996 → x=J2.1` | Nguồn sang header SWIM vòng dưới chip, lấy từ pad tụ chứ không từ chân IC. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → ne 0.3 → y=2.1 → ne 0.3 → s:J2.3` | NRST chui dưới thân TSSOP (khe 4.25 mm), ra ở đầu trên chip rồi chạy dọc cạnh N. Không via. |
| SWIM | F.Cu | 0.25 | `U1.18 → s:J2.2` | Thẳng ra E phía trên bốn cột RC rồi mới chéo xuống header. |
| BTN1_IN | F.Cu | 0.25 | `U1.13 → x=14.7 → se 0.3 → C3.1 → R3.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. |
| BTN1 | F.Cu | 0.25 | `R3.1 → s:R2.2` | Nối R nối tiếp với pull-up phía dưới trunk. |
| BTN1 | F.Cu | 0.25 | `SW1.1#1 → SW1.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN1 | F.Cu | 0.25 | `R2.2 → y=13.0 → sw 0.3 → x=11.55 → sw 0.3 → SW1.1#2` | Nút 1 nằm lệch về W: đường nút đi ngang phía trên nút 2 rồi xuống pad. |
| GND | F.Cu | 0.3 | `C3.2 → s 0.975 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| BTN2_IN | F.Cu | 0.25 | `U1.14 → x=17.7 → se 0.3 → C4.1 → R5.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. |
| BTN2 | F.Cu | 0.25 | `R5.1 → s:R4.2` | Nối R nối tiếp với pull-up phía dưới trunk. |
| BTN2 | F.Cu | 0.25 | `SW2.1#1 → SW2.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN2 | F.Cu | 0.25 | `R4.2 → y=14.299999999999999` | Thẳng xuống đường nối hai pad 1 của nút. |
| GND | F.Cu | 0.3 | `C4.2 → s 0.975 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| BTN3_IN | F.Cu | 0.25 | `U1.15 → x=20.7 → se 0.3 → C5.1 → R7.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. |
| BTN3 | F.Cu | 0.25 | `R7.1 → s:R6.2` | Nối R nối tiếp với pull-up phía dưới trunk. |
| BTN3 | F.Cu | 0.25 | `SW3.1#1 → SW3.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN3 | F.Cu | 0.25 | `R6.2 → y=14.299999999999999` | Thẳng xuống đường nối hai pad 1 của nút. |
| GND | F.Cu | 0.3 | `C5.2 → s 0.975 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| BTN4_IN | F.Cu | 0.25 | `U1.16 → x=23.7 → se 0.3 → C6.1 → R9.2` | Ra khỏi hàng pad, gập 45° xuống cột của nó, qua pad tụ rồi tới R nối tiếp. Chân thấp hơn gập trước nên bốn đường lồng nhau. |
| BTN4 | F.Cu | 0.25 | `R9.1 → s:R8.2` | Nối R nối tiếp với pull-up phía dưới trunk. |
| BTN4 | F.Cu | 0.25 | `SW4.1#1 → SW4.1#2` | Hai pad 1 của nút nối nhau dưới thân nút. |
| BTN4 | F.Cu | 0.25 | `R8.2 → y=13.0 → se 0.3 → x=30.45 → se 0.3 → SW4.1#1` | Nút 4 nằm lệch về E: đối xứng với nút 1. |
| GND | F.Cu | 0.3 | `C6.2 → s 0.975 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `SW1.2#1 → SW4.2#2` | Một track GND chạy dọc cạnh S nối tám pad GND của bốn nút. |
| GND | F.Cu | 0.4 | `SW1.2#1 → n 1.1 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `SW2.2#1 → n 1.1 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `SW3.2#1 → n 1.1 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `SW4.2#1 → n 1.1 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.06, VCAP ×1.03, NRST ×1.17, SWIM ×1.06, BTN1 ×1.19, BTN1_IN ×1.11, BTN2 ×1.1, BTN2_IN ×1.15, BTN3 ×1.01, BTN3_IN ×1.16, BTN4 ×1.12, BTN4_IN ×1.17.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−4.55): R7 (other) cách pad đích U1.15 7.12 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): C5 (cap_signal) cách pad đích U1.15 6.68 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): R9 (other) cách pad đích U1.16 10.15 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−4.55): C6 (cap_signal) cách pad đích U1.16 9.75 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_EDGE** (−2.5): J2 cách cạnh E 5.73 mm.
- **P_SAT_GAP** (−1.75): R5 (other) cách pad đích U1.14 4.16 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−0.92): C4 (cap_signal) cách pad đích U1.14 3.61 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).

- Tụ và R nối tiếp của nút 2–4 cách chân MCU 3.6–9.7 mm: bốn chân PC3–PC6 cách nhau 0.65 mm, mỗi cột R+pull-up cần 3.0 mm; chỉ cột đầu tiên ở sát chân.
- NRST dài như T18.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
