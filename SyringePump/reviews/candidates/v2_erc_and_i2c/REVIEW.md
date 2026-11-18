# SyringePump — v2 ERC cleanup + second I2C bus (2026-11-18)

Dựa trên [v1_safe_fixes](../v1_safe_fixes/REVIEW.md). Không sửa `upstream/`. Trạng thái: **CANDIDATE** (chưa DRC_CLEAN, chưa xem trong giao diện KiCad).

## Nguồn

Upstream `55d4725f39e3148236d8eadeed8690d54b7c28c2`; kicad-cli 10.0.4.

| File candidate | SHA256 (chuẩn hoá LF) |
|---|---|
| dual_syringe_pump.kicad_pcb | f85265bf0df50fd4de1c3b2e77c009b15c40a6a4f7174e4a6dd5781d5fc09272 |
| dual_syringe_pump.kicad_sch | c269177352e33ef062426ad18e212b2b5c074ee1939ba6b9ba81bfa3011a7a2b |
| battery_charger.kicad_sch | 65c5c157080448b98e060f2b1c137cc8370821dd7628375337ab586c7d5faf7e |

## Thay đổi so với v1

**Sửa ERC (không đổi net nào):**
- Xoá `#FLG02` (PWR_FLAG nằm trên net +3.3V mà U3.VO đã cấp, gây xung đột power-output).
- Trong bản symbol nhúng của CH340C, chân V3 đổi `power_out` → `power_in` (V3 là chân cấp 3.3 V khi VCC = 3.3 V). Chỉ đổi trong schematic, không đổi thư viện gốc.
- Thêm PWR_FLAG vào net `+5V` (`#FLG101`) và `+5V_buck` (`#FLG102`) cho hai lỗi `power_pin_not_driven`.

**S1 — bus I2C thứ hai cho AS5600 (J3):** J3 giờ nằm trên `/SDA2`, `/SCL2` nối vào U1 IO15 (pin 8) và IO16 (pin 9); J2 vẫn ở `/SDA`, `/SCL`. Mỗi bus có một AS5600 nên hết xung đột địa chỉ 0x36.
- Schematic: đổi nhãn tại J3, đặt nhãn `SDA2`/`SCL2` tại U1, thêm R26 (SDA2) và R27 (SCL2) 5.1 kΩ kéo lên +3.3V, gỡ dấu không-nối và hai đoạn dây ngắn cũ ở IO15/IO16.
- PCB: cắt nhánh J3 của `/SDA`/`/SCL`; nối lại TP4 vào `/SCL` (đoạn y = 76.53 mm); thêm footprint R26/R27 (nhân bản từ R7) ở khoảng trống giữa J3 và J2; định tuyến `/SDA2`, `/SCL2` từ J3 xuống U1 bằng `pcbkit` (grid 0.1 mm, dây 0.2 mm, 4 via, một đoạn B.Cu dài).
- Firmware: I2C thứ hai phải khởi tạo trên SDA = GPIO15, SCL = GPIO16 (ESP32-S3 có hai bộ I2C).

## Kiểm tra (native KiCad 10.0.4)

| | upstream | v1 | v2 |
|---|---|---|---|
| ERC | 20 (5 lỗi) | 20 (5 lỗi) | **16** (1 lỗi, đã loại trừ bởi owner: "ADC reading thing") + 15 cảnh báo |
| DRC | 28 | 28 | 30 |
| unconnected | 0 | 0 | 0 |
| parity | 1 | 1 | 1 (pad S1 của J1, có sẵn) |

- ERC: 0 lỗi chưa loại trừ. Còn 15 cảnh báo: 8 `lib_symbol_mismatch`, 6 `lib_symbol_issues` (thư viện `0_my_lib`, `TP5100`, `PCM_4ms_Connector` không có trong `sym-lib-table`), 1 `pin_to_pin` (PWR_FLAG `#FLG05` trên net đo pin).
- DRC: 4 `hole_clearance` ở J1 (có sẵn), 13 `lib_footprint_mismatch`, 2 `silk_edge_clearance` (anten U1 nhô ra ngoài), và **11** `isolated_copper` (upstream: 9). Hai đảo đồng GND mới là do hai đường B.Cu chạy dài cắt đồng đổ; chưa xác định vị trí hai đảo.
- Không có lỗi clearance, short hay unconnected nào do dây mới.
- Netlist đã xác nhận: `/SDA2` = J3.5, R26.2, U1.8; `/SCL2` = J3.4, R27.2, U1.9; `/SDA`, `/SCL` còn J2, R7/R8, TP3/TP4, U8, U1.
- Chưa có kiểm tra tĩnh K1 (`pcbkit check`) vì checker giả định tên net GND là `/GND` (xem dưới).

## Ghi chú về công cụ (pcbkit)

`pcbkit.py` ở gốc repo chưa sửa. Trong `layout_v2.py` mình vá tạm 3 điểm; đề xuất cho owner:
1. `insert_before_zones` tìm chuỗi `\t(zone\n` và khớp nhầm zone lồng trong footprint (ESP32-S3 có vùng cấm anten), làm dây bị chèn vào trong U1 và KiCad không mở được file. Sửa: tìm `\n\t(zone\n`.
2. `blocked()` và `check()` coi `/GND` là mặt phẳng; ở dự án này net tên `GND` nên toàn bộ board bị coi là vật cản. Cần tham số tên net mặt phẳng.
3. Router bỏ qua pad SMD ở B.Cu, nên đi xuyên TP* (điểm test có pad mặt sau); phải thêm vùng cấm B.Cu.
Cũng cần cài numpy/opencv/matplotlib (đã cài vào venv ở thư mục scratchpad, không phải Python hệ thống).

## Vẫn chưa sửa — cần owner quyết

- S2 XL4015 vs pin 2S, S4 bảo vệ J4, dòng động cơ, cấu hình TP5100 (xem v1).
- Dây I2C thứ hai dài khoảng 60 mm và có một đoạn B.Cu; nếu owner thấy không ổn thì dùng AS5600L hoặc TCA9548A.
- 4 lỗi `hole_clearance` của J1: sửa footprint hoặc nới ràng buộc hole clearance.

## Tái tạo

`scripts/`: `apply_v1_from_upstream.py` → `apply_v2_sch.py`, `apply_v2b_sch.py`, `apply_v2c_sch.py` (schematic) → `apply_v2_pcb.py` (pcbnew: cắt nhánh, thêm R26/R27, gán net; R26 tại 124.9,78.8,90 và R27 tại 122.4,78.8,90) → `layout_v2.py` (định tuyến bằng pcbkit; đầu vào là `scripts/stage1_after_pcbnew.kicad_pcb`).

## Trạng thái

CANDIDATE. Cần mở trong KiCad xem vùng J3/J2 và đường B.Cu trước khi áp lên board chính.
