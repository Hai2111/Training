# Bộ tham chiếu dựng lại theo sổ luật (15/12/2026, bổ sung 16/12)

Sinh bởi `refkit/rulebook.py` từ plan của `refdesigns/` (hoặc plan riêng trong thư mục của bài nếu bài phải sửa vị trí/đường tâm) và
dòng điện trong `refkit/rulebook_params.json`. Chạy lại: `"C:\Program Files\KiCad\10.0\bin\python.exe" -m refkit.rulebook --all`.

Tình trạng (16/12): **50/50 bài đang dùng ĐẠT** mọi phép kiểm — một bề rộng trace mồi, pour không thắt, KiCad DRC 0 lỗi 0 chưa nối, không chạc 90°, via cách pad >= 0,30 mm, **0 lỗi hình học chặn** (`refkit.geometry`: không đi giữa pad, không luồn dưới bụng, vào pad đúng trục, không mẩu track ngắn), 5/5 bộ nguồn xung đạt `refkit.smps`.

Bộ 50 bài đã hiệu chỉnh ngày 16/12: rút 9 bài lặp (T10, T12, T19, T20, T30, T31, T39, T42, T44 — nay ở [`_retired/`](_retired/README.md)) và thêm 9 bài mới T51–T59 (LDO SOT-23-5 S-1335, sạc MCP73831, 3 buck + 1 boost có vòng nóng tối ưu, cây nguồn buck + LDO, cảm biến LGA-12/DFN-4, bảo vệ pin SNT-6A + UDFN6). Mỗi bài mới có `NOTES.md` (linh kiện, datasheet đối chiếu, số đo, giả định).

Nhật ký các lượt chạy và sửa: [JOURNAL.md](JOURNAL.md).
Sổ luật dùng cho bộ này (bản 16/12, H01–H39, có mục 8c về đợt hiệu chỉnh): [SO_LUAT_LAYOUT_2026-12-16.md](SO_LUAT_LAYOUT_2026-12-16.md).

Luật áp (mã của sổ luật): H14 một bề rộng trace mồi; H15/H16 pour nguồn theo dòng của từng route (IPC-2221, 35 um, +10 °C); H17 khe quanh pour = w
(miễn zone GND và pad của chính linh kiện mà route nối vào); H21 lưới via GND 2,4 mm và hàng via bọc pour; H22 via cách mép pad >= 0,30 mm.
Dòng điện là giả định của Vector, ghi lý do từng bài trong `refkit/rulebook_params.json`; chủ repo sửa theo thiết kế thật rồi chạy lại.

Cột "chạc sửa" và "via dời" là số chỗ công cụ tự sửa so với plan gốc (via GND dời cho đủ 0,30 mm tới pad; via tín hiệu trượt kèm track). "via thêm" = lưới + hàng bọc pour. "Plan sửa tay" = bài có `plan.json` riêng trong thư mục của nó (vị trí linh kiện hoặc đường tâm phải sửa vì luật mới, lý do ghi trong trường `why`).

