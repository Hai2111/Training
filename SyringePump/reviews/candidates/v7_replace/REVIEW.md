# SyringePump — v7 đặt lại ESP32/UI + gán lại GPIO + định tuyến lại (DỞ DANG)

Dựa trên [v5](../v5_tvs_input/REVIEW.md). **Chưa có board v7 hoàn chỉnh, chưa chạy DRC/ERC native cho board.** Schematic v7 đã xong và ERC sạch. Dùng v5 làm bản ổn định cho tới khi v7 qua DRC.

## Vì sao
Đo v5: STEP/DIR/EN từ ESP32 (đáy board) lên hai TMC2209 (đỉnh board) dài 80–113 mm, chạy song song; 58 chỗ dây dưới thân linh kiện (K1). `CLAUDE.md`: placement sai thì đặt lại, không vá routing.

## Thay đổi đã làm
**Schematic** (`scripts/apply_v7_sch.py`; ERC: 0 lỗi chưa loại trừ, 16 vi phạm gồm 1 lỗi đã loại trừ + 15 cảnh báo thư viện):
- 6 tín hiệu driver cùng một phía của ESP32-S3: IO4 EN_2, IO5 DIR_2, IO6 DIR_1, IO7 STEP_2, IO15 STEP_1, IO16 EN_1.
- IO38 SPI_EN, IO39 SDA, IO47 SDA2, IO48 SCL2; IO8, IO40, IO41 để trống (no-connect).
- **Firmware phải theo gán chân này.**

**PCB**:
- `scripts/apply_v7_pcb.py` (KiCad Python): đổi net pad của U1 theo schematic, gỡ zone GND `esp-gnd` ở vị trí cũ của module.
- `placement_v7.py`: ESP32 ở cạnh phải board (anten nhô ra ngoài cạnh phải; (136.9, 100), xoay 270); các linh kiện quanh nó được dời; cụm UI (J6, U8, J2, J3, SW1/SW2, phụ kiện) xuống vùng trống dưới module để dải x 108–142, y 60–90 dành cho bus driver. Header có gốc ở chân 1.
- `layout_v7.py` (pcbkit): gỡ dây 42 net bị ảnh hưởng (gồm các net analog cục bộ quanh U4/U5), vẽ đoạn dây thoát 1.3 mm cho các chân bước nhỏ (21 chân), định tuyến lại theo thứ tự: bus driver → UART → SPI → I2C → EN/boot → net còn lại → +3.3V, sau đó thêm via GND cho linh kiện đã dời và lưới via 3×3 dưới chân GND giữa của module.

## Kết quả định tuyến tới thời điểm commit (log `scripts/run7.log` không được commit)
| Net | v5 | v7 |
|---|---|---|
| STEP_1 | 81.3 mm | 46.5 mm |
| DIR_1 | 81.8 | 48.9 |
| EN_1 | 89.5 | 25.1 |
| STEP_2 | 86.0 | 38.5 |
| DIR_2 | 92.9 | 40.6 |
| EN_2 | 87.9 | 28.9 |
Các net SPI, I2C, UART, /esp_EN, /esp_boot, /RX đã định tuyến được; một số còn dài (/esp_EN 85.7 mm, /SCL 77.9 mm) vì EN và I2C đi vòng quanh module. Bản chạy đang tiếp tục các net còn lại và +3.3V.

## Cần làm tiếp
1. Chạy xong `layout_v7.py` (cần venv: `pip install -r ../../../requirements.txt`), copy kết quả thành `dual_syringe_pump.kicad_pcb` trong thư mục này.
2. `kicad-cli pcb drc --refill-zones --schematic-parity` + `sch erc`; so K1 và độ dài với v5; xem ảnh từng vùng.
3. Sửa lỗi DRC (đặc biệt vùng chân U1, dây dưới thân, đảo đồng) — dùng kỹ thuật ở `../v3_island_rescue` cho đảo đồng.
4. Quyết định nhận hay bỏ v7; cập nhật README/CLAUDE.md của dự án.

## Bài học
- Router A* lưới 0.1 mm không thoát được từ chân bước 0.5 mm (ô đầu tiên rơi vào vùng cấm của chân bên cạnh) → cần đoạn dây thoát vẽ sẵn (`FINE` trong `layout_v7.py`).
- Đặt linh kiện UI chắn hành lang giữa MCU và driver khiến các net không nối được; kiểm tra "hành lang" trước khi đặt.

## Trạng thái
DỞ DANG — chưa có board để đánh giá. Bản ổn định: v5.
