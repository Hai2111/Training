# Kit xếp linh kiện, trọng tài đi dây chấm từng placement

Số liệu tới 2026-12-09 08:30:07 · bắt đầu 2026-12-08 22:28:01 · hết giờ 2026-12-09 08:28:01 · ĐÃ KẾT THÚC (giai đoạn: ended: the hours are over; đã chạy 10.0 h)

Đo với: pcb-agent-kit 162e865 (bộ đặt); trọng tài là tệp riêng lúc đo, nay trong kit từ 45cfec6 · Training a06531b

## Cách đọc

- **Trọng tài** (`pipeline/trial_route.py` của pcb-agent-kit) là một bộ tìm đường ngắn nhất đơn giản, giống hệt nhau cho mọi placement: lưới 0.1 mm, hai lớp, GND không đi dây (một via cạnh mỗi pad GND dán, còn lại là zone). Kết quả đi dây lần lượt phụ thuộc thứ tự net, nên nó thử 6 thứ tự, mỗi thứ tự tối đa 4 lượt (net bị kẹt hoặc phải dùng via được đi trước ở lượt sau) và lấy lần tốt nhất; rồi KiCad đổ đồng và chạy DRC. Nó là thước đo, không phải bản đi dây để dùng.
- **Tay** = placement của thiết kế tham chiếu (đặt tay), bỏ hết dây rồi cho trọng tài đi lại. **Kit chọn** = seed có điểm kit thấp nhất trong 6 seed đầu (cách kit chọn khi không có `--judge`). **Trọng tài chọn** = cũng 6 seed đó nhưng chọn theo trọng tài (cách kit chọn với `--judge`). **Tốt nhất** = chọn theo trọng tài trên mọi seed đã chạy.
- Mỗi ô ghi `via · mm đi ở B.Cu`. Via ở đây là via tín hiệu/nguồn, không tính via GND cạnh pad. Cột «Tay đặt, tay đi dây» là bản tham chiếu đã đi dây tay trong repo; mọi cột khác do cùng một trọng tài đi.
- Bài có chữ sau số là cùng board với logic khác: `h` = logic viết tay (`inputs/T50h_logic.json`); `r` = tự thêm khi 6 seed đầu của bài gốc đều hỏng, bỏ gợi ý «sát cạnh» của dataset cho nút bấm và còi.
- **Hợp lệ** = đặt đủ linh kiện, không chồng courtyard, không ra ngoài board, trọng tài nối hết, DRC KiCad 0 lỗi, không còn chỗ hở.

## Tóm tắt

- Đã chấm **3290** placement của kit trên 53 bài (mỗi bài 22–70 seed) và 50 placement tay. Hợp lệ: 3001/3290 (91 %). Lỗi công cụ: 0.
- Tổng via trên 43 bài so sánh được (cả bốn cột đều hợp lệ): tay **28** · kit chọn **65** · trọng tài chọn trong 6 seed **48** · tốt nhất mọi seed **28**. Tổng mm ở B.Cu: 31 · 115 · 83 · 40.
- Số bài kit không kém placement tay (via ≤ tay): kit chọn 30/50 · trọng tài chọn trong 6 seed 34/50 · tốt nhất mọi seed 39/50.
- Bài mà seed kit tự chọn không hợp lệ: 7 (T02, T06, T13, T22, T25, T34, T45).
- Điểm của kit có báo trước số via không (tương quan hạng Spearman giữa điểm kit và via của trọng tài, trên các seed hợp lệ; 1 = báo đúng, 0 = không liên quan): trung bình **0.25** trên 24 bài có số via thay đổi theo seed (số bài ρ ≥ 0.5: 8; ρ ≤ 0.1: 6). Riêng số giao cắt ratsnest của kit: 0.31; điểm bố trí refkit: -0.28 (âm là đúng chiều).
- Độ nhiễu của chính trọng tài (trên 1159 placement hợp lệ phải thử đủ 6 thứ tự net): nếu chỉ thử 1 thứ tự thì 44 % số placement bị tính thừa via (trung bình thừa 1.09); 2 thứ tự: 30 % (thừa 0.67); 4 thứ tự: 13 % (thừa 0.22). Chênh nhau 1–2 via giữa hai placement vì vậy chưa nói được gì chắc.

