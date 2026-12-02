# T40 esp32_rs485 — thiết kế tham chiếu

> ESP32-S3 + SP3485 điều khiển DE/RE

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 96.4 · bố trí 96.8 · đi dây 96.2 |
| Board | 39.2 x 26.6 mm = 1042.7 mm² (dataset gợi ý 900 mm²; tổng courtyard 1602.3 mm²) |
| Track / via | 58 đoạn, 102.2 mm / 6 via ({'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 3 / 133.5 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `ebf05cdeb68f8214…`, chạy 2026-12-02T05:33:53Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 1043 mm2 (gợi ý 900). Khối RS-485 của T39 đặt phía W module, ngang hàng các chân IO17/IO18/IO8; header nguồn ở góc NW trên cạnh N.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 29.1, 6.75 | 0° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C2 | C_0603 100n | 18.5, 1.985 | 90° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C1 | C_0805 10u | 16.7, 1.81 | 90° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C3 | C_0603 1u | 18.5, 5.05 | -90° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R1 | R_0603 10k | 16.7, 5.1 | 90° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| J1 | HDR_2 3V3 | 13.9, 1.85 | -90° | Cạnh N, sát góc NW, xa anten nhất có thể trên cạnh này; chân 1 (+3V3) ở phía E, gần đường nguồn của module. |
| U2 | SP3485 SP3485EN | 14.1, 12.285 | 180° | Xoay 180°: cột chân 5-8 (GND, A, B, VCC) quay về connector bus, cột 1-4 (RO, RE#, DE, DI) quay về MCU. |
| J2 | JST_PH_3 RS485 | 3.4, 11.285 | -90° | Connector bus phía W; A ở trên, B ở dưới, đối xứng qua trục giữa chân A/B của IC. |
| R2 | R_0603 120 | 9.5, 12.285 | -90° | Điện trở đầu cuối 120R vắt ngang giữa A và B ngay sau chân IC. |
| R3 | R_0603 680 | 7.9, 10.46 | -90° | Bias A lên nguồn: pad 2 nằm trên đường A. |
| R4 | R_0603 680 | 7.9, 14.11 | -90° | Bias B xuống GND: đối xứng với bias A. |
| C4 | C_0603 100n | 11.5, 15.785 | 180° | Tụ 100n ngay dưới chân VCC (chân 8), khe 0.82 mm (tham chiếu 0.0–1.48); pad 1 quay về phía đường nguồn đi ra từ gầm chip. |
| D1 | TVS_0402 SM712-equiv | 6.3, 10.8 | 90° | TVS của A đứng ngay sau connector: cathode trên đường A, khe 1.7 mm; xung gặp TVS trước mọi linh kiện khác. |
| D2 | TVS_0402 SM712-equiv | 6.3, 13.77 | -90° | TVS của B, đối xứng. |
| SW1 | BTN_6x6 BOOT | 34.7, 23.25 | 0° | Cạnh S; pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | U1.2 | 0.62 mm | 1.5 / 3.0 mm | 1.85 mm |
| R1 | other | U1.3 | 2.43 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 0.62 mm | 3.0 / 6.0 mm |  |
| C4 | decoupling | U2.8 | 0.82 mm | 1.5 / 3.0 mm | 1.86 mm |
| D1 | esd | J2.1 | 1.7 mm | 2.0 / 4.0 mm |  |
| D2 | esd | J2.2 | 1.7 mm | 2.0 / 4.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `C1.1 → C2.1 → U1.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[15.2, 2.76] → [15.2, 5.525] → [15.6, 5.925] → R1.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U1.3 → d:C3.1 → R1.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. |
| GND | F.Cu | 0.3 | `C3.2 → [18.5, 6.85] → via` | Via GND của tụ EN. |
| GND | F.Cu | 0.4 | `C1.2 → s:C2.2 → s:U1.1` | Pad GND của hai tụ về thẳng chân 1 (GND) của module. |
| GND | F.Cu | 0.5 | `C1.2 → [15.4, 0.86] → via` | Via hồi của tụ 10u/100n. |
| +3V3 | F.Cu | 0.5 | `J1.1 → d:C1.1` | Chéo 0.9 mm xuống đường thẳng tụ 10u -> tụ 100n -> chân 3V3. |
| RS485_A | F.Cu | 0.3 | `U2.6 → x=9.690000000000001 → R2.1 → [9.325, 11.285] → R3.2 → D1.1 → J2.1` | A: chân 6 -> pad 120R -> pad bias -> (pad TVS) -> connector, một lớp, không via. Chân IC cách nhau 1.27 mm, chân connector 2.0 mm: chỗ lệch 0.365 mm dồn vào MỘT đoạn chéo 45° đi xuyên tâm pad của điện trở 120R, không chia thành hai bậc nhỏ. |
| RS485_B | F.Cu | 0.3 | `U2.7 → x=9.690000000000001 → R2.2 → [9.325, 13.285] → R4.1 → D2.1 → J2.2` | B: ảnh gương của A nên hai net dài bằng nhau. |
| GND | F.Cu | 0.3 | `D1.2 → n 0.9 → via` | Anode TVS của A xuống mặt GND. |
| GND | F.Cu | 0.3 | `D2.2 → s 0.68` | Anode TVS của B xuống thẳng track GND của connector. |
| +3V3 | F.Cu | 0.4 | `[13.4, 9.185] → y=15.385 → sw 0.4 → C4.1 → s:U2.8` | VCC nằm ở góc dưới phía bus: nhánh nguồn chui dưới thân SOIC (khe 3.0 mm) thay vì cắt ngang cặp A/B, ra khỏi gầm chip, vát 45° rồi vào pad tụ 100n từ phía E, gặp pad tụ TRƯỚC rồi mới lên chân VCC (1.6 mm). Vào ngang, ra dọc: không tạo góc nhọn tại pad tụ. |
| GND | F.Cu | 0.4 | `C4.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `U2.5 → x=10.100000000000001 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | F.Cu | 0.4 | `R4.2 → s:J2.3` | R bias về chân GND của connector bus. |
| +3V3 | F.Cu | 0.5 | `J1.1 → y=8.685 → sw 0.5 → x=8.350000000000001 → d:R3.1` | Nhánh +3V3 thứ hai từ header xuống thẳng khối RS-485: qua điểm rẽ vào VCC (dưới thân SOIC) rồi tới R bias. |
| RS485_TX | F.Cu | 0.25 | `U1.10 → [19.2, 12.92] → [18.8, 12.52] → [18.8, 10.88] → [18.3, 10.38] → U2.4` | IO17 ra W, lên 2.5 mm theo làn giữa hai linh kiện rồi vào chân DI. |
| RS485_RX | F.Cu | 0.25 | `U1.11 → U2.1` | IO18 thẳng hàng chân RO: 2 mm. |
| RS485_DE | F.Cu | 0.25 | `U1.12 → x=15.200000000000001 → nw 0.3 → y=11.95 → ne 0.3 → U2.3` | IO8 nằm dưới IO18 nhưng DE nằm trên RO: DE đi dưới chân RO rồi chui dưới thân SOIC vào đầu trong của pad (như T38), không via. |
| RS485_DE | F.Cu | 0.25 | `U2.2 → x=14.900000000000002` | RE# nối chữ T vào đoạn dọc của DE. |
| IO0 | F.Cu | 0.25 | `U1.27 → SW1.1#2 → SW1.1#1` | Thẳng xuống pad nút; rồi nối sang pad cùng số ở phía bên kia, dưới thân nút (hai pad 1 thông nhau trong nút nhưng DRC cần đồng). |
| GND | F.Cu | 0.4 | `SW1.2#1 → e 1.3 → via` | Via GND của nút BOOT, dưới thân nút. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.26, EN ×1.02, IO0 ×1.0, RS485_A ×1.02, RS485_B ×1.02, RS485_DE ×2.11, RS485_TX ×1.27, RS485_RX ×1.0.

Cặp vi sai RS485_A/RS485_B: 8.38 mm / 8.38 mm, lệch 0.0 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−3.21): C1 (decoupling) cách pad đích U1.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−2.17): C1 -> U1.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−1.68): net RS485_DE: track 12.3 mm so với cây ngắn nhất 5.8 mm (x2.11).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- R_DETOUR trên RS485_DE như T38.

## Chưa kiểm chứng

- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Header nguồn J1 nằm trên cạnh N cùng phía với anten (cách vùng cấm anten theo footprint nhưng chân header cao 8 mm ở gần anten): ảnh hưởng RF chưa đánh giá.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
