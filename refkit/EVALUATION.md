# Đánh giá sơ bộ repo Training (2026-12-01)

Phạm vi: `main` (f82546d) và 13 nhánh khác, đọc ngày 2026-12-01; kiểm tra sâu nhánh `restructure/topology-dataset` (430247f)
vì đó là nơi có bộ đề 50 topology. Mọi nhận định bên dưới đều có phép thử chạy được trong nhánh này; chỗ nào chỉ đọc mã sẽ ghi rõ.

## 1. Repo đang có gì

| Nhánh | Nội dung | So với main |
|---|---|---|
| `main` | Một dự án KiCad 10 (STM8 RGB USB-C V2, 24 linh kiện), 70 file, phần lớn là review, DRC, ảnh; công cụ routing dựa trên Freerouting | — |
| `restructure/topology-dataset` | Tái cấu trúc thành bộ bài test: `dataset/` (33 linh kiện, 50 topology), `tools/build_dataset.py`, `tools/score.py`, dự án cũ dời vào `projects/singleRgbCtrl/` | +2 commit |
| `agent/event-driven-layout` | Bộ điều khiển review tự động chạy theo sự kiện, 158 file | +39 commit |
| `experiment*/*`, `candidates/*`, `research/*`, `review/*`, `review-inbox/*`, `syringepump/*` | 11 nhánh thử nghiệm placement/routing từ 2026-11-15 đến 2026-11-29, 26–253 file mỗi nhánh | +2 đến +33 commit, chưa nhánh nào merge |

Điểm mạnh thật sự của repo:

- Kỷ luật bằng chứng: DRC/ERC native được lưu thành file, review ghi rõ cái gì chưa kiểm, không tự nhận "manufacturing-ready".
- Ý tưởng bộ đề lặp lại theo khối (USB-C sink, LDO, MCU tối thiểu, kênh MOSFET…) là đúng hướng để học quy luật layout.
- `tools/build_dataset.py` là nguồn duy nhất của dataset và tự kiểm được tính nhất quán nội bộ (không net hở, không pin lạ).
- Quy định "agent tự quyết định đường đi, không Freerouting" rõ ràng.

## 2. Vấn đề của dataset

| # | Vấn đề | Bằng chứng | Hệ quả |
|---|---|---|---|
| D1 | `BTN_6x6` map sai pad: `{"1": ["1","2"], "2": ["3","4"]}`, trong khi footprint `SW_SPST_TL3342` chỉ có pad `1` (×2) và `2` (×2) | Nạp footprint bằng pcbnew 10.0.4: pad `3`, `4` không tồn tại | Chân 1 của nút nối vào cả hai tiếp điểm (chập công tắc), chân 2 không nối đâu. Hỏng T20, T46 |
| D2 | `MICROSD`: 4 pad vỏ `SH` không được map; pad `10` bị gọi là `SHIELD` | Footprint `microSD_HC_Hirose_DM3AT-SF-PEJM5` có pad 1–10 và `SH` ×4 | Vỏ khe thẻ thả nổi ở T43, T44, T50. Pad 10 là gì cần đối chiếu datasheet Hirose (chưa đọc datasheet trong phiên này) |
| D3 | Kích thước board gợi ý chỉ tính theo số linh kiện | Tổng diện tích courtyard > diện tích board ở **14/50** topology; có linh kiện dài hơn cạnh board ở **11/50**; thêm **13/50** ở mức 60–100% | T01 "10×10 mm" không chứa nổi connector USB-C (courtyard 10.73 mm); mọi bài ESP32-S3 (module 18×25.5 mm) được giao board 15–30 mm. L3 "thu nhỏ dưới mức gợi ý" vô nghĩa ở các bài này |
| D4 | README nói "T37 = singleRgbCtrl" | Chấm board thật theo T37: 31 lỗi HARD (refdes và tên net khác: U1/U2 đổi vai, `PWM_R` so với `PWMR`) | Bước CI "chấm thử singleRgbCtrl" có `\|\| true` nên không bao giờ báo |
| D5 | Rail ra không đi đâu | T09–T12, T14: `+3V3` chỉ nối chân VOUT với tụ ra | Bài LDO không có tải lẫn connector ra: không chấm được đường dòng ra |
| D6 | Không có dòng, áp, tần số | `nets[].class` suy từ tên net | Không tính được bề rộng track nguồn hay nhiệt; `sensitive`/`diff` chỉ là nhãn |
| D7 | `checks` liệt kê `R_VIA` | `tools/score.py` không có vi phạm `R_VIA`, chỉ có số đếm | Tên check không có thật |
| D8 | Chưa có lời giải mẫu cho topology nào | README mục 5 | Bộ chấm chưa từng được thử trên một board biết chắc là đúng |

