# Hướng dẫn cho Claude Code chạy trên bamboo (Training repo)

Dành cho Claude Code chạy **trực tiếp trên máy owner** (Windows, máy `bamboo`) trong `D:\Data\hai\app\Kicad\Auto\Training`. File này nằm trong `singleRgbCtrl/`. Đọc nó cùng `singleRgbCtrl/CLAUDE.md` trước khi làm bất cứ gì. Viết ngày 2026-11-18.

## 0. Bối cảnh

- Dự án đầu tiên đã đóng thành **singleRgbCtrl rev 1.0** (STM8S003F3P6 + CH340C, USB-C, 30×30 mm, 2 lớp). Toàn bộ file liên quan nằm trong `singleRgbCtrl/` trên nhánh GitHub **`candidates/v8-claude-2026-11-18`** (HEAD lúc viết: `cb042eb`).
- Session trước chạy trên cloud, chỉ đọc/ghi được file trên bamboo, **không chạy được git, không xoá/di chuyển được file**. Vì vậy repo trên bamboo có thể đang ở trạng thái lai: một phần đã chuyển vào `singleRgbCtrl/`, một phần còn ở gốc. Việc đầu tiên của bạn là đưa nó về đúng nhánh.
- `main` trên GitHub còn giữ board cũ (`9bbb6469…`). **Không merge nhánh vào `main` khi owner chưa nói "merge".**

## 1. Đồng bộ repo trên bamboo (làm một lần)

Đóng KiCad trước. Dùng PowerShell. Dừng lại và báo owner nếu bất kỳ bước nào lỗi.

```powershell
cd D:\Data\hai\app\Kicad\Auto\Training
git --version; git remote -v; git branch --show-current; git status --short

# 1a. Sao lưu nguyên folder (gồm cả file bị .gitignore như routing_runs, *.kicad_prl, .history)
$bk = "D:\Data\hai\app\Kicad\Auto\Training_backup_$(Get-Date -Format yyyyMMdd_HHmm)"
robocopy . $bk /E /XD .git /NFL /NDL /NJH /NJS

# 1b. Cất thay đổi local (có thể lấy lại bằng git stash pop), rồi chuyển sang nhánh
git stash push -u -m "before singleRgbCtrl sync"
git fetch origin candidates/v8-claude-2026-11-18
git checkout -B candidates/v8-claude-2026-11-18 origin/candidates/v8-claude-2026-11-18
```

Sau khi checkout, đưa các thứ **không có trong git** từ bản sao lưu vào đúng chỗ (nếu chúng còn ở gốc hoặc chưa có trong `singleRgbCtrl/`):

