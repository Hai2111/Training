# refkit — công cụ, hệ chấm điểm và thiết kế tham chiếu

Nhánh `vector/refkit-2026-12-01`, tách từ `restructure/topology-dataset` (430247f). Ngoài file thêm mới, nhánh này sửa đúng ba file có sẵn: `tools/build_dataset.py` và `dataset/components.json` (commit `d3ff126`: map chân của `BTN_6x6` và vỏ `MICROSD`, xem `refdesigns/PROBLEMS.md` mục A1; chủ repo cần duyệt lại), và mục 6 của `README.md` ở gốc. Không sửa `projects/`.

| Đọc gì | Ở đâu |
|---|---|
| Đánh giá repo, lỗi của dataset và của `tools/score.py` | [EVALUATION.md](EVALUATION.md) |
| Cách layout bằng tay và cú pháp `plan.json` | [HAND_LAYOUT.md](HAND_LAYOUT.md) |
| 50 thiết kế tham chiếu | [../refdesigns/CATALOG.md](../refdesigns/CATALOG.md) |
| Các bài toán đi dây và cách giải | [../refdesigns/PROBLEMS.md](../refdesigns/PROBLEMS.md) |
| Số đo từ 12 thiết kế bên ngoài | [../evidence/external/README.md](../evidence/external/README.md) |

## Công cụ

