# CLAUDE.md — Layout PCB KiCad (repo Training)

Tự đọc khi chạy trong `Training/` hoặc thư mục dự án. Ưu tiên: **lời owner trong chat > `<dự án>/CLAUDE.md` > file này.**
Máy owner: Windows `bamboo`, `D:\Data\hai\app\Kicad\Auto\Training`, KiCad 10.0.4. Gốc repo chỉ có: thư mục dự án, `pcbkit/`, file này.

## 1. Làm việc với owner
1. **Board owner sửa tay là nguồn thật.** Đọc board hiện tại trước; nếu đổi → `python -m pcbkit diff old new`, báo owner, commit riêng thay đổi của owner trước.
2. **Không ghi đè board/schematic khi owner chưa nói.** Thử nghiệm → `<dự án>/reviews/candidates/vN_*/`. Ghi đè thì backup trước, ghi xong kiểm lại SHA.
3. **KiCad đang mở sẽ lưu đè file bạn ghi.** Có file `~*.lck` → bảo owner đóng KiCad (không lưu) hoặc File → Revert.
4. **Tự quyết việc thường.** Chỉ hỏi: dòng tải thật, MPN/cực tính linh kiện, chân firmware, việc không hoàn tác được (xoá, merge `main`, sửa schematic).
5. **Không gọi PASS từ checker tĩnh** — chỉ DRC/ERC của KiCad quyết định. Trạng thái mặc định `CANDIDATE`.
6. Owner **không thích**: via dày, via trên pad, trace dưới thân linh kiện. **Thích**: board gọn, nằm giữa tờ giấy, origin góc dưới-trái.
7. LayoutRule (`Hai2111/LayoutRule`): chỉ đề xuất trên nhánh `proposal/*`, không tự merge.

## 2. Quy trình
1. **Hiểu mạch**: linh kiện, net, dòng từng rail, connector → ghi `layout_intent.json` (netclass + dòng, khối, P1/P2/P3).
2. **Placement**: cơ khí/connector trước → IC → tụ decoupling sát chân nguồn → TVS sát connector → phần còn lại theo luồng tín hiệu.
3. **Route theo ưu tiên, không theo thứ tự net:**
   - **P1** USB/vi sai (song song, 0 via), decoupling (nguồn → pad tụ → chân IC, mỗi tụ 1 via GND riêng), cụm connector.
   - → `pcbkit check` **K1 = 0**, nếu không thì **đặt lại placement**, không vá trace.
   - **P2** trunk nguồn, tải, gate. **P3** UART/debug/PWM: tối đa 1 đoạn B.Cu ngắn mỗi net.
4. **GND**: đổ cả 2 lớp; via GND bọc `+5V`/USB ~2.5 mm, cứu mảng đồng lẻ, phủ ≤ 3.5 mm — `pcbkit stitch`.
5. **Kiểm**: `pcbkit check` → tự xem ảnh → DRC/ERC KiCad → `REVIEW.md` (SHA, số liệu, ngoại lệ, trạng thái).

**K1 — cấm trace dưới thân linh kiện**: giữa 2 pad R/C/L/D, dưới SOT, dưới vỏ connector. Ngoại lệ bắt buộc do topology → `--exempt REF,NET` + ghi lý do.

## 3. Giá trị mặc định (khi không có số của nhà sản xuất)
Track 0.2 / clearance 0.15–0.2 · theo dòng: 0.5 A → 0.3, 1 A → 0.5, 2 A → 1.0 mm · via 0.3/0.6 (nguồn 0.4/0.8, ≥ 2 via khi đổi lớp) · sụt áp ≤ 2 % · mép board 0.3 · zone GND clearance 0.25.

## 4. Lệnh
```powershell
pip install -r pcbkit\requirements.txt                       # một lần
python -m pcbkit check  board.kicad_pcb --exempt J1,/USB_DM  # K1, clearance, net hở (không xét zone)
python -m pcbkit render board.kicad_pcb out.png              # ảnh để tự xem
python -m pcbkit diff   old.kicad_pcb new.kicad_pcb          # owner đã sửa gì
python -m pcbkit stitch in.kicad_pcb out.kicad_pcb --fence /+5V,/USB_DP,/USB_DM
python -m pcbkit center in.kicad_pcb out.kicad_pcb           # ra giữa tờ giấy + origin
kicad-cli pcb drc --refill-zones --schematic-parity --severity-all --format json -o drc.json board.kicad_pcb
kicad-cli sch erc --severity-all --format json -o erc.json board.kicad_sch
```
Layout bằng script: chép `pcbkit/examples/singleRgbCtrl_v8.py` (đã dựng lại đúng V8): placement = dict toạ độ, P1/P2 vẽ tay bằng `b.poly([...])`, P3 có thể dùng `Router(b).route(...)`, rồi `write` → `check` → `render`. Cần file `.kicad_pro` cạnh board.

## 5. Ảnh — bắt buộc
Owner phản hồi bằng ảnh chụp; checker không thấy vùng đồng trống, via dày, via sát pad. Sau mỗi lần sửa: render, **tự xem** đồng/via/trace dưới thân, xem lại đúng chỗ owner chỉ, gửi ảnh kèm báo cáo.

## 6. Trước khi báo xong
- [ ] Đã diff board owner; backup trước khi ghi; KiCad đóng khi ghi
- [ ] K1 = 0 (trừ ngoại lệ có lý do); không via trên pad; đã xem ảnh
- [ ] DRC/ERC KiCad đã chạy; `REVIEW.md` cập nhật; commit + push nhánh làm việc, không merge `main`
- [ ] Báo owner ngắn: làm gì, kết quả, owner cần làm gì
