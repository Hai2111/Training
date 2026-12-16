# Báo cáo tự kiểm — pcbops 0.3.0 (16/12/2026)

Máy: Windows, KiCad 10.0 (Python và kicad-cli đi kèm). Lệnh: `tests\run_selftest.cmd` (cả ba phần). Kết quả: **157 phép đạt,
0 lỗi** (25 hình học thuần, 16 ví dụ, 116 trên corpus). Chi tiết từng board: `tests/corpus_report.json`.

Corpus là bộ 50 bài Training đã hiệu chỉnh 16/12: rút 9 bài lặp (T10, T12, T19, T20, T30, T31, T39, T42, T44), thêm 9 bài mới
T51–T59 (LDO S-1335 SOT-23-5, sạc MCP73831, 3 buck + 1 boost, cây nguồn buck + LDO, cảm biến LGA-12/DFN-4, bảo vệ pin SNT-6A + UDFN6).
41 bài cũ cũng được dựng lại (sổ luật 16/12) nên số liệu không so trực tiếp được với bản 0.2.0.

Phản ví dụ (`tests\run_counterexamples.cmd`): **32/32** được xử lý đúng (thêm C30–C32 cho nguồn xung và footprint bước nhỏ). Xem `COUNTEREXAMPLES.md`.

## Hình học thuần (`--pure`, chạy cả trong CI, không cần KiCad)

Meander thêm đúng 0,05 / 0,3 / 1,0 / 2,5 mm (sai số < 2 µm), mọi đoạn bội số 45° kể cả trên đoạn chéo; đoạn quá ngắn trả None;
vát góc 90°; báo lỗi đường tâm gập quá 90° và đoạn lệch 45°; dogleg; IPC-2221 (3 A ≈ 1,37 mm); IPC-2141A (0,25/0,25 mm trên
1,5 mm ≈ 154 Ω; gợi ý 90 Ω trên 0,2 mm); quyết định "cần / không cần kiểm soát trở kháng" theo độ dài tới hạn.

## Ví dụ (`--examples`)

| Kịch bản | Kết quả |
|---|---|
| T01 bỏ zone + via, planes + power (nhánh, lối vào) + stitch | DRC 0/0, pour không thắt, w 1,4 / 0,55 / 0,55 mm, mã thoát 0 |
| T24 cặp USB từ đường tâm 3 điểm + match + stackup 2 lớp | ghi được, lệch 0,0 mm theo đường đi, "không cần kiểm soát trở kháng", DRC 0/0 |
| T50 bỏ zone + via, planes + stitch | DRC 0/0, 24 via cạnh pad + 2 via bọc RS-485 + 109 via lưới |
| T50 match nhóm SD 3 net không đủ chỗ | hoàn lại, board không đổi, mã thoát 2; nhóm 2 net đạt |
| Đường tâm cắt chân CH340C | không ghi, kể từng đoạn chạm chân nào; 6 track cũ trong `clear_box` được hoàn lại, 0 chưa nối; match bị bỏ qua |
| Cặp 90 Ω board 4 lớp (0,34/0,34 mm) | đuôi tự hẹp 0,3 mm qua hàng pad USB-C, Zdiff ≈ 89,7 Ω, DRC 0/0 |
| Spec sai pad | lỗi rõ ràng "không có pad J9.1" |

## Corpus 50 board Training 16/12 (`--corpus`)

| Phép | Kết quả |
|---|---|
| stitch: bỏ zone + via GND, planes (+ vùng BAT− của T59) + stitch | **50/50 board DRC 0 lỗi, 0 chưa nối**; 1855 via (270 cạnh pad, 5 bọc, 1580 lưới); 239 s; 10 pad GND ở 9 board chưa đặt được via trong 1 mm (T21, T22, T23, T27, T40, T49, T50, T54, T56 — bị chân linh kiện / mép board chặn, tool kể tên từng pad) |
| power: bỏ zone, dòng cả net, giữ via GND cũ | 25/25 board DRC 0/0; 12 board có pour bị thắt, được báo kèm vật cản (T01, T02, T03, T04, T13, T15, T37 và 5 bộ nguồn xung) |
| power + `relocate_gnd_vias` | 25/25 DRC 0/0; dời 88 via GND; còn 9 board có pour thắt (T01, T02, T03, T04, T13 do chân connector / track tín hiệu; T53, T54, T56, T57 do ô công suất SMPS dày — kit chưa có "ô công suất" H31, xem giới hạn) |
| smps: board gốc, đo theo spec của từng bộ nguồn (`corpus.json`) | **5/5 đạt**, DRC 0: vòng nóng khép một lớp, diện tích 5,714 / 10,148 / 9,811 / 4,993 / 5,212 mm² (T53 / T54 / T55 / T56 / T57) — trùng số đo của `refkit.smps` trong repo |
| footprint bước nhỏ | T58 (LGA-12 bước 0,5 mm) chạy cả ba phép với `.kicad_dru` trống: luật `PAD_GAP_U1` tự sinh, DRC 0/0 |
| match: bù lệch từng cặp vi sai (dung sai 0,05 mm, đo theo đường đi) | 11 cặp, **0 lỗi DRC, không board nào bị hỏng**; 8 cặp đạt (T24, T26, T27, T37: 0,737 → ≤ 0,001 mm; T28: 1,09 → 0; 3 cặp RS-485 vốn 0); 3 cặp không bù được (T03, T22, T25: net đi xuyên IC chống ESD nên hai đầu tự chọn không tương ứng — cần khai `between`; board giữ nguyên) |

## Bài đánh giá (`eval/`)

Không đổi so với 0.2.0 (5 bài trên T01, T24, T37, T50; board đầu vào nằm trong `eval/`, không lấy từ corpus).

## Chưa kiểm

- Board nhiều hơn 2 lớp đồng (chỉ ước tính trở kháng theo stackup khai báo; plane và via chỉ trên F.Cu/B.Cu).
- Linux/macOS (`run.sh` chưa chạy thử).
- Board lớn (> 50 × 50 mm, hàng trăm linh kiện): thời gian đổ via tăng theo diện tích × số vật cản.
- `smps` chỉ đo; chưa có phép tự đặt tụ / diode cho vòng nóng.
