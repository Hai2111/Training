# pcbops — bộ tool tự động cho việc lặp lại của layout PCB (KiCad 10)

> **English summary.** `pcbops` automates repetitive KiCad 10 layout work for AI agents: GND planes and power-plane regions,
> current-sized power pours with clearance-equals-width rules, coupled differential pairs from one 45° centreline (with
> neck-down tails and impedance check), length matching with chamfered meanders measured along the real signal path, and
> GND via stitching (pad vias, fences, grid), plus SMPS layout measurements (hot-loop closure and area, SW node, quiet-net
> spacing, Kelvin feedback) and automatic pad-gap rules for fine-pitch footprints. The agent writes one JSON spec; the tool does the geometry, checks clearance
> before writing, runs KiCad DRC and prints a few summary lines. Exit code 0 = clean, 2 = work left for the agent ("!"
> lines), 1 = bad input (one JSON line). Start with `AGENT_GUIDE.md`; evaluation tasks are in `eval/`.

Agent viết **một file spec JSON** nói ý đồ (net nào mang bao nhiêu dòng, cặp vi sai đi hành lang nào, nhóm nào phải bằng chiều
dài, bước lưới via). Tool làm hình học, kiểm khe trước khi ghi, chạy DRC của KiCad và in **vài dòng tóm tắt**; chi tiết trong
`<out>.ops.json`. Không bao giờ ghi đè board đầu vào (trừ khi `out` trùng `pcb`).

## Chạy nhanh

Cần KiCad 10 (Windows: cài mặc định ở `C:\Program Files\KiCad\10.0`; `run.cmd` tự tìm Python của KiCad, hoặc đặt `KICAD_PYTHON`).

```
run.cmd run examples\01_power_T01\spec.json          plane + pour nguồn theo dòng + đổ via
run.cmd run examples\02_pair_T24\spec.json           cặp vi sai từ một đường tâm + bù lệch + kiểm trở kháng
run.cmd run examples\03_stitch_T50\spec.json         plane + đổ via trên board 36 x 48 mm
run.cmd run examples\04_match_T50\spec.json          bù chiều dài một bus (nhóm không đủ chỗ được hoàn lại)
tests\run_selftest.cmd --pure --examples              tự kiểm (~40 s);  --corpus: 50 board (~6 phút)
tests\run_counterexamples.cmd                         32 phản ví dụ: đầu vào cố ý gây khó (~9 phút)
```

Linux/macOS: `./run.sh` (Python có module `pcbnew`).

## Lệnh

| Lệnh | Làm gì |
|---|---|
| `run spec.json` | chạy cả chuỗi: planes → power → pairs → match → stitch → luật `.kicad_dru` (kể cả `PAD_GAP_<ref>` cho footprint bước nhỏ) → fill zone → check → smps (chỉ đo, nếu spec có) |
| `planes` / `power` / `pair` / `match` / `stitch` `--pcb IN --out OUT --spec S` | chỉ một bước của spec |
| `check --pcb X [--spec S]` | DRC + bề rộng track + chạc 90° + pour bị thắt (kèm vật cản) + chiều dài + trở kháng |
| `lengths --pcb X [--nets A,B]` | chiều dài tổng và theo đường đi giữa hai pad của từng net |
| `impedance --target 90 --height 0.2 --er 4.3` | gợi ý width/gap cho cặp vi sai (không cần KiCad) |

Mã thoát: **0** sạch · **2** chạy xong nhưng còn việc cho agent (các dòng `!`, kể cả cảnh báo khoá lạ) · **1** lỗi đầu vào (in một dòng `{"error": ...}`).
Không khai `out` thì kết quả ghi vào `<pcb>.ops.kicad_pcb`; ghi đè đầu vào chỉ khi khai `"overwrite": true`.

## Cấu trúc

```
run.cmd, run.sh          điểm vào (tự tìm Python của KiCad)
pcbops/ops.py            các bước và CLI
pcbops/geom.py           hình học thuần (meander, vát góc, dogleg, IPC-2221, IPC-2141A) — kiểm thử không cần KiCad
pcbops/checks.py         DRC qua kicad-cli, chạc 90°, pour bị thắt + vật cản, trở kháng
pcbops/route_lang.py     cú pháp đường tâm (từ repo Training): "z:C1.1", "x=…", "ne 0.5", "via"…
pcbops/smps.py           đo bộ nguồn xung: vòng nóng, nút SW, net yên, FB Kelvin, tụ boot (sổ luật H30–H34)
examples/                4 ví dụ chạy được (đầu vào lấy từ bộ 50 board Training)
tests/selftest.py        tự kiểm: --pure, --examples, --corpus; tests/corpus/ = 50 board của bộ Training 16/12 + corpus.json
eval/                    5 bài đánh giá cho agent khác + grade.cmd chấm khách quan (xem eval/EVAL_GUIDE.md)
AGENT_GUIDE.md           quy trình, đủ khoá của spec, cách đọc tóm tắt, giới hạn
TEST_REPORT.md           kết quả tự kiểm của bản này
CHANGELOG.md             thay đổi và lỗi đã tìm thấy khi tự kiểm
COUNTEREXAMPLES.md       32 phản ví dụ: hành vi đúng, kết quả bản cũ / bản mới, giới hạn còn lại
```

Nguồn: repo `Hai2111/Training`, nhánh `vector/refkit-2026-12-01`, thư mục `pcbops_kit/`.