| Bài | Tình trạng | Trace mồi (mm) | Pour (net w mm) | Chạc sửa | Via dời | Via thêm | Plan sửa tay |
|---|---|---|---|---|---|---|---|
| [T01](T01_usbc_sink_5v/board.kicad_pcb) | ĐẠT | 0.25 | VBUS 0.55 | 0 | 0 | 8+4 | có |
| [T02](T02_usbc_sink_tvs/board.kicad_pcb) | ĐẠT | 0.25 | VBUS 0.55 | 0 | 0 | 8+4 | có |
| [T03](T03_usbc_sink_tvs_esd_data/board.kicad_pcb) | ĐẠT | 0.25 | VBUS 0.55 | 0 | 5 | 10+3 | có |
| [T04](T04_jst2_schottky_input/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, VIN 0.35 | 0 | 1 | 9+0 | — |
| [T05](T05_jst2_pmos_reverse_polarity/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.8, VIN 0.8 | 0 | 2 | 3+1 | — |
| [T06](T06_usbc_jst_diode_oring/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, VBUS 0.35, VEXT 0.35 | 0 | 2 | 25+3 | — |
| [T07](T07_ferrite_pi_filter/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, +5V_F 0.35 | 0 | 2 | 11+0 | — |
| [T08](T08_header_3v3_in_decouple/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 1.4 | 0 | 2 | 2+0 | — |
| [T09](T09_ldo_ams1117/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 0.35, +5V 0.35 | 0 | 3 | 12+0 | — |
| [T11](T11_ldo_ap2112k_en_rc/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 1 | 7+0 | — |
| [T13](T13_usbc_tvs_ams1117/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 0.35, +5V 0.35 | 0 | 4 | 15+2 | — |
| [T14](T14_usbc_ap2112k/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 2 | 13+0 | — |
| [T15](T15_dual_ldo_rails/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 0.35, +5V 0.6 | 0 | 6 | 24+2 | có |
| [T16](T16_uart_header_series_r/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 0 | 8+0 | — |
| [T17](T17_header_signal_tvs/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 0 | 10+0 | — |
| [T18](T18_stm8_min/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 0 | 18+0 | — |
| [T21](T21_esp32s3_min/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 6 | 41+0 | — |
| [T22](T22_esp32s3_native_usb/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 15 | 44+0 | có |
| [T23](T23_esp32s3_uart_header/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 6 | 42+0 | — |
| [T24](T24_ch340c_usb_uart/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 4 | 27+0 | — |
| [T25](T25_ch340c_esd/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 6 | 31+0 | có |
| [T26](T26_ch340c_stm8/board.kicad_pcb) | ĐẠT | 0.25 | — | 3 | 4 | 46+0 | — |
| [T27](T27_ch340c_esp32_autoprog/board.kicad_pcb) | ĐẠT | 0.25 | — | 3 | 9 | 53+0 | — |
| [T28](T28_ch340c_3v3_supply/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 5 | 51+0 | — |
| [T29](T29_nmos_lowside_1ch/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.8, LOAD1 0.8 | 0 | 0 | 10+8 | — |
| [T32](T32_stm8_nmos_4ch/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.8, LOAD1 0.8, LOAD2 0.8, LOAD3 0.8, LOAD4 0.8 | 1 | 14 | 41+6 | có |
| [T33](T33_stm8_nmos_2ch_flyback/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.8, LOAD1 0.8, LOAD2 0.8 | 1 | 7 | 47+15 | — |
| [T34](T34_npn_buzzer/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 1 | 22+0 | — |
| [T35](T35_stm8_led_x4/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 2 | 24+0 | — |
| [T36](T36_pmos_highside_switch/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.8, LOAD_HS 0.8 | 0 | 1 | 19+4 | có |
| [T37](T37_stm8_rgb_full/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, +5V 0.8, LED_B 0.8, LED_G 0.8, LED_R 0.8 | 4 | 14 | 97+16 | có |
| [T38](T38_rs485_sp3485/board.kicad_pcb) | ĐẠT | 0.25 | — | 4 | 3 | 27+0 | — |
| [T40](T40_esp32_rs485/board.kicad_pcb) | ĐẠT | 0.25 | — | 4 | 8 | 77+0 | — |
| [T41](T41_i2c_header_pullups/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 1 | 13+0 | — |
| [T43](T43_microsd_spi/board.kicad_pcb) | ĐẠT | 0.2 | — | 2 | 4 | 21+0 | — |
| [T45](T45_spi_header_series_r/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 0 | 14+0 | — |
| [T46](T46_stm8_buttons_x4/board.kicad_pcb) | ĐẠT | 0.25 | — | 4 | 4 | 74+0 | — |
| [T47](T47_opto_input_pc817/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 1 | 7+0 | — |
| [T48](T48_stm8_ntc_adc/board.kicad_pcb) | ĐẠT | 0.25 | — | 2 | 2 | 17+0 | — |
| [T49](T49_vin_divider_adc/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 6 | 35+0 | — |
| [T50](T50_esp32_rs485_sd_logger/board.kicad_pcb) | ĐẠT | 0.2 | — | 5 | 17 | 113+0 | — |
| [T51](T51_ldo_s1335_sot23_5/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 0 | 18+0 | bài mới (16/12) |
| [T52](T52_charger_mcp73831_sot23_5/board.kicad_pcb) | ĐẠT | 0.25 | — | 0 | 3 | 27+0 | bài mới (16/12) |
| [T53](T53_buck_tps563200_sync/board.kicad_pcb) | ĐẠT | 0.25 | +12V 0.3, +5V 0.8, SW 0.8 | 1 | 1 | 46+1 | bài mới (16/12) |
| [T54](T54_boost_mt3608/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, SW 0.7, VBAT 0.7 | 0 | 3 | 34+3 | bài mới (16/12) |
| [T55](T55_buck_lmr14010a_async/board.kicad_pcb) | ĐẠT | 0.25 | +5V 0.35, SW 0.35 | 0 | 4 | 37+0 | bài mới (16/12) |
| [T56](T56_buck_tlv62569_sot23_5/board.kicad_pcb) | ĐẠT | 0.25 | +3V3 0.8, +5V 0.6, SW 0.8 | 0 | 2 | 26+3 | bài mới (16/12) |
| [T57](T57_power_tree_buck_ldo/board.kicad_pcb) | ĐẠT | 0.25 | +12V 0.35, +5V 0.8, SW 0.8 | 0 | 2 | 50+1 | bài mới (16/12) |
| [T58](T58_sensor_node_lis2dh12_sht40/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 0 | 16+0 | bài mới (16/12) |
| [T59](T59_bms_s82n1b_ssm6n58nu/board.kicad_pcb) | ĐẠT | 0.25 | — | 1 | 0 | 9+0 | bài mới (16/12) |

## Bộ nguồn xung (H30–H34, `refkit/smps.py`)

| Bài | Bộ nguồn | Vòng nóng (mm²) | Khép một lớp | Via SW | Net yên cách SW (mm) | FB Kelvin | Kết quả |
|---|---|---|---|---|---|---|---|
| T53 | TPS563200 buck đồng bộ | 5.714 | có | 4 | 0.95 | có | ĐẠT |
| T54 | MT3608 boost | 10.148 | có | 0 | 1.25 | có | ĐẠT |
| T55 | LMR14010A buck không đồng bộ | 9.811 | có | 0 | 1.733 | có | ĐẠT |
| T56 | TLV62569 buck đồng bộ SOT-23-5 | 4.993 | có | 0 | 1.733 | có | ĐẠT |
| T57 | AP63205 buck đồng bộ (vùng ồn) | 5.212 | có | 0 | 11.55 | có | ĐẠT |

Kiểm tra của lần chạy cuối (16/12): KiCad DRC 0 lỗi, 0 chưa nối trên cả 50 bài; không chạc 90°; không pour bị thắt; mọi via cách mép pad >= 0,30 mm; `refkit.geometry` 0 lỗi chặn trên 50/50 (bước tự bẻ chạc 45° và trượt via tín hiệu không còn sinh mẩu track < 0,15 mm hay chỗ gập sát pad; T01, T02, T03, T32, T37 sửa plan). Quy ước GND (`refkit.ground --house`): không track GND, mọi pad GND trên đồng đổ, đồng phủ kín via; 364/382 pad GND có via trong 1 mm, 18 pad còn lại (via gần nhất 1,3–4,2 mm, liệt kê trong JOURNAL.md) không còn chỗ đặt via cách mọi pad >= 0,30 mm — gắn với câu hỏi H22 đang chờ chủ repo.

Còn chờ chủ repo quyết (không chặn bài nào): giới hạn trên của w ở H17 và via GND có phải giữ w hay chỉ khe cơ bản; 0,30 mm của H22 cố định hay theo từng board; pad GND mặc định đặc hay thermal (H24). `refkit/score.py` cũ vẫn chấm theo track nguồn rộng nên bộ mới nằm riêng ở `refdesigns_rulebook/`.