| Lệnh | Cần KiCad | Làm gì |
|---|---|---|
| `python.exe -m refkit.plan --topo T10 --plan P --out B [--stage place] [--pads]` | Python của KiCad (`pcbnew`) | Biên dịch `plan.json` viết tay thành `.kicad_pcb` + `.kicad_pro` + `.kicad_dru`, fill zone (nối đặc; khe hở gốc 0.25 mm, còn quanh một track rộng w thì khe hở bằng w: mỗi bề rộng một luật riêng của KiCad trong `.kicad_dru`, zone filler và DRC cùng đọc). Không tự tìm đường. Cặp vi sai viết bằng một đường tâm (route `"pair"`); net class `DiffPair` ghi sẵn DP Width / DP Gap cho công cụ đi cặp của KiCad. Pad GND không đi dây: route `"via_at"` chỉ đặt một via cạnh pad |
| `python -m refkit.drc B` | `kicad-cli` | DRC native → `drc.json` và `drc.meta.json` (SHA256 của board lúc kiểm, và của file luật riêng `.kicad_dru` cạnh board mà KiCad đã nạp) |
| `python -m refkit.score --topo T10 --pcb B --drc drc.json --out score.json` | không | Chấm ba tầng, in lỗi kèm gợi ý sửa |
| `python -m refkit.diffpair B [--pair P N] [--kicad] [--json pairs.json]` | không; `--kicad` cần `kicad-cli` | Đo cặp vi sai bằng phép kiểm của DRC KiCad, viết lại bằng Python thuần: hai net đi cặp bao nhiêu mm, khe bao nhiêu, lệch bao nhiêu. `--kicad` chạy thêm `kicad-cli pcb drc` với luật dò trên một bản sao và so hai kết quả |
| `python -m refkit.ground B [--pads] [--house] [--spots REF.PAD] [--via X,Y] [--islands] [--pour] [--png FILE]` | không | Pad GND dán nối đất thế nào: có track không, via hoặc chân xuyên lỗ GND gần nhất **nhìn thẳng tới được trên đồng đổ** cách mép pad bao xa (đọc đa giác fill của zone). `--spots` liệt kê chỗ đặt được một via quanh pad kèm khe hở còn dư, `--via` thử một toạ độ (cả hai biết vùng cấm vẽ trong footprint); `--house` kiểm quy ước của bộ tham chiếu: 0 track GND, via trong 1.0 mm, đồng đổ cách một track rộng w không dưới w, đồng đổ phủ kín mọi via GND; `--islands` in từng đảo đồng GND (diện tích, số via, pad nằm trên nó); `--pour` in khe nhỏ nhất giữa đồng đổ và track theo từng bề rộng track, và những via GND bị hở khỏi đồng đổ; `--png` vẽ ảnh soi (cần Pillow): vùng đổ đồng thật, pad/via/track GND tô sáng, vạch từ mỗi pad tới via được tính, vạch đỏ dọc track mà đồng đổ đứng quá gần |
| `python -m refkit.geometry B [--sheet nets.png] [--net EN --png en.png] [--overview all.png] [--bellies under.png]` | không (ảnh cần Pillow) | Kiểm hình học từng net: đoạn lệch góc, mẩu vụn, track đè, đầu track lệch tâm pad, via trên hoặc sát pad, track vào pad chéo hay lệch trục, track luồn qua bụng linh kiện (giữa các pad dán của một linh kiện khác net); vẽ ảnh tô sáng từng net và ảnh bụng từng linh kiện. Nhận nhiều board một lần (`"refdesigns/*/board.kicad_pcb"`) |
| `python -m refkit.flow --topo T26 --pcb B [--house] [--png FILE] [--region x0,y0,x1,y1] [--scale N]` | không (ảnh cần Pillow) | Thứ tự dòng nguồn trên từng net nguồn: **nguồn cấp → (TVS) → pad tụ → pad tải**. Nguồn và tải suy từ `dataset/topologies.json`. Với mỗi tụ, bỏ pad tụ khỏi đồ thị đồng của net (track, via, pad; không tính vùng đổ) rồi xem pad tải nó phục vụ còn nối với nguồn không: còn thì có một đường không qua tụ (tụ treo trên nhánh cụt, tụ đứng sau chân tải, hoặc một đường song song vòng qua tụ). Diode TVS phải đứng nối tiếp trước mọi pad tụ và pad tải; chân nguồn của IC chống ESD (pad cụt) phải lấy nguồn trước mọi linh kiện khác. `--house`: mã thoát 1 nếu có linh kiện đứng sai thứ tự; `--png` vẽ ảnh soi: pad nguồn vàng, pad TVS tím, pad tụ lục, pad tải lam, track nguồn cam, linh kiện sai được khoanh đỏ kèm vạch đỏ dọc đường đồng đi tắt |
| `python -m refkit.room B [--topo T37] [--house] [--step S] [--png FILE] [--region x0,y0,x1,y1] [--scale N]` | không (ảnh cần Pillow) | Chỗ trống quanh track: **còn chỗ thì giãn ra**. Cứ 0.2 mm dọc track lấy một mẫu, tìm đồng khác net gần nhất ở bên trái và bên phải (pad, track, via cùng lớp, mép board; không tính vùng đổ). Ngoài vùng thoát (cách pad cùng net từ 1.5 mm) mẫu bị ép khi khe bên chật dưới 0.5 mm **và** track không đứng giữa hành lang (lệch quá 0.1 mm). Trong vùng thoát mẫu bị chèn khi đồng **không thuộc linh kiện track đang rời** (pad của linh kiện khác, track của net không có pad trên linh kiện đó, via cách pad cùng net của nó quá 1.0 mm, mép board) đứng cách dưới 0.5 mm ở bất kỳ bên nào, kể cả khi track đứng giữa; pad kề bên của chính linh kiện thì được (bước chân quyết định khe). Không tính đoạn ngắn hơn 0.5 mm và phần track nằm trong pad của chính nó; cặp vi sai (lớp `diff` của topology, hoặc hậu tố tên net khi không có `--topo`) tính như một dây. In từng đoạn: net nào, sát cái gì, khe bao nhiêu, phía bên kia còn bao nhiêu. `--house`: mã thoát 1 nếu còn đoạn bị ép hoặc bị chèn; `--step`: bước lấy mẫu (mặc định 0.2 mm; 0.05 để chiều dài từng đoạn chính xác hơn); `--png` vẽ ảnh soi: mẫu bị ép tô đỏ (cặp vi sai: cam), mẫu bị chèn trong vùng thoát tô tím, kèm khe |
| `python -m refkit.mutate --pcb B --kind far_satellite --ref C1 --out X` | không | Sinh board hỏng có chủ ý (đề L4): 21 kiểu, trong đó 4 kiểu làm hỏng cách track vào pad, 4 kiểu về nối đất (xoá via cạnh pad GND, đi dây cho pad GND, nới rộng một track mà không fill lại, dời via GND vào sát một track rộng), 1 kiểu vẽ track luồn giữa hai pad của một linh kiện, 1 kiểu vẽ thêm một track đi tắt qua pad tụ hay pad TVS (`bypass_track`), 1 kiểu đẩy một đoạn track sát vào đồng khác net trong khi phía kia còn trống (`crowd_track`: khe 0.2 mm, DRC vẫn sạch) và 1 kiểu đặt một via GND sát một track ngay sau khi nó rời pad (`crowd_entry`: khe 0.3 mm, DRC vẫn sạch, phép đo ngoài vùng thoát không thấy); xem `--list` |
| `python -m refkit.measure_ref any.kicad_pcb [--link U1:J1]` | không | Đo khe hở, đường đồng, bề rộng, via, cặp vi sai trên board bất kỳ (KiCad 5–10) |
| `python -m refkit.fetch_refs [--check] [--kicad-cli …]` | không (cần git, mạng) | Tải lại 12 thiết kế ngoài đúng commit và đo lại, kể cả kiểm hình học (`geometry.json`), cặp vi sai (`pairs.json`), cách pad GND nối đất (`ground.json`), pad tụ decoupling có chặn đường đồng tới chân nguồn IC không (`flow.json`) và bao nhiêu chiều dài track đứng sát đồng khác net trong khi phía bên kia còn chỗ (`room.json`) |
| `python -m refkit.reference rebuild` / `check` | không | Chấm lại `refdesigns/`, sinh `NOTES.md`, `baselines.json`, bảng tổng hợp; `check` từ chối thiết kế còn lỗi hình học chặn, có `pairs.json` không khớp board hay không khớp con số DRC của KiCad, hoặc trái quy ước nối đất (còn track GND, pad GND xa via quá `ground_house.tie_max_mm`, zone không nối đặc hay sai khe hở gốc, đồng đổ đứng gần một track hơn bề rộng của track đó, via GND bị hở khỏi đồng đổ, `board.kicad_dru` thiếu hoặc không khớp các bề rộng track, DRC chưa chạy với file luật hiện tại), có tụ, diode TVS hay chân nguồn IC chống ESD không đứng đúng thứ tự nguồn cấp → (TVS) → pad tụ → pad tải, hoặc còn đoạn track (từ 0.5 mm) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ (ngoài vùng thoát quanh pad của nó), hay đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm (trong vùng thoát) |
| `python -m refkit.selftest` | không | Tự kiểm: ngôn ngữ tuyến (kể cả `z:` và cặp vi sai), phép đo cặp vi sai (so với số của KiCad, và hai board bị tách cặp có chủ ý), đọc/ghi S-expression, kiểm hình học (8 board hỏng có chủ ý, trong đó 4 kiểu vào pad sai và 2 kiểu track luồn qua bụng linh kiện, cùng một board đối chứng có track đó ở lớp bên kia), nối đất (`via_at`, năm board hỏng có chủ ý, luật `.kicad_dru` sinh từ bề rộng track và khe đồng đổ đo được trên T10, tầm nhìn trên một đảo đồng chữ U, vùng cấm trong footprint, cả 50 thiết kế đạt quy ước), thứ tự dòng nguồn (ai là nguồn, ai là tải trên T10, T03, T06; T10, T02, T03 đạt; ảnh soi; hai board bị vẽ thêm một đường đi tắt qua pad tụ và qua pad TVS; cả 50 thiết kế đạt), chỗ trống quanh track (13 board giả. Ngoài vùng thoát: hai track sát nhau, cặp vi sai, cặp cạnh một track khác, ba track cách đều, đúng 0.5 mm, sát mép board. Trong vùng thoát: pad của linh kiện khác, cũng pad đó nhưng của chính linh kiện đang rời, pad ở xa, via lạ, via nối đất của chính linh kiện, đứng giữa hai pad lạ ở trong và ở ngoài vùng thoát. T24 đạt và cho cùng kết quả khi đảo thứ tự, đảo chiều các track trong file; T24 không khai cặp thì D+/D- bị bắt nhầm; T24 bị đẩy làn UART_RX sát làn UART_TX; T24 thêm một via GND cạnh đuôi D- ngay trước chân 6 của CH340C; ảnh soi; cả 50 thiết kế đạt cả hai phép đo, kể cả khi đo lại với bước lấy mẫu 0.05 mm), 9 phép đột biến cho bộ chấm |

