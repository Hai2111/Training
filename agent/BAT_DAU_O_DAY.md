# Bắt đầu ở đây — gói cho agent tự layout PCB 2 lớp (KiCad 10)

> **English summary.** Entry point for an autonomous agent laying out 2-layer boards in KiCad 10 under the owner's rulebook
> (H01–H39). Read this file, then `agent/QUY_TRINH_AGENT.md` (step-by-step runbook with pass criteria and mandatory stop
> points), then the rulebook `refdesigns_rulebook/SO_LUAT_LAYOUT_2026-12-16.md`. Tools: `refkit.pick` chooses reference
> designs for each block of any board; `agent/tools/place_from_json.py` places footprints from JSON; `agent/tools/pads.py`
> prints pad coordinates; pcbops (`pcbops_kit/`) draws signal traces from centrelines, current-sized power pours with
> clearance = width, differential pairs, length matching, GND planes and via stitching, and measures SMPS hot loops;
> `refkit.geometry/gaps/ground/diffpair` and KiCad DRC check the result. Known gaps are listed below: respect the stop points.

## Đọc theo thứ tự

1. File này: làm được gì, chưa làm được gì, tài liệu nào thắng khi mâu thuẫn.
2. `agent/QUY_TRINH_AGENT.md`: từng bước, lệnh, tiêu chí đạt, điểm dừng hỏi người.
3. Sổ luật `refdesigns_rulebook/SO_LUAT_LAYOUT_2026-12-16.md` (H01–H39). Mục 6 là bảng tham số board, mục 7 là câu còn chờ chủ repo.
4. Mẫu tham số `agent/board_params.template.json` và ví dụ đã điền `agent/board_params.vi_du_T53.json`.
5. Thiết kế tham chiếu: `refdesigns_rulebook/README.md` (50 bài đạt sổ luật). Với mỗi khối của board, đọc `NOTES.md` và `plan.json`
   của bài mà `python -m refkit.pick board.kicad_pcb` chỉ ra.
6. Khi cần chi tiết: `pcbops_kit/AGENT_GUIDE.md` (mọi khoá của spec), `refkit/HAND_LAYOUT.md` (kỹ thuật đi dây, soát hình học —
   đọc cùng mục "Mâu thuẫn đã biết").
7. Ví dụ chạy được: `agent/examples/T41_route_signals/` (đặt linh kiện từ JSON, đi dây tín hiệu từ đường tâm, kết quả DRC 0/0).

## Làm được gì (đã chạy thử)

| Việc | Cách | Bằng chứng |
|---|---|---|
| Chọn thiết kế tham chiếu cho từng khối của board bất kỳ | `python -m refkit.pick board.kicad_pcb` | tự nhận đúng 59/59 bài của dataset |
| Đặt linh kiện từ một file JSON trên board bất kỳ | `agent/tools/place_from_json.py` | thử trên T41: vị trí, góc, lật mặt đọc lại đúng |
| In toạ độ pad để viết đường tâm | `agent/tools/pads.py` | — |
| Đi dây tín hiệu từ đường tâm trên board bất kỳ | pcbops `power.routes` với `"amps": 0` | T41: xoá hai net I2C rồi đi lại → DRC 0 lỗi 0 chưa nối, `refkit.geometry`, `refkit.gaps`, `refkit.ground --house` đạt |
| Pour nguồn theo dòng, khe = w, kiểm via đổi lớp | pcbops `power` | corpus 50 bài: 25/25 board có dòng lớn DRC 0/0 |
| Cặp vi sai từ một đường tâm, bù chiều dài | pcbops `pairs`, `match` | corpus: 8/11 cặp đạt; 3 cặp đi xuyên IC ESD cần khai `between`, board không hỏng |
| Plane GND, đổ via | pcbops `planes`, `stitch` | 50/50 DRC 0/0 |
| Đo bộ nguồn xung (vòng nóng, nút SW, FB Kelvin, tụ boot) | pcbops `smps` | 5/5 bộ nguồn của bộ 50 bài |
| Soát | DRC của KiCad, `refkit.geometry`, `refkit.gaps`, `refkit.ground --house`, `refkit.diffpair`, pcbops `check` | 32/32 phản ví dụ được bắt hoặc từ chối đúng |
| Dựng lại hay làm biến thể của bài T01–T59 | `plan.json` → `refkit.plan` → `refkit.rulebook` | 50/50 bài đạt sổ luật |

## Mâu thuẫn đã biết — sổ luật 16/12 thắng

1. `refdesigns/` là bộ theo quy ước cũ: track nguồn rộng 0,4–0,8 mm. Sổ luật dùng trace mồi một bề rộng + pour theo dòng (H14–H16).
   Học hình học đặt và đi dây ở `refdesigns_rulebook/`; không lấy bề rộng nguồn ở `refdesigns/`.
2. `refkit/HAND_LAYOUT.md` mục "Khe đồng đổ quanh track: bằng bề rộng track" và `refkit.ground --house` bắt đồng đổ GND cách mỗi track
   ít nhất bề rộng của track đó. Sổ luật H17 miễn zone GND: GND ôm sát pour và trace nguồn với clearance gốc, chỉ trace, via, pad
   khác net mới giữ khe w. Làm theo cách của sổ luật (mọi track là trace mồi, dòng lớn đi bằng pour) thì hai luật trùng nhau; nếu
   buộc phải dùng track rộng thay pour thì theo H17 và ghi vào báo cáo.
3. `refkit/score.py` và `tools/score.py` chấm theo quy ước cũ (thưởng track nguồn rộng): không dùng điểm này cho board làm theo sổ luật.
   Dùng các phép kiểm ở bước 9 của quy trình.
