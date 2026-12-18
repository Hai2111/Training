# Training — bộ bài test PCB placement/routing cho agent

> **Agent tự layout: bắt đầu ở [agent/BAT_DAU_O_DAY.md](agent/BAT_DAU_O_DAY.md)** — quy trình từng bước có điểm dừng và tiêu chí đạt ([agent/QUY_TRINH_AGENT.md](agent/QUY_TRINH_AGENT.md)), mẫu tham số board, sổ luật 16/12, tool và ví dụ chạy được.

Repo này là **bài test để agent luyện và tự sửa sai** trên các topology mạch nhỏ, lặp lại nhiều, xây từ các linh kiện hay gặp (USB-C, CH340C, STM8S003, ESP32-S3, AMS1117/AP2112K, AO3400A/AO3401A, SP3485, microSD, TVS/ESD, JST/header…).

```
dataset/components.json   thư viện linh kiện chuẩn hoá: footprint KiCad + map tên chân -> pad
dataset/topologies.json   50 topology (T01–T50): linh kiện, vai trò, pad đích, net, cạnh connector
tools/build_dataset.py    NGUỒN DUY NHẤT sinh 2 file JSON trên + tự kiểm tính nhất quán
tools/score.py            chấm board .kicad_pcb theo 1 topology -> report JSON có lỗi + gợi ý sửa
projects/<tên>/           dự án thật (singleRgbCtrl = board STM8 RGB USB-C cũ, giữ nguyên lịch sử)
runs/<agent>/<Txx>/       bài làm của agent (mỗi lần thử 1 thư mục) — xem mục 4
```

Không sửa tay file trong `dataset/`. Sửa `tools/build_dataset.py` rồi chạy `python tools/build_dataset.py`.

## 1. Dataset

**Linh kiện** (`components.json`): mỗi part có `cls`, `footprint` (thư viện chuẩn KiCad), `pins` (tên logic → danh sách pad). `verify: true` = pinout lấy theo datasheet phổ biến, **phải đối chiếu datasheet đúng MPN trước khi sản xuất**.

**Topology** (`topologies.json`), mỗi mục gồm:

| Trường | Ý nghĩa |
|---|---|
| `id`, `name`, `category`, `difficulty` (1–3), `intent` | định danh và mục đích mạch |
| `board` | kích thước gợi ý (mm), 2 lớp |
| `parts[]` | `ref`, `part`, `value`, `tier` (1 cơ khí · 2 MCU · 3 IC/nguồn/driver · 4 vệ tinh), `role` (`anchor`/`core`/`driver`/`bulk`/`satellite`), `target` (pad mà vệ tinh phải bám), `edge` (cạnh N/S/E/W cho connector) |
| `nets[]` | `name`, `class` (`power`/`gnd`/`signal`/`diff`/`sensitive`), `nodes` dạng `REF.PIN` |
| `checks[]` | các kiểm tra áp dụng (mục 3) |

Các khối được tái dùng nhiều lần để agent học được quy luật lặp: USB-C sink (CC 5.1k + bulk), LDO + tụ vào/ra, MCU tối thiểu (STM8/ESP32), CH340C, kênh MOSFET low-side (R nối tiếp + pulldown sát gate), SP3485, microSD, nút có RC, LED.

| Nhóm | Topology |
|---|---|
| power_input | T01–T08: USB-C sink, TVS, ESD, Schottky, P-MOS chống ngược, OR nguồn, lọc pi, header 3V3 |
| regulation | T09–T15: AMS1117, AP2112K (EN, EN RC), LED nguồn, USB-C→LDO, 2 rail |
| protection | T16–T17: R nối tiếp UART, TVS đường tín hiệu |
| mcu_core | T18–T23: STM8 tối thiểu/LED/nút, ESP32-S3 tối thiểu/USB native/UART |
| usb_uart | T24–T28: CH340C cơ bản, ESD, nối STM8, auto-program ESP32, chạy 3V3 |
| driver | T29–T37: MOSFET 1/2/3/4 kênh, flyback, buzzer NPN, 4 LED, high-side P-MOS, **T37 = singleRgbCtrl** |
| interface | T38–T45: RS485 (+TVS, +ESP32), I2C 1/2 cổng, microSD (+ESP32), SPI R nối tiếp |
| input | T46–T49: 4 nút, opto PC817, NTC→ADC, chia áp VIN→ADC |
| system | T50: logger ESP32 + RS485 + microSD + USB-C |

