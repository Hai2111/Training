# Đề xuất luật cho LayoutRule — cấm trace dưới bụng linh kiện, bắt buộc route theo ưu tiên và lặp placement

Trạng thái: **đề xuất, chưa được chủ repo duyệt**. Nguồn yêu cầu: chủ board, 2026-11-17, sau khi review V6/V7.
Bằng chứng: `reviews/candidates/v6_500mA` (SHA `eb1739eb…f287f`) so với `reviews/candidates/v8_claude` (SHA `d20916ca…3c72`).

## Luật đề xuất

**K1 (cứng). Không đi trace dưới thân linh kiện thụ động và linh kiện nhỏ.**
Trên lớp đặt linh kiện, không trace nào được nằm trong vùng giữa hai pad của R/C/L/D, dưới thân SOT-23, giữa hai chân liền kề của connector, hoặc dưới vỏ kim loại connector. Track của chính net trên pad chỉ được đi ra phía ngoài hoặc phía hông pad. Không có ngoại lệ "tín hiệu chậm".

**K2 (cứng). Cấm quy trình "route lần lượt, nối đủ thì xong".**
Một layout chỉ được báo hoàn thành khi mỗi mức ưu tiên đã qua tiêu chí riêng của nó, không phải khi hết ratsnest.

**K3. Thứ tự bắt buộc.**
1. Đặt linh kiện.
2. Route mức 1: cặp vi sai / tốc độ cao, vòng decoupling, reset, thạch anh. Không via, không đổi lớp, plane tham chiếu liền bên dưới.
3. Kiểm mức 1. Không đạt thì quay lại bước 1, không vá bằng đường vòng.
4. Route mức 2: trunk nguồn, đường tải, gate drive. Không via nếu tránh được; có via thì ≥ 2.
5. Route mức 3: tín hiệu chậm. Chỉ mức này được nhảy lớp, đoạn nhảy ngắn và không nằm dưới đường mức 1–2 mang dòng lớn.
6. Mỗi vòng lặp ghi lại: placement, lý do loại, số via, chiều dài lớp tham chiếu bị cắt.

**K4. Kiểm bằng máy.** Thêm phép kiểm `BODY-KEEPOUT` vào `tools/layout_audit.py`: FAIL nếu có đoạn track cắt vùng K1.

## Bằng chứng trước/sau

| | V6 | V8 |
|---|---:|---:|
| Đoạn track vi phạm K1 | 52 (17 cặp linh kiện/net) | 3 (một cầu D− 1 mm ở đầu pad J1) |
| USB lệch dài | 2,53 mm | 0,45 mm |
| Vòng lặp placement ghi lại | 0 | 4 |

V6 qua DRC native 0 lỗi nhưng vẫn có UART chui giữa pad R6/C2/C4, PWM_G chui dưới Q1/Q2/R4, LED chui giữa chân J2 — tức DRC không bắt được loại lỗi này.

## Ràng buộc và phản ví dụ

- K1 xung đột với connector USB-C 16 chân: D+/D− xen kẽ nên một cầu nối phải vòng qua đầu pad. Cần cho phép ngoại lệ có ghi lý do cho net của chính connector, dài ≤ 1,5 mm.
- K1 không bao gồm thân IC (SOIC/TSSOP). Trên board 2 lớp này không bỏ được hết trace dưới U1/U2 mà không thêm đoạn B.Cu dài. Đề xuất: dưới IC là NEEDS_REVIEW, không phải FAIL.
- K3 bước 5 làm tăng via tín hiệu (V6: 1, V8: 8). Đây là đánh đổi có chủ ý.
- V8 chưa qua DRC native; bảng trên dựa vào bộ kiểm hình học độc lập.
