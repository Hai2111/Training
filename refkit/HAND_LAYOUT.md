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
9. Đo cặp vi sai           python -m refkit.diffpair board.kicad_pcb --kicad --json pairs.json   (chỉ khi topology có net lớp diff)
10. Chấm                   python -m refkit.score --topo Txx --pcb … --drc drc.json --out score.json
11. Tô sáng từng net       python -m refkit.geometry board.kicad_pcb --sheet nets.png   -> "blocking" phải bằng 0; nhìn từng ô của nets.png
12. Đọc findings, sửa plan.json, quay lại bước 7
```

Bước 11 không thay được bằng bước 8 và 10. DRC sạch và điểm cao vẫn để lọt một đoạn xiên 1.6°, một mẩu track 0.05 mm, một track vẽ đè lên chính nó,
một track đâm chéo vào góc pad: 50 thiết kế tham chiếu ở nhánh này từng PASS 50/50 mà vẫn có 131 lỗi kiểu đầu, và sau khi sửa hết số đó vẫn còn
356 chỗ track vào pad chéo, lệch trục hoặc sượt pad (xem "Soát hình học" bên dưới).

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
| Nguồn đi **qua pad tụ** rồi mới vào chân IC | mọi tụ decoupling, tụ LDO | T10: `J1.1 → C1.1 → U1.1` là một đoạn thẳng | đường đồng tụ–chân 2.16 mm |
| Chui **dưới thân linh kiện** thay cho via | hai net bắt chéo tại một IC hai hàng chân | T38: `+3V3` và `DE` dưới SOIC-8; T18: `NRST` dưới TSSOP-20; T10: `EN` dưới SOT-23-5 | khe giữa hai hàng pad: SOIC 3.0 mm, TSSOP-20 4.25 mm, SOT-23-5 0.95 mm |
| Chui **giữa hai pad của 0603** | một net phải băng qua một điện trở/tụ | T01: `VBUS` 0.4 mm dưới R1/R2 | khe 0.85 mm, còn 0.225 mm mỗi bên |
| **Hai chữ U lồng nhau** tại USB-C | nối A6–B6 và A7–B7 mà không via | T24: D+ nối phía bắc hàng pad, D− nối phía nam; net đi tiếp tách khỏi chữ U tại một điểm gập, không vẽ đè lên nhánh của chữ U | lệch cặp 0.60 mm, 0 via |
| **Cặp vi sai viết bằng một đường tâm** | hai net lớp `diff` có chỗ để đi cạnh nhau | T24: D+/D− rời hai pad kề nhau B6/A7 và đi cặp 10.3 mm xuống dưới thân CH340C; T25: sau IC ESD hai đường chụm lại rồi mới đi cặp | hai track 0.25 mm, khe 0.25 mm; T24 đi cặp 65.9 % chiều dài (trước là 5.7 %) |
| Vào pad từ **đầu trong** | thứ tự cặp tín hiệu ngược với thứ tự chân | T24: D+/D− vào chân 5/6 của CH340C từ dưới thân | thay cho một cặp via đổi chỗ |
| **Chân xuyên lỗ làm via** | pad GND dán nằm cạnh chân vỏ/chân header | T01: pad GND của USB-C nối sang chân vỏ | 0 via thêm |
| Via GND **ngay cạnh pad** | mọi pad GND dán không nằm trên đường hồi bằng track | mọi thiết kế | 1.0–1.6 mm từ tâm pad |

Bảng trên là các kỹ thuật của 8 thiết kế đầu tiên. Toàn bộ 19 bài toán đi dây gặp ở 50 thiết kế, kèm cách giải và nơi dùng, ở [`refdesigns/PROBLEMS.md`](../refdesigns/PROBLEMS.md).

Quy tắc hình học:

- Không gập 90°. Dùng `d:` / `s:` hoặc `ne/nw/se/sw` để vát 45°. Bộ chấm đếm góc ≥ 90° (`R_CORNER`).
- **Vào pad cho thẳng.** Track cắt mép một pad chữ nhật phải **vuông góc với mép và nằm trên trục pad**; chỗ gập đầu tiên cách mép pad ít nhất nửa bề rộng track,
  để đồng của đoạn chéo không lấn vào pad. Hai pad lệch nhau thì độ lệch dồn vào **một** đoạn chéo 45° nằm giữa khe hai mép pad: token `z:` tính đúng chỗ đó
  và báo lỗi khi khe không đủ. Khe không đủ thì **dời linh kiện** cho hai tâm pad thẳng hàng hoặc cho khe rộng ra; không kéo đoạn chéo vào góc pad.
  Pad tròn nhận track hướng tâm theo bội số 45° bất kỳ. Pad ô-van (chân vỏ USB-C, chân JST) chỉ được cắt bằng đoạn song song với một trục của pad.
  Mép pad dài từ 1.4 mm (tab SOT-223, pad diode SMA) được vào vuông góc lệch trục khi cả bề rộng track còn cách hai đầu mép 0.1 mm; 50 thiết kế ở đây không dùng tới ngoại lệ này.
- **Cặp vi sai đi như một cặp.** Hai net lớp `diff` viết bằng **một** route `"pair"`: một đường tâm, công cụ sinh hai track song song, khe không đổi, gập cùng lúc.
  Không viết thành hai route rời rồi trông cho chúng song song. Cặp tách ra ở đâu thì ở đó phải có lý do nhìn thấy được trên board: hai pad của connector,
  hai kênh của IC ESD, hai chân của IC đích. Đo lại bằng `python -m refkit.diffpair`; phần không ghép được ghi vào `accepted`. Xem mục "Cặp vi sai" bên dưới.
- Mọi đoạn nằm đúng phương ngang, dọc hoặc chéo 45°. Hai pad cần nối mà lệch nhau 0.05 mm thì **dời linh kiện**, không kéo một đoạn xiên:
  pad của R 0603 cách tâm 0.825 mm, của C 0603 0.775 mm, của 0805 0.95 mm, nên một R và một C đặt cùng tung độ thì pad của chúng lệch nhau 0.05 mm. Bộ chấm trừ điểm đoạn lệch quá 0.5° (`R_OFF_ANGLE`).
- Track bắt đầu và kết thúc đúng tâm pad, tâm via, hoặc một điểm nằm trên trục track cùng net. Track đi qua một pad thì đi qua tâm pad đó.
- Không để lại mẩu track ngắn hơn 0.12 mm: chọn điểm gập sao cho đoạn chéo kết thúc đúng tâm pad (ví dụ `x=6.6` thay cho `x=6.65` trước `d:C2.1`).
- Không vẽ đè lên đoạn đã có. Muốn tách nhánh thì bắt đầu route mới tại một điểm gập hoặc một điểm trên trục của route cũ.
- Chỗ lệch giữa hai bước chân (1.27 mm của IC, 2.0 hay 2.54 mm của connector) dồn vào **một** đoạn chéo, không chia thành nhiều bậc nhỏ; đoạn chéo đó nằm giữa hai pad, không nằm vắt qua mép pad.
- Via không đè lên pad dán, và đồng của via cách mép pad cùng net ít nhất 0.1 mm để còn chỗ cho dải solder mask (ở 50 thiết kế này: 0.15 mm trở lên). Track đi dọc trục một pad thì không rộng hơn pad: rời pad bằng bề ngang pad rồi mới mở rộng.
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
| `"d:R1.1"` | tới đích: đoạn chéo 45° trước, rồi đoạn thẳng (đừng dùng khi đang đứng trong một pad chữ nhật: đoạn chéo sẽ cắt mép pad đó) |
| `"s:R1.1"` | tới đích: đoạn thẳng trước, rồi đoạn chéo 45° (đừng dùng khi đích là pad chữ nhật: đoạn chéo sẽ đâm vào pad) |
| `"z:R1.1"` | vào pad cho thẳng: đoạn thẳng, **một** đoạn chéo 45° nuốt hết độ lệch, rồi đoạn thẳng vào tâm pad theo trục pad. Đoạn chéo được đặt chính giữa khe giữa mép pad vừa rời và mép pad đích; khe hẹp hơn độ lệch cộng bề rộng track thì báo lỗi |
| `"via"` | đặt via tại đây và đổi lớp |
| `"w=0.5"` | đổi bề rộng từ đây |
| `"layer=B.Cu"` | đổi lớp không qua via (chỉ trên chân xuyên lỗ; hoặc quay lại F.Cu sau một via GND) |

`d:`, `s:` và `z:` vẫn là quyết định của người viết: chúng chỉ là cách ghi gọn hai hoặc ba đoạn có hình dạng xác định, không tìm đường. `z:` cần kích thước pad nên chỉ dùng được khi biên dịch bằng `refkit.plan`.

Một cặp vi sai là **một** mục trong `routes`, viết bằng đường tâm của cặp:

```json
{"pair": ["USB_DP", "USB_DN"], "from": ["J1.B6", "J1.A7"], "path": ["y=18.035"],
 "tails": [["sw 0.3", "U1.5"], ["y=19.305", "sw 0.3", "U1.6"]], "width": 0.25, "gap": 0.25, "why": "…"}