Danh sách D3 đầy đủ: diện tích courtyard vượt board ở T01, T09, T21, T22, T23, T24, T27, T34, T40, T42, T44, T45, T49, T50.
D1 và D2 **đã được sửa trên nhánh này** (commit `d3ff126`, sửa `tools/build_dataset.py` rồi sinh lại `dataset/components.json`) vì không sửa thì 11 topology không đi dây được. Đây là thay đổi vào dataset của chủ repo, cần duyệt lại; pad 10 của khe thẻ được nối vào `SHIELD` mà chưa đối chiếu datasheet Hirose. D3–D5 vẫn là đề xuất.

## 3. Vấn đề của `tools/score.py`

Mỗi dòng đã được chạy thử; cột "Phép thử" nói cách lặp lại.

| # | Vấn đề | Phép thử | Kết quả đo |
|---|---|---|---|
| S1 | Regex courtyard không bao giờ khớp định dạng KiCad 8–10 (dừng trước `(layer "F.CrtYd")`), nên rơi về hộp bao **tâm pad** | So `bb` của J1 trên T10: bộ chấm cũ `(1.9, 2.55, 1.9, 5.09)`, courtyard thật `(0.13, 0.78, 3.67, 6.87)` | Hộp của header rộng 0 mm. `P_EDGE` báo ở **8/8** thiết kế tham chiếu dù connector sát cạnh; `P_OVERLAP` chỉ bắt khi tâm pad lồng nhau |
| S2 | `R_UNROUTED` báo sai | Chấm 8 board đã qua DRC native (0 lỗi, 0 chưa nối) | Báo chưa nối ở **7/8**, trong đó **4/8 thành FAIL** (T01, T14, T18, T38). Nguyên nhân: không nhận nối chữ T, coi pad là hình tròn, bỏ qua zone và lớp |
| S3 | PASS khi DRC còn `unconnected_items` | Đưa DRC có 1 unconnected, 0 violation | `PASS 97.0`. README yêu cầu L2 "0 unconnected" |
| S4 | `NET_PARITY` không bắt board không gán net, không bắt hai net bị chập | Xoá mọi `(net …)` khỏi board T10 | `PLACEMENT_ONLY 97.0`, không có `NET_PARITY` |
| S5 | DRC không gắn với file board | Xoá zone GND rồi đưa lại `drc.json` cũ | `PASS`: board mất mặt GND vẫn qua |
| S6 | Tên net có dấu ngoặc bị cắt (`Net-(J1-CC2)`), net dạng số của KiCad ≤ 9 không được dịch | Đọc 3 board ngoài | KiCad 10: 9/19 net của track khớp pad; KiCad 6: 0/56; KiCad 5: đọc được 0 footprint |
| S7 | Điểm = 100 − 5·vệ tinh − 3·cạnh − 2·giao cắt | Đọc mã | Lỗi HARD và mọi chất lượng đi dây không ảnh hưởng điểm: xoá hẳn một linh kiện vẫn được 97 điểm |
| S8 | Một ngưỡng 2.5 mm tâm–tâm cho mọi vệ tinh | Đo 12 board ngoài (`evidence/external/README.md`) | 12/14 điện trở CC thật vượt 2.5 mm; tụ decoupling thật lại sát hơn nhiều (khe 0.0–1.5 mm) |

## 4. Vấn đề về quy trình

