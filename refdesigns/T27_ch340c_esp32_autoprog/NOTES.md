# T27 ch340c_esp32_autoprog — thiết kế tham chiếu

> CH340C + 2 NPN DTR/RTS tự nạp ESP32-S3

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 88.1 · bố trí 98.4 · đi dây 79.8 |
| Board | 23.65 x 46.3 mm = 1095.0 mm² (dataset gợi ý 900 mm²; tổng courtyard 1727.6 mm²) |
| Track / via | 101 đoạn, 288.3 mm / 18 via ({'gnd': 12, 'signal': 4, 'power': 2}) |
| Giao cắt ratsnest / HPWL | 15 / 291.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 7 |
| Nối đất (`refkit/ground.py`) | 20 pad GND dán, 20 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 12 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.735 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.301 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm; track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 7/7 tụ, 1/1 TVS đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 13/13 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Track vào pad | 64 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 4 cảnh báo {'warning:silk_edge_clearance': 4} |
| DRC thuộc đúng file này | có (SHA256 `934cdf67fad09c6c…`, chạy 2026-12-03T10:35:59Z; kèm luật riêng `board.kicad_dru` SHA256 `3f2b24d1991bd15e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1095 mm2 (gợi ý 900). USB-C và CH340C ở nửa trên; module xoay -90° ở nửa dưới, anten nhô ra cạnh E; LDO ở góc NE; hai transistor tự nạp nằm giữa chip và chân EN. Chip và nửa dưới lùi xuống 1.3 mm so với bản trước để tụ bulk đứng được trên đường +5V, giữa TVS và tụ vào của LDO, mà tụ VCC vẫn nằm ngay trên chân 16.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 7.3, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 5.55, 10.45 | -90° | CC2: thẳng dưới pad B5, khe 0.8 mm. |
| R1 | R_0603 5.1k | 8.25, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho cột nguồn dưới pad VBUS phải); khe 0.8 mm. |
| U1 | CH340C CH340C | 7.55, 19.0 | 0° | CH340C ngay dưới connector: cặp D+/D- đi thẳng xuống, chui dưới thân SOIC và rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 3.1, 19.14 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| D1 | TVS_0402 TVS 5V | 9.75, 10.175 | -90° | TVS đứng ngay dưới pad VBUS phải: cathode đúng trục pad VBUS (khe 0.97 mm), nằm TRÊN đường +5V; anode quay xuống. |
| C1 | C_0805 10u | 11.22, 10.64 | -90° | Tụ bulk treo dưới đường +5V, ngay sau TVS: pad 1 nằm trên đường (khe 0.43 mm tới pad cathode), pad GND quay xuống. Courtyard chạm courtyard connector và courtyard TVS. |
| U2 | AMS1117-3.3 AMS1117-3.3 | 19.1, 7.115 | 0° | AMS1117 ở góc NE: ba chân quay về connector, tab (VOUT) quay ra cạnh E, ngay trên làn +3V3 đi xuống module. |
| C4 | C_0805 10u | 13.65, 8.465 | 90° | Tụ vào treo phía trên đường +5V: tâm pad 1 nằm trên đường, cùng tung độ chân VIN, khe 0.58 mm tới chân VIN. |
| C5 | C_0805 22u | 21.3, 11.75 | 180° | Tụ ra 22u ngay dưới tab: pad 1 nằm trên làn +3V3 đi xuống (khe 2.01 mm tới tab). |
| U3 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 16.9, 34.5 | -90° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C7 | C_0603 100n | 21.665, 23.9 | 0° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C6 | C_0805 10u | 21.84, 22.1 | 0° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C8 | C_0603 1u | 18.6, 23.9 | -180° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R3 | R_0603 10k | 18.55, 22.1 | 0° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| C3 | C_0603 100n | 10.6, 13.07 | 180° | Tụ 100n của VCC ngay trên chân 16: pad 1 phía E, khe 0.73 mm; nằm giữa tụ bulk (phía trên) và chip. |
| R4 | R_0603 10k | 13.08, 16.78 | 0° | R base của Q1 nằm ngang, hẳn phía trên đường RTS (khe 0.22 mm): pad 2 thẳng dưới chân B của Q1, pad 1 quay về chip. |
| R5 | R_0603 10k | 15.805, 18.425 | -90° | R base của Q2 đứng ở cuối đường RTS: pad 1 nằm trên đường, pad 2 thẳng trên chân B của Q2. |
| Q1 | MMBT3904 MMBT3904 | 14.855, 14.1 | 90° | Q1 phía trên: B và E quay xuống hai cột, C quay lên (EN). |
| Q2 | MMBT3904 MMBT3904 | 14.855, 21.9 | -90° | Q2 phía dưới: E và B quay lên đúng hai cột đó, C quay xuống (IO0). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 0.98 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A4 | 0.89 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.52 mm | 1.5 / 3.0 mm | 1.98 mm |
| C3 | decoupling | U1.16 | 0.71 mm | 1.5 / 3.0 mm | 2.75 mm |
| C4 | ldo_cap | U2.3 | 0.58 mm | 2.0 / 4.0 mm | 2.3 mm |
| C5 | ldo_cap | U2.2 | 2.01 mm | 2.0 / 4.0 mm | 4.63 mm |
| C6 | decoupling | U3.2 | 2.17 mm | 1.5 / 3.0 mm | 3.65 mm |
| C7 | decoupling | U3.2 | 0.62 mm | 1.5 / 3.0 mm | 1.85 mm |
| R3 | other | U3.3 | 2.42 mm | 3.0 / 6.0 mm |  |
| C8 | cap_signal | U3.3 | 0.62 mm | 3.0 / 6.0 mm |  |
| R4 | gate | Q1.1 | 0.53 mm | 1.5 / 3.0 mm |  |
| R5 | gate | Q2.1 | 0.57 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.61 → x=8.82 → se 0.61 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=7.35 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `[7.05, 8.8] → x=7.85 → ne 0.2 → J1.B7` | Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.B6 và J1.A7; đường tâm: y=19.335; rồi USB_DP: sw 0.3 → U1.5 | USB_DN: y=20.605 → sw 0.3 → U1.6` | Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. Hàng chân nằm dọc ngay bên cạnh cặp nên D+ (track phía W) rẽ vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6. |
| +3V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | via, không track | — | `U1.1 → x=3.5` | Chân GND của CH340C. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| CC2 | F.Cu | 0.25 | `J1.B5 → R2.1` | Thẳng. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → sw 0.3 → R1.1` | Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm), 0.18 mm thẳng vào pad theo trục pad. |
| GND | via, không track | — | `R2.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R1.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.4 | `J1.A4 → D1.1 → C1.1 → z:C4.1 → U2.3` | Pad VBUS phải thẳng xuống vào pad cathode của TVS (mép trên, đúng trục), rời pad về E, đi XUYÊN qua pad 1 của tụ bulk, một đoạn chéo 0.275 mm giữa khe 0.98 mm, xuyên qua pad tụ vào của LDO rồi vào chân VIN: nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN, không nhánh rẽ. |
| +3V3 | F.Cu | 0.8 | `U2.2#1 → U2.2#2` | Chân VOUT nối tab dưới thân SOT-223. |
| GND | via, không track | — | `D1.2 → s 0.9` | Via chung của anode TVS (khe 0.31 mm) và pad GND của tụ bulk (khe 0.45 mm), ngay dưới anode: dòng xung và dòng hồi của tụ xuống mặt GND tại cùng một chỗ. |
| GND | via, không track | — | `U2.1 → w 1.6` | Chân GND của LDO. |
| GND | via, không track | — | `C4.2 → n 1.0` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C5.2 → n 1.225` | Via hồi của tụ ra ở phía trên pad GND: phía dưới pad là nhánh +3V3 sang CH340C. |
| +3V3 | F.Cu | 0.5 | `C6.1 → C7.1 → U3.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[20.89, 20.6] → [18.125, 20.6] → [17.725, 21.0] → R3.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U3.3 → z:C8.1 → R3.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. Thẳng ra khỏi pad module, một đoạn chéo 0.245 mm giữa khe 0.63 mm, thẳng vào pad tụ theo trục pad. |
| GND | via, không track | — | `C8.2 → [16.8, 23.9]` | Via GND của tụ EN. |
| GND | via, không track | — | `C7.2 → [21.9, 23.0]` | Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào. |
| GND | via, không track | — | `U3.1 → [22.16, 27.05]` | Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| GND | via, không track | — | `U3.40 → [22.16, 41.95]` | Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| +3V3 | F.Cu | 0.6 | `U2.2#2 → C5.1 → [22.25, 19.24] → [20.89, 20.6] → C6.1` | +3V3 từ tab thẳng xuống dọc cạnh E: XUYÊN qua pad tụ ra của LDO rồi tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3 của module. Mọi tải +3V3 lấy nguồn sau pad tụ ra. |
| +3V3 | F.Cu | 0.4 | `[22.25, 12.9] → x=18.4 → nw 1.3 → x=13.0 → sw 0.4 → y=12.67 → sw 0.4 → C3.1 → y=14.405 → sw 0.15 → U1.16` | Nhánh +3V3 sang CH340C tách khỏi làn dọc cạnh E bằng chữ T vuông góc 0.43 mm BÊN DƯỚI pad tụ ra (bản trước tách ở phía trên pad tụ: dòng tới chip không qua tụ ra), đi dưới pad GND của tụ ra, chéo 1.3 mm lên hành lang giữa LDO và transistor Q1, chạy về W, rẽ xuống phía E tụ bulk rồi vào pad tụ 100n từ phía E theo trục pad; rời pad tụ thẳng xuống, vát 45° rồi vào chân VCC từ đầu ngoài của pad theo trục pad. |
| +3V3 | F.Cu | 0.4 | `U1.16 → x=8.45 → via → d:2.2,18.365 → via → C2.1` | V3 (cột W) phải nối VCC (cột E) khi chip chạy 3.3 V. Phía bắc bị cặp USB chắn, phía đông bị DTR/RTS chắn: nhảy 8.8 mm qua B.Cu dưới thân chip; via thứ hai nằm phía NGOÀI pad tụ V3, nên dòng đi via -> pad tụ V3 -> chân 4 trên một đường thẳng (bản trước via đáp giữa chân và tụ: tụ treo sau một nhánh 0.95 mm). |
| RTS | F.Cu | 0.25 | `U1.14 → [11.2, 17.095] → [11.705, 17.6] → R5.1` | RTS# ra E, hạ 0.5 mm bằng một đoạn 45° rồi chạy thẳng dưới R4 tới pad 1 của R5. |
| RTS | F.Cu | 0.25 | `Q1.2 → R5.1` | Emitter Q1 thẳng xuống pad 1 của R5: 2.6 mm, cùng một cột. |
| DTR | F.Cu | 0.25 | `U1.13 → [12.255, 18.365] → se 1.65 → Q2.2` | DTR# thẳng ra E tới via, chéo 1.65 mm sang cột W rồi thẳng xuống emitter Q2. |
| DTR | F.Cu | 0.25 | `[12.255, 18.365] → via → [12.255, 15.73] → via → R4.1` | Nhánh DTR lên R base của Q1 phải cắt đường RTS: nhảy 2.6 mm qua B.Cu ngay dưới đường RTS, lên lại ở via phía trên pad 1 của R4 rồi 1.05 mm thẳng vào pad (vuông góc cạnh dài, đúng tâm). Trước đây đường RTS chui giữa hai pad của R4 để khỏi dùng hai via này. |
| Q1_B | F.Cu | 0.25 | `R4.2 → Q1.1` | 1.7 mm, thẳng. |
| Q2_B | F.Cu | 0.25 | `R5.2 → Q2.1` | 1.7 mm, thẳng. |
| EN | F.Cu | 0.25 | `Q1.3 → [16.4, 13.1625] → [16.8, 13.5625] → [16.8, 22.6] → [17.2, 23.0] → [19.375, 23.0]` | Collector Q1 xuống phía E của hai transistor rồi vào nút EN từ phía W, giữa pad R kéo và pad tụ EN (khe 0.85 mm): không cắt nhánh +3V3 bao quanh R kéo. |
| IO0 | F.Cu | 0.25 | `Q2.3 → [14.855, 24.1] → [14.455, 24.5] → [2.7, 24.5] → [2.3, 24.9] → [2.3, 44.3] → [2.7, 44.7] → [5.25, 44.7] → [5.65, 44.3] → U3.27` | IO0 ở hàng chân phía nam của module: collector Q2 đi về W giữa chip và module, xuống hành lang cạnh W (làn trong cùng) rồi vào chân 27. |
| UART0_RX | F.Cu | 0.25 | `U1.2 → x=3.5 → via → d:1.55,17.775 → via → [1.55, 44.8] → [1.95, 45.2] → [16.68, 45.2] → [17.08, 44.8] → U3.36` | TXD của CH340C -> RXD0. Thứ tự TXD/RXD trên chip ngược chiều với RXD0/TXD0 trên module ở mọi cách xoay: TXD nhảy 2.8 mm qua B.Cu (một đoạn chéo 45°) chui dưới nhánh RXD ngay cạnh chip, rồi đi làn giữa của hành lang cạnh W. Via thứ hai nằm phía trên hàng chân 4, cách via +3V3 của tụ V3 0.28 mm. |
| UART0_TX | F.Cu | 0.25 | `U1.3 → x=1.2999999999999998 → sw 0.4 → y=45.3 → se 0.4 → x=17.95 → ne 0.4 → U3.37` | RXD của CH340C -> TXD0: làn ngoài cùng, không via. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |
| 0.8 mm | 2.03 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.2, CC1 ×1.05, CC2 ×1.0, USB_DP ×1.26, USB_DN ×1.18, +3V3 ×1.25, EN ×1.29, UART0_RX ×1.63, UART0_TX ×1.77, DTR ×1.27, RTS ×1.02, Q1_B ×1.0, Q2_B ×1.0, IO0 ×1.71.

Cặp vi sai USB_DP/USB_DN: 16.39 mm / 17.0 mm, lệch 0.6 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 11.64 mm = 68.5 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 5.3571 mm trên 16.9971 mm, skew -0.6022 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−15.0): 4 via trên net tín hiệu, 2 via trên net nguồn.
- **R_DECOUPLE_PATH** (−2.72): C5 -> U2.VOUT: đường đồng 4.63 mm (tốt <= 3.0, tối đa 5.0).
- **P_SAT_GAP** (−1.61): C6 (decoupling) cách pad đích U3.2 2.17 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−1.08): C6 -> U3.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−0.56): net UART0_TX: track 52.0 mm so với cây ngắn nhất 29.3 mm (x1.77).
- **R_DETOUR** (−0.49): net IO0: track 38.3 mm so với cây ngắn nhất 22.4 mm (x1.71).
- **R_DETOUR** (−0.39): net UART0_RX: track 48.8 mm so với cây ngắn nhất 29.9 mm (x1.63).
- **P_SAT_GAP** (−0.02): C5 (ldo_cap) cách pad đích U2.2 2.01 mm đồng–đồng (tốt <= 2.0, tối đa 4.0).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- Hai via tín hiệu trên UART0_RX: TXD/RXD của CH340C và RXD0/TXD0 của module ngược chiều nhau ở mọi cách xoay phẳng, phải có một chỗ bắt chéo.
- Hai via nguồn (+3V3) nối V3 với VCC dưới thân CH340C; đoạn B.Cu 8.8 mm cắt ngang dưới cặp USB.
- R_DECOUPLE_PATH của tụ ra LDO: 4.6 mm đo tâm pad tụ -> tâm tab, trong khi mép tab cách mép pad tụ 2.0 mm: tab SOT-223 dài 3.8 mm và courtyard của nó không cho tụ đứng gần hơn về phía S; phía E là mép board.
- Hai via tín hiệu trên DTR. Mạch tự nạp bắt chéo không vẽ phẳng được: quanh hai net DTR và RTS có ba linh kiện (CH340C, Q1, Q2) cùng phải nối ra module, mà thứ tự chân B-C-E của SOT-23 và thứ tự chân 13/14 của CH340C chỉ cho hai trong ba linh kiện đó quay về cùng một phía. Một chỗ bắt chéo là bắt buộc; nó nằm trên DTR (net được chip kéo, trở kháng thấp), không nằm trên EN hay trên nút base.
- UART0 và IO0 dài 35–50 mm vì đi vòng quanh module tới hàng chân phía nam: chấp nhận ở 115200–921600 baud.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Topology T27 không có nút BOOT/RESET hay connector nào ngoài USB; mạch tự nạp DTR/RTS chưa mô phỏng thời gian.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