| Từ bản sao lưu | Đến |
|---|---|
| `routing_runs\` (hoặc `singleRgbCtrl\routing_runs\` nếu owner đã chuyển tay) | `singleRgbCtrl\routing_runs\` |
| `stm8_rgb_usb_c_v2\.history\` | `singleRgbCtrl\stm8_rgb_usb_c_v2\.history\` |

Rồi kiểm tra và **báo cáo**, không tự sửa:
- So từng file trong bản sao lưu với file cùng đường dẫn trong `singleRgbCtrl/` (bỏ qua khác biệt CRLF/LF). Liệt kê file nào chỉ có trong bản sao lưu, hoặc nội dung khác.
- Board cuối cùng của owner: SHA256 (sau khi chuẩn hoá LF) của `singleRgbCtrl\stm8_rgb_usb_c_v2\stm8_rgb_usb_c_v2.kicad_pcb` phải khớp bản đã lưu lúc 11:24 ngày 18/11 (bản có `aux_axis_origin 133.5 120` và 60 via GND).
- Owner muốn ở gốc **chỉ còn 2 thư mục**: `singleRgbCtrl\` và `SyringPump\` (cộng `.git` ẩn). Mọi thứ khác ở gốc (`.github`, `.claude`, các `.md`, `reviews`, `routing`, `routing_runs`, `stm8_rgb_usb_c_v2`, file `.bat`/log) đã có bản trong `singleRgbCtrl\` hoặc trong bản sao lưu: liệt kê, rồi xoá khi owner đồng ý. Không đụng vào `SyringPump\` trừ khi owner giao việc.
- **Không** `git stash drop`, **không** xoá bản sao lưu cho tới khi owner xác nhận.

## 2. Đóng hẳn singleRgbCtrl

```powershell
cd D:\Data\hai\app\Kicad\Auto\Training\singleRgbCtrl
kicad-cli version
$ev = "reviews\evidence\2026-11-18-final"; New-Item -ItemType Directory -Force $ev | Out-Null
kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all --format json -o "$ev\drc.json" singleRgbCtrl.kicad_pcb
kicad-cli sch erc --severity-all --format json -o "$ev\erc.json" singleRgbCtrl.kicad_sch
```
- `--save-board` ghi lại vùng đồng đã đổ vào `singleRgbCtrl.kicad_pcb`; nếu owner không muốn đổi file, bỏ cờ này.
- Đọc JSON, ghi số lỗi/cảnh báo theo loại vào `singleRgbCtrl/README.md` (mục "Open before manufacture" → bước 1) và `singleRgbCtrl/REVIEW.md`, kèm `kicad-cli version` và SHA256 board.
- Nếu DRC còn lỗi: sửa trong một candidate mới dưới `singleRgbCtrl/reviews/candidates/`, **không** sửa thẳng `singleRgbCtrl.kicad_pcb` khi owner chưa đồng ý.
- Commit + push, rồi gắn tag (session cloud không đẩy được tag):
  ```powershell
  git add singleRgbCtrl; git commit -m "singleRgbCtrl: native KiCad DRC/ERC evidence"; git push
  git tag -a singleRgbCtrl-v1.0 -m "singleRgbCtrl rev 1.0" 1266ba5; git push origin singleRgbCtrl-v1.0
  ```
- Các mục còn mở chỉ owner quyết được: D1 MPN + chiều chân, dòng LED tối đa, xác nhận firmware `PWM_R` = PA3.

## 3. Bắt đầu dự án mới

1. Mỗi dự án là một thư mục ở gốc `Training/` (ví dụ `SyringPump/`). Mọi thứ của dự án nằm trong đó: KiCad files, `README.md`, `CLAUDE.md` riêng (chép phần quy tắc chung + LayoutRule governance từ `singleRgbCtrl/CLAUDE.md`), `.gitignore` (chép từ `singleRgbCtrl/.gitignore`), `REVIEW.md`, `reviews/`. Không đặt file nào ở gốc repo.
2. CI: GitHub chỉ chạy workflow ở `.github/workflows/` tại gốc; owner muốn gốc gọn nên CI đang tắt. Bản cũ để tham khảo: `singleRgbCtrl/ci/routing-static.yml`. Chỉ bật lại khi owner yêu cầu.
3. Đọc luật layout từ LayoutRule, **ghim commit cụ thể** (ghi SHA vào `<tênDựÁn>/README.md`):
   - `https://github.com/Hai2111/LayoutRule` → `CODEX_ROUTING_GUIDE.md` trước, rồi `AGENT_LAYOUT_PLAYBOOK.md`, `LAYOUT_RULES.md`, `rules/layout_defaults.json`, `LESSONS_LEARNED.md`.
   - Checker: `tools/drc_body_keepout.py`, `tools/layout_audit.py`.
4. Quy trình bắt buộc (K3): viết `layout_intent.json` từ schematic → placement → route P1 → `drc_body_keepout.py` = 0 → route P2 → route P3 → refill → DRC/ERC native. Placement sai thì đặt lại, không vá routing.
5. Mỗi phiên bản là một candidate trong `reviews/candidates/vN_*/` với `REVIEW.md` (SHA, số liệu, lỗi có chủ ý, trạng thái). Chỉ đổi board chính khi owner nói.

## 4. Bài học từ session 2026-11-17/18 (đừng lặp lại)

- **KiCad đang mở sẽ lưu đè file bạn vừa ghi.** Trước khi ghi `.kicad_pcb`: kiểm tra file khoá `~*.lck`; nếu có, bảo owner đóng KiCad (không lưu) hoặc File → Revert. Ghi xong, đọc lại SHA để xác nhận.
- **Luôn sao lưu trước khi ghi đè** board của owner (thư mục `backup_*` hoặc candidate), và so sánh (cmp) board owner vừa lưu với bản trước để biết owner đã sửa gì trước khi làm tiếp.
- **Board owner sửa tay là nguồn thật.** Ghi lại thay đổi của owner thành commit riêng trước commit của bạn.
- **Via GND:** không đặt trên pad; tránh thân linh kiện; cứu đảo đồng (island) bằng 1 via; phủ thưa (~3.5 mm), bọc `+5V`/USB ~2.5 mm. Owner không thích dày đặc.
- **Dời cả board** (ví dụ ra giữa tờ A4): chỉ dịch toạ độ tuyệt đối (footprint `at`, segment, via, zone, gr_*); toạ độ bên trong footprint là tương đối. Kiểm bằng dịch ngược = file gốc.
- **Hỏi owner chỉ khi** là ràng buộc điện thật (dòng tải, MPN, firmware) hoặc thao tác không thể hoàn tác. Còn lại tự quyết, ghi lý do vào `REVIEW.md`.
- Commit message kết thúc bằng dòng attribution theo hướng dẫn của phiên.
