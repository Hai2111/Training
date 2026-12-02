# T39 rs485_tvs — thiết kế tham chiếu

> SP3485 + TVS trên A/B

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 98.9 · bố trí 100.0 · đi dây 98.0 |
| Board | 23.0 x 13.9 mm = 319.7 mm² (dataset gợi ý 400 mm²; tổng courtyard 156.8 mm²) |
| Track / via | 35 đoạn, 71.4 mm / 3 via ({'gnd': 3}) |
| Giao cắt ratsnest / HPWL | 4 / 82.4 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `bb13dd954639a9a4…`, chạy 2026-12-02T05:33:12Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 320 mm2 (gợi ý 400). T38 kéo dài 1.5 mm về W cho hai TVS.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | SP3485 SP3485EN | 14.1, 6.4 | 180° | Xoay 180°: cột chân 5-8 (GND, A, B, VCC) quay về connector bus, cột 1-4 (RO, RE#, DE, DI) quay về MCU. |
| J2 | JST_PH_3 RS485 | 3.4, 5.4 | -90° | Connector bus phía W; A ở trên, B ở dưới, đối xứng qua trục giữa chân A/B của IC. |
| R1 | R_0603 120 | 9.5, 6.4 | -90° | Điện trở đầu cuối 120R vắt ngang giữa A và B ngay sau chân IC. |
| R2 | R_0603 680 | 7.9, 4.575 | -90° | Bias A lên nguồn: pad 2 nằm trên đường A. |
| R3 | R_0603 680 | 7.9, 8.225 | -90° | Bias B xuống GND: đối xứng với bias A. |
| C1 | C_0603 100n | 11.5, 9.9 | 180° | Tụ 100n ngay dưới chân VCC (chân 8), khe 0.82 mm (tham chiếu 0.0–1.48); pad 1 quay về phía đường nguồn đi ra từ gầm chip. |
| D1 | TVS_0402 SM712-equiv | 6.3, 4.915 | 90° | TVS của A đứng ngay sau connector: cathode trên đường A, khe 1.7 mm; xung gặp TVS trước mọi linh kiện khác. |
| D2 | TVS_0402 SM712-equiv | 6.3, 7.885 | -90° | TVS của B, đối xứng. |
| J1 | HDR_5 MCU | 21.1, 1.955 | 0° | Cạnh E. Thứ tự +3V3, TX, RX, DE, GND từ trên xuống; chân 2 (TX) đúng tung độ chân DI. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 0.82 mm | 1.5 / 3.0 mm | 1.86 mm |
| D1 | esd | J2.1 | 1.7 mm | 2.0 / 4.0 mm |  |
| D2 | esd | J2.2 | 1.7 mm | 2.0 / 4.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| RS485_A | F.Cu | 0.3 | `U1.6 → x=9.69 → R1.1 → [9.325, 5.4] → R2.2 → D1.1 → J2.1` | A: chân 6 -> pad 120R -> pad bias -> (pad TVS) -> connector, một lớp, không via. Chân IC cách nhau 1.27 mm, chân connector 2.0 mm: chỗ lệch 0.365 mm dồn vào MỘT đoạn chéo 45° đi xuyên tâm pad của điện trở 120R, không chia thành hai bậc nhỏ. |
| RS485_B | F.Cu | 0.3 | `U1.7 → x=9.69 → R1.2 → [9.325, 7.4] → R3.1 → D2.1 → J2.2` | B: ảnh gương của A nên hai net dài bằng nhau. |
| GND | F.Cu | 0.3 | `D1.2 → n 0.9 → via` | Anode TVS của A xuống mặt GND. |
| GND | F.Cu | 0.3 | `D2.2 → s 0.68` | Anode TVS của B xuống thẳng track GND của connector. |
| +3V3 | F.Cu | 0.4 | `[13.4, 3.3] → y=9.5 → sw 0.4 → C1.1 → s:U1.8` | VCC nằm ở góc dưới phía bus: nhánh nguồn chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, vát 45° rồi vào pad tụ 100n từ phía E, gặp pad tụ TRƯỚC rồi mới lên chân VCC (1.6 mm). Vào ngang, ra dọc: không tạo góc nhọn tại pad tụ. |
| GND | F.Cu | 0.4 | `C1.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `U1.5 → x=10.1 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `R3.2 → s:J2.3` | R bias về chân GND của connector bus. |
| +3V3 | F.Cu | 0.5 | `J1.1 → sw 1.345 → x=8.35 → d:R2.1` | Trunk +3V3 dọc cạnh N tới R bias. |
| RS485_TX | F.Cu | 0.25 | `J1.2 → U1.4` | Thẳng. |
| RS485_RX | F.Cu | 0.25 | `J1.3 → d:U1.1` | Chéo trước rồi thẳng vào chân RO. |
| RS485_DE | F.Cu | 0.25 | `J1.4 → x=15.2 → nw 0.3 → y=6.065 → ne 0.3 → U1.3` | DE đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad, thay cho một via. |
| RS485_DE | F.Cu | 0.25 | `U1.2 → x=14.9` | RE# nối chữ T vào đoạn dọc của DE. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.23, RS485_A ×1.02, RS485_B ×1.02, RS485_DE ×2.01, RS485_TX ×1.0, RS485_RX ×1.07.

Cặp vi sai RS485_A/RS485_B: 8.38 mm / 8.38 mm, lệch 0.0 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−1.98): net RS485_DE: track 13.0 mm so với cây ngắn nhất 6.5 mm (x2.01).

- R_DETOUR trên RS485_DE như T38.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
