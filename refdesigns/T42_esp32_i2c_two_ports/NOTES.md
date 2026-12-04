# T42 esp32_i2c_two_ports — thiết kế tham chiếu

> ESP32-S3 + 2 cổng I2C song song (lặp)

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 95.5 · bố trí 94.4 · đi dây 96.3 |
| Board | 33.4 x 26.6 mm = 888.4 mm² (dataset gợi ý 400 mm²; tổng courtyard 1622.6 mm²) |
| Track / via | 44 đoạn, 127.0 mm / 21 via ({'gnd': 21}) |
| Giao cắt ratsnest / HPWL | 5 / 160.2 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: acute_branch 1, under_own 5 |
| Nối đất (`refkit/ground.py`) | 8 pad GND dán, 8 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 21 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.15 mm, xa nhất 0.275 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 2/2 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 2/2 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 61.86 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 43.8 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 21 via GND (6 cạnh pad GND, 1 via chắn, 14 via khâu) và 15 chân xuyên lỗ GND (4.05 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 1 pad có 0 via, 7 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 176.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.25 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 31.6 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 121.8 mm track nguồn và cặp vi sai, 0.4 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 42.4 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 32 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `80edc42e47ebe7c4…`, chạy 2026-12-04T03:18:04Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 888 mm2 (gợi ý 20x20 không khả thi). Như T21 cộng một dải 6 mm ở cạnh E cho hai connector I2C.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 17.3, 6.75 | 0° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C2 | C_0603 100n | 6.7, 1.985 | 90° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C1 | C_0805 10u | 4.9, 1.81 | 90° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C3 | C_0603 1u | 6.7, 5.05 | -90° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R1 | R_0603 10k | 4.9, 5.1 | 90° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| J1 | HDR_2 3V3 | 1.8, 2.76 | 0° | Cạnh W; chân 1 (+3V3) thẳng hàng chân 3V3 của module. |
| J2 | JST_PH_4 I2C | 31.05, 4.75 | -90° | Cạnh E, chân 1 ở trên: +3V3, GND, SDA, SCL từ trên xuống, cùng thứ tự SDA (bắc) / SCL (nam) của chân IO1/IO2. |
| J3 | JST_PH_4 I2C_B | 31.05, 17.35 | -90° | Cổng I2C thứ hai, lặp lại y hệt J2, dịch 12.6 mm xuống dưới. |
| R3 | R_0603 4.7k | 28.625, 14.05 | 180° | Pull-up SCL nằm giữa hai connector: tâm pad 2 nằm đúng trên làn SCL chạy dọc phía W (x = mx+10.5). |
| R2 | R_0603 4.7k | 31.625, 14.05 | 0° | Pull-up SDA: tâm pad 2 nằm đúng trên làn SDA chạy dọc phía E (x = xj+1.4); pad 1 chung nút +3V3 với R3. |
| SW1 | BTN_6x6 BOOT | 22.9, 23.25 | 0° | Cạnh S; pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | U1.2 | 0.63 mm | 1.5 / 3.0 mm | 1.85 mm |
| R1 | other | U1.3 | 2.43 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 0.63 mm | 3.0 / 6.0 mm |  |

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
| +3V3 | F.Cu | 0.5 | `J1.1 → C1.1` | Thẳng từ header tới pad tụ 10u. |
| I2C_SDA | F.Cu | 0.25 | `U1.39 → [28.15, 2.76] → [28.55, 3.16] → [28.55, 8.35] → [28.95, 8.75] → J2.3` | IO1 ra E, xuống làn ngoài, vào chân 3 của J2 từ phía W. Làn SDA cách làn SCL 0.5 mm và cách pad của J2 1.5 mm (trước lần soát thứ tám: 0.25 mm với SCL suốt 4.8 mm, phía J2 còn 1.75 mm). |
| I2C_SDA | F.Cu | 0.25 | `J2.3 → [32.05, 8.75] → [32.45, 9.15] → R2.2 → [32.45, 20.95] → [32.05, 21.35] → J3.3` | SDA sang J3 theo làn phía E của hai connector, qua pad pull-up; SCL đi làn phía W nên hai net không bắt chéo. |
| I2C_SCL | F.Cu | 0.25 | `U1.38 → [27.4, 4.03] → [27.8, 4.43] → [27.8, 10.35] → [28.2, 10.75] → J2.4` | IO2 ra E, xuống làn trong (khe 0.5 mm tới làn SDA, 0.88 mm tới cột chân E của module), vào chân 4 của J2. |
| I2C_SCL | F.Cu | 0.25 | `[27.8, 10.35] → R3.2 → [27.8, 22.95] → [28.2, 23.35] → J3.4` | Làn SCL chạy tiếp xuống J3, qua pad pull-up. |
| +3V3 | F.Cu | 0.4 | `J3.1 → z:R2.1 → R3.1` | Nút +3V3 của hai pull-up lấy từ chân 1 của J3 trên F.Cu: thẳng lên khỏi chân, một đoạn chéo 0.25 mm giữa khe 2.2 mm, thẳng vào pad 1 của R2 theo trục pad, rồi sang pad 1 của R3. |
| +3V3 | B.Cu | 0.5 | `J1.1 → x=3.200000000000001 → se 0.3 → x=29.1 → se 0.3 → y=17.05 → se 0.3 → J3.1` | +3V3 sang cạnh E trên B.Cu: cả hai đầu là chân xuyên lỗ nên không cần via nào (vòng quanh module trên F.Cu dài hơn 55 mm). Rời chân vuông theo trục pad, hạ 0.3 mm bằng một đoạn 45° (cách via GND chung của hai tụ nguồn 0.76 mm; đi thẳng thì 0.46 mm), thẳng dưới module, vát 45°, xuống làn phía W của hai hàng chân (cách pad của J2 0.525 mm; trước lần soát thứ tám 0.325 mm, phía W trống), vát 45° rồi vào chân 1 của J3 theo trục chân. |
| +3V3 | B.Cu | 0.5 | `J2.1 → [29.4, 4.75]` | Chân 1 của J2 nối ngang 1.65 mm vào làn +3V3 trên B.Cu, vuông góc với làn. |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.31, EN ×1.02, IO0 ×1.0, I2C_SDA ×1.23, I2C_SCL ×1.19.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−5.63): C1 (decoupling) cách pad đích U1.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−3.25): C1 -> U1.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−0.04): net +3V3: track 60.9 mm so với cây ngắn nhất 46.5 mm (x1.31).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Via GND chung của hai tụ cách hai pad GND 0.13 mm: dưới mức 0.15 mm dùng cho các via khác, trên mức tối thiểu 0.10 mm của refkit/geometry.py (via_on_pad).
- Track +3V3 trên B.Cu dài 29 mm cắt mặt GND dưới hàng chân trên của module; không via nào trên net nguồn.

## Chưa kiểm chứng

- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
