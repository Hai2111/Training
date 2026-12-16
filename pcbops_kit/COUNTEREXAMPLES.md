# Phản ví dụ cho pcbops

Mỗi phản ví dụ là một đầu vào cố ý gây khó, kèm **hành vi đúng mong đợi**. Ca "đạt" = tool làm đúng (từ chối rõ ràng, cảnh báo,
hoặc không làm hỏng board); ca "trượt" = tool im lặng cho kết quả sai, treo, ghi đè, hoặc báo "sạch" khi thiết kế có vấn đề.
Chạy: `tests\run_counterexamples.cmd` (Python của KiCad, ~9 phút) hoặc `tests\run_counterexamples.cmd C01 C08`. Báo cáo:
`tests/counterexamples_report.json`. Mỗi ca chạy `run.cmd` trong tiến trình riêng, giới hạn 120 s, hết giờ thì diệt cả cây tiến trình.

## Bản 0.3.0 (16/12): thêm 3 phản ví dụ, **32/32** đạt

| Ca | Nhóm | Hành vi đúng | 0.3.0 |
|---|---|---|---|
| C30_smps_hot_loop_not_closed | nguồn xung | bỏ đồng đổ GND lớp trên của buck T53: vòng nóng không còn khép trên một lớp → `smps` báo CHƯA ĐẠT (mã 2) | ĐẠT (mã 2) |
| C31_smps_fb_under_sw | nguồn xung | track FB lớp dưới chạy ngay dưới nút SW của buck T56: `smps` báo net yên chồng SW ở lớp kia (mã 2) | ĐẠT (mã 2) |
| C32_lga_pad_gap_rule | bước nhỏ | board LGA-12 (T58) với `.kicad_dru` trống: tool tự thêm luật `PAD_GAP_U1`, DRC 0 lỗi | ĐẠT (mã 0) |

29 ca cũ chạy lại trên corpus mới (41 bài cũ dựng lại theo sổ luật 16/12): vẫn 29/29.

## Kết quả: bản 0.1.0 (`10b5b2a`) → bản 0.2.0

**11/29 → 29/29** phản ví dụ được xử lý đúng.

| Ca | Nhóm | Hành vi đúng | 0.1.0 | 0.2.0 |
|---|---|---|---|---|
| C01_pair_pads_swapped | đầu vào sai | from của P là pad thuộc net N: từ chối (mã 1), không nối chập hai net | TRƯỢT (mã 2) | ĐẠT (mã 1) |
| C02_pair_layer_without_pads | hình học | cặp trên B.Cu trong khi pad là SMD ở F.Cu: không ghi, nói rõ pad không nằm trên lớp | TRƯỢT (mã 0) | ĐẠT (mã 2) |
| C03_pair_through_keepout | hình học | đường tâm đi qua vùng cấm track: không ghi, có 'keepout' trong chỗ xung đột | ĐẠT (mã 2) | ĐẠT (mã 2) |
| C04_segment_outside_board | hình học | đoạn track nằm ngoài Edge.Cuts phải bị coi là xung đột | TRƯỢT (mã 0) | ĐẠT (mã 0) |
| C05_typo_top_level_key | báo sạch nhưng sai | khoá 'stich' gõ nhầm: cảnh báo khoá lạ và không báo sạch | TRƯỢT (mã 2) | ĐẠT (mã 2) |
| C06_typo_sub_key | báo sạch nhưng sai | khoá con 'grd' gõ nhầm trong stitch: cảnh báo | TRƯỢT (mã 0) | ĐẠT (mã 2) |
| C07_default_out_overwrites_input | đầu vào sai | spec không có 'out': không được ghi đè board đầu vào | TRƯỢT (mã 0) | ĐẠT (mã 0) |
| C08_grid_zero | đầu vào sai | stitch.grid = 0: từ chối ngay (mã 1), không treo | TRƯỢT (mã timeout) | ĐẠT (mã 1) |
| C09_negative_current | đầu vào sai | dòng âm: từ chối (mã 1) | TRƯỢT (mã 2) | ĐẠT (mã 1) |
| C10_ground_net_missing | đầu vào sai | ground = 'GNDA' không có trên board: lỗi nói rõ net không tồn tại | TRƯỢT (mã 1) | ĐẠT (mã 1) |
| C11_match_unknown_net | đầu vào sai | match có net không tồn tại: lỗi nói rõ tên net | TRƯỢT (mã 2) | ĐẠT (mã 1) |
| C12_match_open_net | báo sạch nhưng sai | net bị đứt giữa hai pad của between: báo không có đường nối, không âm thầm dùng tổng chiều dài | TRƯỢT (mã 2) | ĐẠT (mã 1) |
| C13_power_through_one_via | báo sạch nhưng sai | 3 A đổi lớp qua 1 via: cảnh báo số via không đủ dòng (H19) | TRƯỢT (mã 2) | ĐẠT (mã 2) |
| C14_zdiff_without_stackup | báo sạch nhưng sai | pair có zdiff nhưng spec không có stackup: cảnh báo trở kháng không được kiểm | TRƯỢT (mã 0) | ĐẠT (mã 2) |
| C15_match_pitch_zero | đầu vào sai | match.pitch = 0: từ chối rõ ràng, không lỗi chia cho 0 | TRƯỢT (mã 1) | ĐẠT (mã 1) |
| C16_branch_box_matches_nothing | báo sạch nhưng sai | box của branches không chứa track nào (gõ nhầm toạ độ): cảnh báo | TRƯỢT (mã 2) | ĐẠT (mã 2) |
| C17_entry_pad_typo | báo sạch nhưng sai | entries trỏ tới pad không có ('J1.A99'): cảnh báo | TRƯỢT (mã 2) | ĐẠT (mã 2) |
| C18_fence_net_typo | báo sạch nhưng sai | fence_nets có net không tồn tại: cảnh báo | TRƯỢT (mã 2) | ĐẠT (mã 2) |
| C19_no_edge_cuts | đầu vào sai | board không có Edge.Cuts: planes từ chối rõ ràng | TRƯỢT (mã 2) | ĐẠT (mã 1) |
| C20_huge_current | báo sạch nhưng sai | 50 A trên board 13 x 15 mm: không được báo sạch | ĐẠT (mã 2) | ĐẠT (mã 2) |
| C21_manual_via_outside | hình học | via tay ngoài board: từ chối kèm lý do | ĐẠT (mã 2) | ĐẠT (mã 2) |
| C22_pair_path_not_45 | đầu vào sai | đường tâm có đoạn lệch 45°: không ghi, báo lỗi đường tâm, track cũ được hoàn lại | ĐẠT (mã 2) | ĐẠT (mã 2) |
| C23_pair_tails_would_cross | hình học | đường tâm vòng xuống dưới pad đích làm đuôi P/N có thể cắt nhau: không bao giờ ghi ra chập (DRC 0 lỗi) | ĐẠT (mã 2) | ĐẠT (mã 2) |
| C24_meander_beside_keepout | hình học | vùng cấm track ngay cạnh đoạn dài duy nhất: meander không được lấn vào (không thêm lỗi DRC nào dính track USB) | ĐẠT (mã 2) | ĐẠT (mã 2) |
| C25_board_level_via_keepout | hình học | vùng cấm via cấp board rộng giữa board: stitch không đặt via GND nào trong đó | ĐẠT (mã 2) | ĐẠT (mã 2) |
| C26_entry_longer_than_track | đầu vào sai | entries 50 mm (dài hơn cả track): không lỗi, không DRC lỗi | ĐẠT (mã 2) | ĐẠT (mã 2) |
| C27_unicode_space_path | môi trường | thư mục có dấu tiếng Việt và dấu cách: chạy bình thường, có file kết quả | ĐẠT (mã 0) | ĐẠT (mã 0) |
| C28_overwrite_opt_in | đầu vào sai | overwrite: true với out trùng pcb: được phép, file đầu vào được ghi lại | ĐẠT (mã 0) | ĐẠT (mã 0) |
| C29_repeatable | môi trường | chạy cùng spec hai lần: cùng số via, cùng pour, cùng kết quả kiểm | ĐẠT (mã 2) | ĐẠT (mã 2) |

