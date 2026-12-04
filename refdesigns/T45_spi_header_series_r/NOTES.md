# T45 spi_header_series_r — thiết kế tham chiếu

> Header SPI 6 chân, 33R nối tiếp SCK/MOSI gần nguồn phát

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 10.4 x 16.9 mm = 175.8 mm² (dataset gợi ý 100 mm²; tổng courtyard 123.6 mm²) |
| Track / via | 7 đoạn, 29.7 mm / 3 via ({'gnd': 3}) |
| Giao cắt ratsnest / HPWL | 0 / 36.3 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: không có |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 5.4 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 14.93 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 3 via GND (0 cạnh pad GND, 2 via chắn, 1 via khâu) và 2 chân xuyên lỗ GND (2.84 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: không có pad GND dán (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 11.2 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.08 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 32.4 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 13.2 mm track nguồn và cặp vi sai, 4.9 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 11.4 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 6 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `358d141f2d0b1719…`, chạy 2026-12-04T03:12:25Z; kèm luật riêng `board.kicad_dru` SHA256 `560780e3fc70776a…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 176 mm2; gợi ý 10x10 ngắn hơn header 1x6 (16.3 mm).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_6 MCU | 1.9, 2.2 | 0° | Cạnh W (phía MCU, nguồn phát). |
| R1 | R_0603 33 | 5.2, 7.28 | 0° | 33R của SCK sát chân phát; khe 1.23 mm. |
| R2 | R_0603 33 | 5.2, 9.82 | 0° | 33R của MOSI sát chân phát. |
| J2 | HDR_6 DEV | 8.5, 2.2 | 0° | Cạnh E, cùng hàng với J1. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | other | J1.3 | 1.23 mm | 3.0 / 6.0 mm |  |
| R2 | other | J1.4 | 1.23 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.5 | `J1.1 → J2.1` | Thẳng. |
| SPI_SCK_SRC | F.Cu | 0.25 | `J1.3 → R1.1` | Thẳng. |
| SPI_SCK | F.Cu | 0.25 | `R1.2 → J2.3` | Thẳng. |
| SPI_MOSI_SRC | F.Cu | 0.25 | `J1.4 → R2.1` | Thẳng. |
| SPI_MOSI | F.Cu | 0.25 | `R2.2 → J2.4` | Thẳng. |
| SPI_MISO | F.Cu | 0.25 | `J1.5 → J2.5` | Thẳng. |
| SPI_CS | F.Cu | 0.25 | `J1.6 → J2.6` | Thẳng. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.5 mm | 1.45 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.0, SPI_MISO ×1.0, SPI_CS ×1.0, SPI_SCK_SRC ×1.0, SPI_SCK ×1.0, SPI_MOSI_SRC ×1.0, SPI_MOSI ×1.0.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
