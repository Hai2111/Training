# CLAUDE.md — SyringePump (dự án độc lập trong repo Training)

Đọc `../CLAUDE.md` (quy trình layout chung, K1/K2/K3, GND pour, pcbkit) trước, rồi file này. Nếu mâu thuẫn: lời owner trong chat > file này > `../CLAUDE.md`.
File này viết để **làm tiếp được trên bất kỳ máy nào** (không phụ thuộc bộ nhớ của một session hay một máy).

## Cách owner muốn làm việc
- **Đừng hỏi nhiều.** Tự chọn giá trị hợp lý, làm trong một candidate mới, ghi giả định vào `REVIEW.md`, báo kết quả. Chỉ hỏi về ràng buộc điện thật (dòng motor, pin thực tế, MPN) hoặc việc không hoàn tác (merge vào `main`, xoá backup, force-push).
- Có quyền "làm mọi cách" cho việc sửa layout/schematic của SyringePump, nhưng **không sửa `upstream/`** và không merge vào `main`.
- Commit/push chỉ khi owner nói. Commit kết thúc bằng dòng `Co-Authored-By` theo hướng dẫn của phiên.
- Báo cáo trung thực: không gọi PASS từ checker tĩnh; chỉ native KiCad ERC/DRC (JSON) mới quyết định.

## Nguồn
- `upstream/` = https://github.com/nguyentron2909/dual-syringe-pump-pcb @ `55d4725f39e3148236d8eadeed8690d54b7c28c2`. **Không nằm trong git** (repo bên thứ ba, chưa có license). Tạo lại khi cần:
  `git clone https://github.com/nguyentron2909/dual-syringe-pump-pcb.git SyringePump/upstream` rồi `git -C SyringePump/upstream checkout 55d4725`.
- Thiết kế thật: ESP32-S3-WROOM-1, XL4015 hạ áp, PCF8574T, 2× TMC2209, TP5100 (sạc 2S), AO4485 chọn nguồn. README của upstream đã lỗi thời.

## Trạng thái các candidate (`reviews/candidates/`, mỗi bản dựa trên bản trước)
| Bản | Nội dung | Kết quả native |
|---|---|---|
| v1_safe_fixes | nhãn boot/reset, cầu chia đo pin, chân hở RV1 | ERC/DRC bằng upstream |
| v2_erc_and_i2c | dọn ERC; AS5600 thứ hai sang bus I2C riêng (IO15/IO16 → sau này IO47/IO48) | ERC 0 lỗi chưa loại trừ |
| v3_island_rescue | 11 via cứu đảo GND, zone GND luôn xoá đảo | 0 đảo đồng |
| v4_j1_pad_trim | cắt 4 pad GND góc của J1 0.10 mm | DRC 0 lỗi |
| v5_tvs_input | TVS SMBJ13A ở J4 | **bản ổn định mới nhất**: ERC 0 lỗi, DRC 0 lỗi/17 cảnh báo |
| v6_reroute | gỡ & định tuyến lại net vi phạm K1 trên v5 (thử nghiệm) | xem `REVIEW.md` của nó |
| v7_replace | đặt lại ESP32 sang cạnh phải + gán lại GPIO + định tuyến lại | xem `REVIEW.md` của nó |

`layout_intent.json` mô tả khối, netclass, ưu tiên P1/P2/P3 và các ngoại lệ K1 (J1).

## Việc điện còn mở (cần dữ liệu thật, không tự đoán)
1. **XL4015 chỉ nhận vào ≥ 8 V** (datasheet XLSEMI) trong khi pin 2S là 6.0–8.4 V: rail 5 V/3.3 V có thể mất khi chạy pin. Ứng viên thay thế XL4005E1 (5–32 V, TO-263-5) — **chưa xác nhận cùng chân**; đối chiếu hai datasheet trước khi đổi. Hướng khác: pin 3S (cần đổi bộ sạc) hoặc thêm boost.
2. Dòng motor tối đa; cấu hình TP5100 cho 2S (VREG/CS, RTRICK, chân PWR_ON-).
3. Bảo vệ J4: mới có TVS, chưa có cầu chì/đảo cực.
4. Firmware chưa có trong repo: gán chân phải theo `layout_intent.json`/schematic của candidate đang dùng (v7 đổi chân ESP32).

## Môi trường (đã dùng: Windows, KiCad 10.0.4)
- KiCad 10.0.4: `kicad-cli` (ERC/DRC/netlist/render) và Python của KiCad (`<KiCad>\bin\python.exe`, có `pcbnew`).
- Python thường cho pcbkit: `python -m venv .venv && .venv\Scripts\pip install -r SyringePump/requirements.txt`.
- Một số script còn đường dẫn tuyệt đối kiểu `D:\Data\hai\app\Kicad\Auto\Training`; script mới dùng `HERE`/`ROOT` tìm `pcbkit.py` lên thư mục cha. Sửa lại nếu repo nằm chỗ khác.
- Chạy KiCad Python với `-I`. Đừng mở file candidate trong KiCad rồi lưu đè bản script vừa sinh; mở `.kicad_pro` trong thư mục candidate, không mở `upstream/`.

## Pipeline chuẩn cho mỗi candidate
1. Copy candidate trước sang thư mục mới (board, `.kicad_pro`, các `.kicad_sch`, `sym-lib-table`), không sửa tại chỗ.
2. Schematic: sửa bằng script text (giữ CRLF). **Khi tìm phần tử `(label …)`/`(wire …)` phải kiểm tra vị trí trong chính phần tử đó**, đừng nhìn 300 ký tự kế tiếp (đã gây lỗi khớp nhầm khối lân cận).
3. PCB: bước pcbnew (đổi net pad, thêm footprint bằng `Duplicate(False)`, `SetPath` theo uuid symbol) → bước pcbkit (đặt chỗ, định tuyến, ghi) → `kicad-cli pcb drc --refill-zones --schematic-parity` + `sch erc` + export netlist.
4. Ghi `REVIEW.md` (SHA256, số liệu, lỗi còn lại, giả định), render ảnh và xem lại, cập nhật README.

## Lỗi của pcbkit cần vá/nhớ (chưa sửa trong `../pcbkit.py`, các script candidate vá trong bộ nhớ)
1. `insert_before_zones` tìm `\t(zone\n` và khớp nhầm zone lồng trong footprint (ESP32 có vùng cấm anten) → dây bị chèn vào trong U1, KiCad không mở được file. Sửa: tìm `\n\t(zone\n`.
2. Tên net GND ở đây là `GND`, pcbkit giả định `/GND` (router coi mặt phẳng GND là vật cản; `check()` cần `plane_nets=('GND',)`).
3. Router bỏ qua pad SMD ở mặt B.Cu, nên đi xuyên điểm test TP* (có pad mặt sau) — dùng `Router.bf` để cấm vùng quanh TP*.
4. Header 1×N có **gốc tại chân 1**, không phải tâm; đặt toạ độ theo chân 1.
5. Với lưới 0.05 mm và dây 0.3 mm hành lang dài bị chặn; lưới 0.1 mm, dây 0.2 mm, `via_cost` thấp thì định tuyến được.
