# T06 usbc_jst_diode_oring — thiết kế tham chiếu

> OR nguồn USB-C và JST2 bằng 2 Schottky

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 13.5 x 23.5 mm = 317.2 mm² (dataset gợi ý 225 mm²; tổng courtyard 209.1 mm²) |
| Track / via | 28 đoạn, 39.3 mm / 3 via ({'gnd': 3}) |
| Giao cắt ratsnest / HPWL | 0 / 54.7 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `f8bf97299c1a2d7b…`, chạy 2026-12-02T05:32:00Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 315 mm2; gợi ý 15x15 không khả thi (courtyard 216 mm2 = 96%).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.55, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.8 mm về E để nhường cột VBUS cho tụ bulk. |
| R1 | R_0603 5.1k | 7.45, 10.45 | -90° | CC1: đối xứng với điện trở CC2 qua trục connector. |
| C1 | C_0805 10u | 3.1, 9.95 | 180° | Tụ bulk nằm ngang ngay dưới pad VBUS trái: pad 1 nằm TRÊN đường VBUS đi xuống (khe 0.8 mm tới pad connector), pad GND quay ra mép W. |
| D1 | SS14 SS14 | 6.6, 14.3 | 180° | Schottky của nhánh USB nằm ngay dưới khối USB: anode nhận VBUS đi thẳng xuống, cathode quay về E. |
| C2 | C_0805 22u | 11.2, 15.25 | -90° | Tụ 22u tại nút OR: pad 1 cùng tung độ cathode D1; khe 0.63 mm. |
| J2 | JST_PH_2 EXT | 3.5, 18.8 | -90° | Cạnh W; chân 1 (VEXT) thẳng hàng với D2. |
| D2 | SS14 SS14 | 9.3, 18.8 | 180° | Schottky của nhánh ngoài, song song dưới D1, cathode cùng phía. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.82 mm | 2.5 / 5.0 mm |  |
| C1 | bulk | J1.A9 | 0.8 mm | 3.5 / 6.0 mm |  |
| C2 | bulk | D1.1 | 0.62 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| CC2 | F.Cu | 0.25 | `J1.B5 → s:R2.1` | Thẳng xuống rồi chéo 45° vào pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → s:R1.1` | Đối xứng CC2. |
| VBUS | F.Cu | 0.4 | `J1.A9 → C1.1 → y=10.25 → se 0.2 → x=8.75 → ne 0.2 → J1.A4` | Pad VBUS trái thẳng xuống, đi XUYÊN QUA pad tụ bulk, rồi nối sang pad VBUS phải bằng tuyến chui dưới thân hai điện trở CC (khe 0.85 mm giữa hai pad 0603): không via, không nhánh cụt vào tụ. |
| GND | F.Cu | 0.4 | `R2.2 → x=6.5 → via → layer=F.Cu → R1.2` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe 0.95 mm giữa hai pad: via không đè lên pad nào. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.25 → via` | Via hồi của tụ bulk, ngay dưới pad GND. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3 → J1.SH#3` | Pad GND trái sang chân vỏ xuyên lỗ (làm via), kết thúc ở tâm chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1 → J1.SH#1` | Pad GND phải sang chân vỏ, kết thúc ở tâm chân vỏ. |
| VBUS | F.Cu | 0.5 | `[4.05, 10.25] → s:D1.2` | VBUS đi giữa tụ bulk và R2 xuống anode D1, chéo 45° trong pad để kết thúc ở tâm pad. |
| +5V | F.Cu | 0.6 | `D1.1 → C2.1` | Cathode D1 thẳng vào tụ. |
| +5V | F.Cu | 0.5 | `D2.1 → d:12.4,15.0 → nw 0.7 → C2.1` | Từ tâm pad cathode D2 chéo ra làn sát cạnh E, lên nút OR, đi ngoài pad GND của tụ. |
| VEXT | F.Cu | 0.6 | `J2.1 → D2.2` | Thẳng. |
| GND | F.Cu | 0.5 | `C2.2 → x=9.9 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VBUS ×1.25, CC1 ×1.05, CC2 ×1.08, VEXT ×1.0, +5V ×1.18.

- R_DETOUR trên VBUS: tuyến nối hai pad VBUS vòng dưới điện trở CC.

## Chưa kiểm chứng

- Tuyến VBUS 0.4 mm chạy dưới thân hai điện trở CC (0603): qua DRC, chưa kiểm với quy định lắp ráp của nhà sản xuất.
- Topology T06 không có connector ra cho +5V.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