4. `refkit.flow` (thứ tự nguồn → tụ → tải) cần `--topo`, chỉ chạy cho bài trong dataset. Board thật: soát bằng ảnh từng net nguồn
   (`python -m refkit.geometry board.kicad_pcb --net +5V --png p5v.png`).
5. pcbops `power` chưa có "ô công suất" của H31 (`refkit.rulebook` có). Trên bộ nguồn xung, pcbops có thể báo pour thắt vì các net
   của vòng nóng đứng sát nhau — đó là chủ đích của H31: ghi vào báo cáo, không giãn vòng nóng để hết cảnh báo.

## Mặc định cho câu còn chờ chủ repo (dùng, ghi là giả định)

| Câu (mục 7 sổ luật) | Mặc định tạm = cách tool đang làm |
|---|---|
| H17: giới hạn trên của w; via GND giữ khe w hay khe gốc | không giới hạn; via GND giữ khe w như trace (pcbops `relocate_gnd_vias` dời via ra khỏi khe) |
| H22: khoảng cách via tới mép pad | 0,30 mm |
| H24: pad GND đặc hay thermal | đặc (solid) |
| H31: ô công suất của bộ nguồn xung | áp dụng: VIN, SW, BST, GND, VOUT của một bộ nguồn miễn khe w với nhau |
| H36: VSS/VM của IC bảo vệ pin | lấy kiểu Kelvin như T59 |
| H37: đồng đổ dưới cảm biến ẩm | cấm ở cả hai lớp |

## Hạn chế đã biết (đọc trước khi hứa với người dùng)

1. Chưa có phép kiểm chất lượng bố trí ngoài DRC courtyard và `refkit.gaps --lanes`, nên bước 5 của quy trình là điểm dừng bắt buộc
   cho người duyệt.
2. Không có bộ tìm đường: agent tự chọn đường tâm cho từng net, tool chỉ vẽ đúng như viết và kiểm.
3. Pour bị thắt được đo theo diện tích (≥ 97 % đồng thiết kế), chưa đo bề rộng nhỏ nhất dọc đường dòng. Một chỗ bị khoét ngắn trên pour
   dài (khoảng trên 30 mm) có thể lọt: soát bằng ảnh từng net nguồn ở mọi chỗ có vật cản gần pour.
4. Chỉ 2 lớp đồng: plane, via, pour chỉ xét F.Cu/B.Cu. Board 4 lớp chưa thử.
5. Bề rộng pour (IPC-2221), dòng qua via, trở kháng (IPC-2141A) là ước tính; không mô phỏng nhiệt, sụt áp hay trường.
6. Mới thử trên board nhỏ (≤ 36 × 48 mm, ≤ khoảng 40 linh kiện). Chưa agent mới nào layout trọn một board thật chỉ với gói này:
   kết quả đầu tiên trên board thật cần người soát kỹ.

## Môi trường

- KiCad 10.0.x. Windows: `C:\Program Files\KiCad\10.0\bin\python.exe` (có `pcbnew`), `kicad-cli.exe` cùng thư mục.
- Python 3.12 cho phần không cần KiCad: `refkit.pick`, `refkit.geometry`, `refkit.gaps`, `refkit.ground`, `refkit.diffpair`, dataset.
- Python của KiCad hỏng nếu môi trường mang `PYTHONHOME`/`PYTHONPATH` của Python khác: xoá hai biến này trước khi gọi
  (`pcbops_kit\run.cmd` tự làm).
- Gọi `pcbops_kit\run.cmd` bằng đường dẫn tương đối, đứng ở gốc repo (PowerShell hoặc cmd); đã chạy được trong thư mục có dấu cách và chữ có dấu. Nếu gọi qua `cmd /c` với đường dẫn tuyệt đối có dấu cách, bọc cả lệnh thêm một cặp ngoặc kép: `cmd /c ""C:\…\pcbops_kit\run.cmd" run "C:\…\spec.json""`.
- Kiểm môi trường trước khi làm (khoảng 1 phút), chạy từ gốc repo:
  `python tools/build_dataset.py --check`, `python -m refkit.pick --selftest`, `pcbops_kit\tests\run_selftest.cmd --pure --examples`.

## Quy tắc an toàn

- Chỉ làm trên bản sao. Không sửa file người dùng đang mở trong KiCad. Mọi lệnh ghi ra file mới (`out` khác `pcb`).
- Không hạ clearance của cả board để qua DRC (H27, H39); không tự sửa luật trong sổ.
- Mọi quyết định không có trong sổ luật hay tham số board: ghi vào báo cáo, kèm lý do và nguồn.

## Bản đồ thư mục

| Thư mục | Dùng để |
|---|---|
| `agent/` | file này, quy trình, mẫu tham số, script đặt linh kiện và in toạ độ pad, ví dụ chạy được |
| `refdesigns_rulebook/` | 50 bài đạt sổ luật (board, `plan.json`, `NOTES.md`), sổ luật 16/12, nhật ký; `_retired/` là 9 bài đã rút |
| `refkit/` | tool: plan, rulebook, pick, geometry, gaps, ground, diffpair, room, stitch, smps, ops |
| `pcbops_kit/` | kit tool cho board bất kỳ (spec JSON), tự kiểm, phản ví dụ, bài đánh giá |
| `dataset/` | đề bài 59 topology (50 đang dùng) |
| `evidence/external/` | số đo từ 12 thiết kế bên ngoài (khe, bề rộng, via thật) |
| `refdesigns/` | bộ theo quy ước cũ; chỉ là nguồn `plan.json` cho refkit, không học bề rộng nguồn ở đây |
| `projects/`, `reviews/`, `kitbench/`, `ext/`, `tools/` | lịch sử, đánh giá, benchmark; không cần cho việc layout (trừ `tools/build_dataset.py`) |