`python.exe` là `C:\Program Files\KiCad\10.0\bin\python.exe`. Đã chạy trên KiCad 10.0.4, Windows.

## Hệ chấm điểm

Ba tầng, tách bạch "sai" với "chưa tốt":

**1. Cổng (HARD).** Có một cổng không qua là `FAIL`, và điểm tổng bị chặn ở 49.

| Cổng | Kiểm gì |
|---|---|
| `G_REF_MISSING/EXTRA/DUPLICATE`, `G_FOOTPRINT`, `G_PAD_MAP` | refdes, footprint và pad đúng với topology |
| `G_NET` | netlist khớp **tuyệt đối**: mỗi net của topology là đúng một net trên PCB, không pad nào thiếu net, không hai net nào chập, pad ngoài topology không được nối |
| `G_OUTLINE`, `G_OFF_BOARD`, `G_OVERLAP` | có đường bao; pad trong board; courtyard thật (đa giác, mọi góc quay) không chồng |
| `G_WIDTH` | track dưới 0.2 mm |
| `G_UNROUTED` | đồ thị đồng theo từng lớp, có nối chữ T, pad chữ nhật xoay, via, zone |
| `G_DRC`, `G_DRC_UNCONNECTED`, `G_DRC_PARITY` | DRC native: lỗi, chưa nối, lệch schematic |
| `G_DRC_STALE` | `drc.json` chạy trên một file khác (SHA256 không khớp) |

