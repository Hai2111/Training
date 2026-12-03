# T41 i2c_header_pullups — thiết kế tham chiếu

> Header I2C 4 chân + pull-up 4.7k + decoupling

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 99.8 · bố trí 100.0 · đi dây 99.7 |
| Board | 14.0 x 11.9 mm = 166.6 mm² (dataset gợi ý 225 mm²; tổng courtyard 112.4 mm²) |
| Track / via | 12 đoạn, 39.5 mm / 1 via ({'gnd': 1}) |
| Giao cắt ratsnest / HPWL | 0 / 46.7 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 1 pad GND dán, 1 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 1 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.3 mm, xa nhất 0.3 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Track vào pad | 11 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `7161319dab706c16…`, chạy 2026-12-02T11:05:26Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 167 mm2 (gợi ý 225).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_4 MCU | 1.9, 2.2 | 0° | Cạnh W: +3V3, GND, SDA, SCL từ trên xuống. |
| C1 | C_0603 100n | 4.45, 2.975 | -90° | Tụ 100n trên đường +3V3 ngay sau header. |
| R1 | R_0603 4.7k | 6.0, 6.455 | -90° | Pull-up SDA: pad 2 nằm trên đường SDA. |
| R2 | R_0603 4.7k | 7.6, 7.28 | -90° | Pull-up SCL đặt vắt ngang đường SDA: SDA chui giữa hai pad, pad 2 xuống SCL. |
| J2 | JST_PH_4 I2C | 11.7, 3.28 | -90° | Cạnh E, cùng thứ tự chân; SDA thẳng hàng với chân 3 của J1. |

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.4 | `J1.1 → C1.1 → x=8.9 → se 1.08 → J2.1` | Trunk +3V3 dọc cạnh N; sau hai nhánh pull-up mới chéo 1.08 mm xuống hàng chân của JST, rồi 0.85 mm thẳng vào chân vuông theo trục pad. |
| +3V3 | F.Cu | 0.4 | `[6.0, 2.2] → R1.1` | Nhánh xuống pull-up SDA. |
| +3V3 | F.Cu | 0.4 | `[7.6, 2.2] → R2.1` | Nhánh xuống pull-up SCL. |
| I2C_SDA | F.Cu | 0.25 | `J1.3 → R1.2 → J2.3` | Thẳng; chui dưới thân R2. |
| I2C_SCL | F.Cu | 0.25 | `J1.4 → x=9.5 → ne 0.54 → J2.4` | Thẳng, chéo 0.54 mm (bước 2.54 mm bên này, 2.0 mm bên kia), rồi 0.8 mm thẳng vào chân. |
| I2C_SCL | F.Cu | 0.25 | `R2.2 → y=9.82` | Pull-up SCL xuống đường SCL. |
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.35, I2C_SDA ×1.0, I2C_SCL ×1.15.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.27): net +3V3: track 17.9 mm so với cây ngắn nhất 13.3 mm (x1.35).

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
