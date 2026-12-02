# T50 esp32_rs485_sd_logger — thiết kế tham chiếu

> Mini logger: USB-C nguồn, AMS1117, ESP32-S3, RS485, microSD, LED, nút

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 94.6 · bố trí 97.6 · đi dây 92.2 |
| Board | 36.15 x 47.65 mm = 1722.5 mm² (dataset gợi ý 1600 mm²; tổng courtyard 2093.9 mm²) |
| Track / via | 166 đoạn, 328.0 mm / 15 via ({'power': 2, 'gnd': 13}) |
| Giao cắt ratsnest / HPWL | 21 / 299.3 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 4 cảnh báo {'warning:silk_edge_clearance': 4} |
| DRC thuộc đúng file này | có (SHA256 `535de37bbd18fa65…`, chạy 2026-12-02T05:34:26Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1723 mm2 (gợi ý 1600). Module xoay -90°, anten nhô ra cạnh E. Trên: USB-C và LDO; dải giữa phía W: RS-485; dưới: khe thẻ (W) và nút BOOT cùng trên cạnh S.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 18.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 17.55, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.8 mm về E để nhường cột VBUS cho tụ bulk. |
| R1 | R_0603 5.1k | 19.45, 10.45 | -90° | CC1: đối xứng với điện trở CC2 qua trục connector. |
| C1 | C_0805 10u | 15.1, 9.95 | 180° | Tụ bulk nằm ngang ngay dưới pad VBUS trái: pad 1 nằm TRÊN đường VBUS đi xuống (khe 0.8 mm tới pad connector), pad GND quay ra mép W. |
| D1 | TVS_0402 TVS 5V | 22.1, 9.6 | 0° | TVS ngay cạnh pad VBUS phải (khe 0.86 mm; tham chiếu IC ESD: 1.66–2.70 mm), anode quay ra chân vỏ. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 31.4, 3.8 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C2 | C_0805 10u | 25.85, 7.05 | -90° | Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 0.68 mm. |
| C3 | C_0805 22u | 25.85, 2.85 | 90° | Tụ ra: pad 1 cùng tung độ chân VOUT, pad GND cùng phía chân GND; khe 0.68 mm (tham chiếu 0.93). |
| U2 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 29.4, 30.0 | -90° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C5 | C_0603 100n | 34.165, 19.4 | 0° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C4 | C_0805 10u | 34.34, 17.6 | 0° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C6 | C_0603 1u | 31.1, 19.4 | -180° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R3 | R_0603 10k | 31.05, 17.6 | 0° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| U3 | SP3485 SP3485EN | 14.1, 16.8 | 180° | Xoay 180°: cột chân 5-8 (GND, A, B, VCC) quay về connector bus, cột 1-4 (RO, RE#, DE, DI) quay về MCU. |
| J2 | JST_PH_3 RS485 | 3.4, 15.8 | -90° | Connector bus phía W; A ở trên, B ở dưới, đối xứng qua trục giữa chân A/B của IC. |
| R4 | R_0603 120 | 9.5, 16.8 | -90° | Điện trở đầu cuối 120R vắt ngang giữa A và B ngay sau chân IC. |
| R5 | R_0603 680 | 7.9, 14.975 | -90° | Bias A lên nguồn: pad 2 nằm trên đường A. |
| R6 | R_0603 680 | 7.9, 18.625 | -90° | Bias B xuống GND: đối xứng với bias A. |
| C7 | C_0603 100n | 11.5, 20.3 | 180° | Tụ 100n ngay dưới chân VCC (chân 8), khe 0.82 mm (tham chiếu 0.0–1.48); pad 1 quay về phía đường nguồn đi ra từ gầm chip. |
| D2 | TVS_0402 SM712-equiv | 6.3, 15.315 | 90° | TVS của A đứng ngay sau connector: cathode trên đường A, khe 1.7 mm; xung gặp TVS trước mọi linh kiện khác. |
| D3 | TVS_0402 SM712-equiv | 6.3, 18.285 | -90° | TVS của B, đối xứng. |
| J3 | MICROSD microSD | 8.0, 38.725 | 0° | Cạnh S, góc SW: hàng pad quay lên; bó SPI từ cột chân W của module đi xuống ngay cạnh đầu E của hàng pad. |
| C9 | C_0603 100n | 6.7, 29.1 | 180° | Tụ 100n ngay trên pad VDD (khe 0.83 mm); pad GND nằm trên pad VSS. |
| C8 | C_0805 10u | 6.525, 27.35 | 180° | Tụ 10u phía trên tụ 100n, tâm pad 1 nằm đúng trên đường thẳng xuống VDD. |
| R7 | R_0603 10k | 9.1, 28.3 | -90° | Pull-up CMD. |
| R11 | R_0603 10k | 10.6, 28.3 | -90° | Pull-up DAT3 (CS). |
| R10 | R_0603 10k | 12.1, 28.3 | -90° | Pull-up DAT2. |
| R8 | R_0603 10k | 4.05, 28.3 | -90° | Pull-up DAT0. |
| R9 | R_0603 10k | 2.55, 28.3 | -90° | Pull-up DAT1. |
| SW1 | BTN_6x6 BOOT | 21.3, 44.55 | 0° | Cạnh S, bên phải khe thẻ; pad 1 bên trái nằm thẳng dưới chân IO0. |
| R12 | R_0603 1k | 24.055, 40.6 | 0° | R của LED nằm ngang giữa module và nút BOOT, pad 1 thẳng dưới chân IO38 (khe 0.63 mm). |
| D4 | LED_0603 LED | 27.1, 40.6 | 180° | LED nối tiếp ngay sau R, cathode quay về E. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.82 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 0.86 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 0.8 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U1.3 | 0.67 mm | 2.0 / 4.0 mm | 2.4 mm |
| C3 | ldo_cap | U1.2 | 0.67 mm | 2.0 / 4.0 mm | 2.4 mm |
| C4 | decoupling | U2.2 | 2.17 mm | 1.5 / 3.0 mm | 3.65 mm |
| C5 | decoupling | U2.2 | 0.62 mm | 1.5 / 3.0 mm | 1.85 mm |
| R3 | other | U2.3 | 2.42 mm | 3.0 / 6.0 mm |  |
| C6 | cap_signal | U2.3 | 0.62 mm | 3.0 / 6.0 mm |  |
| C7 | decoupling | U3.8 | 0.82 mm | 1.5 / 3.0 mm | 1.86 mm |
| D2 | esd | J2.1 | 1.7 mm | 2.0 / 4.0 mm |  |
| D3 | esd | J2.2 | 1.7 mm | 2.0 / 4.0 mm |  |
| C8 | decoupling | J3.4 | 2.32 mm | 1.5 / 3.0 mm | 3.65 mm |
| C9 | decoupling | J3.4 | 0.82 mm | 1.5 / 3.0 mm | 1.9 mm |
| R7 | other | J3.3 | 0.88 mm | 3.0 / 6.0 mm |  |
| R8 | other | J3.7 | 0.88 mm | 3.0 / 6.0 mm |  |
| R9 | other | J3.8 | 0.88 mm | 3.0 / 6.0 mm |  |
| R10 | other | J3.1 | 1.01 mm | 3.0 / 6.0 mm |  |
| R11 | other | J3.2 | 0.88 mm | 3.0 / 6.0 mm |  |
| R12 | other | U2.31 | 0.62 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| CC2 | F.Cu | 0.25 | `J1.B5 → s:R2.1` | Thẳng xuống rồi chéo 45° vào pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → s:R1.1` | Đối xứng CC2. |
| +5V | F.Cu | 0.4 | `J1.A9 → C1.1 → y=10.25 → se 0.2 → x=20.75 → ne 0.2 → J1.A4` | Pad VBUS trái thẳng xuống, đi XUYÊN QUA pad tụ bulk, rồi nối sang pad VBUS phải bằng tuyến chui dưới thân hai điện trở CC (khe 0.85 mm giữa hai pad 0603): không via, không nhánh cụt vào tụ. |
| GND | F.Cu | 0.4 | `R2.2 → x=18.5 → via → layer=F.Cu → R1.2` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe 0.95 mm giữa hai pad: via không đè lên pad nào. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.25 → via` | Via hồi của tụ bulk, ngay dưới pad GND. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3 → J1.SH#3` | Pad GND trái sang chân vỏ xuyên lỗ (làm via), kết thúc ở tâm chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1 → J1.SH#1` | Pad GND phải sang chân vỏ, kết thúc ở tâm chân vỏ. |
| +5V | F.Cu | 0.3 | `[20.95, 9.6] → D1.1` | Cathode vào tuyến VBUS, 0.5 mm. |
| GND | F.Cu | 0.3 | `D1.2 → d:J1.SH#1@0,0.615` | Anode lên thẳng chân vỏ xuyên lỗ theo trục của chân vỏ, nhập vào track GND của pad A1 ngay trong pad: đường xả ngắn nhất về vỏ connector. |
| +3V3 | F.Cu | 0.8 | `C3.1 → U1.2#1 → U1.2#2` | Tụ ra -> chân VOUT -> tab; đoạn dưới thân cũng là đồng tản nhiệt. |
| GND | F.Cu | 0.6 | `U1.1 → s:C3.2` | Chân GND về pad GND của tụ ra. |
| GND | F.Cu | 0.6 | `C2.2 → x=27.15 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.5 | `[20.95, 10.25] → se 0.35 → x=23.7 → ne 0.4 → y=6.5 → ne 0.4 → C2.1 → U1.3` | +5V từ pad VBUS phải vòng dưới TVS, lên phía E chân vỏ connector, qua pad tụ vào rồi tới chân VIN. |
| GND | F.Cu | 0.5 | `C3.2 → n 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.5 | `C4.1 → C5.1 → U2.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[33.39, 16.1] → [30.625, 16.1] → [30.225, 16.5] → R3.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U2.3 → d:C6.1 → R3.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. |
| GND | F.Cu | 0.3 | `C6.2 → [29.3, 19.4] → via` | Via GND của tụ EN. |
| GND | F.Cu | 0.4 | `C4.2 → s:C5.2 → s:U2.1` | Pad GND của hai tụ về thẳng chân 1 (GND) của module. |
| GND | F.Cu | 0.5 | `C4.2 → [35.29, 16.3] → via` | Via hồi của tụ 10u/100n. |
| +3V3 | F.Cu | 0.6 | `U1.2#2 → [34.55, 14.94] → [33.39, 16.1] → C4.1` | +3V3 từ tab của LDO xuống dọc cạnh E tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3. |
| RS485_A | F.Cu | 0.3 | `U3.6 → x=9.69 → R4.1 → [9.325, 15.8] → R5.2 → D2.1 → J2.1` | A: chân 6 -> pad 120R -> pad bias -> (pad TVS) -> connector, một lớp, không via. Chân IC cách nhau 1.27 mm, chân connector 2.0 mm: chỗ lệch 0.365 mm dồn vào MỘT đoạn chéo 45° đi xuyên tâm pad của điện trở 120R, không chia thành hai bậc nhỏ. |
| RS485_B | F.Cu | 0.3 | `U3.7 → x=9.69 → R4.2 → [9.325, 17.8] → R6.1 → D3.1 → J2.2` | B: ảnh gương của A nên hai net dài bằng nhau. |
| GND | F.Cu | 0.3 | `D2.2 → n 0.9 → via` | Anode TVS của A xuống mặt GND. |
| GND | F.Cu | 0.3 | `D3.2 → s 0.68` | Anode TVS của B xuống thẳng track GND của connector. |
| +3V3 | F.Cu | 0.4 | `[13.4, 13.7] → y=19.900000000000002 → sw 0.4 → C7.1 → s:U3.8` | VCC nằm ở góc dưới phía bus: nhánh nguồn chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, vát 45° rồi vào pad tụ 100n từ phía E, gặp pad tụ TRƯỚC rồi mới lên chân VCC (1.6 mm). Vào ngang, ra dọc: không tạo góc nhọn tại pad tụ. |
| GND | F.Cu | 0.4 | `C7.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `U3.5 → x=10.1 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `R6.2 → s:J2.3` | R bias về chân GND của connector bus. |
| +3V3 | F.Cu | 0.5 | `[34.55, 13.7] → x=8.35 → d:R5.1` | Thanh +3V3 tách từ làn dọc cạnh E, chạy về W phía bắc các đường RS-485: qua điểm rẽ vào VCC (dưới thân SOIC) rồi tới R bias. |
| RS485_TX | F.Cu | 0.25 | `U2.10 → [23.23, 15.295] → [22.83, 14.895] → U3.4` | IO17 lên bắc rồi sang W vào chân DI: đường trên cùng. |
| RS485_RX | F.Cu | 0.25 | `U2.11 → [21.96, 19.105] → [21.56, 18.705] → U3.1` | IO18 lên rồi sang W vào chân RO. |
| RS485_DE | F.Cu | 0.25 | `U2.12 → [20.69, 20.32] → [20.29, 19.92] → x=15.2 → nw 0.3 → y=16.465 → ne 0.3 → U3.3` | IO8 là chân trong cùng nên DE là đường dưới cùng: đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad (như T38). |
| RS485_DE | F.Cu | 0.25 | `U3.2 → x=14.9` | RE# nối chữ T vào đoạn dọc của DE. |
| SD_CS | F.Cu | 0.2 | `U2.18 → [13.6, 26.825] → [13.2, 27.225] → [13.2, 32.5] → [12.8, 32.9] → [10.075, 32.9] → [9.675, 32.5] → J3.2` | Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. |
| SD_CMD | F.Cu | 0.2 | `U2.19 → [14.05, 28.095] → [13.65, 28.495] → [13.65, 32.95] → [13.25, 33.35] → [8.975, 33.35] → [8.575, 32.95] → J3.3` | Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. |
| SD_CLK | F.Cu | 0.2 | `U2.20 → [14.5, 29.365] → [14.1, 29.765] → [14.1, 33.4] → [13.7, 33.8] → [6.775, 33.8] → [6.375, 33.4] → J3.5` | Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. |
| SD_D0 | F.Cu | 0.2 | `U2.21 → [14.95, 30.635] → [14.55, 31.035] → [14.55, 33.85] → [14.15, 34.25] → [4.575, 34.25] → [4.175, 33.85] → J3.7` | Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. |
| SD_CD | F.Cu | 0.2 | `U2.17 → [1.8, 25.555] → [1.4, 25.955] → [1.4, 29.525] → [2.125, 30.25] → J3.9` | CD là chân ngoài cùng ở cả hai đầu: đi thẳng sang W phía trên hàng pull-up rồi xuống pad. |
| +3V3 | F.Cu | 0.4 | `C7.1 → [12.275, 22.6] → [11.875, 23.0] → [3.7, 23.0] → [3.3, 23.4] → [3.3, 24.7] → via → s:4.05,26.6 → via` | +3V3 của thẻ lấy từ pad tụ VCC của SP3485 (đã ở phía nam cặp A/B), đi xuống rồi chui dưới đường CD bằng 2.2 mm B.Cu, lên lại bằng một via nằm trên thanh +3V3, cách pad pull-up 0.18 mm (không đè lên pad): vùng pull-up bị CD và bó SPI vây kín trên F.Cu. |
| +3V3 | F.Cu | 0.4 | `R9.1 → R8.1 → [4.05, 26.6] → [4.45, 26.2] → [7.075, 26.2] → [7.475, 26.6] → C8.1` | Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> lên điểm via -> vòng phía trên pad GND của tụ 10u rồi xuống pad 1 của nó. |
| +3V3 | F.Cu | 0.4 | `C8.1 → C9.1 → J3.4` | Tụ 10u -> tụ 100n -> pad VDD, một đường thẳng. |
| +3V3 | F.Cu | 0.4 | `C8.1 → s:R7.1 → R11.1 → R10.1` | Thanh +3V3 của ba pull-up phía E, xuất phát từ tâm pad tụ 10u. |
| SD_CMD | F.Cu | 0.2 | `R7.2 → d:J3.3` | Pull-up xuống pad CMD. |
| SD_CS | F.Cu | 0.2 | `R11.2 → d:J3.2` | Pull-up xuống pad DAT3. |
| SD_D2 | F.Cu | 0.2 | `R10.2 → d:J3.1` | Pull-up xuống pad DAT2. |
| SD_D0 | F.Cu | 0.2 | `R8.2 → d:J3.7` | Pull-up xuống pad DAT0: lệch 0.125 mm ngay trong pad điện trở, rồi thẳng theo trục pad thẻ. |
| SD_D1 | F.Cu | 0.2 | `R9.2 → d:J3.8` | Pull-up xuống pad DAT1. |
| GND | F.Cu | 0.3 | `J3.6 → s:C9.2` | Pad VSS lên pad GND của tụ 100n. |
| GND | F.Cu | 0.4 | `C8.2 → s:C9.2` | Pad GND của hai tụ nối nhau. |
| GND | F.Cu | 0.4 | `C8.2 → d:4.9,28.4 → via` | Via hồi của hai tụ và pad VSS. |
| GND | F.Cu | 0.4 | `J3.SH#3 → s 1.15 → via` | Pad vỏ phía E bị bó SPI vây kín trên F.Cu: via riêng. |
| IO0 | F.Cu | 0.25 | `U2.27 → SW1.1#1 → SW1.1#2` | Thẳng xuống pad nút, rồi nối sang pad cùng số dưới thân nút. |
| GND | F.Cu | 0.4 | `SW1.2#1 → e 1.3 → via` | Via GND của nút BOOT. |
| LED_STAT | F.Cu | 0.25 | `U2.31 → R12.1` | Thẳng xuống, 1.85 mm. |
| LED_STAT_A | F.Cu | 0.25 | `R12.2 → D4.2` | Thẳng. |
| GND | F.Cu | 0.3 | `D4.1 → e 1.0 → via` | Cathode LED xuống mặt GND. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |
| 0.8 mm | 2.03 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.33, CC1 ×1.05, CC2 ×1.08, +3V3 ×1.29, EN ×1.02, IO0 ×1.0, RS485_A ×1.02, RS485_B ×1.02, RS485_DE ×1.98, SD_CMD ×1.76, SD_D0 ×1.42, SD_D1 ×1.07, SD_D2 ×1.06, SD_CS ×1.9, SD_CLK ×1.6, SD_CD ×1.33, RS485_TX ×1.39, RS485_RX ×1.29, LED_STAT ×1.0, LED_STAT_A ×1.0.

Cặp vi sai RS485_A/RS485_B: 8.38 mm / 8.38 mm, lệch 0.0 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−4): 0 via trên net tín hiệu, 2 via trên net nguồn.
- **P_SAT_GAP** (−1.31): C8 (decoupling) cách pad đích J3.4 2.32 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **P_SAT_GAP** (−1.07): C4 (decoupling) cách pad đích U2.2 2.17 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−0.93): C4 -> U2.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DECOUPLE_PATH** (−0.93): C8 -> J3.VDD: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−0.57): net RS485_DE: track 13.6 mm so với cây ngắn nhất 6.9 mm (x1.98).
- **R_DETOUR** (−0.5): net SD_CS: track 16.8 mm so với cây ngắn nhất 8.8 mm (x1.90).
- **R_DETOUR** (−0.39): net SD_CMD: track 17.3 mm so với cây ngắn nhất 9.8 mm (x1.76).
- **R_DETOUR** (−0.25): net SD_CLK: track 17.1 mm so với cây ngắn nhất 10.7 mm (x1.60).
- **R_DETOUR** (−0.1): net SD_D0: track 20.8 mm so với cây ngắn nhất 14.6 mm (x1.42).
- **R_DETOUR** (−0.07): net RS485_TX: track 12.8 mm so với cây ngắn nhất 9.2 mm (x1.39).
- **R_DETOUR** (−0.03): net +5V: track 22.3 mm so với cây ngắn nhất 16.7 mm (x1.33).
- **R_DETOUR** (−0.03): net SD_CD: track 21.0 mm so với cây ngắn nhất 15.7 mm (x1.33).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Hai via nguồn (+3V3) để vào vùng pull-up của thẻ; +3V3 của thẻ đi qua đoạn 0.4 mm dưới thân SP3485.
- Tụ 10u của module và của thẻ cách chân nguồn hơn 2 mm: chỗ sát chân dành cho tụ 100n.

## Chưa kiểm chứng

- Tuyến VBUS 0.4 mm chạy dưới thân hai điện trở CC (0603): qua DRC, chưa kiểm với quy định lắp ráp của nhà sản xuất.
- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Bó SPI và một via GND nằm dưới thân khe thẻ: chỉ tránh vùng cấm có trong footprint KiCad, chưa đối chiếu bản vẽ Hirose DM3AT.
- Dòng tiêu thụ của thẻ SD và module khi phát Wi-Fi qua AMS1117 (tản nhiệt chỉ có tab + track): chưa tính.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