- Trên `main`, `AGENTS.md` cấm Freerouting ở mọi bước, còn `CLAUDE.md` vẫn hướng dẫn chạy `route_controller.py --jar <freerouting.jar>`. Hai file chỉ dẫn mâu thuẫn nhau.
- 11 nhánh thử nghiệm sống song song (cùng `agent/event-driven-layout` lệch `main` 39 commit), không nhánh nào hội tụ về `main`. README của `main` mô tả một trạng thái mà nhánh tái cấu trúc đã bỏ.
- Bằng chứng DRC trong repo không ghi mã băm của board đã kiểm, nên không chứng minh được nó thuộc về file nào.
- Chưa có schematic cho bất kỳ topology nào, nên L0 và `--schematic-parity` chưa chạy được.

## 5. Nhánh này bổ sung gì

| Thành phần | Nội dung | Trạng thái |
|---|---|---|
| `refkit/` | Bộ đọc `.kicad_pcb` thuần Python (KiCad 5–10), bộ chấm ba tầng, ngôn ngữ layout viết tay và trình biên dịch, chạy DRC có gắn SHA256, sinh board hỏng cho L4, kiểm hình học, cách track vào pad và tô sáng từng net (`refkit/geometry.py`), cặp vi sai viết bằng một đường tâm và đo bằng phép kiểm của DRC KiCad (`refkit/diffpair.py`), cách pad GND nối đất đo trên đa giác fill của zone (`refkit/ground.py`), thứ tự dòng nguồn nguồn cấp → (TVS) → pad tụ → pad tải trên đồ thị đồng của từng net nguồn (`refkit/flow.py`), chỗ trống quanh từng track: có đứng sát đồng khác net trong khi phía bên kia còn chỗ không (`refkit/room.py`), via khâu và hàng via chắn: via GND có rải đều không, track nguồn và cặp vi sai có via GND đi kèm hai bên không, mỗi pad GND có mấy via; cũng là đoạn mã mà trình biên dịch dùng để đặt các via đó (`refkit/stitch.py`), tự kiểm bằng đột biến | 9/9 phép đột biến của bộ chấm, 8/8 board hỏng hình học (4 kiểu vào pad sai, 2 kiểu track luồn qua bụng linh kiện), 5/5 board hỏng về nối đất (xoá via, xoá tiếp via, đi dây GND, nới track mà không fill lại, dời via GND vào sát track rộng) 2/2 board bị vẽ thêm một đường đi tắt qua pad tụ, qua pad TVS, 1/1 board bị đẩy một làn track sát làn bên cạnh (khe 0.2 mm, DRC vẫn sạch) 1/1 board bị thêm một via GND cách 0.3 mm cạnh đoạn track vừa rời pad, và 4/4 board hỏng về via khâu (mất một via khâu, mất một via chắn, pad GND có ba via, hai via GND cách nhau 1 mm; cả bốn vẫn sạch DRC) bị bắt đúng lỗi; bỏ hết via khâu của một thiết kế rồi tính lại thì ra đúng các via trong file board; phép đo chỗ trống cho cùng kết quả khi track trong file bị xáo thứ tự và đảo chiều, và bộ tham chiếu vẫn không có đoạn nào khi đo lại với bước lấy mẫu 0.05 mm thay cho 0.2 mm; phép đo cặp vi sai khớp `kicad-cli pcb drc` ở 19/19 cặp (8 tham chiếu, 11 ngoài); `python -m refkit.selftest` |
| `evidence/external/` | Số đo trên CAD gốc của 12 thiết kế bên ngoài, ghim commit, đo lại được; 14 cặp vi sai trên 9 board (`pairs.json`); 338 pad GND dán trên 12 board, khe giữa đồng đổ và track theo bề rộng track ở 9 board, độ phủ của đồng đổ lên 673 lượt via GND × lớp (`ground.json`); 75 cặp tụ decoupling–chân nguồn IC trên 10 board: pad tụ có chặn mọi đường đồng tới chân không (`flow.json`); 8135.4 mm track ngoài vùng thoát trên 12 board: 29.4 % đứng sát đồng khác net trong khi phía bên kia còn chỗ; 2759.8 mm trong vùng thoát: 15.9 % đứng sát đồng của linh kiện khác (`room.json`); 316 via GND và 159 chân xuyên lỗ GND trên 197.4 cm²: từng board 0.33–11.7 via/cm² (giữa 1.69), 16.4–76.0 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm (giữa 44.95 %), 29.4 % chiều dài hai bên track nguồn và cặp vi sai có chỗ nối đất cùng bên trong 2.5 mm, 9 trong 338 pad GND dán có từ ba via, 60 cặp via GND cách nhau dưới 1.6 mm (`stitch.json`) | `python -m refkit.fetch_refs --check` khớp 12/12 |
| `refdesigns/` | 50 thiết kế tham chiếu viết tay, một cho mỗi topology; danh sách ở `refdesigns/CATALOG.md`, cách giải ở `refdesigns/PROBLEMS.md` | 50/50 DRC native KiCad 10.0.4: 0 lỗi, 0 chưa nối; 50/50 không còn lỗi hình học chặn, 1262/1262 chỗ track cắt mép pad là vuông góc và đúng trục, không track nào đi qua bụng một linh kiện khác net (trước lần soát thứ năm: 45 chỗ ở 19 thiết kế) (`python -m refkit.geometry "refdesigns/*/board.kicad_pcb"`); cặp USB đi cặp 28.8–65.6 % chiều dài ở 6 thiết kế nối tới CH340C; 0 đoạn track GND, 388/388 pad GND dán có via hoặc chân xuyên lỗ GND nhìn thẳng tới được trong 1.0 mm (`python -m refkit.ground <board> --house`); đồng đổ cách mỗi track không dưới bề rộng của chính track đó (720 đoạn track rộng hơn 0.25 mm ở 48 thiết kế; trước lần soát thứ sáu 634 đoạn có đồng đổ đứng cách 0.25 mm) và phủ kín cả 771 via GND (`--pour`; KiCad fill và DRC theo `board.kicad_dru`); mặt GND B.Cu liền một khối ở 50/50, đồng đổ F.Cu bị track cắt thành 2–8 đảo ở 14 thiết kế, đảo nào có pad cũng có via (`--islands`); dòng nguồn có thứ tự nguồn cấp → (TVS) → pad tụ → pad tải ở cả 95 tụ, 10 TVS và 3 chân nguồn IC ESD trên net nguồn, 145/145 cặp linh kiện–pad phía sau (trước lần soát thứ bảy: 24 linh kiện đứng sai ở 14 thiết kế) (`python -m refkit.flow --topo Txx --pcb <board> --house`); ngoài vùng thoát 1.5 mm quanh pad của nó, không đoạn track nào đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ, cặp USB đi giữa kênh dưới thân CH340C (trước lần soát thứ tám: 392.7 mm trong 1601.7 mm, 161 đoạn ở 20 thiết kế); trong vùng thoát, không đoạn track nào đứng cách đồng của linh kiện khác dưới 0.5 mm (trước: 82.1 mm, 71 đoạn ở 24 thiết kế) (`python -m refkit.room <board> --topo Txx --house`); via GND rải đều: ở mọi chỗ đặt được một via khâu (3703.8 mm², 16.5 % diện tích board) chỗ nối hai lớp GND gần nhất cách không quá 3.6 mm, dọc hai bên track nguồn và cặp vi sai chỗ nào đặt được via chắn (517.0 mm trong 3876.4 mm) thì có một chỗ nối đất cùng bên trong 2.5 mm, không pad GND nào có quá hai via, không cặp via GND nào dồn cụm; 771 via GND = 295 cạnh pad + 233 via chắn + 243 via khâu (trước lần soát thứ chín: 297 via, đều cạnh pad; 2570.1 mm² còn hở ở cả 50 thiết kế, 456.5 mm thiếu via chắn ở 40 thiết kế; cặp USB vẫn không có via chắn nào vì không có chỗ) (`python -m refkit.stitch <board> --topo Txx --house`) |
| `.github/workflows/refkit.yml` | CI chạy tự kiểm, chấm lại thiết kế tham chiếu (kể cả quy ước nối đất, khe đồng đổ, thứ tự dòng nguồn, chỗ trống quanh track và via khâu) và kiểm hình học từng net | đã chạy trên GitHub (ubuntu, Python 3.12); đạt ở commit `c984a65` (via khâu và hàng via chắn), `533a3c0` (chỗ trống quanh track, đợt hai: trong vùng thoát), `b5530e0` (đợt một), `feb8c4c` (thứ tự dòng nguồn), `ddfb9ce` (khe đồng đổ bằng bề rộng track), `5f576f2` (không track qua bụng linh kiện) và các commit trước của nhánh |

