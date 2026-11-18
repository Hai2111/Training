# Review: dual-syringe-pump-pcb (upstream 55d4725)

Ngày review: 2026-11-18. Nguồn: https://github.com/nguyentron2909/dual-syringe-pump-pcb, bản sao chỉ đọc ở `SyringePump/upstream/`. Không sửa file nào của upstream (`git status` sạch sau khi chạy ERC/DRC, không dùng `--save-board`).

## Nguồn đã đọc

- Git HEAD: `55d4725f39e3148236d8eadeed8690d54b7c28c2` ("added c43-47 bulk caps for long traces", 2026-11-18)
- kicad-cli: 10.0.4
- SHA256 (chuẩn hoá LF):

| File | SHA256 |
|---|---|
| dual_syringe_pump.kicad_pcb | d70e6d45c3be92655d44602bcd30a9e0de757d223b3a093d835973e6e8962e8e |
| dual_syringe_pump.kicad_sch | eb6ea79401c0005b8fe0cd9c0883d2ef45e6b014ca8158052f3519e87a820574 |
| stepper.kicad_sch | 1970cfe9debcd7d799f5c30902a3b35b0ef30b9bd6b0464954ed61e67de8768f |
| battery_charger.kicad_sch | 8354486290067602d311b9f430ecd4143222912323e1fbcddc765545b73986c0 |
| IO_expander.kicad_sch | 8693e7c763902a88be000bf5cdccf97eb61df248e6c19000c946a435cdbdb4e0 |

Bằng chứng: `evidence/2026-11-18-upstream-55d4725/` (erc.json, drc.json, netlist.xml, bom.csv, pos.csv, render_top.png, render_bottom.png).

## Kết quả native KiCad

- **ERC:** 20 vi phạm. 5 lỗi (2 `power_pin_not_driven`, 2 `pin_to_pin` power-output, 1 `pin_not_driven`), 15 cảnh báo (8 `lib_symbol_mismatch`, 6 `lib_symbol_issues`, 1 `pin_to_pin`).
- **DRC (refill zones, parity):** 28 vi phạm, 0 unconnected, 1 parity.
  - 4 `hole_clearance` (lỗi): chân GND của J1 cách lỗ NPTH 0.194 mm, yêu cầu 0.25 mm.
  - 9 `isolated_copper` (cảnh báo): mảng GND pour.
  - 2 `silk_edge_clearance`: silk của U1 chạm viền board.
  - 13 `lib_footprint_mismatch`.
  - Parity: J1 có pad S1 mà symbol schematic không có.
- Đây chưa phải PASS sản xuất: còn 4 lỗi DRC và 5 lỗi ERC.

## Thiết kế thực tế (khác README)

README mô tả ESP32 + LM2596 + 2×XL6009 (+12V_1/+12V_2). Thiết kế thật là:

- ESP32-S3-WROOM-1, CH340C, PCF8574T làm IO expander (nút bấm).
- Nguồn: adapter 12 V hoặc pin 2S; TP5100 sạc, 2×AO4485 (P-FET) chọn nguồn, XL4015 hạ xuống 5 V, AMS1117-3.3.
- 2×TMC2209 cấp VS trực tiếp từ VSYS. Không còn mạch boost. Hai net `+12V_1` và `+12V_2` là net rỗng còn sót lại.
- Board 70.05 × 100.05 mm, 2 lớp, 353 via (292 via GND).

## Phát hiện schematic

| # | Mức | Phát hiện |
|---|---|---|
| S1 | Cao | **Hai AS5600 dùng chung một bus I2C.** J2 và J3 cùng nối `/SDA`, `/SCL`; AS5600 có địa chỉ cố định 0x36 nên hai chip xung đột. Cách sửa: TCA9548A, hoặc đưa J3 sang bus I2C thứ hai của ESP32-S3 (IO15/IO16 đang trống), hoặc dùng AS5600L cho một kênh. |
| S2 | Cao (cần xác minh) | **XL4015 và pin 2S.** Datasheet XL4015 ghi dải vào 8–36 V (cần đối chiếu datasheet). Pin 2S là 6.0–8.4 V, danh định 7.4 V, nên rail 5 V (và 3.3 V của ESP32) có thể sập khi chạy pin. Cần buck-boost, hoặc đổi chip, hoặc dùng 3S. |
| S3 | Trung bình | **Mạch FB của XL4015** dùng RV1 như biến trở hai chân (chân 3 để hở) trên R23 2 kΩ. Nếu chổi than hở thì FB về 0 V và đầu ra lên gần VSYS; nếu để 0 Ω thì đầu ra là 1.25 V. Nên thay bằng cầu chia điện trở cố định 1%. |
| S4 | Trung bình | **J4 không có bảo vệ**: không cầu chì, TVS hay chống đảo cực. Adapter đảo cực đi thẳng vào VIN của TP5100. |
| S5 | Trung bình | **Nhãn nút bấm bị đảo.** SW1 ghi "boot" nhưng nối `/esp_EN` (reset); SW2 ghi "reset" nhưng nối `/esp_boot` (IO0). |
| S6 | Trung bình | **Đo pin `V_bat%`**: cầu chia 2 MΩ/1 MΩ (trở nguồn khoảng 667 kΩ) vào IO1 với C38 chỉ 0.1 nF. ADC sẽ đọc sai; nên dùng ≥100 nF và điện trở nhỏ hơn. Điện áp 2.8 V ở 8.4 V pin sát giới hạn ADC. |
| S7 | Trung bình | **BOM không có MPN/điện áp định mức.** Các tụ 47/100 µF (CP 6.3×7.7) và 10 µF 0603 trên VSYS/Adapter/12 V phải ≥25 V (tụ gốm cần dư áp vì DC-bias). Hiện không kiểm chứng được. |
| S8 | Thấp | ERC: chân V3 của CH340C (power output) nối cùng AMS1117 VO và PWR_FLAG; #PWR04/#PWR07 báo không có nguồn. Chỉ là nhiễu ERC nhưng nên dọn để ERC sạch. |
| S9 | Thấp | README lỗi thời (ESP32/LM2596/XL6009/"gỡ RS"), có ký tự mã hoá hỏng, `comit_to_github.bat` sai chính tả, repo commit `.lck`/`.kicad_prl`. |

