# CLAUDE.md — Hướng dẫn đầy đủ cho Claude Code làm layout PCB KiCad (repo Training)

> **Một file duy nhất cho mọi hướng dẫn** (dài cũng được — owner kiểm soát số file, không kiểm soát độ dài). Claude Code tự đọc file này khi chạy trong `Training/` hoặc bất kỳ thư mục con nào (`singleRgbCtrl/`, `SyringPump/`…). File trong từng dự án (`<dự án>/CLAUDE.md`, `README.md`, `REVIEW.md`) chỉ bổ sung thông tin riêng của dự án; nếu mâu thuẫn, **lời owner trong chat > file của dự án > file này**.
>
> Tổng hợp từ: LayoutRule (`Hai2111/LayoutRule` @ `0ed71a7`: LAYOUT_RULES, AGENT_LAYOUT_PLAYBOOK, CODEX_ROUTING_GUIDE, LESSONS_LEARNED, rules/layout_defaults.json) và kinh nghiệm thực tế dự án singleRgbCtrl (2026-11-15 → 18). Cập nhật: 2026-11-18.

---

## 0. Môi trường và cấu trúc

| Mục | Giá trị |
|---|---|
| Máy owner | Windows, tên `bamboo`. Repo: `D:\Data\hai\app\Kicad\Auto\Training` |
| Công cụ | KiCad **10.0.4** (`kicad-cli`, Python của KiCad có `pcbnew`), Git for Windows, Python 3. Freerouting 2.5.0 JAR (tuỳ chọn, cần Java) |
| GitHub | `Hai2111/Training` (dự án), `Hai2111/LayoutRule` (luật gốc) |
| Cấu trúc | Gốc repo chỉ có **2 file + thư mục dự án**: `CLAUDE.md` (file này — mọi hướng dẫn), `pcbkit.py` (thư viện Python một file, mục 9B), và `singleRgbCtrl/`, `SyringePump/`, … Không tạo thêm file/thư mục ở gốc; owner cần kiểm soát số file, không quan trọng file dài. |

Mỗi dự án tự chứa:
```
<Dự án>/
├─ <Dự án>.kicad_pro / .kicad_sch / .kicad_pcb (+ thư viện symbol/footprint local, sym-lib-table)
├─ README.md          ← mục đích, khối mạch, trạng thái, việc còn mở, LayoutRule commit đã ghim
├─ REVIEW.md          ← lịch sử phiên bản: SHA, số liệu, lỗi có chủ ý, trạng thái
├─ layout_intent.json ← ý đồ điện (mục 3)
├─ .gitignore         ← *.kicad_prl, *.lck, ~$*, __pycache__/, routing_runs/, *-backups/
├─ reviews/candidates/vN_<mô tả>/   ← mỗi lần thử là một candidate (board + REVIEW.md + ảnh + script)
├─ reviews/evidence/<ngày>/         ← drc.json, erc.json từ kicad-cli
└─ backups/<ngày>_<lý do>/          ← bản board trước mỗi lần ghi đè
```

---

## 1. Nguyên tắc làm việc với owner (bắt buộc)

1. **Board owner sửa tay là nguồn thật.** Trước khi làm gì, đọc file `.kicad_pcb` hiện tại (không đọc README thay), in SHA256 + `git rev-parse HEAD`. Nếu board khác lần trước → diff (mục 9.2), báo owner đã sửa gì, commit riêng thay đổi đó *trước* commit của bạn.
2. **Không ghi đè board/schematic gốc khi owner chưa nói.** Thử nghiệm → `reviews/candidates/`. Khi owner bảo "áp vào board chính": sao lưu vào `backups/` trước, ghi, rồi đọc lại SHA để xác nhận.
3. **KiCad đang mở sẽ lưu đè file bạn vừa ghi** (đã mất việc 1 lần vì thế). Trước khi ghi `.kicad_pcb`/`.kicad_pro`: kiểm tra file khoá `~<tên>.kicad_pcb.lck`. Có khoá → bảo owner đóng KiCad *không lưu* hoặc File → Revert sau khi bạn ghi. Sau đó kiểm tra lại số via/segment để chắc bản của bạn còn.
4. **Tự quyết việc thường; chỉ hỏi khi thật cần.** Không hỏi về placement, via, width, số vòng lặp, candidate mới. **Phải hỏi:** dòng tải thực (LED/motor…), MPN + cực tính diode/TVS, mapping chân firmware, tần số PWM nếu ảnh hưởng chiều dài, thao tác không thể hoàn tác (xoá, ghi đè không backup, merge vào `main`, sửa schematic).
5. **Không nhận PASS từ báo cáo tĩnh.** Chỉ native KiCad DRC/ERC (JSON) mới quyết định. Trạng thái mặc định: `CANDIDATE`.
6. **Owner không thích:** via dày đặc, via trên pad, trace dưới thân linh kiện, phải nhắc lại cùng một điều. Thích: board gọn, origin rõ ràng, board nằm giữa tờ giấy.
7. **LayoutRule governance:** Training được tạo dữ liệu, review, đề xuất (`<dự án>/reviews/layout_rule_proposals/*.md`). **Không tự sửa/push/merge** repo LayoutRule; owner duyệt từng thay đổi. Ghim commit LayoutRule đang dùng vào README dự án.
8. **Git:** commit nhỏ, đúng phạm vi, message nói *vì sao*. Không merge vào `main`, không force-push, không `git stash drop`/xoá backup khi owner chưa xác nhận.