Ngoài file thêm mới, nhánh này sửa đúng ba file có sẵn: `tools/build_dataset.py` và `dataset/components.json` (commit `d3ff126`: map chân của `BTN_6x6` và vỏ `MICROSD`, xem `refdesigns/PROBLEMS.md` mục A1; chủ repo cần duyệt lại), và mục 6 của `README.md` ở gốc. Không sửa `projects/`.

## 6. Chưa làm, và nên làm tiếp theo thứ tự này

1. Chủ repo duyệt lại phần sửa D1, D2 đã làm trên nhánh này, và quyết định D3 (kích thước board tính từ courtyard) trong `tools/build_dataset.py`.
2. Cả 50 topology đã có thiết kế tham chiếu. Việc còn lại là kiểm các mục `unverified` (đồng dưới connector USB-C và khe thẻ, anten, nhiệt, dòng tải) với datasheet và phép đo.
3. Sinh `.kicad_sch` từ topology để chạy ERC và `--schematic-parity` (L0).
4. Thêm dòng tải vào topology để chấm bề rộng track theo dòng thay cho ngưỡng cố định 0.4 mm.
5. Đối chiếu pinout `verify: true` với datasheet đúng MPN. Phiên này chưa đọc datasheet nào.
6. Thống nhất `AGENTS.md`/`CLAUDE.md` trên `main` và quyết định nhánh nào là hiện hành.
7. Quyết định có trừ điểm cặp vi sai không đi sát nhau hay không (hiện chỉ ghi vào `metrics.diff_pairs`), và có đổi tên `RS485_A`/`RS485_B` thành tên KiCad nhận là cặp vi sai hay không (`refdesigns/PROBLEMS.md` mục F).
8. Quy ước "pad GND không đi dây" hiện chỉ áp cho `refdesigns/`. Chủ repo quyết: giữ ngưỡng 1.0 mm (tự chọn, không lấy từ chuẩn nào) hay đổi; có đưa nó thành luật trừ điểm cho bài làm của agent không
   (số đo ở 12 board ngoài nói không nên: 77.9 % pad GND trên vùng đổ đồng vẫn có track); và giữ zone nối đặc hay đổi sang nan nhiệt cho board hàn tay (`refdesigns/PROBLEMS.md` mục G).
