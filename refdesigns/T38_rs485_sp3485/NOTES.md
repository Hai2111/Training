# T38 rs485_sp3485 — thiết kế tham chiếu

> SP3485 + termination 120R + bias 680R

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.9 · bố trí 100.0 · đi dây 98.0 |
| Board | 21.5 x 13.9 mm = 298.9 mm² (dataset gợi ý 225 mm²; tổng courtyard 153.3 mm²) |
| Track / via | 31 đoạn, 65.4 mm / 2 via ({'gnd': 2}) |
| Giao cắt ratsnest / HPWL | 4 / 77.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `3c505c778773ef95…`, chạy 2026-12-02T05:35:19Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 299 mm2 (gợi ý 225 nhưng header 1x5 dài 13.8 mm quyết định chiều cao). Bus ra cạnh W, MCU ở cạnh E, IC ở giữa.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | SP3485 SP3485EN | 12.6, 6.4 | 180° | Xoay 180°: cột chân 5-8 (GND, A, B, VCC) quay về connector bus, cột 1-4 (RO, RE#, DE, DI) quay về header MCU. |
| J2 | JST_PH_3 RS485 | 3.4, 5.4 | -90° | Cạnh W; A (chân 1) ở trên, B ở dưới, đối xứng qua trục giữa chân A/B của IC (y=6.4) để cặp vi sai dài bằng nhau. |
| R1 | R_0603 120 | 8.0, 6.4 | -90° | Điện trở đầu cuối 120R vắt ngang giữa A và B, ngay sau chân IC; hai đường A/B đi qua hai pad của nó. |
| R2 | R_0603 680 | 6.4, 4.575 | -90° | Bias A lên +3V3: pad 2 nằm trên đường A, pad 1 quay lên phía trunk +3V3. |
| R3 | R_0603 680 | 6.4, 8.225 | -90° | Bias B xuống GND: đối xứng với R2 qua trục cặp. |
| C1 | C_0603 100n | 10.0, 9.9 | 180° | Tụ 100n ngay dưới chân VCC (chân 8), khe 0.82 mm (tham chiếu MAX3485/SP3485: 0.0–1.48); pad 1 quay về phía đường nguồn đi ra từ gầm chip. |
| J1 | HDR_5 MCU | 19.6, 1.955 | 0° | Cạnh E. Thứ tự +3V3, TX, RX, DE, GND từ trên xuống; TX thẳng hàng với chân DI. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 0.82 mm | 1.5 / 3.0 mm | 1.86 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| RS485_A | F.Cu | 0.3 | `U1.6 → x=8.19 → R1.1 → [7.825, 5.4] → R2.2 → J2.1` | A: chân 6 -> pad R1 -> pad R2 -> connector, một lớp, không via. Chỗ lệch 0.365 mm giữa bước chân IC (1.27) và bước chân connector (2.0) dồn vào một đoạn chéo 45° đi xuyên tâm pad 120R. |
| RS485_B | F.Cu | 0.3 | `U1.7 → x=8.19 → R1.2 → [7.825, 7.4] → R3.1 → J2.2` | B: ảnh gương của A qua y=6.4 nên hai net dài bằng nhau. |
| +3V3 | F.Cu | 0.5 | `J1.1 → sw 1.345 → x=6.85 → d:R2.1` | Trunk +3V3 dọc cạnh N tới R bias. |
| +3V3 | F.Cu | 0.4 | `[11.9, 3.3] → y=9.5 → sw 0.4 → C1.1 → s:U1.8` | VCC nằm ở góc dưới phía bus: nhánh +3V3 chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, gặp pad tụ 100n TRƯỚC rồi mới lên chân VCC (1.6 mm). Nhánh vát 45° rồi vào pad tụ từ phía E (vào ngang, ra dọc), không tạo góc nhọn tại pad tụ. |
| GND | F.Cu | 0.4 | `C1.2 → s 1.05 → via` | Via hồi của tụ. |
| GND | F.Cu | 0.4 | `U1.5 → x=8.6 → via` | Chân GND của IC xuống mặt B.Cu ngay cạnh pad. |
| GND | F.Cu | 0.4 | `R3.2 → s:J2.3` | R bias về chân GND của connector bus. |
| RS485_TX | F.Cu | 0.25 | `J1.2 → U1.4` | Thẳng. |
| RS485_RX | F.Cu | 0.25 | `J1.3 → d:U1.1` | Chéo trước rồi thẳng vào chân RO để tránh góc pad RE#. |
| RS485_DE | F.Cu | 0.25 | `J1.4 → x=13.7 → nw 0.3 → y=6.065 → ne 0.3 → U1.3` | DE/RE# nằm giữa DI và RO còn chân DE của header nằm dưới RX: đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad, thay cho một via. |
| RS485_DE | F.Cu | 0.25 | `U1.2 → x=13.4` | RE# nối chữ T vào đoạn dọc của DE. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu không có track tín hiệu nên là mặt hồi liền. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.23, RS485_A ×1.02, RS485_B ×1.02, RS485_DE ×2.01, RS485_TX ×1.0, RS485_RX ×1.07.

Cặp vi sai RS485_A/RS485_B: 6.88 mm / 6.88 mm, lệch 0.0 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−1.98): net RS485_DE: track 13.0 mm so với cây ngắn nhất 6.5 mm (x2.01).

- R_DETOUR trên RS485_DE: chân DE/RE# nằm giữa DI và RO trong khi chân DE của header nằm dưới RX; track đi vòng dưới chân RO rồi chui dưới thân SOIC thay cho một via.
- 4 giao cắt ratsnest là do thứ tự chân của header J1 và R bias A kéo lên +3V3 ở phía đối diện chân VCC; cả bốn được giải bằng hai tuyến dưới thân SOIC, không via.

## Chưa kiểm chứng

- Tuyến +3V3 và DE chạy dưới thân SOIC-8: hợp lệ về DRC; +3V3 tới chân VCC trước rồi mới tới tụ 100n (cách 2.0 mm đồng).
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
