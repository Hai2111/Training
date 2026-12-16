# Báo cáo tự kiểm — pcbops 0.2.0 (16/12/2026)

Máy: Windows, KiCad 10.0 (Python và kicad-cli đi kèm). Lệnh: `tests\run_selftest.cmd` (cả ba phần). Kết quả: **141 phép đạt,
0 lỗi** (chạy lại sau khi sửa theo phản ví dụ: vẫn 141/141). Chi tiết từng board: `tests/corpus_report.json`.

Phản ví dụ (`tests\run_counterexamples.cmd`): **29/29** được xử lý đúng (bản 0.1.0: 11/29). Xem `COUNTEREXAMPLES.md`.

## Hình học thuần (`--pure`, chạy cả trong CI, không cần KiCad)

Meander thêm đúng 0,05 / 0,3 / 1,0 / 2,5 mm (sai số < 2 µm), mọi đoạn bội số 45° kể cả trên đoạn chéo; đoạn quá ngắn trả None;
vát góc 90°; báo lỗi đường tâm gập quá 90° và đoạn lệch 45°; dogleg; IPC-2221 (3 A ≈ 1,37 mm); IPC-2141A (0,25/0,25 mm trên
1,5 mm ≈ 154 Ω; gợi ý 90 Ω trên 0,2 mm); quyết định "cần / không cần kiểm soát trở kháng" theo độ dài tới hạn.

## Ví dụ (`--examples`)

| Kịch bản | Kết quả |
|---|---|
| T01 bỏ zone + via, planes + power (nhánh, lối vào) + stitch | DRC 0/0, pour không thắt, w 1,4 / 0,55 / 0,55 mm, mã thoát 0 |
| T24 cặp USB từ đường tâm 3 điểm + match + stackup 2 lớp | ghi được, lệch 0,0 mm theo đường đi, "không cần kiểm soát trở kháng" (16 mm < 119 mm), DRC 0/0 |
| T50 bỏ zone + via, planes + stitch | DRC 0/0, 24 via cạnh pad + 2 via bọc RS-485 + 109 via lưới |
| T50 match nhóm SD 3 net thiếu 4,8 mm | hoàn lại, board không đổi, mã thoát 2; nhóm 2 net đạt 0,0 mm |
| Đường tâm cắt chân CH340C | không ghi, kể từng đoạn chạm chân nào; 6 track cũ trong `clear_box` được hoàn lại, 0 chưa nối; match bị bỏ qua |
| Cặp 90 Ω board 4 lớp (0,34/0,34 mm) | đuôi tự hẹp 0,3 mm qua hàng pad USB-C, Zdiff ≈ 89,7 Ω, lệch 1,127 → 0,002 mm, DRC 0/0 |
| Spec sai pad | lỗi rõ ràng "không có pad J9.1" |

## Corpus 50 board Training (`--corpus`)

| Phép | Kết quả |
|---|---|
| stitch: bỏ zone + via GND, planes + stitch | **50/50 board DRC 0 lỗi, 0 chưa nối**; 1914 via; 205 s cho 50 board; 13 pad GND ở 10 board chưa đặt được via trong 1 mm (bị chân linh kiện / mép board chặn — tool kể tên từng pad) |
| power: bỏ zone, dòng cả net, giữ via GND cũ | 19/19 board DRC 0/0; 9 board có pour bị thắt (được báo kèm vật cản) |
| power + `relocate_gnd_vias` | 19/19 DRC 0/0; dời 70 via GND; còn 6 board có pour thắt (T01, T02, T03, T04, T13, T30: vật cản là chân connector / track tín hiệu — cần `branches`/`entries` hoặc sửa layout, đúng như bài E1) |
| match: bù lệch từng cặp vi sai (dung sai 0,05 mm, đo theo đường đi) | 12 cặp, **0 lỗi DRC, không board nào bị hỏng**; 9 cặp đạt (T24, T26, T27, T37: 0,737 → ≤ 0,001 mm; T28: 1,09 → 0; 4 cặp RS-485 vốn 0); 3 cặp không bù được (T03, T22, T25: net đi xuyên IC chống ESD nên hai đầu tự chọn không tương ứng — cần khai `between`; board giữ nguyên) |

## Bài đánh giá (`eval/`)

Lời giải mẫu: 47/49 (2 điểm thưởng nhiều khả năng không làm được trên các board này: nhóm SD 3 net không đủ chỗ; pad C5.2 bị
chặn hẳn). Spec "ngây thơ" chỉ khai dòng cả net: E1 9/11, E2 7/10 (pour bị thắt) — bài phân biệt được cách dùng đúng và sai.

## Chưa kiểm

- Board nhiều hơn 2 lớp đồng (chỉ ước tính trở kháng theo stackup khai báo; plane và via chỉ trên F.Cu/B.Cu).
- Linux/macOS (`run.sh` chưa chạy thử).
- Board lớn (> 50 × 50 mm, hàng trăm linh kiện): thời gian đổ via tăng theo diện tích × số vật cản.
