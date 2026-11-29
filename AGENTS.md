# Quy trình routing của Training

**2026-11-29 — RETIRED EXPERIMENT:** Owner has switched to one continuous agent. This branch's multi-agent controller, external API and handoff workflows are archived, not an active execution path. Use [LayoutRule single-agent pipeline, pinned revision](https://github.com/Hai2111/LayoutRule/blob/03520549e655257f47c38867122fa7e7c6517cbd/SINGLE_AGENT_PIPELINE.md) as the canonical process. Preserve historical artifacts, PCB baseline and user feedback. Do not start legacy reviewer sessions or API jobs. No new benchmark is assigned.


## Điều kiện bắt buộc trước routing

- Tuyệt đối không sửa, thêm hoặc đi lại bất kỳ tuyến nào trên PCB Training trước khi kiểm thử reference design phù hợp. Áp dụng cả cho candidate thử nghiệm, chỉnh via và thay đổi vùng đồng phục vụ đường hồi.
- Tìm và mở CAD gốc của reference, ưu tiên cùng linh kiện, chức năng và số lớp. Ghi phiên bản, quan sát plot các lớp đồng, chạy kiểm tra KiCad với dữ liệu có sẵn và đo đúng tuyến hoặc vòng dòng muốn học. Ghi giới hạn của kiểm thử. Chỉ đọc tài liệu, liệt kê repo hoặc xem ảnh sản phẩm chưa đáp ứng điều kiện.
- Trước mỗi đợt route, lưu kết quả đối chiếu reference với PCB Training và phép thử sẽ dùng để chứng minh cải thiện. Nếu thiếu CAD hoặc chưa kiểm thử được phần liên quan, dừng routing và tiếp tục tìm reference.

## Thực hiện routing

- Cấm sử dụng Freerouting ở mọi bước, kể cả chạy thử, route một phần, đề xuất tuyến và nhập kết quả từ Freerouting. Hướng dẫn, script và kết quả Freerouting cũ trong repo chỉ dùng để truy vết lịch sử.
- Agent phải trực tiếp quyết định đường vào và ra pad, hành lang, lớp đồng, bề rộng, điểm đặt via và cách giữ đường hồi. Có thể đi dây bằng KiCad Interactive Router dưới sự điều khiển của agent hoặc dùng API KiCad để đặt các đoạn và via theo hình học do agent lựa chọn. DRC và các script đo hình học dùng để kiểm chứng.
- Với mỗi thay đổi, ghi net hoặc vùng được sửa, lý do kỹ thuật và cái giá phải đánh đổi. Xem ảnh thật của từng lớp đồng trước và sau khi refill, rồi chạy KiCad DRC và đối chiếu PCB với schematic trước khi chọn candidate.
- Ưu tiên phương án cùng lớp nếu hành lang hợp lý. Chỉ đổi lớp khi so sánh cho thấy lợi ích cụ thể về thoát pad, khoảng hở hoặc đường hồi. Xét độ dài, số via và hình học vùng đồng cùng nhau. LayoutRule là nguồn tham khảo để kiểm tra giả thuyết.
