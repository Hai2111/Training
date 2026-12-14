# Đề xuất cho LayoutRule: quy ước hình học của bộ thiết kế tham chiếu

| | |
|---|---|
| Trạng thái | **PROPOSED**. Chưa được owner duyệt. Không có gì trong file này là luật đã chốt |
| Ngày | 2026-12-14 |
| Người đề xuất | agent Vector (nhánh `vector/refkit-2026-12-01` của Training) |
| Việc cần owner làm | phân xử năm chỗ ở mục 4, rồi duyệt, sửa hoặc bác từng quy ước ở mục 3 |

File này làm theo `GOVERNANCE.md` của LayoutRule: Training chỉ giữ bài thử, số đo và **đề xuất**; luật chính thức nằm ở LayoutRule và chỉ đổi khi owner duyệt. Không file nào của LayoutRule bị sửa.

## 1. Nguồn gốc

- Repo đề xuất: `Hai2111/Training`, nhánh `vector/refkit-2026-12-01`, commit chứa file này. `main` của Training lúc viết: `02a6944`.
- Luật đã đối chiếu: `Hai2111/LayoutRule`, nhánh `main`, commit `ddb812778b129ea99e9eaca25ee6be35bfb32d12` (2026-11-29): `LAYOUT_RULES.md`, `POWER_ROUTING.md`, `GOVERNANCE.md`, `rules/owner_decisions.json`.
  Nhánh `integrate/all-branches-20261211` của LayoutRule có sửa các file đó nhưng chưa vào `main`, nên chưa được xét.
- Board làm bằng chứng: 50 board `refdesigns/*/board.kicad_pcb` (SHA256 từng board nằm trong `drc.meta.json` cạnh nó) và 12 board ngoài ghim commit ở `evidence/external/sources.json`.
- Thiếu sót của người đề xuất: 50 board và các quy ước dưới đây được làm từ 01/12 đến 12/12 **mà không đối chiếu LayoutRule**, dù `README.md` của Training ghi luật lấy từ đó. Mục 2 là kết quả của lần đối chiếu đầu tiên.

## 2. Bộ tham chiếu chưa đạt ba quy định đã có của LayoutRule

Đo trên 50 board bằng trình đọc `.kicad_pcb` của `refkit` (Python thuần), ngày 14/12.

| Quy định của LayoutRule | Nguồn | Đo được trên 50 board | Kết luận |
|---|---|---|---|
| Một bề rộng trace cho cả board; dòng lớn đi bằng đồng đổ dọc theo trace | `POWER_ROUTING.md` luật 1 và 3, `OVR-20261129-POWER-ROUTING` | 44 board dùng hơn một bề rộng (nhiều nhất 7 bề rộng trên một board); dòng lớn đi bằng track rộng 0.4–0.8 mm, không có vùng đổ đồng nào cho net nguồn | **không đạt** |
| Via cách mọi pad ít nhất 0.3 mm, kể cả pad cùng net | `POWER_ROUTING.md` luật 5 | 215 trong 803 via đứng cách một pad dưới 0.3 mm, ở 45 board; không via nào dưới 0.1 mm | **không đạt** |
| Chạc T không có góc 90° | `POWER_ROUTING.md` luật 2 | 65 chạc ba nằm ngoài pad và via có một góc 90° giữa hai nhánh, ở 29 board; 1 chạc không có góc 90° | **không đạt** |
| Mọi đoạn theo bội số 45°, chỗ gấp khúc là 135°, không dùng cung tròn | `POWER_ROUTING.md` luật 2, R09 | 947 chỗ gấp khúc đều ở 135°; 0 chỗ 90°; 0 đoạn lệch góc; 0 cung tròn | đạt |
| Vùng đổ đồng nối pad đặc | `POWER_ROUTING.md` luật 4 | cả 100 vùng đổ GND nối đặc | đạt (với vùng GND; bộ này không có vùng đổ nguồn) |
| Qua DRC của KiCad, không net hở | R01, G05 | 50 / 50 | đạt |

Ba dòng "không đạt" nghĩa là: 50 board này **chưa phải** thiết kế tham chiếu theo LayoutRule hiện hành. Chúng vẫn là bằng chứng hợp lệ cho các quy ước ở mục 3, trong đúng phạm vi đã đo.

## 3. Tám quy ước đề xuất

Mỗi quy ước phát biểu bằng tham số của board, không bằng tên một board hay một linh kiện: c là khe DRC nhỏ nhất, w là bề rộng track đang xét, s là khoảng giãn (bộ tham chiếu dùng 0.5 mm), m là chỗ còn lại tối thiểu mỗi bên trong một khe (0.3 mm), e là vùng thoát (1.5 mm).
"Board ngoài" là 12 board ở `evidence/external/`. Cột cuối là phản ví dụ: con số cho thấy board thật có giữ quy ước đó hay không.