9. Luật "đổ đồng quanh một track rộng w thì khe hở bằng w" (`refdesigns/PROBLEMS.md` mục I) đang áp cho **mọi track rộng hơn 0.25 mm, trên cả hai lớp, và chỉ cho track**. Chủ repo quyết bốn điều:
   chỉ áp cho net nguồn hay giữ như hiện nay (cặp RS-485 rộng 0.3 mm ở bốn thiết kế đang bị tính, và các net tải LOADn, LED_x mang lớp `signal` trong dataset); pad và via của net nguồn có phải theo cùng khe hở không
   (hiện giữ 0.25 mm); có áp trên B.Cu không (khe trong mặt GND dưới một track nguồn B.Cu rộng ra từ w + 0.5 lên 3w, 81 mm ở 9 thiết kế); và có đưa thành luật trừ điểm cho bài làm của agent không
   (số đo ở board ngoài nói không nên: 24.4 % chiều dài track rộng từ 0.4 mm có khe như vậy, không board nào giữ được ở mọi đoạn).
10. Quy ước "dòng nguồn có thứ tự: nguồn cấp → (TVS) → pad tụ → pad tải" (`refdesigns/PROBLEMS.md` mục J) là cách nhánh này đọc hai câu của chủ repo, và hiện chỉ áp cho `refdesigns/`. Chủ repo quyết năm điều:
    phạm vi (hiện chỉ xét net lớp `power` của dataset: V3 của CH340C và VCAP của STM8 mang lớp `signal`/`sensitive` nên không xét); TVS phải đứng **nối tiếp trên đường đồng** (track đi xuyên pad cathode, như hiện nay) hay chỉ cần đứng trước tụ bulk;
    chân nguồn của IC chống ESD (USBLC6 chân 5, pad cụt) được phép rẽ ra trước mọi linh kiện khác hay không; tụ bulk và tụ ra của LDO phải đứng trước **mọi** tải của net (hiện nay) hay chỉ trước tải gần nó;
    và có đưa thành luật trừ điểm cho bài làm của agent không (số đo ở board ngoài nói không nên: trong 47 cặp tụ–chân nguồn IC đi bằng track, chỉ 13 cặp, 27.7 %, có pad tụ chặn mọi đường tới chân).
    Ba chỗ nhánh này đã trả giá để giữ quy ước, cần chủ repo xem lại: +5V của T25 và T26 đi vòng theo mép board trên một lớp (43.3 mm và 54.6 mm từ pad VBUS tới chân nguồn xa nhất, không via) thay vì nhảy lớp;
    nhánh +5V sang MCU của T37 nhảy 5.2 mm qua B.Cu dưới hai đường UART (2 via nguồn; 3.7 mm trước lần soát thứ tám); tụ ra của AMS1117 ở T22 và T50 đứng dưới tab, cách chân VOUT 4.6 mm theo đồng (`R_DECOUPLE_PATH` trừ điểm).
