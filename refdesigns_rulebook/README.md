# Bộ tham chiếu dựng lại theo sổ luật 15/12/2026

Sinh bởi `refkit/rulebook.py` từ plan của `refdesigns/` (hoặc plan riêng trong thư mục của bài nếu bài phải sửa vị trí/đường tâm) và
dòng điện trong `refkit/rulebook_params.json`. Chạy lại: `"C:\Program Files\KiCad\10.0\bin\python.exe" -m refkit.rulebook --all`.

Tình trạng: **30/50 ĐẠT** mọi phép kiểm (một bề rộng trace mồi, pour không thắt, KiCad DRC 0 lỗi 0 chưa nối, không chạc 90°, via cách pad >= 0,30 mm).

Luật áp (mã của sổ luật): H14 một bề rộng trace mồi; H15/H16 pour nguồn theo dòng của từng route (IPC-2221, 35 um, +10 °C); H17 khe quanh pour = w
(miễn zone GND và pad của chính linh kiện mà route nối vào); H21 lưới via GND 2,4 mm và hàng via bọc pour; H22 via cách mép pad >= 0,30 mm.
Dòng điện là giả định của Vector, ghi lý do từng bài trong `refkit/rulebook_params.json`; chủ repo sửa theo thiết kế thật rồi chạy lại.

Cột "chạc sửa" và "via dời" là số chỗ công cụ tự sửa so với plan gốc. "via thêm" = lưới + hàng bọc pour.

