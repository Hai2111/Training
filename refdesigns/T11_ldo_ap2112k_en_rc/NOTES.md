# T11 ldo_ap2112k_en_rc — thiết kế tham chiếu

> AP2112K có trễ EN bằng RC

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 12.5 x 7.5 mm = 93.8 mm² (dataset gợi ý 225 mm²; tổng courtyard 51.2 mm²) |
| Track / via | 13 đoạn, 19.7 mm / 3 via ({'gnd': 3}) |
| Giao cắt ratsnest / HPWL | 0 / 26.2 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `c19923fbf0b83ae4…`, chạy 2026-12-02T05:31:11Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 94 mm2 (gợi ý 225). T10 cộng hàng RC của EN phía dưới.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_2 5V | 1.9, 2.55 | 0° | Cạnh W; chân 1 cùng tung độ chân VIN. |
| C1 | C_0603 1u | 4.9, 3.325 | -90° | Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 0.83 mm (tham chiếu 0.98). |
| U1 | AP2112K-3.3 AP2112K-3.3 | 8.0, 3.5 | 0° | VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra. |
| C2 | C_0603 1u | 11.1, 3.325 | -90° | Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66). |
| R1 | R_0603 100k | 5.2, 6.4 | 0° | R nạp EN: pad 2 quay về nút EN. |
| C3 | C_0603 1u | 8.2, 6.4 | 0° | Tụ trễ EN: pad 1 cạnh chân EN; khe 1.18 mm. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | ldo_cap | U1.1 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |
| C2 | ldo_cap | U1.5 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |
| R1 | other | U1.3 | 1.18 mm | 3.0 / 6.0 mm |  |
| C3 | cap_signal | U1.3 | 1.18 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| GND | F.Cu | 0.4 | `U1.2 → x=5.9 → d:C1.2` | Chân GND về thẳng pad GND của tụ vào. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +3V3 | F.Cu | 0.5 | `U1.5 → C2.1` | VOUT thẳng vào tụ ra. |
| GND | F.Cu | 0.5 | `C2.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.5 | `J1.1 → C1.1 → U1.1` | Header -> pad tụ -> VIN. |
| +5V | F.Cu | 0.4 | `[3.9, 2.55] → s:R1.1` | Nhánh xuống R nạp EN, đi ngoài tụ vào, chéo 45° vào đúng tâm pad. |
| EN_LDO | F.Cu | 0.25 | `R1.2 → C3.1` | Nút EN: R và C nối thẳng. |
| EN_LDO | F.Cu | 0.25 | `U1.3 → y=6.4` | Chân EN xuống nút RC, 1.95 mm. |
| GND | F.Cu | 0.4 | `C3.2 → e 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.02, +3V3 ×1.0, EN_LDO ×0.98.

## Chưa kiểm chứng

- Topology T11 không có connector ra cho +3V3.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
