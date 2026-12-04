# T50 esp32_rs485_sd_logger — thiết kế tham chiếu

> Mini logger: USB-C nguồn, AMS1117, ESP32-S3, RS485, microSD, LED, nút

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 92.7 · bố trí 97.1 · đi dây 89.0 |
| Board | 36.15 x 48.4 mm = 1749.7 mm² (dataset gợi ý 1600 mm²; tổng courtyard 2093.9 mm²) |
| Track / via | 140 đoạn, 298.5 mm / 56 via ({'power': 2, 'gnd': 54}) |
| Giao cắt ratsnest / HPWL | 20 / 305.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 16 |
| Nối đất (`refkit/ground.py`) | 33 pad GND dán, 33 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 54 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.931 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.2 mm: khe nhỏ nhất 0.25 mm; track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.3 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm; track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 8/8 tụ, 1/1 TVS đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 20/20 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 136.41 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 101.57 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 54 via GND (24 cạnh pad GND, 18 via chắn, 12 via khâu) và 17 chân xuyên lỗ GND (4.06 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 5 pad có 0 via, 26 pad có 1 via, 2 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 313.0 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.57 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 25.7 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 274.2 mm track nguồn và cặp vi sai, 47.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 169.5 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 100 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 4 cảnh báo {'warning:silk_edge_clearance': 4} |
| DRC thuộc đúng file này | có (SHA256 `72dcd0a2599b4613…`, chạy 2026-12-04T03:20:11Z; kèm luật riêng `board.kicad_dru` SHA256 `3f2b24d1991bd15e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1750 mm2 (gợi ý 1600). Module xoay -90°, anten nhô ra cạnh E. Trên: USB-C và LDO; dải giữa phía W: RS-485; dưới: khe thẻ (W) và nút BOOT cùng trên cạnh S. Lần soát thứ tám: khối thẻ và nút BOOT lùi xuống 0.5 mm (board 47.9 -> 48.4) để đường CD cách thanh +3V3 của thẻ 0.5 mm và thanh đó cách pad GND của tụ 10u 0.5 mm; bốn đường của bó SPI cách nhau 0.5 mm, lấp vừa hành lang 3.3 mm giữa pad vỏ của khe thẻ và cột chân W của module (trước: bốn đường chụm lại, cách nhau 0.25 mm).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 18.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 17.05, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.3 mm về E so với pad B5, đối xứng với điện trở CC1. |
| R1 | R_0603 5.1k | 19.45, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2; cách nhánh VBUS đi xuống 0.83 mm. |
| C1 | C_0805 10u | 24.1, 10.7 | -90° | Tụ bulk ở cuối nhánh VBUS, ngay sau TVS: pad 1 cùng tung độ cathode TVS, pad GND quay xuống. |
| D1 | TVS_0402 TVS 5V | 22.3, 10.235 | -90° | TVS: cathode nằm TRÊN nhánh VBUS đi ra, cùng tung độ với pad 1 của tụ bulk; khe 1.27 mm tới pad VBUS phải. Anode quay xuống. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 31.5, 3.8 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C2 | C_0805 10u | 25.6, 7.05 | -90° | Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm. |
| C3 | C_0805 22u | 33.7, 8.4 | 180° | Tụ ra nằm ngang ngay dưới tab: pad 1 (phía E) nằm trên làn đi xuống tải, khe 1.98 mm tới tab (courtyard chạm courtyard SOT-223); pad GND quay về W. |
| U2 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 29.4, 30.0 | -90° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C5 | C_0603 100n | 34.165, 19.4 | 0° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C4 | C_0805 10u | 34.34, 17.6 | 0° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C6 | C_0603 1u | 31.1, 19.4 | -180° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R3 | R_0603 10k | 31.05, 17.6 | 0° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| U3 | SP3485 SP3485EN | 14.85, 16.8 | 180° | Xoay 180°: cột chân 5-8 (GND, A, B, VCC) quay về connector bus, cột 1-4 (RO, RE#, DE, DI) quay về MCU. |
| J2 | JST_PH_3 RS485 | 3.4, 15.8 | -90° | Connector bus phía W; A ở trên, B ở dưới, đối xứng qua trục giữa chân A/B của IC. |
| R4 | R_0603 120 | 9.6, 16.8 | 0° | Điện trở đầu cuối 120R nằm ngang GIỮA hai đường A và B ngay sau chân IC (khe 1.3 mm): pad 1 nối lên đường A, pad 2 nối xuống đường B, mỗi nhánh thẳng 1.0 mm vào đúng trục pad. |
| R5 | R_0603 680 | 7.35, 14.975 | -90° | Bias A lên nguồn: pad 2 nằm trên đường A. |
| R6 | R_0603 680 | 7.35, 18.625 | -90° | Bias B xuống GND: đối xứng với bias A. |
| C7 | C_0603 100n | 11.6, 20.3 | 180° | Tụ 100n ngay dưới chân VCC (chân 8): pad 1 nằm thẳng dưới tâm pad chân 8, khe 0.82 mm (tham chiếu 0.0–1.48); đường nguồn đi ra từ gầm chip vào pad 1 từ phía E. |
| D2 | TVS_0402 SM712-equiv | 6.1, 15.315 | 90° | TVS của A đứng ngay sau connector: cathode trên đường A, khe 1.7 mm; xung gặp TVS trước mọi linh kiện khác. |
| D3 | TVS_0402 SM712-equiv | 6.1, 18.285 | -90° | TVS của B, đối xứng. |
| J3 | MICROSD microSD | 8.0, 39.48 | 0° | Cạnh S, góc SW: hàng pad quay lên; bó SPI từ cột chân W của module đi xuống ngay cạnh đầu E của hàng pad. |
| C9 | C_0603 100n | 6.7, 29.73 | 180° | Tụ 100n ngay trên pad VDD (khe 0.95 mm); pad GND nằm chếch trên pad VSS, hai pad nối nhau qua vùng đổ đồng, mỗi pad có via ngay cạnh. |
| C8 | C_0805 10u | 6.525, 27.78 | 180° | Tụ 10u phía trên tụ 100n: tâm pad 1 nằm đúng trên đường thẳng xuống VDD và cùng tung độ với pad 1 của ba pull-up phía E, nên thanh +3V3 của chúng vào pad này đúng trục. |
| R7 | R_0603 10k | 8.97, 28.605 | -90° | Pull-up CMD: gần cột tụ nhất mà courtyard không chạm tụ 10u; pad 2 lệch pad CMD 0.4 mm. |
| R11 | R_0603 10k | 10.43, 28.605 | -90° | Pull-up DAT3 (CS), cách pull-up CMD 1.46 mm; pad 2 lệch pad DAT3 0.76 mm. |
| R10 | R_0603 10k | 11.89, 28.605 | -90° | Pull-up DAT2; pad 2 lệch pad DAT2 1.12 mm. Hàng pull-up cách hàng pad thẻ 1.33 mm: vừa đủ cho đoạn chéo dài nhất này cộng 0.1 mm thẳng ở mỗi đầu. |
| R8 | R_0603 10k | 3.925, 28.605 | -90° | Pull-up DAT0; pad 2 lệch pad DAT0 0.25 mm. |
| R9 | R_0603 10k | 2.45, 28.605 | -90° | Pull-up DAT1; pad 2 lệch pad DAT1 0.63 mm. |
| SW1 | BTN_6x6 BOOT | 21.3, 45.05 | 0° | Cạnh S, bên phải khe thẻ; pad 1 bên trái nằm thẳng dưới chân IO0. |
| R12 | R_0603 1k | 24.055, 40.6 | 0° | R của LED nằm ngang giữa module và nút BOOT, pad 1 thẳng dưới chân IO38 (khe 0.63 mm). |
| D4 | LED_0603 LED | 27.1, 40.6 | 180° | LED nối tiếp ngay sau R, cathode quay về E. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 1.27 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A4 | 2.28 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U1.3 | 1.02 mm | 2.0 / 4.0 mm | 2.75 mm |
| C3 | ldo_cap | U1.2 | 1.98 mm | 2.0 / 4.0 mm | 4.6 mm |
| C4 | decoupling | U2.2 | 2.17 mm | 1.5 / 3.0 mm | 3.65 mm |
| C5 | decoupling | U2.2 | 0.62 mm | 1.5 / 3.0 mm | 1.85 mm |
| R3 | other | U2.3 | 2.42 mm | 3.0 / 6.0 mm |  |
| C6 | cap_signal | U2.3 | 0.62 mm | 3.0 / 6.0 mm |  |
| C7 | decoupling | U3.8 | 0.82 mm | 1.5 / 3.0 mm | 1.59 mm |
| D2 | esd | J2.1 | 1.5 mm | 2.0 / 4.0 mm |  |
| D3 | esd | J2.2 | 1.5 mm | 2.0 / 4.0 mm |  |
| C8 | decoupling | J3.4 | 2.65 mm | 1.5 / 3.0 mm | 3.97 mm |
| C9 | decoupling | J3.4 | 0.95 mm | 1.5 / 3.0 mm | 2.02 mm |
| R7 | other | J3.3 | 1.32 mm | 3.0 / 6.0 mm |  |
| R8 | other | J3.7 | 1.32 mm | 3.0 / 6.0 mm |  |
| R9 | other | J3.8 | 1.32 mm | 3.0 / 6.0 mm |  |
| R10 | other | J3.1 | 1.36 mm | 3.0 / 6.0 mm |  |
| R11 | other | J3.2 | 1.32 mm | 3.0 / 6.0 mm |  |
| R12 | other | U2.31 | 0.62 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.61 → x=20.02 → se 0.61 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. |
| +5V | F.Cu | 0.4 | `J1.A4 → y=9.35 → se 0.4 → D1.1 → C1.1` | Pad VBUS phải thẳng xuống, vát 45°, rồi một đường thẳng về E đi XUYÊN qua pad cathode của TVS tới pad tụ bulk: nguồn -> TVS -> tụ, không nhánh rẽ. Trunk của thiết kế rời pad tụ lên phía bắc. |
| GND | via, không track | — | `D1.2 → s 0.9` | Anode TVS xuống mặt GND ngay dưới pad. |
| GND | via, không track | — | `C1.2 → s 1.05` | Via hồi của tụ bulk ngay dưới pad GND. |
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo nằm giữa khe, rồi thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → z:R1.1` | Như CC2, đoạn chéo 0.3 mm về phía W. |
| GND | via, không track | — | `R2.2 → x=18.25` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe giữa hai pad; hai pad nối với via qua vùng đổ đồng, không track. |
| GND | via, không track | — | `C2.2 → x=26.9` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.8 | `U1.2#1 → U1.2#2 → C3.1` | Chân VOUT -> tab (đoạn dưới thân cũng là đồng tản nhiệt) -> thẳng xuống pad tụ ra, vào mép trên đúng trục. Tải lấy nguồn từ pad tụ ra trở xuống: nguồn -> tụ -> tải. |
| GND | via, không track | — | `C3.2 → s 1.225` | Via hồi của tụ ra ngay phía dưới pad GND. |
| GND | via, không track | — | `U1.1 → w 1.5` | Chân GND của LDO: via ngay ngoài đầu pad (khe 0.20 mm). |
| +5V | F.Cu | 0.5 | `C1.1 → [24.1, 6.55] → [24.55, 6.1] → C2.1 → U1.3` | +5V rời pad tụ bulk lên khối LDO (nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN), đi phía E chân vỏ connector, vát 45° rồi thẳng vào pad tụ vào theo trục pad, tiếp tới chân VIN. Trunk đứng giữa chân vỏ connector (0.53 mm) và pad GND của tụ vào (0.525 mm); trước đợt hai của lần soát thứ tám nó cách chân vỏ 0.28 mm suốt 1.7 mm. |
| +3V3 | F.Cu | 0.5 | `C4.1 → C5.1 → U2.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[33.39, 16.1] → [30.625, 16.1] → [30.225, 16.5] → R3.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U2.3 → z:C6.1 → R3.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. Thẳng ra khỏi pad module, một đoạn chéo 0.245 mm giữa khe 0.63 mm, thẳng vào pad tụ theo trục pad. |
| GND | via, không track | — | `C6.2 → [29.3, 19.4]` | Via GND của tụ EN. |
| GND | via, không track | — | `C5.2 → [34.4, 18.5]` | Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào. |
| GND | via, không track | — | `U2.1 → [34.66, 22.55]` | Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| GND | via, không track | — | `U2.40 → [34.66, 37.45]` | Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| +3V3 | F.Cu | 0.6 | `C3.1 → [34.65, 14.84] → [33.39, 16.1] → C4.1` | +3V3 rời pad tụ ra của LDO (tab -> pad tụ ra -> tải) xuống dọc cạnh E tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3. |
| RS485_A | F.Cu | 0.3 | `U3.6 → x=11.2 → nw 0.365 → R5.2 → D2.1 → J2.1` | A: chân 6 -> 0.2 mm thẳng -> một đoạn chéo 0.365 mm -> thẳng xuyên qua pad bias -> (pad TVS) -> connector, một lớp, không via. Mọi pad trên đường đều được cắt vuông góc, đúng trục. |
| RS485_B | F.Cu | 0.3 | `U3.7 → x=11.2 → sw 0.365 → R6.1 → D3.1 → J2.2` | B: ảnh gương của A nên hai net dài bằng nhau. |
| RS485_A | F.Cu | 0.3 | `[8.775, 15.8] → R4.1` | Nhánh 1.0 mm từ đường A xuống pad 1 của 120R, vào pad từ phía trên theo trục pad. |
| RS485_B | F.Cu | 0.3 | `[10.425, 17.8] → R4.2` | Nhánh 1.0 mm từ đường B lên pad 2 của 120R, vào pad từ phía dưới theo trục pad. |
| GND | via, không track | — | `D2.2 → n 0.9` | Anode TVS của A xuống mặt GND. |
| GND | via, không track | — | `D3.2 → s 0.9` | Anode TVS của B xuống mặt GND, đối xứng với TVS của A; via này cũng là via của pad GND của R bias B (khe 0.48 mm). |
| +3V3 | F.Cu | 0.4 | `[14.15, 13.8] → y=19.900000000000002 → sw 0.4 → C7.1 → U3.8` | VCC nằm ở góc dưới phía bus: nhánh nguồn chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, vát 45° rồi vào pad tụ 100n từ phía E theo trục pad, gặp pad tụ TRƯỚC rồi mới lên thẳng tâm pad chân VCC (1.6 mm). Vào ngang, ra dọc: không tạo góc nhọn tại pad tụ. |
| GND | via, không track | — | `C7.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U3.5 → x=10.85` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.5 | `[34.65, 13.8] → x=8.524999999999999 → sw 0.35 → R5.1` | Thanh +3V3 tách từ làn dọc cạnh E, chạy về W phía bắc các đường RS-485: qua điểm rẽ vào VCC (dưới thân SOIC), chéo 0.35 mm rồi 0.35 mm thẳng vào pad 1 của R bias từ phía E theo trục pad. Thấp hơn bản trước 0.1 mm: cách via GND của tụ bulk 0.55 mm và cách hàng chân trên của SP3485 0.55 mm (trước lần soát thứ tám: 0.45 và 0.65 mm). |
| RS485_TX | F.Cu | 0.25 | `U2.10 → [23.23, 15.295] → [22.83, 14.895] → U3.4` | IO17 lên bắc rồi sang W vào chân DI: đường trên cùng. |
| RS485_RX | F.Cu | 0.25 | `U2.11 → [21.96, 19.105] → [21.56, 18.705] → U3.1` | IO18 lên rồi sang W vào chân RO. |
| RS485_DE | F.Cu | 0.25 | `U2.12 → [20.69, 20.25] → [20.29, 19.85] → x=15.95 → nw 0.3 → y=16.465 → ne 0.3 → U3.3` | IO8 là chân trong cùng nên DE là đường dưới cùng: đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad (như T38). |
| RS485_DE | F.Cu | 0.25 | `U3.2 → x=15.65` | RE# nối chữ T vào đoạn dọc của DE. |
| SD_CS | F.Cu | 0.2 | `U2.18 → [13.83, 26.825] → [13.43, 27.225] → [13.43, 33.405] → [13.03, 33.805] → [10.075, 33.805] → [9.675, 33.405] → J3.2` | Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. Bốn track cách nhau 0.5 mm suốt đường đi (trước lần soát thứ tám: 0.25 mm suốt 16 mm, trong khi phía ngoài bó còn trống); làn trong cùng cách pad vỏ của khe thẻ 0.5 mm, mức ngang trên cùng cách via GND của pad vỏ 0.5 mm. Làn ngoài cùng cách cột chân W của module 0.5 mm. |
| SD_CMD | F.Cu | 0.2 | `U2.19 → [14.535, 28.095] → [14.135, 28.495] → [14.135, 34.11] → [13.735, 34.51] → [8.975, 34.51] → [8.575, 34.11] → J3.3` | Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. Bốn track cách nhau 0.5 mm suốt đường đi (trước lần soát thứ tám: 0.25 mm suốt 16 mm, trong khi phía ngoài bó còn trống); làn trong cùng cách pad vỏ của khe thẻ 0.5 mm, mức ngang trên cùng cách via GND của pad vỏ 0.5 mm. Làn ngoài cùng cách cột chân W của module 0.5 mm. |
| SD_CLK | F.Cu | 0.2 | `U2.20 → [15.24, 29.365] → [14.84, 29.765] → [14.84, 34.815] → [14.44, 35.215] → [6.775, 35.215] → [6.375, 34.815] → J3.5` | Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. Bốn track cách nhau 0.5 mm suốt đường đi (trước lần soát thứ tám: 0.25 mm suốt 16 mm, trong khi phía ngoài bó còn trống); làn trong cùng cách pad vỏ của khe thẻ 0.5 mm, mức ngang trên cùng cách via GND của pad vỏ 0.5 mm. Làn ngoài cùng cách cột chân W của module 0.5 mm. |
| SD_D0 | F.Cu | 0.2 | `U2.21 → [15.945, 30.635] → [15.545, 31.035] → [15.545, 35.52] → [15.145, 35.92] → [4.575, 35.92] → [4.175, 35.52] → J3.7` | Như T44: thứ tự chân trên module ngược thứ tự pad của thẻ, cả bó đi vòng qua đầu E của hàng pad và vào pad từ phía nam, dưới thân khe thẻ. Không via. Bốn track cách nhau 0.5 mm suốt đường đi (trước lần soát thứ tám: 0.25 mm suốt 16 mm, trong khi phía ngoài bó còn trống); làn trong cùng cách pad vỏ của khe thẻ 0.5 mm, mức ngang trên cùng cách via GND của pad vỏ 0.5 mm. Làn ngoài cùng cách cột chân W của module 0.5 mm. |
| SD_CD | F.Cu | 0.2 | `U2.17 → [1.75, 25.555] → [1.35, 25.955] → [1.35, 30.23] → [2.125, 31.005] → J3.9` | CD là chân ngoài cùng ở cả hai đầu: đi thẳng sang W phía trên hàng pull-up rồi xuống pad. Cách thanh +3V3 của thẻ 0.5 mm, làn dọc cách pad pull-up DAT1 0.525 mm (trước lần soát thứ tám: 0.245 và 0.475 mm). |
| +3V3 | F.Cu | 0.4 | `C7.1 → [12.375, 22.6] → [11.975, 23.0] → [3.7, 23.0] → [3.3, 23.4] → [3.3, 24.605] → via → s:3.925,26.655 → via` | +3V3 của thẻ lấy từ pad tụ VCC của SP3485 (đã ở phía nam cặp A/B): rời pad tụ xuống dưới theo trục pad, rồi chui dưới đường CD bằng 2.3 mm B.Cu, lên lại bằng một via nằm trên thanh +3V3, cách pad pull-up 0.43 mm (không đè lên pad): vùng pull-up bị CD và bó SPI vây kín trên F.Cu. Via đầu cách đường CD 0.55 mm. |
| +3V3 | F.Cu | 0.4 | `R9.1 → R8.1 → [3.925, 26.655] → ne 0.3 → x=7.075 → se 0.4 → C8.1` | Thanh +3V3: pull-up DAT1 -> pull-up DAT0 -> thẳng lên điểm via -> vát 45°, vòng phía trên pad GND của tụ 10u (khe 0.5 mm; trước lần soát thứ tám 0.25 mm), vát 45° rồi 0.3 mm thẳng xuống pad 1 của tụ từ phía trên theo trục pad. |
| +3V3 | F.Cu | 0.4 | `C8.1 → C9.1 → J3.4` | Tụ 10u -> tụ 100n -> pad VDD, một đường thẳng. |
| +3V3 | F.Cu | 0.4 | `R10.1 → R11.1 → R7.1 → C8.1` | Thanh +3V3 của ba pull-up phía E: một đường thẳng qua tâm pad 1 của ba điện trở, vào pad 1 của tụ 10u từ phía E theo trục pad và kết thúc ở tâm pad, trên đường VDD đi dọc. |
| SD_CMD | F.Cu | 0.2 | `R7.2 → z:J3.3` | Pull-up xuống pad CMD: thẳng ra khỏi pad, một đoạn chéo 0.4 mm giữa khe, thẳng vào pad thẻ theo trục pad. |
| SD_CS | F.Cu | 0.2 | `R11.2 → z:J3.2` | Pull-up xuống pad DAT3: đoạn chéo 0.76 mm, song song với hai đoạn chéo bên cạnh. |
| SD_D2 | F.Cu | 0.2 | `R10.2 → z:J3.1` | Pull-up xuống pad DAT2: đoạn chéo 1.12 mm, 0.1 mm thẳng ở mỗi đầu. |
| SD_D0 | F.Cu | 0.2 | `R8.2 → z:J3.7` | Pull-up xuống pad DAT0: thẳng ra khỏi pad, một đoạn chéo 0.25 mm giữa khe, thẳng vào pad thẻ theo trục pad. |
| SD_D1 | F.Cu | 0.2 | `R9.2 → z:J3.8` | Pull-up xuống pad DAT1: đoạn chéo 0.63 mm. |
| GND | via, không track | — | `C9.2 → x=4.95` | Via hồi của hai tụ, ngay cạnh pad GND của tụ 100n (khe 0.23 mm) và chếch dưới pad GND của tụ 10u (khe 0.93 mm). |
| GND | via, không track | — | `J3.6 → [5.225, 30.605]` | Pad VSS của thẻ: via riêng ngay trên pad (khe 0.25 mm), lệch 0.05 mm về W để cách pad GND của tụ 100n 0.17 mm; như T44. |
| GND | via, không track | — | `J3.SH#1 → e 1.2` | Pad vỏ phía W của khe thẻ: via riêng ngay cạnh pad về phía trong khe thẻ (khe 0.4 mm), không track. |
| GND | via, không track | — | `J3.10 → n 1.1` | Pad 10 (tiếp điểm công tắc phát hiện thẻ, nối GND): via ngay phía trên pad (khe 0.4 mm). Phía E của pad, cách mép pad 0.2 mm, là một dải cấm đồng rộng 0.7 mm của footprint, nên via nằm dọc theo cạnh khe thẻ, giữa hai vùng cấm. |
| GND | via, không track | — | `J3.SH#2 → e 1.2` | Pad vỏ dài phía W: via ngay cạnh pad (khe 0.4 mm). |
| GND | via, không track | — | `J3.SH#3 → s 1.15` | Pad vỏ phía E bị bó SPI vây kín trên F.Cu: via riêng. |
| GND | via, không track | — | `J3.SH#4 → n 1.5` | Pad vỏ ở góc SE: via ngay phía trên pad (khe 0.25 mm). Phía W của pad là vùng cấm đồng của footprint. |
| IO0 | F.Cu | 0.25 | `U2.27 → SW1.1#1 → SW1.1#2` | Thẳng xuống pad nút, rồi nối sang pad cùng số dưới thân nút. |
| GND | via, không track | — | `SW1.2#1 → e 1.3` | Via GND của nút BOOT. |
| GND | via, không track | — | `SW1.2#2 → w 1.3` | Pad GND thứ hai của nút: via riêng, đối xứng, dưới thân nút. |
| LED_STAT | F.Cu | 0.25 | `U2.31 → R12.1` | Thẳng xuống, 1.85 mm. |
| LED_STAT_A | F.Cu | 0.25 | `R12.2 → D4.2` | Thẳng. |
| GND | via, không track | — | `D4.1 → e 1.0` | Cathode LED xuống mặt GND. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |
| 0.8 mm | 2.03 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.26, CC1 ×1.05, CC2 ×1.05, +3V3 ×1.31, EN ×1.02, IO0 ×1.0, RS485_A ×1.08, RS485_B ×1.1, RS485_DE ×2.03, SD_CMD ×1.85, SD_D0 ×1.58, SD_D1 ×1.07, SD_D2 ×1.08, SD_CS ×1.93, SD_CLK ×1.77, SD_CD ×1.36, RS485_TX ×1.39, RS485_RX ×1.31, LED_STAT ×1.0, LED_STAT_A ×1.0.

Cặp vi sai RS485_A/RS485_B: 10.13 mm / 10.13 mm, lệch 0.0 mm (1 mm ≈ 6 ps trên FR-4; SP3485 chạy tối đa 10 Mbit/s, bit 100 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net không có đoạn nào đi cặp với khe ≤ 0.3 mm (phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). KiCad không coi hai net này là cặp vi sai (tên không có hậu tố +/− hay P/N), nên công cụ Route Differential Pair và các ràng buộc diff_pair_* của KiCad không áp dụng cho chúng.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−4): 0 via trên net tín hiệu, 2 via trên net nguồn.
- **R_DECOUPLE_PATH** (−2.29): C3 -> U1.VOUT: đường đồng 4.60 mm (tốt <= 3.0, tối đa 5.0).
- **P_SAT_GAP** (−1.83): C8 (decoupling) cách pad đích J3.4 2.65 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−1.39): C8 -> J3.VDD: đường đồng 3.97 mm (tốt <= 3.0, tối đa 5.0).
- **P_SAT_GAP** (−1.07): C4 (decoupling) cách pad đích U2.2 2.17 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−0.93): C4 -> U2.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−0.61): net RS485_DE: track 12.9 mm so với cây ngắn nhất 6.4 mm (x2.03).
- **R_DETOUR** (−0.53): net SD_CS: track 18.2 mm so với cây ngắn nhất 9.4 mm (x1.93).
- **R_DETOUR** (−0.46): net SD_CMD: track 19.3 mm so với cây ngắn nhất 10.4 mm (x1.85).
- **R_DETOUR** (−0.39): net SD_CLK: track 19.1 mm so với cây ngắn nhất 10.8 mm (x1.77).
- **R_DETOUR** (−0.23): net SD_D0: track 23.9 mm so với cây ngắn nhất 15.1 mm (x1.58).
- **R_DETOUR** (−0.07): net RS485_TX: track 12.0 mm so với cây ngắn nhất 8.7 mm (x1.39).
- **R_DETOUR** (−0.05): net SD_CD: track 21.8 mm so với cây ngắn nhất 16.0 mm (x1.36).
- **R_DETOUR** (−0.0): net +3V3: track 96.9 mm so với cây ngắn nhất 74.2 mm (x1.31).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- RS485_A/RS485_B không đi sát nhau như một cặp: hai đường song song, khe 1.7 mm, hai bên điện trở đầu cuối 120R nằm ngang giữa chúng (connector bước 2.0 mm, chân IC bước 1.27 mm); chúng là ảnh gương của nhau nên lệch chiều dài 0.00 mm. KiCad không coi hai net này là cặp vi sai vì tên không có hậu tố P/N hay +/-.
- Hai via nguồn (+3V3) để vào vùng pull-up của thẻ; +3V3 của thẻ đi qua đoạn 0.4 mm dưới thân SP3485.
- R_DECOUPLE_PATH của tụ ra LDO: 4.6 mm đo tâm pad tụ -> tâm tab, trong khi mép tab cách mép pad tụ 1.98 mm: tab SOT-223 dài 3.8 mm và courtyard của nó không cho tụ đứng gần hơn về phía S; phía E là mép board. Bản trước tụ đứng ở phía chân 2 (2.75 mm) nhưng tải lấy nguồn từ tab, không qua tụ.
- Tụ 10u của module và của thẻ cách chân nguồn hơn 2 mm: chỗ sát chân dành cho tụ 100n.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân và đoạn sang tụ ra; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Bó SPI và năm via GND (cạnh các pad vỏ và pad 10) nằm dưới thân khe thẻ: chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT.
- Dòng tiêu thụ của thẻ SD và module khi phát Wi-Fi qua AMS1117 (tản nhiệt chỉ có tab + track): chưa tính.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
