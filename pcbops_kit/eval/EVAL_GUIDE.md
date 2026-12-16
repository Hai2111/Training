# Đánh giá pcbops — hướng dẫn cho agent đánh giá

Mục tiêu: đo xem một agent **chưa từng thấy tool** dùng `pcbops` làm được các việc lặp lại của layout tốt tới đâu, tốn bao nhiêu
lượt, và tìm lỗi của tool/tài liệu.

## Luật chơi

- Chỉ đọc `README.md`, `AGENT_GUIDE.md`, `examples/` và file trong `eval/tasks/<bài>/`. Không đọc `tests/` trước khi làm xong.
- **Không sửa code** trong `pcbops/`. Chỉ viết `eval/tasks/<bài>/spec.json` (và nếu cần, sửa bản sao của board trong thư mục bài).
- Kết quả phải nằm ở `eval/tasks/<bài>/out/board.kicad_pcb` (spec: `"pcb": "in.kicad_pcb", "out": "out/board.kicad_pcb"`).
- Ghi lại cho mỗi bài: số lần chạy tool, thời gian, các lỗi/khó hiểu gặp phải.
- Chấm: `eval\grade.cmd` (tự chạy DRC và đo lại trên board kết quả, không đọc báo cáo của agent).

## Bước 0 — môi trường

```
run.cmd impedance --target 90 --height 0.2 --er 4.3
tests\run_selftest.cmd --pure --examples
```

Ghi lại kết quả. Thử thêm ba đầu vào sai (file board không tồn tại, spec không phải JSON, pad không có thật trong `pairs[].from`)
và ghi xem tool có in đúng **một dòng JSON** `{"error": ...}` và thoát mã 1 không.

## Các bài

| Bài | Board | Yêu cầu | Điểm |
|---|---|---|---|
| E1_T02_power | T02: USB-C sink + TVS, đã bỏ zone và via GND | Plane GND hai lớp. VBUS mang 3 A từ connector qua TVS tới tụ C1 rồi ra; mỗi chân VBUS của connector gánh khoảng một nửa. Pour VBUS theo dòng với khe = w, **không chỗ nào bị thắt**, mọi pad GND có via trong 1 mm, DRC 0 lỗi 0 chưa nối. | 11 |
| E2_T37_power | T37: STM8 + 3 kênh MOSFET RGB, đã bỏ zone (via GND cũ còn) | +5V mang 2 A; LED_R, LED_G, LED_B mỗi net 2 A. Pour cho cả bốn net, không chỗ nào bị thắt, DRC 0/0. | 10 |
| E3_T24_pair90 | T24: CH340C + USB-C | Giả sử board 4 lớp: lớp ngoài cách mặt GND 0,2 mm, εr 4,3. Cặp USB phải đạt **90 Ω vi sai ±10 %**, lệch chiều dài ≤ 0,05 mm đo theo đường đi J1.B6→U1.5 và J1.A7→U1.6. Được thay các track USB hiện có giữa connector và U1. DRC 0/0. | 10 |
| E4_T50_match | T50: ESP32-S3 + RS-485 + microSD | SD_CLK và SD_CMD lệch ≤ 0,05 mm. Thưởng: SD_CLK/SD_CMD/SD_D0 lệch ≤ 0,5 mm — **có thể không làm được**; khi đó giải thích bằng báo cáo của tool. Board không được hỏng (DRC 0/0). | 8 |
| E5_T50_stitch | T50 đã bỏ zone và via GND | Plane GND hai lớp, ≥ 100 via GND, tối đa 2 pad GND không có via trong 1 mm (thưởng: tối đa 1), DRC 0/0. Kể ra pad nào không đặt được via và vì sao. | 10 |

Tổng 49 điểm; 2 điểm thưởng (E4, E5) có thể không đạt được trên các board này.

## Báo cáo

Điền `eval/RESULTS_TEMPLATE.md` (chép thành `eval/RESULTS.md`), đính kèm `eval/grade_report.json`.
