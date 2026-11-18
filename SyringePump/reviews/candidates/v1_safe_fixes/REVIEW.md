# SyringePump — v1 safe fixes (2026-11-18)

Candidate sửa các lỗi rủi ro thấp từ [REVIEW_upstream_55d4725.md](../../REVIEW_upstream_55d4725.md). Không sửa `upstream/`. Trạng thái: **CANDIDATE**.

## Nguồn

Bản gốc: upstream `55d4725f39e3148236d8eadeed8690d54b7c28c2` (SHA256 board `d70e6d45…962e8e`, schematic chính `eb6ea794…820574`). LayoutRule: chưa ghim (dự án này chưa dùng luật LayoutRule; CLAUDE.md gốc đã ghi `0ed71a7` cho singleRgbCtrl).

| File candidate | SHA256 (chuẩn hoá LF) |
|---|---|
| dual_syringe_pump.kicad_pcb | 6bc70bc8ab75e8a8986cdff077295cd4ed3c396cec86882a21d886fc93a8c3f1 |
| dual_syringe_pump.kicad_sch | b2e4366652dd3c732be3f733a541b4d52a71432b16accd862c34c49a3bb502a6 |
| battery_charger.kicad_sch | 65c5c157080448b98e060f2b1c137cc8370821dd7628375337ab586c7d5faf7e |

## Thay đổi so với upstream (do Claude, theo quyền owner "sửa cho hợp lý")

| Mã | Thay đổi | Lý do |
|---|---|---|
| S5 | Giá trị SW1 `boot` → `reset`; SW2 `reset` → `boot` (schematic + footprint) | SW1 nối `/esp_EN`, SW2 nối `/esp_boot` (IO0); nhãn trước đây đảo ngược. Mạch không đổi, chỉ đổi nhãn. |
| S6 | R24 2 MΩ → 200 kΩ, R25 1 MΩ → 100 kΩ (giữ tỉ lệ 1:3), C38 0.1 nF → 100 nF | Giảm trở nguồn đo pin từ khoảng 667 kΩ xuống 67 kΩ và thêm tụ lấy mẫu ADC. Dòng rò chia áp khoảng 28 µA. Footprint không đổi. |
| S3 | Chân 3 của RV1 (trước đây hở) nối vào nút FB: schematic thêm 2 dây, bỏ dấu no-connect; PCB thêm 3 đoạn 0.3 mm F.Cu (97.99,102.02) → (97.99,103.4) → (101.24,103.4) → (101.24,101.02) | Nếu chổi than hở, điện trở trên FB về mức tối đa 10 kΩ (đầu ra khoảng 7.5 V) thay vì hở mạch (đầu ra gần VSYS). Không thay thế được cầu chia cố định, nhưng giảm rủi ro. |

## Kiểm tra

- **Native:** kicad-cli 10.0.4. ERC 20 vi phạm, DRC 28 vi phạm, 0 unconnected, 1 parity — **y hệt upstream** (không có lỗi mới, không có lỗi được sửa).
- **Netlist đã xác nhận:** RV1 pin 2 và pin 3 cùng `/Battery charger/FB`; SW1 → `/esp_EN`, SW2 → `/esp_boot`; R24 200k, R25 100k, C38 100nF.
- Evidence: `evidence/erc.json`, `drc.json`, `netlist.xml`, `render_top.png`.
- Chưa có ảnh zoom vùng RV1; cần xem trực quan trước khi áp lên board chính.

## Chưa sửa — cần owner quyết

1. **S1 — hai AS5600 chung bus I2C (địa chỉ 0x36).** Chọn một: (a) bus I2C thứ hai trên IO15/IO16 cho J3 (cần thêm 2 trở kéo lên và đi lại dây dài khoảng 60 mm), (b) TCA9548A, (c) dùng AS5600L cho một kênh. Ảnh hưởng firmware và linh kiện.
2. **S2 — XL4015 và pin 2S** (dải vào 8–36 V theo datasheet, cần đối chiếu; pin 2S 6.0–8.4 V). Cần biết loại pin thực và có dùng ở dưới 8 V không.
3. **S4 — bảo vệ J4** (đảo cực, quá áp, cầu chì): cần thêm linh kiện và chỗ trên board.
4. Dòng động cơ tối đa (đặt IRUN/VREF), cấu hình TP5100 cho 2S, chân VC của XL4015.
5. ERC còn 5 lỗi (PWR_FLAG/loại chân V3 của CH340C) và DRC còn 4 lỗi `hole_clearance` ở J1: chưa sửa vì không ảnh hưởng chức năng nhưng cần dọn trước khi gọi DRC_CLEAN.

## Trạng thái

CANDIDATE. Không có thay đổi nào đã áp lên upstream.