---

## 2. Tư duy nền

- **Layout = thực thi ý đồ điện**, không phải "nối hết airwire". DRC = 0 không có nghĩa là mạch chạy đúng.
- **Placement quyết định 80% chất lượng.** Route khó/dài/phải luồn dưới linh kiện ⇒ placement sai ⇒ **đặt lại**, không vá routing. (Thực tế: V7 vá trên V6 vẫn 49 vi phạm; V8 đặt lại từ đầu → 0.)
- **3–4 vòng lặp placement là bình thường.** Ghi số vòng + lý do loại vào REVIEW.md.
- **Cấm route theo thứ tự net-ID** rồi tuyên bố xong khi nối hết (K2).
- Nguồn dữ liệu số (width, clearance, via): **nhà sản xuất + dự án + datasheet** trước; thiếu thì dùng giá trị khởi điểm mục 6 và ghi `assumption`.

---

## 3. Quy trình bắt buộc (6 pha, có cổng kiểm)

### Pha 0 — Hiểu mạch (G0)
- Đọc schematic: danh sách linh kiện, net, rail nguồn và **dòng thực** từng rail/tải, connector, chân MCU (có thể đổi chân không? hỏi firmware).
- ERC phải sạch (hoặc lỗi được giải thích). Footprint ↔ symbol ↔ pinout khớp (A01).
- Viết `layout_intent.json`:
```json
{
  "board": {"w_mm": 30, "h_mm": 30, "layers": 2, "copper_oz": 1},
  "netclasses": {"Power": {"nets": ["/+5V","/GND"], "current_A": 0.5, "width": 0.5, "clearance": 0.2},
                 "LED_Load": {"nets": ["/LED_R","/LED_G","/LED_B"], "current_A": 0.3, "width": 0.3}},
  "blocks": {"usb": ["J1","D1","R1","R2"], "mcu": ["U1","C3","C4","R3"]},
  "anchors": {"J1": "top edge, fixed"},
  "decoupling": {"U1.VDD": "C3", "U1.VCAP": "C4"},
  "hot_loops": [["J1.VBUS","C5","D1","J1.GND"]],
  "priority": {"P1": ["/USB_DP","/USB_DM","decoupling","/CC1","/CC2"], "P2": ["/+5V","/LED_*","/GATE_*"], "P3": ["/UART_*","/SWIM","/NRST","/PWM_*"]},
  "assumptions": ["D-WIDTH used for LED_Load: current not given"]
}
```

### Pha 1 — Floorplan (G1)
Cố định cơ khí trước (connector, lỗ bắt vít, switch, anten: P01). Chia khối chức năng theo luồng tín hiệu/nguồn. Connector ở cạnh board, khối liên quan gần connector của nó.

### Pha 2 — Placement trong khối (G2)
Thứ tự: IC chính → decoupling **sát chân nguồn** → TVS/ESD sát connector → linh kiện phụ theo signal flow. Tiêu chí mục 5. Kiểm courtyard overlap = 0 trước khi route.

