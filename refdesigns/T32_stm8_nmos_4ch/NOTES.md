# T32 stm8_nmos_4ch — thiết kế tham chiếu

> STM8 + 4 kênh MOSFET lặp

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.1 · bố trí 100.0 · đi dây 96.6 |
| Board | 25.1 x 22.8 mm = 572.3 mm² (dataset gợi ý 900 mm²; tổng courtyard 270.9 mm²) |
| Track / via | 67 đoạn, 161.4 mm / 11 via ({'gnd': 10, 'sensitive': 1}) |
| Giao cắt ratsnest / HPWL | 10 / 172.9 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `fb2f2f06d4d1c604…`, chạy 2026-12-02T05:33:01Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 572 mm2 (gợi ý 900).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 6.1 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn. |
| C1 | C_0603 1u | 5.65, 7.1 | 90° | Tụ VCAP dọc trước chân 7-8: pad 1 ngang chân VCAP (khe 0.68 mm), pad GND ngang chân VSS. Tham chiếu TLDR STM8S003: 2.68 mm. |
| C2 | C_0603 100n | 5.65, 10.1 | -90° | Tụ 100n của VDD ngay dưới tụ VCAP, pad 1 quay lên chân 9 (khe 0.74 mm; tham chiếu 1.34). |
| R1 | R_0603 10k | 5.05, 4.2 | 0° | R kéo NRST: pad 2 quay về chân 4 (khe 0.58 mm). |
| J1 | HDR_2 5V | 1.9, 9.325 | 180° | Cạnh W, xoay 180°: nguồn (chân 1) ở dưới cùng tung độ pad 1 của tụ VDD, GND ở trên. |
| J2 | HDR_4 SWIM | 23.15, 1.935 | 0° | Cạnh E: chân 2 (SWIM) ngang chân 18; nguồn ở trên cùng, NRST và GND ở dưới. |
| Q1 | AO3400A AO3400A | 8.85, 15.1 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R2 | R_0603 100 | 9.8, 11.6 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R3 | R_0603 10k | 7.9, 11.6 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.28 mm; pad GND ở trên. |
| Q2 | AO3400A AO3400A | 12.45, 15.1 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R4 | R_0603 100 | 13.4, 11.6 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R5 | R_0603 10k | 11.5, 11.6 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.28 mm; pad GND ở trên. |
| Q3 | AO3400A AO3400A | 16.05, 15.1 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R6 | R_0603 100 | 17.0, 11.6 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R7 | R_0603 10k | 15.1, 11.6 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.28 mm; pad GND ở trên. |
| Q4 | AO3400A AO3400A | 19.65, 15.1 | -90° | MOSFET xoay -90°: S và G ở hàng trên (phía điều khiển), D ở dưới quay về connector tải. |
| R8 | R_0603 100 | 20.6, 11.6 | -90° | R nối tiếp gate đứng ngay trên chân G: pad 2 cách pad G 0.6 mm (tham chiếu 0.53–1.08). |
| R9 | R_0603 10k | 18.7, 11.6 | 90° | R kéo xuống đứng song song: pad 1 (gate) ngang pad 2 của R nối tiếp, khe tới pad G 1.28 mm; pad GND ở trên. |
| J3 | JST_PH_5 LOAD | 9.25, 19.3 | 0° | Cạnh S; chân 1 (+5V) ở phía W, các chân tải theo đúng thứ tự kênh từ W sang E. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 0.68 mm | 1.5 / 3.0 mm | 1.95 mm |
| C2 | decoupling | U1.9 | 0.74 mm | 1.5 / 3.0 mm | 2.28 mm |
| R1 | other | U1.4 | 0.58 mm | 3.0 / 6.0 mm |  |
| R2 | gate | Q1.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R3 | gate | Q1.1 | 1.27 mm | 1.5 / 3.0 mm |  |
| R4 | gate | Q2.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R5 | gate | Q2.1 | 1.27 mm | 1.5 / 3.0 mm |  |
| R6 | gate | Q3.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R7 | gate | Q3.1 | 1.27 mm | 1.5 / 3.0 mm |  |
| R8 | gate | Q4.1 | 0.6 mm | 1.5 / 3.0 mm |  |
| R9 | gate | Q4.1 | 1.27 mm | 1.5 / 3.0 mm |  |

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
| NRST | F.Cu | 0.25 | `U1.4 → x=8.9 → via → d:J2.3` | NRST ở cột trái còn header nạp ở cạnh E; phía nam chip dành cho các đường PWM và phía bắc cho nguồn, nên NRST xuống B.Cu dưới thân chip. Đầu kia là chân xuyên lỗ của header nên không cần via thứ hai. |
| GATE1 | F.Cu | 0.25 | `R2.2 → Q1.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE1 | F.Cu | 0.25 | `R2.2 → R3.1` | Sang R kéo xuống, 1.9 mm. |
| GND | F.Cu | 0.3 | `R3.2 → n 0.975 → via` | Via GND của R kéo xuống. |
| GND | F.Cu | 0.5 | `Q1.2 → s 1.5375 → via` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATE2 | F.Cu | 0.25 | `R4.2 → Q2.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE2 | F.Cu | 0.25 | `R4.2 → R5.1` | Sang R kéo xuống, 1.9 mm. |
| GND | F.Cu | 0.3 | `R5.2 → n 0.975 → via` | Via GND của R kéo xuống. |
| GND | F.Cu | 0.5 | `Q2.2 → s 1.5375 → via` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATE3 | F.Cu | 0.25 | `R6.2 → Q3.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE3 | F.Cu | 0.25 | `R6.2 → R7.1` | Sang R kéo xuống, 1.9 mm. |
| GND | F.Cu | 0.3 | `R7.2 → n 0.975 → via` | Via GND của R kéo xuống. |
| GND | F.Cu | 0.5 | `Q3.2 → s 1.5375 → via` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| GATE4 | F.Cu | 0.25 | `R8.2 → Q4.1` | R nối tiếp thẳng xuống chân G, 1.6 mm. |
| GATE4 | F.Cu | 0.25 | `R8.2 → R9.1` | Sang R kéo xuống, 1.9 mm. |
| GND | F.Cu | 0.3 | `R9.2 → n 0.975 → via` | Via GND của R kéo xuống. |
| GND | F.Cu | 0.5 | `Q4.2 → s 1.5375 → via` | Via GND ngay dưới chân S: dòng tải hồi về mặt B.Cu. |
| PWM1 | F.Cu | 0.25 | `U1.1 → x=9.5 → se 0.3 → R2.1` | PD4 (chân 1) vào đầu trong của pad, chui dưới thân chip xuống thẳng R nối tiếp của kênh 1. |
| PWM2 | F.Cu | 0.25 | `U1.20 → x=11.700000000000001 → sw 0.3 → y=8.774999999999999 → d:R4.1` | PD3 (chân 20) cũng chui dưới thân chip, ra ở đầu dưới rồi chéo sang kênh 2. |
| PWM3 | F.Cu | 0.25 | `U1.10 → x=8.5 → se 0.3 → y=11.3 → se 0.3 → x=15.700000000000001 → ne 0.825 → R6.1` | PA3 (chân 10) ra ở phía W của hai đường kia nhưng kênh của nó ở phía E: nó chạy ngang y=qy-3.5, CHUI DƯỚI THÂN bốn điện trở của kênh 1 và 2 (khe 0.85 mm giữa hai pad 0603) thay cho hai via. |
| PWM4 | F.Cu | 0.25 | `U1.13 → s:R8.1` | PC3 (chân 13) ở cột phải: thẳng ra E rồi chéo xuống kênh 4. |
| LOAD1 | F.Cu | 0.6 | `Q1.3 → se 0.5 → w=0.8 → d:J3.2` | Rời chân D với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã ra khỏi pad; chéo về hoành độ chân connector rồi thẳng xuống. |
| LOAD2 | F.Cu | 0.6 | `Q2.3 → se 0.5 → w=0.8 → d:J3.3` | Rời chân D với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã ra khỏi pad; chéo về hoành độ chân connector rồi thẳng xuống. |
| LOAD3 | F.Cu | 0.6 | `Q3.3 → sw 0.5 → w=0.8 → d:J3.4` | Rời chân D với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã ra khỏi pad; chéo về hoành độ chân connector rồi thẳng xuống. |
| LOAD4 | F.Cu | 0.6 | `Q4.3 → sw 0.5 → w=0.8 → d:J3.5` | Rời chân D với bề rộng bằng pad (0.6 mm), mở ra 0.8 mm khi đã ra khỏi pad; chéo về hoành độ chân connector rồi thẳng xuống. |
| +5V | F.Cu | 0.8 | `J1.1 → s:J3.1` | Nguồn tải đi dọc cạnh W từ header nguồn xuống chân 1 của connector tải, 0.8 mm, tách khỏi phần điều khiển. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.8 mm | 2.03 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.19, VCAP ×1.03, NRST ×1.05, SWIM ×1.0, PWM1 ×1.22, GATE1 ×1.0, LOAD1 ×1.05, PWM2 ×1.33, GATE2 ×1.0, LOAD2 ×1.07, PWM3 ×1.25, GATE3 ×1.0, LOAD3 ×1.07, PWM4 ×1.08, GATE4 ×1.0, LOAD4 ×1.05.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−3): 1 via trên net tín hiệu, 0 via trên net nguồn.
- **R_DETOUR** (−0.03): net PWM2: track 10.1 mm so với cây ngắn nhất 7.6 mm (x1.33).

- Một via trên NRST: mọi hướng cùng lớp quanh chip đã dùng cho nguồn (bắc), SWIM (đông) và PWM (nam).

## Chưa kiểm chứng

- Dòng tải không có trong topology: track tải 0.8 mm chịu ~2.0 A theo IPC-2221; mỗi chân S chỉ có một via 0.3 mm (~1.5 A) cộng zone F.Cu.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
