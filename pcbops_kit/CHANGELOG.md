# CHANGELOG

## 0.2.0 — 16/12/2026 (phản ví dụ)

29 phản ví dụ (`tests/counterexamples.py`, `COUNTEREXAMPLES.md`): bản 0.1.0 xử lý đúng 11/29, bản này 29/29. Thay đổi:

- Bước kiểm spec trước khi động vào board: khoá lạ (gõ nhầm) → cảnh báo; giá trị ngoài miền (dòng âm, `grid`/`pitch`/`width` ≤ 0,
  `fab.via` sai) → lỗi mã 1; net GND, net của `pairs`/`match`/`planes.regions`/`power.routes` không có → lỗi mã 1; net/pad tham chiếu
  trong `fence_nets`/`entries` không có, `zdiff` thiếu `stackup` → cảnh báo. Mọi cảnh báo là một việc (mã thoát 2).
- Không còn ghi đè mặc định: thiếu `out` → `<pcb>.ops.kicad_pcb`; `out` trùng `pcb` cần `"overwrite": true`.
- Cặp vi sai: kiểm net của bốn pad `from`/`to` (thứ tự [P, N]); kiểm pad nằm trên lớp của cặp; đồng phải nằm trong Edge.Cuts và cách mép ≥ `fab.edge`.
- `match`: net bị đứt giữa hai pad của `between` → lỗi rõ ràng thay vì dùng tổng chiều dài.
- `power`: kiểm H19 — mỗi cụm via đổi lớp phải chịu được dòng của net/nhánh (`geom.via_amps`, IPC-2221 thành lỗ mạ); hộp `branches` không trùng track nào → cảnh báo.
- `planes`: board không có Edge.Cuts → lỗi rõ ràng (KiCad trả hộp bao, không phải đường bao).
- Bộ chạy phản ví dụ diệt cả cây tiến trình khi hết giờ (tiến trình con giữ pipe làm treo bộ chạy).

## 0.1.0 — 16/12/2026

Bản đầu, tách từ `refkit/ops.py` của repo Training thành kit độc lập (không cần dataset, plan.json hay refkit).

Tính năng: planes (GND + vùng plane nguồn), power (trace mồi, pour theo dòng IPC-2221, nhánh, lối vào pad, luật khe = w, dời via
GND trong khe w), pairs (cặp vi sai từ một đường tâm, vát góc, đuôi tự hẹp, kiểm khe, hoàn lại khi xung đột), match (đo theo đường
đi, meander vát 45°, trượt dọc đoạn, chia nhiều đoạn, hoàn lại khi nhóm không đạt), stitch (via cạnh pad, hàng via bọc, lưới,
via tay có lý do từ chối), check (DRC, chạc 90°, pour thắt + vật cản, chiều dài, trở kháng ước tính), mã thoát 0/2/1, lỗi dạng JSON.

### Lỗi tìm thấy và sửa trong lúc tự kiểm (trước khi giao)

| # | Lỗi | Phát hiện bởi | Sửa |
|---|---|---|---|
| 1 | Via khâu rơi vào vùng cấm via nằm trong footprint (anten module ESP32) | DRC `items_not_allowed` ở ví dụ T50 | đọc mọi rule area của board và footprint; cấm via/track theo cờ của vùng |
| 2 | Pad GND bị kẹp giữa hai track không được via vì chỗ hợp lệ duy nhất nằm trong courtyard linh kiện khác | corpus T25 (1 chưa nối) | lượt hai cho via cạnh pad vào courtyard khác, ghi rõ trong báo cáo |
| 3 | Danh sách vật cản của pour bị thắt bỏ qua mọi đồng GND, trong khi luật khe w chỉ miễn **zone** GND | T37: báo vật cản sai, thủ phạm thật là via GND | via/track GND được kể; thêm gợi ý `relocate_gnd_vias` |
| 4 | Gọi qua pipe (agent harness) thì lệnh im lặng, mã 1: in tiếng Việt ra stdout cp1252 | chạy từ subprocess | ép stdout/stderr UTF-8 |
| 5 | Python của KiCad bỏ qua `PYTHONPATH` (file `._pth`): chỉ chạy được khi đứng trong thư mục kit | chạy từ thư mục khác | `run.cmd` gọi thẳng `pcbops/__main__.py`, file này tự thêm thư mục kit vào `sys.path`; xoá `PYTHONHOME` kế thừa |
| 6 | Cặp vi sai không ghi được nhưng track cũ trong `clear_box` đã bị xoá, board còn chỗ chưa nối; `match` vẫn chạy trên board dở | bài cặp 90 Ω trên board 4 lớp | hoàn lại track cũ; bỏ qua `match` của cặp chưa ghi |
| 7 | Đuôi cặp vi sai 0,34 mm không lọt hàng pad USB-C bước 0,5 mm | như trên | đuôi tự hẹp bằng cạnh nhỏ của pad (`tail_width`) |
| 8 | Chiều dài net = tổng mọi track, tính cả đoạn chữ U nối A6/B6 của USB-C: lệch báo sai, có lúc "đạt" do trùng hợp | corpus: 5 cặp USB "lệch 0,77 mm" | đo theo đường đi trên đồ thị đồng giữa hai pad; meander chỉ trên đoạn thuộc đường đi |
| 9 | Meander luôn đặt giữa đoạn, chỗ thường vướng chân IC | cặp 90 Ω T24 | trượt bướu dọc đoạn tìm chỗ trống |
| 10 | Đếm "pad GND đã có via" tính cả via tín hiệu | script chấm báo C8.2 thiếu via, tool không | chỉ đếm via GND; chân xuyên lỗ GND tính theo mép chân |
| 11 | Vòng tìm via cạnh pad dừng cứng ở 6 vòng, không đi hết `pad_reach` | T21 | số vòng theo `pad_reach` |
| 12 | `stitch` bị bỏ qua (chưa có plane) mà không có dòng `!` | lệnh lẻ `stitch` | dòng `!` và tính vào số việc còn lại |