### Pha 3 — Routing theo rủi ro (G3)
```
route_P1()  →  pcbkit check: K1 == 0 ?  ── không ──► ghi lý do, adjust_placement(), quay lại P1
                       │ có
                       ▼
route_P2()  →  route_P3()  →  GND pour + stitching (mục 7)  →  refill  →  final_check()
```
Chi tiết P1/P2/P3 ở mục 4.

### Pha 4 — Kiểm tra (G4)
`python pcbkit.py check` K1 = 0 (trừ exempt có lý do) · `layout_audit` · native DRC/ERC JSON (mục 8). Mỗi lỗi: vị trí, net, nguyên nhân, hành động.

### Pha 5 — Bàn giao (G5)
REVIEW.md theo mẫu mục 10, ảnh render, SHA. Trạng thái `CANDIDATE` cho tới khi owner xem và DRC/ERC native sạch. Release cần thêm: polarity/pin-1, silkscreen, mask, 3D, Gerber + drill (G05).

---

## 4. Luật cứng K1/K2/K3 và phân cấp P1/P2/P3

### K1 — Không trace dưới thân linh kiện (body keepout)
| Cấm | Vùng thân = bbox lớp F.Fab (hoặc courtyard nếu không có Fab) |
|---|---|
| Dưới thân R/C/L/D SMD, **giữa hai pad** của cùng linh kiện (kể cả cùng net) | |
| Dưới thân SOT-23/SOT-223 | |
| Dưới vỏ kim loại connector (USB shell, RJ45…) | |

- Vùng xám: trace trong *kênh giữa hai hàng chân* SOIC/TSSOP không coi là dưới thân, nhưng ghi vào REVIEW.md.
- Ngoại lệ do topology bắt buộc (vd. cầu D+/D− của USB-C 16 chân) → `--exempt REF,NET` + giải thích.
- Kiểm: `python pcbkit.py check board.kicad_pcb --exempt J1,/USB_DM` (mục 9B; tương đương `tools/drc_body_keepout.py` của LayoutRule).

### K2 — Cấm route tuần tự theo net-ID rồi tuyên bố xong.
### K3 — Thứ tự bắt buộc: place → P1 → K1 check → (đặt lại nếu fail) → P2 → P3.

| Cấp | Nhóm | Yêu cầu |
|---|---|---|
| **P1** | Cặp vi sai/USB | 0.2 mm (theo PHY), song song suốt, skew ≤ 1 mm, 0 via nếu được, không trace nào cắt ngang, GND tham chiếu liên tục |
| | Decoupling | nguồn → **pad tụ trước** → chân IC; via GND riêng mỗi tụ, ≤ 1 mm từ pad GND tụ |
| | Connector cluster, CC/TVS/bulk, vòng nóng (buck/boost) | diện tích vòng nhỏ nhất; TVS sát connector, return ngắn |
| **P2** | Trunk nguồn, tải dòng lớn, gate MOSFET | width theo dòng + sụt áp ≤ 2%; đổi lớp ≥ 2 via xếp *ngang* trace; trở gate ≤ 3 mm từ chân gate |
| **P3** | UART, debug (SWIM/SWD), NRST, PWM, GPIO | tối đa **1 B.Cu hop ngắn** (≤ 4 mm) mỗi net; không đi dưới P1/P2, không cắt GND tạo khe |

**B.Cu hop trên board 2 lớp:** ngắn, thẳng, vuông góc dòng hồi nếu được; hai hop song song phải cách đủ để GND chảy giữa; sau fill, GND B.Cu phải là **một vùng liền**.

---

## 5. Placement — tiêu chí và dấu hiệu phải đặt lại

Tiêu chí tốt: decoupling tâm–tâm ≤ 2 mm (≤ 3 mm chấp nhận); trở gate ≤ 3 mm; USB ra thẳng từ connector; trunk nguồn đi thẳng không bị P1 chắn; không courtyard chồng; chừa chỗ test/rework (P11); crystal theo datasheet IC (P05 — không ép sát vô điều kiện).

**Phải đặt lại khi:** K1 fail sau P1 · USB phải vòng > 1.5× đường thẳng · tụ decoupling cần via mới tới chân IC · trunk nguồn qua nhiều via · net P3 cần > 1 hop · GND B.Cu bị cắt thành đảo.

Được phép xoay/lật/đổi chân MCU để giảm cắt nhau (P10) — **đổi chức năng chân phải hỏi firmware**.

