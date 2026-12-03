# T06 usbc_jst_diode_oring — thiết kế tham chiếu

> OR nguồn USB-C và JST2 bằng 2 Schottky

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.7 · bố trí 100.0 · đi dây 99.5 |
| Board | 13.5 x 24.1 mm = 325.4 mm² (dataset gợi ý 225 mm²; tổng courtyard 209.1 mm²) |
| Track / via | 18 đoạn, 32.7 mm / 3 via ({'gnd': 3}) |
| Giao cắt ratsnest / HPWL | 0 / 56.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 8 pad GND dán, 8 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 3 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.425 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.251 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Track vào pad | 17 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `a3a60d27222377c3…`, chạy 2026-12-03T08:05:00Z; kèm luật riêng `board.kicad_dru` SHA256 `ada769173bea0a7c…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 325 mm2; gợi ý 15x15 không khả thi (courtyard 216 mm2 = 96%). Dài hơn 0.6 mm so với trước: D1 lùi xuống để trunk VBUS không phải đi giữa hai pad của điện trở CC.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.05, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.3 mm về E so với pad B5 để pad 1 cách tuyến VBUS trái 0.33 mm. |
| R1 | R_0603 5.1k | 7.45, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2. |
| C1 | C_0805 10u | 2.6, 10.45 | 180° | Tụ bulk nằm ngang dưới pad VBUS trái, lệch 0.5 mm về W so với pad VBUS để courtyard không chạm courtyard điện trở CC2; pad GND quay ra mép W. Pad 1 nằm trên nhánh VBUS đi xuống. |
| D1 | SS14 SS14 | 6.6, 14.9 | 180° | Schottky của nhánh USB nằm ngay dưới khối USB: anode nhận VBUS đi xuống từ pad tụ bulk, cathode quay về E. Thấp hơn tuyến vòng VBUS 1.6 mm để đoạn chéo của trunk nằm trọn giữa tuyến vòng và mép pad anode. |
| C2 | C_0805 22u | 11.3, 13.95 | 90° | Tụ 22u tại nút OR, pad GND quay lên: pad 1 cùng tung độ cathode D1 (khe 0.73 mm) và cùng hoành độ cathode D2, nên cả hai cathode vào pad tụ bằng đoạn thẳng đúng trục. |
| J2 | JST_PH_2 EXT | 3.5, 19.4 | -90° | Cạnh W; chân 1 (VEXT) thẳng hàng với D2. |
| D2 | SS14 SS14 | 9.3, 19.4 | 180° | Schottky của nhánh ngoài, song song dưới D1, cathode cùng phía và thẳng dưới pad 1 của tụ. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A9 | 1.3 mm | 3.5 / 6.0 mm |  |
| C2 | bulk | D1.1 | 0.73 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo 0.3 mm nằm giữa khe 0.8 mm, rồi thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → z:R1.1` | Như CC2, đoạn chéo về phía W. |
| VBUS | F.Cu | 0.4 | `J1.A9 → z:C1.1` | Pad VBUS trái thẳng xuống, một đoạn chéo 0.5 mm giữa khe 1.3 mm, vào pad tụ bulk từ phía trên đúng trục; trunk của thiết kế rời pad này xuống dưới. |
| VBUS | F.Cu | 0.4 | `[3.55, 12.2] → x=8.75 → ne 0.2 → J1.A4` | Tách khỏi trunk bằng chữ T vuông góc. Tuyến nối hai pad VBUS vòng phía nam hai điện trở CC: chạy ngang ở y=12.2, cách mép dưới pad GND của hai điện trở 0.33 mm, vát 45° rồi lên thẳng pad VBUS phải. Hai điện trở được để nguyên trong vòng; không track nào đi giữa hai pad của chúng. Không via. |
| GND | via, không track | — | `R2.2 → x=6.25` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe 1.45 mm giữa hai pad; hai pad nối với via qua vùng đổ đồng, không track. Via nằm trong vòng VBUS: đảo đồng GND trong vòng xuống mặt B.Cu qua chính via này. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| VBUS | F.Cu | 0.5 | `C1.1 → y=12.6 → se 1.05 → D1.2` | VBUS rời pad tụ bulk xuống dưới theo trục pad, đi thẳng qua điểm chữ T của tuyến vòng (y=12.2), rồi một đoạn chéo 1.05 mm và 0.35 mm thẳng vào anode D1 theo trục pad. |
| +5V | F.Cu | 0.6 | `D1.1 → C2.1` | Cathode D1 thẳng vào tụ. |
| +5V | F.Cu | 0.5 | `D2.1 → C2.1` | Cathode D2 thẳng lên pad 1 của tụ: nút OR nằm ngay trên pad tụ, 3.1 mm. |
| VEXT | F.Cu | 0.6 | `J2.1 → D2.2` | Thẳng. |
| GND | via, không track | — | `C2.2 → n 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VBUS ×1.44, CC1 ×1.05, CC2 ×1.05, VEXT ×1.0, +5V ×1.0.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.46): net VBUS: track 17.6 mm so với cây ngắn nhất 12.3 mm (x1.44).

- R_DETOUR trên VBUS: tuyến nối hai pad VBUS vòng phía nam hai điện trở CC.

## Chưa kiểm chứng

- Topology T06 không có connector ra cho +5V.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