Đã kiểm tra, không thấy lỗi:

- Auto-reset DTR/RTS (Q2/Q3) đúng kiểu chéo; kéo lên EN/IO0 có R5/R6.
- Điện trở CC của USB-C 5.1 kΩ về GND.
- Pull-up I2C R7/R8 5.1 kΩ.
- Địa chỉ UART hai TMC2209 khác nhau (MS1: U4 = GND, U5 = 3.3 V).
- EN của driver được kéo lên khi khởi động (R11/R12).
- Chọn nguồn USB/5 V bằng Q1 + D1 hợp lý.
- Chân SPI đúng FSPI mặc định (IO10–IO13).
- IO35/36/37 để trống, an toàn cho PSRAM octal.

## Chưa xác minh (cần datasheet/owner)

- Cấu hình TP5100 cho 2S (8.4 V): VREG/CS, RTRICK 50 kΩ, cực tính và khả năng kéo của chân `PWR_ON-` điều khiển cổng Q4.
- Chân VC (C31 1 µF về VSYS) của XL4015, và STDBY của TMC2209 để hở.
- Dòng động cơ tối đa. TMC2209 + RS 0.1 Ω; chưa rõ dòng thiết kế, đây là ràng buộc điện thật.

## Phát hiện layout

| # | Mức | Phát hiện |
|---|---|---|
| L1 | Trung bình | **Anten ESP32-S3 nhô khoảng 6 mm ra ngoài viền board.** Về RF thì tốt (không có đồng dưới anten), nhưng cần xác nhận cơ khí, lắp ráp/pick-and-place và panel hoá. File không có vùng cấm (rule area/keepout) nào, nên ràng buộc anten không được mã hoá. |
| L2 | Trung bình | **Bus tín hiệu dài song song.** Khoảng 12 đường STEP/DIR/EN/SPI/UART chạy song song dọc cạnh phải, mỗi đường 100 mm hoặc hơn, vì hai TMC2209 ở trên cùng còn ESP32 ở dưới cùng. STEP và SCK có thể xuyên âm; cân nhắc đường GND chèn giữa hoặc đổi vị trí. |
| L3 | Thấp | **Dòng cuộn dây động cơ.** Mỗi pha đi bằng đồng đổ 7–19 mm² cộng đoạn dây 0.3 mm dài 8–11 mm. Nên kiểm tra mật độ dòng với dòng thiết kế thật. |
| L4 | Thấp | **+3.3 V đi bằng dây 0.3–0.5 mm** (tổng khoảng 330 mm) thay vì đổ đồng. Đủ cho dòng nhỏ nhưng không tối ưu. |
| L5 | Thấp | DRC: 4 `hole_clearance` ở J1 (do footprint USB4105 + ràng buộc 0.25 mm), 9 đảo đồng GND, silk U1 bị cắt, 13 footprint lệch thư viện. |
| L6 | Tốt | 292 via GND, đồng đổ GND hai mặt, dây nguồn 2.0 mm (VSYS, Adapter, Vbat) và tụ bulk cạnh từng TMC2209. |

## Việc đề xuất tiếp theo

1. Sửa S1 (I2C) và xác minh S2 (XL4015 vs pin 2S) trước khi đặt PCB.
2. Hỏi owner: dòng động cơ tối đa, loại pin/điện áp thật và có AS5600L không.
3. Tạo candidate mới trong `SyringePump/reviews/candidates/` để thử sửa; không sửa trực tiếp `upstream/`.
4. Nếu muốn đưa lên LayoutRule, viết đề xuất vào `reviews/layout_rule_proposals/` (chưa có đề xuất nào).