---

## 6. Giá trị khởi điểm (khi fab/dự án/datasheet không nói)

| Thông số | Giá trị |
|---|---|
| Track tín hiệu / clearance | 0.2 / 0.15–0.2 mm |
| Track theo dòng (1 oz, IPC-2221 ngoài) | 0.3 A → 0.25 · 0.5 A → 0.3 · 1 A → 0.5 · 2 A → 1.0 mm |
| Via tín hiệu / nguồn | drill 0.3 / Ø0.6 · drill 0.4 / Ø0.8 |
| Dòng mỗi via | 0.8 A (drill 0.3) · 1.0 A (drill 0.4) → `n = max(2, ceil(I / I_via))` |
| Sụt áp | mục tiêu ≤ 2 % rail, > 5 % phải sửa. `V = I·ρ·L/(w·t)`, ρ = 1.72e-8 Ω·m, t = 35 µm |
| Copper–edge / hole–hole / hole clearance | 0.3 / 0.25 / 0.25 mm |
| Netclass mẫu (singleRgbCtrl) | Default 0.2/0.15 · LED_Load 0.3 · Power 0.5/0.2 |
| Zone GND | clearance 0.25, min thickness 0.2, thermal gap 0.5 / spoke 0.5, island removal = luôn |

Ghi id giá trị đã dùng (D-FAB, D-WIDTH, D-VDROP, D-VIA từ `rules/layout_defaults.json`) vào `assumptions`.

---

## 7. GND pour và via GND (theo phản hồi owner)

1. **Board 2 lớp: đổ GND cả B.Cu và F.Cu.** Zone F.Cu `GND_TOP` priority thấp hơn mọi zone nguồn (vd. vòm `/+5V`), outline = board inset 0.275 mm, không lưu fill (owner bấm **B** hoặc `kicad-cli --refill-zones`).
2. **Via GND 0.6/0.3, ba loại, đặt theo mục đích (G03), không rải dày:**
   - **Fence:** dọc `+5V` và cặp USB, hai bên, bước **~2.5 mm**, cách mép trace ≥ 0.5 mm.
   - **Island rescue:** raster vùng đồng GND F.Cu (độ phân giải 0.025 mm, trừ clearance 0.25 quanh copper khác net, opening theo min thickness 0.2) → mỗi đảo ≥ 0.5 mm² chưa có via GND/pad THT GND ⇒ 1 via ở điểm xa biên nhất (distance transform). Đây là loại duy nhất được nằm dưới thân linh kiện.
   - **Coverage:** thêm via cho tới khi mọi điểm của pour cách via gần nhất ≤ **3.5 mm**.
3. **Cấm:** via trên pad (cách mọi pad, kể cả pad GND, ≥ 0.25 mm), dưới thân linh kiện (F.Fab + 0.15 mm) ngoài island rescue, trong zone khác net, cách mép board < 0.65 mm; giữa các via GND ≥ 1.0 mm; hole–hole ≥ 0.25 mm.
4. Kết quả mẫu: singleRgbCtrl 30×30 mm → ~47 via thêm (owner chê 127 via là quá dày). Đảo quá hẹp không đặt được via: để KiCad xoá, ghi lại.

---

## 8. Lệnh KiCad và kiểm tra

```powershell
kicad-cli version
# DRC native, đổ lại đồng, kiểm parity schematic, xuất JSON
kicad-cli pcb drc --refill-zones --schematic-parity --severity-all --format json -o reviews\evidence\<ngày>\drc.json <board>.kicad_pcb
#   thêm --save-board nếu muốn lưu vùng đồng đã đổ vào file (chỉ khi owner đồng ý ghi board)
kicad-cli sch erc --severity-all --format json -o reviews\evidence\<ngày>\erc.json <board>.kicad_sch
# Xuất sản xuất (khi release)
kicad-cli pcb export gerbers -o fab\ <board>.kicad_pcb
kicad-cli pcb export drill   -o fab\ <board>.kicad_pcb
kicad-cli pcb render --side top -o render_top.png <board>.kicad_pcb
```
Checker tĩnh: `python pcbkit.py check board.kicad_pcb [--exempt REF,NET]` (clearance theo netclass trong `.kicad_pro`, lỗ khoan, mép board, net hở, đầu trace lơ lửng, K1, courtyard — **bỏ qua zone**, nên net nối qua zone sẽ báo hở: kiểm lại bằng DRC native). Phải có `.kicad_pro` cạnh board, nếu không pcbkit cảnh báo và dùng clearance 0.2. LayoutRule còn có `tools/layout_audit.py board layout_intent.json`.

