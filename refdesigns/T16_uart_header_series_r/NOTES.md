# T16 uart_header_series_r — thiết kế tham chiếu

> Header UART + điện trở nối tiếp bảo vệ TX/RX

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 13.4 x 9.3 mm = 124.6 mm² (dataset gợi ý 100 mm²; tổng courtyard 88.1 mm²) |
| Track / via | 9 đoạn, 21.1 mm / 0 via ({}) |
| Giao cắt ratsnest / HPWL | 0 / 21.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 8 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `327f6e7835334a07…`, chạy 2026-12-02T06:21:46Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 125 mm2 (gợi ý 100: không chứa nổi JST 3 chân + header 3 chân).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | JST_PH_3 UART | 3.5, 2.7 | -90° | Cạnh W (phía ngoài). |
| R1 | R_0603 100 | 7.3, 4.7 | 0° | R nối tiếp TX thẳng hàng với chân 2 của J1; khe 1.7 mm. |
| R2 | R_0603 100 | 7.3, 6.7 | 0° | R nối tiếp RX thẳng hàng với chân 3. |
| J2 | HDR_3 MCU | 11.5, 2.16 | 0° | Cạnh E (phía MCU), cùng thứ tự GND/TX/RX; chân 2 (bước 2.54 mm) đặt đúng tung độ chân 2 của J1 (bước 2.0 mm) để TX là một đoạn thẳng. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | other | J1.2 | 1.7 mm | 3.0 / 6.0 mm |  |
| R2 | other | J1.3 | 1.7 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| UART_TX_EXT | F.Cu | 0.25 | `J1.2 → R1.1` | Thẳng. |
| UART_TX | F.Cu | 0.25 | `R1.2 → J2.2` | Thẳng. |
| UART_RX_EXT | F.Cu | 0.25 | `J1.3 → R2.1` | Thẳng. |
| UART_RX | F.Cu | 0.25 | `R2.2 → z:J2.3` | Thẳng, một đoạn chéo 0.54 mm giữa khe, thẳng vào chân header (bước 2.0 mm bên này, 2.54 mm bên kia). |
| GND | F.Cu | 0.5 | `J1.1 → z:J2.1` | GND đi kèm hai tín hiệu; đoạn chéo 0.54 mm nằm giữa hai connector, vào chân vuông của header theo trục pad. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: UART_TX_EXT ×1.0, UART_TX ×1.0, UART_RX_EXT ×1.0, UART_RX ×1.05.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
