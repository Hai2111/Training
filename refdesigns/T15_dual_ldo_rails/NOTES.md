# T15 dual_ldo_rails — thiết kế tham chiếu

> Hai rail 3V3 và 3V3_AUX tách decoupling

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 15.6 x 25.3 mm = 394.7 mm² (dataset gợi ý 400 mm²; tổng courtyard 215.0 mm²) |
| Track / via | 47 đoạn, 67.6 mm / 6 via ({'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 0 / 68.4 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: acute_branch 1 |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `a4977a3de12b8e3a…`, chạy 2026-12-02T05:32:09Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 395 mm2 (gợi ý 400). Ba khối xếp dọc: USB, AMS1117, AP2112K; một trunk +5V chạy dọc cạnh W.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.5, 3.65 | 180° | Miệng USB-C ra cạnh N; mặt trước thân trùng mép board, hàng pad quay vào trong tại y=7.695. |
| R2 | R_0603 5.1k | 5.55, 10.45 | -90° | CC2: pad 1 quay lên, khe 0.8 mm tới pad CC2 (tham chiếu ngoài 1.26–2.40 mm); lệch 0.8 mm về E để nhường cột VBUS cho tụ bulk. |
| R1 | R_0603 5.1k | 7.45, 10.45 | -90° | CC1: đối xứng với điện trở CC2 qua trục connector. |
| C1 | C_0805 10u | 3.1, 9.95 | 180° | Tụ bulk nằm ngang ngay dưới pad VBUS trái: pad 1 nằm TRÊN đường VBUS đi xuống (khe 0.8 mm tới pad connector), pad GND quay ra mép W. |
| D1 | TVS_0402 TVS 5V | 10.1, 9.6 | 0° | TVS ngay cạnh pad VBUS phải (khe 0.86 mm; tham chiếu IC ESD: 1.66–2.70 mm), anode quay ra chân vỏ. |
| U1 | AMS1117-3.3 AMS1117-3.3 | 11.0, 16.1 | 0° | Ba chân quay về phía nguồn vào; tab (VOUT) quay ra phía tải. |
| C2 | C_0805 10u | 5.45, 19.35 | -90° | Tụ vào trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 0.68 mm. |
| C3 | C_0805 22u | 5.45, 15.15 | 90° | Tụ ra: pad 1 cùng tung độ chân VOUT, pad GND cùng phía chân GND; khe 0.68 mm (tham chiếu 0.93). |
| C4 | C_0603 1u | 5.9, 22.825 | -90° | Tụ vào nằm trên đường nguồn, pad 1 cùng tung độ chân VIN; khe 0.83 mm (tham chiếu 0.98). |
| U2 | AP2112K-3.3 AP2112K-3.3 | 9.0, 23.0 | 0° | VIN/GND/EN quay về phía nguồn vào, VOUT quay về tụ ra. |
| C5 | C_0603 1u | 12.1, 22.825 | -90° | Tụ ra cùng tung độ chân VOUT; khe 0.83 mm (tham chiếu 1.66). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 0.8 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 0.82 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 0.86 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A9 | 0.8 mm | 3.5 / 6.0 mm |  |
| C2 | ldo_cap | U1.3 | 0.67 mm | 2.0 / 4.0 mm | 2.4 mm |
| C3 | ldo_cap | U1.2 | 0.67 mm | 2.0 / 4.0 mm | 2.4 mm |
| C4 | ldo_cap | U2.1 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |
| C5 | ldo_cap | U2.5 | 0.83 mm | 2.0 / 4.0 mm | 1.96 mm |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| CC2 | F.Cu | 0.25 | `J1.B5 → s:R2.1` | Thẳng xuống rồi chéo 45° vào pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → s:R1.1` | Đối xứng CC2. |
| +5V | F.Cu | 0.4 | `J1.A9 → C1.1 → y=10.25 → se 0.2 → x=8.75 → ne 0.2 → J1.A4` | Pad VBUS trái thẳng xuống, đi XUYÊN QUA pad tụ bulk, rồi nối sang pad VBUS phải bằng tuyến chui dưới thân hai điện trở CC (khe 0.85 mm giữa hai pad 0603): không via, không nhánh cụt vào tụ. |
| GND | F.Cu | 0.4 | `R2.2 → x=6.5 → via → layer=F.Cu → R1.2` | Hai pad GND của điện trở CC chung một via nằm chính giữa khe 0.95 mm giữa hai pad: via không đè lên pad nào. |
| GND | F.Cu | 0.5 | `C1.2 → s 1.25 → via` | Via hồi của tụ bulk, ngay dưới pad GND. |
| GND | F.Cu | 0.4 | `J1.A12 → n 0.3 → x=J1.SH#3 → J1.SH#3` | Pad GND trái sang chân vỏ xuyên lỗ (làm via), kết thúc ở tâm chân vỏ. |
| GND | F.Cu | 0.4 | `J1.A1 → n 0.3 → x=J1.SH#1 → J1.SH#1` | Pad GND phải sang chân vỏ, kết thúc ở tâm chân vỏ. |
| +5V | F.Cu | 0.3 | `[8.95, 9.6] → D1.1` | Cathode vào tuyến VBUS, 0.5 mm. |
| GND | F.Cu | 0.3 | `D1.2 → d:J1.SH#1@0,0.615` | Anode lên thẳng chân vỏ xuyên lỗ theo trục của chân vỏ, nhập vào track GND của pad A1 ngay trong pad: đường xả ngắn nhất về vỏ connector. |
| +3V3 | F.Cu | 0.8 | `C3.1 → U1.2#1 → U1.2#2` | Tụ ra -> chân VOUT -> tab; đoạn dưới thân cũng là đồng tản nhiệt. |
| GND | F.Cu | 0.6 | `U1.1 → s:C3.2` | Chân GND về pad GND của tụ ra. |
| GND | F.Cu | 0.6 | `C2.2 → x=6.75 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.4 | `U2.1 → x=8.7 → se 0.3 → y=23.65 → sw 0.3 → U2.3` | EN nối VIN dưới thân SOT-23-5 (khe 0.95 mm) để không chắn chân GND khỏi tụ vào. |
| GND | F.Cu | 0.4 | `U2.2 → x=6.9 → d:C4.2` | Chân GND về thẳng pad GND của tụ vào. |
| GND | F.Cu | 0.5 | `C4.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +3V3_AUX | F.Cu | 0.5 | `U2.5 → C5.1` | VOUT thẳng vào tụ ra. |
| GND | F.Cu | 0.5 | `C5.2 → s 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| +5V | F.Cu | 0.6 | `[4.05, 10.25] → y=17.9 → se 0.5 → C2.1 → U1.3` | Nhánh vào AMS1117 qua pad tụ vào. |
| +5V | F.Cu | 0.5 | `[4.05, 17.9] → y=21.55 → se 0.5 → C4.1 → U2.1` | Trunk đi tiếp xuống AP2112K: mỗi LDO có tụ vào riêng trên nhánh của nó. |
| GND | F.Cu | 0.5 | `C3.2 → n 1.05 → via` | Via GND ngay cạnh pad, xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |
| 0.8 mm | 2.03 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.23, CC1 ×1.05, CC2 ×1.08, +3V3 ×1.0, +3V3_AUX ×1.0.

- R_DETOUR trên +5V: tuyến nối hai pad VBUS vòng dưới điện trở CC, và trunk đi dọc cạnh W để cấp hai LDO.

## Chưa kiểm chứng

- Tuyến VBUS 0.4 mm chạy dưới thân hai điện trở CC (0603): qua DRC, chưa kiểm với quy định lắp ráp của nhà sản xuất.
- Tản nhiệt AMS1117: tab chỉ có pad cộng đoạn track dưới thân; nhiệt trở trên diện tích đồng này chưa tính, chưa đo.
- Topology T15 không có connector ra cho hai rail 3V3.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
