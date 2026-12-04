# T43 microsd_spi — thiết kế tham chiếu

> microSD SPI + pull-up + decoupling, header MCU

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 86.5 · bố trí 89.9 · đi dây 83.7 |
| Board | 17.25 x 28.6 mm = 493.4 mm² (dataset gợi ý 400 mm²; tổng courtyard 368.0 mm²) |
| Track / via | 53 đoạn, 100.7 mm / 14 via ({'gnd': 13, 'signal': 1}) |
| Giao cắt ratsnest / HPWL | 6 / 116.1 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 5 |
| Nối đất (`refkit/ground.py`) | 8 pad GND dán, 8 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 13 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.4 mm, xa nhất 0.69 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.2 mm: khe nhỏ nhất 0.25 mm; track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 2/2 tụ đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 2/2 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 43.72 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 39.41 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 13 via GND (8 cạnh pad GND, 4 via chắn, 1 via khâu) và 1 chân xuyên lỗ GND (2.84 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 8 pad có 1 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 13.5 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 3.03 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 30.1 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 88.9 mm track nguồn và cặp vi sai, 6.2 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 40.8 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 27 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `ad5fd6fd6f0ae21c…`, chạy 2026-12-04T03:18:21Z; kèm luật riêng `board.kicad_dru` SHA256 `699b9d41295c769f…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 493 mm2 (gợi ý 400). Rộng bằng khe thẻ microSD; header ở cạnh N, khe thẻ mở ra cạnh S. Hàng pad của thẻ lùi xuống để mỗi đường có làn riêng giữa các linh kiện, không đường nào đi giữa hai pad của một điện trở hay tụ. Lần soát thứ tám: rộng thêm 0.25 mm (17.0 -> 17.25) để làn +3V3 dọc cạnh E cách chân 6 của header và cách mép board 0.5 mm (trước 0.43 / 0.35 mm); hai pull-up phía W dời 0.3 mm về W để làn CLK cách chúng và cách pad GND của tụ 10u 0.5 mm (trước 0.4 / 0.24 mm).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J2 | MICROSD microSD | 8.9, 19.675 | 0° | Cạnh S: hàng pad quay về phía header, thẻ cắm vào từ mép board. |
| J1 | HDR_6 SPI | 2.025, 2.5 | 90° | Cạnh N, chân 1 ở phía W. Dịch ngang để khe giữa chân 3 và 4 nằm đúng trên pad VDD của thẻ. |
| C1 | C_0805 10u | 7.425, 6.165 | 180° | Tụ 10u trên cột VDD, trước pull-up CMD và tụ 100n; pad GND quay về W. |
| R1 | R_0603 10k | 9.2, 7.895 | 0° | Pull-up CMD nằm ngang như một bậc thang giữa cột VDD và đường CMD: cột VDD đi xuyên qua pad 1, đường CMD đi xuyên qua pad 2, cả hai theo trục pad. Pad 2 cách pad CMD 2.98 mm. |
| C2 | C_0603 100n | 7.6, 9.375 | 180° | Tụ 100n ngay trên pad VDD (khe 1.5 mm, chừa chỗ cho đoạn CLK quay về E); pad GND quay về W. |
| R3 | R_0603 10k | 2.825, 8.275 | -90° | Pull-up DAT1 đứng chếch trên pad DAT1 (lệch 1.15 mm), pad 1 quay lên thanh +3V3. |
| R2 | R_0603 10k | 4.3, 8.275 | -90° | Pull-up DAT0 đứng cạnh pull-up DAT1 (bước 1.475 mm); pad 2 xuống via của D0 rồi pad DAT0. Mép E của pad cách làn CLK 0.5 mm. |
| R5 | R_0603 10k | 12.225, 6.65 | 180° | Pull-up DAT3 (CS) nằm ngang: đường CS đi xuyên qua pad 2 theo trục pad, pad 1 ở cuối thanh +3V3 phía E. Nằm trên pull-up CMD và pull-up DAT2 nên cách pad DAT3 4.2 mm. |
| R4 | R_0603 10k | 12.5, 8.9 | -90° | Pull-up DAT2 đứng chếch trên pad DAT2 (lệch 0.825 mm về E, nhường làn cho đường CS). |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | J2.4 | 4.46 mm | 1.5 / 3.0 mm | 5.79 mm |
| C2 | decoupling | J2.4 | 1.5 mm | 1.5 / 3.0 mm | 2.58 mm |
| R1 | other | J2.3 | 2.98 mm | 3.0 / 6.0 mm |  |
| R2 | other | J2.7 | 1.85 mm | 3.0 / 6.0 mm |  |
| R3 | other | J2.8 | 1.88 mm | 3.0 / 6.0 mm |  |
| R4 | other | J2.1 | 1.23 mm | 3.0 / 6.0 mm |  |
| R5 | other | J2.2 | 4.23 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +3V3 | F.Cu | 0.4 | `J1.1 → [2.025, 1.3] → [2.375, 0.95] → [15.9, 0.95] → [16.3, 1.35] → [16.3, 6.25] → [15.9, 6.65] → R5.1` | +3V3 rời chân vuông theo trục pad, chạy một làn phía bắc header (giữa hàng chân và mép N, 0.5 mm mỗi bên), vòng qua đầu E của header, xuống dọc cạnh E (cách chân 6 của header 0.525 mm, cách mép board 0.75 mm) rồi sang W tới pad 1 của pull-up CS. Nó đi phía ngoài đường CS nên không cắt đường nào. |
| +3V3 | F.Cu | 0.4 | `[13.9, 6.65] → y=7.675 → sw 0.4 → R4.1` | Nhánh từ thanh +3V3 phía E xuống pad 1 của pull-up DAT2: chữ T vuông góc, vát 45°, vào pad từ phía E theo trục pad. |
| +3V3 | F.Cu | 0.4 | `[8.375, 0.95] → C1.1 → R1.1 → C2.1 → J2.4` | Cột VDD: tách khỏi làn bắc bằng chữ T, chui giữa chân 3 và 4 của header (khe 0.84 mm), MỘT đường thẳng xuống pad VDD: qua tụ 10u, pad 1 của pull-up CMD, tụ 100n rồi mới tới pad. |
| +3V3 | F.Cu | 0.4 | `J1.1 → z:R3.1 → R2.1` | Nhánh +3V3 phía W: từ chân vuông thẳng xuống, một đoạn chéo 1.1 mm, vào pad 1 của pull-up DAT1 từ phía trên theo trục pad, rồi sang pad 1 của pull-up DAT0: một thanh thẳng qua hai pad. |
| SD_CLK | F.Cu | 0.2 | `J1.3 → sw 1.73 → y=10.35 → se 0.2 → x=6.875 → se 0.4 → J2.5` | Pad CLK nằm ngay dưới pad GND của hai tụ VDD. Thay vì luồn giữa hai pad của tụ, CLK rời chân tròn của header chéo 1.73 mm sang W, xuống một làn riêng giữa cụm pull-up W và pad GND của hai tụ (cách pad pull-up DAT0 0.5 mm, cách pad GND của tụ 10u 0.5 mm; trước lần soát thứ tám: 0.4 và 0.24 mm, góc pad tụ 0.19 mm), rồi quay về E giữa pad GND của tụ 100n và hàng pad thẻ (0.6 và 0.7 mm; trước: 0.2 mm dưới via GND của tụ 100n, via đó nay nằm phía trên pad) và vào pad CLK từ phía trên theo trục pad. Dài hơn đường thẳng 5 mm. |
| SD_CMD | F.Cu | 0.25 | `J1.4 → z:R1.2 → y=10.5 → sw 0.55 → J2.3` | CMD xuống, một đoạn chéo 0.38 mm, đi xuyên qua pad 2 của pull-up (bậc thang với cột VDD), thẳng xuống rồi chéo 0.55 mm về pad CMD; 0.3 mm thẳng trước mép pad. |
| SD_CS | F.Cu | 0.25 | `J1.6 → y=4.1 → sw 0.3 → x=11.7 → sw 0.3 → R5.2 → y=10.225 → sw 0.825 → J2.2` | CS xuống, vát 45°, đi ngang dưới header, vát 45° rồi xuống một làn riêng giữa pull-up CMD và pull-up DAT2, xuyên qua pad 2 của pull-up CS theo trục pad; cuối làn chéo 0.825 mm về pad DAT3, 0.3 mm thẳng trước mép pad. |
| SD_D2 | F.Cu | 0.2 | `R4.2 → z:J2.1` | Pull-up xuống pad DAT2: thẳng ra khỏi pad, một đoạn chéo 0.825 mm giữa khe, thẳng vào pad thẻ theo trục pad. |
| SD_D1 | F.Cu | 0.25 | `R3.2 → z:J2.8` | Pull-up xuống pad DAT1: thẳng ra khỏi pad, một đoạn chéo 0.85 mm giữa khe 1.85 mm, thẳng vào pad thẻ theo trục pad. |
| SD_D0 | F.Cu | 0.25 | `R2.2 → [4.3, 10.05] → via → layer=F.Cu → y=10.35 → se 0.775 → J2.7` | Pull-up DAT0 thẳng xuống via của D0 (khe 0.25 mm tới pad), 0.3 mm thẳng, một đoạn chéo 0.775 mm rồi thẳng vào pad DAT0; đoạn chéo cách chỗ CLK quay về E 0.29 mm. |
| SD_D0 | F.Cu | 0.25 | `J1.5 → layer=B.Cu → y=3.7 → sw 0.3 → x=8.3 → sw 4.0 → [4.3, 10.05]` | Thứ tự chân header (CLK, CMD, D0, CS) không khớp thứ tự pad thẻ (D0, CLK, VDD, CMD, DAT3): D0 phải cắt CMD, cột VDD và CLK. Trước đây nó vòng 33 mm quanh đầu W của header rồi luồn giữa hai pad của một pull-up. Nay D0 đi 12 mm trên B.Cu: rời chân xuyên lỗ của header (chỗ đổi lớp sẵn có), sang W ngay dưới hàng chân, chéo 45° rồi xuống via cạnh pull-up của nó. |
| GND | via, không track | — | `C1.2 → n 1.715` | Via hồi của tụ 10u phía TRÊN pad GND (khe 0.69 mm), trong khe giữa đoạn chéo của CLK (F.Cu, cách 0.53 mm) và đoạn chéo của D0 (B.Cu, cách 0.55 mm). Trước lần soát thứ chín nó nằm ngay dưới pad, cách via của tụ 100n 1.02 mm tâm - tâm: hai via GND không cùng một pad thì đứng cách nhau từ 1.6 mm. Đã cân một via chung đứng giữa hai pad (0.7 mm tới mỗi pad): bỏ, vì đảo đồng F.Cu của hai tụ khi đó chỉ còn một chỗ nối xuống mặt GND. |
| GND | via, không track | — | `C2.2 → n 1.075` | Via hồi của tụ 100n ngay phía trên pad GND (khe 0.3 mm), giữa pad GND của hai tụ, cách via của tụ 10u 3.9 mm. (Trước lần soát thứ tám nó nằm dưới pad: đoạn CLK quay về E phải lách giữa via và hàng pad thẻ, cách via 0.2 mm.) |
| GND | via, không track | — | `J2.6 → s 1.15` | Pad VSS của thẻ nằm dưới đoạn CLK quay về E nên via của nó ở phía nam pad, dưới thân khe thẻ (khe 0.25 mm), như via của các pad vỏ. |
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

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +3V3 ×2.02, SD_CMD ×1.04, SD_D0 ×1.22, SD_D1 ×1.08, SD_D2 ×1.08, SD_CS ×1.2, SD_CLK ×1.24.

## Điểm bị trừ và lý do chấp nhận

- **R_DECOUPLE_PATH** (−10.0): C1 -> J2.VDD: đường đồng 5.79 mm (tốt <= 3.0, tối đa 5.0).
- **P_SAT_GAP** (−7.14): C1 (decoupling) cách pad đích J2.4 4.46 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).
- **R_VIA** (−3): 1 via trên net tín hiệu, 0 via trên net nguồn.
- **P_SAT_GAP** (−2.92): R5 (other) cách pad đích J2.2 4.23 mm đồng–đồng (tốt <= 3.0, tối đa 6.0).
- **R_DETOUR** (−1.71): net +3V3: track 44.4 mm so với cây ngắn nhất 22.0 mm (x2.02).
- **P_SAT_GAP** (−0.0): C2 (decoupling) cách pad đích J2.4 1.50 mm đồng–đồng (tốt <= 1.5, tối đa 3.0).

- Một via trên SD_D0 (R_VIA): D0 vượt CMD, cột VDD và CLK trên B.Cu thay vì vòng quanh header và luồn giữa hai pad của một pull-up.
- Tụ 10u cách pad VDD 4.5 mm (ngưỡng 1.5): chỗ sát pad dành cho tụ 100n và pull-up CMD.
- Pull-up CS cách pad DAT3 4.2 mm (ngưỡng 3.0): ba pad CMD, DAT3, DAT2 cách nhau 1.1 mm, chỉ đủ chỗ cho hai điện trở đứng gần hàng pad.
- CLK dài hơn đường thẳng 5 mm vì đi vòng phía W pad GND của hai tụ VDD; SPI của thẻ SD ở 25 MHz không nhạy với 5 mm.

## Chưa kiểm chứng

- Đồng F.Cu và sáu via GND dưới thân khe thẻ (cạnh các pad vỏ, pad 10 và pad VSS): chỉ tránh năm vùng cấm đồng có trong footprint KiCad, chưa đối chiếu bản vẽ của Hirose DM3AT. Pad 10 và SH nối GND theo dataset (đã sửa ở nhánh này), chưa đối chiếu datasheet.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