| Bài | Tình trạng | Trace mồi (mm) | Pour (net w mm) | Chạc sửa | Via dời | Via thêm | Còn lại |
|---|---|---|---|---|---|---|---|
| [T01](T01_usbc_sink_5v/board.kicad_pcb) | ĐẠT | 0.25 | VBUS 0.55, VBUS 1.4 | 0 | 0 | 6+4 | — |
| [T02](T02_usbc_sink_tvs/board.kicad_pcb) | ĐẠT | 0.25 | VBUS 0.55, VBUS 1.4 | 0 | 0 | 6+4 | — |
| [T03](T03_usbc_sink_tvs_esd_data/board.kicad_pcb) | CÒN SỬA | 0.25 | VBUS 0.55, VBUS 1.4 | 0 | 3 | 7+0 | pour bị thắt: P7F_VBUS còn 36%, P6F_VBUS còn 94%; via sát pad: GND 0.125 mm (U1.2), VBUS 0.28 mm (J1.A4), VBUS 0.15 mm (U1.5) |
| [T04](T04_jst2_schottky_input/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, VIN 0.35 | 0 | 1 | 9+0 | — |
| [T05](T05_jst2_pmos_reverse_polarity/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.8, VIN 0.8 | 0 | 2 | 3+1 | — |
| [T06](T06_usbc_jst_diode_oring/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, VBUS 0.35, VEXT 0.35 | 0 | 2 | 25+3 | — |
| [T07](T07_ferrite_pi_filter/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, +5V_F 0.35 | 0 | 2 | 11+0 | — |
| [T08](T08_header_3v3_in_decouple/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 1.4 | 0 | 2 | 2+0 | — |
| [T09](T09_ldo_ams1117/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 0.35, +5V 0.35 | 0 | 3 | 12+0 | — |
| [T10](T10_ldo_ap2112k/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 1 | 10+0 | — |
| [T11](T11_ldo_ap2112k_en_rc/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 1 | 7+0 | — |
| [T12](T12_ldo_ams1117_power_led/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 0.35, +5V 0.35 | 0 | 3 | 24+0 | — |
| [T13](T13_usbc_tvs_ams1117/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 0.35, +5V 0.35 | 0 | 4 | 15+2 | — |
| [T14](T14_usbc_ap2112k/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 2 | 13+0 | — |
| [T15](T15_dual_ldo_rails/board.kicad_pcb) | CÒN SỬA | 0.25 | +3V3 0.35, +5V 0.6 | 0 | 5 | 23+2 | pour bị thắt: P1F_5V còn 87% |
| [T16](T16_uart_header_series_r/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 0 | 8+0 | — |
| [T17](T17_header_signal_tvs/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 0 | 10+0 | — |
| [T18](T18_stm8_min/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 0 | 18+0 | — |
| [T19](T19_stm8_led/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 1 | 16+0 | — |
| [T20](T20_stm8_button/board.kicad_pcb) | ĐẠT | 0.25 | — | 3 | 1 | 35+0 | — |
| [T21](T21_esp32s3_min/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 1 | 5 | 42+0 | via sát pad: GND 0.127 mm (C1.2) |
| [T22](T22_esp32s3_native_usb/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 0 | 11 | 46+0 | via sát pad: GND 0.125 mm (U1.2), GND 0.127 mm (C4.2), +5V 0.28 mm (J1.A4), +5V 0.15 mm (U1.5) |
| [T23](T23_esp32s3_uart_header/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 1 | 5 | 43+0 | via sát pad: GND 0.127 mm (C1.2) |
| [T24](T24_ch340c_usb_uart/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 4 | 27+0 | — |
| [T25](T25_ch340c_esd/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 0 | 4 | 31+0 | via sát pad: +5V 0.15 mm (U1.5), +5V 0.28 mm (J1.A4), GND 0.125 mm (U1.2) |
| [T26](T26_ch340c_stm8/board.kicad_pcb) | ĐẠT | 0.25 | — | 3 | 4 | 46+0 | — |
| [T27](T27_ch340c_esp32_autoprog/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 3 | 7 | 54+0 | via sát pad: GND 0.127 mm (C6.2), +3V3 0.125 mm (C2.1) |
| [T28](T28_ch340c_3v3_supply/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 5 | 51+0 | — |
| [T29](T29_nmos_lowside_1ch/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.8, LOAD1 0.8 | 0 | 0 | 10+8 | — |
| [T30](T30_stm8_nmos_2ch/board.kicad_pcb) | CÒN SỬA | 0.25 | +5V 0.8, LOAD1 0.8, LOAD2 0.8 | 1 | 6 | 42+4 | via sát pad: NRST 0.275 mm (U1.4) |
| [T31](T31_stm8_nmos_rgb3/board.kicad_pcb) | CÒN SỬA | 0.25 | +5V 0.8, LOAD1 0.8, LOAD2 0.8, LOAD3 0.8 | 1 | 10 | 30+12 | pour bị thắt: P27F_5V còn 85%; via sát pad: SWIM 0.275 mm (U1.18) |
| [T32](T32_stm8_nmos_4ch/board.kicad_pcb) | CÒN SỬA | 0.25 | +5V 0.8, LOAD1 0.8, LOAD2 0.8, LOAD3 0.8, LOAD4 0.8 | 1 | 12 | 42+7 | pour bị thắt: P38F_5V còn 95%; via sát pad: NRST 0.275 mm (U1.4), PWM3 0.175 mm (U1.10) |
| [T33](T33_stm8_nmos_2ch_flyback/board.kicad_pcb) | CÒN SỬA | 0.25 | +5V 0.8, LOAD1 0.8, LOAD2 0.8 | 1 | 6 | 47+15 | via sát pad: NRST 0.275 mm (U1.4) |
| [T34](T34_npn_buzzer/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 1 | 22+0 | — |
| [T35](T35_stm8_led_x4/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 2 | 24+0 | — |
| [T36](T36_pmos_highside_switch/board.kicad_pcb) | CÒN SỬA | 0.25 | +5V 0.8, LOAD_HS 0.8 | 0 | 1 | 19+4 | pour bị thắt: P0F_5V còn 91% |
| [T37](T37_stm8_rgb_full/board.kicad_pcb) | CÒN SỬA | 0.25 | +5V 0.35, +5V 0.8, LED_B 0.8, LED_G 0.8, LED_R 0.8 | 4 | 13 | 97+17 | pour bị thắt: P14F_5V còn 90%, P45F_5V còn 93%; via sát pad: PWMR 0.175 mm (U2.10) |
| [T38](T38_rs485_sp3485/board.kicad_pcb) | ĐẠT | 0.25 | — | 4 | 3 | 27+0 | — |
| [T39](T39_rs485_tvs/board.kicad_pcb) | ĐẠT | 0.25 | — | 4 | 2 | 34+0 | — |
| [T40](T40_esp32_rs485/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 4 | 7 | 77+0 | via sát pad: GND 0.127 mm (C1.2) |
| [T41](T41_i2c_header_pullups/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 1 | 0 | 13+0 | via sát pad: +3V3 0.25 mm (R2.1) |
| [T42](T42_esp32_i2c_two_ports/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 2 | 5 | 49+0 | via sát pad: GND 0.127 mm (C1.2) |
| [T43](T43_microsd_spi/board.kicad_pcb) | CÒN SỬA | 0.2 | — | 2 | 3 | 21+0 | via sát pad: SD_D0 0.25 mm (R2.2) |
| [T44](T44_esp32_microsd/board.kicad_pcb) | CÒN SỬA | 0.2 | — | 1 | 9 | 60+0 | via sát pad: GND 0.127 mm (C1.2) |
| [T45](T45_spi_header_series_r/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 0 | 14+0 | — |
| [T46](T46_stm8_buttons_x4/board.kicad_pcb) | ĐẠT | 0.25 | — | 4 | 4 | 74+0 | — |
| [T47](T47_opto_input_pc817/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 1 | 7+0 | — |
| [T48](T48_stm8_ntc_adc/board.kicad_pcb) | ĐẠT | 0.25 | — | 2 | 2 | 17+0 | — |
| [T49](T49_vin_divider_adc/board.kicad_pcb) | CÒN SỬA | 0.25 | — | 0 | 4 | 35+0 | via sát pad: GND 0.127 mm (C1.2), VIN 0.25 mm (R2.1) |
| [T50](T50_esp32_rs485_sd_logger/board.kicad_pcb) | CÒN SỬA | 0.2 | — | 5 | 16 | 114+0 | via sát pad: GND 0.127 mm (C4.2) |
