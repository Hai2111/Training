# Candidate E · GND trên PCB STM8 RGB hai lớp

Baseline D. SHA-256 PCB `0890bf55ac9ae57c51a6b2d5ae48dec886a3304319872732a158f6eac49c2320`.

## Tài liệu và giả thuyết

- [TI USB Layout Guide](https://www.ti.com/lit/an/sprabt8a/sprabt8a.pdf) giải thích đường hồi và đồng tham chiếu liền kề. [ST AN2752, hình 3](https://www.st.com/resource/en/application_note/an2752-getting-started-with-stm8s-and-stm8af-microcontrollers--stmicroelectronics.pdf) dùng để rà vòng VDD/VSS và VCAP/VSS. [WCH CH340DS1](https://www.wch-ic.com/downloads/CH340DS1_PDF.html) là nguồn theo linh kiện.
- Đọc trực tiếp [PCB Soldered CH340C v1.1.1](https://github.com/SolderedElectronics/USB-UART-CH340C-converter-board-hardware-design/blob/main/CAD/V1.1.1/USB-UART_converter.kicad_pcb) bằng KiCad. Board hai lớp dùng vùng GND trên cả hai lớp. D+/D− mỗi đường có hai via, nên cần đánh giá đường hồi và hình học cụ thể trước khi đặt mục tiêu loại via.

## Thay đổi và kiểm tra

- Plot D có vùng không đổ đồng giữa hai tuyến ngang ở nửa trái và vùng lớn phía dưới bên phải. Thêm vùng GND F.Cu, nối hai vùng B.Cu bằng via GND tại (9,6; 17,0) và (21,8; 24,5) mm. Điểm thử (5,5; 17,4) nằm ngoài vùng trống ở nửa trái nên được chuyển sau khi xem plot.
- Area polygon GND sau refill: B.Cu **606,59 → 730,72 mm²**, tăng **124,13 mm²**. F.Cu có **586,68 mm²** GND. Đây là phép đo đồng đổ, chưa phải phép đo trở kháng đường hồi.
- Giữ vị trí footprint và tuyến tín hiệu. Agent chọn vị trí via và cấu hình vùng đổ đồng trong KiCad.
- KiCad kiểm tra sau refill: 0 lỗi DRC, 0 lỗi nối thiếu, 0 sai khác schematic–PCB, ERC 0 lỗi/cảnh báo. Một cảnh báo DRC kế thừa về silk J1 khác footprint thư viện.

Xem hai ảnh đồng và mở `stm8_rgb_usb_c_v2.kicad_pro` trong KiCad. Candidate E xử lý vùng đồng GND. Floorplan USB/CH340C và bố trí cụm MOSFET/RGB vẫn còn dư địa cải thiện.