## Bản 0.1.0 sai thế nào (đã sửa)

- **Treo vô hạn** khi `stitch.grid` = 0 (C08); lỗi thô `ZeroDivisionError` khi `match.pitch` = 0 (C15), `IndexError` khi net GND sai tên (C10).
- **Ghi đè board đầu vào** khi spec không có `out` (C07). Nay mặc định ghi `<pcb>.ops.kicad_pcb`; ghi đè phải khai `"overwrite": true` (C28).
- **Nối chập hai net** khi `from` của P là pad của N (C01): tool ghi track DP vào pad DN. Nay kiểm net của cả bốn pad `from`/`to`.
- Ghi cặp vi sai trên **B.Cu tới pad SMD ở F.Cu** và báo OK (C02). Nay kiểm pad có nằm trên lớp của cặp.
- Đoạn track **ra ngoài Edge.Cuts** không bị coi là xung đột (C04); board **không có Edge.Cuts** vẫn dựng plane theo hộp bao (C19).
- **Gõ nhầm im lặng**: khoá `stich`/`grd` (C05, C06), net trong `match`/`fence_nets` (C11, C18), pad trong `entries` (C17), hộp `branches` không trùng track nào (C16), dòng âm (C09). Nay có bước kiểm spec: lỗi chắc chắn → mã 1; tham chiếu không có → cảnh báo (mã 2).
- Net **bị đứt** giữa hai pad của `between`: âm thầm dùng tổng chiều dài (C12). Nay báo không có đường nối.
- **3 A đổi lớp qua 1 via** không cảnh báo (C13). Nay kiểm H19: mỗi cụm via phải chịu được dòng đi qua (IPC-2221 cho thành lỗ mạ, ước tính an toàn).
- `zdiff` khai nhưng thiếu `stackup` thì trở kháng **không được kiểm mà không nói** (C14).

## Phát hiện phụ

- Phép kiểm H19 mới bắt được trên board tham chiếu T37 (bài E2): nhánh +5V xuống B.Cu qua **một via 0,3 mm** (~1 A) ở mỗi đầu,
  trong khi spec khai cả net 2 A. Nếu nhánh đó chỉ nuôi MCU thì khai `branches` với dòng nhỏ; nếu thật sự mang 2 A thì board cần ≥ 3 via mỗi chỗ.

## Phản ví dụ CHƯA xử lý (giới hạn đã biết)

- Dòng điện, trở kháng yêu cầu, hành lang của cặp do agent khai: tool không biết agent khai sai về mặt điện (chỉ kiểm hình học và miền giá trị).
- Meander bù lệch trong cặp vi sai làm hở ghép cặp cục bộ và đổi trở kháng tại chỗ bướu: tool không cảnh báo.
- Dòng qua via, bề rộng pour, trở kháng đều là công thức ước tính (IPC-2221, IPC-2141A), không phải mô phỏng nhiệt hay trường.
- Board hơn 2 lớp đồng: plane và via chỉ xét F.Cu/B.Cu.
- Phản ví dụ được dựng trên 7 board Training (T01, T03, T24, T50, T53, T56, T58); chưa thử trên board thật lớn.
- `smps` chỉ đo theo spec agent khai (pad của vòng nóng, net yên): khai thiếu pad hay sai thứ tự thì phép đo đúng trên một vòng sai.
