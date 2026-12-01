# Thiết kế tham chiếu (reference designs)

Sinh tự động bởi `python -m refkit.reference rebuild`. Mỗi thiết kế là một `plan.json` viết tay, biên dịch bằng `refkit/plan.py`,
kiểm bằng DRC native của KiCad và chấm bằng `refkit/score.py`. Xem `NOTES.md` trong từng thư mục.

**8 / 50 topology đã có thiết kế tham chiếu.**

| ID | Tên | Khó | Tham chiếu | Trạng thái | Điểm | Board (mm) | Track mm / via | DRC lỗi / chưa nối |
|---|---|---|---|---|---|---|---|---|
| T01 | usbc_sink_5v | 1 | [T01_usbc_sink_5v](T01_usbc_sink_5v/NOTES.md) | **PASS** | 99.1 | 13.0 x 13.0 | 22.2 / 2 | 0 / 0 |
| T02 | usbc_sink_tvs | 1 | — | chưa có | | | | |
| T03 | usbc_sink_tvs_esd_data | 1 | — | chưa có | | | | |
| T04 | jst2_schottky_input | 1 | — | chưa có | | | | |
| T05 | jst2_pmos_reverse_polarity | 1 | — | chưa có | | | | |
| T06 | usbc_jst_diode_oring | 2 | — | chưa có | | | | |
| T07 | ferrite_pi_filter | 1 | — | chưa có | | | | |
| T08 | header_3v3_in_decouple | 1 | — | chưa có | | | | |
| T09 | ldo_ams1117 | 1 | [T09_ldo_ams1117](T09_ldo_ams1117/NOTES.md) | **PASS** | 100.0 | 15.0 x 9.4 | 21.4 / 1 | 0 / 0 |
| T10 | ldo_ap2112k | 1 | [T10_ldo_ap2112k](T10_ldo_ap2112k/NOTES.md) | **PASS** | 100.0 | 12.5 x 7.2 | 18.5 / 2 | 0 / 0 |
| T11 | ldo_ap2112k_en_rc | 1 | — | chưa có | | | | |
| T12 | ldo_ams1117_power_led | 1 | — | chưa có | | | | |
| T13 | usbc_tvs_ams1117 | 2 | — | chưa có | | | | |
| T14 | usbc_ap2112k | 2 | [T14_usbc_ap2112k](T14_usbc_ap2112k/NOTES.md) | **PASS** | 99.8 | 13.0 x 17.0 | 38.8 / 4 | 0 / 0 |
| T15 | dual_ldo_rails | 2 | — | chưa có | | | | |
| T16 | uart_header_series_r | 1 | — | chưa có | | | | |
| T17 | header_signal_tvs | 1 | — | chưa có | | | | |
| T18 | stm8_min | 1 | [T18_stm8_min](T18_stm8_min/NOTES.md) | **PASS** | 100.0 | 20.5 x 11.6 | 54.7 / 2 | 0 / 0 |
| T19 | stm8_led | 2 | — | chưa có | | | | |
| T20 | stm8_button | 2 | — | chưa có | | | | |
| T21 | esp32s3_min | 2 | — | chưa có | | | | |
| T22 | esp32s3_native_usb | 3 | — | chưa có | | | | |
| T23 | esp32s3_uart_header | 2 | — | chưa có | | | | |
| T24 | ch340c_usb_uart | 2 | [T24_ch340c_usb_uart](T24_ch340c_usb_uart/NOTES.md) | **PASS** | 95.5 | 13.5 x 28.6 | 94.9 / 6 | 0 / 0 |
| T25 | ch340c_esd | 2 | — | chưa có | | | | |
| T26 | ch340c_stm8 | 3 | — | chưa có | | | | |
| T27 | ch340c_esp32_autoprog | 3 | — | chưa có | | | | |
| T28 | ch340c_3v3_supply | 2 | — | chưa có | | | | |
| T29 | nmos_lowside_1ch | 1 | [T29_nmos_lowside_1ch](T29_nmos_lowside_1ch/NOTES.md) | **PASS** | 100.0 | 16.3 x 9.6 | 30.5 / 1 | 0 / 0 |
| T30 | stm8_nmos_2ch | 2 | — | chưa có | | | | |
| T31 | stm8_nmos_rgb3 | 3 | — | chưa có | | | | |
| T32 | stm8_nmos_4ch | 3 | — | chưa có | | | | |
| T33 | stm8_nmos_2ch_flyback | 3 | — | chưa có | | | | |
| T34 | npn_buzzer | 1 | — | chưa có | | | | |
| T35 | stm8_led_x4 | 2 | — | chưa có | | | | |
| T36 | pmos_highside_switch | 1 | — | chưa có | | | | |
| T37 | stm8_rgb_full | 3 | — | chưa có | | | | |
| T38 | rs485_sp3485 | 2 | [T38_rs485_sp3485](T38_rs485_sp3485/NOTES.md) | **PASS** | 98.9 | 21.5 x 13.9 | 64.6 / 2 | 0 / 0 |
| T39 | rs485_tvs | 2 | — | chưa có | | | | |
| T40 | esp32_rs485 | 3 | — | chưa có | | | | |
| T41 | i2c_header_pullups | 1 | — | chưa có | | | | |
| T42 | esp32_i2c_two_ports | 2 | — | chưa có | | | | |
| T43 | microsd_spi | 2 | — | chưa có | | | | |
| T44 | esp32_microsd | 3 | — | chưa có | | | | |
| T45 | spi_header_series_r | 1 | — | chưa có | | | | |
| T46 | stm8_buttons_x4 | 3 | — | chưa có | | | | |
| T47 | opto_input_pc817 | 1 | — | chưa có | | | | |
| T48 | stm8_ntc_adc | 2 | — | chưa có | | | | |
| T49 | vin_divider_adc | 2 | — | chưa có | | | | |
| T50 | esp32_rs485_sd_logger | 3 | — | chưa có | | | | |