| ID | Quy ước | Từ đâu ra | Quan hệ với luật hiện có | 50 board | Board ngoài (phản ví dụ) | Lệnh kiểm |
|---|---|---|---|---|---|---|
| C1 | Track vào pad vuông góc với mép pad và đúng trục pad; đầu track ở tâm pad | owner, 02/12: "trace đi vào pad quá tệ" | chưa có luật nào nói | 1262 / 1262 chỗ đạt | 64.9 % của 2072 chỗ đạt | `python -m refkit.geometry B` |
| C2 | Không track hay via khác net đi qua vùng giữa các pad dán của một linh kiện, trên lớp có pad | owner, 03/12: "không biết phân tách các linh kiện ra mà đi đi vào giữa bụng" | chưa có; gần P11 (tránh bố trí quá dày) | 0 chỗ | 32 trong 324 linh kiện hai pad (9.9 %) có track khác net đi giữa hai pad | `refkit.geometry --bellies` |
| C3 | Track chỉ đi qua khe g giữa pad của hai linh kiện khi g ≥ w + 2m; nên g ≥ w + 2s. Khe từ w + 2m tới w + 2s chỉ dành cho track đang rời một trong hai linh kiện đó | owner, 12/12: hỏi cách tránh "trace đi giữa 2 pad hẹp" | chưa có; R13 chỉ đòi đạt DRC | 548 chỗ: 0 chỗ dưới m; 37 chỗ từ m tới s, cả 37 là track đang rời một trong hai linh kiện | 57 chỗ dưới m ở 6 board; 26 chỗ từ m tới s mà track không thuộc linh kiện nào trong hai | `python -m refkit.gaps B` |
| C4 | Còn chỗ thì giãn ra: ngoài vùng thoát e, track cách đồng khác net ít nhất s; trong vùng thoát chỉ đồng của chính linh kiện đang rời mới được gần hơn | owner, 03/12: "còn nhiều không gian nhưng lại xếp sát vào nhau" | làm cụ thể R10 (hạn chế chạy song song sát) | 0 mm track vi phạm | 29.4 % chiều dài track ngoài vùng thoát vi phạm | `python -m refkit.room B --house` |
| C5 | Pad GND không đi dây: mỗi pad một – hai via đứng cạnh, nối qua vùng đổ đồng | owner, 03/12: "pad gnd thì không cần phải tracing đâu cứ đặt via gần và pour zone là được"; 04/12: "gần mỗi pad gnd chỉ cần 1 - 2 via là đủ" | chưa có; **đụng `POWER_ROUTING.md` luật 5** (mục 4, điều 2) | 0 đoạn track GND trên 388 pad | 77.9 % pad GND nằm trên vùng đổ đồng vẫn có track | `python -m refkit.ground B --pads --house` |
| C6 | Vùng đổ đồng cách một track rộng w ít nhất w | owner, 03/12: "nếu pour zone cho trace nguồn với độ rộng w thì clearance phải bằng với w" | **có thể đã đọc sai câu của owner** (mục 4, điều 1) | 0 đoạn vi phạm | chỉ 24.4 % chiều dài track rộng từ 0.4 mm có khe như vậy | `python -m refkit.ground B --pour --house` |
| C7 | Dòng nguồn có thứ tự: nguồn cấp → linh kiện bảo vệ → pad tụ bulk → chia nhánh → pad tụ decoupling → chân tải; track đi xuyên qua pad | owner, 03/12: "dòng chảy có thứ tự từ nguồn cấp -> vào tụ -> pad tải" | làm cụ thể P04 và P06 | 145 / 145 cặp đúng thứ tự | 13 trong 47 cặp tụ – chân nguồn (27.7 %) | `python -m refkit.flow --topo Txx --pcb B --house` |
| C8 | Via khâu rải đều trên vùng đổ đồng; via chắn dọc hai bên track nguồn và cặp vi sai ở chỗ đặt được | owner, 04/12: "hàng chắn thì giữ nhưng mà giãn khoảng cách ra, tương tự line nguồn cũng nên bọc via nếu có thể, và dải via đều trên toàn board" | **đụng câu chữ của G03** (mục 4, điều 4); cùng hướng với `OVR-20261129-USBC-REFERENCE` | 0 mm² còn thiếu | ở board đứng giữa, 44.95 % diện tích xa mọi chỗ nối đất hơn 3.6 mm | `python -m refkit.stitch B --house` |

**Mức đề xuất.** C1 và C2: CONDITIONAL. C3 phần "g ≥ w + 2m": CONDITIONAL. C3 phần còn lại, C4 đến C8: HEURISTIC. Lý do: cột phản ví dụ cho thấy phần lớn board thật không giữ được C4–C8 ở mọi chỗ, nên chúng không thể là cổng PASS/FAIL.

