# T38 rs485_sp3485 — thiết kế tham chiếu

> SP3485 + termination 120R + bias 680R

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.8 · bố trí 100.0 · đi dây 97.8 |
| Board | 22.75 x 13.9 mm = 316.2 mm² (dataset gợi ý 225 mm²; tổng courtyard 153.3 mm²) |
| Track / via | 26 đoạn, 68.0 mm / 17 via ({'gnd': 17}) |
| Giao cắt ratsnest / HPWL | 4 / 84.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 2 |
| Nối đất (`refkit/ground.py`) | 3 pad GND dán, 3 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 17 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.25 mm, xa nhất 0.275 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.3 mm: khe nhỏ nhất 0.3 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm; track 0.5 mm: khe nhỏ nhất 0.5 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 20.3 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 33.26 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 17 via GND (3 cạnh pad GND, 10 via chắn, 4 via khâu) và 2 chân xuyên lỗ GND (6.01 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 3 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 48.0 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.12 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 6.1 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 90.9 mm track nguồn và cặp vi sai, 23.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 65.8 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 19 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `b56f933f399de4a9…`, chạy 2026-12-04T03:21:42Z; kèm luật riêng `board.kicad_dru` SHA256 `4f0dfebd33ed2ab2…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 316 mm2 (gợi ý 225 nhưng header 1x5 dài 13.8 mm quyết định chiều cao). Bus ra cạnh W, MCU ở cạnh E, IC ở giữa.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | SP3485 SP3485EN | 13.85, 6.4 | 180° | Xoay 180°: cột chân 5-8 (GND, A, B, VCC) quay về connector bus, cột 1-4 (RO, RE#, DE, DI) quay về MCU. |
| J2 | JST_PH_3 RS485 | 3.4, 5.4 | -90° | Connector bus phía W; A ở trên, B ở dưới, đối xứng qua trục giữa chân A/B của IC. |
| R1 | R_0603 120 | 8.6, 6.4 | 0° | Điện trở đầu cuối 120R nằm ngang GIỮA hai đường A và B ngay sau chân IC (khe 1.3 mm): pad 1 nối lên đường A, pad 2 nối xuống đường B, mỗi nhánh thẳng 1.0 mm vào đúng trục pad. |
| R2 | R_0603 680 | 6.35, 4.575 | -90° | Bias A lên nguồn: pad 2 nằm trên đường A. |
| R3 | R_0603 680 | 6.35, 8.225 | -90° | Bias B xuống GND: đối xứng với bias A. |
| C1 | C_0603 100n | 10.6, 9.9 | 180° | Tụ 100n ngay dưới chân VCC (chân 8): pad 1 nằm thẳng dưới tâm pad chân 8, khe 0.82 mm (tham chiếu 0.0–1.48); đường nguồn đi ra từ gầm chip vào pad 1 từ phía E. |
| J1 | HDR_5 MCU | 20.85, 1.955 | 0° | Cạnh E. Thứ tự +3V3, TX, RX, DE, GND từ trên xuống; TX thẳng hàng với chân DI. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 0.82 mm | 1.5 / 3.0 mm | 1.6 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| RS485_A | F.Cu | 0.3 | `U1.6 → x=10.2 → nw 0.365 → R2.2 → J2.1` | A: chân 6 -> 0.2 mm thẳng -> một đoạn chéo 0.365 mm -> thẳng xuyên qua pad bias -> (pad TVS) -> connector, một lớp, không via. Mọi pad trên đường đều được cắt vuông góc, đúng trục. |
| RS485_B | F.Cu | 0.3 | `U1.7 → x=10.2 → sw 0.365 → R3.1 → J2.2` | B: ảnh gương của A nên hai net dài bằng nhau. |
| RS485_A | F.Cu | 0.3 | `[7.775, 5.4] → R1.1` | Nhánh 1.0 mm từ đường A xuống pad 1 của 120R, vào pad từ phía trên theo trục pad. |
| RS485_B | F.Cu | 0.3 | `[9.425, 7.4] → R1.2` | Nhánh 1.0 mm từ đường B lên pad 2 của 120R, vào pad từ phía dưới theo trục pad. |
| GND | via, không track | — | `R3.2 → s 0.95` | Pad GND của R bias B: via ngay dưới pad (khe 0.25 mm). |
| +3V3 | F.Cu | 0.4 | `[13.15, 1.955] → y=9.5 → sw 0.4 → C1.1 → U1.8` | VCC nằm ở góc dưới phía bus: nhánh nguồn chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, vát 45° rồi vào pad tụ 100n từ phía E theo trục pad, gặp pad tụ TRƯỚC rồi mới lên thẳng tâm pad chân VCC (1.6 mm). Vào ngang, ra dọc: không tạo góc nhọn tại pad tụ. |
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `U1.5 → x=9.85` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.5 | `J1.1 → x=6.6499999999999995 → sw 0.3 → R2.1` | Trunk +3V3 rời chân vuông của header theo trục pad, chạy thẳng dọc cạnh N, vát 45° rồi xuống pad 1 của R bias từ phía trên theo trục pad. |
| RS485_TX | F.Cu | 0.25 | `J1.2 → U1.4` | Thẳng. |
| RS485_RX | F.Cu | 0.25 | `J1.3 → d:U1.1` | Chéo trước rồi thẳng vào chân RO để tránh góc pad RE#. |
| RS485_DE | F.Cu | 0.25 | `J1.4 → x=14.95 → nw 0.3 → y=6.065 → ne 0.3 → U1.3` | DE/RE# nằm giữa DI và RO còn chân DE của header nằm dưới RX: đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad, thay cho một via. |
| RS485_DE | F.Cu | 0.25 | `U1.2 → x=14.65` | RE# nối chữ T vào đoạn dọc của DE. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.37, RS485_A ×1.09, RS485_B ×1.11, RS485_DE ×2.01, RS485_TX ×1.0, RS485_RX ×1.07.

Cặp vi sai RS485_A/RS485_B: 9.13 mm / 9.13 mm, lệch 0.0 mm (1 mm ≈ 6 ps trên FR-4; SP3485 chạy tối đa 10 Mbit/s, bit 100 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net không có đoạn nào đi cặp với khe ≤ 0.3 mm (phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). KiCad không coi hai net này là cặp vi sai (tên không có hậu tố +/− hay P/N), nên công cụ Route Differential Pair và các ràng buộc diff_pair_* của KiCad không áp dụng cho chúng.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−1.98): net RS485_DE: track 13.0 mm so với cây ngắn nhất 6.5 mm (x2.01).
- **R_DETOUR** (−0.21): net +3V3: track 27.2 mm so với cây ngắn nhất 19.8 mm (x1.37).

- RS485_A/RS485_B không đi sát nhau như một cặp: hai đường song song, khe 1.7 mm, hai bên điện trở đầu cuối 120R nằm ngang giữa chúng (connector bước 2.0 mm, chân IC bước 1.27 mm); chúng là ảnh gương của nhau nên lệch chiều dài 0.00 mm. KiCad không coi hai net này là cặp vi sai vì tên không có hậu tố P/N hay +/-.
- R_DETOUR trên RS485_DE: chân DE/RE# nằm giữa DI và RO trong khi chân DE của header nằm dưới RX; track đi vòng dưới chân RO rồi chui dưới thân SOIC thay cho một via.
- Các giao cắt ratsnest là do thứ tự chân của header J1 và R bias A kéo lên +3V3 ở phía đối diện chân VCC; tất cả được giải bằng hai tuyến dưới thân SOIC, không via.

## Chưa kiểm chứng

- Tuyến +3V3 và DE chạy dưới thân SOIC-8: hợp lệ về DRC; chưa kiểm ghép nhiễu giữa nhánh nguồn và cặp A/B.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
