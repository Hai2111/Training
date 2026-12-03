# T15 dual_ldo_rails — thiết kế tham chiếu

> Hai rail 3V3 và 3V3_AUX tách decoupling

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 15.6 x 25.3 mm = 394.7 mm² (dataset gợi ý 400 mm²; tổng courtyard 215.0 mm²) |
| Track / via | 29 đoạn, 51.0 mm / 9 via ({'gnd': 9}) |
| Giao cắt ratsnest / HPWL | 0 / 69.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: acute_branch 1 |
| Nối đất (`refkit/ground.py`) | 14 pad GND dán, 14 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 9 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.425 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Track vào pad | 26 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `198b087bd2572f4d…`, chạy 2026-12-02T11:06:11Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 395 mm2 (gợi ý 400). Ba khối xếp dọc: USB, AMS1117, AP2112K; một trunk +5V chạy dọc cạnh W.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.05, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.3 mm về E so với pad B5 để pad 1 cách tuyến VBUS trái 0.33 mm. |
| R1 | R_0603 5.1k | 7.45, 10.45 | -90° | CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2. |
| C1 | C_0805 10u | 2.6, 10.45 | 180° | Tụ bulk nằm ngang dưới pad VBUS trái: tâm pad 1 nằm trên tung độ y=10.45 của tuyến VBUS chui giữa các pad điện trở CC, lệch 0.5 mm về W so với pad VBUS để courtyard không chạm courtyard điện trở CC2; pad GND quay ra mép W. |
| D1 | TVS_0402 TVS 5V | 10.335, 9.6 | 0° | TVS ngay cạnh pad VBUS phải (khe 0.86 mm; tham chiếu IC ESD: 1.66–2.70 mm): anode nằm thẳng dưới trục chân vỏ connector. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 11.0, 16.1 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C2 | C_0805 10u | 5.1, 19.35 | -90° | Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm. |
| C3 | C_0805 22u | 5.1, 15.15 | 90° | Tụ ra: pad 1 cùng tung độ chân VOUT, pad GND cùng phía chân GND; khe 1.03 mm (tham chiếu 0.93): vừa chỗ cho via GND chung của chân GND và tụ ra. |
| C4 | C_0603 1u | 5.7, 22.825 | -90° | Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm (tham chiếu 0.98): vừa chỗ cho via GND chung của chân GND và tụ vào. |
| U2 | AP2112K-3.3 AP2112K-3.3 | 9.0, 23.0 | 0° | VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra. |
| C5 | C_0603 1u | 12.1, 22.825 | -90° | Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.8 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 0.91 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 1.3 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U1.3 | 1.03 mm | 2.0 / 4.0 mm | 2.75 mm |
| C3 | ldo_cap | U1.2 | 1.03 mm | 2.0 / 4.0 mm | 2.75 mm |
| C4 | ldo_cap | U2.1 | 1.03 mm | 2.0 / 4.0 mm | 2.16 mm |
| C5 | ldo_cap | U2.5 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo 0.3 mm nằm giữa khe 0.8 mm, rồi thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → z:R1.1` | Như CC2, đoạn chéo về phía W. |
| +5V | F.Cu | 0.4 | `J1.A9 → z:C1.1 → x=8.75 → ne 0.2 → J1.A4` | Pad VBUS trái thẳng xuống, một đoạn chéo 0.5 mm giữa khe 1.3 mm, vào pad tụ bulk từ phía trên đúng trục; đi XUYÊN QUA pad tụ, rời pad sang phải đúng trục rồi chui giữa hai pad của hai điện trở CC (khe 0.85 mm) sang pad VBUS phải: không via, không nhánh cụt vào tụ. |
| GND | via, không track | — | `R2.2 → x=6.25` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe 1.45 mm giữa hai pad; hai pad nối với via qua vùng đổ đồng, không track. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| +5V | F.Cu | 0.3 | `[8.95, 9.6] → D1.1` | Cathode vào tuyến VBUS, 0.9 mm, thẳng trục pad. |
| GND | via, không track | — | `D1.2 → n 0.9` | Anode TVS: via ngay phía trên pad (khe 0.28 mm), nằm giữa anode và chân vỏ của connector: dòng xung xuống mặt GND ngay tại TVS. |
| +3V3 | F.Cu | 0.8 | `C3.1 → U1.2#1 → U1.2#2` | Tụ ra -> chân VOUT -> tab; đoạn dưới thân cũng là đồng tản nhiệt. |
| GND | via, không track | — | `C2.2 → x=6.4` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U1.1 → w 1.5` | Chân GND của LDO: via nằm giữa đầu pad chân GND (khe 0.20 mm) và pad GND của tụ ra (khe 0.23 mm), một via cho cả hai. |
| +5V | F.Cu | 0.4 | `U2.1 → x=8.725 → se 0.275 → y=23.675 → sw 0.275 → U2.3` | EN nối VIN dưới thân SOT-23-5 (khe 0.95 mm) để không chắn chân GND khỏi tụ vào; mỗi đầu ra khỏi pad 0.2 mm thẳng (nửa bề rộng track) rồi mới vát. |
| GND | via, không track | — | `C4.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U2.2 → w 1.2` | Chân GND của LDO: via ngay ngoài đầu pad (khe 0.24 mm), giữa chân GND và pad GND của tụ vào (khe 0.21 mm): hai pad chung một đường xuống mặt GND. |
| +3V3_AUX | F.Cu | 0.5 | `U2.5 → C5.1` | VOUT thẳng vào tụ ra. |
| GND | via, không track | — | `C5.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.6 | `C1.1 → y=17.9 → se 0.5 → C2.1 → U1.3` | Nhánh vào AMS1117 qua pad tụ vào. |
| +5V | F.Cu | 0.5 | `[3.55, 17.9] → y=21.55 → se 0.5 → C4.1 → U2.1` | Trunk đi tiếp xuống AP2112K: mỗi LDO có tụ vào riêng trên nhánh của nó. |
| GND | via, không track | — | `C3.2 → n 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.26, CC1 ×1.05, CC2 ×1.05, +3V3 ×1.0, +3V3_AUX ×1.0.

- R_DETOUR trên +5V: tuyến nối hai pad VBUS vòng dưới điện trở CC, và trunk đi dọc cạnh W để cấp hai LDO.

## Chưa kiểm chứng

- Tuyến VBUS 0.4 mm chạy dưới thân hai điện trở CC (0603): qua DRC, chưa kiểm với quy định lắp ráp của nhà sản xuất.
- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Topology T15 không có connector ra cho hai rail 3V3.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
