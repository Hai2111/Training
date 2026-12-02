# Layout "bằng tay" cho agent

"Bằng tay" ở đây nghĩa là: **mọi toạ độ linh kiện, mọi điểm gập của track, mọi via đều do người (hoặc agent) viết ra và ghi lý do**.
Không có bước nào tự tìm đường. KiCad chỉ được dùng để đặt đúng những gì đã viết, đổ zone, và kiểm DRC.
Freerouting và mọi autorouter khác bị cấm theo `AGENTS.md`.

Sản phẩm của một bài làm là file `plan.json`. Board `.kicad_pcb` được biên dịch từ nó, nên:

- lịch sử sai–sửa là `git diff` của một file văn bản đọc được, không phải của hàng nghìn dòng S-expression;
- người chấm đọc được **vì sao** từng track đi như vậy;
- cùng một plan luôn cho cùng một board.

## Vòng làm việc

```
1. Đọc topology            dataset/topologies.json  (linh kiện, net, pad đích, cạnh connector)
2. Đọc bằng chứng          evidence/external/README.md + refkit/limits.json  (khe hở, bề rộng, via thật đo từ CAD)
3. Viết placement          plan.json: "board", "placement"
4. Biên dịch + in pad      python.exe -m refkit.plan --topo Txx --plan … --out … --stage place --pads
5. Chấm bố trí             python -m refkit.score --topo Txx --pcb …        -> PLACED, sửa đến khi hết HARD
6. Viết routes + zones     plan.json: "routes", "zones"   (toạ độ lấy từ bảng pad ở bước 4)
7. Biên dịch               python.exe -m refkit.plan --topo Txx --plan … --out …
8. DRC native              python -m refkit.drc board.kicad_pcb             -> drc.json + drc.meta.json
9. Chấm                    python -m refkit.score --topo Txx --pcb … --drc drc.json --out score.json
10. Xem ảnh hai lớp đồng, đọc findings, sửa plan.json, quay lại bước 7
```

`python.exe` ở bước 4 và 7 là Python đi kèm KiCad (`C:\Program Files\KiCad\10.0\bin\python.exe`) vì cần `pcbnew`. Các bước còn lại chạy bằng Python 3 bất kỳ.

## Thứ tự quyết định khi bố trí

Làm theo thứ tự này; mỗi bước chỉ được dùng tự do mà bước trước để lại.

1. **Connector trước**, vì cạnh của chúng đã bị topology cố định (`edge`). Chọn góc quay sao cho thứ tự chân của connector trùng thứ tự chân của IC nó nối tới.
   Ví dụ T09: xoay header 180° để `+5V` ở dưới, `GND` ở trên, trùng với VIN dưới / GND trên của SOT-223: không net nào bắt chéo.
2. **IC chính**: quay sao cho mỗi cột chân nhìn về connector mà nó phục vụ. T38: SP3485 xoay 180° để A/B nhìn ra bus, RO/DI nhìn về MCU.
3. **Vệ tinh có pad đích** (`target`): đặt pad cùng net **thẳng hàng** với pad đích, khe hở trong ngưỡng "good" của loại đó. Tụ nằm *trên* đường nguồn đi vào chân IC, không nằm bên cạnh nó: track đi **xuyên qua pad tụ** rồi mới tới chân, không đi thẳng rồi rẽ một nhánh vào tụ, và không vào chân trước rồi mới ra tụ. `score.json` ghi `cap_stub_mm` cho từng tụ; giá trị khác 0 là tụ đang treo trên nhánh cụt dài bấy nhiêu mm.
4. **Kiểm giao cắt ratsnest** (`P_CROSS`). Giao cắt còn lại phải có lời giải cụ thể mà không cần via: đi dưới thân linh kiện (xem dưới), hoặc đổi góc một connector. Không có lời giải thì quay lại bước 1.
5. **Kích thước board** quyết định sau cùng, từ courtyard thật. Không tin `board.w_mm` của dataset (xem `EVALUATION.md` mục D3).

## Kỹ thuật đi dây đã dùng trong `refdesigns/`

| Kỹ thuật | Khi nào | Ví dụ | Số liệu |
|---|---|---|---|
| Nguồn đi **qua pad tụ** rồi mới vào chân IC | mọi tụ decoupling, tụ LDO | T10: `J1.1 → C1.1 → U1.1` là một đoạn thẳng | đường đồng tụ–chân 1.96 mm |
| Chui **dưới thân linh kiện** thay cho via | hai net bắt chéo tại một IC hai hàng chân | T38: `+3V3` và `DE` dưới SOIC-8; T18: `NRST` dưới TSSOP-20; T10: `EN` dưới SOT-23-5 | khe giữa hai hàng pad: SOIC 3.0 mm, TSSOP-20 4.25 mm, SOT-23-5 0.95 mm |
| Chui **giữa hai pad của 0603** | một net phải băng qua một điện trở/tụ | T01: `VBUS` 0.4 mm dưới R1/R2 | khe 0.85 mm, còn 0.225 mm mỗi bên |
| **Hai chữ U lồng nhau** tại USB-C | nối A6–B6 và A7–B7 mà không via | T24: D+ nối phía bắc hàng pad, D− nối phía nam | lệch cặp 0.83 mm, 0 via |
| Vào pad từ **đầu trong** | thứ tự cặp tín hiệu ngược với thứ tự chân | T24: D+/D− vào chân 5/6 của CH340C từ dưới thân | thay cho một cặp via đổi chỗ |
| **Chân xuyên lỗ làm via** | pad GND dán nằm cạnh chân vỏ/chân header | T01: pad GND của USB-C nối sang chân vỏ | 0 via thêm |
| Via GND **ngay cạnh pad** | mọi pad GND dán không nằm trên đường hồi bằng track | mọi thiết kế | 1.0–1.6 mm từ tâm pad |

