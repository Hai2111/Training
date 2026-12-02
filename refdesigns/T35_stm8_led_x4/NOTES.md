# T35 stm8_led_x4 — thiết kế tham chiếu

> STM8 + 4 LED báo trạng thái lặp lại

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.8 · bố trí 97.5 · đi dây 99.8 |
| Board | 27.3 x 11.7 mm = 319.4 mm² (dataset gợi ý 400 mm²; tổng courtyard 161.8 mm²) |
| Track / via | 46 đoạn, 112.1 mm / 6 via ({'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 4 / 126.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 12 cảnh báo {'warning:silk_overlap': 12} |
| DRC thuộc đúng file này | có (SHA256 `ca7b3354a4a7ffb2…`, chạy 2026-12-02T05:32:24Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 319 mm2 (gợi ý 400). Bốn hàng R+LED nằm trong túi giữa SWIM (bắc), NRST (nam, đông) và chip (tây).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 6.1 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.65, 7.1 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ngang chân VCAP (khe 0.68 mm), pad GND ngang chân VSS. Tham chiếu TLDR STM8S003: 2.68 mm. |
| C2 | C_0603 100n | 5.65, 10.1 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên chân 9 (khe 0.74 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 5.05, 4.2 | 0° | R kéo NRST: pad 2 quay về chân 4 (khe 0.58 mm). |
| J1 | HDR_2 5V | 1.9, 9.325 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 25.4, 1.935 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| R5 | R_0603 1k | 17.425, 5.4 | 0° | R của LED4: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất. |
| D4 | LED_0603 LED | 21.7, 5.4 | 180° | LED cùng hàng với R, anode quay về R, cathode ra via GND. |
| R4 | R_0603 1k | 17.725, 6.9 | 0° | R của LED3: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất. |
| D3 | LED_0603 LED | 21.7, 6.9 | 180° | LED cùng hàng với R, anode quay về R, cathode ra via GND. |
| R3 | R_0603 1k | 18.125, 8.4 | 0° | R của LED2: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất. |
| D2 | LED_0603 LED | 21.7, 8.4 | 180° | LED cùng hàng với R, anode quay về R, cathode ra via GND. |
| R2 | R_0603 1k | 18.425, 9.9 | 0° | R của LED1: pad 1 ngay sau đoạn chéo tách hàng; các R so le để mỗi cái gần chân của nó nhất. |
| D1 | LED_0603 LED | 21.7, 9.9 | 180° | LED cùng hàng với R, anode quay về R, cathode ra via GND. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 0.68 mm | 1.5 / 3.0 mm | 1.95 mm |
| C2 | decoupling | U1.9 | 0.74 mm | 1.5 / 3.0 mm | 2.28 mm |
| R1 | other | U1.4 | 0.58 mm | 3.0 / 6.0 mm |  |
| R2 | other | U1.14 | 3.86 mm | 3.0 / 6.0 mm |  |
| R3 | other | U1.15 | 3.18 mm | 3.0 / 6.0 mm |  |
| R4 | other | U1.16 | 2.54 mm | 3.0 / 6.0 mm |  |
| R5 | other | U1.17 | 2.2 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C2.1` | Nguồn vào thẳng tới pad tụ 100n. |
| +5V | F.Cu | 0.3 | `U1.9 → x=6.6000000000000005 → w=0.4 → d:C2.1` | Cổ 0.3 mm tại pad TSSOP rồi mở ra 0.4 mm, chéo 45° vào đúng tâm pad tụ. |
| +5V | F.Cu | 0.4 | `[4.225, 9.325] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R. |
| VCAP | F.Cu | 0.25 | `U1.8 → s:C1.1` | 1.9 mm, không nhánh, không via. |
| GND | F.Cu | 0.25 | `U1.7 → x=6.4 → d:C1.2` | VSS về thẳng pad GND của tụ VCAP. |
| GND | F.Cu | 0.3 | `C1.2 → n 1.025 → via` | Via GND của VSS/tụ VCAP ngay trên pad tụ (dưới thân chip dành cho track tín hiệu). |
| GND | F.Cu | 0.4 | `C2.2 → x=4.550000000000001 → via` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → x=6.65 → d:R1.2` | Chân 4 sang R kéo, 1.5 mm. |
| +5V | F.Cu | 0.4 | `R1.1 → y=1.6999999999999995 → ne 0.3 → s:J2.1` | Nguồn sang header SWIM đi vòng phía bắc chip, nối tiếp từ nhánh của R kéo NRST: phía nam và phía đông chip để trống cho tín hiệu. |
| SWIM | F.Cu | 0.25 | `U1.18 → J2.2` | Thẳng. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → se 0.3 → y=10.6 → se 0.3 → x=23.8 → ne 0.3 → y=8.314999999999998 → d:J2.3` | NRST chui dưới thân TSSOP, ra ở đầu dưới chip, vòng phía nam rồi lên chân 3 của header. Không via. |
| LED4 | F.Cu | 0.25 | `U1.17 → x=15.8 → d:R5.1` | Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt. |
| LED4_A | F.Cu | 0.25 | `R5.2 → D4.2` | Thẳng. |
| GND | F.Cu | 0.3 | `D4.1 → e 0.9 → via` | Via GND của cathode. |
| LED3 | F.Cu | 0.25 | `U1.16 → x=15.3 → d:R4.1` | Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt. |
| LED3_A | F.Cu | 0.25 | `R4.2 → D3.2` | Thẳng. |
| GND | F.Cu | 0.3 | `D3.1 → e 0.9 → via` | Via GND của cathode. |
| LED2 | F.Cu | 0.25 | `U1.15 → x=14.8 → d:R3.1` | Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt. |
| LED2_A | F.Cu | 0.25 | `R3.2 → D2.2` | Thẳng. |
| GND | F.Cu | 0.3 | `D2.1 → e 0.9 → via` | Via GND của cathode. |
| LED1 | F.Cu | 0.25 | `U1.14 → x=14.3 → d:R2.1` | Ra khỏi hàng pad rồi chéo 45° xuống hàng của nó; chân thấp hơn gập trước nên bốn đường lồng nhau, không cắt. |
| LED1_A | F.Cu | 0.25 | `R2.2 → D1.2` | Thẳng. |
| GND | F.Cu | 0.3 | `D1.1 → e 0.9 → via` | Via GND của cathode. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.17, VCAP ×1.03, NRST ×1.43, SWIM ×1.0, LED1 ×1.06, LED1_A ×1.0, LED2 ×1.08, LED2_A ×1.0, LED3 ×1.08, LED3_A ×1.0, LED4 ×1.03, LED4_A ×1.0.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−2.04): R2 (other) cách pad đích U1.14 3.86 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **P_SAT_GAP** (−0.42): R3 (other) cách pad đích U1.15 3.18 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **R_DETOUR** (−0.18): net NRST: track 28.4 mm so với cây ngắn nhất 19.9 mm (x1.43).

- R của LED cách chân MCU 2.2–4.0 mm: bốn chân cách nhau 0.65 mm phải tách ra bốn hàng cách nhau 1.5 mm.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