Đọc DRC JSON: đếm theo `type` và `severity`; mỗi lỗi ghi vị trí + item. `unconnected_items` phải = 0; `schematic_parity` phải = 0.

**Autoroute:** `kicad-cli` **không** autoroute. Đường đã thử: `pcbnew` export DSN → Freerouting JAR → import SES → DRC. Các lần thử 2026-11-17 đều bị loại (lỗi DRC, width sai, unconnected). Chỉ dùng cho candidate, luôn kiểm DRC native, không áp lên board chính.

---

## 9. Kỹ năng sửa file KiCad bằng script

### 9.1 Định dạng (KiCad 10, file version 20260206)
- S-expression. Toạ độ mm, trục Y hướng **xuống**. Góc độ (deg).
- **Tuyệt đối:** `(footprint … (at x y rot))` cấp đầu, `segment start/end`, `arc start/mid/end`, `via (at)`, `zone polygon/filled_polygon (xy)`, `gr_line/gr_rect/gr_arc/gr_circle/gr_poly`, `gr_text (at)`, `dimension`.
- **Tương đối footprint:** mọi thứ *bên trong* footprint (pad `at`, `property … (at)`, `fp_*`). Pad `at` có góc = rot footprint + góc pad.
- Net trong KiCad 10: `(net "/TÊN")` theo tên (không phải số).
- File trên Windows có thể CRLF: **giữ nguyên kiểu xuống dòng** khi ghi (`newline=''`), so sánh SHA sau khi chuẩn hoá LF.
- `.kicad_pro` là JSON: netclass trong `net_settings.classes`, pattern gán net trong `net_settings.netclass_patterns`, rule chung trong `board.design_settings.rules`.

### 9.2 Đọc/so sánh board
Dùng `Board` / phần SEXPR của `pcbkit.py` (mục 9B) thay vì viết lại. Bên trong: parser s-expr tối giản → cây list, `kids(node, tag)`, `kid(node, tag)`. Trích: footprint (ref, at, layer), segment (net, layer, width, start, end), via, zone (net, layer, priority, polygon).
**Diff hai board** (`python pcbkit.py diff old new [--offset dx,dy]`): footprint đổi vị trí/góc; segment thêm/bớt (chuẩn hoá đầu-cuối, gom theo net+layer, tổng chiều dài); via thêm/bớt; zone. Dùng mỗi khi owner vừa sửa.

### 9.3 Ghi board
- **Sửa bằng chèn/thay văn bản** (giữ nguyên mọi thứ khác), không serialize lại cả file — phần WRITER của `pcbkit.py` làm đúng như vậy.
- Thêm via: `(via (at x y) (size 0.6) (drill 0.3) (layers "F.Cu" "B.Cu") (net "/GND") (uuid "<uuid4>"))` chèn trước `(zone` đầu tiên.
- Thêm zone: copy khối zone có sẵn, đổi `layer`/`name`/`priority`/`uuid`, **bỏ `filled_polygon`** để KiCad tự đổ.
- **Dời cả board** (vd. ra giữa A4 297×210, tâm 148.5,105): cộng (dx,dy) cho mọi cặp số của tag tuyệt đối ở 9.1 **trừ** bên trong footprint (giữ `at` cấp đầu của footprint). Đặt `(aux_axis_origin X Y)` và `(grid_origin X Y)` trong `(setup …)` trước `(pcbplotparams`. Origin mặc định: **góc dưới-trái board**. Kiểm: dời ngược phải ra file giống hệt.
- **Đổi tên dự án:** thay tên trong `.kicad_pro` (meta filename, top_level_sheets, sheets), `.kicad_prl`, `.kicad_sch` (`(project "…")` trong instances), `.kicad_pcb` (`sheetfile`); đổi tên file; thêm `title_block` (title/date/rev/comment) sau `(paper …)`.
- Sau mỗi lần ghi: parse lại được, đếm footprint/segment/via/zone khớp kỳ vọng, chạy checker, render ảnh để tự nhìn.

