# Quy trình routing của Training

## Mandatory engineering-driven method — upstream adoption

Before the next layout task/resume and every layout-related commit, read the pinned [ENGINEERING_DRIVEN_LAYOUT.md](https://github.com/Hai2111/LayoutRule/blob/85ef8be4ef7beb3c27767c42ff4d0bf86aca6608/ENGINEERING_DRIVEN_LAYOUT.md) and the applicable canonical sources. This is the owner-requested method proposed in [LayoutRule PR #10](https://github.com/Hai2111/LayoutRule/pull/10); adopt the approved upstream revision when merged and record the exact SHA in the existing manifest. Until approved, use it as a working experiment, not as a new canonical electrical rule or override of existing requirements. Record one concrete application and its evidence in the current ledger and link it in the commit/PR description. Do not claim convergence from iteration counts or DRC alone. No extra reviewer or gate; existing reference CAD preflight, native checks and Freerouting ban remain binding.


## Điều kiện bắt buộc trước routing

- Tuyệt đối không sửa, thêm hoặc đi lại bất kỳ tuyến nào trên PCB Training trước khi kiểm thử reference design phù hợp. Áp dụng cả cho candidate thử nghiệm, chỉnh via và thay đổi vùng đồng phục vụ đường hồi.
- Tìm và mở CAD gốc của reference, ưu tiên cùng linh kiện, chức năng và số lớp. Ghi phiên bản, quan sát plot các lớp đồng, chạy kiểm tra KiCad với dữ liệu có sẵn và đo đúng tuyến hoặc vòng dòng muốn học. Ghi giới hạn của kiểm thử. Chỉ đọc tài liệu, liệt kê repo hoặc xem ảnh sản phẩm chưa đáp ứng điều kiện.
- Trước mỗi đợt route, lưu kết quả đối chiếu reference với PCB Training và phép thử sẽ dùng để chứng minh cải thiện. Nếu thiếu CAD hoặc chưa kiểm thử được phần liên quan, dừng routing và tiếp tục tìm reference.

## Thực hiện routing

- Cấm sử dụng Freerouting ở mọi bước, kể cả chạy thử, route một phần, đề xuất tuyến và nhập kết quả từ Freerouting. Hướng dẫn, script và kết quả Freerouting cũ trong repo chỉ dùng để truy vết lịch sử.
- Agent phải trực tiếp quyết định đường vào và ra pad, hành lang, lớp đồng, bề rộng, điểm đặt via và cách giữ đường hồi. Có thể đi dây bằng KiCad Interactive Router dưới sự điều khiển của agent hoặc dùng API KiCad để đặt các đoạn và via theo hình học do agent lựa chọn. DRC và các script đo hình học dùng để kiểm chứng.
- Với mỗi thay đổi, ghi net hoặc vùng được sửa, lý do kỹ thuật và cái giá phải đánh đổi. Xem ảnh thật của từng lớp đồng trước và sau khi refill, rồi chạy KiCad DRC và đối chiếu PCB với schematic trước khi chọn candidate.
- Ưu tiên phương án cùng lớp nếu hành lang hợp lý. Chỉ đổi lớp khi so sánh cho thấy lợi ích cụ thể về thoát pad, khoảng hở hoặc đường hồi. Xét độ dài, số via và hình học vùng đồng cùng nhau. LayoutRule là nguồn tham khảo để kiểm tra giả thuyết.