11. Quy ước "còn chỗ thì giãn ra" (`refdesigns/PROBLEMS.md` mục K) là cách nhánh này đọc một câu của chủ repo về T37 ("còn nhiều không gian nhưng lại xếp sát vào nhau"), và hiện chỉ áp cho `refdesigns/`. Chủ repo quyết bảy điều:
    khe 0.5 mm (hai lần bề rộng track tín hiệu 0.25 mm) hay một con số khác, ví dụ "3W" tính tâm–tâm; vùng thoát 1.5 mm quanh pad cùng net, nơi chỉ đồng của chính linh kiện track đang rời mới được đứng gần hơn 0.5 mm
    (đợt hai của lần soát thứ tám thêm phép đo này vì đợt một bỏ sót chỗ hai đường UART chụm lại trước chân STM8 của T37; phần còn được miễn hiện là 2.3 mm ở 4 thiết kế);
    trong vùng thoát có cho phép "đứng giữa hành lang" như ở ngoài không (hiện không: T46 phải nới bước nút từ 9.3 lên 9.6 mm, T49 nới hành lang giữa hai hàng tụ); có tính track nguồn và mép board như hiện nay không
    (mép track cách mép board 0.75 mm: 6 board phải nới 0.25–0.5 mm vì điều này); "đứng giữa hành lang" ở ngoài vùng thoát có được coi là đạt khi hành lang hẹp hơn 1.25 mm không (hiện còn 6.4 mm ở 5 thiết kế);
    khi không còn chỗ thì nới board (như đã làm: 16 board, tổng diện tích +1.6 %; T27 và T46 rộng thêm 1.35 mm) hay chấp nhận ép;
    và có đưa thành luật trừ điểm cho bài làm của agent không (số đo ở board ngoài nói không nên: 29.4 % chiều dài track ngoài vùng thoát bị ép theo cùng phép đo, từng board 0.0–44.0 %; trong vùng thoát 15.9 % bị chèn, từng board 0.0–45.5 %;
    trên phần cặp vi sai đang đi cặp, 58.9 % chiều dài có đồng khác net trong 0.5 mm).
    Bốn chỗ nhánh này đã trả giá để giữ quy ước, cần chủ repo xem lại: connector USB-C của bốn thiết kế có CH340C đứng lệch 0.5 mm so với chip để cặp D+/D- đi giữa kênh dưới thân chip (đoạn nối V3–VCC của T27 dài 12.6 mm trên B.Cu, via đầu nằm ngoài chip);
    khối khe thẻ của T44 và T50 lùi xuống 0.65 và 0.5 mm để đường CD và thanh +3V3 cách nhau 0.5 mm; R kéo NRST của T26 và T37 đứng cách chân NRST 2.8–2.9 mm (trước 1.37 mm) để vùng trước chân UART trống;
    pull-up SCL của T41 treo phía dưới đường SCL, cấp +3V3 bằng 10.6 mm B.Cu (trước 7.3 mm).
