# Thiết kế tham chiếu (reference designs)

Sinh tự động bởi `python -m refkit.reference rebuild`. Mỗi thiết kế là một `plan.json` viết tay, biên dịch bằng `refkit/plan.py`,
kiểm bằng DRC native của KiCad và chấm bằng `refkit/score.py`. Xem `NOTES.md` trong từng thư mục.

**50 / 50 topology đã có thiết kế tham chiếu.**

| ID | Tên | Khó | Tham chiếu | Trạng thái | Điểm | Board (mm) | Track mm / via | DRC lỗi / chưa nối |
|---|---|---|---|---|---|---|---|---|
| T01 | usbc_sink_5v | 1 | [T01_usbc_sink_5v](T01_usbc_sink_5v/NOTES.md) | **PASS** | 99.6 | 13.0 x 13.0 | 21.6 / 2 | 0 / 0 |
| T02 | usbc_sink_tvs | 1 | [T02_usbc_sink_tvs](T02_usbc_sink_tvs/NOTES.md) | **PASS** | 100.0 | 13.0 x 13.0 | 24.6 / 2 | 0 / 0 |
| T03 | usbc_sink_tvs_esd_data | 1 | [T03_usbc_sink_tvs_esd_data](T03_usbc_sink_tvs_esd_data/NOTES.md) | **PASS** | 94.0 | 12.8 x 15.3 | 48.8 / 7 | 0 / 0 |
| T04 | jst2_schottky_input | 1 | [T04_jst2_schottky_input](T04_jst2_schottky_input/NOTES.md) | **PASS** | 100.0 | 15.5 x 7.4 | 18.3 / 1 | 0 / 0 |
| T05 | jst2_pmos_reverse_polarity | 1 | [T05_jst2_pmos_reverse_polarity](T05_jst2_pmos_reverse_polarity/NOTES.md) | **PASS** | 100.0 | 13.0 x 7.8 | 14.9 / 1 | 0 / 0 |
| T06 | usbc_jst_diode_oring | 2 | [T06_usbc_jst_diode_oring](T06_usbc_jst_diode_oring/NOTES.md) | **PASS** | 100.0 | 13.5 x 23.5 | 39.3 / 3 | 0 / 0 |
| T07 | ferrite_pi_filter | 1 | [T07_ferrite_pi_filter](T07_ferrite_pi_filter/NOTES.md) | **PASS** | 100.0 | 15.8 x 7.0 | 19.1 / 2 | 0 / 0 |
| T08 | header_3v3_in_decouple | 1 | [T08_header_3v3_in_decouple](T08_header_3v3_in_decouple/NOTES.md) | **PASS** | 100.0 | 8.8 x 7.0 | 12.5 / 1 | 0 / 0 |
| T09 | ldo_ams1117 | 1 | [T09_ldo_ams1117](T09_ldo_ams1117/NOTES.md) | **PASS** | 100.0 | 15.0 x 9.4 | 21.4 / 1 | 0 / 0 |
| T10 | ldo_ap2112k | 1 | [T10_ldo_ap2112k](T10_ldo_ap2112k/NOTES.md) | **PASS** | 100.0 | 12.5 x 7.2 | 18.5 / 2 | 0 / 0 |
| T11 | ldo_ap2112k_en_rc | 1 | [T11_ldo_ap2112k_en_rc](T11_ldo_ap2112k_en_rc/NOTES.md) | **PASS** | 100.0 | 12.5 x 7.5 | 19.7 / 3 | 0 / 0 |
| T12 | ldo_ams1117_power_led | 1 | [T12_ldo_ams1117_power_led](T12_ldo_ams1117_power_led/NOTES.md) | **PASS** | 100.0 | 21.9 x 9.4 | 25.8 / 2 | 0 / 0 |
| T13 | usbc_tvs_ams1117 | 2 | [T13_usbc_tvs_ams1117](T13_usbc_tvs_ams1117/NOTES.md) | **PASS** | 100.0 | 15.6 x 21.4 | 49.9 / 4 | 0 / 0 |
| T14 | usbc_ap2112k | 2 | [T14_usbc_ap2112k](T14_usbc_ap2112k/NOTES.md) | **PASS** | 99.8 | 13.0 x 17.0 | 38.3 / 4 | 0 / 0 |
| T15 | dual_ldo_rails | 2 | [T15_dual_ldo_rails](T15_dual_ldo_rails/NOTES.md) | **PASS** | 100.0 | 15.6 x 25.3 | 67.6 / 6 | 0 / 0 |
| T16 | uart_header_series_r | 1 | [T16_uart_header_series_r](T16_uart_header_series_r/NOTES.md) | **PASS** | 100.0 | 13.4 x 9.3 | 21.1 / 0 | 0 / 0 |
| T17 | header_signal_tvs | 1 | [T17_header_signal_tvs](T17_header_signal_tvs/NOTES.md) | **PASS** | 100.0 | 15.4 x 9.3 | 29.0 / 2 | 0 / 0 |
| T18 | stm8_min | 1 | [T18_stm8_min](T18_stm8_min/NOTES.md) | **PASS** | 100.0 | 20.5 x 11.6 | 54.7 / 2 | 0 / 0 |
| T19 | stm8_led | 2 | [T19_stm8_led](T19_stm8_led/NOTES.md) | **PASS** | 100.0 | 20.5 x 11.6 | 62.4 / 2 | 0 / 0 |
| T20 | stm8_button | 2 | [T20_stm8_button](T20_stm8_button/NOTES.md) | **PASS** | 99.8 | 21.9 x 18.5 | 83.3 / 4 | 0 / 0 |
| T21 | esp32s3_min | 2 | [T21_esp32s3_min](T21_esp32s3_min/NOTES.md) | **PASS** | 95.5 | 27.4 x 26.6 | 32.1 / 3 | 0 / 0 |
| T22 | esp32s3_native_usb | 3 | [T22_esp32s3_native_usb](T22_esp32s3_native_usb/NOTES.md) | **PASS** | 94.8 | 22.93 x 40.9 | 112.8 / 12 | 0 / 0 |
| T23 | esp32s3_uart_header | 2 | [T23_esp32s3_uart_header](T23_esp32s3_uart_header/NOTES.md) | **PASS** | 91.8 | 28.2 x 26.6 | 89.0 / 5 | 0 / 0 |
| T24 | ch340c_usb_uart | 2 | [T24_ch340c_usb_uart](T24_ch340c_usb_uart/NOTES.md) | **PASS** | 95.5 | 13.5 x 28.6 | 96.2 / 6 | 0 / 0 |
| T25 | ch340c_esd | 2 | [T25_ch340c_esd](T25_ch340c_esd/NOTES.md) | **PASS** | 95.9 | 14.2 x 30.5 | 103.4 / 10 | 0 / 0 |
| T26 | ch340c_stm8 | 3 | [T26_ch340c_stm8](T26_ch340c_stm8/NOTES.md) | **PASS** | 95.9 | 17.1 x 33.7 | 167.7 / 10 | 0 / 0 |
| T27 | ch340c_esp32_autoprog | 3 | [T27_ch340c_esp32_autoprog](T27_ch340c_esp32_autoprog/NOTES.md) | **PASS** | 89.8 | 23.65 x 45.0 | 298.3 / 15 | 0 / 0 |
| T28 | ch340c_3v3_supply | 2 | [T28_ch340c_3v3_supply](T28_ch340c_3v3_supply/NOTES.md) | **PASS** | 98.1 | 18.3 x 28.6 | 110.1 / 7 | 0 / 0 |
| T29 | nmos_lowside_1ch | 1 | [T29_nmos_lowside_1ch](T29_nmos_lowside_1ch/NOTES.md) | **PASS** | 100.0 | 16.3 x 9.6 | 30.5 / 1 | 0 / 0 |
| T30 | stm8_nmos_2ch | 2 | [T30_stm8_nmos_2ch](T30_stm8_nmos_2ch/NOTES.md) | **PASS** | 98.1 | 20.5 x 22.8 | 105.6 / 7 | 0 / 0 |
| T31 | stm8_nmos_rgb3 | 3 | [T31_stm8_nmos_rgb3](T31_stm8_nmos_rgb3/NOTES.md) | **PASS** | 98.1 | 21.5 x 22.8 | 131.0 / 9 | 0 / 0 |
| T32 | stm8_nmos_4ch | 3 | [T32_stm8_nmos_4ch](T32_stm8_nmos_4ch/NOTES.md) | **PASS** | 98.1 | 25.1 x 22.8 | 161.4 / 11 | 0 / 0 |
| T33 | stm8_nmos_2ch_flyback | 3 | [T33_stm8_nmos_2ch_flyback](T33_stm8_nmos_2ch_flyback/NOTES.md) | **PASS** | 96.7 | 20.5 x 30.0 | 127.8 / 7 | 0 / 0 |
| T34 | npn_buzzer | 1 | [T34_npn_buzzer](T34_npn_buzzer/NOTES.md) | **PASS** | 100.0 | 23.9 x 12.75 | 41.0 / 0 | 0 / 0 |
| T35 | stm8_led_x4 | 2 | [T35_stm8_led_x4](T35_stm8_led_x4/NOTES.md) | **PASS** | 98.8 | 27.3 x 11.7 | 112.1 / 6 | 0 / 0 |
| T36 | pmos_highside_switch | 1 | [T36_pmos_highside_switch](T36_pmos_highside_switch/NOTES.md) | **PASS** | 100.0 | 17.5 x 9.6 | 33.3 / 0 | 0 / 0 |
| T37 | stm8_rgb_full | 3 | [T37_stm8_rgb_full](T37_stm8_rgb_full/NOTES.md) | **PASS** | 94.0 | 21.8 x 44.3 | 282.3 / 18 | 0 / 0 |
| T38 | rs485_sp3485 | 2 | [T38_rs485_sp3485](T38_rs485_sp3485/NOTES.md) | **PASS** | 98.9 | 21.5 x 13.9 | 65.4 / 2 | 0 / 0 |
| T39 | rs485_tvs | 2 | [T39_rs485_tvs](T39_rs485_tvs/NOTES.md) | **PASS** | 98.9 | 23.0 x 13.9 | 71.4 / 3 | 0 / 0 |
| T40 | esp32_rs485 | 3 | [T40_esp32_rs485](T40_esp32_rs485/NOTES.md) | **PASS** | 96.4 | 39.2 x 26.6 | 102.2 / 6 | 0 / 0 |
| T41 | i2c_header_pullups | 1 | [T41_i2c_header_pullups](T41_i2c_header_pullups/NOTES.md) | **PASS** | 99.8 | 14.0 x 11.9 | 40.5 / 1 | 0 / 0 |
| T42 | esp32_i2c_two_ports | 2 | [T42_esp32_i2c_two_ports](T42_esp32_i2c_two_ports/NOTES.md) | **PASS** | 95.5 | 33.4 x 26.6 | 133.5 / 3 | 0 / 0 |
| T43 | microsd_spi | 2 | [T43_microsd_spi](T43_microsd_spi/NOTES.md) | **PASS** | 93.9 | 17.0 x 26.1 | 92.6 / 1 | 0 / 0 |
| T44 | esp32_microsd | 3 | [T44_esp32_microsd](T44_esp32_microsd/NOTES.md) | **PASS** | 91.4 | 27.4 x 42.8 | 194.1 / 6 | 0 / 0 |
| T45 | spi_header_series_r | 1 | [T45_spi_header_series_r](T45_spi_header_series_r/NOTES.md) | **PASS** | 100.0 | 10.4 x 16.9 | 36.3 / 0 | 0 / 0 |
| T46 | stm8_buttons_x4 | 3 | [T46_stm8_buttons_x4](T46_stm8_buttons_x4/NOTES.md) | **PASS** | 89.5 | 38.4 x 19.4 | 221.4 / 10 | 0 / 0 |
| T47 | opto_input_pc817 | 1 | [T47_opto_input_pc817](T47_opto_input_pc817/NOTES.md) | **PASS** | 100.0 | 24.2 x 9.2 | 23.9 / 0 | 0 / 0 |
| T48 | stm8_ntc_adc | 2 | [T48_stm8_ntc_adc](T48_stm8_ntc_adc/NOTES.md) | **PASS** | 99.6 | 22.9 x 11.7 | 76.7 / 4 | 0 / 0 |
| T49 | vin_divider_adc | 2 | [T49_vin_divider_adc](T49_vin_divider_adc/NOTES.md) | **PASS** | 92.9 | 20.4 x 33.65 | 48.2 / 4 | 0 / 0 |
| T50 | esp32_rs485_sd_logger | 3 | [T50_esp32_rs485_sd_logger](T50_esp32_rs485_sd_logger/NOTES.md) | **PASS** | 94.6 | 36.15 x 47.65 | 328.0 / 15 | 0 / 0 |