### 9.4 Hình học kiểm tra (đã có trong phần CHECK của `pcbkit.py`)
Pad → hình (rect bo góc / oval / circle) đã xoay theo footprint; segment → capsule bán kính w/2; khoảng cách shape–shape cho clearance; bbox F.Fab đã xoay cho K1; courtyard bbox cho overlap. Render matplotlib: board, pad, trace theo màu net, via, zone khác GND, chú thích — luôn xem ảnh trước khi báo cáo.

---

## 9A. Phân tích ảnh (bắt buộc — owner phản hồi chủ yếu bằng ảnh chụp)

**Checker không thấy được thứ owner thấy.** Các lỗi owner bắt được trong dự án trước đều qua ảnh, checker tĩnh báo 0: vùng đồng F.Cu trống dưới U1 và trong vòm J1 (đảo bị KiCad xoá), via dày đặc, via sát pad, khe trống giữa linh kiện.

### Tạo ảnh để tự xem
- **Ảnh KiCad thật** (ưu tiên, có đồng đã đổ): `kicad-cli pcb export svg --layers F.Cu,B.Cu,Edge.Cuts,F.Fab --mode-single --exclude-drawing-sheet -o x.svg <board>` rồi chuyển PNG; hoặc `kicad-cli pcb render --side top|bottom -o x.png` (3D). Phải refill trước (`kicad-cli pcb drc --refill-zones --save-board` trên **bản copy**, không trên board owner).
- **Ảnh schematic hoá** (`python pcbkit.py render`, mục 9B): board, pad, trace màu theo net, via (via mới tô màu khác), zone khác GND, chú thích net, lưới mm. Dùng để so sánh trước/sau.
- **Ảnh theo vùng**: mỗi khối (USB/nguồn, MCU/UART, driver tải) + zoom từng linh kiện quan trọng. Script mẫu: `singleRgbCtrl/routing/render_review_regions.py`. Ảnh toàn board không đủ để thấy lỗi nhỏ.
- **Bản đồ vùng đồng GND** (raster mục 7): tô đảo không nối GND bằng màu cảnh báo; đây là cách thấy "chỗ còn trống" trước owner.

### Xem gì trên ảnh (đi lần lượt, ghi kết quả vào REVIEW.md)
1. **Vùng đồng:** đảo/khe trống, mảng đồng mảnh, GND B.Cu bị trace cắt thành nhiều mảnh, vùng dưới IC không có đồng.
2. **Via:** mật độ (có dày quá không), via trên/sát pad, via dưới thân linh kiện, via sát mép board, via nằm trong zone khác net.
3. **Trace:** đi dưới thân / giữa hai pad (K1), cặp USB có song song đều không, đường vòng vô lý, góc nhọn, đoạn lẻ (stub), trace sát mép.
4. **Placement:** linh kiện lệch lưới/không thẳng hàng, khoảng trống lớn bất thường, decoupling xa chân IC, silkscreen đè pad hoặc đè nhau, ref khó đọc.
5. **So sánh trước/sau:** đặt hai ảnh cạnh nhau, khoanh vùng thay đổi; số liệu phải khớp với thứ nhìn thấy.

### Đọc ảnh owner gửi
- Xác định: lớp nào (đỏ = F.Cu, xanh = B.Cu trong KiCad mặc định), vùng nào (dựa vào ref linh kiện, tên pad/net in trên pad), owner muốn gì ("còn trống" = đảo đồng hoặc khe cần via; "dày quá" = giảm mật độ).
- Đổi vị trí trên ảnh → toạ độ board: dùng ref linh kiện và pad có toạ độ đã biết làm mốc; nhớ board có thể đã dời gốc (vd. +133.5, +90).
- Trước khi sửa: kiểm file hiện tại có đúng là bản trong ảnh không (KiCad có thể đang mở bản cũ — mục 1.3). Nếu ảnh không khớp file, nói với owner.
- Sau khi sửa: tạo lại ảnh cùng góc nhìn, xem lại chính chỗ owner chỉ, gửi ảnh mới kèm báo cáo.

---

## 9B. pcbkit — thư viện Python để định hình placement + routing bằng script