12. Quy ước "via khâu rải đều, hàng via chắn dọc track nguồn, mỗi pad GND một – hai via" (`refdesigns/PROBLEMS.md` mục L) là cách nhánh này đọc một câu của chủ repo
    ("hàng chắn thì giữ nhưng mà giãn khoảng cách ra, tương tự line nguồn cũng nên bọc via nếu có thể, và dải via đều trên toàn board, gần mỗi pad gnd chỉ cần 1 - 2 via là đủ"), và hiện chỉ áp cho `refdesigns/`. Chủ repo quyết tám điều:
    "hàng chắn" trong câu đó là hàng nào (trước lần soát thứ chín bộ này không có hàng via chắn nào đặt có chủ ý; thứ duy nhất giống một hàng là cột bốn via GND của LED ở T35, nay là hai via cách nhau 3.0 mm);
    bước lưới 5 mm và tầm 3.6 mm, hay thưa hơn (số via GND đã tăng từ 297 lên 771, tức 3.41 via/cm² ở thiết kế đứng giữa so với 1.69 ở 12 board ngoài);
    via chắn cùng một bên track cách nhau cỡ 2.5–5 mm hay một bước khác; hai via GND không cùng một pad cách nhau từ 1.6 mm hay một con số khác;
    có cho via khâu đứng dưới thân linh kiện không (hiện không: chỉ 16.5 % diện tích board là chỗ đặt được, và ở thiết kế đứng giữa 12.35 % diện tích board vẫn xa mọi chỗ nối đất hơn 3.6 mm);
    có nhận khe via – track 0.2–0.25 mm và via dưới thân CH340C để cặp USB có via chắn không (hiện khe là 0.5 mm, nên dọc cặp vi sai chỉ 1.1 % chiều dài đặt được via: 4 via chắn cạnh cặp RS-485, không via nào cạnh cặp USB);
    hàng chắn áp cho net lớp nguồn và lớp cặp vi sai như hiện nay, hay thêm các net tải (LOADn, LED_x mang lớp `signal` trong dataset);
    và có đưa thành luật trừ điểm cho bài làm của agent không (số đo ở board ngoài nói không nên: ở board đứng giữa 44.95 % diện tích xa mọi chỗ nối đất hơn 3.6 mm, chỉ 29.4 % chiều dài hai bên track nguồn và cặp vi sai có chỗ nối đất cùng bên).
    Ba điều nhánh này đã đổi để giữ quy ước, cần chủ repo xem lại: `plan.json` không ghi toạ độ từng via khâu mà ghi luật (`"stitch"`), trình biên dịch đặt via theo luật; bốn cathode LED của T35 dùng chung hai via thay cho bốn;
    via của tụ 10u ở T43 lên phía trên pad, cách mép pad 0.69 mm (trước 0.15 mm).

## 7. Tình trạng ngày 12/12/2026 và việc cần chủ repo quyết

Mục 6 ghi đầy đủ từng quy ước và cái giá đã trả. Mục này là bản đọc nhanh: repo đang ở đâu, và chín câu hỏi mà chỉ chủ repo trả lời được.

### Đang ở đâu

Cập nhật 14/12.

