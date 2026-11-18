# Hướng dẫn cho Claude Code chạy trên bamboo (Training repo)

Dành cho Claude Code chạy **trực tiếp trên máy owner** (Windows, máy `bamboo`) trong `D:\Data\hai\app\Kicad\Auto\Training`. File này nằm trong `singleRgbCtrl/`. Đọc nó cùng `../CLAUDE.md` (hướng dẫn layout chung) và `CLAUDE.md` của dự án. Viết ngày 2026-11-18.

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

## 3. Dự án mới, quy trình layout, bài học

Tất cả nằm trong **`../CLAUDE.md`** (file duy nhất cho layout ở gốc repo).