```

| Trường | Nghĩa |
|---|---|
| `pair` | hai net, theo thứ tự của `from` và `tails` |
| `from` | điểm đầu của từng net (pad hoặc toạ độ). Hai điểm phải cách nhau đúng `width + gap` và nằm vuông góc với hướng đi đầu tiên; sai thì báo lỗi |
| `path` | token của **đường tâm**, bắt đầu từ trung điểm của hai điểm đầu. Dùng mọi token ở bảng trên trừ `via`, `w=`, `layer=`; mỗi chỗ gập không quá 90° |
| `tails` | phần mỗi net tự đi tiếp từ cuối đoạn đi cặp tới pad của nó (toả ra hai chân IC). Token như một route thường |
| `width`, `gap` | bề rộng mỗi track và khe đồng–đồng giữa hai track, mặc định 0.25 và 0.25 mm |

`refkit/route_lang.py` (`expand_pair`) dựng hai track cách đường tâm mỗi bên `(width + gap) / 2`. Tại chỗ gập, track phía ngoài dài hơn track phía trong
`2 × (width + gap) × tan(góc gập / 2)`: 0.41 mm cho một chỗ gập 45° ở bước 0.5 mm. Công cụ cặp vi sai nào cũng vậy; muốn bù thì gập ngược lại ở chỗ khác
hoặc bù ở chữ U của connector (T28). Toạ độ được làm tròn tới 0.1 µm nhưng mỗi đoạn giữ đúng phương ngang, dọc hoặc chéo 45°, vì DRC của KiCad chỉ tính
hai đoạn là ghép cặp khi chúng song song tuyệt đối.

## Cặp vi sai

KiCad có công cụ đi cặp vi sai: **Route → Route Differential Pair** (phím 6), kèm các công cụ chỉnh chiều dài và độ lệch của cặp. Chúng chỉ chạy tương tác:
người vẽ bấm chuột trên canvas, bộ định tuyến đẩy–lách chạy theo con trỏ. Trên KiCad 10.0.4 đã thử ba đường gọi không cần giao diện và không đường nào tới được nó:
`kicad-cli pcb` chỉ có `drc`, `export`, `import`, `render`, `upgrade`; `pcbnew` Python không lộ bộ định tuyến (chỉ có kiểu dữ liệu `DIFF_PAIR_DIMENSION`);
IPC API đọc và ghi item, còn `RunAction` của nó chỉ bật một công cụ trong cửa sổ đang mở (KiCad ghi rõ đó không phải API), bật xong vẫn phải có người đưa chuột.
`plan.json` được biên dịch không giao diện, nên **không gọi được công cụ đó**.
Thay vào đó có ba việc, và cả ba đều kiểm được:

1. **Viết cặp bằng một đường tâm** (route `"pair"`, xem "Cú pháp `plan.json`"). Hình học cùng kiểu với thứ công cụ của KiCad vẽ ra: hai track cùng bề rộng, khe không đổi, gập cùng lúc,
   toả ra ở hai đầu. Khác ở chỗ mọi toạ độ vẫn do người viết quyết định và ghi lý do. Nó chưa được so với đầu ra thật của công cụ đó, vì không chạy được công cụ.
2. **Net class `DiffPair`** trong `board.kicad_pro` (DP Width 0.25 mm, DP Gap 0.25 mm) cho các cặp KiCad nhận ra theo tên net. Ai mở board trong KiCad và bấm phím 6 lên D+
   sẽ được đúng bề rộng và khe đó, không phải mặc định của KiCad.
3. **Đo lại bằng phép đo của chính KiCad.** `refkit/diffpair.py` chép lại phép kiểm cặp vi sai trong DRC của KiCad 10.0.4 (`drc_test_provider_diff_pair_coupling.cpp`) bằng Python thuần,
   và với `--kicad` thì chạy luôn `kicad-cli pcb drc` với luật dò `diff_pair_gap` / `diff_pair_uncoupled` / `skew` trên một bản sao của board rồi so hai kết quả.
   Con số của KiCad được lưu trong `pairs.json` cạnh board; `python -m refkit.reference check` (và CI) kiểm rằng phép đo Python trên đúng file đó cho cùng con số.

```
python -m refkit.diffpair board.kicad_pcb                          # mọi cặp KiCad nhận ra theo tên net
python -m refkit.diffpair board.kicad_pcb --pair RS485_A RS485_B    # thêm một cặp gọi đích danh
python -m refkit.diffpair board.kicad_pcb --kicad --json pairs.json # đo cả bằng DRC của KiCad, lưu lại
```

KiCad coi hai đoạn track là **ghép cặp** khi: cùng lớp; hai đường thẳng chứa chúng không cắt nhau (song song tuyệt đối trên toạ độ nanomet, hoặc lệch ít tới mức giao điểm nằm ngoài ±2147 mm);
có hình chiếu chung; và thanh nối hai điểm gần nhất không chạm đồng nào khác, trừ pad mà chính hai track đó đi ra và track nối trực tiếp vào đầu mút của chúng.
Chiều dài không ghép cặp = chiều dài net dài hơn trừ tổng các đoạn ghép cặp có khe nằm trong cửa sổ của luật. `refkit` dùng cửa sổ **khe ≤ 0.3 mm** (`diff_tight_gap_mm` trong `limits.json`):
ở 9 cặp USB trên 6 board ngoài, khe chính của đoạn đi cặp là 0.20–0.30 mm.

| Thiết kế | Chiều dài (mm) | Trước (commit `ed14abf`) | Sau | Lệch chiều dài trước → sau (mm) |
|---|---|---|---|---|
| T24, T26, T27, T37: USB-C → CH340C | 15.70 | đi cặp 0.91 mm = 5.7 %; còn 9.24 mm song song nhưng khe 0.5 mm | **10.34 mm = 65.9 %**, khe 0.25 mm | 0.73 → 0.60 |
| T28: USB-C → CH340C xoay 180° | 14.13 | 1.29 mm = 8.9 %; 6.05 mm song song ở khe 0.5 mm | **8.84 mm = 62.6 %**, khe 0.25 mm | 0.63 → 0.34 |
| T25: USB-C → IC ESD → CH340C | 15.97 | 1.00 mm = 6.0 % | **4.59 mm = 28.8 %**, khe 0.25 mm | 0.72 → 0.01 |
| T03: USB-C → IC ESD | 8.80 | 1.00 mm = 11.4 % | không đổi | 0.82 |
| T22: USB-C → IC ESD → ESP32-S3 | 11.71 | 1.00 mm = 8.6 % | không đổi | 0.56 |
| 9 cặp USB trên 6 board ngoài | 5.99–43.18 | | 7.2–86.8 %, trung vị 56.2 %; khe chính 0.20–0.30 mm | 0.00–2.82 |

Cả 8 cặp của thiết kế tham chiếu và 11 cặp KiCad nhận ra trên board ngoài (9 USB, 2 Ethernet) đều cho **cùng chiều dài không ghép cặp** ở hai phép đo, tới 0.1 µm.

![T25 trước và sau](img/cap-vi-sai-truoc-sau-T25.png)

![T24 trước và sau](img/cap-vi-sai-truoc-sau-T24.png)

Chỗ cặp **không** ghép được, và vì sao:

- **Connector USB-C 16 chân**: mỗi đường dữ liệu có hai pad (A6/B6, A7/B7) xen kẽ nhau, phải nối lại bằng chữ U. Phần đó là đồng của một net, không có net kia đi cùng.
- **IC ESD xuyên dòng** (USBLC6-2SC6): hai kênh vào ra ở hai cột chân cách nhau 1.9 mm. T25 chụm hai đường lại sau IC và đi cặp 3.6 mm. T22 chỉ còn 2.2 mm từ IC tới chân module
  (bước chân 1.27 mm); T03 không có nơi nhận, cặp kết thúc ở IC. Board ngoài cũng vậy ở đúng đoạn này: connector → IC ESD đi cặp 14.7 % ở ez-uart-adapter và 15.9 % ở RP2040-designguide
  (cùng connector và cùng IC ESD với thiết kế ở đây); cặp USB của devkit ESP32-S3 (HeyPCB) 7.2 %.
- **Hai chân IC đích** cách nhau 1.27 mm: cặp phải toả ra 0.4–1.3 mm trước khi vào pad.
- **RS-485** (T38, T39, T40, T50): `RS485_A`/`RS485_B` là tên do dataset đặt; KiCad chỉ nhận cặp có hậu tố `+`/`-` hoặc `P`/`N`, nên công cụ cặp vi sai và các ràng buộc `diff_pair_*` của nó
  bỏ qua hai net này. Ở đây A và B đi đối xứng (lệch 0.00 mm), song song cách nhau 1.7 mm hai bên điện trở đầu cuối 120 Ω, chụm về 0.97 mm ở chân 6/7 của SP3485.
  Ba board RS-485 ngoài đi cặp 0 %, 0 % và 31 % chiều dài. Muốn dùng công cụ của KiCad cho RS-485 thì phải đổi tên net trong dataset (ví dụ `RS485_P`/`RS485_N`): việc của chủ repo.

Giới hạn vật lý, không phải do cách vẽ: hai track 0.25 mm khe 0.25 mm trên board 2 lớp 1.6 mm có trở kháng vi sai ước lượng 154 Ω (IPC-2141; ngoài vùng chính xác của công thức),
không phải 90 Ω của chuẩn USB, và chồng lớp này không cho phép chỉnh về 90 Ω với bề rộng track dùng được. Đường dài nhất 16 mm, trễ khoảng 0.1 ns, ngắn về điện so với cạnh 4–20 ns
của USB full-speed (CH340C, USB gốc của ESP32-S3), nên chấp nhận được; không áp dụng cho high-speed. Lệch chiều dài ở bảng trên là hiệu **tổng đồng** của hai net, kể cả chữ U của connector;
lệch thật giữa hai đường tín hiệu còn tuỳ chiều cắm đầu USB-C và chưa được tính riêng.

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
| `off_angle` / `R_OFF_ANGLE` | hai pad định nối thẳng lại lệch nhau vài chục µm | dời một linh kiện để hai tâm pad thẳng hàng; hoặc ghi rõ đoạn chéo bằng `s:` / `d:` |
| `sliver` | `d:` / `s:` tới một đích không nằm trên đường 45° của điểm trước nó, để lại mẩu 0.02–0.08 mm | đổi điểm gập ngay trước đó đúng bằng chiều dài mẩu |
| `retrace` | route thứ hai bắt đầu ở pad rồi đi lại đúng đoạn của route thứ nhất | cho route thứ hai bắt đầu tại điểm gập nơi nó rời route thứ nhất |
| `off_centre` | path kết thúc bằng `x=…` / `y=…` hoặc `@dx,dy` nằm trong pad | kết thúc path bằng tên pad; cho track đi qua tâm pad |
| `loose_end` | toạ độ gõ tay không còn nằm trên trục track mà nó định cắm vào | tính lại toạ độ từ tâm pad của track kia |
| `via_on_pad` | `x=…` rồi `via` quá gần pad | dời via ra để mép via cách mép pad ít nhất 0.1 mm; hai via so le dưới thân IC mà thiếu chỗ thì dời làn track bên cạnh, không ép via vào sát pad |
| `pad_entry` (`diagonal`) | `s:` kết thúc ở pad, `d:` bắt đầu trong pad, hoặc `ne/se…` chạy vào pad | thay bằng `z:`; hoặc kết thúc đoạn chéo ở ngoài pad rồi ghi tên pad |
| `pad_entry` (`off_axis`) | track đi thẳng tới một pad không cùng hoành độ/tung độ với pad trước nó | dời linh kiện cho thẳng hàng, hoặc `z:` nếu khe giữa hai pad đủ chỗ cho một đoạn chéo |
| `pad_entry` (`grazes`) | chỗ gập nằm sát mép pad hơn nửa bề rộng track; hoặc một track cùng net chạy sượt qua cạnh pad | lùi chỗ gập ra xa mép pad; thu hẹp track ở đoạn cổ; nối chữ T vào tâm pad thay vì cạnh pad |
| `z:` báo "khoảng trống … không đủ" | hai pad quá gần nhau so với độ lệch | nới khe giữa hai pad đúng bằng phần thiếu, hoặc xếp lại để hai tâm pad thẳng hàng |
| `cặp vi sai: hai điểm đầu cách nhau …` | hai điểm trong `from` không cách nhau đúng `width + gap` | bắt đầu cặp ở hai pad kề nhau có bước đúng bằng đó, hoặc cho hai net chụm lại bằng hai route thường rồi bắt đầu cặp tại hai toạ độ đã chụm (T25) |
| `refkit.diffpair` báo đi cặp ít hơn chờ đợi | một đoạn bị làm tròn lệch khỏi 45°; hoặc pad, track khác chen giữa hai track | viết lại bằng route `"pair"`; nhìn danh sách "song song nhưng xa nhau" để biết đoạn nào đang ở khe nào |
| `Cặp vi sai: Txx: pairs.json không thuộc board này` | sửa board sau khi đo cặp | chạy lại bước 9 |

## Soát hình học bằng cách tô sáng từng net

`refkit/geometry.py` làm việc mà người vẽ làm trong KiCad bằng phím tô sáng net: mọi đồng chuyển xám, một net sáng lên, và nhìn net đó từ đầu đến cuối.

```
python -m refkit.geometry board.kicad_pcb                      # bảng kiểm (JSON); mã thoát 1 nếu còn lỗi chặn
python -m refkit.geometry board.kicad_pcb --sheet nets.png     # mỗi net một ô, lỗi chặn khoanh đỏ
python -m refkit.geometry board.kicad_pcb --net EN --png en.png --scale 90
python -m refkit.geometry board.kicad_pcb --overview all.png   # cả board, mỗi net một màu
python -m refkit.geometry "refdesigns/*/board.kicad_pcb"       # mọi board, mỗi board một dòng (CI chạy lệnh này)
```

Ảnh do module này vẽ bằng Pillow từ file `.kicad_pcb`; đó không phải ảnh chụp màn hình KiCad.

| Phép kiểm | Bắt cái gì | Chặn? | 12 board ngoài (6750 đoạn) | 50 thiết kế ở đây: trước → sau |
|---|---|---|---|---|
| `off_angle` | đoạn lệch quá 0.5° khỏi bội số 45° | có, và bị trừ điểm | 1 đoạn, ở 1 board | 25 → 0 |
| `sliver` | đoạn ngắn hơn 0.12 mm | có | 435, ở 11 board | 37 → 0 |
| `retrace` | hai đoạn cùng net đi đè lên nhau | có | 165, ở 7 board | 6 → 0 |
| `acute_bend` | gập nhỏ hơn 90° ngoài pad | có (đã nằm trong `R_CORNER`) | 14, ở 3 board | 0 → 0 |
| `off_centre` | track chạm pad mà không qua tâm pad | có | 218, ở 12 board | 51 → 0 |
| `loose_end` | đầu track không ở tâm pad, tâm via hay trục track khác | có | 98, ở 6 board | 0 → 0 |
| `via_on_pad` | via đè lên pad dán cùng net, hoặc đồng của via cách pad dưới 0.1 mm | có | 159, ở 7 board | 12 → 0 (lần soát đầu, chỉ tính via đè pad); 4 → 0 (lần hai, tính cả via sát pad) |
| `pad_entry` | track cắt mép pad chữ nhật không vuông góc (`diagonal`) hoặc không đúng trục pad (`off_axis`); đồng của một đoạn lấn vào pad mà trục đoạn đó không vào pad (`grazes`); track cắt chéo pad ô-van | có | 1088, ở 12 board | 356 → 0 (lần soát thứ hai) |
| `acute_branch` | nhánh tách khỏi trục chính dưới 90° | không | 121, ở 10 board | 6 → 5 |
| `wider_than_pad` | track đi dọc trục pad mà rộng hơn pad | không | 61, ở 5 board | 5 → 0 |
| `loop` | vòng kín bằng track trong một net | không | 53, ở 9 board | 3 → 0 |

"Chặn" là chuẩn của bộ thiết kế tham chiếu này (`python -m refkit.reference check` và CI từ chối nếu khác 0). Nó **không** phải chuẩn của bộ chấm:
board thật do người vẽ có mẩu vụn, đầu track lệch tâm, via trên pad ở 6–12 trên 12 board đã đo, và track vào pad chéo hay lệch trục ở cả 12 board
(`evidence/external/geometry.json`), nên `refkit/score.py` chỉ ghi các số đó vào `metrics.geometry` và `metrics.pad_entry`.
Riêng đoạn lệch góc thì 11/12 board ngoài không có đoạn nào, nên nó bị trừ điểm (`R_OFF_ANGLE`).
Năm `acute_branch` còn lại đều là nhánh 45° tách khỏi một trunk đi thẳng (T15, T26, T27, T37, T42).

Bảng kiểm chỉ bắt được cái đo được. Nhìn từng net còn thấy những thứ không có ngưỡng: một đường nguồn lên xuống hai bậc để ghé hai pad lệch nhau,
một tín hiệu rẽ sang phải rồi mới quay sang trái. Các chỗ như vậy đã sửa ở lần soát này được ghi trong `refdesigns/PROBLEMS.md` mục D.

### Track vào pad

Lần soát đầu chỉ hỏi track có *tới tâm pad* không. Chủ repo chỉ ra ở T22 rằng thế là chưa đủ: track tới tâm pad nhưng đâm chéo qua góc pad, đi thẳng vào pad
lệch khỏi trục, via nằm sát cạnh pad. Phép kiểm `pad_entry` đo đúng chỗ đó, ở **mọi chỗ trục track cắt mép một pad cùng net**:

| | Số chỗ track cắt mép pad | Vuông góc và đúng trục | Chéo | Lệch trục | Sượt pad | Via cách pad dưới 0.1 mm |
|---|---|---|---|---|---|---|
| 12 board ngoài | 2072 | 64.9 % (từng board: 47.3–91.1 %) | 493 | 235 | 360 | 159 via ở 7 board |
| 50 thiết kế ở đây, trước (commit `b64bd4c`) | 1737 | 84.6 % | 160 | 108 | 88 | 4 via ở 4 board |
| 50 thiết kế ở đây, sau | 1717 | 100 % | 0 | 0 | 0 | 0 (via gần nhất cách pad 0.15 mm) |

Cách sửa không phải là nắn từng đầu track mà là xếp lại: 14 trong 17 khối dùng chung của `refdesigns/_src/common.py` được viết lại hoặc thêm mới để tâm các pad cần nối nằm thẳng hàng
(tụ bulk của USB-C nằm đúng trên tuyến VBUS, R termination RS-485 nằm ngang giữa A và B, tụ của STM8 dời theo bước chân TSSOP…), chỗ nào bước chân hai linh kiện
không khớp thì dùng `z:`. Cái giá: 14 board phải to ra 0.1–2.0 mm mỗi chiều (tổng diện tích 50 board tăng 1.1 %), và 114 tụ, điện trở vệ tinh xa pad đích hơn trước
(trung vị thêm 0.36 mm; tụ của lõi STM8 từ 0.68 lên 1.23 mm), vì đoạn chéo nằm ngoài pad cần khe rộng ít nhất bằng độ lệch cộng bề rộng track. Chi tiết ở `refdesigns/PROBLEMS.md` mục E. Tám thiết kế gốc trước đây viết tay từng toạ độ (T01, T09, T10, T14, T18, T24, T29, T38)
nay sinh từ chính các khối đó (`refdesigns/_src/batch_h.py`) để không lệch khỏi khối đã sửa.

Còn lại, đều đạt phép kiểm nhưng nên biết khi nhìn ảnh:

- 6 đoạn chéo ngắn hơn 0.2 mm (T36 hai chỗ 0.125 mm, T27, T37, T43, T44): bước chân hai linh kiện lệch nhau đúng chừng đó (SOT-23 1.9 mm với 0603 1.65 mm ở T36) và không còn chỗ dời.
- 180 trong 737 chỗ track rời pad rồi gập có đoạn thẳng trước chỗ gập ngắn hơn 0.2 mm (ngắn nhất 0.1 mm, luôn từ nửa bề rộng track trở lên).
- 18 trong 233 via cách pad cùng net của nó dưới 0.2 mm (gần nhất 0.15 mm); board để mặc định của KiCad là phủ mask lên via.
- 7 track vào chân tròn xuyên lỗ theo đường chéo 45° hướng tâm (T09, T12, T35, T37, T38, T39, T48), và 34 chỗ pad GND của USB-C nối ngang sang chân vỏ ô-van cách nó 0.27 mm, vào phần đầu tròn của chân vỏ.

![T22: USB-C, IC ESD, LDO và hàng pad module, trước và sau](img/pad_entry_T22.png)

![T32: lõi STM8 và bốn kênh MOSFET, trước và sau](img/pad_entry_T32.png)

### Ba ví dụ của lần soát đầu

![T21: net EN và nhánh +3V3 trước và sau](img/geometry_T21_core.png)

![T03: khối USB-C + IC ESD trước và sau](img/geometry_T03_usb.png)

![T38: cặp RS-485 trước và sau](img/geometry_T38_ab.png)

Mỗi lần thử lưu vào một thư mục `aN/` mới (theo `README.md` mục 4); không ghi đè lần trước.
