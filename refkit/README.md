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
| `python.exe -m refkit.plan --topo T10 --plan P --out B [--stage place] [--pads]` | Python của KiCad (`pcbnew`) | Biên dịch `plan.json` viết tay thành `.kicad_pcb` + `.kicad_pro`, fill zone. Không tự tìm đường. Cặp vi sai viết bằng một đường tâm (route `"pair"`); net class `DiffPair` ghi sẵn DP Width / DP Gap cho công cụ đi cặp của KiCad |
| `python -m refkit.drc B` | `kicad-cli` | DRC native → `drc.json` và `drc.meta.json` (SHA256 của board lúc kiểm) |
| `python -m refkit.score --topo T10 --pcb B --drc drc.json --out score.json` | không | Chấm ba tầng, in lỗi kèm gợi ý sửa |
| `python -m refkit.diffpair B [--pair P N] [--kicad] [--json pairs.json]` | không; `--kicad` cần `kicad-cli` | Đo cặp vi sai bằng phép kiểm của DRC KiCad, viết lại bằng Python thuần: hai net đi cặp bao nhiêu mm, khe bao nhiêu, lệch bao nhiêu. `--kicad` chạy thêm `kicad-cli pcb drc` với luật dò trên một bản sao và so hai kết quả |
| `python -m refkit.geometry B [--sheet nets.png] [--net EN --png en.png] [--overview all.png]` | không (ảnh cần Pillow) | Kiểm hình học từng net: đoạn lệch góc, mẩu vụn, track đè, đầu track lệch tâm pad, via trên hoặc sát pad, track vào pad chéo hay lệch trục; vẽ ảnh tô sáng từng net. Nhận nhiều board một lần (`"refdesigns/*/board.kicad_pcb"`) |
| `python -m refkit.mutate --pcb B --kind far_satellite --ref C1 --out X` | không | Sinh board hỏng có chủ ý (đề L4): 13 kiểu, trong đó 4 kiểu làm hỏng cách track vào pad; xem `--list` |
| `python -m refkit.measure_ref any.kicad_pcb [--link U1:J1]` | không | Đo khe hở, đường đồng, bề rộng, via, cặp vi sai trên board bất kỳ (KiCad 5–10) |
| `python -m refkit.fetch_refs [--check] [--kicad-cli …]` | không (cần git, mạng) | Tải lại 12 thiết kế ngoài đúng commit và đo lại, kể cả kiểm hình học (`geometry.json`) và cặp vi sai (`pairs.json`) |
| `python -m refkit.reference rebuild` / `check` | không | Chấm lại `refdesigns/`, sinh `NOTES.md`, `baselines.json`, bảng tổng hợp; `check` từ chối thiết kế còn lỗi hình học chặn, hoặc có `pairs.json` không khớp board hay không khớp con số DRC của KiCad |
| `python -m refkit.selftest` | không | Tự kiểm: ngôn ngữ tuyến (kể cả `z:` và cặp vi sai), phép đo cặp vi sai (so với số của KiCad, và hai board bị tách cặp có chủ ý), đọc/ghi S-expression, kiểm hình học (6 board hỏng có chủ ý, trong đó 4 kiểu vào pad sai), 9 phép đột biến cho bộ chấm |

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
| `R_GND_ZONE`, `R_GND_TIE` | 10 | có zone GND; pad GND dán không nằm trên lớp có zone phải có via trong 2 mm |
| `R_DANGLING` | −2 mỗi đầu | đầu track không chạm gì |

`metrics.geometry` trong `score.json` ghi đủ mười một phép kiểm của `refkit/geometry.py`. Chỉ `off_angle` bị trừ điểm: ở 12 board tham chiếu ngoài nó xuất hiện 1 lần trên 6750 đoạn,
còn mẩu track ngắn, track đè, đầu track lệch tâm pad, via trên hoặc sát pad có ở 6–12 trên 12 board, và track vào pad chéo hay lệch trục có ở cả 12 board ([số đo](../evidence/external/README.md)).
`metrics.pad_entry` ghi số chỗ trục track cắt mép pad cùng net và phần trăm chỗ vuông góc, đúng trục (12 board ngoài: 64.9 %). Bộ thiết kế tham chiếu thì buộc cả tám phép kiểm chặn phải bằng 0, tức là 100 %.

`metrics.diff_pairs` ghi cho từng cặp: chiều dài hai net, lệch, và phần **đi cặp** (`tight_mm`, `tight_pct`, `gap_mm`): tổng các đoạn hai net song song, cùng lớp, khe đồng–đồng ≤ 0.3 mm,
không có đồng khác chen giữa, theo đúng phép kiểm cặp vi sai của DRC KiCad (`refkit/diffpair.py`). `kicad_pair` cho biết KiCad có nhận hai tên net đó là một cặp không.
Phần đi cặp **không bị trừ điểm**: ở 9 cặp USB trên 6 board ngoài nó trải từ 7.2 đến 86.8 % (trung vị 56.2 %), nên chưa có ngưỡng nào tách được thiết kế vụng khỏi thiết kế bị linh kiện ép.

Điểm tổng = 0.45 × bố trí + 0.55 × đi dây. Trạng thái: `FAIL` · `PLACED` (chưa đi dây) · `ROUTED_UNVERIFIED` (chưa có DRC gắn với file) · `PASS`.

Mọi ngưỡng nằm trong [limits.json](limits.json), mỗi ngưỡng có trường `evidence` ghi nó được đo ở đâu. Ba ngưỡng còn là kinh nghiệm, chưa có số đo: `area_ratio`, `detour_ratio`, `ground_tie_mm`.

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
- `cap_stub_mm` (tụ treo trên nhánh cụt) mới chỉ được ghi vào `metrics`, chưa trừ điểm: chưa có ngưỡng đo từ thiết kế tham chiếu bên ngoài.
- `refkit/geometry.py` coi pad là hình chữ nhật bao (riêng `pad_entry` xét pad tròn và ô-van theo đúng hình) và không biết ý đồ: nó không phân biệt via cố ý đặt trong pad lớn với via đặt nhầm, cũng không thấy một đường đi vòng vèo mà mọi đoạn đều đúng 45°. Ảnh tô sáng từng net là để người xem nốt phần đó.
- Cặp vi sai chỉ bị trừ điểm theo lệch chiều dài. Phần chiều dài hai net đi sát nhau đã được đo (`metrics.diff_pairs`) nhưng chưa trừ điểm; trở kháng không được tính.
- Công cụ Route Differential Pair của KiCad không gọi được từ dòng lệnh hay API; cặp trong `plan.json` là hình học tương đương do người viết quyết định, kiểm lại bằng DRC của KiCad, không phải sản phẩm của công cụ đó.
- `refkit/diffpair.py` chưa xét cung tròn (KiCad ghép cung với cung đồng tâm) và coi pad là hình chữ nhật; không board nào trong bộ tham chiếu hay bằng chứng có cung trong cặp vi sai.
- 50/50 topology có thiết kế tham chiếu. Điểm của chúng (89.4–100) không chứng minh thiết kế tối ưu, chỉ chứng minh chúng qua mọi phép kiểm hiện có.
