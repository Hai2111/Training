# SyringePump

Bộ điều khiển hai bơm tiêm: ESP32-S3-WROOM-1, 2× TMC2209, 2× AS5600 (encoder), CH340C USB-C, nguồn adapter 12 V hoặc pin 2S (TP5100 sạc, XL4015 hạ 5 V, AMS1117-3.3). Board 70.05 × 100.05 mm, 2 lớp.

## Nguồn

- Upstream (chỉ đọc): `upstream/` = https://github.com/nguyentron2909/dual-syringe-pump-pcb @ `55d4725f39e3148236d8eadeed8690d54b7c28c2`. Là repo git lồng, **không** `git add`.
- README của upstream đã lỗi thời (ghi ESP32/LM2596/XL6009); thiết kế thật như trên.

## Trạng thái

| Mục | Kết quả |
|---|---|
| Review upstream | [reviews/REVIEW_upstream_55d4725.md](reviews/REVIEW_upstream_55d4725.md) |
| Candidate v1 | [reviews/candidates/v1_safe_fixes/](reviews/candidates/v1_safe_fixes/REVIEW.md) — CANDIDATE (nhãn nút, đo pin, chân RV1) |
| Candidate v2 | [reviews/candidates/v2_erc_and_i2c/](reviews/candidates/v2_erc_and_i2c/REVIEW.md) — CANDIDATE (dọn ERC + bus I2C thứ hai) |
| Candidate v3 | [reviews/candidates/v3_island_rescue/](reviews/candidates/v3_island_rescue/REVIEW.md) — CANDIDATE (đảo đồng GND: 11 via cứu đảo + xoá phần còn lại) |
| Candidate v4 | [reviews/candidates/v4_j1_pad_trim/](reviews/candidates/v4_j1_pad_trim/REVIEW.md) — CANDIDATE (cắt 4 pad GND góc của J1 0.10 mm để đạt hole clearance 0.25 mm) |
| Candidate v5 (bản ổn định mới nhất) | [reviews/candidates/v5_tvs_input/](reviews/candidates/v5_tvs_input/REVIEW.md) — CANDIDATE (TVS SMBJ13A ở cổng adapter J4); gồm mọi thay đổi v1–v5 |
| Candidate v6 (thử nghiệm) | [reviews/candidates/v6_reroute/](reviews/candidates/v6_reroute/REVIEW.md) — chỉ thử 6 net, không có board hoàn chỉnh |
| Candidate v7 (DỞ DANG) | [reviews/candidates/v7_replace/](reviews/candidates/v7_replace/REVIEW.md) — schematic xong, ERC sạch; board chưa chạy xong/chưa DRC |
| ERC native | upstream 5 lỗi → v5 0 lỗi chưa loại trừ (15 cảnh báo thư viện) |
| DRC native | upstream 28 → v5 17 (0 lỗi; còn 3 cảnh báo silk, 14 lệch footprint), 0 unconnected, 0 đảo đồng |

## Việc còn mở (owner quyết)

1. v2 đã chọn bus I2C thứ hai (IO15/IO16) cho AS5600 thứ hai; xác nhận hoặc đổi sang TCA9548A / AS5600L.
2. XL4015 chỉ nhận vào từ 8 V (đã xác nhận datasheet) trong khi pin 2S là 6–8.4 V: cần đổi chip hạ áp (ứng viên XL4005E1, chưa xác nhận cùng chân), thêm boost, hoặc đổi sang pin 3S.
3. v5 đã thêm TVS SMBJ13A ở J4 nhưng chưa có cầu chì/đảo cực.
4. Dòng động cơ tối đa; xác nhận cấu hình TP5100 cho 2S.
5. Có đẩy sửa lỗi về tác giả upstream hay giữ nhánh riêng.

## Cấu trúc

```
SyringePump/
├─ upstream/        bản gốc, chỉ đọc (repo git lồng)
├─ reviews/
│  ├─ REVIEW_upstream_55d4725.md
│  ├─ evidence/2026-11-18-upstream-55d4725/
│  └─ candidates/v1_safe_fixes/
└─ README.md
```
