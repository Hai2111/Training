# kitbench: đo bộ đặt linh kiện của pcb-agent-kit trên 50 thiết kế tham chiếu

Thư mục này trả lời bằng số đo ba câu hỏi về bộ đặt linh kiện tự động ([pcb-agent-kit](https://github.com/Hai2111/pcb-agent-kit)):
tool xếp có gần mức đặt tay không, điểm tool tự chấm có đoán được placement nào đi dây dễ không, và chọn seed bằng
đi dây thử thì lợi bao nhiêu.

Cách đo: với từng topology, kit xếp linh kiện lên đúng biên dạng board của thiết kế tham chiếu, hết seed này tới seed
khác. Mỗi placement được một **trọng tài** (`pipeline/trial_route.py` của kit: bộ đi dây thử đơn giản, giống hệt nhau
cho mọi placement) đi dây, KiCad đổ đồng và chạy DRC bằng luật của board, rồi `refkit/score.py` chấm phần bố trí.
Placement tay của thiết kế tham chiếu (bỏ hết dây) được chấm bằng đúng trọng tài đó để làm mốc.

## Kết quả lần đo 2026-12-08

10 giờ, 3290 placement của kit trên 53 bài (50 topology và 3 biến thể), 50 placement tay, không lần nào công cụ hỏng.
Báo cáo đầy đủ: [results/2026-12-08/REPORT.md](results/2026-12-08/REPORT.md).

| | Số đo |
|---|---|
| Thước đo có tin được không | Trên 50 placement tay, trọng tài nối hết cả 50, DRC 0 lỗi, dùng tổng 32 via: bằng đúng 32 via của bản đi dây tay |
| Placement của kit hợp lệ (đặt đủ, không chồng, nối hết, DRC 0 lỗi) | 3001/3290 (91 %) |
| Tổng via trên 43 board so sánh được | đặt tay 28 · kit tự chọn seed 65 · trọng tài chọn trong cùng 6 seed đó 48 · tốt nhất trên mọi seed 28 |
| Số board kit không kém đặt tay (via ≤ tay) | kit tự chọn 30/50 · trọng tài chọn trong 6 seed 34/50 · tốt nhất mọi seed 39/50 |
| Điểm của kit có đoán được số via không | tương quan hạng trung bình 0,25 trên 24 board có số via đổi theo seed (1 = đoán đúng, 0 = không liên quan) |
| Board kit không lần nào đặt đủ linh kiện | T02, T06, T13, T22, T34, T45 |
| Logic viết tay so với logic sinh từ dataset (T50) | sinh từ dataset: tốt nhất 2 via, trung vị 6; viết tay: tốt nhất 4, trung vị 10 |

Đọc các số này thế nào:

- **Chọn seed bằng trọng tài là chỗ lợi nhất và rẻ nhất**: cùng 6 seed, tổng via từ 65 xuống 48. Kit có sẵn việc này
  (`run_pipeline.py --judge`).
- **Tool đạt mức đặt tay khi được thử đủ nhiều seed** (28 so với 28 via), nhưng 6 seed mặc định thì chưa.
- **Sáu board tool không xếp nổi**: ở mỗi board, seed nào cũng còn đúng một linh kiện không có chỗ đặt (T02: C1,
  T06: D2, T13: U1, T22: SW1, T34: D1, T45: J2), nên thử thêm seed không giúp gì. Bỏ gợi ý «sát cạnh» cho nút bấm và
  còi (bài T22r, T34r) cũng không cứu được. Đây là việc phải quyết định tay hoặc phải sửa bộ đặt.
- Biên dạng board ở đây là của thiết kế tham chiếu, vốn được vẽ vừa khít placement tay: với mọi cách xếp khác nó chật hơn.
  Phép đo vì thế nghiêng về phía đặt tay.
- Số via của trọng tài phụ thuộc thứ tự đi net dù đã thử 6 thứ tự (chỉ thử 4 thì 13 % placement bị tính thừa via):
  **chênh 1–2 via giữa hai placement chưa nói được gì chắc**.

## Cần gì

- Windows, KiCad 10 (mặc định ở `C:\Program Files\KiCad\10.0\bin`; chỗ khác thì `--kicad-bin`), Python 3.12 trên PATH.
- Một bản checkout của pcb-agent-kit có `pipeline\trial_route.py` (nhánh `vector/kit-v3-judge` từ commit `7aba338`).
  Chỉ chỗ bằng `--kit`, hoặc biến môi trường `PCB_AGENT_KIT`, hoặc đặt nó cạnh repo này với tên `pcb-agent-kit`.

Mọi lệnh dưới đây chạy từ thư mục gốc của repo. Không cần chuẩn bị gì trước: lần chạy đầu tự tạo board đầu vào trong
`kitbench\inputs\` từ `refdesigns\` (các board đó không commit).

## Chạy

Thử nhanh hai bài, mỗi bài 2 seed (vài phút):

```powershell
python -I -B -X utf8 kitbench\bench.py run --kit <pcb-agent-kit> --cases T10,T31 --max-seeds 2 --hours 1
```

Chạy dài, tách khỏi cửa sổ đang mở, tự chạy lại nếu chết:

```powershell
powershell -ExecutionPolicy Bypass -File kitbench\start_bench.ps1 -Kit <pcb-agent-kit> -Hours 10 -Workers 4
```

- Kết quả nằm trong `kitbench\run\` (đổi bằng `--run-dir`): `results.jsonl`, `REPORT.md` (viết lại mỗi 10 phút),
  `progress.log`, `status.json` (cập nhật mỗi 15 giây).
- Dừng sớm: tạo tệp rỗng `kitbench\run\STOP`. Việc đang dở được làm xong, báo cáo cuối được viết.
- Chạy lại cùng lệnh với cùng `--run-dir` thì làm tiếp từ `results.jsonl`, không làm lại việc đã xong.
- Khi 6 seed đầu của một bài đều hỏng, bài `<Txx>r` được tự thêm: cùng board, bỏ gợi ý «sát cạnh» của dataset cho
  nút bấm và còi.

Viết lại báo cáo của một lần chạy, và giữ kết quả vào repo:

```powershell
python -I -B -X utf8 kitbench\bench_report.py kitbench\run
python -I -B -X utf8 kitbench\keep_results.py kitbench\run kitbench\results\<tên>
```

## Dùng kết quả

**Placement tốt nhất của từng bài** nằm trong `results\2026-12-08\best\<bài>_seed<n>.kicad_pcb` (kèm `.kicad_pro`,
`.kicad_dru` của board), 45 bài có placement hợp lệ. Đó là board đã đặt, chưa đi dây: điểm xuất phát để đi dây tay.
Seed nào, bao nhiêu via: `results\2026-12-08\summary.json`, `rows[].best`.

**Chấm một board đã đặt bất kỳ** (kể cả bài làm trong `runs\`) bằng cùng thước:

```powershell
"C:\Program Files\KiCad\10.0\bin\python.exe" -I -X utf8 <pcb-agent-kit>\pipeline\trial_route.py <đã_đặt.kicad_pcb> <đi_dây_thử.kicad_pcb> --report <kết_quả.json>
```

`<tên>.kicad_pro` và `<tên>.kicad_dru` phải nằm cạnh board đã đặt, cùng tên. Board đi dây thử chỉ để đo:
không luật vào pad, không thứ tự dòng nguồn, không cặp vi sai, không via chắn; nó không phải bài làm nộp được.

**`results.jsonl`**, mỗi dòng một việc đã xong:

| Trường | Ý nghĩa |
|---|---|
| `kind`, `case`, `seed`, `ok` | `reference` (placement tay), `setup`, `seed` (một placement của kit); bài; số seed; công cụ có chạy xong không |
| `kit` | kết quả của bộ đặt: `score` (điểm tự chấm, nhỏ là tốt), `crossings`, `unplaced`, `overlaps`, `offBoard`, `tight`, `split`, `ragged` |
| `judge` | kết quả đi dây thử: `open` (nối chưa đi được), `openNets`, `vias`, `backMm` (mm dây ở B.Cu), `trackMm`, `treeMm` (cây ngắn nhất), `errors` và `unconnected` (DRC KiCad), `tries` (từng lượt: thứ tự net, số net được ưu tiên, nối hở, via, mm ở B.Cu) |
| `refkit` | `placement` (điểm bố trí 0–100), `placementLost` (điểm bị trừ theo từng phép kiểm), `hard`, `gates` |
| `seconds` | thời gian từng bước |

Một placement **hợp lệ** khi `kit.unplaced`, `kit.overlaps`, `kit.offBoard`, `judge.open`, `judge.errors`,
`judge.unconnected` đều bằng 0.

## Tệp

| Tệp | Là gì |
|---|---|
| `bench.py` | điều phối: `run`, và `watch` (có giám sát) |
| `start_bench.ps1` | khởi động `watch` thành tiến trình tách rời |
| `bench_report.py` | viết `REPORT.md` và `summary.json` từ `results.jsonl`; `--check` kiểm hai tệp đó còn khớp số liệu |
| `keep_results.py` | giữ kết quả và placement tốt nhất của một lần chạy vào `results\<tên>\` |
| `prepare_inputs.py` | tạo `inputs\<bài>\` từ `refdesigns\` và `dataset\` (`bench.py` tự gọi) |
| `inputs\<bài>\logic.json` | logic đưa cho kit, sinh máy từ `dataset\topologies.json`: mỗi linh kiện không có `target` là một khối, linh kiện có `target` đi theo khối của chân đích; module có anten đứng ở cạnh và độ nhô như trong thiết kế tham chiếu |
| `inputs\<bài>\facts.json` | số đo của bản tham chiếu đã đi dây tay (via, mm dây), kích thước board |
| `inputs\T50h_logic.json` | logic viết tay cho T50 (bài `T50h`), để so với logic sinh máy |
| `results\2026-12-08\` | kết quả lần đo trên |
| `RETEST_real_boards_2026-12-09.md` | kit trên hai board thật đã đi dây sẵn (singleRgbCtrl, SyringePump): lỗi tìm ra, đã sửa gì, số liệu chạy lại, giới hạn còn lại |

Lần đo 2026-12-08 dùng bộ đặt của pcb-agent-kit commit `162e865`; trọng tài lúc đó là một tệp riêng, nay nằm trong kit từ
commit `45cfec6` (đã chạy lại 7 board bằng bản trong kit: cùng số via, cùng từng lượt thử).

Đừng dùng commit `45cfec6` cho board đã đi dây sẵn: nó dừng với lỗi `'Job' object has no attribute 'hole_room'` trên mọi
board còn via của lần đi dây cũ, và coi dây cũ là vật cản (board của bộ đo đã bỏ dây nên không lộ ra; một phép thử trên
hai board thật ngày 09/12 tìm ra). Từ `464e26d` trọng tài gỡ dây cũ trước khi chấm và `report.md` của kit mở đầu bằng
kết luận placement hợp lệ hay chưa; từ `7aba338` bộ đặt giữ trống vùng cấm mà footprint của module có anten mang theo.
Hai commit đó không đổi số liệu của bộ đo này: trọng tài mới cho lại đúng số via, mm dây và từng lượt thử của đêm 08/12
trên 8 board, bộ đặt mới cho lại đúng điểm, số giao cắt và ratsnest ở seed 0–2 của 14 bài (có đủ 9 bài mang module ESP32).

Commit `39fd4b8` (lượt hai trên board gốc của SyringePump, cùng ngày): trọng tài nối chân GND của QFN vào pad lộ thay vì đặt
via chắn lối ra của chân bên cạnh, không tính lỗi DRC nằm trong một footprint, và bộ đặt giữ khối quanh hub đã khóa. Bộ đo
không có bài nào mang linh kiện khóa hay chân GND quay vào pad lộ, và số liệu vẫn y nguyên (trọng tài: 8 board; bộ đặt:
seed 0–2 của 8 bài). Chi tiết và số liệu hai board thật: `RETEST_real_boards_2026-12-09.md`.