- Nhánh `vector/refkit-2026-12-01` đã vào `main` ngày 13/12 (pull request #7, kèm #5); `main` có CI và CI đạt.
- **Bộ tham chiếu được làm mà không đối chiếu LayoutRule**, dù `README.md` ghi luật lấy từ đó. Đối chiếu lần đầu ngày 14/12 với LayoutRule `main` `ddb8127`: 50 board chưa đạt ba quy định đã có
  (một bề rộng trace cho cả board: 44 board có hơn một bề rộng; via cách pad 0.3 mm: 215 trong 803 via; chạc ba không có góc 90°: 65 chỗ ở 29 board).
  Các quy ước của nhánh này vì thế chỉ là **đề xuất**, ghi ở [reviews/layout_rule_proposals/PR_reference-set-conventions_2026-12-14.md](../reviews/layout_rule_proposals/PR_reference-set-conventions_2026-12-14.md).
- Repo công khai và không có file giấy phép.
- 50 / 50 thiết kế tham chiếu qua DRC của KiCad và qua mọi phép kiểm của nhánh.
- Chưa board nào được gia công hay đo điện. 60 mục còn nằm trong `unverified` của các `plan.json`: đồng dưới thân connector USB-C chưa đối chiếu bản vẽ của hãng (14 thiết kế), anten của module chưa đo (9), nhiệt của AMS1117 chưa tính (6), dòng tải, vùng cấm đồng của khe thẻ.
- Các ngưỡng 0.5 mm, 0.3 mm, 1.0 mm, 1.6 mm, 3.6 mm là quy ước đo trên chính 50 board này. Bộ tham chiếu đạt chúng vì nó được vẽ lại cho tới khi đạt; điều đó không chứng minh các ngưỡng là đúng.
- Bộ tham chiếu chỉ có board hai lớp, nhiều nhất 24 linh kiện, và chỉ phủ các họ linh kiện có trong 50 topology của dataset.

### Chín câu hỏi

| # | Câu hỏi | Hiện trạng | Nếu để nguyên |
|---|---|---|---|
| 1 | Năm chỗ bộ tham chiếu và LayoutRule đụng nhau (một bề rộng trace, via cách pad, chạc ba 90°, via khâu theo lưới, điểm tổng): theo bên nào? | chưa phân xử; đề xuất ở `reviews/layout_rule_proposals/` | 50 board không dùng làm tham chiếu theo LayoutRule được; hai bộ quy định cùng tồn tại |
| 2 | Giấy phép nào, hay chuyển repo về riêng tư? | công khai, không giấy phép | người ngoài không có quyền dùng lại; ý định của chủ repo không rõ |
| 3 | Có duyệt phần sửa dataset không (map chân `BTN_6x6`, vỏ `MICROSD`), và kích thước board tính theo cách nào? | hai chỗ sửa đã nằm trên nhánh, chờ duyệt; kích thước board chưa quyết (mục 6, điều 1) | 50 thiết kế dựng trên map chân đã sửa; bỏ phần sửa thì phải dựng lại các thiết kế có nút và khe thẻ |
| 4 | Pad GND nối đặc vào vùng đổ đồng, hay nan nhiệt? | cả 100 zone GND nối đặc (mục 6, điều 8) | tốt về điện; rủi ro linh kiện nhỏ dựng đứng khi hàn lò và khó sửa tay chưa được đánh giá |
| 5 | Có viết luật cho những chỗ [RULES.md](RULES.md) mục 7 ghi "chưa có luật" không (bó nhiều làn rời hàng chân bước nhỏ, pad GND mà đồng đổ không tới, via trong pad tản nhiệt, board nhiều lớp)? | chưa có luật, chưa có thiết kế tham chiếu nào làm bằng chứng | luật hiện có im lặng ở những chỗ đó; mỗi agent tự xử một kiểu |
| 6 | Giữ mức chặn khe 0.3 mm mỗi bên, hay nâng lên 0.5 mm? | 0.3 mm, lấy từ chỗ hẹp nhất đang có (T27); 37 chỗ ở mức 0.3–0.5 mm chưa soát | mức chặn mang tính tiền lệ, không mang tính tiêu chuẩn |
| 7 | Các quy ước `--house` (pad GND không đi dây, khe đồng đổ bằng bề rộng track, thứ tự dòng nguồn, còn chỗ thì giãn ra, via khâu) có thành luật trừ điểm cho bài làm của agent không? | chỉ bắt buộc với `refdesigns/` (mục 6, điều 8–12) | agent có thể đạt điểm cao mà không theo quy ước nào trong số đó; số đo ở 12 board ngoài nói không nên trừ điểm |
| 8 | Có mở rộng dataset sang những họ linh kiện mới không, và họ nào trước? | 50 topology, không đổi từ khi lập | linh kiện ngoài các họ hiện có chỉ được `refkit.pick` liệt kê là không có tham chiếu |
| 9 | Ai kiểm các mục `unverified` với datasheet, và có làm một board thật để đo không? | 60 mục, chưa mục nào được kiểm (mục 6, điều 2 và 5) | bộ tham chiếu vẫn là "đạt mọi phép kiểm hình học", chưa phải "đã chứng minh chạy được" |
