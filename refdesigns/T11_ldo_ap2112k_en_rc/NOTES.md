# T11 ldo_ap2112k_en_rc — thiết kế tham chiếu

> AP2112K có trễ EN bằng RC

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 12.5 x 7.5 mm = 93.8 mm² (dataset gợi ý 225 mm²; tổng courtyard 51.2 mm²) |
| Track / via | 10 đoạn, 15.1 mm / 6 via ({'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 0 / 26.2 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 4 pad GND dán, 4 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 6 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.3 mm, xa nhất 0.3 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 2/2 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 6 via GND (4 cạnh pad GND, 1 via chắn, 1 via khâu) và 1 chân xuyên lỗ GND (7.47 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 3 pad có 1 via, 1 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 5.2 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 2.64 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 4.3 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 23.0 mm track nguồn và cặp vi sai, 0.2 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 20.7 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 11 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `7ab8c4cec0ddaf97…`, chạy 2026-12-04T03:11:32Z; kèm luật riêng `board.kicad_dru` SHA256 `59f94116bc82336e…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 94 mm2 (gợi ý 225). T10 cộng hàng RC của EN phía dưới.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 5V | 1.9, 2.55 | 0° | Cạnh W; chân 1 cùng tung độ chân VIN. |
| C1 | C_0603 1u | 4.7, 3.325 | -90° | Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm (tham chiếu 0.98): vừa chỗ cho via GND chung của chân GND và tụ vào. |
| U1 | AP2112K-3.3 AP2112K-3.3 | 8.0, 3.5 | 0° | VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra. |
| C2 | C_0603 1u | 11.1, 3.325 | -90° | Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66). |
| R1 | R_0603 100k | 5.2, 6.4 | 0° | R nạp EN: pad 2 quay về nút EN; sát courtyard của header (khe 0.05 mm) nên không dịch về W được nữa. |
| C3 | C_0603 1u | 8.2, 6.4 | 0° | Tụ trễ EN: pad 1 chếch dưới chân EN (lệch 0.56 mm về E, khe 1.18 mm). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | ldo_cap | U1.1 | 1.03 mm | 2.0 / 4.0 mm | 2.16 mm |
| C2 | ldo_cap | U1.5 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |
| R1 | other | U1.3 | 1.18 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 1.18 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U1.2 → w 1.18 → s 0.2` | Chân GND của LDO: via ngay ngoài đầu pad (khe 0.22 mm), giữa chân GND và pad GND của tụ vào (khe 0.21 mm): hai pad chung một đường xuống mặt GND. Via lệch 0.2 mm về S so với trục pad: đồng đổ lùi khỏi track VIN rộng 0.5 mm đúng 0.5 mm, via đứng đúng trục pad sẽ hở 0.1 mm vành ra ngoài đồng đổ. |
| +3V3 | F.Cu | 0.5 | `U1.5 → C2.1` | VOUT thẳng vào tụ ra. |
| GND | via, không track | — | `C2.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.5 | `J1.1 → C1.1 → U1.1` | Header -> pad tụ -> VIN. |
| +5V | F.Cu | 0.4 | `[3.5, 2.55] → y=6.15 → se 0.25 → R1.1` | Nhánh xuống R nạp EN, đi giữa chân GND của header (khe 0.55 mm) và tụ vào (khe 0.525 mm; via GND của tụ 0.7 mm), vát 45° rồi vào pad từ phía W theo trục pad (0.23 mm thẳng trước mép pad). Trước đợt hai của lần soát thứ tám nó đứng lệch về phía header: 0.45 mm tới chân GND, 0.625 mm tới tụ. |
| EN_LDO | F.Cu | 0.25 | `R1.2 → C3.1` | Nút EN: R và C nối thẳng theo trục hai pad. |
| EN_LDO | F.Cu | 0.25 | `U1.3 → z:C3.1` | Chân EN xuống pad tụ: thẳng ra khỏi pad chân IC, một đoạn chéo 0.56 mm giữa khe 1.18 mm, thẳng vào pad tụ từ phía trên theo trục pad. Nút EN nằm trong pad tụ, không có chữ T sát mép pad. |
| GND | via, không track | — | `C3.2 → e 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.08, +3V3 ×1.0, EN_LDO ×1.04.

## Chưa kiểm chứng

- Topology T11 không có connector ra cho +3V3.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
