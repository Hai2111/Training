# T23 esp32s3_uart_header — thiết kế tham chiếu

> ESP32-S3 + header UART0 lập trình

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 91.8 · bố trí 94.4 · đi dây 89.7 |
| Board | 28.2 x 26.6 mm = 750.1 mm² (dataset gợi ý 225 mm²; tổng courtyard 1512.0 mm²) |
| Track / via | 29 đoạn, 89.0 mm / 5 via ({'gnd': 3, 'signal': 2}) |
| Giao cắt ratsnest / HPWL | 0 / 126.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 24 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `611050c1624851bc…`, chạy 2026-12-02T06:55:16Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 750 mm2 (gợi ý 15x15 không khả thi). Như T21, rộng thêm 0.8 mm ở cạnh E cho hai via của UART0.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | ESP32-S3-WROOM-1 ESP32-S3-WROOM-1-N8 | 17.3, 6.75 | 0° | Anten nhô ra ngoài mép board 6 mm (mép board trùng mép vùng cấm anten của footprint): không có đồng, linh kiện hay FR-4 dưới anten. |
| C2 | C_0603 100n | 6.7, 1.985 | 90° | Tụ 100n ngay ngoài chân 3V3: pad 1 cùng hàng chân 2 (khe 0.63 mm), pad GND cùng phía chân 1 (GND). |
| C1 | C_0805 10u | 4.9, 1.81 | 90° | Tụ 10u ở cột ngoài, pad 1 trên cùng đường thẳng nguồn -> 100n -> chân 3V3 (cách chân 2 2.4 mm). |
| C3 | C_0603 1u | 6.7, 5.05 | -90° | Tụ của EN ngay ngoài chân 3: pad 1 lệch chân EN 0.25 mm, khe 0.63 mm; pad GND quay ra xa chân 3V3. |
| R1 | R_0603 10k | 4.9, 5.1 | 90° | R kéo EN ở cột ngoài, lệch 0.05 mm so với tụ EN để pad 2 (EN) thẳng hàng tuyệt đối với pad 1 của tụ EN (pad 0603 của R và của C cách tâm khác nhau 0.05 mm). |
| J1 | HDR_4 PROG | 1.8, 2.76 | 0° | Cạnh W; +3V3 thẳng hàng chân 3V3 của module, rồi GND, TX, RX xuống dưới. |
| SW1 | BTN_6x6 BOOT | 22.9, 23.25 | 0° | Cạnh S; pad 1 bên phải nằm thẳng dưới chân IO0 (chân 27). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.2 | 2.18 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | U1.2 | 0.63 mm | 1.5 / 3.0 mm | 1.85 mm |
| R1 | other | U1.3 | 2.43 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 0.63 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `C1.1 → C2.1 → U1.2` | Nguồn gặp tụ 10u, rồi tụ 100n, rồi mới tới chân 3V3: một đường thẳng 3.7 mm, không via. |
| +3V3 | F.Cu | 0.4 | `[3.4, 2.76] → [3.4, 5.525] → [3.8, 5.925] → R1.1` | Nhánh sang R kéo EN tách ra trước tụ 10u và đi vòng ngoài cột linh kiện, không cắt net EN. |
| EN | F.Cu | 0.25 | `U1.3 → z:C3.1 → R1.2` | Chân EN -> pad tụ -> pad R kéo: 3.7 mm, không nhánh, không via. Thẳng ra khỏi pad module, một đoạn chéo 0.245 mm giữa khe 0.63 mm, thẳng vào pad tụ theo trục pad. |
| GND | F.Cu | 0.3 | `C3.2 → [6.7, 6.85] → via` | Via GND của tụ EN. |
| GND | F.Cu | 0.3 | `U1.1 → z:C2.2` | Chân 1 (GND) của module về pad GND của tụ 100n: thẳng ra khỏi pad, một đoạn chéo 0.28 mm giữa khe 0.63 mm (bước chân module 1.27 mm, bước pad 0603 1.55 mm), thẳng vào pad tụ theo trục pad. |
| GND | F.Cu | 0.25 | `C1.2 → z:C2.2` | Pad GND của tụ 10u sang pad GND của tụ 100n: đoạn chéo 0.35 mm nằm giữa khe 0.6 mm; 0.25 mm là bề rộng còn đủ 0.125 mm thẳng ở mỗi đầu (đường hồi chính của tụ 10u là via ngay cạnh pad). |
| GND | F.Cu | 0.5 | `C1.2 → [3.6, 0.86] → via` | Via hồi của tụ 10u/100n. |
| +3V3 | F.Cu | 0.5 | `J1.1 → C1.1` | Thẳng từ header tới pad tụ 10u. |
| UART0_TX | F.Cu | 0.25 | `U1.37 → [27.5, 5.3] → via → [13.3, 5.3] → [10.76, 7.84] → J1.3` | TXD0 ở cột chân E còn header ở cạnh W: một via ngay ngoài thân module, rồi B.Cu băng dưới module tới thẳng chân xuyên lỗ của header (không cần via thứ hai). |
| UART0_RX | F.Cu | 0.25 | `U1.36 → [27.5, 6.57] → via → [13.3, 6.57] → [9.49, 10.38] → J1.4` | RXD0 song song TXD0 trên B.Cu, cách 1.27 mm rồi 0.9 mm ở đoạn chéo; cả hai đi phía bắc pad GND giữa module để không cắt các via tản nhiệt. |
| IO0 | F.Cu | 0.25 | `U1.27 → SW1.1#2 → SW1.1#1` | Thẳng xuống pad nút; rồi nối sang pad cùng số ở phía bên kia, dưới thân nút (hai pad 1 thông nhau trong nút nhưng DRC cần đồng). |
| GND | F.Cu | 0.4 | `SW1.2#1 → e 1.3 → via` | Via GND của nút BOOT, dưới thân nút. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.13, EN ×1.02, IO0 ×1.0, UART0_TX ×1.16, UART0_RX ×1.17.

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−6): 2 via trên net tín hiệu, 0 via trên net nguồn.
- **P_SAT_GAP** (−5.63): C1 (decoupling) cách pad đích U1.2 2.18 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−3.25): C1 -> U1.3V3: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).

- Tụ 10u đứng ở cột ngoài, cách chân 3V3 2.2 mm (ngưỡng 'decoupling' 1.5 mm): chỗ sát chân dành cho tụ 100n và tụ EN; chấp nhận mất điểm P_SAT_GAP/R_DECOUPLE_PATH cho tụ 10u.
- Hai via tín hiệu (một cho TX, một cho RX): đi vòng quanh module trên F.Cu dài khoảng 70 mm và phải cắt đường IO0.
- Hai track B.Cu dài 17 mm cắt mặt GND dưới module theo hướng E-W; GND F.Cu dưới module và 12 via của pad giữa nối hai nửa.

## Chưa kiểm chứng

- Module ESP32-S3-WROOM-1: anten nhô khỏi mép board theo khuyến nghị bố trí của Espressif, nhưng chưa đo trở kháng/hiệu suất anten; 12 via tản nhiệt 0.2 mm của pad GND giữa là của footprint KiCad (quy tắc lỗ nhỏ nhất hạ xuống 0.2 mm cho riêng các board này).
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