## Via theo từng bài

| Bài | LK | Nối | Tay đặt, tay đi dây | Tay đặt, trọng tài đi | Kit chọn | Trọng tài chọn /6 | Tốt nhất (seed) | Trung vị · min–max | Hợp lệ | Tốt nhất so với tay |
|---|---|---|---|---|---|---|---|---|---|---|
| T01 | 4 | 6 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#34) | 0 · 0–0 | 40/70 | bằng tay |
| T02 | 5 | 7 | 0 · 0.0 | 0 · 0.0 | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) (#11) | – | 0/23 | không hợp lệ |
| T03 | 6 | 14 | 2 · 3.0 | 2 · 2.0 | 4 · 4.0 | 4 · 4.0 | 2 · 3.7 (#16) | 4 · 2–5 | 44/70 | bằng tay |
| T04 | 3 | 2 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#12) | 0 · 0–0 | 70/70 | bằng tay |
| T05 | 4 | 3 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#1) | 0 · 0–0 | 67/69 | bằng tay |
| T06 | 8 | 10 | 0 · 0.0 | 0 · 0.0 | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) (#7) | – | 0/23 | không hợp lệ |
| T07 | 5 | 4 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#58) | 0 · 0–0 | 69/69 | bằng tay |
| T08 | 3 | 2 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#43) | 0 · 0–0 | 69/69 | bằng tay |
| T09 | 4 | 4 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#53) | 0 · 0–0 | 69/69 | bằng tay |
| T10 | 4 | 4 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#8) | 0 · 0–0 | 69/69 | bằng tay |
| T11 | 6 | 6 | 0 · 0.0 | 0 · 0.0 | 2 · 2.1 | 0 · 0.0 | 0 · 0.0 (#6) | 0 · 0–2 | 69/69 | bằng tay |
| T12 | 6 | 6 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#45) | 0 · 0–0 | 69/69 | bằng tay |
| T13 | 8 | 11 | 0 · 0.0 | 0 · 0.0 | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) (#2) | – | 0/23 | không hợp lệ |
| T14 | 7 | 10 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#0) | 0 · 0–0 | 69/69 | bằng tay |
| T15 | 11 | 15 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#9) | 0 · 0–0 | 69/69 | bằng tay |
| T16 | 4 | 4 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#0) | 0 · 0–0 | 69/69 | bằng tay |
| T17 | 6 | 6 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#13) | 0 · 0–0 | 69/69 | bằng tay |
| T18 | 6 | 8 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#3) | 0 · 0–2 | 69/69 | bằng tay |
| T19 | 8 | 10 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#7) | 1 · 0–2 | 69/69 | bằng tay |
| T20 | 10 | 14 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#24) | 0 · 0–2 | 69/69 | bằng tay |
| T21 | 7 | 8 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#1) | 0 · 0–0 | 69/69 | bằng tay |
| T22 | 15 | 28 | 2 · 3.0 | 2 · 2.0 | ✗ (chưa đặt hết, còn nối hở, DRC lỗi) | ✗ (chưa đặt hết, còn nối hở, DRC lỗi) | ✗ (chưa đặt hết, còn nối hở, DRC lỗi) (#4) | – | 0/23 | không hợp lệ |
| T22r (nút bấm, còi không ép sát cạnh) | 15 | 28 | 2 · 3.0 | 2 · 2.0 | ✗ (chưa đặt hết, còn nối hở, DRC lỗi) | ✗ (chưa đặt hết, còn nối hở, DRC lỗi) | ✗ (chưa đặt hết, còn nối hở, DRC lỗi) (#1) | – | 0/22 | không hợp lệ |
| T23 | 7 | 10 | 2 · 54.0 | 4 · 5.0 | 2 · 17.6 | 2 · 17.6 | 2 · 17.6 (#56) | 2 · 2–4 | 69/69 | hơn tay 2 |
| T24 | 8 | 15 | 0 · 0.0 | 0 · 0.0 | 3 · 4.1 | 3 · 4.1 | 2 · 1.2 (#7) | 3 · 2–5 | 69/69 | kém tay 2 |
| T25 | 10 | 21 | 2 · 3.0 | 2 · 2.4 | ✗ (còn nối hở) | 6 · 10.0 | 4 · 8.6 (#20) | 6 · 4–6 | 34/69 | kém tay 2 |
| T26 | 15 | 26 | 1 · 9.8 | 0 · 0.0 | 2 · 1.3 | 2 · 1.3 | 2 · 1.2 (#31) | 2 · 2–6 | 63/69 | kém tay 2 |
| T27 | 20 | 35 | 6 · 19.2 | 6 · 6.5 | 10 · 14.0 | 10 · 14.0 | 5 · 4.9 (#28) | 12 · 5–16 | 66/69 | hơn tay 1 |
| T28 | 10 | 19 | 0 · 0.0 | 2 · 1.2 | 2 · 2.3 | 0 · 0.0 | 0 · 0.0 (#2) | 2 · 0–4 | 67/69 | hơn tay 2 |
| T29 | 5 | 5 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#13) | 0 · 0–0 | 69/69 | bằng tay |
| T30 | 13 | 17 | 1 · 10.5 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#19) | 0 · 0–4 | 69/69 | bằng tay |
| T31 | 16 | 21 | 1 · 9.4 | 1 · 4.8 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#22) | 2 · 0–8 | 69/69 | hơn tay 1 |
| T32 | 19 | 25 | 3 · 23.8 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#6) | 4 · 0–10 | 69/69 | bằng tay |
| T33 | 15 | 21 | 1 · 10.5 | 0 · 0.0 | 2 · 1.3 | 0 · 0.0 | 0 · 0.0 (#36) | 2 · 0–6 | 69/69 | bằng tay |
| T34 | 5 | 6 | 0 · 0.0 | 0 · 0.0 | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) (#20) | – | 0/23 | không hợp lệ |
| T34r (nút bấm, còi không ép sát cạnh) | 5 | 6 | 0 · 0.0 | 0 · 0.0 | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) (#0) | – | 0/22 | không hợp lệ |
| T35 | 14 | 16 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#21) | 0 · 0–4 | 69/69 | bằng tay |
| T36 | 6 | 7 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#30) | 0 · 0–2 | 69/69 | bằng tay |
| T37 | 24 | 39 | 5 · 25.4 | 6 · 3.7 | 9 · 9.9 | 8 · 14.4 | 6 · 3.7 (#14) | 10 · 6–15 | 66/69 | bằng tay |
| T38 | 7 | 13 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#61) | 0 · 0–0 | 69/69 | bằng tay |
| T39 | 9 | 15 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#59) | 0 · 0–2 | 69/69 | bằng tay |
| T40 | 15 | 23 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#53) | 0 · 0–2 | 69/69 | bằng tay |
| T41 | 5 | 8 | 1 · 10.6 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#60) | 0 · 0–0 | 69/69 | bằng tay |
| T42 | 11 | 18 | 0 · 45.0 | 2 · 2.6 | 5 · 8.0 | 4 · 6.1 | 1 · 1.9 (#9) | 5 · 1–7 | 69/69 | hơn tay 1 |
| T43 | 9 | 17 | 1 · 12.9 | 0 · 0.0 | 2 · 4.5 | 2 · 1.2 | 2 · 1.2 (#26) | 2 · 2–2 | 69/69 | kém tay 2 |
| T44 | 15 | 26 | 1 · 5.3 | 2 · 1.2 | 10 · 17.5 | 2 · 1.9 | 2 · 1.9 (#14) | 8 · 2–12 | 69/69 | bằng tay |
| T45 | 4 | 7 | 0 · 0.0 | 0 · 0.0 | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) | ✗ (chưa đặt hết, còn nối hở) (#0) | – | 0/23 | không hợp lệ |
| T46 | 22 | 32 | 0 · 0.0 | 0 · 0.0 | 7 · 14.9 | 7 · 14.9 | 2 · 1.3 (#47) | 9 · 2–14 | 69/69 | kém tay 2 |
| T47 | 5 | 6 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#27) | 0 · 0–0 | 69/69 | bằng tay |
| T48 | 9 | 12 | 0 · 0.0 | 0 · 0.0 | 1 · 9.2 | 0 · 0.0 | 0 · 0.0 (#2) | 0 · 0–2 | 69/69 | bằng tay |
| T49 | 10 | 10 | 1 · 6.4 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 | 0 · 0.0 (#58) | 0 · 0–0 | 69/69 | bằng tay |
| T50 | 32 | 54 | 2 · 2.3 | 3 · 3.6 | 4 · 4.0 | 4 · 3.5 | 2 · 1.4 (#36) | 6 · 2–16 | 69/69 | hơn tay 1 |
| T50h (logic viết tay) | 32 | 54 | 2 · 2.3 | 3 · 3.6 | 6 · 9.4 | 4 · 8.2 | 4 · 8.2 (#40) | 10 · 4–16 | 69/69 | kém tay 1 |

## Bố trí theo refkit, và điểm kit có đoán được via không

Điểm bố trí refkit 0–100 (vệ tinh sát chân đích, connector sát cạnh, giao cắt, mật độ). ρ: tương quan hạng với số via của trọng tài.

| Bài | refkit bố trí: tay | kit chọn | tốt nhất | trung vị | ρ điểm kit | ρ giao cắt | ρ refkit | Seed đầu tiên đạt mức tay | Trừ điểm bố trí nhiều nhất (trung bình/seed) | s/seed |
|---|---|---|---|---|---|---|---|---|---|---|
| T01 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 1 | P_SAT_GAP 7.2 | 18 |
| T02 | 100.0 | 87.5 | 87.5 | 87.5 | – | – | – | – | P_SAT_GAP 12.5 | 22 |
| T03 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 16 | – | 22 |
| T04 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | – | 21 |
| T05 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | P_SAT_GAP 5.5, P_SAT_ORIENT 2.7 | 17 |
| T06 | 100.0 | 92.0 | 92.0 | 92.0 | – | – | – | – | P_CROSS 11.7, P_SAT_GAP 4.3 | 35 |
| T07 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | P_CROSS 0.5 | 16 |
| T08 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | – | 17 |
| T09 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | P_CROSS 0.1 | 13 |
| T10 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | – | 11 |
| T11 | 100.0 | 85.4 | 94.5 | 94.5 | -0.68 | 0.86 | -0.7 | 0 | P_SAT_GAP 5.7, P_CROSS 0.2 | 19 |
| T12 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | P_CROSS 0.3 | 12 |
| T13 | 100.0 | 79.2 | 79.2 | 79.2 | – | – | – | – | P_SAT_GAP 16.6, P_SAT_ORIENT 4.2 | 39 |
| T14 | 100.0 | 95.4 | 95.4 | 95.4 | – | – | – | 0 | P_SAT_GAP 4.6 | 17 |
| T15 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | – | 15 |
| T16 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | – | 22 |
| T17 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | P_CROSS 3.7 | 18 |
| T18 | 100.0 | 100.0 | 100.0 | 100.0 | 0.81 | 0.81 | -0.81 | 0 | P_CROSS 0.5 | 18 |
| T19 | 100.0 | 100.0 | 96.0 | 96.0 | 0.83 | 0.98 | -0.98 | 2 | P_CROSS 6.0 | 23 |
| T20 | 99.4 | 96.0 | 96.0 | 88.0 | 0.32 | 0.4 | -0.39 | 1 | P_CROSS 9.7 | 25 |
| T21 | 94.4 | 87.7 | 87.7 | 87.7 | – | – | – | 0 | P_SAT_GAP 12.3 | 15 |
| T22 | 98.0 | 60.3 | 66.9 | 63.5 | – | – | – | – | P_CROSS 18.6, P_SAT_GAP 10.0 | 74 |
| T22r | 98.0 | 69.8 | 69.8 | 66.9 | – | – | – | – | P_CROSS 15.6, P_SAT_GAP 11.1 | 91 |
| T23 | 94.4 | 75.7 | 75.7 | 75.7 | 0.74 | – | – | 0 | P_SAT_GAP 12.3, P_CROSS 12.0 | 37 |
| T24 | 100.0 | 90.0 | 90.0 | 90.0 | -0.16 | 0.2 | 0.07 | – | P_SAT_GAP 9.0, P_SAT_ORIENT 0.5 | 29 |
| T25 | 100.0 | 96.0 | 88.0 | 88.0 | -0.33 | – | – | – | P_CROSS 9.0 | 35 |
| T26 | 100.0 | 100.0 | 100.0 | 100.0 | 0.66 | 0.36 | -0.37 | – | P_CROSS 5.2, P_SAT_GAP 0.3 | 65 |
| T27 | 98.4 | 96.5 | 76.5 | 96.5 | 0.13 | -0.08 | 0.09 | 20 | P_CROSS 6.9, P_SAT_GAP 3.7 | 128 |
| T28 | 100.0 | 88.0 | 88.0 | 88.0 | 0.04 | 0.03 | -0.15 | 0 | P_CROSS 13.7 | 39 |
| T29 | 100.0 | 96.0 | 96.0 | 80.2 | – | – | – | 0 | P_SAT_GAP 19.8, P_CROSS 4.6 | 16 |
| T30 | 100.0 | 100.0 | 100.0 | 100.0 | 0.39 | 0.33 | -0.29 | 1 | P_SAT_GAP 0.9, P_CROSS 0.6 | 31 |
| T31 | 100.0 | 92.0 | 94.4 | 80.0 | 0.5 | 0.54 | -0.49 | 5 | P_CROSS 14.0, P_SAT_GAP 2.1 | 51 |
| T32 | 100.0 | 100.0 | 99.9 | 96.0 | 0.66 | 0.68 | -0.39 | 0 | P_CROSS 6.0, P_SAT_GAP 1.4 | 61 |
| T33 | 100.0 | 100.0 | 100.0 | 100.0 | 0.28 | 0.25 | -0.07 | 4 | P_CROSS 1.3 | 61 |
| T34 | 100.0 | 39.6 | 62.5 | 62.5 | – | – | – | – | P_SAT_GAP 26.0, P_SAT_ORIENT 12.5 | 34 |
| T34r | 100.0 | 96.0 | 96.0 | 96.0 | – | – | – | – | P_CROSS 4.4 | 26 |
| T35 | 96.4 | 100.0 | 100.0 | 100.0 | 0.23 | 0.15 | -0.31 | 0 | P_CROSS 1.3 | 21 |
| T36 | 100.0 | 100.0 | 100.0 | 100.0 | 0.19 | 0.16 | -0.15 | 0 | P_CROSS 1.6, P_SAT_GAP 1.1 | 15 |
| T37 | 99.6 | 100.0 | 97.2 | 94.8 | 0.44 | 0.42 | -0.43 | 14 | P_CROSS 7.1, P_SAT_GAP 0.5 | 156 |
| T38 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | – | 21 |
| T39 | 100.0 | 100.0 | 100.0 | 100.0 | 0.24 | 0.3 | 0.04 | 0 | P_CROSS 0.3 | 22 |
| T40 | 96.8 | 93.0 | 93.0 | 93.0 | 0.25 | 0.39 | -0.4 | 0 | P_SAT_GAP 7.0, P_CROSS 0.7 | 31 |
| T41 | 100.0 | 100.0 | 100.0 | 100.0 | – | – | – | 0 | P_CROSS 1.2 | 19 |
| T42 | 94.4 | 87.7 | 87.7 | 87.7 | 0.66 | 0.64 | – | 9 | P_SAT_GAP 12.3 | 89 |
| T43 | 89.9 | 100.0 | 100.0 | 100.0 | – | – | – | – | – | 42 |
| T44 | 94.5 | 95.5 | 95.5 | 95.5 | -0.88 | -0.89 | 0.37 | 1 | P_SAT_GAP 4.5, P_CROSS 0.4 | 97 |
| T45 | 100.0 | 80.0 | 80.0 | 80.0 | – | – | – | – | P_CROSS 20.0 | 33 |
| T46 | 78.8 | 79.7 | 79.7 | 79.7 | 0.42 | 0.39 | -0.45 | – | P_CROSS 19.1, P_SAT_GAP 0.4 | 138 |
| T47 | 100.0 | 100.0 | 100.0 | 71.0 | – | – | – | 0 | P_SAT_GAP 18.0, P_CROSS 3.4 | 16 |
| T48 | 100.0 | 100.0 | 100.0 | 100.0 | -0.33 | -0.45 | 0.36 | 1 | P_CROSS 1.9 | 20 |
| T49 | 89.9 | 90.0 | 90.0 | 90.0 | – | – | – | 0 | P_SAT_GAP 10.0 | 15 |
| T50 | 97.1 | 97.7 | 93.7 | 93.7 | 0.56 | 0.37 | -0.38 | 36 | P_CROSS 5.0, P_SAT_GAP 2.3 | 181 |
| T50h | 97.1 | 96.1 | 96.1 | 96.1 | 0.53 | 0.48 | -0.28 | – | P_SAT_GAP 3.9, P_CROSS 3.0 | 200 |

## Bài tool chưa tự làm tốt (cần quyết định tay hoặc sửa tool)

| Bài | Vì sao | Seed hỏng vì | Net hay bị hở |
|---|---|---|---|
| T02 | không seed nào hợp lệ | chưa đặt hết 23, còn nối hở 23 | VBUS 23, CC2 1 |
| T06 | không seed nào hợp lệ | chưa đặt hết 23, còn nối hở 23 | +5V 23, VEXT 23 |
| T13 | không seed nào hợp lệ | chưa đặt hết 23, còn nối hở 23 | +3V3 23, +5V 23 |
| T22 | không seed nào hợp lệ | chưa đặt hết 23, còn nối hở 23, DRC lỗi 23 | IO0 23 |
| T22r | không seed nào hợp lệ | chưa đặt hết 22, còn nối hở 22, DRC lỗi 22 | IO0 22, USB_DN 2, USB_DP 1 |
| T24 | seed tốt nhất vẫn kém placement tay 2 via | – | – |
| T25 | seed tốt nhất vẫn kém placement tay 2 via | còn nối hở 35 | USB_DN 19, USB_DP 15, +5V 1 |
| T26 | seed tốt nhất vẫn kém placement tay 2 via | còn nối hở 3, GND hở 3 | USB_DN 3 |
| T34 | không seed nào hợp lệ | chưa đặt hết 23, còn nối hở 23 | +5V 23, BUZ_N 23 |
| T34r | không seed nào hợp lệ | chưa đặt hết 22, còn nối hở 22 | +5V 22, BUZ_N 22 |
| T43 | seed tốt nhất vẫn kém placement tay 2 via | – | – |
| T45 | không seed nào hợp lệ | chưa đặt hết 23, còn nối hở 23 | +3V3 23, SPI_CS 23, SPI_MISO 23, SPI_MOSI 23 |
| T46 | seed tốt nhất vẫn kém placement tay 2 via | – | – |

## Sự cố công cụ

Không có.

## Tệp trong thư mục này

- `results.jsonl`: từng kết quả, mỗi dòng một placement (trường: xem `kitbench/README.md`)
- `summary.json`: số liệu của báo cáo này, theo từng bài
- `best/`: placement tốt nhất của từng bài (chỉ có trong thư mục kết quả đã lưu, tạo bằng `keep_results.py`)
- trong một lần chạy đang dở còn có `progress.log`, `status.json`, `cases/<bài>/judge/seed<n>/` (board đã đặt và đã đi dây thử của 6 seed đầu và 5 seed tốt nhất), `reference/<bài>/`; dừng sớm bằng một tệp rỗng tên `STOP`