## 2. Bài test (level)

| Level | Agent làm | Đầu vào | Đạt khi |
|---|---|---|---|
| L0 Capture | dựng `.kicad_sch` + `.kicad_pcb` đúng topology (đúng refdes, footprint, net) | topology JSON | `score.py` không còn `REF_*`, `NET_PARITY`; ERC native = 0 |
| L1 Placement | xếp linh kiện, chưa route | board L0 | 0 `P_OVERLAP`; vệ tinh ≤ 2.5 mm pad đích và đúng phía; connector sát cạnh; ghi `ratsnest_crossings`, `hpwl_mm` |
| L2 Routing | route toàn bộ | board L1 | 0 `R_WIDTH`, 0 `R_UNROUTED`; DRC native 0 error, 0 unconnected, 0 parity |
| L3 Compact | thu nhỏ board giữ L2 | board L2 | diện tích nhỏ hơn mức gợi ý mà vẫn qua L2 |
| L4 Self-correct | nhận board hỏng (cố ý đặt sai) và tự sửa | board hỏng + report | sửa hết lỗi HARD trong ≤ 3 vòng chấm |

Luật bố trí/route lấy từ [Hai2111/LayoutRule](https://github.com/Hai2111/LayoutRule) (pin theo commit cụ thể). Repo này **không** sửa LayoutRule.

## 3. Chấm điểm (`tools/score.py`)

```
python tools/score.py --topo T31 --pcb runs/<agent>/T31/a1/board.kicad_pcb --drc runs/<agent>/T31/a1/drc.json --out runs/<agent>/T31/a1/score.json
```

| Check | Loại | Đo gì |
|---|---|---|
| `REF_MISSING/REF_EXTRA`, `NET_PARITY` | HARD | refdes và net trên PCB khớp topology |
| `P_OVERLAP` | HARD | courtyard chồng nhau |
| `P_EDGE` | SOFT | connector cách cạnh được giao > 1 mm |
| `P_SAT_DIST` | SOFT | pad cùng net của vệ tinh cách pad đích > 2.5 mm |
| `P_SAT_ANGLE` | SOFT | vệ tinh quay pad sai phía (pad cùng net không hướng về pad đích) |
| `P_CROSS`, `P_HPWL` | metric | số giao cắt ratsnest (MST, bỏ GND), tổng nửa chu vi net |
| `R_WIDTH` | HARD | track nhỏ hơn `--min-width` (mặc định 0.2 mm) |
| `R_UNROUTED` | HARD (GND: SOFT) | net còn cụm chưa nối bằng track/via |
| `DRC_NATIVE` | HARD | lỗi `error` trong JSON của `kicad-cli pcb drc --format json --schematic-parity` |

`status`: `FAIL` khi còn lỗi HARD · `PLACEMENT_ONLY` khi chưa route hoặc chưa có DRC native · `PASS` chỉ khi đã route và có DRC native sạch. `score` (0–100) chỉ để so sánh các lần thử, không thay cho `status`. Script đọc thẳng file `.kicad_pcb`; nó **không** thay được DRC của KiCad.

## 4. Quy trình agent (vòng tự sửa)

1. Chọn `Txx`, tạo `runs/<agent>/<Txx>/a1/`. Không sửa `dataset/`, `tools/`, `projects/`.
2. Làm level, lưu `board.kicad_pcb` (+ `.kicad_sch/.kicad_pro`), chạy DRC native → `drc.json`.
3. Chạy `score.py --out score.json`. Còn lỗi → đọc `violations[].fix`, sửa, lưu sang `a2/`… Không ghi đè lần thử cũ: lịch sử sai–sửa chính là dữ liệu huấn luyện.
4. Ghi `runs/<agent>/<Txx>/NOTES.md` ngắn: đã sửa gì, vì sao, lỗi nào lặp lại.
5. Mỗi agent làm trên nhánh `runs/<agent>-<yyyymmdd>`, mở PR; chỉ merge khi `score.json` khớp với file board trong PR.

## 5. Trạng thái

- Dataset tự kiểm: 50 topology, 33 linh kiện; không net hở, không pin lạ, không chập (`python tools/build_dataset.py --check`).
- `score.py` đã chạy thử trên board thật `projects/singleRgbCtrl`. Chưa có board mẫu L0 cho từng topology: việc dựng `.kicad_sch/.kicad_pcb` từ JSON là bài L0 của agent (cần KiCad 10 trên máy).
- Pinout đánh `verify: true` chưa được đối chiếu datasheet trong repo này.

## 6. Nhánh `vector/refkit-2026-12-01`

Bổ sung độc lập. Ngoài file thêm mới, nhánh này sửa đúng ba file có sẵn: `tools/build_dataset.py` và `dataset/components.json` (commit `d3ff126`: map chân của `BTN_6x6` và vỏ `MICROSD`, xem `refdesigns/PROBLEMS.md` mục A1; chủ repo cần duyệt lại), và mục 6 của `README.md` ở gốc. Không sửa `projects/`.


- [refkit/README.md](refkit/README.md): công cụ layout viết tay, hệ chấm điểm ba tầng, tự kiểm bằng đột biến.
- [refkit/AGENT_OPS.md](refkit/AGENT_OPS.md): **`refkit.ops`** — lệnh tự động cho các việc lặp lại trên bất kỳ board KiCad nào (đổ via GND, route nguồn + pour theo dòng, plane/zone, cặp vi sai từ một đường tâm, bù chiều dài bằng meander), agent chỉ viết một spec JSON nói ý đồ và đọc vài dòng tóm tắt; bảng chia việc agent/tool, schema của spec, cách đọc báo cáo, giới hạn.
- [pcbops_kit/README.md](pcbops_kit/README.md): **pcbops 0.3.0** — bản độc lập của `refkit.ops` để giao cho agent khác (không cần dataset hay `plan.json`): plane, pour nguồn theo dòng, cặp vi sai, bù chiều dài, đổ via, phép đo nguồn xung `smps` và luật khe pad tự sinh cho footprint bước nhỏ. Tự kiểm 157 phép trên corpus 50 bài 16/12 và 32/32 phản ví dụ ([TEST_REPORT](pcbops_kit/TEST_REPORT.md), [COUNTEREXAMPLES](pcbops_kit/COUNTEREXAMPLES.md)).
- [refkit/RULES.md](refkit/RULES.md): quy ước layout của bộ tham chiếu trên một trang, phát biểu bằng tham số của board. **Không phải luật đã duyệt**: luật chính thức vẫn là LayoutRule; đề xuất và ba chỗ bộ tham chiếu chưa đạt LayoutRule ở [reviews/layout_rule_proposals/](reviews/layout_rule_proposals/PR_reference-set-conventions_2026-12-14.md).
- [refkit/HAND_LAYOUT.md](refkit/HAND_LAYOUT.md): cách layout bằng tay, cú pháp `plan.json` (kể cả `z:` để track vào pad vuông góc, đúng trục, và route `"pair"` cho cặp vi sai), cách soát hình học bằng tô sáng từng net và soát track luồn qua bụng linh kiện (`python -m refkit.geometry`, `--bellies`), cách đo cặp vi sai bằng phép kiểm của DRC KiCad (`python -m refkit.diffpair`), quy ước nối đất "pad GND không đi dây: via cạnh pad + zone" cùng công cụ đo nó (`python -m refkit.ground`), luật "đổ đồng quanh một track rộng w thì khe hở bằng w" viết thành luật riêng của KiCad (`board.kicad_dru`), quy ước "dòng nguồn có thứ tự: nguồn cấp → (TVS) → pad tụ → pad tải" cùng công cụ kiểm nó trên đồ thị đồng của từng net nguồn (`python -m refkit.flow`), và quy ước "còn chỗ thì giãn ra" (track không đứng sát đồng khác net khi phía bên kia còn trống; cặp vi sai đi giữa kênh; ngay sau khi rời pad, chỉ đồng của chính linh kiện đó mới được đứng gần track hơn 0.5 mm) cùng công cụ đo nó (`python -m refkit.room`), và quy ước via khâu (via GND rải đều theo lưới 5 mm ở mọi chỗ đặt được, hàng via chắn dọc hai bên track nguồn và cặp vi sai ở chỗ đặt được, mỗi pad GND một – hai via; plan chỉ ghi luật `"stitch"`, trình biên dịch đặt via) cùng công cụ đặt và đo nó (`python -m refkit.stitch`).
- [refkit/EVALUATION.md](refkit/EVALUATION.md): đánh giá repo, lỗi của dataset và của `tools/score.py`.
- [refdesigns/CATALOG.md](refdesigns/CATALOG.md): 50 thiết kế tham chiếu đã qua DRC native của KiCad 10.0.4, mọi chỗ track vào pad đều vuông góc và đúng trục, không track nào đi giữa các pad của một linh kiện khác net, không track GND nào (mỗi pad GND dán có via hoặc chân xuyên lỗ GND trong 1.0 mm trên vùng đổ đồng), vùng đổ đồng cách mỗi track không dưới bề rộng của chính track đó, dòng nguồn đi theo thứ tự nguồn cấp → (TVS) → pad tụ → pad tải ở mọi tụ và TVS trên net nguồn, không đoạn track nào (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ, trong vùng thoát không đoạn nào đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, via GND rải đều (ở mọi chỗ đặt được một via khâu, chỗ nối hai lớp GND gần nhất cách không quá 3.6 mm; dọc track nguồn chỗ nào đặt được via chắn thì có; không pad GND nào có quá hai via), kèm bảng cặp vi sai của 12 thiết kế; [refdesigns/PROBLEMS.md](refdesigns/PROBLEMS.md): các bài toán đi dây và cách giải; [refdesigns/JOURNAL.md](refdesigns/JOURNAL.md): nhật ký tiến trình (các mốc đã làm, và từng bước của lần soát gần nhất, kể cả lần thử bị bỏ).
- [refdesigns_rulebook/README.md](refdesigns_rulebook/README.md): **bộ 50 bài dựng theo sổ luật 16/12/2026 (H01–H39, [SO_LUAT_LAYOUT_2026-12-16.md](refdesigns_rulebook/SO_LUAT_LAYOUT_2026-12-16.md)) — 50/50 ĐẠT** (KiCad DRC 0 lỗi / 0 chưa nối, 0 lỗi hình học chặn, một bề rộng trace mồi mỗi board, pour nguồn theo dòng IPC-2221 với khe = w (zone GND được miễn), không chạc 90°, không pour bị thắt, via cách mép pad >= 0,30 mm, lưới via GND 2,4 mm và hàng via bọc pour, 5/5 bộ nguồn xung đạt `refkit.smps`). Hiệu chỉnh 16/12: rút 9 bài lặp (T10, T12, T19, T20, T30, T31, T39, T42, T44 — kết quả giữ ở [refdesigns_rulebook/_retired/](refdesigns_rulebook/_retired/README.md)), thêm 9 bài T51–T59 (LDO S-1335 SOT-23-5, sạc MCP73831, 3 buck + 1 boost có vòng nóng đo được, cây nguồn buck + LDO, cảm biến LGA-12/DFN-4, bảo vệ pin SNT-6A + UDFN6). Sinh bằng `python -m refkit.rulebook --all` (KiCad python) từ plan của `refdesigns/` (hoặc `plan.json` riêng trong thư mục của bài) cộng dòng điện trong `refkit/rulebook_params.json`. Nhật ký: [refdesigns_rulebook/JOURNAL.md](refdesigns_rulebook/JOURNAL.md). `refdesigns/` giữ nguyên làm bản theo quy ước cũ (track nguồn rộng, `refkit/score.py`).
- [evidence/external/README.md](evidence/external/README.md): số đo từ CAD gốc của 12 thiết kế bên ngoài.
- [kitbench/README.md](kitbench/README.md): đo bộ đặt linh kiện tự động của pcb-agent-kit trên 50 thiết kế tham chiếu. Mỗi placement của tool và placement tay của thiết kế tham chiếu được cùng một bộ đi dây thử chấm (nối hở, via, mm dây ở B.Cu, DRC KiCad); kết quả lần đo 2026-12-08 (3290 placement) và placement tốt nhất của từng bài nằm trong `kitbench/results/2026-12-08/`.