**2. Bố trí (0–100).**

| Mục | Điểm | Đo gì |
|---|---|---|
| `P_SAT_GAP`, `P_SAT_ORIENT` | 50, chia đều cho các vệ tinh | khe đồng–đồng tới pad đích theo 8 loại (`decoupling`, `ldo_cap`, `gate`, `cc`, `bulk`, `esd`, `cap_signal`, `other`); pad cùng net phải là pad gần đích nhất |
| `P_CROSS` | 20 | giao cắt ratsnest vượt quá số của thiết kế tham chiếu (`refdesigns/baselines.json`), 4 điểm mỗi giao cắt |
| `P_EDGE` | 15 | courtyard của connector cách cạnh được giao > 1 mm |
| `P_AREA` | 15 | diện tích board / tổng diện tích courtyard > 3 |

**3. Đi dây (0–100, chuẩn hoá khi không có cặp vi sai).**

| Mục | Điểm | Đo gì |
|---|---|---|
| `R_DECOUPLE_PATH` | 20 | đường đồng từ pad tụ tới chân nguồn (không tính đi qua zone) |
| `R_DETOUR` | 20 | chiều dài track / cây ngắn nhất qua tâm pad, mỗi net |
| `R_POWER_WIDTH` | 15 | phần net nguồn hẹp hơn 0.4 mm quá 2 mm |
| `R_VIA` | 15 | 3 điểm mỗi via tín hiệu, 2 điểm mỗi via nguồn; via GND không trừ |
| `R_CORNER`, `R_OFF_ANGLE` | 10 | góc gập ≥ 90° (2 điểm mỗi góc); đoạn lệch quá 0.5° khỏi bội số 45° (2 điểm mỗi đoạn) |
| `R_DIFF` | 10 | lệch chiều dài cặp vi sai, hai net khác lớp |
| `R_GND_ZONE`, `R_GND_TIE` | 10 | có zone GND (5); mỗi pad GND dán có via hoặc chân xuyên lỗ GND trong 2 mm tính từ mép pad, trừ dần tới 4 mm (5, chia đều cho các pad). Pad trên vùng đổ đồng: đo trên đồng đổ; pad ngoài vùng đổ đồng: đo dọc track |
| `R_DANGLING` | −2 mỗi đầu | đầu track không chạm gì |

`metrics.geometry` trong `score.json` ghi đủ mười ba phép kiểm của `refkit/geometry.py`. Chỉ `off_angle` bị trừ điểm: ở 12 board tham chiếu ngoài nó xuất hiện 1 lần trên 6750 đoạn,
còn mẩu track ngắn, track đè, đầu track lệch tâm pad, via trên hoặc sát pad có ở 6–12 trên 12 board, track vào pad chéo hay lệch trục có ở cả 12 board, và track khác net luồn giữa hai pad của một điện trở, tụ hay diode có ở 6/12 board, 9.9 % số linh kiện hai pad ([số đo](../evidence/external/README.md)).
`metrics.pad_entry` ghi số chỗ trục track cắt mép pad cùng net và phần trăm chỗ vuông góc, đúng trục (12 board ngoài: 64.9 %). Bộ thiết kế tham chiếu thì buộc cả chín phép kiểm chặn phải bằng 0: 100 % chỗ vào pad đạt, và không track nào đi qua bụng một linh kiện khác net (`under_body`).

