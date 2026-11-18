# SyringePump — v6 rip-up & re-route (thử nghiệm, DỞ DANG)

Dựa trên [v5](../v5_tvs_input/REVIEW.md). Không đổi bố trí, chỉ gỡ và định tuyến lại từng net (`layout_v6.py`). **Không có board v6 hoàn chỉnh**: chỉ chạy thử 6 net, bản chạy đầy đủ (58 net) bị dừng để chuyển sang v7. Dùng v5 làm bản ổn định.

## Mục đích
`CLAUDE.md` K1: không có dây dưới thân linh kiện. v5 có 58 chỗ vi phạm ở 23 net (J1 12, U6 12, U3 9, Q5 4, J6 4, Q4 3, SW1/SW2 5, ...).

## Cách làm
Mỗi net đủ điều kiện (dây ≤ 0.5 mm, không nằm trong zone, không phải GND/pha motor): gỡ dây, định tuyến lại bằng A* của `pcbkit` (tránh vùng thân linh kiện), chỉ giữ nếu không vi phạm K1 và không tệ hơn (ngắn hơn > 10%, hoặc bản cũ vi phạm K1). Không định tuyến được thì khôi phục dây cũ.

## Kết quả thử 6 net (trước khi dừng)
| Net | Cũ | Mới | Ghi chú |
|---|---|---|---|
| V_bat% | 76.1 mm | — | không định tuyến được, giữ dây cũ |
| /SCL | 69.8 | 60.3 | được giữ |
| /esp_EN | 45.4 | 48.5 | được giữ (bản cũ vi phạm K1) |
| /esp_boot | 44.9 | 30.7 | được giữ |
| /Battery charger/PWR | 38.3 | 25.8 | được giữ |
| /Battery charger/FB | 17.0 | 14.3 | được giữ |

K1: 58 → 52 (5 trong 6 net được định tuyến lại). Chưa chạy DRC native cho kết quả này.

## Bài học (đã dùng cho v7)
- Chân QFN bước 0.5 mm (TMC2209): lưới 0.1 mm quá thô, ô đầu tiên rơi vào vùng cấm của chân bên cạnh → thất bại. Cần đoạn dây thoát vẽ sẵn (xem v7).
- Chỉ rút ngắn đường được khi bố trí cho phép; v7 đổi bố trí.

## Trạng thái
Thử nghiệm, KHÔNG dùng làm bản chính.