Bảng trên là các kỹ thuật của 8 thiết kế đầu tiên. Toàn bộ 19 bài toán đi dây gặp ở 50 thiết kế, kèm cách giải và nơi dùng, ở [`refdesigns/PROBLEMS.md`](../refdesigns/PROBLEMS.md).

Quy tắc hình học:

- Không gập 90°. Dùng `d:` / `s:` hoặc `ne/nw/se/sw` để vát 45°. Bộ chấm đếm góc ≥ 90° (`R_CORNER`).
- Track bắt đầu và kết thúc đúng tâm pad, tâm via, hoặc một điểm nằm trên track cùng net.
- B.Cu để trống cho mặt GND. Chỉ đổi lớp khi đã thử hết các cách cùng lớp ở bảng trên, và ghi cái giá vào `why`.
- Bề rộng: tín hiệu 0.25 mm; nguồn ≥ 0.4 mm, chỉ thắt cổ ≤ 2 mm khi vào pad nhỏ; đường mang dòng tải 0.8 mm.
- Đồng dưới thân một linh kiện là hợp lệ về DRC nhưng **phải ghi vào `unverified`** nếu chưa đối chiếu bản vẽ của linh kiện đó (connector, module có anten).

## Cú pháp `plan.json`

```json
{
 "topology": "T10",
 "board": {"w": 12.5, "h": 7.2, "why": "…"},
 "placement": {"U1": {"at": [8.0, 3.5], "rot": 0, "why": "…"}},
 "zones": [{"net": "GND", "layers": ["F.Cu", "B.Cu"], "solid": true, "why": "…"}],
 "routes": [{"net": "+5V", "layer": "F.Cu", "width": 0.5, "path": ["J1.1", "C1.1", "U1.1"], "why": "…"}],
 "accepted": ["điểm bị trừ nào được chấp nhận và vì sao"],
 "unverified": ["cái gì chưa kiểm"]
}
```

Gốc toạ độ ở góc trên trái của board, mm, Y hướng xuống. `rot` theo KiCad (dương = ngược chiều kim đồng hồ).
Với footprint hai chân nằm ngang ở `rot: 0`, `rot: -90` đưa pad 1 lên trên, `rot: 90` đưa pad 1 xuống dưới.

Token của `path` (đọc từ trái sang phải, token đầu là điểm xuất phát):

| Token | Nghĩa |
|---|---|
| `"J1.A5"` | tâm pad A5 của J1 |
| `"J1.SH#2"` | pad thứ 2 trong các pad cùng mang số SH (bắt buộc ghi `#n` khi trùng số) |
| `"U1.3@0.4,-0.2"` | lệch khỏi tâm pad (dx, dy) |
| `[12.5, 7.0]` | điểm tuyệt đối |
| `"n 1.2"`, `"e"`, `"s"`, `"w"` | đi thẳng 1.2 mm theo hướng đó |
| `"ne 0.5"`, `"nw"`, `"se"`, `"sw"` | chéo 45°, 0.5 mm theo mỗi trục |
| `"x=9.0"`, `"x=R1.1"` | đi ngang tới hoành độ đó |
| `"y=4.2"`, `"y=R1.1"` | đi dọc tới tung độ đó |
| `"d:R1.1"` | tới đích: đoạn chéo 45° trước, rồi đoạn thẳng |
| `"s:R1.1"` | tới đích: đoạn thẳng trước, rồi đoạn chéo 45° |
| `"via"` | đặt via tại đây và đổi lớp |
| `"w=0.5"` | đổi bề rộng từ đây |
| `"layer=B.Cu"` | đổi lớp không qua via (chỉ trên chân xuyên lỗ; hoặc quay lại F.Cu sau một via GND) |

`d:` và `s:` vẫn là quyết định của người viết: chúng chỉ là cách ghi gọn hai đoạn có hình dạng xác định, không tìm đường.

## Khi DRC hoặc bộ chấm báo lỗi

| Báo | Thường do | Sửa trong plan |
|---|---|---|
| `clearance` | track sát pad/track khác net | dời điểm gập đúng bằng phần thiếu; vát sớm hơn; giảm bề rộng trong đoạn cổ |
| `starved_thermal` | pad GND bị kẹp, zone chỉ ra được một nan | `"solid": true` cho zone, và nối pad bằng track tới chân xuyên lỗ gần nhất |
| `unconnected_items` trên GND | zone không len tới pad | thêm một route GND tới via hoặc chân xuyên lỗ; đừng trông vào zone F.Cu |
| `courtyards_overlap` / `G_OVERLAP` | hai courtyard chạm nhau | dời linh kiện đúng bằng độ sâu báo trong thông báo + 0.1 mm |
| `G_UNROUTED` | đầu track không nằm trong pad | kết thúc path bằng tên pad, không bằng toạ độ gõ tay |
| `R_DECOUPLE_PATH` | tụ nằm cạnh chứ không nằm trên đường nguồn | đổi thứ tự path thành `nguồn → pad tụ → chân IC` |
| `G_DRC_STALE` | sửa board sau khi chạy DRC | chạy lại `refkit.drc` |

Mỗi lần thử lưu vào một thư mục `aN/` mới (theo `README.md` mục 4); không ghi đè lần trước.
