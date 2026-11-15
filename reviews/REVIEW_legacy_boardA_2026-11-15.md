# LƯU TRỮ — review board A, không phải trạng thái hiện tại

> Nội dung bên dưới được lưu nguyên từ `REVIEW.md` trước khi cập nhật tài liệu ngày 2026-11-15. Kết luận về zone `/GND` và pattern `/+5V` cần đối chiếu PCB hiện tại; không dùng danh sách này làm tình trạng cuối cùng.

# 01 — Findings (board A = stm8_rgb_usb_c_v2.kicad_pcb, SHA256 79f9eb16…; autosave 89d5a2ad… cùng nội dung, chỉ khác CRLF/uuid)

| # | Severity | Rule/Check | Ref/Net | X,Y (mm) | Evidence | Impact | Proposed fix | Status |
|---|---|---|---|---|---|---|---|---|
| 1 | BLOCKER | Zone net membership | Zone B.Cu / `GND` vs `/GND` | toàn board | Zone khai báo `(net "GND")`; 98 tham chiếu `/GND`, 0 pad thuộc `GND`; 0 via `/GND`; DRC: 2× isolated_copper | Plane B.Cu không nối gì → không có GND return; GND chỉ đi bằng track F.Cu 112.5 mm | Gán zone → `/GND`, refill, route GND qua via xuống plane | FAIL (đã sửa ở B, chưa DRC) |
| 2 | HIGH | Netclass pattern | `/+5V` | — | `.kicad_pro` pattern `+5V`, net thật `/+5V` → Power class 0.4 mm không áp dụng; +5V đi 0.15–0.2 mm, 3 via | Sụt áp/nhiệt đường nguồn LED | Pattern → `/+5V` | FAIL (đã sửa ở B) |
| 3 | HIGH | DRC track width | 30 seg 0.15 mm, 2 seg 0.1 mm (`/UART_TX`) | xem 05 | DRC 32 lỗi track_width < 0.2 | Vi phạm rule dự án | Route lại; cấm neck-down hoặc hạ rule có chủ ý | FAIL |
| 4 | MEDIUM | Gate drive loop | R5→Q2 `/GATE_G` | R5 (23,13.5) → Q2 (8,27.5) | 21.9 mm routed, 2 via; R5.2–Q2.G thẳng 20.0 mm | Gate trace dài băng ngang board, cắt plane | Đặt R5 sát Q2 | FAIL |
| 5 | MEDIUM | Gate drive | R6→Q3 `/GATE_B` | R6 (26.25,12) → Q3 (27,22) | 14.6 mm routed; thẳng 11.0 mm | như trên | Đặt R6 sát Q3 | NEEDS_REVIEW |
| 6 | MEDIUM | Placement vs connector pin order | Q3 `/LED_B` → J2.4 | Q3 (27,22) → J2.4 (13,26) | 16.6 mm routed; Q bên phải nối chân trái nhất của J2 → crossing với LED_R/G | Đường tải LED dài, crossing | Đổi chỗ cụm Q2/R8/R5 ↔ Q3/R9/R6 | FAIL |
| 7 | MEDIUM | Layer transitions trên net nhạy | `/USB_DP`, `/USB_DM`, `/CC2` | via (15.04,13.65),(19.80,8.88),(13.87,12.67),(20.59,5.95),(19.41,11.13),(19.25,6.51) | mỗi net 2 via, B.Cu không có plane hợp lệ (#1) | Return path USB đứt khi qua B.Cu | Ưu tiên USB trên F.Cu, nếu phải chuyển lớp thì đặt via GND cạnh | NEEDS_REVIEW |
| 8 | LOW | Silk edge | 2 text | xem 05 | silk_edge_clearance ×2 | Silk bị cắt | Dời text | FAIL |
| 9 | INFO | LED current / copper | `/LED_*`, `/+5V` | — | Không có dòng LED, độ dày đồng | Không tính được sụt áp/nhiệt | Cần thông số tải | NEEDS_REVIEW |
| 10 | INFO | NC pins | 21 net `unconnected-(…)` | — | Khớp no-connect trong schematic (U1 PA1/PA2/PB4/PB5/PC3–7/PD2; U2 modem pins; J1 SBU) | Cố ý | — | PASS |

Parity schematic↔PCB: 0 lỗi. Unrouted: 0 (board A). DRC=0 không đồng nghĩa EMI/SI đạt.
