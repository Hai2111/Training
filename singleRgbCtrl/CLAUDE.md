# Claude Code instructions — Training STM8 RGB KiCad

> **singleRgbCtrl is closed (rev 1.0, 2026-11-18).** The layout process, rules and lessons for every project are in `../CLAUDE.md`; it supersedes the routing tasks below (kept for history). Repo sync / DRC-ERC / tagging steps for this project are in the appendix at the end of this file.

## Start / trust
1. Read `README.md`, `TRAINING_README.md`, `reviews/REVIEW_2026-11-17-layout.md`, `ROUTING_RULES.md`, `routing/README.md`, `REVIEW.md`, `PLACEMENT_V6_PLAN.md`, `LAYOUT_RULES.md`.
2. Read **the current target KiCad source**, not the README as a proxy. Print its SHA256, Git HEAD and matched `.kicad_pro/.kicad_sch` status. Owner's local PCB may differ from `main`; preserve it.
3. **Never modify original schematic/PCB or overwrite manually edited baseline.** All route experiments and reports go into a new work directory.
4. A planning response is not routing. To claim routing execution, produce actual `.dsn`, `.ses`, candidate `.kicad_pcb` and native KiCad DRC JSON, with the installed Freerouting and KiCad versions.
5. No unsupported claims that KiCad CLI directly autoroutes; `pcbnew` DSN/SES bridge + Freerouting JAR is the tested architecture **by source inspection**, not yet run by us.

## Task
- Classify existing net constraints and decide candidate scope **one net group at a time**.
- First attempt: group `/GATE_G`, `/GATE_B`; but when gate traces remain long, feed placement changes R5/R6/Q2/Q3 into V6 before rerouting.
- After that: `/LED_B`, `/UART_TX`, `/UART_RX`, then `/USB_DP`+`/USB_DM` as matched group. CC2 last. Do not treat high-current/power net reroute as valid without load budget and return analysis.
- Read official source repositories (freerouting/freerouting, LGAI-Research/PCBWorld) and `LayoutRule` for decision support; do not copy repo code without license review.

## Execute when desktop dependencies exist
1. `python routing/audit_pcb.py <board>` and save manifest; hash file.
2. `python routing/route_controller.py --board <board> --net /GATE_G --net /GATE_B` (plan-only).
3. If KiCad Python + Freerouting dependencies validated, repeat with `--execute --pcb-python <KiCad-python> --jar <freerouting.jar>`.
4. Inspect `run.json`, `routing_diff.json`, native `baseline_drc.json` and `candidate_drc.json`. Reject on protected changes, broken parity, new hard DRC, no actual route or worse return current path.
5. Evaluate phase changes and update `REVIEW.md` with before/after **source SHA, net length, via and DRC**, then consider another candidate. Never label PASS on static reports alone.

Do not ask the owner to repeatedly approve ordinary candidate changes in a sandbox. Do ask only for genuine electrical constraints (LED max current, external UART drive conflict, D1 MPN) that cannot be inferred. The first published route must remain a candidate until native checks pass.

## LayoutRule upstream governance
- The canonical rules live in [Hai2111/LayoutRule](https://github.com/Hai2111/LayoutRule); consume an explicitly pinned commit or release. Training may generate PCB data, review reports and proposals, **not automatically edit, push or merge upstream rules**.
- Send proposed improvements as local `reviews/layout_rule_proposals/*.md` or an unmerged proposal with before/after geometry, source PCB hashes, evidence, constraints and counterexamples. The owner must expressly approve the exact canonical change before it becomes applicable.
- The owner controls LayoutRule governance; a successful Training DRC or autorouting experiment is not sufficient for automatic rule promotion.
- Preserve all local manual edits and do not claim branch protection is configured merely because governance documentation exists.

---

# Appendix — Hướng dẫn cho Claude Code chạy trên bamboo (Training repo)

Dành cho Claude Code chạy **trực tiếp trên máy owner** (Windows, máy `bamboo`) trong `D:\Data\hai\app\Kicad\Auto\Training`. Đọc cùng `../CLAUDE.md` (hướng dẫn layout chung). Viết ngày 2026-11-18.

### 0. Bối cảnh

- Dự án đầu tiên đã đóng thành **singleRgbCtrl rev 1.0** (STM8S003F3P6 + CH340C, USB-C, 30×30 mm, 2 lớp). Toàn bộ file liên quan nằm trong `singleRgbCtrl/` trên nhánh GitHub **`candidates/v8-claude-2026-11-18`** (HEAD lúc viết: `cb042eb`).
- Session trước chạy trên cloud, chỉ đọc/ghi được file trên bamboo, **không chạy được git, không xoá/di chuyển được file**. Vì vậy repo trên bamboo có thể đang ở trạng thái lai: một phần đã chuyển vào `singleRgbCtrl/`, một phần còn ở gốc. Việc đầu tiên của bạn là đưa nó về đúng nhánh.
- `main` trên GitHub còn giữ board cũ (`9bbb6469…`). **Không merge nhánh vào `main` khi owner chưa nói "merge".**

### 1. Đồng bộ repo trên bamboo (làm một lần)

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

### 2. Đóng hẳn singleRgbCtrl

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

### 3. Dự án mới, quy trình layout, bài học

Tất cả nằm trong **`../CLAUDE.md`** (file duy nhất cho layout ở gốc repo).