**Đây là cách V8 của singleRgbCtrl được làm ra** (0 lỗi clearance, 0 trace dưới thân linh kiện): placement là một dict toạ độ, mọi track P1/P2 được vẽ tay bằng polyline qua tâm pad và điểm gấp do mình chọn, theo đúng thứ tự ưu tiên; A* chỉ dùng để *hỗ trợ* net P3; mỗi vòng lặp: viết file → check → render → nhìn ảnh → sửa placement. Kiểm chứng: `singleRgbCtrl/layout_v8.py` dựng lại đúng V8 (181 track, 30 via, 24 vị trí linh kiện trùng khớp).

Vị trí: **một file** `Training/pcbkit.py` (bản dùng ngay) và `Hai2111/LayoutRule` `tools/pcbkit.py` (bản gốc, nhánh `proposal/pcbkit`, chờ owner merge). Cài một lần: `pip install numpy opencv-python matplotlib`. Dòng lệnh: `python pcbkit.py <lệnh>` ở gốc Training; dùng như thư viện: `sys.path.insert(0, '<gốc Training>')` rồi `from pcbkit import …`. **Không tách pcbkit ra nhiều file** — thêm chức năng thì thêm section trong cùng file.

| Section trong `pcbkit.py` | Việc | Dùng |
|---|---|---|
| BOARD | Đọc board: footprint (pad tuyệt đối, thân F.Fab, courtyard), track/via/zone có sẵn, outline, netclass từ `.kicad_pro` | `b = Board(path)`; `b.place(ref,x,y,rot)`; `b.P('U1.3')`; `b.poly(pts,w,net,layer)`; `b.via(c,net)`; `b.keep_existing_copper()`; `b.place_check()` |
| ROUTER | A* lưới 0.05 mm, 8 hướng, 2 lớp; tôn trọng clearance netclass, lỗ, mép, vùng K1, zone khác net; phạt B.Cu ×3, via 10, trong IC ×4, rẽ | `Router(b).route(net, 'U1.2', 'U2.3', 0.2, layers=(F,B), allow_via=True)`; `src='tree'` = nối từ đồng có sẵn của net |
| WRITER | Ghi lại file bằng sửa văn bản: dời footprint (xoay cả góc pad/property), thay hoặc thêm track/via, bỏ fill để KiCad đổ lại; `zone_text()` tạo zone | `write(b, out)`; `write(b, out, copper='append')` |
| CHECK | Kiểm hình học độc lập (mục 8) + vùng K1 tự sinh: khe giữa 2 pad linh kiện thụ động, thân SOT/Q, khe giữa chân connector, vỏ connector có shell; `extra_keepouts` cho riêng dự án | `python pcbkit.py check board --exempt J1,/USB_DM` |
| STITCH | GND_TOP + via GND theo mục 7 (fence / island / coverage) | `python pcbkit.py stitch in out --fence /+5V,/USB_DP,/USB_DM` |
| TRANSFORM | Dời board ra giữa tờ giấy + origin (tự kiểm dời ngược), đặt origin, đổi tên dự án an toàn + title block | `python pcbkit.py center in out`; `origin in out X Y`; `rename folder old new --title …` |
| DIFF | So sánh hai board (mục 9.2) | `python pcbkit.py diff old new` |
| RENDER | Ảnh matplotlib để tự xem (mục 9A); `region=` để zoom, `highlight=` tô via mới | `python pcbkit.py render board out.png --region x0,y0,x1,y1` |