`metrics.diff_pairs` ghi cho từng cặp: chiều dài hai net, lệch, và phần **đi cặp** (`tight_mm`, `tight_pct`, `gap_mm`): tổng các đoạn hai net song song, cùng lớp, khe đồng–đồng ≤ 0.3 mm,
không có đồng khác chen giữa, theo đúng phép kiểm cặp vi sai của DRC KiCad (`refkit/diffpair.py`). `kicad_pair` cho biết KiCad có nhận hai tên net đó là một cặp không.
Phần đi cặp **không bị trừ điểm**: ở 9 cặp USB trên 6 board ngoài nó trải từ 7.2 đến 86.8 % (trung vị 56.2 %), nên chưa có ngưỡng nào tách được thiết kế vụng khỏi thiết kế bị linh kiện ép.

`metrics.ground` ghi cách pad GND nối đất (`refkit/ground.py`): số pad GND dán, bao nhiêu pad nằm trên vùng đổ đồng, bao nhiêu pad còn track chạm vào, tổng track GND, số via GND, và phân bố khoảng cách
mép pad → via hoặc chân xuyên lỗ GND gần nhất nhìn thẳng tới được trên đồng. `R_GND_TIE` dùng đúng số đó. **Có track GND không bị trừ điểm**: trên 12 board ngoài, 77.9 % pad GND nằm trên vùng đổ đồng vẫn có track
(`evidence/external/ground.json`). "Pad GND không đi dây, via cạnh pad + zone" là quy ước riêng của `refdesigns/` (yêu cầu của chủ repo), do `refkit.reference check` và `refkit.ground --house` kiểm.
`metrics.ground.pour_gap` ghi khe nhỏ nhất giữa đồng đổ và track theo từng bề rộng track, `uncovered_vias` đếm via GND bị hở khỏi đồng đổ. **Cả hai cũng không bị trừ điểm**:
"đổ đồng quanh một track rộng w thì khe hở bằng w" là yêu cầu của chủ repo cho `refdesigns/`; trên board ngoài chỉ 24.4 % chiều dài track rộng từ 0.4 mm có khe như vậy, và không board nào giữ được ở mọi đoạn.

`metrics.supply_flow` ghi thứ tự dòng nguồn trên các net nguồn (`refkit/flow.py`): số tụ, diode TVS và chân nguồn IC chống ESD được xét (`parts`, `kinds`), bao nhiêu linh kiện đứng đúng thứ tự (`ordered`), linh kiện nào sai (`unordered`), không xét được (`unknown`), số cặp linh kiện–pad tải đạt (`pairs_ordered` / `pairs`) và từng lời báo (`problems`: từ pad nguồn nào tới pad tải nào còn một đường dài bao nhiêu mm không qua pad linh kiện).
**Không trừ điểm**: "dòng chảy có thứ tự từ nguồn cấp → vào tụ → pad tải" và "TVS không treo trên một nhánh rẽ" là yêu cầu của chủ repo cho `refdesigns/`, do `refkit.reference check` và `refkit.flow --house` kiểm. Trên 10 board ngoài có tụ decoupling, trong 47 cặp tụ–chân nguồn IC đi bằng track chỉ 13 cặp (27.7 %) có pad tụ chặn mọi đường đồng tới chân; 34 cặp còn một đường không qua pad tụ, và 28 cặp khác lấy nguồn qua vùng đổ đồng (`evidence/external/flow.json`).
Bộ tham chiếu: 95 tụ, 10 TVS, 3 chân nguồn IC ESD, 145/145 cặp đạt.

