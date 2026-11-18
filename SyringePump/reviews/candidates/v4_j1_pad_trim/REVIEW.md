# SyringePump — v4 J1 pad trim (2026-11-18)

Dựa trên [v3](../v3_island_rescue/REVIEW.md). Chỉ đổi 4 pad của J1; schematic giữ nguyên v2/v3. Không sửa `upstream/`. Trạng thái: **CANDIDATE** (chưa xem trong giao diện KiCad).

## Nguồn

Upstream `55d4725f39e3148236d8eadeed8690d54b7c28c2`; kicad-cli 10.0.4.

| File | SHA256 (chuẩn hoá LF) |
|---|---|
| dual_syringe_pump.kicad_pcb | 554a9fb4f3b89865cc07374b85c2f106659c06c752742aac895fd9a6a07c4c49 |
| dual_syringe_pump.kicad_sch | c269177352e33ef062426ad18e212b2b5c074ee1939ba6b9ba81bfa3011a7a2b (trùng v2/v3) |

## Vấn đề

4 lỗi `hole_clearance` (có sẵn từ upstream): bốn pad GND góc của J1 (A1, B12, A12, B1; chữ nhật bo góc 1.15 × 0.6 mm) cách lỗ định vị NPTH 0.65 mm của connector GCT USB4105 chỉ 0.194 mm, ràng buộc của board là 0.25 mm. Hai lỗ này nằm cạnh hai cặp pad ở y = 124.15 và y = 130.55.

## Cách xử lý và lý do

Cắt ngắn mỗi pad 0.10 mm ở phía đối diện với lỗ (cạnh x nhỏ), giữ nguyên cạnh còn lại: pad A1, B12, A12, B1 từ 1.15 → 1.05 mm theo trục x của board. Khoảng cách tới lỗ thành **0.275 mm**. Script: `trim_j1.py` (KiCad Python, chỉ đổi 4 pad này; số footprint, track, via, zone giữ nguyên: 127 / 1001 / 368 / 19).

Không chọn cách nới ràng buộc `min_hole_clearance` xuống 0.19 mm vì các nguồn tham khảo về nhà sản xuất (JLCPCB, chưa kiểm chứng trang năng lực chính thức) đưa mức khoảng 0.25 mm giữa lỗ NPTH và đồng; 0.194 mm có thể không đạt.

## Kiểm tra (native KiCad 10.0.4)

| | upstream | v3 | v4 |
|---|---|---|---|
| DRC | 28 | 19 | **16** |
| lỗi DRC (error) | 4 | 4 | **0** |
| unconnected | 0 | 0 | 0 |
| parity | 1 | 1 | 1 (pad S1 của J1, có sẵn) |
| isolated_copper | 9 | 0 | 0 |
| ERC (chưa loại trừ) | 5 lỗi | 0 | 0 |

DRC còn lại chỉ là cảnh báo: 2 `silk_edge_clearance` (anten U1 nhô ra ngoài) và 14 `lib_footprint_mismatch` (13 có sẵn, thêm J1 vì footprint đã khác thư viện).

## Rủi ro và việc cần owner quyết

- Footprint J1 giờ khác thư viện GCT USB4105: pad GND ngắn hơn 0.10 mm ở phía lỗ định vị. Với pad 1.15 mm thì phần còn lại 1.05 mm vẫn đủ cho chân hàn của connector, nhưng cần đối chiếu bản vẽ land pattern của GCT trước khi sản xuất.
- Nếu muốn giữ đúng thư viện: dùng ràng buộc DRC riêng cho J1 (không khuyến nghị) hoặc hỏi nhà sản xuất về khoảng cách lỗ NPTH – đồng.
- Pad S1 của J1 (parity): symbol J1 trong schematic không có chân S1; chưa sửa.
- Chưa xem trong KiCad; board vẫn cần kiểm tra tĩnh K1 bằng `pcbkit` (checker giả định tên net `/GND`) và xem ảnh vùng J1.

## Trạng thái

CANDIDATE.