**Mẫu script layout cho dự án mới** (một file `<dự án>/layout_vN.py`, chép khung từ `singleRgbCtrl/layout_v8.py`):
```python
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # gốc Training
from pcbkit import Board, F, B, Router, write, check, render
b = Board('<dự án>/<dự án>.kicad_pcb')              # footprint lấy từ board đã update từ schematic
PL = dict(U1=(21.9, 17.2, 0), C3=(16.75, 20.81, -90))   # placement (x, y, rot)
for r, p in PL.items(): b.place(r, *p)
print(b.place_check())                         # courtyard chồng / ra ngoài mép
P, S, V = b.P, b.poly, b.via
# P1 — vẽ tay: cặp USB song song, decoupling (nguồn → pad tụ → chân IC), via GND riêng mỗi tụ
S([P('J1.B6'), (20.25, 8.85), (21.25, 8.85), P('J1.A6')], 0.2, '/USB_DP')
S([P('C3.2'), (15.75, 21.635)], 0.4, '/GND'); V((15.75, 21.635), '/GND')
# P2 — trunk nguồn, tải, gate  ·  P3 — vẽ tay hoặc A* hỗ trợ:
Router(b).route('/UART_TX', 'U1.2', 'U2.3', 0.2, layers=(F, B), allow_via=True)
write(b, 'candidate.kicad_pcb')                # cần .kicad_pro cùng tên bên cạnh
check('candidate.kicad_pcb', exempt=[('J1', '/USB_DM')])
render(b, 'candidate.png', 'vN')               # rồi XEM ảnh (mục 9A)
```
Quy tắc khi dùng: toạ độ theo hệ của board hiện tại (board đã dời ra giữa A4 thì cộng offset, vd. +133.5, +90); placement sai thì sửa `PL` và chạy lại cả script, không vá trace; mỗi vòng lặp lưu thành candidate riêng (board + REVIEW.md + ảnh; script giữ là `layout_vN.py`); A* không thay cho suy nghĩ — P1/P2 luôn vẽ tay. Giới hạn: pad góc lẻ (không phải bội 90°) chỉ xấp xỉ bằng bbox; checker không xét zone; footprint mặt dưới chưa được thử.

---

## 10. Mẫu REVIEW.md cho mỗi candidate

```markdown
# <Dự án> — vN <mô tả ngắn> (<ngày>)
## Nguồn
| file | SHA256 |  (board gốc, board candidate, schematic) — LayoutRule @ <commit>
## Thay đổi so với bản trước   (owner sửa gì / Claude sửa gì, tách riêng)
## Vòng lặp placement          (vòng 1: lý do loại … vòng N: đạt)
## Kiểm tra
- Tĩnh: clearance X · body-keepout X · courtyard X · open X (checker không xét zone)
- Native: DRC <n lỗi theo loại> · ERC <n> · unconnected <n> · parity <n>  (kicad-cli version, file JSON)
## Số liệu   USB D+/D− mm, via, skew · trunk nguồn mm, via, sụt áp mV · decap mm · số via GND
## Lỗi có chủ ý / ngoại lệ đã được owner chấp nhận
## Còn chờ owner   (câu hỏi cụ thể)
## Trạng thái   CANDIDATE | ACCEPTED_BY_OWNER | DRC_CLEAN | RELEASED
```

---

## 11. Ngoại lệ đã gặp (tham khảo khi lặp lại)

- **USB-C 16 chân:** hai cặp VBUS nằm hai bên D+/D−. Nối hai VBUS: (a) dây chữ U B.Cu sau đầu pad, hoặc (b) zone `+5V` hình vòm trên F.Cu vượt qua đầu pad (owner chọn b). Cầu D− A7↔B7 bắt buộc vòng qua đầu pad → exempt K1.
- **PWM dài do vị trí chân** (vd. 32 mm): chấp nhận cho P3 nếu không vi phạm K1 và không có yêu cầu tốc độ.
- **Nhánh GND ngắn dưới SOT-23 / UART giữa chân header** trong bản owner sửa: báo cáo, không tự sửa board owner.

---

## 12. Checklist trước khi báo "xong"

- [ ] Đọc board hiện tại, SHA + git HEAD; diff với lần trước; commit riêng thay đổi của owner
- [ ] Có backup trước khi ghi đè; KiCad không mở khi ghi; đọc lại SHA sau khi ghi
- [ ] `layout_intent.json` cập nhật; P1 → K1 = 0 → P2 → P3 đúng thứ tự; script `layout_vN.py` chạy lại được ra đúng candidate
- [ ] Không via trên pad, không trace dưới thân (trừ exempt), via GND thưa & có mục đích
- [ ] Đã tự xem ảnh (toàn board + từng vùng + bản đồ đồng GND) theo mục 9A; chỗ owner chỉ trong ảnh đã xem lại sau khi sửa
- [ ] Native DRC/ERC JSON đã chạy và ghi số liệu; không gọi PASS từ checker tĩnh
- [ ] REVIEW.md + ảnh render; README dự án cập nhật việc còn mở
- [ ] Commit + push lên nhánh làm việc; **không** merge `main` khi owner chưa nói
- [ ] Báo owner ngắn gọn: đã làm gì, kết quả số, việc owner cần làm (vd. đóng KiCad, bấm B, chạy DRC)
