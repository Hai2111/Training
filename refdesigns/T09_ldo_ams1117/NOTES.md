# T09 ldo_ams1117 — thiết kế tham chiếu

> AMS1117 5V->3V3 với tụ vào/ra

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 17.55 x 9.4 mm = 165.0 mm² (dataset gợi ý 100 mm²; tổng courtyard 98.2 mm²) |
| Track / via | 4 đoạn, 14.2 mm / 7 via ({'gnd': 7}) |
| Giao cắt ratsnest / HPWL | 0 / 34.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 1 |
| Nối đất (`refkit/ground.py`) | 3 pad GND dán, 3 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 7 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.275 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.8 mm: khe nhỏ nhất 0.8 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 2/2 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 1.18 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 6.02 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 7 via GND (3 cạnh pad GND, 2 via chắn, 2 via khâu) và 1 chân xuyên lỗ GND (4.85 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 3 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 23.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.06 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 12.2 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 28.3 mm track nguồn và cặp vi sai, 2.1 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 16.4 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 8 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `dd152dec501db11a…`, chạy 2026-12-04T03:20:48Z; kèm luật riêng `board.kicad_dru` SHA256 `cd123ae4768f6ea3…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: Gợi ý 10x10 không khả thi: tổng courtyard 98–102 mm2 trên 100 mm2 board. 17.55x9.4 giữ được 0.5 mm quanh courtyard; dài hơn bản trước 2.2 mm vì tụ ra chuyển sang phía tab, nơi tải sẽ lấy nguồn.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 5V | 1.9, 6.4 | 180° | Cạnh W, xoay 180° để +5V (chân 1) ở dưới, GND (chân 2) ở trên: trùng thứ tự VIN dưới / GND trên của ba chân SOT-223. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 10.65, 4.1 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C1 | C_0805 10u | 4.75, 7.35 | -90° | Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm. |
| C2 | C_0805 22u | 16.05, 3.15 | 90° | Tụ ra đứng ngay ngoài tab, giữa tab và tải: pad 1 cùng tung độ tâm tab (khe 0.53 mm; tham chiếu ngoài 0.93), pad GND quay lên. Courtyard cách courtyard SOT-223 0.02 mm. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | ldo_cap | U1.3 | 1.03 mm | 2.0 / 4.0 mm | 2.75 mm |
| C2 | ldo_cap | U1.2 | 0.53 mm | 2.0 / 4.0 mm | 2.25 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| GND | via, không track | — | `C1.2 → x=6.050000000000001` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.8 | `U1.2#1 → U1.2#2 → C2.1` | Chân VOUT -> tab (đoạn dưới thân cũng là đồng tản nhiệt) -> pad tụ ra, một đường thẳng. Tải lấy nguồn từ pad tụ ra trở đi: nguồn -> tụ -> tải. |
| GND | via, không track | — | `C2.2 → n 1.05` | Via hồi của tụ ra ngay phía trên pad GND. |
| GND | via, không track | — | `U1.1 → w 1.5` | Chân GND của LDO: via ngay ngoài đầu pad (khe 0.20 mm). |
| +5V | F.Cu | 0.8 | `J1.1 → C1.1 → U1.3` | Đường vào thẳng, 0.8 mm (IPC-2221: ~2 A ở 10 °C, lớp ngoài 35 µm): chân header -> pad tụ vào -> chân VIN. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.8 mm | 2.03 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.0, +3V3 ×1.0.

## Chưa kiểm chứng

- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân và đoạn sang tụ ra; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Topology T09 không có connector cho +3V3: rail ra chỉ nối tới tụ C2.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
