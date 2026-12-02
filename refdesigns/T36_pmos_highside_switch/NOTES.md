# T36 pmos_highside_switch — thiết kế tham chiếu

> Công tắc high-side AO3401 lái bằng NPN

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 17.5 x 9.6 mm = 168.0 mm² (dataset gợi ý 225 mm²; tổng courtyard 96.2 mm²) |
| Track / via | 12 đoạn, 33.3 mm / 0 via ({}) |
| Giao cắt ratsnest / HPWL | 0 / 44.2 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `22cbb2bf88004d4e…`, chạy 2026-12-01T09:37:25Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 168 mm2 (gợi ý 225).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | HDR_3 IN | 1.9, 2.5 | 0° | Cạnh W: +5V trên, điều khiển giữa, GND dưới. |
| Q1 | AO3401A AO3401A | 7.8, 3.45 | 180° | P-MOS xoay 180°: S ở góc trên phải nhận +5V thẳng từ header, G ngay dưới S, D quay về W. |
| R1 | R_0603 10k | 10.7, 3.45 | -90° | R kéo gate lên nguồn đứng ngay cạnh cột S/G: pad 1 ngang S, pad 2 ngang G; khe 0.75 mm. |
| Q2 | MMBT3904 MMBT3904 | 8.7375, 7.1 | 90° | NPN ngay dưới chân G: C quay lên G, B và E quay xuống. |
| R2 | R_0603 1k | 5.2, 8.0375 | 0° | R base thẳng hàng với chân B; khe 1.06 mm. |
| J2 | JST_PH_2 LOAD | 15.2, 3.45 | -90° | Cạnh E; chân 1 (tải) cùng tung độ chân D. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | gate | Q1.1 | 0.75 mm | 1.5 / 3.0 mm |  |
| R2 | gate | Q2.1 | 1.06 mm | 1.5 / 3.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.6 | `J1.1 → Q1.2` | Thẳng vào S, đi trên pad D 0.35 mm. |
| +5V | F.Cu | 0.4 | `Q1.2 → s:R1.1` | Sang R kéo gate. |
| LOAD_HS | F.Cu | 0.4 | `Q1.3 → J2.1` | D ở phía W nên tuyến tải chui giữa pad S và G rồi dưới thân R1 để ra connector; 0.4 mm là bề rộng lọt khe 0.85 mm của 0603. |
| HS_G | F.Cu | 0.25 | `Q1.1 → s:R1.2` | G sang R kéo. |
| HS_G | F.Cu | 0.25 | `Q1.1 → Q2.3` | G xuống C của NPN, 1.8 mm. |
| HS_CTRL | F.Cu | 0.25 | `J1.2 → d:R2.1` | Chéo xuống hàng R base. |
| HS_B | F.Cu | 0.25 | `R2.2 → Q2.1` | Thẳng. |
| GND | F.Cu | 0.5 | `Q2.2 → s:J2.2` | E sang chân GND của connector tải. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |
| 0.6 mm | 1.65 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.01, HS_CTRL ×1.03, HS_B ×1.0, HS_G ×1.01, LOAD_HS ×1.0.

- Tuyến tải chỉ rộng 0.4 mm (IPC-2221: ~1.2 A): giới hạn bởi khe giữa hai pad 0603 và giữa pad S/G.

## Chưa kiểm chứng

- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
