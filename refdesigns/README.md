# Thiết kế tham chiếu (reference designs)

Sinh tự động bởi `python -m refkit.reference rebuild`. Mỗi thiết kế là một `plan.json` viết tay, biên dịch bằng `refkit/plan.py`,
kiểm bằng DRC native của KiCad và chấm bằng `refkit/score.py`. Xem `NOTES.md` trong từng thư mục.

**50 / 59 topology có thiết kế tham chiếu theo quy ước cũ ở thư mục này.** Bộ đang dùng: 50 bài; 9 bài đã rút (giữ để tra, xem `../refdesigns_rulebook/_retired/README.md`); 9 bài chỉ dựng theo sổ luật trong `../refdesigns_rulebook/`.

| ID | Tên | Khó | Tham chiếu | Trạng thái | Điểm | Board (mm) | Track mm / via | DRC lỗi / chưa nối |
|---|---|---|---|---|---|---|---|---|
| T01 | usbc_sink_5v | 1 | [T01_usbc_sink_5v](T01_usbc_sink_5v/NOTES.md) | **PASS** | 99.8 | 13.0 x 12.5 | 14.5 / 3 | 0 / 0 |
| T02 | usbc_sink_tvs | 1 | [T02_usbc_sink_tvs](T02_usbc_sink_tvs/NOTES.md) | **PASS** | 100.0 | 13.0 x 12.9 | 15.9 / 4 | 0 / 0 |
| T03 | usbc_sink_tvs_esd_data | 1 | [T03_usbc_sink_tvs_esd_data](T03_usbc_sink_tvs_esd_data/NOTES.md) | **PASS** | 97.7 | 12.8 x 15.3 | 40.9 / 8 | 0 / 0 |
| T04 | jst2_schottky_input | 1 | [T04_jst2_schottky_input](T04_jst2_schottky_input/NOTES.md) | **PASS** | 100.0 | 15.5 x 7.4 | 6.6 / 3 | 0 / 0 |
| T05 | jst2_pmos_reverse_polarity | 1 | [T05_jst2_pmos_reverse_polarity](T05_jst2_pmos_reverse_polarity/NOTES.md) | **PASS** | 100.0 | 13.0 x 7.8 | 7.6 / 5 | 0 / 0 |
| T06 | usbc_jst_diode_oring | 2 | [T06_usbc_jst_diode_oring](T06_usbc_jst_diode_oring/NOTES.md) | **PASS** | 100.0 | 13.5 x 22.9 | 29.2 / 7 | 0 / 0 |
| T07 | ferrite_pi_filter | 1 | [T07_ferrite_pi_filter](T07_ferrite_pi_filter/NOTES.md) | **PASS** | 100.0 | 15.8 x 7.0 | 10.4 / 5 | 0 / 0 |
| T08 | header_3v3_in_decouple | 1 | [T08_header_3v3_in_decouple](T08_header_3v3_in_decouple/NOTES.md) | **PASS** | 100.0 | 8.8 x 7.0 | 5.5 / 3 | 0 / 0 |
| T09 | ldo_ams1117 | 1 | [T09_ldo_ams1117](T09_ldo_ams1117/NOTES.md) | **PASS** | 100.0 | 17.55 x 9.4 | 14.2 / 7 | 0 / 0 |
| T10 | ldo_ap2112k | 1 | [T10_ldo_ap2112k](T10_ldo_ap2112k/NOTES.md) | **PASS** (đã rút) | 100.0 | 12.5 x 7.2 | 10.8 / 5 | 0 / 0 |
| T11 | ldo_ap2112k_en_rc | 1 | [T11_ldo_ap2112k_en_rc](T11_ldo_ap2112k_en_rc/NOTES.md) | **PASS** | 100.0 | 12.5 x 7.5 | 15.1 / 6 | 0 / 0 |
| T12 | ldo_ams1117_power_led | 1 | [T12_ldo_ams1117_power_led](T12_ldo_ams1117_power_led/NOTES.md) | **PASS** (đã rút) | 100.0 | 24.2 x 9.4 | 17.2 / 11 | 0 / 0 |
| T13 | usbc_tvs_ams1117 | 2 | [T13_usbc_tvs_ams1117](T13_usbc_tvs_ams1117/NOTES.md) | **PASS** | 100.0 | 15.6 x 20.2 | 33.5 / 11 | 0 / 0 |
| T14 | usbc_ap2112k | 2 | [T14_usbc_ap2112k](T14_usbc_ap2112k/NOTES.md) | **PASS** | 99.8 | 13.0 x 16.2 | 26.4 / 7 | 0 / 0 |
| T15 | dual_ldo_rails | 2 | [T15_dual_ldo_rails](T15_dual_ldo_rails/NOTES.md) | **PASS** | 100.0 | 15.6 x 23.9 | 45.5 / 15 | 0 / 0 |
| T16 | uart_header_series_r | 1 | [T16_uart_header_series_r](T16_uart_header_series_r/NOTES.md) | **PASS** | 100.0 | 13.4 x 9.3 | 12.9 / 2 | 0 / 0 |
| T17 | header_signal_tvs | 1 | [T17_header_signal_tvs](T17_header_signal_tvs/NOTES.md) | **PASS** | 100.0 | 15.4 x 9.3 | 16.9 / 4 | 0 / 0 |
| T18 | stm8_min | 1 | [T18_stm8_min](T18_stm8_min/NOTES.md) | **PASS** | 100.0 | 20.5 x 11.6 | 50.8 / 10 | 0 / 0 |
| T19 | stm8_led | 2 | [T19_stm8_led](T19_stm8_led/NOTES.md) | **PASS** (đã rút) | 100.0 | 20.5 x 11.6 | 54.5 / 11 | 0 / 0 |
| T20 | stm8_button | 2 | [T20_stm8_button](T20_stm8_button/NOTES.md) | **PASS** (đã rút) | 98.7 | 21.9 x 19.35 | 91.9 / 19 | 0 / 0 |
| T21 | esp32s3_min | 2 | [T21_esp32s3_min](T21_esp32s3_min/NOTES.md) | **PASS** | 95.5 | 27.4 x 26.6 | 24.6 / 19 | 0 / 0 |
| T22 | esp32s3_native_usb | 3 | [T22_esp32s3_native_usb](T22_esp32s3_native_usb/NOTES.md) | **PASS** | 93.8 | 22.93 x 40.9 | 90.8 / 26 | 0 / 0 |
| T23 | esp32s3_uart_header | 2 | [T23_esp32s3_uart_header](T23_esp32s3_uart_header/NOTES.md) | **PASS** | 91.8 | 28.2 x 26.6 | 81.5 / 20 | 0 / 0 |
| T24 | ch340c_usb_uart | 2 | [T24_ch340c_usb_uart](T24_ch340c_usb_uart/NOTES.md) | **PASS** | 99.0 | 14.35 x 28.75 | 90.2 / 10 | 0 / 0 |
| T25 | ch340c_esd | 2 | [T25_ch340c_esd](T25_ch340c_esd/NOTES.md) | **PASS** | 96.8 | 15.0 x 30.5 | 110.6 / 21 | 0 / 0 |
| T26 | ch340c_stm8 | 3 | [T26_ch340c_stm8](T26_ch340c_stm8/NOTES.md) | **PASS** | 97.9 | 18.75 x 34.6 | 161.7 / 28 | 0 / 0 |
| T27 | ch340c_esp32_autoprog | 3 | [T27_ch340c_esp32_autoprog](T27_ch340c_esp32_autoprog/NOTES.md) | **PASS** | 88.1 | 25.0 x 46.3 | 297.6 / 34 | 0 / 0 |
| T28 | ch340c_3v3_supply | 2 | [T28_ch340c_3v3_supply](T28_ch340c_3v3_supply/NOTES.md) | **PASS** | 99.2 | 19.3 x 28.6 | 97.4 / 22 | 0 / 0 |
| T29 | nmos_lowside_1ch | 1 | [T29_nmos_lowside_1ch](T29_nmos_lowside_1ch/NOTES.md) | **PASS** | 100.0 | 16.3 x 9.6 | 22.7 / 6 | 0 / 0 |
| T30 | stm8_nmos_2ch | 2 | [T30_stm8_nmos_2ch](T30_stm8_nmos_2ch/NOTES.md) | **PASS** (đã rút) | 98.2 | 20.5 x 23.6 | 100.9 / 23 | 0 / 0 |
| T31 | stm8_nmos_rgb3 | 3 | [T31_stm8_nmos_rgb3](T31_stm8_nmos_rgb3/NOTES.md) | **PASS** (đã rút) | 98.0 | 19.0 x 27.45 | 131.7 / 25 | 0 / 0 |
| T32 | stm8_nmos_4ch | 3 | [T32_stm8_nmos_4ch](T32_stm8_nmos_4ch/NOTES.md) | **PASS** | 94.5 | 25.1 x 25.2 | 160.4 / 32 | 0 / 0 |
| T33 | stm8_nmos_2ch_flyback | 3 | [T33_stm8_nmos_2ch_flyback](T33_stm8_nmos_2ch_flyback/NOTES.md) | **PASS** | 98.2 | 20.5 x 30.8 | 143.1 / 29 | 0 / 0 |
| T34 | npn_buzzer | 1 | [T34_npn_buzzer](T34_npn_buzzer/NOTES.md) | **PASS** | 100.0 | 23.9 x 12.75 | 36.3 / 8 | 0 / 0 |
| T35 | stm8_led_x4 | 2 | [T35_stm8_led_x4](T35_stm8_led_x4/NOTES.md) | **PASS** | 98.3 | 27.75 x 11.95 | 108.1 / 11 | 0 / 0 |
| T36 | pmos_highside_switch | 1 | [T36_pmos_highside_switch](T36_pmos_highside_switch/NOTES.md) | **PASS** | 100.0 | 21.9 x 9.6 | 23.2 / 7 | 0 / 0 |
| T37 | stm8_rgb_full | 3 | [T37_stm8_rgb_full](T37_stm8_rgb_full/NOTES.md) | **PASS** | 92.5 | 24.35 x 47.7 | 271.1 / 66 | 0 / 0 |
| T38 | rs485_sp3485 | 2 | [T38_rs485_sp3485](T38_rs485_sp3485/NOTES.md) | **PASS** | 98.8 | 22.75 x 13.9 | 68.0 / 17 | 0 / 0 |
| T39 | rs485_tvs | 2 | [T39_rs485_tvs](T39_rs485_tvs/NOTES.md) | **PASS** (đã rút) | 98.8 | 23.75 x 13.9 | 70.0 / 19 | 0 / 0 |
| T40 | esp32_rs485 | 3 | [T40_esp32_rs485](T40_esp32_rs485/NOTES.md) | **PASS** | 96.4 | 39.95 x 26.6 | 89.7 / 36 | 0 / 0 |
| T41 | i2c_header_pullups | 1 | [T41_i2c_header_pullups](T41_i2c_header_pullups/NOTES.md) | **PASS** | 98.6 | 14.0 x 12.5 | 45.1 / 7 | 0 / 0 |
| T42 | esp32_i2c_two_ports | 2 | [T42_esp32_i2c_two_ports](T42_esp32_i2c_two_ports/NOTES.md) | **PASS** (đã rút) | 95.5 | 33.4 x 26.6 | 127.0 / 21 | 0 / 0 |
| T43 | microsd_spi | 2 | [T43_microsd_spi](T43_microsd_spi/NOTES.md) | **PASS** | 86.5 | 17.25 x 28.6 | 100.7 / 14 | 0 / 0 |
| T44 | esp32_microsd | 3 | [T44_esp32_microsd](T44_esp32_microsd/NOTES.md) | **PASS** (đã rút) | 89.9 | 27.4 x 43.45 | 193.8 / 35 | 0 / 0 |
| T45 | spi_header_series_r | 1 | [T45_spi_header_series_r](T45_spi_header_series_r/NOTES.md) | **PASS** | 100.0 | 10.4 x 16.9 | 29.7 / 3 | 0 / 0 |
| T46 | stm8_buttons_x4 | 3 | [T46_stm8_buttons_x4](T46_stm8_buttons_x4/NOTES.md) | **PASS** | 89.9 | 41.15 x 21.35 | 264.6 / 31 | 0 / 0 |
| T47 | opto_input_pc817 | 1 | [T47_opto_input_pc817](T47_opto_input_pc817/NOTES.md) | **PASS** | 100.0 | 24.2 x 9.2 | 19.7 / 2 | 0 / 0 |
| T48 | stm8_ntc_adc | 2 | [T48_stm8_ntc_adc](T48_stm8_ntc_adc/NOTES.md) | **PASS** | 99.7 | 22.9 x 11.7 | 73.5 / 9 | 0 / 0 |
| T49 | vin_divider_adc | 2 | [T49_vin_divider_adc](T49_vin_divider_adc/NOTES.md) | **PASS** | 92.9 | 20.4 x 33.65 | 43.6 / 20 | 0 / 0 |
| T50 | esp32_rs485_sd_logger | 3 | [T50_esp32_rs485_sd_logger](T50_esp32_rs485_sd_logger/NOTES.md) | **PASS** | 92.7 | 36.15 x 48.4 | 298.5 / 56 | 0 / 0 |
| T51 | ldo_s1335_sot23_5 | 2 | [T51_ldo_s1335_sot23_5](../refdesigns_rulebook/T51_ldo_s1335_sot23_5/NOTES.md) | chỉ theo sổ luật | | | | |
| T52 | charger_mcp73831_sot23_5 | 2 | [T52_charger_mcp73831_sot23_5](../refdesigns_rulebook/T52_charger_mcp73831_sot23_5/NOTES.md) | chỉ theo sổ luật | | | | |
| T53 | buck_tps563200_sync | 2 | [T53_buck_tps563200_sync](../refdesigns_rulebook/T53_buck_tps563200_sync/NOTES.md) | chỉ theo sổ luật | | | | |
| T54 | boost_mt3608 | 2 | [T54_boost_mt3608](../refdesigns_rulebook/T54_boost_mt3608/NOTES.md) | chỉ theo sổ luật | | | | |
| T55 | buck_lmr14010a_async | 2 | [T55_buck_lmr14010a_async](../refdesigns_rulebook/T55_buck_lmr14010a_async/NOTES.md) | chỉ theo sổ luật | | | | |
| T56 | buck_tlv62569_sot23_5 | 2 | [T56_buck_tlv62569_sot23_5](../refdesigns_rulebook/T56_buck_tlv62569_sot23_5/NOTES.md) | chỉ theo sổ luật | | | | |
| T57 | power_tree_buck_ldo | 2 | [T57_power_tree_buck_ldo](../refdesigns_rulebook/T57_power_tree_buck_ldo/NOTES.md) | chỉ theo sổ luật | | | | |
| T58 | sensor_node_lis2dh12_sht40 | 2 | [T58_sensor_node_lis2dh12_sht40](../refdesigns_rulebook/T58_sensor_node_lis2dh12_sht40/NOTES.md) | chỉ theo sổ luật | | | | |
| T59 | bms_s82n1b_ssm6n58nu | 2 | [T59_bms_s82n1b_ssm6n58nu](../refdesigns_rulebook/T59_bms_s82n1b_ssm6n58nu/NOTES.md) | chỉ theo sổ luật | | | | |
