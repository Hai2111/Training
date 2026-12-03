# T43 microsd_spi — thiết kế tham chiếu

> microSD SPI + pull-up + decoupling, header MCU

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 93.2 · bố trí 95.5 · đi dây 91.4 |
| Board | 17.0 x 26.7 mm = 453.9 mm² (dataset gợi ý 400 mm²; tổng courtyard 368.0 mm²) |
| Track / via | 51 đoạn, 95.7 mm / 7 via ({'gnd': 7}) |
| Giao cắt ratsnest / HPWL | 6 / 102.4 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0); mục chỉ để xem xét: không có |
| Nối đất (`refkit/ground.py`) | 8 pad GND dán, 8 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 7 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.4 mm, xa nhất 0.4 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Track vào pad | 26 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `1ca2bd7cec7d397c…`, chạy 2026-12-02T11:08:30Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 454 mm2 (gợi ý 400). Rộng bằng khe thẻ microSD; header ở cạnh N, khe thẻ mở ra cạnh S.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J2 | MICROSD microSD | 8.9, 17.775 | 0° | Cạnh S: hàng pad quay về phía header, thẻ cắm vào từ mép board. |
| J1 | HDR_6 SPI | 2.025, 2.5 | 90° | Cạnh N, chân 1 ở phía W. Dịch ngang để khe giữa chân 3 và 4 nằm đúng trên pad VDD của thẻ. |
| C1 | C_0805 10u | 7.425, 6.275 | 180° | Tụ 10u trên đường +3V3 đi xuống VDD, trước tụ 100n; tâm pad 1 nằm đúng trên đường thẳng xuống pad VDD. |
| C2 | C_0603 100n | 7.6, 8.025 | 180° | Tụ 100n ngay trên pad VDD (khe 0.95 mm); pad GND nằm chếch trên pad VSS, hai pad nối nhau qua vùng đổ đồng, mỗi pad có via ngay cạnh. |
| R3 | R_0603 10k | 3.35, 7.35 | -90° | Pull-up DAT1 đứng chếch trên pad DAT1 (lệch 0.63 mm); đường D0 chui giữa hai pad của nó. |
| R2 | R_0603 10k | 4.825, 6.525 | -90° | Pull-up DAT0 đứng cao hơn pull-up DAT1 0.83 mm: tâm pad 2 nằm đúng trên đoạn ngang của D0, nên D0 vào pad từ phía W và rời pad xuống dưới, cả hai lần đúng trục pad. |
| R1 | R_0603 10k | 10.3, 5.775 | -90° | Pull-up CMD đứng bên phải đường CMD, phía trên đoạn ngang của CS: pad 2 nối vào đường CMD bằng một nhánh ngang 0.35 mm. |
| R4 | R_0603 10k | 11.925, 7.35 | -90° | Pull-up DAT2 đứng chếch trên pad DAT2 (lệch 0.25 mm); đường CS chui giữa hai pad của nó. |
| R5 | R_0603 10k | 13.4, 6.525 | -90° | Pull-up DAT3 (CS): tâm pad 2 nằm đúng trên đoạn ngang của CS, CS đi xuyên qua pad theo trục pad. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | J2.4 | 2.45 mm | 1.5 / 3.0 mm | 3.77 mm |
| C2 | decoupling | J2.4 | 0.95 mm | 1.5 / 3.0 mm | 2.02 mm |
| R1 | other | J2.3 | 2.45 mm | 3.0 / 6.0 mm |  |
| R2 | other | J2.7 | 1.7 mm | 3.0 / 6.0 mm |  |
| R3 | other | J2.8 | 0.88 mm | 3.0 / 6.0 mm |  |
| R4 | other | J2.1 | 0.88 mm | 3.0 / 6.0 mm |  |
| R5 | other | J2.2 | 2.62 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.4 | `J1.1 → [2.025, 1.45] → [2.375, 1.1] → [10.565, 1.1] → [10.915, 1.45] → [10.915, 3.9]` | +3V3 rời chân vuông theo trục pad, đi làn trong phía bắc header rồi chui xuống giữa chân 4 và 5 (khe 0.84 mm), nối chữ T vào thanh +3V3 của ba pull-up phía E. |
| +3V3 | F.Cu | 0.4 | `R1.1 → y=4.2 → ne 0.3 → x=13.1 → se 0.3 → R5.1` | Thanh +3V3 phía E chạy ngang ngay dưới header: hai đầu vát 45° rồi xuống pad 1 của pull-up CMD và pull-up CS từ phía trên theo trục pad. |
| +3V3 | F.Cu | 0.4 | `[11.925, 3.9] → R4.1` | Nhánh thẳng từ thanh +3V3 xuống pad 1 của pull-up DAT2, vuông góc với thanh. |
| +3V3 | F.Cu | 0.4 | `[8.375, 1.1] → C1.1 → C2.1 → J2.4` | Nhánh thứ hai chui giữa chân 3 và 4, MỘT đường thẳng xuống pad VDD: nguồn gặp tụ 10u, tụ 100n rồi mới tới pad. |
| +3V3 | F.Cu | 0.4 | `J1.1 → [2.025, 6.125] → [2.425, 6.525] → R3.1 → x=4.625 → ne 0.2 → R2.1` | Nhánh +3V3 phía W: xuống dọc cạnh W, vát 45°, đi ngang xuyên qua pad 1 của pull-up DAT1, vát 45° rồi lên pad 1 của pull-up DAT0 từ phía dưới theo trục pad. |
| SD_D0 | F.Cu | 0.25 | `J1.5 → [12.185, 0.9] → [11.785, 0.5] → [0.975, 0.5] → [0.575, 0.9] → [0.575, 6.95] → [0.975, 7.35] → R2.2 → z:J2.7` | Thứ tự chân header (CLK, CMD, D0, CS) không khớp thứ tự pad thẻ (D0, CLK, CMD, DAT3): D0 đi làn ngoài phía bắc header, vòng qua đầu W, chui giữa hai pad của pull-up DAT1, vào pad 2 của pull-up DAT0 từ phía W theo trục pad, rời pad xuống dưới, một đoạn chéo 0.25 mm rồi thẳng vào pad DAT0. Không via. |
| SD_D1 | F.Cu | 0.25 | `R3.2 → z:J2.8` | Pull-up xuống pad DAT1: thẳng ra khỏi pad, một đoạn chéo 0.63 mm giữa khe 0.88 mm, thẳng vào pad thẻ theo trục pad. |
| SD_CLK | F.Cu | 0.2 | `J1.3 → [7.105, 4.0] → [7.575, 4.47] → [7.575, 8.7] → sw 0.3 → J2.5` | CLK xuống, chéo 0.47 mm sang hành lang giữa hai pad của tụ 10u và tụ 100n, rồi chéo 0.3 mm về pad CLK nằm giữa VSS và VDD. Hai tụ cùng có tâm pad 1 trên đường VDD nên khe chung giữa pad 1 của tụ 10u và pad GND của tụ 100n rộng đúng 0.6 mm: CLK 0.2 mm đi chính giữa, khe hở 0.2 mm mỗi bên. |
| SD_CMD | F.Cu | 0.25 | `J1.4 → y=3.7 → sw 0.17 → J2.3` | CMD xuống, một đoạn chéo 0.17 mm (bước chân header 2.54 mm, hai pad thẻ cách nhau 2.2 mm) rồi thẳng xuống pad CMD. |
| SD_CMD | F.Cu | 0.25 | `[9.475, 6.6] → R1.2` | Nhánh ngang 0.35 mm từ đường CMD vào pad 2 của pull-up theo trục pad. |
| SD_CS | F.Cu | 0.25 | `J1.6 → y=7.05 → sw 0.3 → R5.2 → x=10.875 → sw 0.3 → J2.2` | CS xuống dọc cạnh E, vát 45°, đi ngang xuyên qua pad 2 của pull-up CS rồi chui giữa hai pad của pull-up DAT2, vát 45° và thẳng xuống pad DAT3. |
| SD_D2 | F.Cu | 0.2 | `R4.2 → z:J2.1` | Pull-up xuống pad DAT2: thẳng ra khỏi pad, một đoạn chéo 0.25 mm giữa khe, thẳng vào pad thẻ theo trục pad. |
| GND | via, không track | — | `C1.2 → n 1.25` | Via hồi của tụ 10u, ngay phía trên pad GND. |
| GND | via, không track | — | `C2.2 → [5.85, 8.75]` | Via hồi chung của tụ 100n và pad VSS của thẻ: nằm chếch giữa pad GND của tụ (khe 0.28 mm) và pad VSS (khe 0.40 mm), cách đường D0 0.38 mm. |
| GND | via, không track | — | `J2.SH#1 → e 1.2` | Pad vỏ phía W của khe thẻ: via riêng ngay cạnh pad về phía trong khe thẻ (khe 0.4 mm), không track. |
| GND | via, không track | — | `J2.10 → n 1.1` | Pad 10 (tiếp điểm công tắc phát hiện thẻ, nối GND): via ngay phía trên pad (khe 0.4 mm). Phía E của pad, cách mép pad 0.2 mm, là một dải cấm đồng rộng 0.7 mm của footprint, nên via nằm dọc theo cạnh khe thẻ, giữa hai vùng cấm. |
| GND | via, không track | — | `J2.SH#2 → e 1.2` | Pad vỏ dài phía W: via ngay cạnh pad (khe 0.4 mm). |
| GND | via, không track | — | `J2.SH#3 → s 1.15` | Pad vỏ ở đầu E của hàng pad: via ngay dưới pad (khe 0.25 mm), cùng vị trí với T44. |
| GND | via, không track | — | `J2.SH#4 → n 1.5` | Pad vỏ ở góc SE: via ngay phía trên pad (khe 0.25 mm). Phía W của pad là vùng cấm đồng của footprint. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×1.9, SD_CMD ×1.1, SD_D0 ×2.33, SD_D1 ×1.08, SD_D2 ×1.05, SD_CS ×1.27, SD_CLK ×1.04.

## Điểm bị trừ và lý do chấp nhận

- **P_SAT_GAP** (−4.52): C1 (decoupling) cách pad đích J2.4 2.45 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_DECOUPLE_PATH** (−3.87): C1 -> J2.VDD: đường đồng 3.77 mm (tốt <= 3.0, tối đa 5.0).
- **R_DETOUR** (−2.44): net SD_D0: track 26.8 mm so với cây ngắn nhất 11.5 mm (x2.33).
- **R_DETOUR** (−1.42): net +3V3: track 37.2 mm so với cây ngắn nhất 19.6 mm (x1.90).

- Tụ 10u cách pad VDD 2.4 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n.
- CLK 0.2 mm đi giữa pad 1 của tụ 10u và pad GND của tụ 100n với khe hở đúng bằng luật 0.2 mm ở mỗi bên, không còn dư: đổi lại đường VDD đi thẳng qua tâm pad của cả hai tụ.

## Chưa kiểm chứng

- Đồng F.Cu và năm via GND dưới thân khe thẻ (cạnh các pad vỏ và pad 10): chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT. Pad 10 và SH nối GND theo dataset (đã sửa ở nhánh này), chưa đối chiếu datasheet.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
