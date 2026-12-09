# Trả lời báo cáo thử `pcb-agent-kit` v3 trên board thật — 2026-12-09

Trả lời cho `TEST_pcb_agent_kit_v3_2026-12-09.md` (báo cáo thử đó chưa vào git: nó nằm trong bản làm việc của chủ repo,
`SyringePump/reviews/`, nhánh `syringepump/2026-11-18-review`). Hai board của báo cáo đó được chạy lại, cùng SHA256.
Bản trả lời này nằm trong repo Training: `kitbench/RETEST_real_boards_2026-12-09.md`, nhánh `vector/refkit-2026-12-01`.

## 1. Kết luận

- Lỗi `'Job' object has no attribute 'hole_room'` là thật và là lỗi của bản đã push (`45cfec6`). Đã sửa.
- Hai kết luận nặng nhất của báo cáo (không seed nào đi dây hết; SyringePump chỉ nối 8/221) không đến từ placement:
  dây và via của lần đi dây cũ vẫn nằm trên board và bị coi là vật cản. Gỡ chúng ra thì số liệu đổi hẳn (mục 4).
- Báo cáo ghi "đặt hợp lệ" khi KiCad DRC còn 166 lỗi: đúng, và cả 166 lỗi có một nguyên nhân duy nhất trong bộ đặt
  (vùng cấm anten của module ESP32). Đã sửa cả cách báo cáo lẫn nguyên nhân.
- Đã push lên hai nhánh riêng (mục 6). `main` của hai repo và `D:\PcbAgentKit` không bị đụng tới.

## 2. Chẩn đoán: chỗ báo cáo đúng, chỗ cần chỉnh

| Báo cáo nói | Thực tế đo lại |
|---|---|
| Lỗi do `read_pads()` gặp pad xuyên lỗ hoặc NPTH trước khi có `hole_room` | Cái gọi `add_hole()` sớm là **via của lần đi dây cũ** (đoạn cuối `read_pads()` đọc track và via đang có trên board). Board của bộ đo có pad khoan nhưng đã bỏ dây nên không lộ ra |
| Sau bản vá cục bộ, singleRgbCtrl còn 17–30 nối hở mỗi seed, 261–383 lỗi DRC | Bản vá hết crash nhưng vẫn giữ 185 track và 68 via cũ làm vật cản; chúng chập vào pad đã dời chỗ. Gỡ dây cũ: cả 6 seed nối hết, DRC 0 lỗi |
| SyringePump nối 8/221, 1.278 lỗi | Cùng nguyên nhân (1.006 track, 368 via cũ), cộng `--seconds 10`: mỗi lượt hết giờ sau vài net, phần còn lại bị tính là "hở" |
| Placement SyringePump: 133 `items_not_allowed`, 33 `courtyards_overlap` | Đúng. Cả 166 lỗi là 33 linh kiện bị đặt vào vùng cấm 48 × 21 mm mà footprint ESP32-S3-WROOM-1 (U1) mang theo; kit đã đặt U1 giữa board |

## 3. Đã sửa gì, theo sáu mục của báo cáo

| # | Đề nghị | Đã làm |
|---|---|---|
| 1 | Dựng `hole_room` đúng thứ tự | Bản đồ lỗ được dựng trước khi đọc đồng có sẵn |
| 2 | Unit test có PTH và NPTH | Thêm board thử có header khoan, lỗ không mạ, track và via cũ, via bắt vít không net; bản `45cfec6` hỏng trên board này. 42 test (14 cần Python của KiCad) |
| 3 | DRC có lỗi placement thì ghi `INVALID` | Dòng đầu `report.md` là kết luận: "placement hợp lệ về hình học" hoặc "placement CHƯA HỢP LỆ" kèm lý do. Câu "Tool đã đặt hợp lệ" không còn vô điều kiện |
| 4 | Nhóm lỗi DRC trong JSON, loại seed lỗi trước trial-route | `verdict.json` (`placement_stands`, `problems`, `drc_errors_by_position`, `in_rule_areas`); `trial_routing.json` có `placement_stands` và `position_errors` từng seed. Với `--judge`, seed nào placement chưa hợp lệ thì không được đi dây thử và đứng cuối |
| 5 | Timeout từng lượt, tách "không có đường" khỏi "hết giờ" | Mặc định không cắt giữa lượt (`--seconds 0`); `--budget` (900 s) chỉ ngừng mở lượt mới. Kết quả có `outOfTime` (nối chưa kịp thử), `ordersTried`, `stoppedBy`; `tries` có thời gian từng lượt |
| 6 | Không coi trial-route là autorouter | Giữ nguyên: README và `report.md` ghi `trial_routed.kicad_pcb` chỉ để xem và đo |

Ngoài sáu mục:

- Trọng tài chấm **placement**, nên mọi track và via có net bị gỡ khỏi bản nó làm việc (`oldRouting` ghi số lượng); via không
  net (lỗ bắt vít) được giữ.
- `kicadErrorsCounted`: lỗi DRC không tính các loại không nói gì về placement (nan nhiệt của zone bị dây cắt bớt, silkscreen,
  footprint lệch thư viện). `kicadErrors` và `kicadByKind` vẫn đủ.
- Bộ đặt đọc vùng cấm mà footprint mang theo (rule area cấm footprint hoặc pad): không đặt linh kiện nào vào đó, và khi
  không có file logic thì đặt module ở mép board, vùng cấm quay ra ngoài. Cho đầu anten nhô khỏi mép vẫn là quyết định
  của người thiết kế (`"fixed": "antenna"`, `"side"`, `"overhang_mm"` trong file logic).

## 4. Số liệu chạy lại (kit `7aba338`, KiCad 10.0)

### singleRgbCtrl, `--seeds 6 --judge` (259 s)

