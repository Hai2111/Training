# T40 esp32_rs485 — thiết kế tham chiếu

> ESP32-S3 + SP3485 điều khiển DE/RE

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 96.4 · bố trí 96.8 · đi dây 96.2 |
| Board | 39.95 x 26.6 mm = 1062.7 mm² (dataset gợi ý 900 mm²; tổng courtyard 1602.3 mm²) |
| Track / via | 45 đoạn, 89.7 mm / 36 via ({'gnd': 36}) |
| Giao cắt ratsnest / HPWL | 3 / 138.3 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 7 |
| Nối đất (`refkit/ground.py`) | 13 pad GND dán, 13 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 36 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.475 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.3 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 3/3 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 3/3 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 19.9 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 43.48 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 36 via GND (10 cạnh pad GND, 8 via chắn, 18 via khâu) và 14 chân xuyên lỗ GND (4.71 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 1 pad có 0 via, 12 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 314.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.54 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 24.6 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 108.9 mm track nguồn và cặp vi sai, 17.3 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 77.6 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 41 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `7eab4db73048f343…`, chạy 2026-12-04T03:18:29Z; kèm luật riêng `board.kicad_dru` SHA256 `4f0dfebd33ed2ab2…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1063 mm2 (gợi ý 900). Khối RS-485 của T39 đặt phía W module, ngang hàng các chân IO17/IO18/IO8; header nguồn ở góc NW trên cạnh N.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 29.85, 6.75 | 0° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C2 | C_0603 100n | 19.25, 1.985 | 90° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C1 | C_0805 10u | 17.45, 1.81 | 90° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C3 | C_0603 1u | 19.25, 5.05 | -90° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R1 | R_0603 10k | 17.45, 5.1 | 90° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| J1 | HDR_2 3V3 | 14.45, 1.85 | -90° | Cạnh N, sát góc NW, xa anten nhất có thể trên cạnh này; chân 1 (+3V3) ở phía E, gần đường nguồn của module. |
| U2 | SP3485 SP3485EN | 14.85, 12.285 | 180° | Xoay 180°: cột chân 5-8 (GND, A, B, VCC) quay về connector bus, cột 1-4 (RO, RE#, DE, DI) quay về MCU. |
| J2 | JST_PH_3 RS485 | 3.4, 11.285 | -90° | Connector bus phía W; A ở trên, B ở dưới, đối xứng qua trục giữa chân A/B của IC. |
| R2 | R_0603 120 | 9.6, 12.285 | 0° | Điện trở đầu cuối 120R nằm ngang GIỮA hai đường A và B ngay sau chân IC (khe 1.3 mm): pad 1 nối lên đường A, pad 2 nối xuống đường B, mỗi nhánh thẳng 1.0 mm vào đúng trục pad. |
| R3 | R_0603 680 | 7.35, 10.46 | -90° | Bias A lên nguồn: pad 2 nằm trên đường A. |
| R4 | R_0603 680 | 7.35, 14.11 | -90° | Bias B xuống GND: đối xứng với bias A. |
| C4 | C_0603 100n | 11.6, 15.785 | 180° | Tụ 100n ngay dưới chân VCC (chân 8): pad 1 nằm thẳng dưới tâm pad chân 8, khe 0.82 mm (tham chiếu 0.0–1.48); đường nguồn đi ra từ gầm chip vào pad 1 từ phía E. |
| D1 | TVS_0402 SM712-equiv | 6.1, 10.8 | 90° | TVS của A đứng ngay sau connector: cathode trên đường A, khe 1.7 mm; xung gặp TVS trước mọi linh kiện khác. |
| D2 | TVS_0402 SM712-equiv | 6.1, 13.77 | -90° | TVS của B, đối xứng. |
| SW1 | BTN_6x6 BOOT | 35.45, 23.25 | 0° | Cạnh S; pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | U1.2 | 0.62 mm | 1.5 / 3.0 mm | 1.85 mm |
| R1 | other | U1.3 | 2.43 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 0.62 mm | 3.0 / 6.0 mm |  |
| C4 | decoupling | U2.8 | 0.82 mm | 1.5 / 3.0 mm | 1.6 mm |
| D1 | esd | J2.1 | 1.5 mm | 2.0 / 4.0 mm |  |
| D2 | esd | J2.2 | 1.5 mm | 2.0 / 4.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `C1.1 → C2.1 → U1.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| EN | F.Cu | 0.25 | `U1.3 → z:C3.1 → R1.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. Thẳng ra khỏi pad module, một đoạn chéo 0.245 mm giữa khe 0.63 mm, thẳng vào pad tụ theo trục pad. |
| GND | via, không track | — | `C3.2 → [19.25, 6.85]` | Via GND của tụ EN. |
| GND | via, không track | — | `C2.2 → [18.35, 1.75]` | Via hồi chung của tụ 10u và tụ 100n, đặt trong hốc giữa bốn pad của hai tụ: cách hai pad GND 0.13 mm, cách pad +3V3 của tụ 10u 0.24 mm và track +3V3 0.46 mm. Quanh pad GND của tụ 100n không còn chỗ nào khác cho một via trong 2 mm: bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm). Dời tụ 10u ra 0.3 mm để via nằm giữa hai pad GND thì tụ xa chân 3V3 thêm 0.3 mm; đặt via vào hốc này không phải dời linh kiện nào. |
| GND | via, không track | — | `U1.1 → [22.4, 1.49]` | Chân 1 (GND) của module: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| GND | via, không track | — | `U1.40 → [37.3, 1.49]` | Chân 40 (GND) ở góc đối diện: via ngay đầu trong của pad, dưới thân module (khe 0.25 mm). |
| +3V3 | F.Cu | 0.5 | `J1.1 → z:C1.1` | Ra khỏi chân vuông của header theo trục pad, một đoạn chéo 0.91 mm giữa khe 1.43 mm, rồi thẳng vào pad tụ 10u trên đường thẳng tụ 10u -> tụ 100n -> chân 3V3. |
| RS485_A | F.Cu | 0.3 | `U2.6 → x=11.200000000000001 → nw 0.365 → R3.2 → D1.1 → J2.1` | A: chân 6 -> 0.2 mm thẳng -> một đoạn chéo 0.365 mm -> thẳng xuyên qua pad bias -> (pad TVS) -> connector, một lớp, không via. Mọi pad trên đường đều được cắt vuông góc, đúng trục. |
| RS485_B | F.Cu | 0.3 | `U2.7 → x=11.200000000000001 → sw 0.365 → R4.1 → D2.1 → J2.2` | B: ảnh gương của A nên hai net dài bằng nhau. |
| RS485_A | F.Cu | 0.3 | `[8.775, 11.285] → R2.1` | Nhánh 1.0 mm từ đường A xuống pad 1 của 120R, vào pad từ phía trên theo trục pad. |
| RS485_B | F.Cu | 0.3 | `[10.425, 13.285] → R2.2` | Nhánh 1.0 mm từ đường B lên pad 2 của 120R, vào pad từ phía dưới theo trục pad. |
| GND | via, không track | — | `D1.2 → n 0.9` | Anode TVS của A xuống mặt GND. |
| GND | via, không track | — | `D2.2 → s 0.9` | Anode TVS của B xuống mặt GND, đối xứng với TVS của A; via này cũng là via của pad GND của R bias B (khe 0.48 mm). |
| +3V3 | F.Cu | 0.4 | `[14.15, 9.185] → y=15.385 → sw 0.4 → C4.1 → U2.8` | VCC nằm ở góc dưới phía bus: nhánh nguồn chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, vát 45° rồi vào pad tụ 100n từ phía E theo trục pad, gặp pad tụ TRƯỚC rồi mới lên thẳng tâm pad chân VCC (1.6 mm). Vào ngang, ra dọc: không tạo góc nhọn tại pad tụ. |
| GND | via, không track | — | `C4.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U2.5 → x=10.850000000000001` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.5 | `J1.1 → y=8.885 → sw 0.3 → x=8.525000000000002 → sw 0.45 → R3.1` | Nhánh +3V3 thứ hai từ header xuống thẳng khối RS-485: qua điểm rẽ vào VCC (dưới thân SOIC), chạy ngang phía trên IC, chéo 0.45 mm rồi 0.25 mm thẳng vào pad 1 của R bias từ phía E theo trục pad. |
| +3V3 | F.Cu | 0.4 | `[14.45, 5.925] → R1.1` | Nhánh sang R kéo EN tách vuông góc khỏi đoạn dọc của nhánh thứ hai, thẳng 2.5 mm vào pad 1 của R theo trục pad. |
| RS485_TX | F.Cu | 0.25 | `U1.10 → [19.95, 12.92] → [19.55, 12.52] → [19.55, 10.88] → [19.05, 10.38] → U2.4` | IO17 ra W, lên 2.5 mm theo làn giữa hai linh kiện rồi vào chân DI. |
| RS485_RX | F.Cu | 0.25 | `U1.11 → U2.1` | IO18 thẳng hàng chân RO: 2 mm. |
| RS485_DE | F.Cu | 0.25 | `U1.12 → x=15.950000000000001 → nw 0.3 → y=11.95 → ne 0.3 → U2.3` | IO8 nằm dưới IO18 nhưng DE nằm trên RO: DE đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad (như T38), không via. |
| RS485_DE | F.Cu | 0.25 | `U2.2 → x=15.650000000000002` | RE# nối chữ T vào đoạn dọc của DE. |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.22, EN ×1.02, IO0 ×1.0, RS485_A ×1.08, RS485_B ×1.1, RS485_DE ×2.11, RS485_TX ×1.27, RS485_RX ×1.0.

Cặp vi sai RS485_A/RS485_B: 10.13 mm / 10.13 mm, lệch 0.0 mm (1 mm ≈ 6 ps trên FR-4; SP3485 chạy tối đa 10 Mbit/s, bit 100 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net không có đoạn nào đi cặp với khe ≤ 0.3 mm (phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). KiCad không coi hai net này là cặp vi sai (tên không có hậu tố +/− hay P/N), nên công cụ Route Differential Pair và các ràng buộc diff_pair_* của KiCad không áp dụng cho chúng.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−3.21): C1 (decoupling) cách pad đích U1.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−2.17): C1 -> U1.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−1.68): net RS485_DE: track 12.3 mm so với cây ngắn nhất 5.8 mm (x2.11).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- RS485_A/RS485_B không đi sát nhau như một cặp: hai đường song song, khe 1.7 mm, hai bên điện trở đầu cuối 120R nằm ngang giữa chúng (connector bước 2.0 mm, chân IC bước 1.27 mm); chúng là ảnh gương của nhau nên lệch chiều dài 0.00 mm. KiCad không coi hai net này là cặp vi sai vì tên không có hậu tố P/N hay +/-.
- R_DETOUR trên RS485_DE như T38.

## Chưa kiểm chứng

- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Header nguồn J1 nằm trên cạnh N cùng phía với anten (cách vùng cấm anten theo footprint nhưng chân header cao 8 mm ở gần anten): ảnh hưởng RF chưa đánh giá.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
