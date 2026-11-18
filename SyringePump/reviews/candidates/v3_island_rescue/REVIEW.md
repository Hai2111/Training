# SyringePump — v3 island rescue (2026-11-18)

Dựa trên [v2](../v2_erc_and_i2c/REVIEW.md). Chỉ đổi board (`.kicad_pcb`); schematic giữ nguyên v2. Không sửa `upstream/`. Trạng thái: **CANDIDATE** (chưa xem trong giao diện KiCad).

## Nguồn

Upstream `55d4725f39e3148236d8eadeed8690d54b7c28c2`; kicad-cli 10.0.4.

| File | SHA256 (chuẩn hoá LF) |
|---|---|
| dual_syringe_pump.kicad_pcb | 2e8509b1429a8435325ac3917700963379533df88a88314ed86ec3183927e064 |
| dual_syringe_pump.kicad_sch | c269177352e33ef062426ad18e212b2b5c074ee1939ba6b9ba81bfa3011a7a2b (trùng v2) |

## Vấn đề và cách xử lý

Zone `GND pour` để `island_removal_mode 2` với ngưỡng 10 mm², nên mọi đảo đồng GND lớn hơn 10 mm² không nối vào đâu đều còn lại và bị DRC cảnh báo: upstream 9 cảnh báo, v2 11 (hai đảo mới do dây I2C thứ hai và đoạn TP4 cắt đồng đổ).

Bước 1, tìm đảo thật bằng bộ đổ zone của KiCad (`find_islands.py`, chỉ đọc): 13 đảo, gồm 11 đảo F.Cu và 2 đảo B.Cu.

Bước 2, cứu mỗi đảo F.Cu bằng **một** via GND 0.6/0.3 (`stitch_islands.py`):
- điểm xa viền đảo nhất, cách mọi pad và lỗ ≥ 0.25 mm, cách đồng khác net ≥ 0.25 mm trên cả hai lớp;
- ngoài mọi zone net khác, cách via GND khác ≥ 1.0 mm, cách mép board ≥ 0.65 mm.
- Kết quả: **11 via** (357 → 368), vị trí (x, y) mm: 118.53,124.06 · 136.09,125.54 · 138.78,127.34 · 121.15,110.27 · 131.70,79.68 · 126.91,124.06 · 135.07,89.78 · 134.55,119.20 · 131.29,74.75 · 134.86,85.52 · 127.03,113.60.

Bước 3: hai đảo B.Cu (34.0 và 33.55 mm², nằm dưới dải đồng pha motor Steper_1/Steper_2, y 43.5–49.8 mm) **không cứu được**: trên F.Cu ngay phía trên là zone motor, không phải GND, nên via sẽ lơ lửng (đã thử, DRC báo `via_dangling` và vi phạm clearance với đồng pha motor). Không đặt via; để chế độ xoá đảo xử lý.

Bước 4: `GND pour` đổi `island_removal_mode` 2 → **0** (luôn xoá đảo), như singleRgbCtrl. Đây là thay đổi cài đặt zone, không đổi vùng nối GND thật (DRC không có net hở).

## Kiểm tra (native KiCad 10.0.4)

| | upstream | v2 | v3 |
|---|---|---|---|
| DRC | 28 | 30 | **19** |
| unconnected | 0 | 0 | 0 |
| parity | 1 | 1 | 1 (pad S1 của J1, có sẵn) |
| isolated_copper | 9 | 11 | **0** |
| đảo theo bộ đổ KiCad | 11 (≥ 0 mm²) | 13 | **0** |
| ERC (chưa loại trừ) | 5 lỗi | 0 | 0 |

DRC còn lại đều có sẵn từ upstream: 4 `hole_clearance` ở J1 (chân GND cách lỗ NPTH 0.194 mm, yêu cầu 0.25 mm; footprint USB4105), 2 `silk_edge_clearance` (anten U1 nhô ra ngoài), 13 `lib_footprint_mismatch`.

Số via GND: 292 → 303 (cộng 11 via cứu đảo). Via được đặt có mục đích, mỗi đảo một via, không rải dày.

## Chưa làm / cần owner quyết

- 4 lỗi `hole_clearance` ở J1: sửa footprint hoặc nới ràng buộc hole clearance (0.194 mm có thể chấp nhận được với nhà sản xuất, cần đối chiếu).
- Có 2 vùng B.Cu dưới đồng pha motor bị xoá hẳn. Nếu muốn giữ chúng làm mặt phẳng GND thì phải dời dải đồng pha motor hoặc đổi cấu trúc.
- Chưa xem trực quan trong KiCad, chưa chạy kiểm tra tĩnh K1 của `pcbkit` (checker giả định tên net `/GND`).
- Một đảo F.Cu nhỏ nằm giữa các hàng dây (≈ 0.5–0.6 mm chỗ rộng) được đặt via tại điểm hẹp; DRC không báo lỗi nhưng nên xem lại trong KiCad.

## Tái tạo

`find_islands.py` (KiCad Python) → `islands.json` → `stitch_islands.py` (venv Python, cần pcbkit) trên board v2. Cả hai script đã vá `pcbkit.insert_before_zones` trong bộ nhớ (xem ghi chú pcbkit trong REVIEW của v2).

## Trạng thái

CANDIDATE.
