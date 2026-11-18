# SyringePump — v5 TVS on the adapter input (2026-11-18)

Dựa trên [v4](../v4_j1_pad_trim/REVIEW.md). Thêm D7 (TVS) ở cổng adapter J4. Không sửa `upstream/`. Trạng thái: **CANDIDATE** (chưa xem trong giao diện KiCad). Đây là bản mới nhất, gồm mọi thay đổi v1–v5.

## Nguồn

Upstream `55d4725f39e3148236d8eadeed8690d54b7c28c2`; kicad-cli 10.0.4.

| File | SHA256 (chuẩn hoá LF) |
|---|---|
| dual_syringe_pump.kicad_pcb | d82cbb42f2d1abdf87eb0e9e33a997a91b8df95f54cdf4df4338f30f3330b9f6 |
| battery_charger.kicad_sch | 07dcd5526d3ca0269337b9277f09f3e628e3e121cd4b0b857cf6f03dfa6395a4 |
| dual_syringe_pump.kicad_sch | c269177352e33ef062426ad18e212b2b5c074ee1939ba6b9ba81bfa3011a7a2b (trùng v2–v4) |

## Thay đổi (S4 — bảo vệ cổng adapter)

- **D7 = TVS 1 chiều SMBJ13A** (Vr 13 V, kẹp khoảng 21.5 V) giữa `Adapter_+12V` (cathode) và `GND` (anode). Chọn 13 V vì TP5100 chịu VIN khoảng 18 V; TMC2209 (VS tối đa khoảng 29 V) và XL4015 (36 V) chịu được mức kẹp này. SMBJ15A sẽ kẹp 24.4 V, cao hơn TP5100.
- Schematic (sheet Battery charger): symbol D7 + ký hiệu nguồn `Adapter_+12V` và `GND`; footprint `D_SMA-SMB_Universal_Handsoldering` (cùng loại D5, lắp được SMA hay SMB).
- PCB: D7 ở (91.44, 45.32) mm; cathode nối chân Adapter của J4 bằng dây 0.8 mm (F.Cu, pcbkit); anode vào đồng đổ GND.

## Kiểm tra (native KiCad 10.0.4)

| | upstream | v4 | v5 |
|---|---|---|---|
| DRC | 28 | 16 | 17 |
| lỗi DRC (error) | 4 | 0 | **0** |
| unconnected | 0 | 0 | 0 |
| parity | 1 | 1 | 1 (pad S1 của J1, có sẵn) |
| isolated_copper | 9 | 0 | 0 |
| ERC (chưa loại trừ) | 5 lỗi | 0 | 0 |

- DRC thêm một cảnh báo `silk_overlap`: chữ "12V adapter" trên lụa chạm viền lụa của D7. Đã thử dời D7 sang phải 2–3.6 mm và dời chữ: chỉ đổi thành cảnh báo silk khác, nên giữ nguyên vị trí gốc. Chỉ là thẩm mỹ.
- Số footprint 128, track 1006, via 368, zone 19, đảo đồng 0.
- Netlist: D7 K → `Adapter_+12V`, A → `GND`.

## Việc đã quyết thay owner (giả định ghi lại)

- TVS loại 1 chiều, không có cầu chì nối tiếp: không đủ chỗ cạnh J4 và dòng adapter chưa biết. Với adapter bị cắm ngược cực, TVS chỉ kẹp ở khoảng 0.7 V và dựa vào bảo vệ quá dòng của adapter. Nếu cần chắc chắn thì thêm PTC hoặc P-FET đảo cực sau này.
- Chưa đổi XL4015 (xem dưới) vì chưa xác nhận được chip thay thế cùng chân.

## Vấn đề điện còn mở (không thể sửa đúng bằng chỉnh nhỏ)

1. **S2 — XL4015 và pin 2S.** Đã xác nhận: datasheet XLSEMI ghi dải vào **8–36 V** (một số trang module/bán lẻ ghi 4–38 V, đó là số của module, không phải của chip). Pin 2S là 6.0–8.4 V, danh định 7.4 V. Khi chạy pin dưới khoảng 8 V thì rail 5 V (và 3.3 V của ESP32) có thể mất, trong khi VSYS vẫn cấp cho TMC2209. Đã tìm XL4005E1 (5–32 V, cùng gói TO-263-5) làm ứng viên thay thế nhưng **chưa xác nhận được bảng chân có trùng XL4015** — phải đối chiếu hai datasheet chính thức trước khi đổi. Các hướng khác: dùng pin 3S (TP5100 chỉ sạc 2S, nên cần đổi bộ sạc), hoặc thêm bộ boost/buck-boost cho nhánh 5 V.
2. **Dòng động cơ tối đa** và **cấu hình TP5100 cho 2S**: cần số liệu thật (cell/pack, motor); chưa suy ra được từ schematic.
3. 15 cảnh báo thư viện symbol (`0_my_lib`, `TP5100`, `PCM_4ms_Connector` không có trong `sym-lib-table`) và 14 `lib_footprint_mismatch` (13 có sẵn + J1 do v4).

## Tái tạo

`scripts/apply_v5_sch.py` (schematic, dùng với v4) → `scripts/apply_v5_pcb.py` (pcbnew, D7 tại 91.44,45.32,90) → `layout_v5.py` (định tuyến bằng pcbkit; đầu vào là board sau bước pcbnew).

## Trạng thái

CANDIDATE.
