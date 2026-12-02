# T44 esp32_microsd — thiết kế tham chiếu

> ESP32-S3 + microSD SPI

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 91.4 · bố trí 95.5 · đi dây 88.0 |
| Board | 27.4 x 42.8 mm = 1172.7 mm² (dataset gợi ý 900 mm²; tổng courtyard 1804.6 mm²) |
| Track / via | 86 đoạn, 194.1 mm / 6 via ({'power': 1, 'gnd': 5}) |
| Giao cắt ratsnest / HPWL | 16 / 204.2 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `e6d3b52f3d74b721…`, chạy 2026-12-02T05:33:58Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1173 mm2 (gợi ý 900). Như T21, kéo dài xuống dưới 16 mm cho khe thẻ; khe thẻ và nút BOOT cùng nằm trên cạnh S.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 17.3, 6.75 | 0° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C2 | C_0603 100n | 6.7, 1.985 | 90° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C1 | C_0805 10u | 4.9, 1.81 | 90° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C3 | C_0603 1u | 6.7, 5.05 | -90° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R1 | R_0603 10k | 4.9, 5.1 | 90° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| J1 | HDR_2 3V3 | 1.8, 20.65 | 0° | Cạnh W, ngang vùng pull-up của thẻ: từ đây +3V3 lên module trên F.Cu và sang thẻ bằng 5.4 mm B.Cu. |
| J2 | MICROSD microSD | 10.7, 33.875 | 0° | Cạnh S, lệch về W để nút BOOT nằm cạnh bên phải; hàng pad quay lên module. |
| C5 | C_0603 100n | 9.4, 24.25 | 180° | Tụ 100n ngay trên pad VDD (khe 0.83 mm); pad GND nằm trên pad VSS. |
| C4 | C_0805 10u | 9.225, 22.5 | 180° | Tụ 10u phía trên tụ 100n, tâm pad 1 nằm đúng trên đường thẳng xuống VDD. |
| R2 | R_0603 10k | 11.8, 23.45 | -90° | Pull-up CMD đứng ngay trên pad CMD. |
| R6 | R_0603 10k | 13.3, 23.45 | -90° | Pull-up DAT3 (CS). |
| R5 | R_0603 10k | 14.8, 23.45 | -90° | Pull-up DAT2. |
| R3 | R_0603 10k | 6.75, 23.45 | -90° | Pull-up DAT0 đứng ngay trên pad DAT0. |
| R4 | R_0603 10k | 5.25, 23.45 | -90° | Pull-up DAT1. |
| SW1 | BTN_6x6 BOOT | 22.9, 39.7 | 0° | Cạnh S; pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | U1.2 | 0.63 mm | 1.5 / 3.0 mm | 1.85 mm |
| R1 | other | U1.3 | 2.43 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 0.63 mm | 3.0 / 6.0 mm |  |
| C4 | decoupling | J2.4 | 2.32 mm | 1.5 / 3.0 mm | 3.65 mm |
| C5 | decoupling | J2.4 | 0.82 mm | 1.5 / 3.0 mm | 1.9 mm |
| R2 | other | J2.3 | 0.88 mm | 3.0 / 6.0 mm |  |
| R3 | other | J2.7 | 0.88 mm | 3.0 / 6.0 mm |  |
| R4 | other | J2.8 | 0.88 mm | 3.0 / 6.0 mm |  |
| R5 | other | J2.1 | 1.01 mm | 3.0 / 6.0 mm |  |
| R6 | other | J2.2 | 0.88 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `C1.1 → C2.1 → U1.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[3.4, 2.76] → [3.4, 5.525] → [3.8, 5.925] → R1.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U1.3 → d:C3.1 → R1.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. |
| GND | F.Cu | 0.3 | `C3.2 → [6.7, 6.85] → via` | Via GND của tụ EN. |
| GND | F.Cu | 0.4 | `C1.2 → s:C2.2 → s:U1.1` | Pad GND của hai tụ về thẳng chân 1 (GND) của module. |
| GND | F.Cu | 0.5 | `C1.2 → [3.6, 0.86] → via` | Via hồi của tụ 10u/100n. |
| +3V3 | F.Cu | 0.5 | `J1.1 → [1.8, 3.26] → [2.3, 2.76] → C1.1` | Trunk +3V3 lên dọc cạnh W tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3. |
| SD_CS | F.Cu | 0.2 | `U1.18 → y=20.35 → d:15.900000000000002,27.65 → [15.5, 28.05] → [12.775, 28.05] → [12.375, 27.65] → J2.2` | Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. |
| SD_CMD | F.Cu | 0.2 | `U1.19 → y=20.35 → d:16.35,28.099999999999998 → [15.95, 28.5] → [11.675, 28.5] → [11.275, 28.1] → J2.3` | Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. |
| SD_CLK | F.Cu | 0.2 | `U1.20 → y=20.35 → d:16.8,28.549999999999997 → [16.4, 28.95] → [9.475, 28.95] → [9.075, 28.55] → J2.5` | Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. |
| SD_D0 | F.Cu | 0.2 | `U1.21 → y=20.35 → d:17.25,29.0 → [16.85, 29.4] → [7.275, 29.4] → [6.875, 29.0] → J2.7` | Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. |
| SD_CD | F.Cu | 0.2 | `U1.17 → [12.855, 20.3] → [12.455, 20.7] → [4.5, 20.7] → [4.1, 21.1] → [4.1, 24.675] → [4.825, 25.4] → J2.9` | CD là chân ngoài cùng phía W ở cả module lẫn thẻ: đi thẳng sang W phía trên hàng pull-up rồi xuống pad, không vào bó. |
| +3V3 | B.Cu | 0.5 | `J1.1 → s:6.750000000000001,21.75 → via` | Vùng pull-up bị đường CD và bó SPI vây kín trên F.Cu: +3V3 chui dưới đường CD bằng 5.4 mm B.Cu từ chân xuyên lỗ của header, lên lại bằng một via nằm trên thanh +3V3, cách pad pull-up 0.18 mm (không đè lên pad). |
| +3V3 | F.Cu | 0.4 | `R4.1 → R3.1 → [6.75, 21.75] → [7.15, 21.35] → [9.775, 21.35] → [10.175, 21.75] → C4.1` | Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> lên điểm via -> vòng phía trên pad GND của tụ 10u rồi xuống pad 1 của nó. |
| +3V3 | F.Cu | 0.4 | `C4.1 → C5.1 → J2.4` | Tụ 10u -> tụ 100n -> pad VDD, một đường thẳng. |
| +3V3 | F.Cu | 0.4 | `C4.1 → s:R2.1 → R6.1 → R5.1` | Thanh +3V3 của ba pull-up phía E, xuất phát từ tâm pad tụ 10u. |
| SD_CMD | F.Cu | 0.2 | `R2.2 → d:J2.3` | Pull-up xuống pad CMD. |
| SD_CS | F.Cu | 0.2 | `R6.2 → d:J2.2` | Pull-up xuống pad DAT3. |
| SD_D2 | F.Cu | 0.2 | `R5.2 → d:J2.1` | Pull-up xuống pad DAT2. |
| SD_D0 | F.Cu | 0.2 | `R3.2 → d:J2.7` | Pull-up xuống pad DAT0: lệch 0.125 mm ngay trong pad điện trở, rồi thẳng theo trục pad thẻ. |
| SD_D1 | F.Cu | 0.2 | `R4.2 → d:J2.8` | Pull-up xuống pad DAT1. |
| GND | F.Cu | 0.3 | `J2.6 → s:C5.2` | Pad VSS lên pad GND của tụ 100n. |
| GND | F.Cu | 0.4 | `C4.2 → s:C5.2` | Pad GND của hai tụ nối nhau. |
| GND | F.Cu | 0.4 | `C4.2 → d:7.600000000000001,23.549999999999997 → via` | Via hồi của hai tụ và pad VSS: vùng này bị track vây kín trên F.Cu. |
| GND | F.Cu | 0.4 | `J2.SH#3 → s 1.15 → via` | Pad vỏ phía E bị bó SPI vây kín trên F.Cu: via riêng xuống mặt GND. |
| IO0 | F.Cu | 0.25 | `U1.27 → SW1.1#2 → SW1.1#1` | Thẳng xuống pad nút; rồi nối sang pad cùng số ở phía bên kia, dưới thân nút (hai pad 1 thông nhau trong nút nhưng DRC cần đồng). |
| GND | F.Cu | 0.4 | `SW1.2#1 → e 1.3 → via` | Via GND của nút BOOT, dưới thân nút. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.26, EN ×1.02, IO0 ×1.0, SD_CMD ×2.3, SD_D0 ×1.8, SD_D1 ×1.07, SD_D2 ×1.06, SD_CS ×2.33, SD_CLK ×1.93, SD_CD ×1.46.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−2.5): C4 (decoupling) cách pad đích J2.4 2.32 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **P_SAT_GAP** (−2.05): C1 (decoupling) cách pad đích U1.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_VIA** (−2): 0 via trên net tín hiệu, 1 via trên net nguồn.
- **R_DETOUR** (−1.72): net SD_CS: track 16.7 mm so với cây ngắn nhất 7.2 mm (x2.33).
- **R_DETOUR** (−1.67): net SD_CMD: track 18.7 mm so với cây ngắn nhất 8.1 mm (x2.30).
- **R_DECOUPLE_PATH** (−1.63): C1 -> U1.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DECOUPLE_PATH** (−1.62): C4 -> J2.VDD: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−1.05): net SD_CLK: track 19.8 mm so với cây ngắn nhất 10.3 mm (x1.93).
- **R_DETOUR** (−0.84): net SD_D0: track 25.5 mm so với cây ngắn nhất 14.1 mm (x1.80).
- **R_DETOUR** (−0.27): net SD_CD: track 15.5 mm so với cây ngắn nhất 10.6 mm (x1.46).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Một via trên +3V3 (kèm 5.4 mm B.Cu) để vào vùng pull-up của thẻ; không via nào trên tín hiệu SPI.
- Tụ 10u của thẻ cách pad VDD 2.3 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.

## Chưa kiểm chứng

- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Bó SPI và một via GND nằm dưới thân khe thẻ: chỉ tránh các vùng cấm có trong footprint KiCad, chưa đối chiếu bản vẽ Hirose DM3AT.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