`metrics.room` ghi chỗ trống quanh track (`refkit/room.py`): chiều dài track được xét, tức nằm ngoài vùng thoát 1.5 mm quanh pad cùng net (`judged_mm`), phần đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ (`squeezed_mm`, `squeezed_pct`), số đoạn như vậy (`runs`, trong đó `pair_runs` thuộc cặp vi sai), năm đoạn dài nhất (`worst`), riêng phần cặp vi sai đang đi cặp (`pair`: `coupled_mm`, `near_mm` = có đồng khác net cách phía ngoài của cặp dưới 0.5 mm, `squeezed_mm`), phép đo trong vùng thoát (`near_judged_mm` = chiều dài track cách pad cùng net dưới 1.5 mm, không tính phần nằm trong pad đó; `near_mm`, `near_runs`, `near_worst` = phần đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm) và từng lời báo của cả hai phép đo (`problems`).
**Không trừ điểm**: "còn nhiều không gian nhưng lại xếp sát vào nhau" là nhận xét của chủ repo về `refdesigns/`, do `refkit.reference check` và `refkit.room --house` kiểm. Cùng phép đo trên 12 board ngoài: 2388.3 trong 8135.4 mm track ngoài vùng thoát bị ép (29.4 %), từng board 0.0–44.0 %, chỉ 3 board dưới 5 %; trong vùng thoát 439.9 trong 2759.8 mm bị chèn (15.9 %), từng board 0.0–45.5 %, chỉ 1 board không có đoạn nào; trên phần cặp vi sai đang đi cặp, 58.9 % chiều dài có đồng khác net trong 0.5 mm (`evidence/external/room.json`).
Bộ tham chiếu: ngoài vùng thoát 0 mm trong 1668.5 mm (trước lần soát thứ tám: 392.7 mm trong 1601.7 mm, 24.5 %); trong vùng thoát 0 mm trong 1399.5 mm (trước: 82.1 mm trong 1395.9 mm, 5.9 %).

Điểm tổng = 0.45 × bố trí + 0.55 × đi dây. Trạng thái: `FAIL` · `PLACED` (chưa đi dây) · `ROUTED_UNVERIFIED` (chưa có DRC gắn với file) · `PASS`.

Mọi ngưỡng nằm trong [limits.json](limits.json), mỗi ngưỡng có trường `evidence` ghi nó được đo ở đâu. Hai ngưỡng còn là kinh nghiệm, chưa có số đo: `area_ratio`, `detour_ratio`. `ground_house` không phải ngưỡng chấm điểm: nó là quy ước của bộ tham chiếu; 1.0 mm trong đó là cách nhánh này diễn giải chữ "gần", hệ số 1.0 (`pour_gap_over_track_width`) là "khe đồng đổ bằng bề rộng track" của chủ repo, và 0.06 mm (`via_uncovered_max_mm`) là phần vành via được phép hở: khe hở gốc của zone (0.25 mm) trừ luật khe hở đồng–đồng (0.2 mm), cộng sai số làm tròn. `supply_flow_house` cũng là quy ước của bộ tham chiếu chứ không phải ngưỡng chấm: `net_classes` ghi phạm vi mà phép kiểm thứ tự dòng nguồn áp dụng (hiện chỉ net lớp `power`), `bypass_paths` = 0 là số đường đồng được phép đi tắt qua một pad tụ hay pad TVS. `room_house` cũng vậy: `gap_mm` 0.5 (hai lần bề rộng track tín hiệu 0.25 mm), `centre_tolerance_mm` 0.1, `escape_mm` 1.5, `reach_mm` 2.0, `edge_keep_mm` 0.25, `min_run_mm` 0.5 và `pad_via_mm` 1.0 (via đứng cách một pad cùng net không quá chừng đó được coi là của pad ấy) là cách nhánh này diễn giải câu "còn chỗ thì giãn ra", không lấy từ chuẩn nào.

### Bộ chấm có phân biệt được đúng sai không

`python -m refkit.selftest` lấy thiết kế T10 đang `PASS`, làm hỏng từng kiểu một và kiểm rằng đúng lỗi đó bị bắt:

| Làm hỏng | `tools/score.py` | `refkit.score` |
|---|---|---|
| tụ vào dời xa 6 mm | FAIL (`P_SAT_DIST`, `R_UNROUTED`) | FAIL (`P_SAT_GAP`, `G_OVERLAP`, `G_UNROUTED`, `R_DECOUPLE_PATH`) |
| tụ vào xoay 180° | FAIL | FAIL (`P_SAT_ORIENT`, `G_UNROUTED`) |
| tụ ra đặt chồng lên IC | FAIL (`P_OVERLAP`) | FAIL (`G_OVERLAP`) |
| xoá track `+3V3` | FAIL | FAIL (`G_UNROUTED`) |
| track `+5V` còn 0.12 mm | FAIL (`R_WIDTH`) | FAIL (`G_WIDTH`) |
| đổi net hai pad của C1 | FAIL (`NET_PARITY`) | FAIL (`G_NET`) |
| xoá C2 | FAIL, **điểm 97** | FAIL, điểm 49 |
| xoá zone GND | **PASS** | FAIL (`G_UNROUTED`, `R_GND_ZONE`) |
| dời một điểm gập 0.18 mm (hai đoạn thành xiên) | chưa thử | `R_OFF_ANGLE` |
| DRC còn 1 unconnected | **PASS** | FAIL (`G_DRC_UNCONNECTED`) |
| board không gán net nào | **PLACEMENT_ONLY** | FAIL (`G_NET`) |
| 8 thiết kế tham chiếu sạch DRC | **4/8 FAIL** vì `R_UNROUTED` báo sai | 8/8 PASS |

