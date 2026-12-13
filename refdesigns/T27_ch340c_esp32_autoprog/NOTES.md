# T27 ch340c_esp32_autoprog — thiết kế tham chiếu

> CH340C + 2 NPN DTR/RTS tự nạp ESP32-S3

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 88.1 · bố trí 98.4 · đi dây 79.7 |
| Board | 25.0 x 46.3 mm = 1157.5 mm² (dataset gợi ý 900 mm²; tổng courtyard 1727.6 mm²) |
| Track / via | 103 đoạn, 297.6 mm / 34 via ({'gnd': 28, 'power': 2, 'signal': 4}) |
| Giao cắt ratsnest / HPWL | 13 / 297.9 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 5 |
| Nối đất (`refkit/ground.py`) | 20 pad GND dán, 20 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 28 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.445 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.301 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.501 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm; track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 7/7 tụ, 1/1 TVS đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 13/13 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 193.18 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 62.7 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn; cặp vi sai đang đi cặp: 0.0 / 18.41 mm có đồng khác net cách phía ngoài của cặp dưới 0.5 mm (đứng giữa hành lang), 0.0 mm bị dồn về một phía |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 28 via GND (12 cạnh pad GND, 6 via chắn, 10 via khâu) và 16 chân xuyên lỗ GND (3.8 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 5 pad có 0 via, 13 pad có 1 via, 2 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 106.8 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.54 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 28.6 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 224.9 mm track nguồn và cặp vi sai, 12.7 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 96.7 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 63 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 4 cảnh báo {'warning:silk_edge_clearance': 4} |
| DRC thuộc đúng file này | có (SHA256 `7ed6053eb312ccdf…`, chạy 2026-12-04T03:19:19Z; kèm luật riêng `board.kicad_dru` SHA256 `3f2b24d1991bd15e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1158 mm2 (gợi ý 900). USB-C và CH340C ở nửa trên; module xoay -90° ở nửa dưới, anten nhô ra cạnh E; LDO ở góc NE; hai transistor tự nạp nằm giữa chip và chân EN. Lần soát thứ tám: board rộng thêm 1.35 mm (23.65 -> 25.0). Tâm chip dời sang trục cặp D+/D- nên phía W của chip (hai làn UART0, via +3V3 của V3, tụ V3) cần 8.15 mm tính từ cạnh W, mỗi thứ cách thứ bên cạnh 0.5 mm; connector đứng lệch 0.5 mm về E so với chip, kéo theo cả hàng TVS - tụ bulk - tụ vào - LDO và module.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 8.65, 3.65 | 180° | Miệng USB-C ra cạnh N. |
| R2 | R_0603 5.1k | 6.6, 10.65 | -90° | CC2: lệch 0.3 mm về W so với pad B5, khe 1.0 mm tới pad connector. Lệch để cặp D+/D- đi giữa hai điện trở CC cách pad CC2 0.7 mm (đứng thẳng dưới pad B5 thì pad chỉ cách track D+ 0.4 mm, còn phía W của điện trở để trống). |
| R1 | R_0603 5.1k | 9.6, 10.65 | -90° | CC1: lệch 0.3 mm về W so với pad A5 (nhường chỗ cho cột nguồn dưới pad VBUS phải), cách track D- 0.6 mm; khe 1.0 mm tới pad connector: thấp hơn bản trước 0.2 mm để mép trên pad cách nhánh nối hai pad D- 0.5 mm (trước 0.3 mm). |
| U1 | CH340C CH340C | 8.15, 19.0 | 0° | CH340C ngay dưới connector, tâm chip nằm trên trục của cặp D+/D-: cặp đi thẳng xuống giữa kênh dưới thân SOIC, cách hai hàng pad như nhau, rồi rẽ vào chân 5/6 từ đầu trong của pad. |
| C2 | C_0603 100n | 3.7, 19.14 | -90° | Tụ 100n của V3: pad 1 thẳng hàng chân 4. |
| D1 | TVS_0402 TVS 5V | 11.1, 10.175 | -90° | TVS đứng ngay dưới pad VBUS phải: cathode đúng trục pad VBUS (khe 0.97 mm), nằm TRÊN đường +5V; anode quay xuống. |
| C1 | C_0805 10u | 12.57, 10.64 | -90° | Tụ bulk treo dưới đường +5V, ngay sau TVS: pad 1 nằm trên đường (khe 0.43 mm tới pad cathode), pad GND quay xuống. Courtyard chạm courtyard connector và courtyard TVS. |
| U2 | AMS1117-3.3 AMS1117-3.3 | 20.45, 7.115 | 0° | AMS1117 ở góc NE: ba chân quay về connector, tab (VOUT) quay ra cạnh E, ngay trên làn +3V3 đi xuống module. |
| C4 | C_0805 10u | 15.0, 8.465 | 90° | Tụ vào treo phía trên đường +5V: tâm pad 1 nằm trên đường, cùng tung độ chân VIN, khe 0.58 mm tới chân VIN. |
| C5 | C_0805 22u | 22.65, 11.75 | 180° | Tụ ra 22u ngay dưới tab: pad 1 nằm trên làn +3V3 đi xuống (khe 2.01 mm tới tab). |
| U3 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 18.25, 34.5 | -90° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C7 | C_0603 100n | 23.015, 23.9 | 0° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C6 | C_0805 10u | 23.19, 22.1 | 0° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C8 | C_0603 1u | 19.95, 23.9 | -180° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R3 | R_0603 10k | 19.9, 22.1 | 0° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| C3 | C_0603 100n | 11.2, 13.07 | 180° | Tụ 100n của VCC ngay trên chân 16: pad 1 phía E, khe 0.73 mm; nằm dưới pad GND của tụ bulk (khe 0.5 mm) và ngay trên chip. |
| R4 | R_0603 10k | 13.775, 16.5 | 0° | R base của Q1 nằm ngang, hẳn phía trên đường RTS (khe 0.5 mm; trước lần soát thứ tám là 0.22 mm): pad 2 thẳng dưới chân B của Q1, pad 1 quay về chip. Courtyard chạm courtyard Q1: Q1 lên theo 0.28 mm. |
| R5 | R_0603 10k | 16.5, 18.425 | -90° | R base của Q2 đứng ở cuối đường RTS: pad 1 nằm trên đường, pad 2 thẳng trên chân B của Q2. |
| Q1 | MMBT3904 MMBT3904 | 15.55, 13.82 | 90° | Q1 phía trên: B và E quay xuống hai cột, C quay lên (EN). |
| Q2 | MMBT3904 MMBT3904 | 15.55, 21.9 | -90° | Q2 phía dưới: E và B quay lên đúng hai cột đó, C quay xuống (IO0). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 1.01 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 1.01 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 0.98 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A4 | 0.89 mm | 3.5 / 6.0 mm |  |
| C2 | decoupling | U1.4 | 0.53 mm | 1.5 / 3.0 mm | 1.98 mm |
| C3 | decoupling | U1.16 | 0.71 mm | 1.5 / 3.0 mm | 2.75 mm |
| C4 | ldo_cap | U2.3 | 0.58 mm | 2.0 / 4.0 mm | 2.3 mm |
| C5 | ldo_cap | U2.2 | 2.01 mm | 2.0 / 4.0 mm | 4.64 mm |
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
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.835 → x=9.945 → se 0.835 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. Đoạn ngang ở y = 5.675: cách chữ U của đường dữ liệu bên dưới 0.5 mm. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=6.7 → ne 0.2 → x=8.700000000000001 → se 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DN | F.Cu | 0.25 | `[8.4, 8.8] → x=9.200000000000001 → ne 0.2 → J1.B7` | Pad D- thứ hai (B7) nối vào đường D- bằng một nhánh vuông góc ở phía nam hàng pad (cách hàng pad 0.38 mm), đi dưới pad D+ A6; cùng với chữ U của D+ thay cho cặp via. |
| USB_DP + USB_DN | F.Cu | 0.25, khe 0.25 | `cặp từ J1.B6 và J1.A7; đường tâm: y=19.335; rồi USB_DP: sw 0.3 → U1.5 | USB_DN: y=20.605 → sw 0.3 → U1.6` | Cặp D+/D- rời hai pad kề nhau B6/A7 (bước 0.5 mm) và đi như một cặp: hai track 0.25 mm song song, khe 0.25 mm, thẳng xuống dưới thân chip. Cặp nằm giữa kênh dưới thân chip, cách đầu pad của hai hàng chân 1.125 mm mỗi bên. D+ (track phía W) rẽ sang W vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6; mỗi đuôi chéo 0.3 mm rồi đi thẳng theo trục pad. |
| +3V3 | F.Cu | 0.3 | `U1.4 → C2.1` | Chân V3 ra tụ 100n, thẳng. |
| GND | via, không track | — | `U1.1 → x=4.1000000000000005` | Chân GND của CH340C. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| CC2 | F.Cu | 0.25 | `J1.B5 → y=8.75 → sw 0.3 → R2.1` | Thẳng xuống qua khỏi hàng pad, chéo 0.3 mm về W sang cột điện trở (ra xa cặp D+/D-), 0.38 mm thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.75 → sw 0.3 → R1.1` | Thẳng xuống qua khỏi chữ U của D- rồi mới chéo 0.3 mm sang cột điện trở (cách đoạn vát của D- 0.21 mm trên 0.4 mm: hai track rời hai pad kề nhau của connector), 0.38 mm thẳng vào pad theo trục pad. |
| GND | via, không track | — | `R2.2 → s 0.85` | Via GND của điện trở CC2 ngay dưới pad (khe 0.15 mm), phía trên chân 1 (GND) của CH340C. |
| GND | via, không track | — | `R1.2 → s 0.85` | Via GND của điện trở CC1 ngay dưới pad (khe 0.15 mm); cách pad chân 16 của CH340C 0.33 mm. |
| +5V | F.Cu | 0.4 | `J1.A4 → D1.1 → C1.1 → z:C4.1 → U2.3` | Pad VBUS phải thẳng xuống vào pad cathode của TVS (mép trên, đúng trục), rời pad về E, đi XUYÊN qua pad 1 của tụ bulk, một đoạn chéo 0.275 mm giữa khe 0.98 mm, xuyên qua pad tụ vào của LDO rồi vào chân VIN: nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN, không nhánh rẽ. |
| +3V3 | F.Cu | 0.8 | `U2.2#1 → U2.2#2` | Chân VOUT nối tab dưới thân SOT-223. |
| GND | via, không track | — | `D1.2 → s 0.9` | Via chung của anode TVS (khe 0.31 mm) và pad GND của tụ bulk (khe 0.45 mm), ngay dưới anode: dòng xung và dòng hồi của tụ xuống mặt GND tại cùng một chỗ. |
| GND | via, không track | — | `U2.1 → w 1.6` | Chân GND của LDO. |
| GND | via, không track | — | `C4.2 → n 1.0` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C5.2 → n 1.225` | Via hồi của tụ ra ở phía trên pad GND: phía dưới pad là nhánh +3V3 sang CH340C. |
| +3V3 | F.Cu | 0.5 | `C6.1 → C7.1 → U3.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[22.24, 20.6] → [19.475, 20.6] → [19.075, 21.0] → R3.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U3.3 → z:C8.1 → R3.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. Thẳng ra khỏi pad module, một đoạn chéo 0.245 mm giữa khe 0.63 mm, thẳng vào pad tụ theo trục pad. |
| GND | via, không track | — | `C8.2 → [18.15, 23.9]` | Via GND của tụ EN. |
| GND | via, không track | — | `C7.2 → [23.25, 23.0]` | Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào. |
| GND | via, không track | — | `U3.1 → [23.51, 27.05]` | Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| GND | via, không track | — | `U3.40 → [23.51, 41.95]` | Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| +3V3 | F.Cu | 0.6 | `U2.2#2 → C5.1 → [23.6, 19.24] → [22.24, 20.6] → C6.1` | +3V3 từ tab thẳng xuống dọc cạnh E: XUYÊN qua pad tụ ra của LDO rồi tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3 của module. Mọi tải +3V3 lấy nguồn sau pad tụ ra. |
| +3V3 | F.Cu | 0.4 | `[23.6, 13.175] → x=19.75 → nw 1.775 → x=14.8 → sw 0.6 → y=12.67 → sw 0.4 → C3.1 → y=14.405 → sw 0.15 → U1.16` | Nhánh +3V3 sang CH340C tách khỏi làn dọc cạnh E bằng chữ T vuông góc 0.5 mm BÊN DƯỚI pad tụ ra (lần soát thứ tám: trước là 0.225 mm dưới hai pad của tụ ra trong khi phía dưới còn trống), đi dưới pad GND của tụ ra, chéo 1.775 mm lên hành lang giữa LDO và transistor Q1 (cách chân C của Q1 0.55 mm, cách chân VIN của LDO 1.04 mm), chạy về W, rẽ xuống giữa pad GND của tụ bulk và chân C của Q1 rồi vào pad tụ 100n từ phía E theo trục pad; rời pad tụ thẳng xuống, vát 45° rồi vào chân VCC từ đầu ngoài của pad theo trục pad. |
| +3V3 | F.Cu | 0.4 | `[13.25, 13.07] → via → d:2.8,18.365 → via → C2.1` | V3 (cột W) phải nối VCC (cột E) khi chip chạy 3.3 V. Phía bắc bị cặp USB chắn, phía đông bị DTR/RTS chắn: nhảy 12.6 mm qua B.Cu dưới thân chip. Via đầu nằm NGOÀI chip, trên đoạn thẳng vào pad tụ VCC (lần soát thứ tám: trước nó nằm trong kênh dưới thân chip, nơi bây giờ cặp D+/D- đi đúng giữa; để lại đó thì via cách D- 0.23 mm). Via thứ hai nằm phía NGOÀI pad tụ V3, nên dòng đi via -> pad tụ V3 -> chân 4 trên một đường thẳng. |
| RTS | F.Cu | 0.25 | `U1.14 → [11.8, 17.095] → [12.305, 17.6] → R5.1` | RTS# ra E, hạ 0.5 mm bằng một đoạn 45° rồi chạy thẳng dưới R4 (khe 0.5 mm) tới pad 1 của R5. |
| RTS | F.Cu | 0.25 | `Q1.2 → R5.1` | Emitter Q1 thẳng xuống pad 1 của R5: 2.8 mm, cùng một cột. |
| DTR | F.Cu | 0.25 | `U1.13 → [12.95, 18.365] → se 0.2 → se 1.45 → Q2.2` | DTR# thẳng ra E, chéo 1.65 mm sang cột W rồi thẳng xuống emitter Q2; via của nhánh lên R4 nằm trên đoạn chéo, 0.2 mm sau chỗ gập. |
| DTR | F.Cu | 0.25 | `[13.15, 18.565] → via → d:12.95,15.17 → via → R4.1` | Nhánh DTR lên R base của Q1 phải cắt đường RTS: nhảy 3.5 mm qua B.Cu ngay dưới đường RTS, lên lại ở via phía trên pad 1 của R4 rồi 1.05 mm thẳng vào pad (vuông góc cạnh dài, đúng tâm). Via dưới nằm trên đoạn chéo của DTR, thấp hơn chỗ gập 0.2 mm: mép via cách đường RTS 0.54 mm (đặt ngay ở chỗ gập thì chỉ 0.34 mm, trong khi phía dưới via trống). Trước đây đường RTS chui giữa hai pad của R4 để khỏi dùng hai via này. |
| Q1_B | F.Cu | 0.25 | `R4.2 → Q1.1` | 1.5 mm, thẳng. |
| Q2_B | F.Cu | 0.25 | `R5.2 → Q2.1` | 1.7 mm, thẳng. |
| EN | F.Cu | 0.25 | `Q1.3 → [17.2, 12.8825] → [17.6, 13.2825] → [17.6, 22.6] → [18.0, 23.0] → [20.725, 23.0]` | Collector Q1 xuống phía E của hai transistor (cách pad của R5 0.5 mm; trước lần soát thứ tám là 0.4 mm) rồi vào nút EN từ phía W, giữa pad R kéo và pad tụ EN (khe 0.85 mm, track đứng giữa): không cắt nhánh +3V3 bao quanh R kéo. Chỗ rẽ vào khe cách góc pad +3V3 của R kéo 0.5 mm. |
| IO0 | F.Cu | 0.25 | `Q2.3 → [15.55, 23.9725] → [15.15, 24.3725] → [3.0, 24.3725] → [2.6, 24.7725] → [2.6, 42.85] → [3.0, 43.25] → U3.27` | IO0 ở đầu hàng chân phía nam của module: collector Q2 đi về W đúng giữa hàng chân dưới của chip và hàng chân bắc của module (0.5 mm mỗi bên; trước lần soát thứ tám là 0.375 mm phía module), xuống làn trong cùng của hành lang cạnh W rồi vào chân 27 từ phía W, vuông góc cạnh dài của pad, đúng tâm (trước: vòng xuống dưới hàng chân rồi mới lên). |
| UART0_RX | F.Cu | 0.25 | `U1.2 → x=3.85 → via → d:1.85,18.05 → via → y=44.225 → se 0.4 → x=18.03 → ne 0.4 → U3.36` | TXD của CH340C -> RXD0. Thứ tự TXD/RXD trên chip ngược chiều với RXD0/TXD0 trên module ở mọi cách xoay: TXD nhảy 3.1 mm qua B.Cu (một đoạn chéo 45°) chui dưới nhánh RXD ngay cạnh chip, rồi đi làn giữa của hành lang cạnh W. Via thứ hai cách đoạn ngang và làn dọc của UART0_TX 0.5 mm, cách via +3V3 của tụ V3 0.4 mm; làn đi thẳng từ via xuống, cách via +3V3 0.5 mm. Dưới hàng chân nam của module nó cách hàng pad 0.5 mm. |
| UART0_TX | F.Cu | 0.25 | `U1.3 → x=1.3 → sw 0.4 → y=44.975 → se 0.4 → x=19.3 → ne 0.4 → U3.37` | RXD của CH340C -> TXD0: làn ngoài cùng, không via; cách mép board, cách làn UART0_RX 0.5 mm trở lên suốt đường đi (trước lần soát thứ tám: 0.25 mm với UART0_RX dưới hàng chân nam, 0.225 mm với mép board). |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.21, CC1 ×1.05, CC2 ×1.05, USB_DP ×1.3, USB_DN ×1.22, +3V3 ×1.33, EN ×1.3, UART0_RX ×1.62, UART0_TX ×1.8, DTR ×1.35, RTS ×1.02, Q1_B ×1.0, Q2_B ×1.0, IO0 ×1.67.

Cặp vi sai USB_DP/USB_DN: 17.14 mm / 17.75 mm, lệch 0.6 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 11.64 mm = 65.6 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 6.1071 mm trên 17.7471 mm, skew -0.6022 mm (`pairs.json`). Ước lượng IPC-2141 cho hai track 0.25 mm, khe 0.25 mm trên lõi 1.5 mm (εr 4.5): mỗi track 130 Ω, vi sai 154 Ω; chuẩn USB là 90 Ω. Đây là ước lượng ngoài vùng chính xác của công thức, chồng lớp thật chưa biết.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−15.0): 4 via trên net tín hiệu, 2 via trên net nguồn.
- **R_DECOUPLE_PATH** (−2.73): C5 -> U2.VOUT: đường đồng 4.64 mm (tốt <= 3.0, tối đa 5.0).
- **P_SAT_GAP** (−1.61): C6 (decoupling) cách pad đích U3.2 2.17 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−1.08): C6 -> U3.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−0.59): net UART0_TX: track 53.3 mm so với cây ngắn nhất 29.7 mm (x1.80).
- **R_DETOUR** (−0.45): net IO0: track 37.1 mm so với cây ngắn nhất 22.1 mm (x1.67).
- **R_DETOUR** (−0.38): net UART0_RX: track 48.9 mm so với cây ngắn nhất 30.2 mm (x1.62).
- **R_DETOUR** (−0.06): net DTR: track 10.4 mm so với cây ngắn nhất 7.7 mm (x1.35).
- **R_DETOUR** (−0.03): net +3V3: track 61.6 mm so với cây ngắn nhất 46.4 mm (x1.33).
- **P_SAT_GAP** (−0.02): C5 (ldo_cap) cách pad đích U2.2 2.01 mm đồng–đồng (tốt <= 2.0, tối đa 4.0).
- **R_DETOUR** (−0.01): net USB_DP: track 17.1 mm so với cây ngắn nhất 13.1 mm (x1.30).
- **R_DETOUR** (−0.01): net EN: track 18.6 mm so với cây ngắn nhất 14.2 mm (x1.30).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- Hai via tín hiệu trên UART0_RX: TXD/RXD của CH340C và RXD0/TXD0 của module ngược chiều nhau ở mọi cách xoay phẳng, phải có một chỗ bắt chéo.
- Hai via nguồn (+3V3) nối V3 với VCC; đoạn B.Cu 12.6 mm đi dưới thân CH340C, cắt ngang dưới cặp USB.
- R_DECOUPLE_PATH của tụ ra LDO: 4.6 mm đo tâm pad tụ -> tâm tab, trong khi mép tab cách mép pad tụ 2.0 mm: tab SOT-223 dài 3.8 mm và courtyard của nó không cho tụ đứng gần hơn về phía S; phía E là mép board.
- Hai via tín hiệu trên DTR. Mạch tự nạp bắt chéo không vẽ phẳng được: quanh hai net DTR và RTS có ba linh kiện (CH340C, Q1, Q2) cùng phải nối ra module, mà thứ tự chân B-C-E của SOT-23 và thứ tự chân 13/14 của CH340C chỉ cho hai trong ba linh kiện đó quay về cùng một phía. Một chỗ bắt chéo là bắt buộc; nó nằm trên DTR (net được chip kéo, trở kháng thấp), không nằm trên EN hay trên nút base.
- UART0 và IO0 dài 35–50 mm vì đi vòng quanh module tới hàng chân phía nam: chấp nhận ở 115200–921600 baud.
- Board rộng 25.0 mm (trước lần soát thứ tám 23.65 mm): cái giá của việc cho cặp D+/D- đi giữa kênh dưới chip và cho hai làn UART0, via +3V3 và tụ V3 ở phía W của chip cách nhau 0.5 mm. Giữa làn IO0 và cột chân W của module còn 2.3 mm trống: module không dời về W được vì mép vùng cấm anten phải trùng cạnh E.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D+ và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Topology T27 không có nút BOOT/RESET hay connector nào ngoài USB; mạch tự nạp DTR/RTS chưa mô phỏng thời gian.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
