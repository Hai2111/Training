# T15 dual_ldo_rails — thiết kế tham chiếu

> Hai rail 3V3 và 3V3_AUX tách decoupling

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 15.6 x 23.9 mm = 372.8 mm² (dataset gợi ý 400 mm²; tổng courtyard 215.0 mm²) |
| Track / via | 33 đoạn, 45.5 mm / 15 via ({'gnd': 15}) |
| Giao cắt ratsnest / HPWL | 0 / 67.9 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 2 |
| Nối đất (`refkit/ground.py`) | 14 pad GND dán, 14 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 15 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.325 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm; track 0.6 mm: khe nhỏ nhất 0.6 mm; track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 5/5 tụ, 1/1 TVS đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 11/11 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 6.2 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 22.02 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 15 via GND (9 cạnh pad GND, 3 via chắn, 3 via khâu) và 4 chân xuyên lỗ GND (5.1 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 2 pad có 0 via, 8 pad có 1 via, 4 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 56.2 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.54 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 9.9 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 81.9 mm track nguồn và cặp vi sai, 4.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 42.1 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 29 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `63a11667e6211516…`, chạy 2026-12-04T03:13:05Z; kèm luật riêng `board.kicad_dru` SHA256 `d4fc2686bc6f4ab9…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 373 mm2 (gợi ý 400). Ba khối xếp dọc: USB, AMS1117, AP2112K; một trunk +5V chạy thẳng dọc cạnh W và đi xuyên pad tụ vào của từng LDO.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.25, 10.65 | -90° | CC2: pad 1 quay lên; lệch 0.5 mm về E so với pad B5 để courtyard không chạm courtyard TVS, hạ 0.2 mm cho đoạn chéo 0.5 mm nằm trọn trong khe 0.93 mm. |
| R1 | R_0603 5.1k | 7.45, 10.65 | -90° | CC1: lệch 0.3 mm về W so với pad A5, cùng tung độ với điện trở CC2. |
| D1 | TVS_0402 TVS 5V | 3.565, 9.4 | 180° | TVS nằm ngang ngay dưới pad VBUS trái: cathode đúng trục pad VBUS (khe 0.66 mm), nằm TRÊN đường nguồn đi xuống; anode quay ra mép W, dưới chân vỏ connector. |
| C1 | C_0805 10u | 2.6, 11.35 | 180° | Tụ bulk nằm ngang ngay sau TVS: pad 1 lệch 0.5 mm về W so với cathode TVS (courtyard không chạm điện trở CC2), khe 0.90 mm vừa đủ cho đoạn chéo; pad GND quay ra mép W. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 8.7, 16.1 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C2 | C_0805 10u | 2.6, 18.4 | 180° | Tụ vào nằm ngang: pad 1 (phía E) nằm trên trunk nguồn đi dọc, cùng tung độ chân VIN (khe 0.50 mm); pad GND quay ra mép W. |
| C3 | C_0805 22u | 14.1, 15.15 | 90° | Tụ ra đứng ngay ngoài tab, giữa tab và tải: pad 1 cùng tung độ tâm tab (khe 0.53 mm; tham chiếu ngoài 0.93), pad GND quay lên. Courtyard cách courtyard SOT-223 0.02 mm. |
| C4 | C_0603 1u | 5.7, 21.425 | -90° | Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm (tham chiếu 0.98): vừa chỗ cho via GND chung của chân GND và tụ vào. |
| U2 | AP2112K-3.3 AP2112K-3.3 | 9.0, 21.6 | 0° | VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra. |
| C5 | C_0603 1u | 12.1, 21.425 | -90° | Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 1.01 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 1.01 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A9 | 0.66 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 2.21 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U1.3 | 0.5 mm | 2.0 / 4.0 mm | 2.0 mm |
| C3 | ldo_cap | U1.2 | 0.53 mm | 2.0 / 4.0 mm | 2.25 mm |
| C4 | ldo_cap | U2.1 | 1.03 mm | 2.0 / 4.0 mm | 2.16 mm |
| C5 | ldo_cap | U2.5 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.61 → x=8.02 → se 0.61 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. |
| +5V | F.Cu | 0.4 | `J1.A9 → D1.1 → z:C1.1` | Pad VBUS trái thẳng xuống, đi XUYÊN qua pad cathode của TVS (vào mép trên, ra mép dưới, đúng trục), một đoạn chéo 0.5 mm giữa khe 0.90 mm, rồi vào pad tụ bulk từ phía trên đúng trục: nguồn -> TVS -> tụ, không nhánh rẽ. Trunk của thiết kế rời pad tụ xuống dưới. |
| GND | via, không track | — | `D1.2 → w 0.9` | Anode TVS: via ngay ngoài đầu pad (khe 0.3 mm), thẳng dưới chân vỏ connector: dòng xung xuống mặt GND ngay tại TVS. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ bulk ngay phía trên pad GND, về phía chân vỏ connector. |
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo nằm giữa khe, rồi thẳng vào pad theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → z:R1.1` | Như CC2, đoạn chéo 0.3 mm về phía W. |
| GND | via, không track | — | `R2.2 → x=6.35` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe giữa hai pad; hai pad nối với via qua vùng đổ đồng, không track. |
| GND | via, không track | — | `C2.2 → n 1.25` | Via hồi của tụ vào ngay phía trên pad GND. |
| +3V3 | F.Cu | 0.8 | `U1.2#1 → U1.2#2 → C3.1` | Chân VOUT -> tab (đoạn dưới thân cũng là đồng tản nhiệt) -> pad tụ ra, một đường thẳng. Tải lấy nguồn từ pad tụ ra trở đi: nguồn -> tụ -> tải. |
| GND | via, không track | — | `C3.2 → n 1.05` | Via hồi của tụ ra ngay phía trên pad GND. |
| GND | via, không track | — | `U1.1 → n 1.25` | Chân GND của LDO: via ngay phía trên pad (khe 0.20 mm); phía W của chân là trunk nguồn đi dọc. |
| +5V | F.Cu | 0.4 | `U2.1 → x=8.725 → se 0.275 → y=22.275000000000002 → sw 0.275 → U2.3` | EN nối VIN dưới thân SOT-23-5 (khe 0.95 mm) để không chắn chân GND khỏi tụ vào; mỗi đầu ra khỏi pad 0.2 mm thẳng (nửa bề rộng track) rồi mới vát. |
| GND | via, không track | — | `C4.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U2.2 → w 1.18 → s 0.2` | Chân GND của LDO: via ngay ngoài đầu pad (khe 0.22 mm), giữa chân GND và pad GND của tụ vào (khe 0.21 mm): hai pad chung một đường xuống mặt GND. Via lệch 0.2 mm về S so với trục pad: đồng đổ lùi khỏi track VIN rộng 0.5 mm đúng 0.5 mm, via đứng đúng trục pad sẽ hở 0.1 mm vành ra ngoài đồng đổ. |
| +3V3_AUX | F.Cu | 0.5 | `U2.5 → C5.1` | VOUT thẳng vào tụ ra. |
| GND | via, không track | — | `C5.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.6 | `C1.1 → C2.1 → U1.3` | +5V rời pad tụ bulk thẳng xuống, vào pad tụ vào của AMS1117 từ phía trên đúng trục, rồi rời pad về E sang chân VIN. |
| +5V | F.Cu | 0.5 | `C2.1 → y=20.15 → se 0.5 → C4.1 → U2.1` | Trunk đi tiếp: rời pad tụ vào của AMS1117 qua mép dưới (trunk đi XUYÊN pad tụ), xuống AP2112K, vát 45° rồi vào pad tụ vào của nó từ phía W đúng trục, tiếp tới chân VIN. Mỗi LDO có tụ vào riêng nằm trên đường của nó. |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.27, CC1 ×1.05, CC2 ×1.07, +3V3 ×1.0, +3V3_AUX ×1.0.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân và đoạn sang tụ ra; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Topology T15 không có connector ra cho hai rail 3V3.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