Mọi board hỏng còn bị `G_DRC_STALE` vì `drc.json` cũ không còn thuộc về nó.

## Giới hạn

- Bộ chấm là hình học. Nó không thay DRC của KiCad và không biết gì về điện: dòng, nhiệt, trở kháng, nhiễu.
- `G_UNROUTED` coi pad/via chạm lớp có zone cùng net là đã nối; chỉ DRC native sau khi fill mới xác nhận.
- `plan.py` đặt linh kiện ở mặt trên; chưa hỗ trợ mặt dưới, cung tròn, zone không phải hình chữ nhật.
- Chưa sinh schematic: `--schematic-parity` chưa dùng được, parity do `G_NET` đảm nhận.
- `cap_stub_mm` (tụ treo trên nhánh cụt) và `supply_flow` (thứ tự nguồn cấp → tụ → tải) chỉ được ghi vào `metrics`, không trừ điểm: trên board ngoài phần lớn tụ decoupling không chặn đường tới chân IC (34/47 cặp đi bằng track; 24 cặp trong đó có tụ treo trên nhánh cụt, trung vị 1.82 mm, tới 13.8 mm), nên không có ngưỡng nào tách được thiết kế vụng khỏi thông lệ. Bộ tham chiếu bị `refkit.reference check` buộc đạt 100 %.
- `refkit/flow.py` chỉ xét net lớp `power` của topology, và chỉ xét đồng vẽ bằng track, via và pad: dòng đi qua vùng đổ đồng thì nó không thấy (trong `refdesigns/` chỉ GND được đổ đồng nên không ảnh hưởng; trên board ngoài 28/75 cặp rơi vào trường hợp này và được ghi riêng là `pour`). Nó kiểm **thứ tự trên đồng**, không tính điện cảm của vòng tụ–chân IC, không biết dòng tải hay tần số, và không biết tụ nào nên đứng trước tụ nào khi nhiều tụ cùng phục vụ một tải (tụ bulk và tụ 100 nF đều chỉ cần nằm trên đường). Nguồn và tải suy từ topology theo luật ghi trong `python -m refkit.flow --help`; net có nhiều nguồn (T06: hai cathode của mạch OR) thì mọi đường từ **mỗi** nguồn đều phải qua pad tụ. TVS "nối tiếp" nghĩa là track đi xuyên qua pad cathode của nó, không phải TVS mắc nối tiếp về điện. Board ngoài không có topology nên chỉ đo được điều yếu hơn (`pin_cuts`: pad tụ có chặn mọi đường đồng tới chân IC không).
- `refkit/room.py` là hình học thuần: nó không tính nhiễu xuyên âm, không biết tín hiệu nào nhanh hay nhạy, và không biết vì sao người vẽ để track ở đó. Trong vùng thoát 1.5 mm quanh pad cùng net (57 % chiều dài track của bộ tham chiếu nằm trong vùng đó: 1399.5 mm ngoài pad và 827.8 mm nằm ngay trong pad của chính nó) nó chỉ bắt đồng **không thuộc linh kiện track đang rời**; đồng của chính linh kiện đó (pad kề bên, track và via của các pad đó) được miễn dù track lệch hẳn về một phía: áp phép đo ngoài vùng thoát vào tới cách pad 0.5 mm thì bộ tham chiếu còn 2.3 mm như vậy ở 4 thiết kế (D+ cách track CC2 0.38 mm suốt 0.58 mm ở T03, T22, T25; hai đường D0, D1 của thẻ SD cách nhau 0.44 mm suốt 0.52 mm ở T43). Nó không tính đoạn ngắn hơn 0.5 mm (còn 1 chỗ, 0.2 mm ngoài vùng thoát và 6 chỗ, 1.1 mm trong vùng thoát), và chiều dài một đoạn chỉ chính xác tới cỡ một bước lấy mẫu (0.2 mm): đoạn dài thật 0.4–0.6 mm có thể rơi về bên nào của ngưỡng cũng được. Đo với `--step 0.05` thì bộ ở commit `c36b7e3` cho 400.0 mm / 173 đoạn ở 24 thiết kế thay cho 392.7 / 161 / 20, 12 board ngoài cho 29.2 % và 15.7 % thay cho 29.4 % và 15.9 %; bộ hiện tại cho 0 đoạn ở cả hai bước (`selftest` kiểm ở bước 0.05 mm). Nó không xét vùng đổ đồng, coi pad vuông bo góc là hình chữ nhật (khe ở góc pad bị tính nhỏ hơn thật tới 0.09 mm) và coi mép board là hình chữ nhật bao của Edge.Cuts. "Đứng giữa hành lang" được coi là đạt dù hành lang hẹp tới đâu: khe tối thiểu vẫn do DRC giữ. `squeezed_mm` và `near_mm` chỉ được ghi vào `metrics`, không trừ điểm: board ngoài bị ép 29.4 % chiều dài ngoài vùng thoát và bị chèn 15.9 % chiều dài trong vùng thoát theo cùng phép đo.
- `refkit/geometry.py` coi pad là hình chữ nhật bao (riêng `pad_entry` xét pad tròn và ô-van theo đúng hình) và không biết ý đồ: nó không phân biệt via cố ý đặt trong pad lớn với via đặt nhầm, cũng không thấy một đường đi vòng vèo mà mọi đoạn đều đúng 45°. Ảnh tô sáng từng net là để người xem nốt phần đó.
- Bụng linh kiện (`under_body`) tính theo tâm các pad dán, không theo thân linh kiện: nó không thấy track đi dưới mép thân mà ngoài hàng pad, track giữa hai chân xuyên lỗ của một header, hay track dưới thân nhựa của một connector. Đồng của chính linh kiện dưới thân nó (cầu nối hai pad cùng net, track của IC giữa hai hàng chân, via cùng net) chỉ được ghi nhận ở `under_own`.
- `refkit/ground.py` đo hình học của đồng đổ đã lưu trong file (đa giác fill): via có nằm trên cùng đảo đồng và có đoạn thẳng nào từ pad tới nó nằm trọn trên đồng không. Nó không tính trở kháng hay điện cảm của đường hồi,
  không biết dòng qua via, và coi pad là hình chữ nhật. Zone chưa fill thì nó lấy đường bao zone và ghi `unfilled`. Pad có nối thật hay không vẫn do DRC của KiCad phán.
