# T12 ldo_ams1117_power_led — thiết kế tham chiếu

> AMS1117 + LED báo nguồn

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 22.25 x 9.4 mm = 209.2 mm² (dataset gợi ý 225 mm²; tổng courtyard 106.9 mm²) |
| Track / via | 13 đoạn, 26.9 mm / 2 via ({'gnd': 2}) |
| Giao cắt ratsnest / HPWL | 0 / 43.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Track vào pad | 17 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `1deccf84245d8163…`, chạy 2026-12-02T06:21:42Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 209 mm2 (gợi ý 225). T09 kéo dài về E cho R và LED báo nguồn.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 5V | 1.9, 6.4 | 180° | Cạnh W, xoay 180° như T09. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 10.65, 4.1 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C1 | C_0805 10u | 4.75, 7.35 | -90° | Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 1.03 mm. |
| C2 | C_0805 22u | 4.75, 3.15 | 90° | Tụ ra: pad 1 cùng tung độ chân VOUT, pad GND cùng phía chân GND; khe 1.03 mm (tham chiếu 0.93): đủ chỗ để đoạn chéo 0.4 mm của đường GND rộng 0.6 mm nằm gọn giữa hai mép pad. |
| R1 | R_0603 1k | 16.65, 4.1 | 0° | R hạn dòng LED nối thẳng từ tab VOUT. |
| D1 | LED_0603 green | 19.65, 4.1 | 180° | LED: anode quay về R, cathode ra via GND. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | ldo_cap | U1.3 | 1.03 mm | 2.0 / 4.0 mm | 2.75 mm |
| C2 | ldo_cap | U1.2 | 1.03 mm | 2.0 / 4.0 mm | 2.75 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.8 | `C2.1 → U1.2#1 → U1.2#2` | Tụ ra -> chân VOUT -> tab; đoạn dưới thân cũng là đồng tản nhiệt. |
| GND | F.Cu | 0.6 | `U1.1 → z:C2.2` | Chân GND về pad GND của tụ ra: thẳng ra khỏi pad chân IC, một đoạn chéo 0.4 mm giữa khe (bước chân SOT-223 2.3 mm, bước pad 0805 1.9 mm), rồi thẳng vào pad tụ theo trục pad. |
| GND | F.Cu | 0.6 | `C1.2 → x=6.050000000000001 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.8 | `J1.1 → C1.1 → U1.3` | Đường vào thẳng. |
| GND | F.Cu | 0.6 | `C2.2 → s:J1.2` | Về chân GND của header. |
| +3V3 | F.Cu | 0.4 | `U1.2#2 → R1.1` | Từ tab sang R LED. |
| PWR_LED | F.Cu | 0.25 | `R1.2 → D1.2` | Thẳng. |
| GND | F.Cu | 0.4 | `D1.1 → e 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.6 mm | 1.65 A |
| 0.8 mm | 2.03 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.0, +3V3 ×1.0, PWR_LED ×1.0.

## Chưa kiểm chứng

- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