**Phạm vi.** Board FR-4 hai lớp, linh kiện dán một mặt, nhiều nhất 24 linh kiện. Chưa có bằng chứng nào cho board bốn lớp, board dày linh kiện, hay hàng chân bước nhỏ dùng quá 5 chân kề nhau.

**Ngưỡng bằng chứng (Q26: một reference và một candidate đạt kiểm chứng).** Phần candidate có: 50 board đạt. Phần reference **không có** cho C4–C8: board ngoài phần lớn không giữ các quy ước này. Theo Q26, C4–C8 chưa đủ ngưỡng để thành luật.

**Bằng chứng còn thiếu cho mọi quy ước.** Không board nào được gia công hay đo điện. Mọi phép kiểm là hình học: không phép nào tính trở kháng, dòng, nhiệt hay nhiễu. 50 board đạt các quy ước vì chúng được vẽ lại cho tới khi đạt.

## 4. Năm chỗ cần owner phân xử

1. **Một bề rộng trace cho cả board, hay track nguồn rộng.** LayoutRule (29/11): một bề rộng, dòng lớn đi bằng đồng đổ dọc theo trace. Bộ tham chiếu: track nguồn rộng 0.4–0.8 mm, và C6 đọc câu ngày 03/12 là "vùng đổ GND lùi khỏi track nguồn một khoảng bằng bề rộng track".
   Cách đọc khác, khớp với `POWER_ROUTING.md`: "vùng đổ **của net nguồn** rộng w thì khe hở quanh nó bằng w". Nếu cách đọc thứ hai đúng thì C6 sai và 44 board phải vẽ lại phần nguồn.
2. **Via cách pad 0.3 mm, hay via đứng sát pad GND.** LayoutRule: mép via cách mọi pad ít nhất 0.3 mm. C5 và bộ tham chiếu: via GND đứng cách mép pad từ 0.1 tới 1.0 mm; 215 trong 803 via có mép cách một pad dưới 0.3 mm. Hai điều này cùng tồn tại được nếu khoảng cho phép của C5 đổi thành 0.3–1.0 mm; khi đó 215 via phải dời.
3. **Chạc ba có góc 90°.** 65 chỗ ở 29 board trái luật 2 của `POWER_ROUTING.md`. Không có quy ước nào ở mục 3 cần chúng; đây là lỗi của bộ tham chiếu, sửa được mà không đổi luật. Bộ kiểm `refkit.geometry` hiện chỉ bắt nhánh tách ra dưới 90°, nên không thấy chúng.
4. **Via khâu theo lưới, hay chỉ đặt có mục đích.** G03: "không rải theo khoảng cách vô căn cứ". Câu của owner ngày 04/12 được đọc thành lưới 5 mm, tầm 3.6 mm (771 via GND trên 50 board). Câu sau có thay G03 không, và con số lưới có phải là "vô căn cứ" theo nghĩa của G03 không?
5. **Điểm tổng.** Q33: đánh giá từng vùng theo chức năng điện, không chấm một điểm tổng. `refkit.score` cho mỗi board một điểm tổng 0–100. Giữ điểm đó như số đo nội bộ của Training, hay bỏ?

Theo Q27 (luật mới đụng luật cũ thì thử cả hai trên candidate hợp lệ), đề nghị cho điều 1 và 2: dựng lại ba board của bộ tham chiếu theo đúng `POWER_ROUTING.md` (một bề rộng, đổ đồng cho nguồn, via cách pad 0.3 mm), chạy `tools/power_route.py check` của LayoutRule trên chúng, rồi đặt hai phiên bản cạnh nhau cho owner chọn. Việc này chưa làm.

## 5. Kết quả mong muốn và đường lui

- Nếu owner duyệt một quy ước: người có quyền chép nó vào LayoutRule với ID, mức và ngoại lệ do owner chốt; Training ghim commit mới của LayoutRule.
- Nếu owner bác: quy ước đó vẫn là quy ước nội bộ của `refdesigns/` (cờ `--house`), không được gọi là luật, và `refkit/RULES.md` ghi rõ như vậy.
- Đường lui: mọi phép kiểm `--house` tắt được bằng cách bỏ cờ; không board nào của Training phụ thuộc vào việc đề xuất này được duyệt.

## 6. Quyết định của owner

| Điều | Quyết định | Phạm vi | Ngày |
|---|---|---|---|
| Mục 4, điều 1 | | | |
| Mục 4, điều 2 | | | |
| Mục 4, điều 3 | | | |
| Mục 4, điều 4 | | | |
| Mục 4, điều 5 | | | |
| C1 – C8 | | | |
