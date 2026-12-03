# T44 esp32_microsd — thiết kế tham chiếu

> ESP32-S3 + microSD SPI

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 90.3 · bố trí 94.5 · đi dây 86.9 |
| Board | 27.4 x 42.8 mm = 1172.7 mm² (dataset gợi ý 900 mm²; tổng courtyard 1804.6 mm²) |
| Track / via | 77 đoạn, 182.2 mm / 14 via ({'power': 1, 'gnd': 13}) |
| Giao cắt ratsnest / HPWL | 16 / 204.9 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 13 |
| Nối đất (`refkit/ground.py`) | 16 pad GND dán, 16 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 13 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.931 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.2 mm: khe nhỏ nhất 0.25 mm; track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 4/4 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 4/4 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Track vào pad | 50 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `870aa043d77a69c3…`, chạy 2026-12-03T08:08:35Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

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
| C5 | C_0603 100n | 9.4, 24.125 | 180° | Tụ 100n ngay trên pad VDD (khe 0.95 mm); pad GND nằm chếch trên pad VSS, hai pad nối nhau qua vùng đổ đồng, mỗi pad có via ngay cạnh. |
| C4 | C_0805 10u | 9.225, 22.175 | 180° | Tụ 10u phía trên tụ 100n: tâm pad 1 nằm đúng trên đường thẳng xuống VDD và cùng tung độ với pad 1 của ba pull-up phía E, nên thanh +3V3 của chúng vào pad này đúng trục. |
| R2 | R_0603 10k | 11.67, 23.0 | -90° | Pull-up CMD: gần cột tụ nhất mà courtyard không chạm tụ 10u; pad 2 lệch pad CMD 0.4 mm. |
| R6 | R_0603 10k | 13.13, 23.0 | -90° | Pull-up DAT3 (CS), cách pull-up CMD 1.46 mm; pad 2 lệch pad DAT3 0.76 mm. |
| R5 | R_0603 10k | 14.59, 23.0 | -90° | Pull-up DAT2; pad 2 lệch pad DAT2 1.12 mm. Hàng pull-up cách hàng pad thẻ 1.33 mm: vừa đủ cho đoạn chéo dài nhất này cộng 0.1 mm thẳng ở mỗi đầu. |
| R3 | R_0603 10k | 6.625, 23.0 | -90° | Pull-up DAT0; pad 2 lệch pad DAT0 0.25 mm. |
| R4 | R_0603 10k | 5.15, 23.0 | -90° | Pull-up DAT1; pad 2 lệch pad DAT1 0.63 mm. |
| SW1 | BTN_6x6 BOOT | 22.9, 39.7 | 0° | Cạnh S; pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | U1.2 | 0.63 mm | 1.5 / 3.0 mm | 1.85 mm |
| R1 | other | U1.3 | 2.43 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 0.63 mm | 3.0 / 6.0 mm |  |
| C4 | decoupling | J2.4 | 2.65 mm | 1.5 / 3.0 mm | 3.97 mm |
| C5 | decoupling | J2.4 | 0.95 mm | 1.5 / 3.0 mm | 2.02 mm |
| R2 | other | J2.3 | 1.32 mm | 3.0 / 6.0 mm |  |
| R3 | other | J2.7 | 1.32 mm | 3.0 / 6.0 mm |  |
| R4 | other | J2.8 | 1.32 mm | 3.0 / 6.0 mm |  |
| R5 | other | J2.1 | 1.36 mm | 3.0 / 6.0 mm |  |
| R6 | other | J2.2 | 1.32 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `C1.1 → C2.1 → U1.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[3.4, 2.76] → [3.4, 5.525] → [3.8, 5.925] → R1.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U1.3 → z:C3.1 → R1.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. Thẳng ra khỏi pad module, một đoạn chéo 0.245 mm giữa khe 0.63 mm, thẳng vào pad tụ theo trục pad. |
| GND | via, không track | — | `C3.2 → [6.7, 6.85]` | Via GND của tụ EN. |
| GND | via, không track | — | `C2.2 → [5.8, 1.75]` | Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào. |
| GND | via, không track | — | `U1.1 → [9.85, 1.49]` | Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| GND | via, không track | — | `U1.40 → [24.75, 1.49]` | Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| +3V3 | F.Cu | 0.5 | `J1.1 → [1.8, 3.26] → [2.3, 2.76] → C1.1` | Trunk +3V3 lên dọc cạnh W tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3. |
| SD_CS | F.Cu | 0.2 | `U1.18 → y=20.35 → d:15.900000000000002,27.65 → [15.5, 28.05] → [12.775, 28.05] → [12.375, 27.65] → J2.2` | Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. |
| SD_CMD | F.Cu | 0.2 | `U1.19 → y=20.35 → d:16.35,28.099999999999998 → [15.95, 28.5] → [11.675, 28.5] → [11.275, 28.1] → J2.3` | Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. |
| SD_CLK | F.Cu | 0.2 | `U1.20 → y=20.35 → d:16.8,28.549999999999997 → [16.4, 28.95] → [9.475, 28.95] → [9.075, 28.55] → J2.5` | Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. |
| SD_D0 | F.Cu | 0.2 | `U1.21 → y=20.35 → d:17.25,29.0 → [16.85, 29.4] → [7.275, 29.4] → [6.875, 29.0] → J2.7` | Thứ tự bốn chân trên module ngược với thứ tự pad của thẻ: cả bó đi vòng qua đầu E của hàng pad rồi vào pad từ phía nam, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo, không via. |
| SD_CD | F.Cu | 0.2 | `U1.17 → [12.855, 20.15] → [12.555, 20.45] → [4.5, 20.45] → [4.1, 20.85] → [4.1, 24.675] → [4.825, 25.4] → J2.9` | CD là chân ngoài cùng phía W ở cả module lẫn thẻ: đi thẳng sang W phía trên hàng pull-up rồi xuống pad, không vào bó. |
| +3V3 | B.Cu | 0.5 | `J1.1 → s:6.625000000000001,21.299999999999997 → via` | Vùng pull-up bị đường CD và bó SPI vây kín trên F.Cu: +3V3 chui dưới đường CD bằng 4.9 mm B.Cu từ chân xuyên lỗ của header, lên lại bằng một via nằm trên thanh +3V3, cách pad pull-up 0.18 mm (không đè lên pad). |
| +3V3 | F.Cu | 0.4 | `R4.1 → R3.1 → [6.625, 21.3] → ne 0.3 → x=9.975000000000001 → se 0.2 → C4.1` | Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> thẳng lên điểm via -> vát 45°, vòng phía trên pad GND của tụ 10u (khe 0.25 mm), vát 45° rồi 0.25 mm thẳng xuống pad 1 của tụ từ phía trên theo trục pad. |
| +3V3 | F.Cu | 0.4 | `C4.1 → C5.1 → J2.4` | Tụ 10u -> tụ 100n -> pad VDD, một đường thẳng. |
| +3V3 | F.Cu | 0.4 | `R5.1 → R6.1 → R2.1 → C4.1` | Thanh +3V3 của ba pull-up phía E: một đường thẳng qua tâm pad 1 của ba điện trở, vào pad 1 của tụ 10u từ phía E theo trục pad và kết thúc ở tâm pad, trên đường VDD đi dọc. |
| SD_CMD | F.Cu | 0.2 | `R2.2 → z:J2.3` | Pull-up xuống pad CMD: thẳng ra khỏi pad, một đoạn chéo 0.4 mm giữa khe, thẳng vào pad thẻ theo trục pad. |
| SD_CS | F.Cu | 0.2 | `R6.2 → z:J2.2` | Pull-up xuống pad DAT3: đoạn chéo 0.76 mm, song song với hai đoạn chéo bên cạnh. |
| SD_D2 | F.Cu | 0.2 | `R5.2 → z:J2.1` | Pull-up xuống pad DAT2: đoạn chéo 1.12 mm, 0.1 mm thẳng ở mỗi đầu. |
| SD_D0 | F.Cu | 0.2 | `R3.2 → z:J2.7` | Pull-up xuống pad DAT0: thẳng ra khỏi pad, một đoạn chéo 0.25 mm giữa khe, thẳng vào pad thẻ theo trục pad. |
| SD_D1 | F.Cu | 0.2 | `R4.2 → z:J2.8` | Pull-up xuống pad DAT1: đoạn chéo 0.63 mm. |
| GND | via, không track | — | `C5.2 → x=7.650000000000001` | Via hồi của hai tụ, ngay cạnh pad GND của tụ 100n (khe 0.23 mm) và chếch dưới pad GND của tụ 10u (khe 0.93 mm): vùng này bị track vây kín trên F.Cu. |
| GND | via, không track | — | `J2.6 → [7.925, 25.0]` | Pad VSS của thẻ: via riêng ngay trên pad (khe 0.25 mm), lệch 0.05 mm về W để cách pad GND của tụ 100n 0.17 mm. Via của hai tụ cách pad này 1.13 mm; khoảng giữa pad GND của tụ 10u và pad VSS dài 2.65 mm, một via không gần được cả hai. |
| GND | via, không track | — | `J2.SH#1 → e 1.2` | Pad vỏ phía W của khe thẻ: via riêng ngay cạnh pad về phía trong khe thẻ (khe 0.4 mm), không track. |
| GND | via, không track | — | `J2.10 → n 1.1` | Pad 10 (tiếp điểm công tắc phát hiện thẻ, nối GND): via ngay phía trên pad (khe 0.4 mm). Phía E của pad, cách mép pad 0.2 mm, là một dải cấm đồng rộng 0.7 mm của footprint, nên via nằm dọc theo cạnh khe thẻ, giữa hai vùng cấm. |
| GND | via, không track | — | `J2.SH#2 → e 1.2` | Pad vỏ dài phía W: via ngay cạnh pad (khe 0.4 mm). |
| GND | via, không track | — | `J2.SH#3 → s 1.15` | Pad vỏ phía E bị bó SPI vây kín trên F.Cu: via riêng xuống mặt GND. |
| GND | via, không track | — | `J2.SH#4 → n 1.5` | Pad vỏ ở góc SE: via ngay phía trên pad (khe 0.25 mm). Phía W của pad là vùng cấm đồng của footprint. |
| IO0 | F.Cu | 0.25 | `U1.27 → SW1.1#2 → SW1.1#1` | Thẳng xuống pad nút; rồi nối sang pad cùng số ở phía bên kia, dưới thân nút (hai pad 1 thông nhau trong nút nhưng DRC cần đồng). |
| GND | via, không track | — | `SW1.2#1 → e 1.3` | Via GND của nút BOOT, dưới thân nút. |
| GND | via, không track | — | `SW1.2#2 → w 1.3` | Pad GND thứ hai của nút (hai pad cách nhau 4.9 mm): via riêng, đối xứng, dưới thân nút. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.27, EN ×1.02, IO0 ×1.0, SD_CMD ×2.31, SD_D0 ×1.79, SD_D1 ×1.07, SD_D2 ×1.08, SD_CS ×2.4, SD_CLK ×1.93, SD_CD ×1.47.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−3.48): C4 (decoupling) cách pad đích J2.4 2.65 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−2.44): C4 -> J2.VDD: đường đồng 3.97 mm (tốt <= 3.0, tối đa 5.0).
- **P_SAT_GAP** (−2.05): C1 (decoupling) cách pad đích U1.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_VIA** (−2): 0 via trên net tín hiệu, 1 via trên net nguồn.
- **R_DETOUR** (−1.84): net SD_CS: track 17.1 mm so với cây ngắn nhất 7.1 mm (x2.40).
- **R_DETOUR** (−1.69): net SD_CMD: track 19.1 mm so với cây ngắn nhất 8.3 mm (x2.31).
- **R_DECOUPLE_PATH** (−1.63): C1 -> U1.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−1.05): net SD_CLK: track 19.8 mm so với cây ngắn nhất 10.3 mm (x1.93).
- **R_DETOUR** (−0.82): net SD_D0: track 26.0 mm so với cây ngắn nhất 14.5 mm (x1.79).
- **R_DETOUR** (−0.28): net SD_CD: track 15.5 mm so với cây ngắn nhất 10.6 mm (x1.47).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- Một via trên +3V3 (kèm 5.4 mm B.Cu) để vào vùng pull-up của thẻ; không via nào trên tín hiệu SPI.
- Tụ 10u của thẻ cách pad VDD 2.5 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.

## Chưa kiểm chứng

- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Bó SPI và năm via GND (cạnh các pad vỏ và pad 10) nằm dưới thân khe thẻ: chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
