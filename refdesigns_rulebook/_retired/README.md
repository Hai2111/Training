# Bài đã rút khỏi bộ đang dùng (16/12/2026)

Kết quả sổ luật của 9 bài này giữ nguyên ở đây để tra lại; `python -m refkit.rulebook --all` không chạy chúng nữa (chạy riêng `--topo T10` vẫn được, kết quả ghi vào thư mục này).
Tiêu chí (một cho mọi bài, `tools/build_dataset.py` mục RETIRED): trong một họ topology lồng nhau, giữ bài gốc nhỏ nhất và những bài mà phần thêm mang một bài học chưa có ở bài khác; rút bài mà phần thêm chỉ lặp một khối đã có. Số đo: Jaccard có trọng số của tập linh kiện, và tỉ lệ linh kiện của bài này nằm trong bài phủ nó (trường `retired` của `dataset/topologies.json`).

| Bài | Phủ bởi | Jaccard / nằm trong | Lý do |
|---|---|---|---|
| T10 `ldo_ap2112k` | T11, T14, T51 | T11 0.67 / 1.00; T14 0.38 / 0.75; T51 0.33 / 0.75 | AP2112K + 2 tụ nằm trọn trong T11 (thêm RC trễ EN) và T14; bài LDO SOT-23-5 cơ bản nay là T51 (S-1335J33, LDO chủ repo dùng) |
| T12 `ldo_ams1117_power_led` | T09, T35 | T09 0.67 / 0.67; T35 0.18 / 0.50 | T09 thêm 1 LED báo nguồn; cặp R + LED đã có ở T35 và T50 |
| T19 `stm8_led` | T18, T35 | T18 0.75 / 0.75; T35 0.57 / 1.00 | T18 thêm 1 LED; T35 có 4 kênh LED cùng khối |
| T20 `stm8_button` | T18, T46 | T18 0.60 / 0.60; T46 0.45 / 1.00 | T18 thêm 1 nút có RC; T46 có 4 nút cùng khối |
| T30 `stm8_nmos_2ch` | T32, T33 | T32 0.60 / 0.92; T33 0.87 / 1.00 | 2 kênh MOSFET nằm trọn trong T32 (4 kênh); T33 cùng 2 kênh có thêm diode dập |
| T31 `stm8_nmos_rgb3` | T32, T37 | T32 0.75 / 0.94; T37 0.60 / 0.94 | 3 kênh: chỉ kém T32 một kênh; RGB đầy đủ ở T37 |
| T39 `rs485_tvs` | T38, T40 | T38 0.78 / 0.78; T40 0.50 / 0.89 | T38 thêm 2 TVS trên A/B; TVS cho RS485 đã có ở T40 và T50 |
| T42 `esp32_i2c_two_ports` | T21, T41 | T21 0.64 / 0.64; T41 0.33 / 0.36 | T21 thêm 2 cổng I2C giống nhau, tức lặp khối của T41 |
| T44 `esp32_microsd` | T43, T50 | T43 0.50 / 0.53; T50 0.42 / 0.93 | ESP32 + microSD nằm trọn trong T50; khối microSD riêng ở T43 |
