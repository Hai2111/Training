# T43 microsd_spi — thiết kế tham chiếu

> microSD SPI + pull-up + decoupling, header MCU

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 93.9 · bố trí 96.1 · đi dây 92.1 |
| Board | 17.0 x 26.1 mm = 443.7 mm² (dataset gợi ý 400 mm²; tổng courtyard 368.0 mm²) |
| Track / via | 48 đoạn, 92.6 mm / 1 via ({'gnd': 1}) |
| Giao cắt ratsnest / HPWL | 6 / 100.6 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `cf570ba52a7ad013…`, chạy 2026-12-02T05:53:19Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 444 mm2 (gợi ý 400). Rộng bằng khe thẻ microSD; header ở cạnh N, khe thẻ mở ra cạnh S.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J2 | MICROSD microSD | 8.9, 17.175 | 0° | Cạnh S: hàng pad quay về phía header, thẻ cắm vào từ mép board. |
| J1 | HDR_6 SPI | 2.025, 2.5 | 90° | Cạnh N, chân 1 ở phía W. Dịch ngang để khe giữa chân 3 và 4 nằm đúng trên pad VDD của thẻ. |
| C1 | C_0805 10u | 7.425, 5.8 | 180° | Tụ 10u trên đường +3V3 đi xuống VDD, trước tụ 100n; tâm pad 1 nằm đúng trên đường thẳng xuống pad VDD. |
| C2 | C_0603 100n | 7.6, 7.55 | 180° | Tụ 100n ngay trên pad VDD (khe 0.83 mm); pad GND nằm trên pad VSS. |
| R2 | R_0603 10k | 4.95, 6.75 | -90° | Pull-up DAT0 đứng ngay trên pad DAT0, pad 2 quay xuống. |
| R3 | R_0603 10k | 3.45, 6.75 | -90° | Pull-up DAT1; đường D0 chui giữa hai pad của nó. |
| R1 | R_0603 10k | 10.55, 6.75 | -90° | Pull-up CMD đứng ngay cạnh đường CMD. |
| R5 | R_0603 10k | 12.05, 6.75 | -90° | Pull-up DAT3 (CS). |
| R4 | R_0603 10k | 13.55, 6.75 | -90° | Pull-up DAT2; đường CS chui giữa hai pad của nó. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | J2.4 | 2.33 mm | 1.5 / 3.0 mm | 3.65 mm |
| C2 | decoupling | J2.4 | 0.83 mm | 1.5 / 3.0 mm | 1.9 mm |
| R1 | other | J2.3 | 0.91 mm | 3.0 / 6.0 mm |  |
| R2 | other | J2.7 | 0.88 mm | 3.0 / 6.0 mm |  |
| R3 | other | J2.8 | 0.88 mm | 3.0 / 6.0 mm |  |
| R4 | other | J2.1 | 1.37 mm | 3.0 / 6.0 mm |  |
| R5 | other | J2.2 | 1.09 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.4 | `J1.1 → [2.025, 1.55] → [2.425, 1.15] → [10.515, 1.15] → [10.915, 1.55] → [10.915, 5.925]` | +3V3 đi làn trong phía bắc header rồi chui xuống giữa chân 4 và 5 (khe 0.84 mm): đưa nguồn vào ô giữa CMD và CS cho ba pull-up phía E mà không cắt tín hiệu nào. |
| +3V3 | F.Cu | 0.4 | `[8.375, 1.15] → [8.375, 5.8] → C2.1 → J2.4` | Nhánh thứ hai chui giữa chân 3 và 4, thẳng xuống pad VDD: nguồn gặp tụ 10u, tụ 100n rồi mới tới pad. |
| +3V3 | F.Cu | 0.4 | `R1.1 → R5.1 → R4.1` | Thanh +3V3 của ba pull-up phía E. |
| +3V3 | F.Cu | 0.4 | `J1.1 → [2.025, 5.525] → [2.425, 5.925] → R3.1 → R2.1` | Nhánh +3V3 phía W cho pull-up DAT1 và DAT0. |
| SD_D0 | F.Cu | 0.25 | `J1.5 → [12.185, 0.9] → [11.785, 0.5] → [0.975, 0.5] → [0.575, 0.9] → [0.575, 6.35] → [0.975, 6.75] → [4.125, 6.75] → R2.2 → d:J2.7` | Thứ tự chân header (CLK, CMD, D0, CS) không khớp thứ tự pad thẻ (D0, CLK, CMD, DAT3): D0 đi làn ngoài phía bắc header, vòng qua đầu W, chui giữa hai pad của pull-up DAT1 rồi tới pad DAT0. Không via. |
| SD_D1 | F.Cu | 0.25 | `R3.2 → d:J2.8` | Pull-up xuống pad DAT1. |
| SD_CLK | F.Cu | 0.2 | `J1.3 → [7.105, 4.4] → [7.575, 4.87] → [7.575, 8.15] → d:J2.5` | CLK thẳng xuống, chui giữa hai pad của tụ 10u và tụ 100n tới pad CLK nằm giữa VSS và VDD. Hai tụ cùng có tâm pad 1 trên đường VDD nên khe chung giữa pad 1 của tụ 10u và pad GND của tụ 100n rộng đúng 0.6 mm: CLK 0.2 mm đi chính giữa, khe hở 0.2 mm mỗi bên, thay vì lượn thêm một bậc giữa hai tụ. |
| SD_CMD | F.Cu | 0.25 | `J1.4 → [9.645, 7.575] → s:J2.3` | Thẳng xuống pad CMD. |
| SD_CMD | F.Cu | 0.25 | `[9.645, 7.575] → R1.2` | Nhánh 0.9 mm sang pad pull-up. |
| SD_CS | F.Cu | 0.25 | `J1.6 → [14.725, 6.25] → [14.225, 6.75] → [12.875, 6.75] → R5.2 → d:J2.2` | CS xuống phía E, chui giữa hai pad của pull-up DAT2, qua pad pull-up DAT3 rồi chéo vào pad DAT3. |
| SD_D2 | F.Cu | 0.2 | `R4.2 → d:J2.1` | Pull-up xuống pad DAT2. |
| GND | F.Cu | 0.3 | `J2.6 → s:C2.2` | Pad VSS lên pad GND của tụ 100n: vòng decoupling 2 mm. |
| GND | F.Cu | 0.4 | `C1.2 → s:C2.2` | Pad GND của hai tụ nối nhau. |
| GND | F.Cu | 0.4 | `C1.2 → d:6.1000000000000005,4.549999999999999 → via` | Via hồi của hai tụ. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.83, SD_CMD ×1.08, SD_D0 ×2.41, SD_D1 ×1.07, SD_D2 ×1.0, SD_CS ×1.16, SD_CLK ×1.05.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−3.93): C1 (decoupling) cách pad đích J2.4 2.33 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−3.25): C1 -> J2.VDD: đường đồng 3.65 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−2.64): net SD_D0: track 25.8 mm so với cây ngắn nhất 10.7 mm (x2.41).
- **R_DETOUR** (−1.26): net +3V3: track 32.0 mm so với cây ngắn nhất 17.5 mm (x1.83).

- Tụ 10u cách pad VDD 2.3 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.
- CLK 0.2 mm đi giữa pad 1 của tụ 10u và pad GND của tụ 100n với khe hở đúng bằng luật 0.2 mm ở mỗi bên, không còn dư: đổi lại CLK chỉ gập hai lần và đường VDD đi qua tâm pad của cả hai tụ.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân khe thẻ: chỉ tránh các vùng cấm có trong footprint KiCad, chưa đối chiếu bản vẽ Hirose DM3AT. Pad 10 và SH nối GND theo dataset (đã sửa ở nhánh này), chưa đối chiếu datasheet.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
