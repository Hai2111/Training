# T22 esp32s3_native_usb — thiết kế tham chiếu

> ESP32-S3 USB native: USB-C + ESD + AMS1117

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 93.8 · bố trí 98.0 · đi dây 90.4 |
| Board | 22.93 x 40.9 mm = 937.8 mm² (dataset gợi ý 900 mm²; tổng courtyard 1679.6 mm²) |
| Track / via | 65 đoạn, 90.8 mm / 26 via ({'gnd': 24, 'power': 2}) |
| Giao cắt ratsnest / HPWL | 4 / 135.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 9 |
| Nối đất (`refkit/ground.py`) | 20 pad GND dán, 20 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 24 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.305 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm; track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 5/5 tụ, 1/1 TVS, 1/1 chân nguồn IC ESD đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 9/9 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 8.39 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 48.0 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 24 via GND (14 cạnh pad GND, 1 via chắn, 9 via khâu) và 16 chân xuyên lỗ GND (4.27 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 5 pad có 0 via, 13 pad có 1 via, 2 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 128.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.58 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 26.1 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 141.9 mm track nguồn và cặp vi sai, 1.7 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 66.4 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 52 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 4 cảnh báo {'warning:silk_edge_clearance': 4} |
| DRC thuộc đúng file này | có (SHA256 `cff61df61de6837e…`, chạy 2026-12-04T03:19:01Z; kèm luật riêng `board.kicad_dru` SHA256 `d4fc2686bc6f4ab9…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 938 mm2 (gợi ý 900). Module xoay -90°: anten nhô ra cạnh E, xa connector USB ở góc NW; LDO ở góc NE ngay trên chân 3V3; D+/D- đi thẳng 2 mm từ IC ESD xuống IO20/IO19.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 5.45, 3.65 | 180° | Miệng USB-C ra cạnh N. Sau khi xoay 180°, hàng pad từ W sang E: GND, VBUS, CC2, SBU1, D+, D-, D+, D-, CC1, SBU2, VBUS, GND. |
| U1 | USBLC6-2SC6 USBLC6-2SC6 | 5.25, 12.2 | 90° | IC ESD xuyên dòng ngay dưới connector (khe 1.98 mm tới pad D-; tham chiếu 1.66–2.70): hàng trên là chân 6 (D+), 5 (VBUS), 4 (D-), khớp thứ tự D+ W / D- E của connector; chân 4 nằm đúng dưới pad B7. |
| R2 | R_0603 5.1k | 2.8, 11.7 | -90° | CC2 ở bên trái IC ESD; khe 2.06 mm tới pad CC2 (tham chiếu 1.26–2.40). |
| R1 | R_0603 5.1k | 8.0, 11.7 | -90° | CC1 ở bên phải IC ESD, cùng tung độ với điện trở CC2; khe 2.06 mm: mép trên pad 1 cách nhánh VBUS chạy ngang phía trên 0.525 mm (trước đợt hai của lần soát thứ tám: 0.275 mm suốt 0.95 mm). |
| D1 | TVS_0402 TVS 5V | 9.25, 10.235 | -90° | TVS: cathode nằm trên nhánh VBUS đi ra, cùng tung độ với pad 1 của tụ bulk; khe 1.27 mm tới pad VBUS phải. |
| C1 | C_0805 10u | 11.05, 10.7 | -90° | Tụ bulk ở cuối nhánh VBUS, sau TVS. |
| U2 | AMS1117-3.3 AMS1117-3.3 | 18.43, 3.8 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C2 | C_0805 10u | 12.53, 7.05 | -90° | Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm. |
| C3 | C_0805 22u | 20.63, 8.4 | 180° | Tụ ra nằm ngang ngay dưới tab: pad 1 (phía E) nằm trên làn đi xuống tải, khe 1.98 mm tới tab (courtyard chạm courtyard SOT-223); pad GND quay về W. |
| U3 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 16.18, 25.0 | -90° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C5 | C_0603 100n | 20.945, 14.4 | 0° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C4 | C_0805 10u | 21.12, 12.6 | 0° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C6 | C_0603 1u | 17.88, 14.4 | -180° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R3 | R_0603 10k | 17.83, 12.6 | 0° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| SW1 | BTN_6x6 BOOT | 8.08, 37.8 | 0° | Cạnh S; pad 1 bên trái nằm thẳng dưới chân IO0 (chân 27, đầu W của hàng chân phía nam). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 2.16 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 2.07 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 1.27 mm | 2.0 / 4.0 mm |  |
| U1 | esd | J1.B6 | 1.98 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A4 | 2.28 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U2.3 | 1.03 mm | 2.0 / 4.0 mm | 2.75 mm |
| C3 | ldo_cap | U2.2 | 1.98 mm | 2.0 / 4.0 mm | 4.6 mm |
| C4 | decoupling | U3.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C5 | decoupling | U3.2 | 0.62 mm | 1.5 / 3.0 mm | 1.85 mm |
| R3 | other | U3.3 | 2.43 mm | 3.0 / 6.0 mm |  |
| C6 | cap_signal | U3.3 | 0.62 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| USB_DN | F.Cu | 0.25 | `J1.A7 → y=6.7 → ne 0.2 → x=6.0 → se 0.2 → J1.B7` | Hai pad D- nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=8.7 → se 0.2 → x=5.5 → ne 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía nam; hai chữ U lồng nhau thay cho cặp via. |
| USB_DN | F.Cu | 0.25 | `J1.B7 → U1.4 → U1.3` | D- thẳng xuống chân 4, đi tiếp dưới thân IC sang chân 3 (xuyên dòng): một đường thẳng. |
| USB_DP | F.Cu | 0.25 | `[4.7, 8.7] → sw 0.4 → U1.6 → U1.1` | D+ tách khỏi chữ U ở cuối nhánh xuống từ pad B6 (không vẽ đè lên nhánh đó, không gập ngược hướng): chéo 0.4 mm sang cột chân 6, xuống chân 6 rồi đi tiếp dưới thân IC sang chân 1. |
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo 0.9 mm sang trái nằm giữa khe 1.8 mm, rồi thẳng xuống pad điện trở theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.6 → se 0.26 → y=9.6 → se 0.18 → y=10.655 → se 0.22 → R1.1` | Rời pad 0.18 mm rồi lệch ngay 0.26 mm về E, vào giữa hành lang giữa track D- và nhánh VBUS (0.51 mm mỗi bên; đi thẳng dưới pad thì chạy cách D- 0.25 mm suốt 1.6 mm). Khi nhánh VBUS đã rẽ về E, lệch thêm 0.18 mm để đi dọc pad chân 4 của IC ESD ở khe 0.515 mm (trước 0.3 mm), rồi vát 45° và vào pad điện trở từ phía W theo trục pad (0.17 mm thẳng trước mép pad). Ba chỗ lệch nhỏ, mỗi chỗ một lý do: pad connector bước 0.5 mm, via VBUS, pad IC ESD. |
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.835 → x=6.745 → se 0.835 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. Đoạn ngang ở y = 5.675: cách chữ U của đường dữ liệu bên dưới 0.5 mm. |
| +5V | F.Cu | 0.4 | `J1.A4 → y=9.35 → se 0.4 → D1.1 → C1.1` | Nhánh VBUS ra phía E: xuống, vát 45°, rồi một đoạn thẳng qua pad TVS tới pad tụ bulk. |
| +5V | F.Cu | 0.4 | `[7.9, 9.0] → via → s:5.25,9.95 → via → layer=F.Cu → U1.5` | Chân VBUS của IC ESD nằm giữa D+ và D-: không có đường cùng lớp, phải nhảy 3.0 mm qua B.Cu bằng hai via; via đầu nằm trên đoạn VBUS đi xuống, ngay dưới pad. |
| GND | via, không track | — | `U1.2 → y=12.25` | Chân GND của IC ESD: via nằm dưới thân IC, giữa pad GND (khe 0.13 mm) và pad VBUS (khe 0.23 mm), để trục giữa hai đường dữ liệu phía sau IC trống cho cặp D+/D- chụm lại. |
| GND | via, không track | — | `D1.2 → s 0.9` | Anode TVS xuống mặt GND. |
| GND | via, không track | — | `R2.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R1.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C2.2 → x=13.83` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.8 | `U2.2#1 → U2.2#2 → C3.1` | Chân VOUT -> tab (đoạn dưới thân cũng là đồng tản nhiệt) -> thẳng xuống pad tụ ra, vào mép trên đúng trục. Tải lấy nguồn từ pad tụ ra trở xuống: nguồn -> tụ -> tải. |
| GND | via, không track | — | `C3.2 → s 1.225` | Via hồi của tụ ra ngay phía dưới pad GND. |
| GND | via, không track | — | `U2.1 → w 1.5` | Chân GND của LDO: via ngay ngoài đầu pad (khe 0.20 mm). |
| +5V | F.Cu | 0.5 | `C1.1 → [11.05, 6.55] → [11.5, 6.1] → C2.1 → U2.3` | +5V rời pad tụ bulk lên khối LDO (nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN), đi phía E chân vỏ connector, vát 45° rồi 0.3 mm thẳng vào pad tụ vào theo trục pad, tiếp tới chân VIN. Trunk đứng giữa chân vỏ connector (0.53 mm) và pad GND của tụ vào (0.5 mm); trước đợt hai của lần soát thứ tám nó cách chân vỏ 0.28 mm suốt 1.7 mm. |
| +3V3 | F.Cu | 0.5 | `C4.1 → C5.1 → U3.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[20.17, 11.1] → [17.405, 11.1] → [17.005, 11.5] → R3.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U3.3 → z:C6.1 → R3.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. Thẳng ra khỏi pad module, một đoạn chéo 0.245 mm giữa khe 0.63 mm, thẳng vào pad tụ theo trục pad. |
| GND | via, không track | — | `C6.2 → [16.08, 14.4]` | Via GND của tụ EN. |
| GND | via, không track | — | `C5.2 → [21.18, 13.5]` | Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào. |
| GND | via, không track | — | `U3.1 → [21.44, 17.55]` | Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| GND | via, không track | — | `U3.40 → [21.44, 32.45]` | Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| +3V3 | F.Cu | 0.6 | `C3.1 → [21.58, 9.69] → [20.17, 11.1] → C4.1` | +3V3 rời pad tụ ra của LDO (tab -> pad tụ ra -> tải) xuống dọc cạnh E tới đường thẳng tụ 10u -> tụ 100n -> chân 3V3. |
| USB_DP | F.Cu | 0.25 | `U1.1 → z:U3.14` | Chân 1 của IC ESD xuống IO20: thẳng ra khỏi pad, một đoạn chéo 0.63 mm giữa khe (bước chân module 1.27 mm, hai chân IC ESD cách nhau 1.9 mm), thẳng vào pad module theo trục pad. |
| USB_DN | F.Cu | 0.25 | `U1.3 → U3.13` | Chân 3 của IC ESD thẳng xuống IO19, 2.2 mm. |
| IO0 | F.Cu | 0.25 | `U3.27 → SW1.1#1 → SW1.1#2` | Thẳng xuống pad nút, rồi nối sang pad cùng số dưới thân nút. |
| GND | via, không track | — | `SW1.2#1 → e 1.3` | Via GND của nút BOOT. |
| GND | via, không track | — | `SW1.2#2 → w 1.3` | Pad GND thứ hai của nút: via riêng, đối xứng, dưới thân nút. |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.27, CC1 ×1.19, CC2 ×1.08, USB_DP ×1.16, USB_DN ×1.23, +3V3 ×1.07, EN ×1.02, IO0 ×1.0.

Cặp vi sai USB_DP/USB_DN: 11.15 mm / 11.71 mm, lệch 0.56 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 1.0 mm = 8.6 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 10.7057 mm trên 11.7107 mm, skew -0.5584 mm (`pairs.json`).

## Điểm bị trừ và lý do chấp nhận

- **R_DECOUPLE_PATH** (−4.0): C3 -> U2.VOUT: đường đồng 4.60 mm (tốt <= 3.0, tối đa 5.0).
- **R_VIA** (−4): 0 via trên net tín hiệu, 2 via trên net nguồn.
- **P_SAT_GAP** (−2.05): C4 (decoupling) cách pad đích U3.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−1.63): C4 -> U3.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).

- Hai via trên VBUS cho chân 5 của USBLC6: chân này bị kẹp giữa hai đường dữ liệu.
- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- Cặp D+/D- không đi cặp được sau IC ESD: hai kênh của USBLC6 cách nhau 1.9 mm, từ đó tới chân IO19/IO20 (bước 1.27 mm) chỉ còn 2.2 mm. Phần đi cặp là 1.0 mm ở hai pad kề nhau của connector, 8.6 % chiều dài.
- R_DECOUPLE_PATH của tụ ra LDO: 4.6 mm đo tâm pad tụ -> tâm tab, trong khi mép tab cách mép pad tụ 1.98 mm: tab SOT-223 dài 3.8 mm và courtyard của nó không cho tụ đứng gần hơn về phía S; phía E là mép board. Bản trước tụ đứng ở phía chân 2 (2.75 mm) nhưng tải lấy nguồn từ tab, không qua tụ.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D- và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân và đoạn sang tụ ra; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Topology T22 không có connector ra cho +3V3.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