Dây cũ đã gỡ: 185 track, 68 via. Placement hợp lệ, DRC placement 0 lỗi.

| Seed | Điểm của kit | Nối hở | Via | B.Cu (mm) | Tổng track (mm) | Lỗi DRC | Unconnected |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 270 | 0 | 2 | 1,2 | 243,4 | 0 | 0 |
| 5 | 279 | 0 | 6 | 7,5 | 245,2 | 0 | 0 |
| 3 | 260 | 0 | 6 | 10,9 | 238,2 | 0 | 0 |
| 0 | 323 | 0 | 9 | 20,1 | 268,8 | 0 | 0 |
| 4 | 349 | 0 | 13 | 13,7 | 303,8 | 0 | 0 |
| 1 | 392 | 0 | 14 | 18,6 | 323,0 | 0 | 0 |

Điểm của kit trùng bảng trong báo cáo thử. Trọng tài chọn seed 2 (2 via); điểm của kit sẽ chọn seed 3 (6 via).
Placement tay của chính board này, cùng trọng tài: 39/39 nối, 12 via, 20,4 mm ở B.Cu, 266,6 mm, DRC 0 lỗi.

### SyringePump

| | Placement tay (board gốc) | Kit, bản lỗi | Kit `7aba338`, 1 seed, 5.000 bước, không file logic |
|---|---:|---:|---:|
| Linh kiện đặt được | 128/128 | 128/128 | 128/128 |
| Lỗi KiCad DRC do vị trí | 0 | 166 | 0 |
| U1 (module ESP32) | mép dưới, anten nhô 6 mm | giữa board | mép trái, thân trong board |
| Đi dây thử: nối được | 206/221 | (không đi được: placement lỗi) | 195/221 |
| Nối hở | 15 | | 26 |
| Via | 77 | | 117 |
| Tổng track (mm) | 1.624,8 | | 2.067,1 |
| Lỗi DRC được tính / unconnected | 0 / 32 | | 0 / 58 |
| Lượt thử trong 600 s | 3 (2 thứ tự net) | | 2 (1 thứ tự net) |

Dây cũ đã gỡ: 1.006 track, 368 via. Không nối nào bị bỏ vì hết giờ (`outOfTime` = 0).

## 5. Giới hạn còn lại

- **Board lớn.** Mỗi lượt thử trên SyringePump mất 3,5–6 phút, nên trong ngân sách thời gian chỉ thử được 1–2 thứ tự net
  thay vì 6. Số via vì vậy kém tin cậy hơn trên board nhỏ.
- **Chân nhỏ.** Với cả hai placement, phần lớn nối hở nằm ở chân của hai driver U4, U5 (TMC2209, VQFN-28 bước chân
  0,5 mm): placement tay 14/15, kit 21/26. Đó là giới hạn của bộ đi dây thử (lưới 0,1 mm, không có bước thoát chân
  riêng), không chỉ của placement. Trên board như vậy nó vẫn so được hai placement bằng cùng một thước, nhưng không
  cho biết board có đi dây hết được hay không.
- **Placement của kit trên SyringePump vẫn kém placement tay** theo cả ba số (nối hở, via, mm dây), và mới chạy 1 seed với
  5.000 bước, không có file logic. Hợp lệ về hình học không có nghĩa là tốt.
- Module có anten: mặc định thân nằm trọn trong board, nên hai dải vùng cấm hai bên đầu anten còn trên board và bị bỏ trống.
- Sáu board của bộ đo mà kit chưa lần nào đặt đủ linh kiện (T02, T06, T13, T22, T34, T45) không đổi.
- Trọng tài chỉ đọc board hai lớp.

## 6. Trạng thái git

| Repo | Nhánh | Trước | Sau | Nội dung |
|---|---|---|---|---|
| `Hai2111/pcb-agent-kit` | `vector/kit-v3-judge` | `45cfec6` | `7aba338` | `464e26d` trọng tài, kết luận, thời gian; `7aba338` vùng cấm của footprint |
| `Hai2111/Training` | `vector/refkit-2026-12-01` | `e7f1de6` | `9e9c1df` | `kitbench/README.md` ghi commit kit phải dùng; một dòng nhật ký (bản trả lời này vào repo ở commit kế sau đó) |

Số liệu của bộ đo đêm 08/12 không đổi với kit mới: trọng tài `7aba338` cho lại đúng số via, mm dây và từng lượt thử trên 8
board; bộ đặt cho lại đúng điểm, số giao cắt và ratsnest ở seed 0–2 của 14 bài (có đủ 9 bài mang module ESP32).

## 7. Chạy lại

```powershell
git clone --branch vector/kit-v3-judge https://github.com/Hai2111/pcb-agent-kit.git <kit>
& 'C:\Program Files\KiCad\10.0\bin\python.exe' -I -B -X utf8 <kit>\tests\test_kit.py          # 42 test

python -I -B -X utf8 <kit>\pipeline\run_pipeline.py singleRgbCtrl\singleRgbCtrl.kicad_pcb <output>\singleRgbCtrl --seeds 6 --judge

# chấm một board đã đặt bất kỳ, kể cả placement tay (đặt <tên>.kicad_pro cạnh board để luật của board được dùng)
& 'C:\Program Files\KiCad\10.0\bin\python.exe' -I -X utf8 <kit>\pipeline\trial_route.py `
  <placed.kicad_pcb> <routed.kicad_pcb> --report <report.json> --budget 600
```

Đọc `report.md` (dòng đầu là kết luận), `verdict.json`, `trial_routing.json`.

**Trạng thái:** `FIXED_RETESTED` trên hai board của báo cáo thử; việc trộn hai nhánh vào `main` chờ chủ repo quyết định.
