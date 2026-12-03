# T14 usbc_ap2112k — thiết kế tham chiếu

> USB-C -> AP2112K 3V3

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.4 · bố trí 100.0 · đi dây 99.0 |
| Board | 13.0 x 17.0 mm = 221.0 mm² (dataset gợi ý 225 mm²; tổng courtyard 136.5 mm²) |
| Track / via | 22 đoạn, 29.5 mm / 5 via ({'gnd': 5}) |
| Giao cắt ratsnest / HPWL | 0 / 42.3 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 1 |
| Nối đất (`refkit/ground.py`) | 10 pad GND dán, 10 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 5 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.425 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.251 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Track vào pad | 17 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `d3911a7064bc24e9…`, chạy 2026-12-03T08:10:48Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 221 mm2 (gợi ý 225). Khối USB-C của T01 ở trên, khối LDO của T10 xếp ngang ngay dưới: hai khối giữ nguyên hình học đã kiểm chứng.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.05, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.3 mm về E so với pad B5 để pad 1 cách tuyến VBUS trái 0.33 mm. |
| R1 | R_0603 5.1k | 7.45, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2. |
| C1 | C_0805 10u | 2.6, 10.45 | 180° | Tụ bulk nằm ngang dưới pad VBUS trái, lệch 0.5 mm về W so với pad VBUS để courtyard không chạm courtyard điện trở CC2; pad GND quay ra mép W. Pad 1 nằm trên nhánh VBUS đi xuống. |
| C2 | C_0603 1u | 5.4, 14.375 | -90° | Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm (tham chiếu 0.98): vừa chỗ cho via GND chung của chân GND và tụ vào. |
| U1 | AP2112K-3.3 AP2112K-3.3 | 8.7, 14.55 | 0° | VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra. |
| C3 | C_0603 1u | 11.8, 14.375 | -90° | Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A9 | 1.3 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U1.1 | 1.02 mm | 2.0 / 4.0 mm | 2.16 mm |
| C3 | ldo_cap | U1.5 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo 0.3 mm nằm giữa khe 0.8 mm, rồi thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → z:R1.1` | Như CC2, đoạn chéo về phía W. |
| +5V | F.Cu | 0.4 | `J1.A9 → z:C1.1` | Pad VBUS trái thẳng xuống, một đoạn chéo 0.5 mm giữa khe 1.3 mm, vào pad tụ bulk từ phía trên đúng trục; trunk của thiết kế rời pad này xuống dưới. |
| +5V | F.Cu | 0.4 | `[3.55, 12.2] → x=8.75 → ne 0.2 → J1.A4` | Tách khỏi trunk bằng chữ T vuông góc. Tuyến nối hai pad VBUS vòng phía nam hai điện trở CC: chạy ngang ở y=12.2, cách mép dưới pad GND của hai điện trở 0.33 mm, vát 45° rồi lên thẳng pad VBUS phải. Hai điện trở được để nguyên trong vòng; không track nào đi giữa hai pad của chúng. Không via. |
| GND | via, không track | — | `R2.2 → x=6.25` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe 1.45 mm giữa hai pad; hai pad nối với via qua vùng đổ đồng, không track. Via nằm trong vòng VBUS: đảo đồng GND trong vòng xuống mặt B.Cu qua chính via này. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| +5V | F.Cu | 0.4 | `U1.1 → x=8.424999999999999 → se 0.275 → y=15.225000000000001 → sw 0.275 → U1.3` | EN nối VIN dưới thân SOT-23-5 (khe 0.95 mm) để không chắn chân GND khỏi tụ vào; mỗi đầu ra khỏi pad 0.2 mm thẳng (nửa bề rộng track) rồi mới vát. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U1.2 → w 1.18 → s 0.2` | Chân GND của LDO: via ngay ngoài đầu pad (khe 0.22 mm), giữa chân GND và pad GND của tụ vào (khe 0.21 mm): hai pad chung một đường xuống mặt GND. Via lệch 0.2 mm về S so với trục pad: đồng đổ lùi khỏi track VIN rộng 0.5 mm đúng 0.5 mm, via đứng đúng trục pad sẽ hở 0.1 mm vành ra ngoài đồng đổ. |
| +3V3 | F.Cu | 0.5 | `U1.5 → C3.1` | VOUT thẳng vào tụ ra. |
| GND | via, không track | — | `C3.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.5 | `C1.1 → y=13.1 → se 0.5 → C2.1 → U1.1` | +5V rời pad tụ bulk xuống dưới theo trục pad, đi giữa tụ bulk và R2, vát 45° rồi vào pad tụ vào của LDO từ phía W theo trục pad, tiếp tới chân VIN. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.52, CC1 ×1.05, CC2 ×1.05, +3V3 ×1.0.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.93): net +5V: track 23.5 mm so với cây ngắn nhất 15.4 mm (x1.52).

- R_DETOUR trên +5V: như T01, tuyến nối hai pad VBUS vòng phía nam R2/R1.

## Chưa kiểm chứng

- Topology T14 không có connector cho +3V3.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