- Luật "khe đồng đổ = bề rộng track" nằm trong `board.kicad_dru`, mỗi bề rộng có trên board một luật. Vẽ thêm trong KiCad một track có bề rộng chưa có luật thì KiCad fill nó theo luật của bề rộng nhỏ hơn gần nhất;
  `refkit.ground --house` bắt được vì nó đo trên vùng đổ thật, và dựng lại bằng `refkit.plan` sẽ sinh đủ luật. Luật chỉ nói về track: pad và via của net nguồn giữ khe hở gốc 0.25 mm.
- Cặp vi sai chỉ bị trừ điểm theo lệch chiều dài. Phần chiều dài hai net đi sát nhau đã được đo (`metrics.diff_pairs`) nhưng chưa trừ điểm; trở kháng không được tính.
- Công cụ Route Differential Pair của KiCad không gọi được từ dòng lệnh hay API; cặp trong `plan.json` là hình học tương đương do người viết quyết định, kiểm lại bằng DRC của KiCad, không phải sản phẩm của công cụ đó.
- `refkit/diffpair.py` chưa xét cung tròn (KiCad ghép cung với cung đồng tâm) và coi pad là hình chữ nhật; không board nào trong bộ tham chiếu hay bằng chứng có cung trong cặp vi sai.
- 50/50 topology có thiết kế tham chiếu. Điểm của chúng (86.5–100) không chứng minh thiết kế tối ưu, chỉ chứng minh chúng qua mọi phép kiểm hiện có.
