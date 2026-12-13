# Các bài toán gặp phải và cách giải

Tài liệu này ghi lại những chỗ vướng khi viết tay 50 thiết kế tham chiếu và cách từng chỗ được gỡ. Danh sách thiết kế ở [CATALOG.md](CATALOG.md);
mã nguồn viết tay ở [`_src/`](_src); mỗi thiết kế có `NOTES.md` ghi lý do từng linh kiện và từng tuyến.

Số liệu tổng (đọc từ `score.json` của 50 thiết kế):

- 50/50 qua DRC native của KiCad 10.0.4: 0 lỗi, 0 chưa nối.
- 34/50 không có via nào trên net tín hiệu hay nguồn. 16 thiết kế còn lại dùng tổng cộng 32 via, mỗi via có lý do ghi ở mục `accepted`.
- 27/50 có giao cắt ratsnest trong bố trí (nhiều nhất 20 ở T50). Tất cả được giải bằng các kỹ thuật ở mục B, không phải bằng cách thả lỏng luật.
- 29/50 board lớn hơn diện tích gợi ý của dataset (xem A2).
- **Via khâu rải đều, hàng via chắn dọc track nguồn, mỗi pad GND một – hai via** (mục L): ở mọi chỗ đặt được một via khâu, chỗ nối hai lớp GND gần nhất cách không quá 3.6 mm (lưới 5 mm); dọc hai bên track nguồn và cặp vi sai, chỗ nào đặt được via chắn thì có một chỗ nối đất cùng bên trong 2.5 mm; không pad GND nào có quá hai via trong 1.0 mm; hai via GND không cùng một pad cách nhau từ 1.6 mm (`python -m refkit.stitch`). Trước lần soát thứ chín: 297 via GND, đều là via cạnh pad; 2570.1 mm² trong 3703.8 mm² chỗ đặt được via khâu còn hở, ở cả 50 thiết kế; 456.5 mm trong 517.0 mm chỗ đặt được via chắn còn thiếu, ở 40 thiết kế. Sau: 771 via GND (295 cạnh pad + 233 via chắn + 243 via khâu). Cái giá: số via GND gấp 2.6 lần, mật độ gấp khoảng hai lần mức giữa của 12 board ngoài (3.41 so với 1.69 via/cm²); cặp USB không có via chắn nào vì không có chỗ (229 trong 233 via chắn đứng cạnh track nguồn); via khâu không đứng dưới thân linh kiện, nên ở thiết kế đứng giữa vẫn còn 12.35 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm (trước: 46.1 %; board ngoài: 44.95 %). Không thiết kế nào đổi điểm, kích thước hay track. Các con số 5 / 3.6 / 2.5 / 1.6 mm là cách nhánh này đọc câu của chủ repo và cần được xác nhận; bộ chấm không trừ điểm theo chúng.
- **Còn chỗ thì giãn ra** (mục K): ngoài vùng thoát 1.5 mm quanh pad của nó, không đoạn track nào (từ 0.5 mm) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; chỗ hành lang hẹp hơn thế thì track đứng giữa hành lang; trong vùng thoát, chỉ đồng của chính linh kiện track đang rời mới được đứng gần hơn 0.5 mm; cặp vi sai tính như một dây (`python -m refkit.room`). Trước lần soát thứ tám: ngoài vùng thoát 392.7 mm trong 1601.7 mm track (24.5 %), 161 đoạn ở 20 thiết kế, trong đó cặp USB của 5 thiết kế đi dọc đầu pad CH340C ở 0.375 mm; trong vùng thoát 82.1 mm, 71 đoạn ở 24 thiết kế. Làm hai đợt; đợt hai có vì đợt một bỏ sót chỗ hai đường UART chụm lại trước chân STM8 trong chính vùng chủ repo đã chỉ. Cái giá: 27 thiết kế vẽ lại, 16 board to ra (tổng diện tích +1.6 %; T27 +1.35 mm, T37 +1.1 mm, T46 +1.35 mm bề rộng), điểm của 10 thiết kế giảm 0.1–0.5, hai thiết kế tăng 0.1, trung bình 97.59 → 97.55. Trên 12 board ngoài cùng hai phép đo cho 29.4 % và 15.9 % nên đây là chuẩn riêng của bộ này, không phải luật chấm.
- **Dòng nguồn có thứ tự: nguồn cấp → (TVS) → pad tụ → pad tải** (mục J): cả 95 tụ, 10 TVS và 3 chân nguồn IC ESD nằm trên net nguồn của 43 thiết kế đều đứng đúng trên đường; ở 145/145 cặp (linh kiện, pad phía sau) không còn đường đồng nào từ nguồn đi tắt qua pad linh kiện (`python -m refkit.flow`). Trước lần soát thứ bảy: 24 linh kiện đứng sai ở 14 thiết kế (16 tụ, 8 trong 10 TVS), 83/145 cặp. Cái giá: 17 thiết kế vẽ lại, 2 via nguồn thêm (T37), 12 board đổi kích thước (6 nhỏ đi, 6 to ra; tổng diện tích +0.1 %); điểm của 11 thiết kế tăng, 3 giảm (T22, T37, T50), trung bình 97.37 → 97.59.
- **Vùng đổ đồng cách mỗi track đúng bằng bề rộng của track đó** (mục I): quanh track rộng 0.3 / 0.4 / 0.5 / 0.6 / 0.8 mm khe hở là 0.3 / 0.4 / 0.5 / 0.6 / 0.8 mm, đo trên vùng đổ thật ở cả 720 đoạn
  track rộng hơn 0.25 mm của 48 thiết kế (715 đoạn có đồng đổ bên cạnh). Trước lần soát thứ sáu vùng đổ đứng cách mọi track 0.25 mm (634 đoạn có đồng đổ gần hơn bề rộng của chúng). Cái giá: vùng đổ F.Cu nhỏ đi 3.7 %,
  14 via GND thêm, 11 thiết kế phải dời via hoặc dời một trunk; không thiết kế nào đổi kích thước hay đổi điểm tổng.
- **Không track nào chui khe hẹp giữa hai linh kiện** (mục M): trên 548 chỗ một track đi giữa hai pad khác net của hai linh kiện khác nhau (khe tới 2.5 mm), 0 chỗ mỗi bên còn dưới 0.3 mm, 37 chỗ còn 0.3–0.5 mm; khe hẹp nhất có track đi qua là 0.85 mm (12 board tham chiếu ngoài: 57 chỗ dưới 0.3 mm ở 6 board, khe hẹp nhất 0.47 mm). Không thiết kế nào phải sửa.
- **Không track nào đi qua bụng linh kiện** (mục H): 0 chỗ ở cả 50 thiết kế. Trước lần soát thứ năm: 45 chỗ ở 19 thiết kế, và 42 trong 309 linh kiện hai pad (13.6 %) có track khác net
  đi giữa hai pad, nhiều hơn tỉ lệ ở 12 board tham chiếu ngoài (32 trong 324, 9.9 %). Cái giá: 7 via thêm, 8 board to ra, điểm trung bình của 50 thiết kế từ 97.67 xuống 97.37.
- 50/50 không còn lỗi hình học chặn khi tô sáng và kiểm từng net (`python -m refkit.geometry`, xem A11, A12 và mục D, E). Trước lần soát đầu: 131 lỗi ở 37/50 board, dù cả 50 đều PASS.
  Trước lần soát thứ hai (cách track vào pad): 356 chỗ ở 49/50 board, dù cả 50 đã qua lần soát đầu.
- 1262 chỗ trục track cắt mép một pad chữ nhật hoặc ô-van cùng net: cả 1262 vuông góc với mép và đúng trục pad (12 board tham chiếu ngoài: 64.9 % của 2072 chỗ).
  Trước khi bỏ track GND là 1717 chỗ, cũng đạt cả.
- **Pad GND không đi dây** (mục G): 0 đoạn track GND ở cả 50 thiết kế (trước: 486 đoạn, 577.7 mm). 388 pad GND dán đều nằm trên vùng đổ đồng và có một via hoặc chân xuyên lỗ GND
  nhìn thẳng tới được, cách mép pad trung vị 0.27 mm, xa nhất 0.93 mm; 297 via GND (trước khi bỏ track: 210), cả 297 được đồng đổ phủ kín vành. Lần soát đó không làm đổi điểm của thiết kế nào. (Từ lần soát thứ chín: 295 via cạnh pad cộng 476 via chắn và via khâu, cả 771 được đồng đổ phủ kín vành; mục L.)
- Cặp USB ở 6 thiết kế nối tới CH340C đi cặp 28.8–65.6 % chiều dài với khe 0.25 mm, đo bằng phép kiểm cặp vi sai của DRC KiCad (9 cặp USB ở board ngoài: 7.2–86.8 %, trung vị 56.2 %).
  Trước lần soát thứ ba: 5.7–8.9 %, dù cả 50 đã qua hai lần soát trước (mục F).

## A. Bài toán về đề bài và công cụ

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| A1 | Map chân sai trong dataset: `BTN_6x6` trỏ tới pad 3, 4 không tồn tại; vỏ `MICROSD` không có net. Khoảng 11 topology không đi dây được | Sửa `tools/build_dataset.py`, sinh lại `dataset/components.json`; bộ chấm có cổng `G_PAD_MAP` báo ngay khi map trỏ tới pad không tồn tại | commit `d3ff126` |
| A2 | Kích thước board gợi ý không chứa nổi linh kiện (module ESP32 18 x 25.5 mm được giao board 15 x 15) | Kích thước tính từ courtyard cộng hành lang đi dây; lý do ghi trong `plan.json` (`board.why`), bộ chấm chỉ ghi nhận tỉ lệ diện tích chứ không ép theo gợi ý | mọi thiết kế |
| A3 | Bộ chấm coi mọi tụ là tụ decoupling, kể cả tụ RC của EN hay tụ chống dội | Thêm loại `cap_signal` (ngưỡng 3.0 / 6.0 mm) có căn cứ đo từ 7 board ngoài | `refkit/limits.json` |
| A4 | Courtyard không lồi (ESP32 hình chữ T, khe thẻ microSD) bị tính như bao lồi nên báo chồng lấn sai | `refkit/board.py` đọc đa giác courtyard thật và kiểm giao nhau trên đa giác | `refkit/board.py` |
| A5 | Giao cắt ratsnest có bài không tránh được (xem B12) nhưng vẫn bị trừ điểm | `P_CROSS` chỉ trừ phần vượt quá thiết kế tham chiếu (`baselines.json`) | `refkit/score.py` |
| A6 | Giả định sai về footprint: pad `R_0603` cách tâm 0.825 mm còn `C_0603` 0.775 mm và rộng hơn; track mặc định 0.25 chứ không phải 0.2 | Không tin số nhớ: mỗi lần dựng đều chạy DRC native, đọc khe hở thực tế trong báo cáo rồi sửa toạ độ | T43, T49 |
| A7 | Via tản nhiệt 0.2 mm trong footprint ESP32 vi phạm luật lỗ nhỏ nhất 0.3 mm | `plan.json` có mục `rules` ghi đè cho riêng board đó, kèm ghi chú | các bài ESP32 |
| A8 | Nút nhấn có hai pad cùng số, thông nhau bên trong nhưng DRC đòi có đồng | Nối hai pad bằng một track dưới thân nút | T20, T21, T46 |
| A10 | Tụ treo trên nhánh cụt: đường nguồn đi thẳng rồi rẽ một nhánh vào tụ, hoặc vào chân IC trước rồi mới ra tụ. Bộ chấm chỉ đo chiều dài tụ–chân nên không thấy (chủ repo phát hiện ở T06) | Sửa khối USB (tụ bulk nằm ngay trên đường VBUS đi xuống), khối RS-485 và T28 (nguồn ra khỏi gầm chip, gặp pad tụ rồi mới vào chân VCC). Bộ chấm ghi thêm `cap_stub_mm` cho từng tụ: 0 nghĩa là dòng đi xuyên qua pad tụ. Chưa trừ điểm vì chưa có ngưỡng đo từ tham chiếu ngoài. Phép đo đó không biết ai là nguồn nên còn bỏ sót: xem A17 và mục J | T01, T02, T06, T13–T15, T28, T38–T40, T50; `refkit/score.py` |
| A17 | Dòng nguồn **không có thứ tự**: tụ bulk treo ở một pad VBUS còn tải lấy nguồn từ pad VBUS kia; tải lấy +3V3 từ tab của LDO còn tụ ra đứng ở chân 2; TVS treo trên một nhánh rẽ (chủ repo: "dòng chảy có thứ tự từ nguồn cấp -> vào tụ -> pad tải" và "tại sao đang chạy thẳng lại rẽ nhánh vào diode TVS rồi rẽ ra chạy vào tụ"). DRC, điểm số, `cap_stub_mm` và sáu lần soát trước đều không thấy: không công cụ nào biết pad nào là nguồn, pad nào là tải. 24 linh kiện ở 14/50 board | `refkit/flow.py`: suy ra nguồn và tải của từng net nguồn từ topology, dựng đồ thị đồng của net (cắt mọi track ở chỗ nối chữ T, via, tâm pad), rồi **bỏ pad của tụ hay TVS khỏi đồ thị**: nếu tải vẫn còn nối với nguồn thì có một đường không qua linh kiện đó. `--png` vẽ đường đi tắt lên ảnh board. Sửa hết 24 chỗ (mục J). `refkit.reference check`, `refkit.selftest` và CI từ chối thiết kế tham chiếu còn sai thứ tự; bộ chấm chỉ ghi `metrics.supply_flow` vì ở 10 board ngoài chỉ 13/47 cặp tụ–chân nguồn đi bằng track có pad tụ chặn mọi đường tới chân | 17 thiết kế; `refkit/flow.py`, `refkit/mutate.py` (`bypass_track`), `evidence/external/flow.json` |
| A9 | Báo cáo DRC cũ bị dùng cho board mới | `drc.meta.json` lưu SHA256 của board; lệch thì cổng `G_DRC_STALE` | `refkit/drc.py` |
| A13 | Hai net của cặp vi sai được vẽ như hai track rời; công cụ Route Differential Pair của KiCad chỉ chạy tương tác nên `plan.json` không gọi được; bộ chấm chỉ đo lệch chiều dài nên không thấy (chủ repo chỉ ra ở T25) | Route `"pair"` viết cặp bằng một đường tâm; net class `DiffPair` trong `.kicad_pro`; `refkit/diffpair.py` chép lại phép đo cặp vi sai của DRC KiCad và so với chính `kicad-cli` (`pairs.json`); `metrics.diff_pairs` ghi phần chiều dài đi cặp. Vẽ lại 6 thiết kế, đi cặp 5.7–8.9 % → 28.8–65.9 % (mục F; 28.8–68.5 % sau mục J vì cặp của T27 dài thêm 1.3 mm; nay 28.8–65.6 % vì hai đuôi vào chân 5/6 dài thêm 0.75 mm khi cặp đi giữa kênh dưới chip, mục K) | T24–T28, T37; `refkit/route_lang.py`, `refkit/diffpair.py`, `refkit/score.py` |
| A16 | Vùng đổ đồng đứng cách **mọi** track 0.25 mm, kể cả track nguồn và track tải rộng 0.5–0.8 mm (chủ repo: "nếu pour zone cho trace nguồn với độ rộng w thì clearance phải bằng với w"). KiCad không có ô nào ghi "khe hở = bề rộng track", và ngôn ngữ luật riêng của nó không tính được biểu thức trong ràng buộc | `refkit/plan.py` viết mỗi bề rộng track có trên board thành một luật riêng trong `board.kicad_dru`; zone filler và DRC của KiCad cùng đọc file đó. `refkit/ground.py` đo lại khe trên đa giác fill thật (`--pour`) và kiểm thêm đồng đổ có phủ kín từng via GND không; hai điều đó vào quy ước của bộ tham chiếu (`refkit.reference check`). Hai kiểu đột biến mới cho phép thử | `refkit/plan.py` (`pour_rules`), `refkit/ground.py` (`pour_gaps`, `via_cover`), mục I |
| A15 | Track **luồn giữa hai pad** của một điện trở, tụ, diode để khỏi phải dời linh kiện hay đặt via (chủ repo chỉ ra ở T27: "không biết phân tách các linh kiện ra mà đi vào giữa bụng"). DRC, điểm số và bốn lần soát trước đều không thấy: khe 0.85 mm giữa hai pad 0603 đủ luật cho một track, và mục B của chính tài liệu này từng coi đó là một kỹ thuật. 45 chỗ ở 19/50 board | Phép kiểm chặn `under_body` trong `refkit/geometry.py`: bụng của một linh kiện là bao lồi của tâm các pad dán (hai pad: cả hai pad và khe giữa chúng); track hay via khác net đi qua bụng là lỗi, track cùng net cũng là lỗi nếu linh kiện có không quá 6 pad và track không phải cầu nối hai pad cùng net của nó. Đồng của chính linh kiện dưới thân nó (`under_own`) chỉ ghi nhận. `--bellies` vẽ bụng từng linh kiện lên ảnh board. Sửa hết 45 chỗ (mục H). `refkit.reference check`, `refkit.selftest` và CI từ chối thiết kế tham chiếu còn lỗi này; bộ chấm chỉ ghi vào `metrics.geometry` vì 6/12 board ngoài cũng có | `refkit/geometry.py`, `refkit/mutate.py` (`track_under_part`), `evidence/external/geometry.json` |
| A14 | Pad GND nào cũng được **đi dây**: một nhánh cụt tới via, hoặc một track tới chân GND của connector. Chủ repo yêu cầu bỏ: pad GND không cần track, đặt via gần và đổ zone. Không công cụ nào đo được "via gần": bộ chấm chỉ đo đường track tới via | `via_at` trong `plan.json` đặt via không track; khe hở zone 0.5 → 0.25 mm để đồng đổ vào tới đầu pad bước 0.65 mm; `refkit/ground.py` đọc đa giác fill thật của zone, đo mép pad → via gần nhất **nhìn thẳng tới được trên đồng**, tính khe hở cho một via định đặt (`--spots`, `--via`), và kiểm quy ước (`--house`). `refkit.reference check` bắt buộc 0 track GND và via trong 1.0 mm; bộ chấm ghi `metrics.ground`, `R_GND_TIE` dùng cùng phép đo. 316 route GND viết lại thành 281 via (mục G) | cả 50 thiết kế; `refkit/ground.py`, `refkit/plan.py`, `refkit/reference.py`, `refkit/score.py`, `evidence/external/ground.json` |
| A12 | Track tới đúng tâm pad nhưng **vào pad sai cách**: đâm chéo qua góc pad, đi thẳng vào pad lệch khỏi trục, chỗ gập nằm sát mép pad nên đồng của đoạn chéo lấn vào pad, via nằm sát cạnh pad (chủ repo chỉ ra ở T22). Lần soát A11 chỉ hỏi track có tới tâm pad không nên đã chấp nhận hết: 356 chỗ ở 49/50 board | Phép kiểm chặn `pad_entry` (đo ở mọi chỗ trục track cắt mép pad) và `via_on_pad` tính cả via cách pad dưới 0.1 mm. Token `z:` của `plan.json` đặt đoạn chéo vào giữa khe hai mép pad và báo lỗi khi khe không đủ. Xếp lại 14 khối dùng chung cho tâm pad thẳng hàng; 14 board to ra 0.1–2.0 mm (mục E). Bộ chấm ghi `metrics.pad_entry` nhưng không trừ điểm: cả 12 board ngoài đều có lỗi này | cả 50 thiết kế; `refkit/geometry.py`, `refkit/route_lang.py`, `refdesigns/_src/` |
| A11 | DRC sạch và điểm cao không thấy đi dây vụng: đoạn xiên 0.6–7.6°, mẩu track 0.03–0.08 mm, track vẽ đè lên chính nó, đầu track dừng lệch tâm pad, via đè lên pad. Trước đó chỉ kiểm bằng DRC, điểm số và ảnh cả board; chưa lần nào tô sáng từng net (chủ repo chỉ ra ở T21) | `refkit/geometry.py`: bảy phép kiểm chặn (nay là tám, xem A12) và ba phép chỉ để xem xét cho từng net, kèm ảnh tô sáng từng net. Sửa hết 131 lỗi chặn ở 37 board (mục D). `refkit.reference check`, `refkit.selftest` và CI từ chối thiết kế tham chiếu còn lỗi chặn. Bộ chấm ghi mọi số vào `metrics.geometry` và trừ điểm riêng đoạn lệch góc (`R_OFF_ANGLE`), vì chỉ mục đó hiếm ở board thật: 1 đoạn trên 6750 ở 12 board ngoài | cả 50 thiết kế; `refkit/geometry.py`, `refkit/score.py`, `evidence/external/geometry.json` |

## B. Bài toán đi dây

Nguyên tắc chung, theo thứ tự: (1) **xếp lại linh kiện** để mỗi đường có làn riêng giữa các linh kiện: xoay chip cho thứ tự chân khớp thứ tự nơi nhận, dời linh kiện sang phía bên kia đường,
nới khe giữa hai linh kiện; (2) đi vòng theo mép board; (3) chỉ khi chứng minh được mạch không vẽ phẳng được thì đổi lớp, ưu tiên chỗ có sẵn chân xuyên lỗ.
Không track nào đi giữa các pad của một linh kiện khác net (mục H). Đồng của chính một IC đi giữa hai hàng chân của nó (SOIC rộng 3 mm, TSSOP-20 rộng 4.2 mm) vẫn được dùng và được ghi nhận ở mục `under_own`.

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| B1 | USB-C 16 chân có hai pad D+ và hai pad D- xen kẽ nhau | Hai chữ U lồng nhau: một net nối phía bắc hàng pad (dưới thân connector), net kia nối phía nam. Không via. Net đi tiếp tách khỏi chữ U tại một điểm gập; không bắt đầu lại từ pad rồi vẽ đè lên nhánh của chữ U | T03, T22, T24–T28, T37 |
| B2 | Hai pad VBUS nằm hai đầu hàng pad | Một tuyến phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị: rộng 0.4 mm, thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm). Hai pad gặp nhau ở đó, trước mọi linh kiện; chỉ một pad có đường đi tiếp, qua TVS rồi tụ bulk (mục J). Trước lần soát thứ bảy bảy thiết kế chỉ lấy nguồn dùng một tuyến 0.4 mm vòng phía nam hai điện trở CC: nó đưa dòng của một pad tới tải mà không qua tụ bulk | cả 16 thiết kế có USB-C |
| B3 | Chân VBUS của USBLC6 kẹt giữa D+ và D- | Không có đường cùng lớp: hai via, đoạn B.Cu 3.0 mm. Chấp nhận | T03, T22, T25 |
| B4 | Cặp USB phải vào hai chân giữa hàng của CH340C | Cặp đi như một cặp (hai track 0.25 mm, khe 0.25 mm, viết bằng một đường tâm) xuống dưới thân SOIC-16 và vào đầu trong của pad. Chip không xoay: hàng chân nằm dọc cạnh cặp, D+ rẽ vào chân 5 trước, D- đi tiếp 1.27 mm rồi rẽ vào chân 6. Chip xoay 180°: cặp gập 45° rồi toả đối xứng vào hai chân (mục F) | T24–T28, T37 |
| B5 | CH340C chạy 3.3 V: V3 và VCC ở hai cột chân đối diện | Chip xoay 180°: nối dưới thân SOIC (T28). Chip không xoay: cặp USB chắn đường, phải nhảy 8.8 mm qua B.Cu, via đáp phía ngoài pad tụ V3 để dòng đi via → pad tụ → chân 4 (T27) | T28, T27 |
| B6 | STM8: chân PWM nằm ở cột chân quay lưng lại nơi cần đến | Vào đầu trong của pad, chạy theo làn giữa hai hàng chân của chính TSSOP rồi ra ở đầu chip. Hoặc xoay chip -90° để chân đó nằm ở góc chip và rời pad sang ngang (T31, B20) | T30, T32, T33, T37 / T31 |
| B7 | NRST phải sang header SWIM ở phía bên kia chip | Đi giữa hai hàng chân của chính chip (T18). Khi các hướng đã kín: một via dưới thân chip, đoạn B.Cu kết thúc ngay ở chân xuyên lỗ của header | T18–T20, T35, T46, T48 / T26, T30, T32, T33, T37 |
| B8 | Một tín hiệu phải băng ngang cả hàng kênh MOSFET: chân PWM thứ ba (PA3) nằm sai phía so với kênh của nó | Ba kênh: xoay chip -90° thì thứ tự chân khớp thứ tự kênh, không còn gì phải băng ngang (T31, B20). Bốn kênh: không hướng xoay nào khớp, PWM3 nhảy 8.7 mm qua B.Cu bằng hai via (T32; ở T37 là PWMR, 8.8 mm). Trước lần soát thứ năm đường này chạy trên F.Cu giữa hai pad của bốn điện trở | T31 / T32, T37 |
| B9 | Hai net phải đổi chỗ cho nhau, hoặc một net phải cắt qua net khác | Trước hết hỏi chỗ bắt chéo đó có thật không. T26: hai đường UART vào chân STM8 từ phía ngoài thì lồng nhau, không cần đổi chỗ. T33, T36, T41, T49: xếp lại linh kiện về một phía của đường kia. T43: mỗi đường một làn riêng, D0 đi B.Cu từ chân xuyên lỗ. T27: mạch tự nạp không vẽ phẳng được, hai via trên DTR. Không dùng thân một điện trở, tụ hay diode làm cầu cho track khác net đi qua | T26, T27, T33, T36, T41, T43, T49 |
| B10 | Bus SPI của ESP32 ngược thứ tự so với pad của khe thẻ microSD | Cả bó đi vòng qua đầu hàng pad rồi vào pad từ phía bên kia, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo | T44, T50 |
| B11 | Thứ tự chân header không khớp thứ tự pad của linh kiện | Hai làn chạy phía ngoài hàng chân header, chui xuống giữa hai chân (khe 0.84 mm) đúng chỗ cần | T43 |
| B12 | Bắt chéo không tránh được: TXD/RXD của CH340C và RXD0/TXD0 của ESP32 ngược chiều nhau ở mọi cách xoay phẳng; mạch tự nạp DTR/RTS bắt chéo | Chứng minh trước là bắt buộc (xoay không đổi chiều quay; ba linh kiện quanh hai net không quay được về cùng một phía), rồi chọn chỗ bắt chéo rẻ nhất: chân xuyên lỗ làm chỗ đổi lớp, không có thì một cặp via trên net có trở kháng thấp, đoạn B.Cu ngắn nhất | T27 (hai chỗ, 2 via mỗi chỗ) |
| B13 | Chân xuyên lỗ là chỗ đổi lớp miễn phí | Đoạn B.Cu bắt đầu hoặc kết thúc ở chân header/JST thì không cần via ở đầu đó | T23, T26, T30–T33, T37, T41–T44, T49 |
| B14 | Vùng F.Cu bị track vây kín: pad GND trong đó không nối được với zone, nguồn không vào được | Via GND riêng trong vùng kín; nguồn chui dưới track vây bằng vài mm B.Cu | T43, T44, T50 |
| B15 | Module ESP32: vùng cấm đồng quanh anten, connector phải ở cạnh cho trước | Anten nhô khỏi mép board. Chọn góc xoay theo cạnh của connector: 0° khi cạnh N trống, -90° khi cạnh N có USB | 0°: T21, T23, T40, T42, T44. -90°: T22, T27, T49, T50 |
| B16 | Chân 3V3, EN, IO4 của ESP32 nằm sát nhau, ba linh kiện cùng muốn đứng cạnh | Hai cột: tụ 100n và tụ EN sát chân, tụ 10u và R kéo ở cột ngoài. Net EN đi vào giữa hai cột | T21–T23, T27, T40, T42, T44, T49, T50 |
| B17 | RS-485: thứ tự DI/DE/RE/RO trên chip không khớp thứ tự chân MCU | DE đi vòng qua đầu pad RO rồi vào giữa hai hàng chân của chính SOIC-8, tới đầu trong của pad. A/B đi đối xứng, TVS đứng trước mọi linh kiện khác | T38–T40, T50 |
| B18 | Dòng tải không nên đi qua vùng MCU | Trunk nguồn tải riêng dọc mép board, 0.5–0.8 mm, tới thẳng connector tải | T30–T33, T37 |
| B19 | Khối lặp lại nhiều lần | Viết tay một lần thành hàm (`_src/common.py`), kiểm DRC ở một thiết kế, rồi tịnh tiến hoặc xoay bằng `frame()` | 19 hàm trong `common.py` |
| B20 | Thứ tự chân của IC không khớp thứ tự các nơi nhận xếp thành hàng | Liệt kê thứ tự chân nhìn từ hàng đó ở cả bốn hướng xoay rồi mới đặt chip. STM8S003 với PD4, PD3, PA3 (chân 1, 20, 10): 0° cho thứ tự 3-1-2, 180° cho 2-1-3 hoặc 2-3-1, +90° cho 2-1-3, **-90° cho 3-2-1**. Ba kênh xếp 3-2-1 và connector tải xoay 180°: ba đường PWM đi thẳng, không via. Với bốn kênh (thêm PC3, chân 13) hướng tốt nhất vẫn sai một cặp: bắt buộc một chỗ đổi lớp | T31 / T32 |
| B21 | Một đường nguồn chạy ngang cắt các cột tín hiệu đi dọc (nút nhấn ở cạnh S, MCU ở giữa, header nạp ở cạnh E) | Nguồn đi vòng theo mép board: xuống cạnh W hoặc quanh nút, chạy dọc cạnh S dưới hàng pad GND của nút, lên cạnh E. Bốn nút: thanh cái đó có ba ngón đi lên giữa các nút (khe giữa pad của hai nút nới từ 0.5 lên 1.3 mm) tới pull-up nằm ngay trên pad nút. Điện trở nối tiếp đứng thẳng trên cột của nó | T20, T46 |
| B22 | Diode dập thứ hai phải nối chân tải thứ hai với +5V, mà chân tải thứ nhất nằm giữa hai chân đó trên connector | Diode đứng hẳn về một phía của đường tải thứ hai; +5V của nó vòng phía nam hàng chân connector, dưới thân nhựa JST. Vòng dập khép kín quanh connector, không via | T33 |

| B23 | Track rộng đẩy vùng đổ đồng ra xa đúng bằng bề rộng của nó: via GND và pad GND đứng sát track đó mất đồng đổ, và dải đồng giữa hai track rộng chạy gần nhau biến mất | Đặt via **ngoài dải lùi**: tâm via cách mép track rộng w ít nhất w + bán kính via, thường là phía bên kia của pad. Pad GND mang dòng tải nằm trên đảo riêng thì hai via. Trunk rộng đi làn sát mép board, nơi dải lùi của nó không chạm linh kiện nào | T10, T11, T14, T15, T28 (via của LDO); T30–T33, T37 (chân S của MOSFET); T31 (trunk +5V) |

## C. Chưa giải được hoặc phải chấp nhận

- **Via còn lại.** 32 via trên net tín hiệu và nguồn ở 16 thiết kế (T03, T22, T23, T25, T26, T27, T30–T33, T37, T41, T43, T44, T49, T50). T27 nhiều nhất (6: hai chỗ bắt chéo bắt buộc và đường nối V3–VCC).
  7 trong số đó là cái giá của lần soát thứ năm (mục H), 2 là cái giá của lần soát thứ bảy (nhánh +5V của MCU ở T37, mục J).
- **`cap_stub_mm` > 0.3 mm còn ở 6 tụ**, không tụ nào sai thứ tự: tụ bulk của T01, T02, T03 (2.96, 2.16, 1.55 mm) và tụ ra của AMS1117 ở T09, T13, T15 (2.25 mm).
  Cả sáu là tụ cuối một net **không có tải nào trên board**: phép đo `cap_stub_mm` không biết ai là nguồn nên lấy hai pad cùng net của một linh kiện (hai pad VBUS, chân 2 và tab của SOT-223)
  làm hai đầu một "đường" rồi thấy tụ đứng ngoài đường đó. `refkit/flow.py`, biết nguồn và tải, không có cặp nào để xét ở các net này. Các tụ từng nằm trong danh sách này
  (tụ ra AMS1117 của T12, T22, T50; tụ bulk của T24, T25, T27, T28, T37; tụ V3 của T27) đã được sửa ở lần soát thứ bảy (mục J).
- **Cặp vi sai chưa đi cặp hết.** Sau lần soát thứ tám (mục K), cặp USB đi cặp 62.9 % chiều dài ở T24, T26, T37, 65.6 % ở T27, 63.3 % ở T28, 28.8 % ở T25 (sau lần soát thứ ba: 65.9 / 68.5 / 62.6 / 28.8 %); T03 và T22 vẫn 11.4 % và 8.6 %
  vì IC ESD đứng ngay sau connector và hai kênh của nó cách nhau 1.9 mm. A/B của bốn bài RS-485 đi đối xứng nhưng cách nhau 1.7 mm. Lệch chiều dài 0.00–0.82 mm ở 12 thiết kế.
  Bộ chấm ghi phần đi cặp vào `metrics.diff_pairs` nhưng chưa trừ điểm.
- **Tụ 10u xa chân nguồn.** Ở các bài ESP32 và microSD, tụ 10u cách chân 2.2–2.65 mm (ngưỡng 1.5): chỗ sát chân dành cho tụ 100n. Bị trừ điểm, đã khai ở `accepted`.
- **Đường dài.** T27: UART0 và IO0 dài 35–50 mm vì vòng quanh module tới hàng chân phía nam.
- **Đồng của chính linh kiện dưới thân nó** (`under_own`, không chặn): 29 cầu nối hai pad cùng net (chân 2 và tab của AMS1117, EN–VIN của AP2112K, hai pad cùng số của nút nhấn, đường dữ liệu xuyên IC ESD), 51 track của một linh kiện nhiều chân đi giữa các hàng chân của chính nó (cặp USB dưới CH340C ở 6 thiết kế; PWM dưới STM8 ở T30, T32, T33, T37; NRST dưới STM8 ở 11 thiết kế, 5 trong đó chỉ là mẩu 0.6–0.9 mm tới via; DE và +3V3 dưới SP3485 ở 4 thiết kế; bó SPI dưới khe thẻ microSD ở T44, T50), và 68 via cùng net dưới thân linh kiện (60 via GND, 8 via tín hiệu hoặc nguồn dưới STM8 và CH340C; sau lần soát thứ tám via +3V3 dưới CH340C của T27 và mẩu track dẫn tới nó đã ra khỏi gầm chip: trước đó 52 track, 69 via). Muốn bỏ cả loại thứ hai thì cặp USB phải vào CH340C từ phía ngoài hàng chân và chip STM8 phải xoay như ở T31; chưa làm.
- **Via sát pad và via GND dưới thân linh kiện.** 13 trong 327 via đặt tay (295 via GND cạnh pad và 32 via tín hiệu, nguồn; không tính 476 via chắn và via khâu của lần soát thứ chín, vốn đứng cách pad GND hơn 1.0 mm) cách pad dán cùng net 0.125–0.127 mm (ngưỡng `via_on_pad`: 0.1 mm): via GND dưới thân IC ESD (T03, T22, T25), via GND trong hốc giữa hai tụ của module ESP32 (9 thiết kế), và từ lần soát thứ bảy thêm via +3V3 của đoạn nối V3–VCC ở T27, đáp ngay ngoài pad tụ V3 để tụ đứng trước chân.
  60 trong 295 via GND cạnh pad nằm trong bụng của chính linh kiện mà nó phục vụ (giữa các pad dán của linh kiện đó): 24 dưới nút nhấn, 18 dưới module ESP32, 13 trong khe thẻ microSD, 5 dưới IC (USBLC6, CH340C);
  chỗ nào chưa đối chiếu bản vẽ của linh kiện thì đã khai ở `unverified`. Tụ 10u của khe thẻ ở T44, T50 cách via 0.93 mm, sát ngưỡng 1.0 mm.
- **Chưa kiểm** (khai ở `unverified` của từng thiết kế): đồng dưới thân connector USB-C và khe thẻ microSD so với bản vẽ nhà sản xuất; hiệu suất anten;
  nhiệt của AMS1117; dòng tải thực; khoảng cách cách ly ở T47. Không có schematic nên chưa chạy ERC; không datasheet nào được đọc trong quá trình làm.
- **Điểm số.** Điểm 86.5–100 chỉ nói thiết kế qua mọi phép kiểm hiện có, không nói nó tối ưu. T43 thấp nhất: sau khi bỏ các đường luồn giữa pad, tụ 10u của khe thẻ cách pad VDD 4.5 mm.

## D. Sửa sau khi tô sáng từng net (lần soát đầu)

Số đo trước và sau trên 50 board (1981 đoạn track trước, 1978 sau); cột giữa là 12 board tham chiếu ngoài, 6750 đoạn, đo bằng cùng công cụ.

| Phép kiểm | Trước | 12 board ngoài | Sau | Nguyên nhân chính và cách sửa |
|---|---|---|---|---|
| `off_angle` đoạn lệch quá 0.5° khỏi bội số 45° | 25 | 1 | 0 | R 0603 và C 0603 đặt cùng tung độ thì pad lệch nhau 0.05 mm (0.825 so với 0.775): R kéo EN dời 0.05 mm ở 8 board ESP32. T42: hai pull-up dời 0.05 mm vào đúng làn SCL/SDA. T44, T50: tụ 10u của thẻ dời 0.1 mm. T49: R kéo EN, tụ EN, cầu chia dời 0.05–0.15 mm, board dài thêm 0.15 mm |
| `sliver` đoạn ngắn hơn 0.12 mm | 37 | 435 | 0 | `d:` / `s:` tới đích không nằm trên đường 45°: đổi điểm gập 0.025–0.075 mm (khối STM8, PWM2, CC1). T16, T17, T38, T39: dời header 0.04–0.055 mm để chân thẳng hàng với chân IC |
| `retrace` hai đoạn đè lên nhau | 6 | 165 | 0 | Khối USB + IC ESD: D- bắt đầu lại từ pad B7 rồi đi đè 1.0 mm lên nhánh của chữ U. Sắp lại: D- nối chữ U phía bắc và đi thẳng một đoạn từ pad B7 qua chân 4 tới chân 3; D+ nối phía nam và tách khỏi chữ U tại điểm gập |
| `off_centre` track không qua tâm pad | 51 | 218 | 0 | Track GND của USB-C dừng trong chân vỏ cách tâm 0.61 mm (15 board): kéo tới tâm. Nhánh +5V của STM8 đi lệch tâm pad R 0.125 mm (12 board): dời vào trục pad. T06: đầu track trong pad diode SMA. T43, T44, T50: đường +3V3 qua pad tụ 10u lệch tâm 0.1–0.26 mm |
| `via_on_pad` via đè lên pad dán | 12 | 89 | 0 | Via GND chung của hai điện trở CC lấn pad 0.07 mm (7 board): dời vào chính giữa khe. T37: via UART_RX lấn pad TSSOP 0.12 mm. T44, T50: via +3V3 kẹt giữa hai pad pull-up, dời lên thanh +3V3 |
| `acute_bend`, `loose_end` | 0 | 14, 98 | 0 | |
| chỉ để xem xét: `acute_branch` / `wider_than_pad` / `loop` | 6 / 5 / 3 | 121 / 61 / 53 | 5 / 0 / 0 | Track tải 0.8 mm rời chân D rộng 0.6 mm: thắt cổ 0.6 mm tới hết pad. Vòng kín của D- mất cùng với `retrace`. Còn 5 nhánh 45° tách khỏi trunk |

Những chỗ bảng kiểm không bắt được, thấy khi nhìn từng net và đã sửa:

- **Khối USB + IC ESD (T03, T22, T25).** Nhánh VBUS ra TVS và tụ bulk lên xuống hai bậc (0.42 rồi 0.34 mm) vì hai pad lệch tung độ: TVS dời để hai pad cùng tung độ, nhánh thành một đoạn thẳng sau một lần vát.
  IC ESD dời 0.2 mm để chân 4 nằm đúng dưới pad B7. Số lệch chiều dài cặp trước đó thấp giả vì đoạn vẽ đè được cộng vào D-: T03 0.10 → 0.82 mm, T22 0.05 → 0.56 mm, T25 1.44 → 0.72 mm (ngưỡng tốt 1.0 mm).
- **RS-485 (T38, T39, T40, T50).** A và B mỗi net gập hai bậc 0.19 và 0.175 mm giữa chân IC (bước 1.27) và connector (bước 2.0): thay bằng một đoạn chéo 0.365 mm đi xuyên tâm pad của điện trở 120R.
  Nhánh VCC vào pad tụ theo đường chéo rồi quay ngược lên chân 8 (góc 45° tại pad): đổi thành vào ngang, ra dọc.
- **T27.** Đường +5V xuống 0.42 mm để ghé pad TVS rồi lên 0.25 mm để vào tụ của LDO: LDO, tụ vào, tụ ra và nhánh +3V3 dời 0.2–0.25 mm, đường +5V thành một đoạn thẳng qua tâm ba pad. Đầu track EN cắm lệch trục 0.025 mm sau khi đoạn EN hết xiên: tính lại.
- **T31, T32, T37.** Cuối đường PWM chui dưới bốn điện trở có hai lần gập 0.3 mm liền nhau: thay bằng một đoạn chéo 0.825 mm.
- **T43.** Tụ 10u dời 0.1 mm để đường VDD qua tâm pad; CLK đi giữa khe chung của hai tụ, khe hở đúng 0.2 mm mỗi bên. Pull-up DAT0 (cả T44, T50) xuống pad thẻ theo trục pad, chỗ lệch 0.125 mm nằm trong pad điện trở.
- **T22.** Module dời 0.17 mm để chân IO19 nằm đúng dưới chân 3 của IC ESD: D- thẳng tới module; board hẹp lại 0.17 mm.

Chưa sửa, đã nhìn thấy: đường GND từ chân 1 của ESP32 ra hai tụ đi hai bậc (0.28 và 0.35 mm) vì bước chân module 1.27 mm không khớp bước pad 0603 và 0805;
đường GND nối tụ 10u, tụ 100n và pad VSS của thẻ microSD đi chữ chi (T43, T44, T50); nhánh VCC của khối RS-485 đi dưới thân SOIC, gặp pad tụ rồi quay lên chân 8 thành hình móc.

## E. Sửa cách track vào pad (lần soát thứ hai)

Mục D chỉ hỏi track có **tới tâm pad** không. Chủ repo chỉ vào T22: track tới tâm pad nhưng đâm chéo qua góc pad, vào pad lệch khỏi trục, via nằm sát cạnh pad.
Cả 50 board đã qua DRC, qua bộ chấm và qua lần soát đầu mà vẫn như vậy: phép kiểm thiếu, không phải KiCad sai.

Chuẩn mới (`refkit/geometry.py`, phép kiểm chặn `pad_entry`), đo ở **mọi chỗ trục track cắt mép một pad cùng net**:

- pad chữ nhật: track cắt mép pad vuông góc (lệch không quá 1°) và nằm trên trục pad (lệch không quá 0.06 mm);
- chỗ gập đầu tiên cách mép pad ít nhất nửa bề rộng track, để đồng của đoạn chéo không lấn vào pad (`grazes`);
- pad ô-van: track cắt pad song song với một trục của pad; pad tròn: hướng tâm theo bội số 45° bất kỳ;
- mép pad dài từ 1.4 mm được vào vuông góc lệch trục nếu cả bề rộng track cách hai đầu mép 0.1 mm (không thiết kế nào ở đây dùng tới);
- đồng của via cách pad dán cùng net ít nhất 0.1 mm (`via_on_pad`).

| | Số chỗ track cắt mép pad | Vuông góc, đúng trục | Chéo | Lệch trục | Sượt pad | Via cách pad dưới 0.1 mm |
|---|---|---|---|---|---|---|
| 12 board tham chiếu ngoài | 2072 | 64.9 % (từng board 47.3–91.1 %) | 493 | 235 | 360 | 159 via ở 7 board |
| 50 thiết kế, trước (commit `b64bd4c`) | 1737 | 84.6 % | 160 | 108 | 88 | 4 (T27, T37, T44, T50) |
| 50 thiết kế, sau | 1717 | 100 % | 0 | 0 | 0 | 0; via gần nhất cách pad 0.15 mm |

Sửa bằng cách **xếp lại linh kiện cho tâm pad thẳng hàng**, không phải bằng cách nắn từng đầu track:

| Khối (`_src/common.py`) | Trước | Sau | Thiết kế |
|---|---|---|---|
| USB-C chỉ lấy nguồn | VBUS vào pad tụ bulk lệch trục; CC vào pad điện trở chéo hoặc lệch trục | Tụ bulk nằm ngang, tâm pad 1 đúng trên tuyến VBUS; R CC dời 0.3 mm, CC xuống bằng `z:`; via GND chung nằm giữa hai pad R | T01, T02, T06, T13–T15, T50 |
| USB-C có dữ liệu (IC ESD, CH340C) | Tuyến nối hai pad VBUS gập sát mép pad nên đồng lấn vào pad; CC1 vào pad lệch trục; +5V chéo vào pad tụ; UART chéo vào chân ô-van của connector | Tuyến nối thu còn 0.25 mm để chỗ gập cách mép pad 0.14 mm mà vẫn cách lỗ định vị 0.28 mm; CC và +5V bằng `z:`; UART kết thúc bằng một đoạn thẳng xuống chân | T03, T22, T24–T28, T37 |
| LDO AP2112K, AMS1117 | GND từ chân IC vào pad tụ chéo hoặc lệch trục (bước chân 0.95 và 2.3 mm khác bước pad tụ); vòng EN–VIN gập sát mép pad | Tụ lùi ra 0.2–0.35 mm cho đủ khe, GND là một `z:`; EN–VIN dưới thân SOT-23-5 có 0.2 mm thẳng ở mỗi đầu | T09–T15, T22, T28, T50 |
| Lõi STM8 | Nhánh +5V, VSS, NRST chéo vào pad tụ và pad R; VCAP vào pad tụ lệch trục | Tụ và R dời theo bước 0.65 mm của TSSOP-20; VCAP thẳng; nguồn tách chữ Y sau pad tụ | T18–T20, T26, T30–T33, T35, T37, T46, T48 |
| Kênh MOSFET | Đường tải rời chân D rồi chéo thẳng vào chân connector | Thẳng ra khỏi pad D, một đoạn chéo, thẳng vào chân; board cao thêm 0.4–2.0 mm | T29–T33, T37 |
| RS-485 | A và B đi qua pad điện trở 120R lệch trục; +3V3 chéo vào pad R bias và chân VCC | R 120R xoay ngang giữa A và B, hai nhánh vuông góc; mỗi net một đoạn chéo 0.365 mm ngoài pad; board rộng thêm 0.75–1.25 mm | T38–T40, T50 |
| Lõi ESP32, microSD | EN và GND vào chân module, pad tụ lệch trục; pull-up của thẻ chéo vào pad | `z:` ở từng chỗ; T43 xếp lại hàng pull-up; tụ 10u của thẻ dời 0.2 mm cho thanh +3V3 vào đúng trục pad | T21–T23, T27, T40, T42–T44, T49, T50 |

Tám thiết kế gốc (T01, T09, T10, T14, T18, T24, T29, T38) trước đây viết tay từng toạ độ; nay sinh từ chính các khối trên (`_src/batch_h.py`) để không lệch khỏi khối đã sửa.

Cái giá, đo trên 50 board:

- 14 board to ra 0.1–2.0 mm mỗi chiều (T32 cao thêm 2.0 mm, T38 rộng thêm 1.25 mm); tổng diện tích tăng 1.1 %. Số đoạn track 1978 → 2104 vì mỗi `z:` là ba đoạn.
- Điểm: 9 thiết kế giảm (T44 −1.1, T43 −0.7, T50 −0.5, T49 −0.2, năm thiết kế −0.1), 7 thiết kế tăng 0.1–0.2; trung bình 97.71 → 97.67. Phần giảm là do tụ phải lùi xa chân nguồn thêm 0.2–0.35 mm.
- Tụ treo trên nhánh cụt dài thêm ở hai khối (mục C): tụ ra AMS1117 2.4 → 2.75 mm, tụ bulk của khối USB + CH340C 2.83 → 3.04 mm.
- **Linh kiện vệ tinh xa pad đích hơn.** 114 tụ và điện trở xa pad đích hơn trước (trung vị thêm 0.36 mm), 15 cái gần hơn. Lớn nhất: hai pull-up của T43 xa thêm 1.5 mm (0.9 → 2.5 mm);
  ở 12 thiết kế có lõi STM8, tụ VCAP từ 0.68 lên 1.23 mm và R kéo NRST từ 0.58 lên 1.37 mm; 17 tụ của LDO xa thêm 0.19–0.36 mm.
  Lý do là hình học: đoạn chéo nằm ngoài pad thì khe giữa hai mép pad phải rộng ít nhất bằng độ lệch cộng bề rộng track; trước đây đoạn chéo đâm thẳng vào pad nên khe ngắn hơn.
  Trừ những cái vốn đã ngoài ngưỡng từ trước (ba tụ 10u của thẻ microSD, nhóm RC của T46, diode của T33), mọi cái vẫn trong ngưỡng "tốt" đo từ board ngoài (tụ decoupling 1.5 mm), nên điểm hầu như không đổi; nhưng đây là đánh đổi thật giữa hai luật.

Đạt phép kiểm nhưng vẫn nên biết khi nhìn ảnh (đếm lại trên board hiện tại, sau khi bỏ track GND ở mục G):

- 6 đoạn chéo lệch ngang dưới 0.2 mm: T36 hai chỗ 0.125 mm (bước chân SOT-23 1.9 mm, bước pad 0603 1.65 mm, điện trở phải nằm cân trên đường tải), T27 0.15, T37 0.175, T43 0.17, T44 0.135 mm.
- 109 trong 706 chỗ track rời pad chữ nhật rồi gập hoặc rẽ nhánh có đoạn thẳng ngoài pad ngắn hơn 0.2 mm (ngắn nhất 0.105 mm, luôn từ nửa bề rộng track trở lên). Trước khi bỏ track GND: 177 trong 890.
- 39 trong 304 via cách pad dán cùng net dưới 0.2 mm, 12 trong đó dưới 0.15 mm (gần nhất 0.125 mm). Trước khi bỏ track GND: 21 trong 233, 3 dưới 0.15 mm; phần tăng là via GND đặt sát pad theo quy ước ở mục G.
- 6 track vào chân tròn xuyên lỗ bằng đoạn chéo 45° hướng tâm (T26, T35, T38, T39, T43, T48; sau lần soát thứ tám T37 không còn, T43 thêm một: CLK rời chân header theo đường chéo).
- Pad GND của USB-C không còn track sang chân vỏ ô-van (trước đó là 34 đoạn track ngang dài 0.27 mm): chúng nối qua vùng đổ đồng.

![T22 trước và sau](../refkit/img/pad_entry_T22.png)

![T32 trước và sau](../refkit/img/pad_entry_T32.png)

## F. Cặp vi sai (lần soát thứ ba)

Chủ repo chỉ vào cặp D+/D− của T25 và hỏi vì sao không dùng công cụ đi cặp vi sai của KiCad. Câu trả lời có hai phần.

**Công cụ đó không gọi được từ `plan.json`.** Route → Route Differential Pair (phím 6) chỉ chạy tương tác bằng chuột. Trên KiCad 10.0.4: `kicad-cli pcb` chỉ có `drc`, `export`, `import`, `render`,
`upgrade`; `pcbnew` Python không lộ bộ định tuyến; IPC API chỉ có `RunAction` để bật một công cụ trong cửa sổ đang mở, bật xong vẫn phải có người đưa chuột.

**Nhưng cặp cũ đúng là không được vẽ như một cặp.** D+ và D− là hai route rời, mỗi route tự chọn điểm gập. Ở các bài USB nối thẳng CH340C chúng song song 9.2 mm nhưng khe 0.5 mm, gấp đôi bề rộng track;
ở T25 chúng rời IC ESD theo hai đường khác hẳn nhau. Bộ chấm chỉ đo lệch chiều dài nên không thấy gì: điểm của cả 8 thiết kế **không đổi một phần mười nào** trước và sau khi sửa.

Đã làm:

| Việc | Ở đâu |
|---|---|
| Route `"pair"`: cặp viết bằng **một** đường tâm; hai track song song, khe không đổi, gập cùng lúc, mỗi net một đuôi toả ra chân của nó | `refkit/route_lang.py` (`offset_pair`, `expand_pair`), `refkit/plan.py`, `refkit/author.py` (`Design.pair`) |
| Net class `DiffPair` (DP Width 0.25, DP Gap 0.25 mm) cho các cặp KiCad nhận ra theo tên: ai mở board và bấm phím 6 sẽ được đúng bề rộng và khe đó | `board.kicad_pro` của T03, T22, T24–T28, T37 |
| Phép đo: chép lại phép kiểm cặp vi sai trong DRC của KiCad 10.0.4 bằng Python thuần; `--kicad` chạy `kicad-cli pcb drc` với luật dò rồi so hai kết quả | `refkit/diffpair.py`; `pairs.json` của 8 thiết kế; `evidence/external/pairs.json` |
| `refkit.reference check` và CI từ chối khi `pairs.json` không thuộc đúng file board, hoặc phép đo Python khác con số của KiCad | `refkit/reference.py`, `refkit/selftest.py` |
| Bộ chấm ghi `tight_mm`, `tight_pct`, `gap_mm` cho từng cặp; không trừ điểm (xem dưới) | `refkit/score.py`, `metrics.diff_pairs` |
| Vẽ lại khối USB + CH340C (cả hai cách xoay chip) và đoạn sau IC ESD của T25 bằng route `"pair"` | `refdesigns/_src/common.py` (`usb_ch340_r0`, `ch340_r180`), `_src/batch_e.py` |

"Đi cặp" = tổng chiều dài hai net chạy song song, cùng lớp, khe đồng–đồng ≤ 0.3 mm, không có đồng khác chen giữa, so với net dài hơn (định nghĩa của DRC KiCad; ngưỡng 0.3 mm từ board ngoài):

| Thiết kế | Dài (mm) | Trước (commit `ed14abf`) | Sau | DRC KiCad sau: không ghép cặp / skew (mm) | Lệch chiều dài (mm) |
|---|---|---|---|---|---|
| T24, T26, T27, T37 | 15.70 | 0.91 mm = 5.7 % (và 9.24 mm ở khe 0.5 mm) | **10.34 mm = 65.9 %**, khe 0.25 mm | 5.3571 / −0.6022 | 0.73 → 0.60 |
| T28 | 14.13 | 1.29 mm = 8.9 % (và 6.05 mm ở khe 0.5 mm) | **8.84 mm = 62.6 %**, khe 0.25 mm | 5.2894 / −0.3394 | 0.63 → 0.34 |
| T25 | 15.97 | 1.00 mm = 6.0 % | **4.59 mm = 28.8 %**, khe 0.25 mm | 11.3743 / −0.0092 | 0.72 → 0.01 |
| T03 | 8.80 | 1.00 mm = 11.4 % | không đổi | 7.7932 / −0.8193 | 0.82 |
| T22 | 11.71 | 1.00 mm = 8.6 % | không đổi | 10.7057 / −0.5584 | 0.56 |
| 9 cặp USB ở 6 board ngoài | 5.99–43.18 | | 7.2–86.8 %, trung vị 56.2 %; khe chính 0.20–0.30 mm | khớp phép đo Python ở cả 9 | 0.00–2.82 |

Sau lần soát thứ bảy (mục J) chỉ cặp của T27 đổi: CH340C lùi xuống 1.3 mm nên cặp dài 17.00 mm, đi cặp 11.64 mm = 68.5 %; con số của DRC KiCad vẫn là 5.3571 / −0.6022, lệch chiều dài vẫn 0.60 mm.

Sau lần soát thứ tám (mục K) cặp của T24, T26, T27, T37 đi đúng giữa kênh dưới thân chip, nên hai đuôi rẽ vào chân 5/6 dài thêm 0.75 mm: T24, T26, T37 dài 15.84 / 16.45 mm, đi cặp 10.34 mm = 62.9 %; T27 dài 17.14 / 17.75 mm, đi cặp 11.64 mm = 65.6 %; DRC KiCad: không ghép cặp 6.1071 mm, skew −0.6022 mm ở cả bốn. T28 chéo sang W 0.6 mm (trước 0.4): dài 14.08 / 14.42 mm, đi cặp 9.13 mm = 63.3 %, DRC KiCad 5.2894 / −0.3394. T25 không đổi. Phần đi cặp không dài ra; cái được là cặp không còn đi dọc đầu pad của TXD, RXD, V3.

Kích thước board, số via và điểm của 8 thiết kế không đổi. Phép đo Python và DRC của KiCad cho cùng chiều dài không ghép cặp, tới 0.1 µm, ở 8 cặp của thiết kế tham chiếu và 11 cặp trên board ngoài (9 USB, 2 Ethernet).

Cách vẽ:

- **Chip không xoay** (T24, T26, T27, T37): cặp rời hai pad kề nhau B6/A7 của connector (bước 0.5 mm, đúng bằng bước cặp) và đi một đoạn thẳng 10.3 mm xuống dưới thân SOIC-16.
  Hàng chân nằm dọc ngay cạnh cặp, nên D+ rẽ vào chân 5 trước, D− đi tiếp 1.27 mm rồi rẽ vào chân 6. Pad thứ hai của D− (B7) nối vào đường cặp bằng một nhánh ngắn phía nam hàng pad.
- **Chip xoay 180°** (T28, T25): cặp gập 45° sang phía hàng chân tại đường giữa chân 5 và chân 6, rồi toả đối xứng 0.385 mm mỗi bên và vào đầu trong của hai pad theo trục pad.
  Một chỗ gập 45° làm track phía ngoài dài hơn 0.41 mm; T28 bù bằng cách đặt chữ U dài của connector về phía net kia.
- **Sau IC ESD** (T25): hai đường rời chân 1 và chân 3 của USBLC6 (cách nhau 1.9 mm), mỗi đường chéo vào trong 0.7 mm, gặp nhau ở đúng bước cặp rồi mới bắt đầu route `"pair"`.

Không ghép được, đã khai ở `accepted` của từng thiết kế:

- **T03, T22.** IC ESD đứng cách connector 2 mm, hai kênh của nó cách nhau 1.9 mm. T03 không có nơi nhận sau IC; T22 chỉ còn 2.2 mm tới chân IO19/IO20 của module (bước 1.27 mm).
  Phần "đi cặp" 1.0 mm là hai pad kề nhau của connector. Board ngoài cũng vậy ở đúng đoạn này: connector → IC ESD đi cặp 14.7 % ở ez-uart-adapter và 15.9 % ở RP2040-designguide
  (cùng connector HRO TYPE-C-31-M-12 và cùng USBLC6-2SC6); cặp USB của devkit ESP32-S3 (HeyPCB) 7.2 %.
- **RS-485 (T38, T39, T40, T50).** A và B song song, khe 1.7 mm, hai bên điện trở đầu cuối 120 Ω nằm ngang giữa chúng; chúng là ảnh gương của nhau nên lệch 0.00 mm. Không đi sát nhau.
  Ba board RS-485 ngoài: đi cặp 0 %, 0 % và 31.1 %. KiCad không coi `RS485_A`/`RS485_B` là cặp vi sai (tên phải có hậu tố `+`/`-` hoặc `P`/`N`), nên công cụ và các ràng buộc `diff_pair_*`
  của nó không áp dụng; muốn dùng thì phải đổi tên net trong dataset.

Chưa làm, cần chủ repo quyết:

- **Trừ điểm cặp không đi sát.** Hiện chỉ ghi số. Ở board ngoài, 3 trong 9 cặp USB đi cặp dưới 16 % chiều dài, nên một ngưỡng cứng sẽ phạt cả thiết kế thật; cần một luật biết phần nào *có thể* ghép.
- **Đổi tên net RS-485** trong `dataset/topologies.json` để KiCad nhận cặp.
- **Trở kháng.** Hai track 0.25 mm khe 0.25 mm trên board 2 lớp 1.6 mm: ước lượng IPC-2141 cho 154 Ω vi sai, chuẩn USB là 90 Ω. Chồng lớp này không chỉnh được về 90 Ω.
  Đường dài nhất 16 mm (trễ khoảng 0.1 ns) ngắn về điện so với cạnh 4–20 ns của USB full-speed nên chấp nhận được; không dùng cho high-speed.
- **Skew thật.** Con số lệch ở trên là hiệu tổng đồng của hai net, kể cả chữ U của connector. Đường tín hiệu thật dùng pad nào còn tuỳ chiều cắm đầu USB-C; chưa tính riêng cho từng chiều.

![T25 trước và sau](../refkit/img/cap-vi-sai-truoc-sau-T25.png)

![T24 trước và sau](../refkit/img/cap-vi-sai-truoc-sau-T24.png)

![T28 trước và sau](../refkit/img/cap-vi-sai-truoc-sau-T28.png)

## G. Pad GND không đi dây: via cạnh pad + zone (lần soát thứ tư)

Chủ repo: *"pad GND thì không cần phải tracing đâu, cứ đặt via gần và pour zone là được."* Trước đó mỗi pad GND dán đều có track: một nhánh cụt 1.0–1.6 mm tới via của nó,
hoặc một đường tới chân GND của connector. Zone GND đã đổ hai lớp và nối đặc từ đầu, nên các track ấy chỉ vẽ lại thứ đồng đổ đã có; chúng còn chiếm chỗ của tín hiệu và sinh thêm 458 chỗ track cắt mép pad phải soát.

| | Trước (commit `34ef3c4`) | Sau |
|---|---|---|
| Route GND có track | 316 (210 kèm via) | **0** |
| Đoạn track GND | 486 đoạn, 577.7 mm | **0** |
| Pad GND dán có track chạm vào | 346 / 388 | **0 / 388** |
| Via GND | 210 | 281 |
| Mép pad → via hoặc chân xuyên lỗ GND gần nhất, nhìn thẳng tới được trên đồng | không đo | trung vị 0.27 mm, 90 % trong 0.40 mm, xa nhất 0.93 mm; 383/388 pad trong 0.5 mm |
| Pad nối tới: via / chân xuyên lỗ GND / via tản nhiệt nằm trong pad | | 319 / 60 / 9 |
| Tổng track của 50 thiết kế | 2106 đoạn, 4275.4 mm | 1620 đoạn, 3697.6 mm |
| Chỗ track cắt mép pad cùng net | 1717 | 1259 (đều vuông góc, đúng trục) |
| Khe hở của zone GND | 0.5 mm (mặc định KiCad) | 0.25 mm |
| Đảo đồng GND trên F.Cu (track khác net cắt vùng đổ đồng) | 129 đảo; 23 thiết kế liền một khối | 80 đảo; 36 thiết kế liền một khối |
| Mặt GND B.Cu liền một khối | 49 / 50 (T23 có 2 đảo) | 50 / 50 |
| DRC native | 0 lỗi, 0 chưa nối | 0 lỗi, 0 chưa nối |
| Điểm | trung bình 97.67, thấp nhất 89.4 | không thiết kế nào đổi điểm |

Bài toán gặp khi bỏ track:

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| G1 | Bỏ track rồi DRC báo chân VSS của STM8 **chưa nối**: khe hở zone mặc định 0.5 mm. Đầu pad TSSOP bước 0.65 mm chỉ cách góc hai pad bên cạnh 0.45 mm, nên đồng đổ không chạm được nó ở điểm nào | Khe hở zone 0.25 mm, ghi trong `refkit/plan.py` và `limits.json` (`ground_house.zone_clearance_mm`); 12 board ngoài dùng 0.2–0.508 mm, nhiều nhất 0.254 mm. Zone vẫn nối đặc | cả 50 thiết kế |
| G2 | "Via gần" chưa có số đo. Bỏ track xong, 98/388 pad có via gần nhất xa hơn 1.0 mm (xa nhất 20.7 mm: pad vỏ khe thẻ ở T43), mà DRC vẫn sạch vì đồng đổ nối tất cả | `refkit/ground.py`: đọc từng đa giác fill của zone, tìm via hoặc chân xuyên lỗ GND gần mép pad nhất trên cùng đảo đồng. Thêm hoặc dời via tới khi cả 388 pad trong 1.0 mm | `refkit/ground.py`; số via GND từ 210 lên 281 |
| G3 | Khoảng cách thẳng chưa đủ: via có thể ở gần mà giữa nó và pad là **đồng khác net** (một pad, một track cùng khe hở quanh nó), đồng đổ phải đi vòng | Phép đo chỉ tính via mà một đoạn thẳng từ pad tới nó nằm trọn trên đồng của đảo (không cắt mép đa giác fill; đoạn thẳng được rời pad ở điểm gần via nhất, ở tâm hoặc ở trung điểm một mép pad). Pad không có via nào như thế bị báo "đi vòng" và phải có via riêng | `refkit/ground.py` (`Islands.clear`); phép thử đảo chữ U trong `refkit/selftest.py` |
| G4 | Hai pad GND kề nhau, mỗi pad một nhánh cụt và một via | **Một via trong khe giữa hai pad**: chân GND của LDO và tụ của nó (khe 1.03 mm, via cách hai pad 0.20–0.24 mm); chân VSS và tụ VCAP của STM8 (0.30 / 0.38 mm), thay cho via dưới thân chip; hai điện trở CC của USB-C (0.43 mm mỗi bên). Vòng tụ–chân khép kín ngay trên đồng đổ F.Cu | khối AP2112K, AMS1117, STM8, USB-C trong `_src/common.py` |
| G5 | Pad GND **bị vây kín**: tụ 100n của module ESP32. Bắc là mép board, đông là chân 1 của module (khe 0.63 mm), tây là pad GND của tụ 10u (khe 0.60 mm); một via cần khe 0.9 mm | Via chung của hai tụ đặt trong hốc giữa bốn pad của chúng: 0.13 mm tới hai pad GND, 0.24 mm tới pad +3V3, tính bằng `python -m refkit.ground board --via x,y`. Cách kia là dời tụ 10u ra 0.3 mm cho via nằm giữa hai pad GND: đã dựng thử, 9 thiết kế mất 0.4–2.1 điểm (`P_SAT_GAP`, `R_DECOUPLE_PATH` của tụ 10u) và T40, T49 phải dời thêm linh kiện; không dùng | 9 thiết kế ESP32 |
| G6 | Via đặt cạnh pad vỏ khe thẻ microSD bị DRC báo `items_not_allowed`: footprint DM3AT vẽ sẵn **năm vùng cấm đồng**, công cụ của nhánh này không đọc chúng | `refkit/board.py` đọc vùng cấm của board lẫn của từng footprint (`Board.keepouts`); `--spots` và `--via` loại các vị trí đó. Via của pad 10 và pad vỏ góc SE đặt dọc cạnh khe thẻ, giữa các vùng cấm | T43, T44, T50 |
| G7 | Hai pad GND cùng số của một nút nhấn cách nhau 4.9–6.3 mm; pad GND của tụ 10u và pad VSS của khe thẻ cách nhau 2.65 mm | Không via nào gần được cả hai (2.65 − 0.6 = 2.05 mm, chia đôi còn 1.03 mm mỗi bên): mỗi pad một via | 12 nút nhấn; T44, T50 |
| G8 | Dòng tải hồi về GND không còn track rộng | Chân S của mỗi MOSFET có một via ngay cạnh cộng đồng đổ F.Cu. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo IPC-2221; topology không cho dòng tải nên đã khai ở `unverified`. Từ lần soát thứ sáu (mục I) chân S ở T30–T33, T37 có hai via, vì đồng đổ F.Cu không còn nối các chân S với nhau | T29–T33, T37 |
| G9 | Có nên trừ điểm board còn track GND không | Không. Trên 12 board ngoài, 155/199 pad GND nằm trên vùng đổ đồng (77.9 %) vẫn có track GND, 11/12 board có track GND, và chỉ 44/338 pad nối thuần bằng đồng đổ. "Không track GND" là chuẩn riêng của `refdesigns/` (`refkit.reference check`), không phải luật chấm. `R_GND_TIE` chỉ trừ khi pad cách mọi via hơn 2 mm, ngưỡng lấy từ chính 12 board đó (61.3 % trong 2 mm, 81.3 % trong 4 mm) | `refkit/limits.json`, `evidence/external/ground.json` |
| G10 | Đồng đổ F.Cu **không phải một khối**: track tín hiệu cắt nó thành đảo, và con số "via gần" không cho thấy điều đó. 14/50 thiết kế có 2–7 đảo F.Cu | `python -m refkit.ground board --islands` in từng đảo (diện tích, số via, số chân xuyên lỗ, pad nằm trên nó); `--png` vẽ vùng đổ đồng thật. Quy ước buộc mỗi pad có via **trên chính đảo của nó**, nên đảo nào có pad cũng có đường xuống B.Cu. Mặt GND B.Cu liền một khối trên cả 50 thiết kế (đồng phủ 28.6–96.4 % diện tích board, trung vị 88.6 %). 18 đảo có pad chỉ treo trên **một** via: 11 pad tụ, 2 điện trở, 2 chân GND của USBLC6, 2 pad vỏ khe thẻ, 1 chân S của MOSFET (Q2 của T33) | `refkit/ground.py` (`islands_report`), phép thử trong `refkit/selftest.py`; T20, T22, T24–T28, T31–T33, T37, T44, T46, T50 |

Viết trong `plan.json` (và `Design.gv` của `refkit/author.py`):

```json
{"net": "GND", "via_at": ["C1.2", "s 1.05"], "why": "Via hồi của tụ ngay dưới pad GND."}
```

`via_at` là lời chỉ chỗ: pad mà via phục vụ, rồi các bước đi; via nằm ở điểm cuối và không có track nào được vẽ.

Còn lại, cần biết:

- 1.0 mm là cách nhánh này diễn giải chữ "gần", không lấy từ chuẩn nào. Ở board ngoài, 47.7 % số pad chỉ nối bằng đồng đổ có via trong 1.0 mm (trung vị 1.19 mm).
- Phép đo "nhìn thẳng" dùng đa giác fill lưu trong file board; nó không tính trở kháng hay điện cảm của đường hồi. Pad có nối thật hay không vẫn do DRC của KiCad phán.
- Zone nối đặc: tốt về điện, khó hàn tay hơn nan nhiệt. Chưa có số đo nào về tombstone ở linh kiện 0603 có một pad nằm trên đồng đổ.
- Via dưới thân module ESP32, nút nhấn và khe thẻ: footprint KiCad cho phép; bản vẽ của nhà sản xuất chưa được đối chiếu (`unverified`).
- Chân S của MOSFET ở T33 (Q2) khi đó nằm trên một đảo F.Cu 11.8 mm² chỉ có một via: toàn bộ dòng tải của kênh đó về B.Cu qua một lỗ 0.3 mm (khoảng 1.5 A ở mức tăng 10 °C theo IPC-2221).
  Trước khi bỏ track nó cũng chỉ có một via. Lần soát thứ sáu (mục I) đã đặt via thứ hai ở mọi chân S của T30–T33 và T37.

Bốn ảnh dưới do `python -m refkit.ground board --png` vẽ từ file board trước (commit `34ef3c4`) và sau. Nền lục sẫm là vùng đổ đồng GND **thật** của F.Cu
(đa giác fill KiCad lưu trong file), không phải đường bao zone; pad GND lục sáng, via GND trắng, track GND cam, đồng net khác đỏ sẫm, track B.Cu xanh lam.
Vạch vàng nối mỗi pad GND với via được tính là chỗ nối đất của nó. Ở ảnh "trước", khoanh đỏ và vạch đỏ đánh dấu pad không có via hay chân xuyên lỗ GND nào
trong tầm nhìn trên vùng đổ đồng trong 1.0 mm: lúc đó nó nối bằng track. Khe hở quanh đồng khác net hẹp lại từ 0.5 xuống 0.25 mm; mép vùng đổ đồng vẫn cách mép board 0.3 mm ở cả hai ảnh.
Bốn ảnh này là board của lần soát đó: từ lần soát thứ sáu vùng đổ lùi khỏi mỗi track rộng đúng bằng bề rộng của track (ảnh ở mục I).

![T10 trước và sau](../refkit/img/pad-gnd-truoc-sau-T10.png)

![T30 trước và sau](../refkit/img/pad-gnd-truoc-sau-T30.png)

![T39 trước và sau](../refkit/img/pad-gnd-truoc-sau-T39.png)

![T21 trước và sau](../refkit/img/pad-gnd-truoc-sau-T21.png)

## H. Không track nào đi qua bụng linh kiện (lần soát thứ năm)

Chủ repo chỉ ra ở T27: đường RTS chui giữa hai pad của điện trở base R4 thay vì các linh kiện được xếp cách nhau cho track đi giữa chúng.
Đây không phải sơ suất ở một board: mục B của tài liệu này từng ghi "trước khi đặt via, tìm một đường cùng lớp đi dưới thân linh kiện" và coi điện trở vắt ngang một track là kỹ thuật.
DRC không báo vì khe 0.85 mm giữa hai pad 0603 đủ luật cho một track 0.2–0.4 mm; bốn lần soát trước không hỏi câu này.

**Bụng** của một linh kiện là vùng giữa các pad dán của nó, trên chính lớp có pad: bao lồi của tâm các pad (linh kiện hai pad: cả hai pad và khe giữa chúng).
`python -m refkit.geometry board.kicad_pcb` nay báo:

- `under_body` (lỗi chặn): track hoặc via **khác net** đi qua bụng của bất kỳ linh kiện nào; và track **cùng net** đi qua bụng một linh kiện có không quá 6 pad dán mà không phải cầu nối hai pad cùng net của nó.
- `under_own` (chỉ ghi nhận): cầu nối hai pad cùng net của một linh kiện, track của một IC đi giữa các hàng chân của chính nó, via cùng net dưới thân linh kiện.
- `--bellies anh.png` vẽ bụng từng linh kiện lên ảnh board: tô đỏ là bụng có lỗi chặn, viền vàng là bụng chỉ có đồng của chính linh kiện.

Track ở lớp B.Cu đi dưới một linh kiện nằm ở F.Cu không tính: nó không nằm giữa các pad.

| | Trước (commit `2a7c687`) | Sau |
|---|---|---|
| Lỗi chặn `under_body` | 45 chỗ ở 19 thiết kế (42 track khác net, 3 track cùng net không phải cầu nối) | **0** |
| Linh kiện hai pad có track khác net đi giữa hai pad | 42 / 309 (13.6 %) | **0 / 309** |
| Cùng tỉ lệ ở 12 board tham chiếu ngoài | | 32 / 324 (9.9 %), ở 6/12 board |
| Mục chỉ ghi nhận `under_own`: cầu nối / track của IC / via | 29 / 59 / 68 | 29 / 52 / 69 |
| Via trên net tín hiệu và nguồn | 23 ở 13 thiết kế | 30 ở 16 thiết kế |
| Board | | 8 to ra 0.6–4.4 mm một chiều (T37 và T46 cả hai chiều); T31 đổi từ 21.5 × 24.0 sang 19.0 × 27.0 mm |
| Tổng track của 50 thiết kế | 1620 đoạn, 3697.6 mm | 1639 đoạn, 3832.7 mm |
| DRC native | 0 lỗi, 0 chưa nối | 0 lỗi, 0 chưa nối |
| Điểm của 19 thiết kế được sửa | trung bình 96.92 | trung bình 96.12 (5 tăng, 2 giữ nguyên, 12 giảm) |
| Điểm của cả 50 thiết kế | trung bình 97.67, thấp nhất 89.4 | trung bình 97.37, thấp nhất 86.4 |

Từng thiết kế:

| Thiết kế | Track nào đi qua bụng nào | Sửa thế nào | Board (mm) | Via tín hiệu + nguồn | Điểm |
|---|---|---|---|---|---|
| T01, T02, T06, T13, T14, T15, T50 | Tuyến nối hai pad VBUS chui giữa hai pad của cả hai điện trở CC | Tuyến đó vòng phía nam hai điện trở, ngoài cả hai linh kiện; nhánh đi tiếp tách ra bằng chữ T | T01, T02, T06: dài thêm 0.6; còn lại không đổi | không đổi | T01 99.6 → 98.1, T02 100 → 99.1, T06 100 → 99.7, T13 100 → 100, T14 99.7 → 99.4, T15 100 → 99.9, T50 94.1 → 94.0 |
| T20 | +5V sang header SWIM chui giữa hai pad của R nối tiếp | +5V đi vòng quanh nút theo mép S và E; nhánh cũ dừng ở pull-up | 21.9 × 18.5 → 21.9 × 19.1 | 0 → 0 | 99.8 → 98.7 |
| T46 | +5V chui giữa hai pad của bốn R nối tiếp | +5V là thanh cái dọc mép W-S-E, ba ngón đi lên giữa các nút; pull-up nằm ngay trên pad nút | 38.5 × 19.5 → 39.8 × 20.9 | 0 → 0 | 89.4 → 90.0 |
| T26 | UART_RX chui giữa hai pad của R 1k trên đường UART kia | Hai đường UART vào chân 2/3 của STM8 từ phía ngoài: chúng lồng nhau, không cần đổi chỗ. R 1k đứng nối tiếp trên làn của nó | không đổi | 1 → 1 | 96.1 → 97.0 |
| T27 | RTS chui giữa hai pad của R base | R base nằm hẳn một phía của đường RTS; nhánh DTR tới nó nhảy 2.6 mm qua B.Cu | không đổi | 4 → 6 | 89.8 → 87.0 |
| T31 | PWM3 chui giữa hai pad của bốn điện trở kênh | Chip xoay -90°, ba kênh xếp 3-2-1, connector tải xoay 180°: ba đường PWM đi thẳng. NRST lên F.Cu, SWIM nhận via thay cho NRST | 21.5 × 24.0 → 19.0 × 27.0 | 1 → 1 | 98.2 → 98.0 |
| T32 | như T31 | Không hướng xoay nào khớp bốn kênh: PWM3 nhảy 8.7 mm qua B.Cu | không đổi | 1 → 3 | 98.2 → 94.5 |
| T37 | PWMR chui giữa hai pad của bốn điện trở kênh | PWMR nhảy 8.6 mm qua B.Cu. Cùng lúc hai đường UART lên F.Cu (qua header UART, vào chân 2/3 từ phía ngoài) và +5V của MCU đi làn ngoài cùng dọc cạnh W, bỏ được hai via UART | 22.6 × 44.8 → 23.25 × 47.3 | 3 → 3 | 94.1 → 94.3 |
| T33 | LOAD1 chui giữa hai pad của diode D2; +5V đi trong khe giữa hai pad của D1 | D2 đứng thẳng dưới chân D của Q2, hẳn về phía E của đường tải; +5V của nó vòng phía nam hàng chân connector | không đổi | 1 → 1 | 96.7 → 98.2 |
| T36 | LOAD_HS đi dưới thân P-MOS và giữa hai pad của R kéo gate | Xếp lại thành một chuỗi thẳng theo chiều dòng, chân D quay về connector tải | 17.5 × 9.6 → 21.9 × 9.6 | 0 → 0 | 100 → 100 |
| T41 | SDA chui giữa hai pad của pull-up SCL | Hai pull-up nằm trong hành lang giữa SDA và SCL; +3V3 của pull-up thứ hai lấy từ chân xuyên lỗ của header qua một via | không đổi | 0 → 1 | 99.8 → 98.5 |
| T43 | D0 và CS chui giữa hai pad của hai pull-up; CLK chui giữa hai pad của tụ 10u và tụ 100n; +3V3 đi trong khe của một pull-up | Hàng pad của thẻ lùi 1.9 mm, mỗi đường một làn riêng; D0 đi 12 mm trên B.Cu từ chân xuyên lỗ của header; CLK vòng ngoài pad GND của hai tụ | 17.0 × 26.7 → 17.0 × 28.6 | 0 → 1 | 93.2 → 86.4 |
| T49 | VIN_ADC chui giữa hai pad của tụ EN; +3V3 chui giữa hai pad của R cầu chia | Phía bắc hàng chân chia ba cột (3V3, EN, cầu chia); VIN lấy từ chân xuyên lỗ của connector qua một via | không đổi | 0 → 1 | 92.7 → 93.4 |

Bài toán gặp khi sửa:

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| H1 | "Bụng" là gì để máy kiểm được, và cái gì dưới thân linh kiện là bình thường | Bao lồi của tâm các pad dán, từng lớp một. Chân 2 nối tab của SOT-223, EN nối VIN dưới SOT-23-5, đường dữ liệu xuyên IC ESD, hai pad cùng số của nút nhấn là **cầu nối** của chính linh kiện: ghi nhận, không chặn. Track của một IC giữa hai hàng chân của nó và via cùng net cũng chỉ ghi nhận. Phép thử: `track_under_part` của `refkit/mutate.py` vẽ một track qua bụng một tụ, `refkit/selftest.py` kiểm rằng nó bị bắt, rằng cùng track đó ở B.Cu không bị tính, và rằng cầu EN–VIN của T10 không bị coi là lỗi | `refkit/geometry.py` (`belly`, `_under`, `belly_stats`, `bellies`) |
| H2 | Chỗ bắt chéo tưởng là bắt buộc hoá ra do một lựa chọn trước đó tạo ra | T26: hai đường UART từng vào chân 2/3 của STM8 từ đầu trong của pad, dưới thân chip; đi lối đó thứ tự bị đảo nên phải có R vắt ngang để đổi chỗ. Vào từ phía ngoài thì làn ngoài ở CH340C (chân 2, phía trên) tới đúng chân thấp hơn ở STM8 (chân 3): không còn gì để đổi. Đường UART_TX từ R tới chân ngắn từ 5 mm xuống 2.6 mm, điểm tăng 0.9 | T26; cùng cách vào chân ở T37 |
| H3 | Chỗ bắt chéo có thật: mạch tự nạp DTR/RTS của T27 | Chứng minh trước khi đặt via: quanh hai net DTR và RTS có ba linh kiện (CH340C, Q1, Q2) cùng phải nối ra module; thứ tự chân B-C-E của SOT-23 và chân 13/14 của CH340C cho hai linh kiện "quay về W", một "quay về E", mà mỗi mặt của sơ đồ phẳng chỉ chứa được hai. Một chỗ đổi lớp là bắt buộc. Đặt nó trên DTR (net được chip kéo), không trên EN hay nút base: hai via, 2.6 mm B.Cu | T27 |
| H4 | Thứ tự chân IC không khớp thứ tự hàng kênh | Liệt kê thứ tự ở bốn hướng xoay (B20). T31: -90° khớp, viết khối `stm8_north` (khối `stm8_west` quay theo chip); chân PA3 và PD4 ở hai góc chip rời pad sang ngang rồi đi xuống dọc hai đầu chip. T32: không hướng nào khớp, giữ chip và cho PWM3 đổi lớp. T37: xoay chip thì UART, NRST, SWIM và nguồn MCU cùng phải đổi lớp (ước tính 2 via tín hiệu + 1 via nguồn và 20 mm B.Cu); giữ chip, PWMR đổi lớp | T31, T32, T37; `_src/common.py` |
| H5 | Nguồn chạy ngang cắt các cột tín hiệu chạy dọc | Nguồn đi theo mép board và đi lên giữa các nút (B21). T46: bước nút từ 8.5 lên 9.3 mm để khe giữa pad hai nút đủ cho ngón 0.4 mm với 0.3 mm mỗi bên; board rộng thêm 1.3 mm, cao thêm 1.4 mm. Đường +5V dài hơn: T20 mất 1.7 điểm đi dây, T46 mất 0.75 điểm đi dây ở `R_DETOUR` | T20, T46 |
| H6 | T37: bỏ PWMR khỏi bụng điện trở tốn hai via, tổng thành năm via tín hiệu | Tìm via khác bỏ được: hai via UART tồn tại vì +5V của MCU vòng phía bắc chip chắn đường từ header UART. Cho +5V của MCU đi làn ngoài cùng dọc cạnh W (từ tụ bulk, phía ngoài header UART), UART đi qua chân xuyên lỗ của header rồi vào chân STM8 từ phía ngoài. Header UART phải nằm hẳn trên R kéo NRST và cách courtyard của CH340C: board cao thêm 2.5 mm, rộng thêm 0.65 mm; tổng via giữ ở 3 | T37 |
| H7 | Tuyến nối hai pad VBUS: đi vòng thì dài hơn và sát mép S | Vòng phía nam hai điện trở CC ở y = 12.2; T01, T02, T06 dài thêm 0.6 mm để tuyến còn cách mép 1.0 mm. Trừ 0.1–3.2 điểm đi dây ở `R_DETOUR` ở sáu trong bảy thiết kế | T01, T02, T06, T13, T14, T15, T50 |
| H8 | Sửa xong có thiết kế mất nhiều điểm | T43 mất 6.8 điểm: lùi hàng pad thẻ cho mỗi đường một làn riêng thì tụ 10u cách pad VDD 4.5 mm (`P_SAT_GAP` -7.1, `R_DECOUPLE_PATH` -10), cộng một via trên D0. Chấp nhận và ghi ở `accepted`; chưa tìm được cách xếp nào giữ tụ 10u trong 3 mm mà không đường nào đi giữa pad | T43 |
| H9 | Có nên trừ điểm board được chấm khi có track đi qua bụng linh kiện không | Chưa. 6/12 board ngoài có, kể cả linh kiện 0402 và 0603 (OLIMEX ESP32-POE: 23/96 linh kiện hai pad); 6 board còn lại không có chỗ nào (bitaxe: 0/68, RP2040 design guide: 0/25). Đủ để nói người làm cẩn thận tránh nó, chưa đủ để gọi là lỗi. `under_body` là chuẩn riêng của `refdesigns/` (`refkit.reference check`), bộ chấm chỉ ghi `metrics.geometry` | `evidence/external/geometry.json` (mục `under_body`) |

Còn lại, cần biết:

- `under_own` không chặn và vẫn còn 148 mục (150 ngay sau lần soát này): 29 cầu nối, 51 track của một linh kiện nhiều chân giữa các hàng chân của nó, 68 via cùng net (chi tiết ở mục C). Cặp USB vẫn đi dưới thân CH340C ở 6 thiết kế, PWM vẫn đi dưới thân STM8 ở T30, T32, T33, T37.
- Phép kiểm chỉ xét pad dán. Track đi giữa hai chân xuyên lỗ của một header (T43: +3V3 giữa chân 3 và 4) và track dưới thân nhựa của connector JST (T31, T33) không bị tính.
- Bụng tính theo tâm pad, không theo thân linh kiện: track đi sát cạnh ngoài của một pad, dưới mép thân, vẫn đạt. Ở các làn mới xếp, khe giữa track và pad khác net nhỏ nhất là 0.22 mm (luật 0.2 mm): đường RTS dưới R base của T27 và ngón +5V cạnh pad nút của T46.
- Bảy via thêm chưa được kiểm về dòng: via nguồn ở T41, T49 và via trên DTR, PWM, D0 đều là via 0.6/0.3 mm.
- Đồng đổ F.Cu bị chia thêm: 19 thiết kế có 2–6 đảo (trước: 14 thiết kế), vì các tuyến đi vòng khép kín thêm vùng (vòng VBUS quanh hai điện trở CC ở sáu thiết kế USB-C, thanh cái +5V của T46). Đảo nào có pad cũng có via; mặt GND B.Cu vẫn liền một khối ở cả 50 thiết kế; 20 đảo có pad chỉ treo trên một via (trước: 18). Sau lần soát thứ sáu: 20 thiết kế có 2–6 đảo, 19 đảo một via (mục I). Sau lần soát thứ bảy: 14 thiết kế có 2–5 đảo, 10 đảo một via, vì vòng VBUS quanh hai điện trở CC không còn (mục J).
- T31 có đường +5V của tải dài 34 mm; T20 và T46 có đường +5V dài 46 và 91 mm đi quanh mép board. Sụt áp và nhiễu trên các đường đó chưa tính.

Sáu ảnh dưới do `python -m refkit.geometry board --bellies` vẽ từ file board trước (commit `2a7c687`) và sau; đó không phải ảnh chụp màn hình KiCad. Mỗi net một màu, track B.Cu sẫm hơn, via trắng.
Hình viền xám mảnh là bụng từng linh kiện; tô đỏ và khoanh đỏ là bụng có track khác net đi qua; viền vàng là bụng chỉ có đồng của chính linh kiện.

![T27 trước và sau](../refkit/img/bung-linh-kien-truoc-sau-T27.png)

![T26 trước và sau](../refkit/img/bung-linh-kien-truoc-sau-T26.png)

![T31 trước và sau](../refkit/img/bung-linh-kien-truoc-sau-T31.png)

![T33 trước và sau](../refkit/img/bung-linh-kien-truoc-sau-T33.png)

![T46 trước và sau](../refkit/img/bung-linh-kien-truoc-sau-T46.png)

![T36 trước và sau](../refkit/img/bung-linh-kien-truoc-sau-T36.png)

## I. Vùng đổ đồng cách track nguồn đúng bằng bề rộng track (lần soát thứ sáu)

Chủ repo: *"nếu pour zone cho trace nguồn với độ rộng w thì clearance phải bằng với w."* Trước đó zone GND có một khe hở 0.25 mm cho mọi thứ (mục G1): track tải 0.8 mm của một MOSFET
và track tín hiệu 0.2 mm đều có đồng đổ đứng cách 0.25 mm. DRC không báo vì 0.25 mm lớn hơn luật 0.2 mm; năm lần soát trước không hỏi câu này.

Cách nhánh này đọc yêu cầu, và chỗ chủ repo cần xác nhận (mục 6 của `refkit/EVALUATION.md`):

- Áp cho **mọi track rộng hơn 0.25 mm**, không lọc theo lớp net của dataset. Lý do: các net tải (LOADn, LED_x, VEXT, LOAD_HS, BUZ_N) và net V3 mang lớp `signal` trong dataset nhưng chính là đường dòng lớn;
  lọc theo lớp `power` sẽ bỏ sót đúng những track rộng nhất. Hệ quả: cặp RS-485 rộng 0.3 mm ở T38, T39, T40, T50 cũng có khe 0.3 mm. Track 0.2 và 0.25 mm không đổi gì.
- Áp trên **cả hai lớp**, cho mọi zone.
- Chỉ nói về **track**: pad và via của net nguồn giữ khe hở gốc 0.25 mm của zone.

| | Trước (commit `24a48e3`) | Sau |
|---|---|---|
| Khe nhỏ nhất giữa đồng đổ và track rộng 0.3 / 0.4 / 0.5 / 0.6 / 0.8 mm | 0.25 mm ở cả năm bề rộng | **0.3 / 0.4 / 0.5 / 0.6 / 0.8 mm** |
| Đoạn track rộng hơn 0.25 mm có đồng đổ đứng gần hơn bề rộng của nó | 634 trong 670 đoạn (1709.6 trong 1745.7 mm), ở 48 thiết kế | **0** trong 672 đoạn |
| Luật khe hở trong thư mục thiết kế | khe hở zone 0.25 mm trong `board.kicad_pcb` | thêm `board.kicad_dru`: mỗi bề rộng track một luật riêng của KiCad (1–5 luật ở 48 thiết kế; T16, T17 không có track nào rộng hơn 0.25 mm) |
| DRC của KiCad trên board cũ kèm file luật mới | | T10: 8 lỗi `clearance`, T32: 24 lỗi ("rule 'pour_gap_track_0.5mm' clearance 0.5000 mm; actual 0.2505 mm"): DRC đọc luật và từ chối vùng đổ cũ |
| Via GND bị hở khỏi đồng đổ quá 0.06 mm | 0 trong 282 | 0 trong 296 (nếu chỉ đổi luật mà giữ layout: 22 via ở 10 thiết kế) |
| Chân S của MOSFET nằm trên đảo đồng chỉ có một via | 2 (Q3 của T31, Q2 của T33) | 0 (nếu chỉ đổi luật: 8) |
| Via GND | 282 | 296 |
| Thiết kế có `plan.json` thay đổi | | 11: sáu thiết kế dời một via 0.2 mm, bốn thiết kế đổi via ở chân S, T31 dời cả trunk |
| Đảo đồng GND trên F.Cu | 85 đảo; 19 thiết kế có 2–6 đảo | 92 đảo; 20 thiết kế có 2–6 đảo |
| Đảo có pad chỉ treo trên một via | 20, ở 15 thiết kế | 19, ở 13 thiết kế (8 đảo điện trở, 7 đảo tụ, 2 chân GND của USBLC6, 2 pad vỏ khe thẻ) |
| Vùng đổ F.Cu của 50 thiết kế | 14 708 mm² (trung vị 67.1 % diện tích board) | 14 159 mm², −3.7 % (trung vị 64.7 %) |
| Vùng đổ B.Cu | 19 823 mm², liền một khối ở 50/50 | 19 792 mm², −0.2 %, liền một khối ở 50/50 |
| Mép pad GND → via gần nhất nhìn thẳng tới được | trung vị 0.27 mm, xa nhất 0.93 mm | không đổi |
| Tổng track | 1639 đoạn, 3832.7 mm | 1641 đoạn, 3836.3 mm |
| Via trên net tín hiệu và nguồn | 30 ở 16 thiết kế | không đổi |
| Kích thước board | | không board nào đổi |
| DRC native | 0 lỗi, 0 chưa nối | 0 lỗi, 0 chưa nối |
| Điểm | trung bình 97.37, thấp nhất 86.4 | không đổi (T31: điểm đi dây 96.4 → 96.3 vì trunk dài thêm 3.6 mm; tổng vẫn 98.0) |

Từng thiết kế phải sửa layout:

| Thiết kế | Chỉ đổi luật thì hỏng gì | Sửa thế nào | Via GND |
|---|---|---|---|
| T10, T11, T14, T15, T28 | Via chung của chân GND AP2112K và tụ vào hở 0.10 mm vành: track VIN 0.5 mm chạy ngay trên nó, đồng đổ lùi tới cách tâm via 0.2 mm | Via lệch 0.2 mm về S so với trục pad chân GND; khe tới pad chân GND 0.22 mm, tới pad tụ 0.21 mm | không đổi |
| T37 (và T26, dùng chung khối) | Via của anode TVS hở 0.08 mm: trunk +5V 0.5 mm rời cathode ngay phía trên | Via lệch 0.2 mm về S | không đổi |
| T30, T32, T33, T37 | Via dưới chân S của mỗi MOSFET hở 0.19 mm (cổ track tải 0.6 mm ngay bên cạnh); các track tải 0.8 mm cách nhau 3.6 mm nên vùng đổ giữa chúng biến mất, chân S của kênh giữa thành đảo đồng riêng chỉ có một via | Hai via ở phía W của chân S, giữa chân S và chân G của kênh bên cạnh, nơi đồng đổ còn nguyên (khe tới pad 0.22 mm) | T30 6 → 8, T32 10 → 14, T33 6 → 8, T37 15 → 18 |
| T31 | Như trên; thêm nữa trunk +5V 0.8 mm chạy cạnh kênh 3: tâm via của R kéo R7 nằm ngoài đồng đổ (pad R7.2 mất chỗ nối đất: via gần nhất còn lại cách 10.5 mm, `R_GND_TIE` −0.56 điểm), via của tụ VDD hở 0.23 mm | Trunk dạt ra làn sát cạnh W (tâm cách mép board 1.0 mm) ngay sau chân GND của header; via của tụ VDD xuống dưới pad; hai via phía W của mỗi chân S | 8 → 11 |

Bài toán gặp khi làm:

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| I1 | KiCad không có chỗ nào ghi "khe hở zone = bề rộng track". Khe hở của zone là một số; khe hở của net class áp cho cả pad và track khác, không riêng vùng đổ; luật riêng (`.kicad_dru`) lọc được theo `B.Width` nhưng ràng buộc phải là hằng số | Mỗi bề rộng track có trên board một luật `(condition "A.Type == 'Zone' && B.Type == 'Track' && B.Width >= w && B.Width < w kế tiếp") (constraint clearance (min w))`. Các khoảng bề rộng không chồng nhau nên thứ tự luật không quan trọng. Một luật riêng **thay** khe hở gốc của zone chứ không cộng thêm, nên không viết luật cho track hẹp hơn 0.25 mm | `refkit/plan.py` (`pour_rules`), `board.kicad_dru` của từng thiết kế |
| I2 | Viết luật xong làm sao biết KiCad có theo: script `pcbnew` fill zone ngoài giao diện, và luật riêng chỉ có hiệu lực khi DRC engine đã nạp file `.kicad_dru` | Bốn phép kiểm độc lập. (1) Đo trên đa giác fill: khe nhỏ nhất quanh track 0.4 mm là 0.400 mm, quanh track 0.25 mm là 0.251 mm trên cùng board. (2) Chạy `kicad-cli pcb drc` trên board cũ kèm file luật mới: 8 lỗi ở T10, 24 ở T32, tên luật nằm trong thông báo. (3) `refkit.reference check` so `board.kicad_dru` với các bề rộng track của chính board, và `drc.meta.json` ghi SHA256 của file luật mà DRC đã chạy cùng: đổi file luật mà không chạy lại DRC thì bị từ chối. (4) `kicad-cli pcb drc --refill-zones --save-board` trên bản sao của T10, T32, T37, T50: KiCad tự fill lại cho đúng bảng khe đã lưu, 0 lỗi, 0 chưa nối | `refkit/ground.py` (`pour_gaps`), `refkit/reference.py`, `refkit/selftest.py` |
| I3 | "Trace nguồn" là net nào. Lớp `power` của dataset không có LOAD1–4, LED_R/G/B, VEXT, LOAD_HS: đúng những track rộng nhất | Lọc theo bề rộng, không theo tên hay lớp net. Trong 50 thiết kế mọi track rộng hơn 0.25 mm là đường nguồn hoặc đường tải, trừ cặp RS-485 0.3 mm. Khai rõ ở đầu mục này để chủ repo quyết | `refkit/plan.py`; `refkit/limits.json` (`ground_house.pour_gap_over_track_width`) |
| I4 | Đổi luật xong DRC vẫn sạch, điểm vẫn nguyên ở 49/50 thiết kế, quy ước "via trong 1.0 mm" vẫn đạt ở 49/50, mà 22 via GND đã nằm một phần ngoài đồng đổ: luật đồng–đồng chỉ đòi via cách track 0.2 mm, còn đồng đổ nay đứng cách track 0.4–0.8 mm. "Pad nối với via qua vùng đổ" chỉ còn là một dải đồng hẹp | Phép kiểm mới `via_cover`: với từng via GND, trên từng lớp có vùng đổ GND, đo mép đồng đổ gần tâm via nhất. Hở quá 0.06 mm là vi phạm quy ước (0.06 = khe hở gốc 0.25 trừ luật 0.2, cộng làm tròn). Dời via ra ngoài dải lùi: tâm cách mép track rộng w ít nhất w + 0.3 mm | `refkit/ground.py` (`via_cover`, `via_cover_problems`); đột biến `ground_via_beside_track` |
| I5 | Dòng tải hồi về GND: trước đây mỗi chân S có một via "cộng đồng đổ F.Cu". Khi hai track tải 0.8 mm cách nhau 3.6 mm đều đòi 0.8 mm mỗi bên, dải đồng giữa chúng còn 1.2 mm và mất hẳn ở chỗ chúng chụm về connector: vùng đổ quanh chân S của kênh giữa không còn lối ra, thành một đảo 9 mm² | Không trông vào đồng đổ F.Cu để chia dòng nữa: hai via ở mỗi chân S (khoảng 3.0 A theo IPC-2221, nhiều hơn track tải 0.8 mm khoảng 2.0 A). Hai đảo một via có từ trước lần soát này (Q3 của T31, Q2 của T33) cũng hết | khối `nmos_channel` trong `_src/common.py`; T30–T33, T37 |
| I6 | T31: trunk +5V của tải chạy dọc cạnh kênh 3, dải lùi 0.8 mm của nó phủ lên pad GND của R kéo, chân S và via của tụ VDD | Dời trunk, không dời ba kênh: sau chân GND của header nó chéo ra làn sát mép W (tâm x = 1.0 mm), dải lùi dừng ở x = 2.2 mm. Board giữ 19.0 × 27.0 mm; trunk dài thêm 3.6 mm (`R_DETOUR` của +5V 0.21 → 0.33) | T31 |
| I7 | Vùng đổ nhỏ đi là cái giá không tránh được | Đo và khai: F.Cu −3.7 % cả bộ; nhiều nhất ở board nhỏ có track 0.8 mm (T29 −17.9 %, T31 −14.9 %, T09 −13.1 %, T32 −10.8 %, T33 −10.3 %). B.Cu chỉ −0.2 % vì gần như không có track nguồn ở đó: 81 mm track 0.4–0.5 mm ở 9 thiết kế (T42: 45 mm), khe trong mặt GND dưới chúng rộng ra từ 0.9–1.0 lên 1.2–1.5 mm | `python -m refkit.ground board --islands --pour` |
| I8 | Có nên trừ điểm board được chấm khi đồng đổ đứng gần track hơn bề rộng của nó không | Không. Ở 12 board ngoài vùng đổ dùng một khe hở cho mọi bề rộng: chỉ 24.4 % của 1832 mm track rộng từ 0.4 mm (5 board) có khe không nhỏ hơn bề rộng track, không board nào giữ được ở mọi đoạn (bitaxe: track 1.5 mm cách đồng đổ 0.254 mm); net nguồn theo tên: 33.8 % của 965 mm. Đây là chuẩn riêng của `refdesigns/`; bộ chấm chỉ ghi `metrics.ground.pour_gap` | `evidence/external/ground.json` (mục `pour_gap`), `evidence/external/README.md` |

Còn lại, cần biết:

- Luật chỉ nói về track. Ở đầu một track rộng, vùng đổ quay lại cách **pad** 0.25 mm; pad nguồn lớn (chân header 1.7 mm, tab của AMS1117) vẫn có đồng đổ GND cách 0.25 mm. Muốn pad và via cũng theo bề rộng thì phải thêm luật cho `B.Type == 'Pad'`, và nhiều pad GND cạnh pad nguồn sẽ mất đồng đổ.
- `board.kicad_dru` có một luật cho mỗi bề rộng **đang có** trên board. Vẽ thêm trong KiCad một track rộng 0.7 mm thì nó rơi vào luật của 0.6 mm cho tới khi thêm luật; `refkit.ground --house` bắt được vì nó đo trên vùng đổ thật.
- Khe hở này không phải phép tính cách điện hay creepage: mọi net ở đây không quá 5 V. Nó cũng làm tăng trở kháng của track so với khi có đồng GND sát bên; chưa tính và chưa đo.
- Đồng đổ F.Cu chia thành nhiều đảo hơn (92 so với 85). Đảo nào có pad cũng có via; 19 đảo chỉ có một via, không đảo nào trong đó mang dòng tải.
- Dòng tải không có trong topology: "hai via ≈ 3.0 A" và "track 0.8 mm ≈ 2.0 A" là ước lượng IPC-2221 cho mức tăng 10 °C, khai ở `unverified`.
- Via ở phía W của chân S nằm giữa hai chân của hai SOT-23 kề nhau (khe tới chân G của kênh bên cạnh 0.28 mm, tới chân S 0.22 mm); chưa đối chiếu với yêu cầu solder mask của nhà sản xuất nào.

Bốn ảnh dưới do `python -m refkit.ground board --png` vẽ từ file board: nền lục sẫm là vùng đổ đồng GND **thật** của F.Cu. Vạch đỏ dọc tâm một track nghĩa là đồng đổ đứng gần hơn bề rộng của chính track đó;
khoanh đỏ là via GND bị hở khỏi đồng đổ hoặc pad GND không còn via trong tầm nhìn. Ảnh giữa của T32 và T31 là board dựng từ `plan.json` của commit trước bằng `refkit/plan.py` mới: chỉ luật thay đổi, layout chưa sửa.

![T10 trước và sau](../refkit/img/khe-dong-do-truoc-sau-T10.png)

![T32: trước, chỉ đổi luật, sau](../refkit/img/khe-dong-do-truoc-sau-T32.png)

![T31: trước, chỉ đổi luật, sau](../refkit/img/khe-dong-do-truoc-sau-T31.png)

![T29 trước và sau](../refkit/img/khe-dong-do-truoc-sau-T29.png)

## J. Dòng nguồn có thứ tự: nguồn cấp → (TVS) → pad tụ → pad tải (lần soát thứ bảy)

Chủ repo: *"dòng chảy có thứ tự từ nguồn cấp -> vào tụ -> pad tải"*, và khi nhìn ảnh T26: *"tại sao đang chạy thẳng lại rẽ nhánh vào diode TVS rồi rẽ ra chạy vào tụ ??"*.
Sáu lần soát trước không hỏi câu này. A10 đã đo "tụ treo trên nhánh cụt" (`cap_stub_mm`) nhưng phép đo đó không biết pad nào là nguồn: nó coi hai pad cùng net bất kỳ là hai đầu một đường,
nên tụ bulk treo ở pad VBUS trái (tải lấy nguồn từ pad VBUS phải) hay tụ ra của LDO đứng ở chân 2 (tải lấy nguồn từ tab) được liệt vào mục C là "chưa sửa", và TVS treo trên nhánh thì không được đo.

Quy ước mà nhánh này đọc từ hai câu trên, và chỗ chủ repo cần xác nhận (mục 6 của `refkit/EVALUATION.md`):

- **Tụ.** Với mỗi tụ có một pad trên net nguồn, mọi đường đồng (track, via, pad; không tính vùng đổ) từ nguồn cấp của net tới pad tải mà tụ phục vụ phải đi qua pad tụ.
  Tụ decoupling (có `target` là một chân IC) phục vụ chân đó; tụ bulk ở connector và tụ ra của LDO phục vụ mọi tải của net.
- **TVS.** Diode TVS hai chân đứng **nối tiếp trên đường đồng**: mọi đường từ nguồn tới mọi pad tụ và pad tải của net đi qua pad cathode của nó. Không nhánh rẽ nào vào TVS.
- **Chân nguồn của IC ESD** (USBLC6, chân 5) là pad cụt, bị hai đường dữ liệu của chính IC kẹp hai bên: không đi xuyên được trên một lớp. Nó phải rẽ ra **trước mọi linh kiện khác**: trên đường từ nguồn tới nó không có pad tụ, pad TVS hay pad tải nào.
- Chỉ xét net lớp `power` của dataset. Nguồn của một net suy từ topology: chân ra của ổn áp; nếu không có thì đầu ra của phần tử nối tiếp (cathode Schottky, ferrite, P-MOS chống ngược cực);
  nếu không có thì connector cấp nguồn đầu tiên. Connector USB-C có **hai** pad VBUS: cả hai là nguồn.
- Trunk được phép chia nhánh **sau** tụ bulk (mỗi IC một nhánh, tụ decoupling của IC nằm trên nhánh đó). Cái bị cấm là nhánh rẽ vào một tụ hay một TVS rồi quay ra.

| | Trước (commit `4ea4bda`) | Sau |
|---|---|---|
| Tụ trên net nguồn đứng đúng trên đường nguồn → tải | 79 trong 95 | **95 trong 95** |
| TVS đứng nối tiếp trên đường | 2 trong 10 (T03, T22) | **10 trong 10** |
| Chân nguồn IC ESD rẽ ra trước mọi linh kiện khác | 3 trong 3 | 3 trong 3 |
| Cặp (linh kiện, pad phía sau nó) không còn đường đồng nào đi tắt | 83 trong 145 | **145 trong 145** |
| Thiết kế có linh kiện đứng sai thứ tự | 14 (T02, T06, T12–T15, T22, T24–T28, T37, T50) | **0** |
| Tuyến nối hai pad VBUS của USB-C | 9 thiết kế: 0.25 mm × 7.4 mm phía bắc hàng pad (14.5 mΩ); 7 thiết kế: 0.4 mm vòng phía nam hai điện trở CC | cả 16: phía bắc hàng pad, 0.4 mm, hai cổ 0.25 mm × 0.79 mm (10.3 mΩ) |
| `R_POWER_WIDTH` (track nguồn hẹp hơn 0.4 mm dài quá 2 mm) | 8 thiết kế, tổng 26.65 điểm đi dây | 0 thiết kế |
| Thiết kế có `plan.json` thay đổi | | 17 |
| Kích thước board | | 12 board đổi: 6 nhỏ đi (T01, T02, T06, T13, T14, T15: bỏ tuyến vòng), 6 to ra (T09, T12, T25, T26, T27, T28). Tổng diện tích 22 002 → 22 030 mm² |
| Via trên net tín hiệu và nguồn | 30 ở 16 thiết kế | 32 ở 16 thiết kế (T37: +2) |
| Via GND | 296 | 297 |
| Đảo đồng GND trên F.Cu | 92 đảo; 20 thiết kế có 2–6 đảo; 19 đảo có pad chỉ treo trên một via | 83 đảo; 14 thiết kế có 2–5 đảo; 10 đảo một via (hết vòng VBUS quanh hai điện trở CC) |
| Tổng track | 1641 đoạn, 3836.3 mm | 1704 đoạn, 3828.3 mm |
| Track vào pad | 1251 chỗ, cả 1251 vuông góc và đúng trục | 1262 chỗ, cả 1262 |
| DRC native, lỗi hình học chặn, quy ước nối đất và khe đồng đổ | 0 / 0 / 0 | 0 / 0 / 0 |
| Điểm | trung bình 97.37, thấp nhất 86.4 | trung bình 97.59, thấp nhất 86.4 (11 thiết kế tăng, 3 giảm, 3 giữ 100) |

Từng thiết kế:

| Thiết kế | Sai ở đâu | Sửa thế nào | Board (mm) | Điểm |
|---|---|---|---|---|
| T01 | Không sai (net không có tải), nhưng dùng chung khối USB có tuyến vòng | Hai pad VBUS nối nhau phía bắc; pad trái → pad tụ bulk | 13 × 13.6 → 13 × 12.5 | 98.1 → 99.8 |
| T02 | TVS treo trên nhánh 0.9 mm rẽ ra từ nhánh pad phải: dòng của pad trái tới tụ không qua TVS | Pad trái đi thẳng xuống xuyên pad cathode TVS rồi vào pad tụ bulk | 13 × 13.6 → 13 × 12.9 | 99.1 → 100 |
| T03 | Không sai (TVS đã nằm trên đường) | Chỉ tuyến nối hai pad VBUS rộng ra | không đổi | 94.0 → 97.7 |
| T06, T14 | Trunk tách khỏi tuyến vòng **bên dưới** pad tụ bulk: dòng của pad phải tới tải không qua tụ | Bỏ tuyến vòng; trunk rời pad tụ. D1 của T06 và khối LDO của T14 lên sát khối USB | 13.5 × 24.1 → 22.9; 13 × 17.0 → 16.2 | 99.7 → 100; 99.4 → 99.8 |
| T09 | Không sai (+3V3 không có tải trên board) | Tụ ra chuyển sang phía tab cho khối AMS1117 nhất quán | 15.35 → 17.55 × 9.4 | 100 |
| T12 | Tụ ra treo sau chân 2 trên nhánh 2.75 mm; R của LED lấy +3V3 từ tab | Chân VOUT → tab → pad tụ ra → R → LED, một hàng | 22.25 → 24.2 × 9.4 | 100 |
| T13, T15 | Như T06 (đường song song qua tuyến vòng) và như T02 (TVS trên nhánh) | Một trunk thẳng dọc cạnh W: pad VBUS → TVS → tụ bulk → pad tụ vào → chân VIN; ở T15 trunk đi xuyên pad tụ vào của AMS1117 rồi xuống AP2112K. Tụ ra sang phía tab | 15.6 × 21.4 → 20.2; 15.6 × 25.3 → 23.9 | 100; 99.9 → 100 |
| T22, T50 | Tụ ra của AMS1117 ở chân 2 (nhánh 2.75 mm); module và mọi tải +3V3 lấy nguồn từ tab (T50: 10 pad tải). T50 thêm: tụ bulk và TVS như T13 | Tụ ra nằm ngang ngay dưới tab, pad 1 trên làn đi xuống tải. T50: nhánh VBUS như T22 (pad phải → TVS → tụ bulk → lên LDO) | không đổi | 94.8 → 93.8; 94.0 → 92.9 |
| T24 | Tụ bulk treo ở pad VBUS trái (nhánh 3.04 mm); chip lấy nguồn từ pad phải | Cột nguồn dưới pad phải: pad VBUS → tụ bulk → trunk → tụ 100n đứng ngoài đầu chân 16 → chân 16 | không đổi | 95.4 → 99.1 |
| T25 | Chip lấy +5V từ pad VBUS trái bằng một track dọc cạnh W: không qua TVS, không qua tụ bulk (cả hai ở pad phải) | +5V rời pad tụ bulk, vòng cạnh E và cạnh S tới tụ 100n rồi chân 16 (36 mm, không via). Tụ 100n lật lại cho nguồn vào từ phía nam | 14.2 → 14.5 × 30.5 | 95.9 → 96.9 |
| T26 | Như T24, thêm TVS treo trên nhánh 1.5 mm; MCU lấy nguồn từ tụ bulk ở pad trái (trước TVS) | Cột nguồn: pad VBUS → TVS → tụ bulk → trunk; chữ T xuống CH340C; trunk đi tiếp cạnh E, xuyên chân 1 của header SWIM, vòng phía nam chip tới tụ VDD (không via) | 17.9 × 33.7 → 18.1 × 33.9 | 97.0 → 98.1 |
| T27 | Tụ bulk treo ở pad trái; nhánh +3V3 sang CH340C tách ra phía trên tụ ra; via của đoạn nối V3–VCC đáp giữa chân 4 và tụ V3 (nhánh 0.95 mm) | Pad VBUS → TVS → tụ bulk → tụ vào → VIN trên một đường; nhánh sang CH340C tách ra dưới pad tụ ra; via đáp phía ngoài tụ V3. Chip và nửa dưới lùi xuống 1.3 mm | 23.65 × 45.0 → 46.3 | 87.0 → 88.1 |
| T28 | Tụ bulk treo ở pad trái; LDO lấy nguồn từ pad phải | Tụ bulk vào cột dưới pad phải; khối LDO lùi xuống 2.0 mm và sang E 1.2 mm | 18.3 → 19.3 × 28.6 | 98.2 → 99.3 |
| T37 | Như T26; trunk LED rời pad phải qua nhánh TVS | Trunk ngang ngay sau tụ bulk, ba chữ T: CH340C, MCU, LED. Nhánh MCU nhảy 3.7 mm qua B.Cu dưới hai đường UART (2 via) | không đổi | 94.3 → 92.7 |

Bài toán gặp khi làm:

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| J1 | Không công cụ nào biết "nguồn" và "tải". DRC chỉ biết net; bộ chấm đo khoảng cách tụ–chân; `cap_stub_mm` coi hai pad bất kỳ là hai đầu đường | `refkit/flow.py`: `roles()` suy nguồn, tải, tụ, linh kiện bảo vệ của từng net nguồn từ `dataset/topologies.json`; `NetGraph` dựng đồ thị đồng của net, cắt mỗi track ở mọi chỗ nối chữ T, via và tâm pad; `check()` **bỏ pad của linh kiện khỏi đồ thị** rồi hỏi tải còn nối với nguồn không. Còn nối = có đường đi tắt, kèm chiều dài của nó và khoảng cách từ pad tới đường ngắn nhất (0 = pad nằm trên đường nhưng có đường song song; lớn hơn 0 = treo trên nhánh). `--png` vẽ đường đi tắt bằng vạch đỏ | `refkit/flow.py`; `python -m refkit.flow --topo T26 --pcb board.kicad_pcb --house --png flow.png` |
| J2 | USB-C có hai pad VBUS: cả hai là nguồn. Chỗ hai pad gặp nhau quyết định thứ tự. Tuyến vòng phía nam (bảy thiết kế) đưa dòng của pad phải tới trunk mà không qua tụ bulk; các khối có CH340C nối hai pad phía bắc nhưng đặt tụ bulk ở một pad, tải ở pad kia | Một cách cho cả 16 thiết kế: hai pad gặp nhau phía bắc hàng pad, **trước mọi linh kiện**; chỉ một pad có đường đi tiếp, và TVS, tụ bulk đứng nối tiếp trên đường đó. Tuyến vòng phía nam bị bỏ: với TVS thì không cách nào cho nó gặp nhánh kia phía trên TVS mà TVS vẫn sát connector | `vbus_link`, `usb_power`, `usb_esd`, `usb_ch340_r0` trong `_src/common.py` |
| J3 | Tuyến nối phía bắc rộng 0.25 mm × 7.4 mm (phải lách giữa hai lỗ định vị của connector) bị `R_POWER_WIDTH` trừ 1.1–6.9 điểm đi dây ở tám thiết kế; đưa nó vào bảy thiết kế nữa thì T01 mất 10.7 điểm | Chỉ thắt ở chỗ phải thắt: 0.4 mm suốt tuyến, 0.25 mm ở hai cổ dài 0.79 mm cạnh hai lỗ định vị (đồng cách lỗ 0.28 mm, chỗ gập cách mép pad 0.14 mm như cũ). Hai cổ cộng lại 1.6 mm, dưới mức 2 mm mà luật cho phép "thắt cổ khi vào pad nhỏ"; điện trở tuyến 14.5 → 10.3 mΩ | `vbus_link`; token `w=` của `refkit/route_lang.py` |
| J4 | TVS nằm **trên** đường chứ không trên nhánh: pad cathode 0.59 × 0.64 mm phải được track đi xuyên, và TVS vẫn phải sát connector | TVS nằm ngang ngay dưới pad VBUS, cathode đúng trục pad (khe 0.66 mm, do courtyard connector quyết định), anode quay ra mép board, via GND ngay ngoài anode. Track vào mép trên, ra mép dưới của pad. Điện trở CC2 lệch thêm 0.2 mm cho courtyard khỏi chạm | `usb_power` (T02, T13, T15), `usb_ch340_r0` (T26, T37); T27 dùng TVS đứng: vào mép trên, ra mép E |
| J5 | AMS1117 có hai pad VOUT (chân 2 và tab). Tụ ra ở chân 2 còn tải lấy từ tab: đúng net, sai thứ tự | Tụ ra đứng ở phía tab, giữa tab và tải: ngay ngoài tab khi tải ở phía E (khe 0.53 mm), hoặc nằm ngang ngay dưới tab khi LDO sát mép E và tải ở phía S. Ở kiểu sau courtyard SOT-223 giữ tụ cách mép tab 1.98 mm: đường đồng đo tâm–tâm 4.6 mm, `R_DECOUPLE_PATH` trừ T22 4.0 và T50 2.3 điểm đi dây. Chấp nhận, đã khai | `ldo_ams1117` (`co="e"` / `co="s"`); T09, T12, T13, T15 / T22, T50, T27 |
| J6 | CH340C chạy 5 V: chân VCC nằm thẳng dưới pad VBUS phải. Xếp TVS, tụ bulk, tụ 100n thành một cột thẳng xuống chân thì courtyard dài hơn khoảng trống 0.8 mm; và các tải khác (MCU, LED) cần một chỗ tách ra sau tụ bulk | Cột chỉ gồm TVS và tụ bulk; sau pad tụ bulk đường vát sang E thành trunk chạy ngang giữa tụ bulk và chân 16 (cách mỗi bên 0.40–0.45 mm). Tụ 100n đứng ngay ngoài đầu chân 16: nhánh của chip rẽ vuông góc xuống pad tụ rồi sang chân. Trunk đi tiếp về E cho tải khác. Chip không phải dời | `usb_ch340_r0`, `ch340_vcc_cap`; T24, T26, T37 |
| J7 | Tụ bulk sang phía E thì MCU (STM8, nút nguồn ở phía W chip) mất làn dọc cạnh W. Nút đó bị vây trên F.Cu: bắc là hai đường UART đi vào chân 2/3, đông là cột chân | T26: phía nam chip trống. +5V xuống cạnh E, đi xuyên chân 1 của header SWIM, vòng phía nam chip, lên dọc mép W và rẽ vuông góc vào pad tụ VDD. Không via; từ pad tụ bulk tới pad tụ VDD dài 49 mm (55 mm tính từ pad VBUS), khoảng 67 mΩ nếu đồng dày 35 µm, cho một tải ước chừng 10 mA (chưa đối chiếu datasheet). T37: phía nam là ba đường PWM. Nhánh MCU tách khỏi trunk ngay sau tụ bulk, xuống phía E CH340C, chạy về W phía trên hai đường UART rồi nhảy 3.7 mm qua B.Cu dưới chúng: 2 via. Hai cách không via đều kém hơn: lấy nguồn MCU ở cuối trunk LED (chung 45 mm với dòng PWM) hoặc một làn riêng 100 mm quanh board | T26 (`stm8_west(feed="south")`), T37 |
| J8 | T25: chân VCC ở góc dưới W (chip xoay 180°), tụ bulk và TVS ở phía E. Xoay chip về 0° thì VCC nằm cạnh tụ bulk, đường nguồn còn 8 mm | Đã dựng thử cách xoay chip: cặp D+/D- lệch nhau 2.59 mm (đang 0.01 mm) vì chữ U của D- ở connector và chỗ rẽ vào chân 5/6 cùng làm D- dài hơn; `R_DIFF` −5.3, giao cắt ratsnest 5 → 10. Giữ hướng 180°; +5V rời pad tụ bulk, vòng cạnh E và cạnh S (36 mm, không via) vào tụ 100n từ phía nam. Board rộng thêm 0.3 mm cho làn đó đi ngoài connector UART | T25 |
| J9 | T27: quanh chân 16 không còn chỗ. Tụ bulk phải treo dưới đường +5V giữa TVS và tụ vào (phía trên là courtyard connector), đúng chỗ của tụ VCC; tụ VCC dời ra đầu chân 16 thì đụng via và R của mạch tự nạp; dời mạch tự nạp sang E thì đường EN đâm vào R kéo EN | Lùi chip và nửa dưới board xuống 1.3 mm: tụ VCC giữ chỗ ngay trên chân 16, tụ bulk đứng giữa nó và đường +5V. Nhánh +3V3 sang chip buộc phải đi hành lang phía bắc transistor Q1, tức phía trên tụ ra: nó tách khỏi làn 0.43 mm **dưới** pad tụ ra, đi dưới pad GND của tụ rồi chéo lên hành lang (dài thêm 3 mm) | T27 |
| J10 | Chân nguồn của USBLC6 không đi xuyên được: pad cụt giữa D+ và D-, phải nhảy B.Cu. Bắt nó "nối tiếp" thì dòng nguồn chính phải đi B.Cu qua ba via, cắt mặt GND ngay dưới cặp dữ liệu | Quy ước riêng cho pad cụt: rẽ ra trước mọi linh kiện khác. Ở T03, T22, T25 via của nó nằm ngay dưới pad VBUS, trước TVS. Khai ở đầu mục này để chủ repo quyết | `refkit/flow.py` (loại `esd`) |
| J11 | Có nên trừ điểm board được chấm khi tụ không chặn đường tới chân không | Không. Đo trên board ngoài bằng phép đo không cần biết nguồn (`pin_cuts`: bỏ pad tụ, chân IC còn nối với linh kiện nào khác không): trong 75 cặp tụ decoupling–chân nguồn ở 10 board, 47 cặp đi bằng track; **13 cặp (27.7 %)** có pad tụ chặn mọi đường tới chân, 10 cặp pad tụ nằm trên đường nhưng có đường song song, 24 cặp tụ treo trên nhánh (trung vị 1.82 mm, xa nhất 13.8 mm); 28 cặp cấp qua vùng đổ đồng. Cùng phép đo trên bộ tham chiếu, cặp lấy theo `target` của topology: 66 trong 80 cặp đi bằng track (trước: 56 trong 80). Quy ước này chặt hơn thông lệ của các board đó: nó là chuẩn riêng của `refdesigns/`, bộ chấm chỉ ghi `metrics.supply_flow` | `evidence/external/flow.json`, `refkit/fetch_refs.py` (`flow_evidence`) |

Còn lại, cần biết:

- Phép kiểm đọc **track, via và pad**; nó không coi vùng đổ đồng là đường nguồn (trong bộ này mọi net nguồn đi bằng track). Nó chỉ xét net lớp `power` của dataset: VEXT của T06, V3 của CH340C ở chế độ 5 V, các net tải không được xét.
- Ai là nguồn được **suy** từ topology bằng luật đơn giản (ổn áp, phần tử nối tiếp, connector đầu tiên), không đọc từ schematic. 49 net lấy nguồn ở connector, 12 ở chân ra ổn áp, 4 ở đầu ra phần tử nối tiếp, 1 qua điện trở.
- 14 cặp còn "bypassed" theo phép đo không biết nguồn (`pin_cuts`) trên bộ tham chiếu đều đạt theo phép đo biết nguồn: 10 tụ bulk có `target` là chính chân VBUS (TVS đứng giữa chân đó và tụ, đúng như quy ước), ba tụ VDD của STM8 có nhánh sang header SWIM rời ngay sau mép pad tụ (T18, T19, T20), và tụ 10u của khe thẻ ở T43 (một pull-up lấy nguồn sau tụ 100n). Ở cả 14 chỗ, linh kiện mà chân còn tới được khi bỏ pad tụ không phải là nguồn của net.
- Đồng dưới thân connector USB-C nay có ở cả 16 thiết kế USB (trước: 9) và rộng hơn; vẫn chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12 (khai ở `unverified`).
- Nguồn của CH340C ở T25 và của MCU ở T26 đi vòng mép board 36 và 49 mm sau tụ bulk (42.5 và 54.8 mm tính từ pad VBUS, rộng 0.4 mm, một lớp); ở T37 có hai via nguồn. Đó là cái giá của việc mọi tải đứng sau TVS và tụ bulk khi chân nguồn của chúng nằm ở phía bên kia cặp USB.
- Tụ ra của AMS1117 ở T22, T27, T50 cách mép tab 2.0 mm (đường đồng tâm–tâm 4.6 mm); nhiệt của tab vẫn chưa tính.
- Không board nào được chế tạo hay đo. "Đúng thứ tự" ở đây là một tính chất hình học của đồng, kiểm bằng đồ thị; nhiễu, sụt áp và hiệu quả kẹp xung của TVS chưa được mô phỏng hay đo.

Sáu ảnh dưới do `python -m refkit.flow --png` vẽ từ file board (chữ và khung thêm sau): track của net nguồn màu cam, pad nguồn vàng, pad TVS tím, pad tụ lục, pad tải lam. Ở ảnh "trước",
vạch đỏ là đường đồng ngắn nhất từ nguồn tới một pad phía sau mà không qua pad linh kiện, vòng đỏ khoanh linh kiện đó.

![T26 trước và sau](../refkit/img/thu-tu-dong-nguon-truoc-sau-T26.png)

![T02 trước và sau](../refkit/img/thu-tu-dong-nguon-truoc-sau-T02.png)

![T13 trước và sau](../refkit/img/thu-tu-dong-nguon-truoc-sau-T13.png)

![T27 trước và sau](../refkit/img/thu-tu-dong-nguon-truoc-sau-T27.png)

![T12 trước và sau](../refkit/img/thu-tu-dong-nguon-truoc-sau-T12.png)

![T37 trước và sau](../refkit/img/thu-tu-dong-nguon-truoc-sau-T37.png)

## K. Còn chỗ thì giãn ra: track không đứng sát đồng khác net khi phía bên kia còn trống (lần soát thứ tám)

Chủ repo, khi xem vùng CH340C – header UART – STM8 của T37: *"CẶP VI SAI ĐI NHƯ NÀY THÌ LỖI HẲN, còn nhiều không gian nhưng lại xếp sát vào nhau ?"*.

Trong vùng ảnh đó có ba chỗ, đo trên board ở commit `c36b7e3`:

- Hai đường dài bên trái là `UART_RX` và `UART_TX` (tín hiệu một đầu, không phải cặp vi sai): cách nhau 0.20 mm suốt 3.1 mm, và cách pad của header UART 0.225 mm ở cả hai bên header, trong khi ngay cạnh là 14 mm² trống.
- Cặp vi sai thật là `USB_DP/USB_DN`, ở góc trên bên phải, đi dưới thân CH340C: `USB_DP` cách đầu trong của pad chân 1–4 (GND, TXD, RXD, V3) 0.375 mm suốt 4.4 mm, trong khi kênh giữa hai hàng pad dưới thân chip rộng 2.99 mm.
- Nhận xét đúng ở cả ba chỗ. Bảy lần soát trước không hỏi câu này: DRC chỉ hỏi khe có đủ 0.2 mm không, `refkit/geometry.py` hỏi hình dạng từng net, không phép kiểm nào hỏi *vì sao hai track đứng cách nhau đúng mức tối thiểu khi bên cạnh còn trống*.

Không có căn cứ để nói hai đường UART 115200 baud cách nhau 0.2 mm sẽ chạy sai, hay cặp USB full-speed cách pad 0.375 mm sẽ hỏng; lần soát này sửa **hình học theo một quy ước**, không sửa một lỗi chức năng đã đo được.

Lần soát làm **hai đợt**. Đợt một (commit `b5530e0`) chỉ đo track ở ngoài vùng thoát 1.5 mm quanh pad của nó. Khi soát lại ảnh trước/sau của chính vùng chủ repo đã cắt thì thấy ở bản "sau" hai đường UART vẫn chụm lại 0.2 mm
ngay trước chân 2/3 của STM8, trong vùng thoát, nơi phép đo không nhìn. Đợt hai thêm phép đo cho vùng thoát và sửa tiếp 20 thiết kế, rồi 9 thiết kế nữa (3 trong số đó chưa bị đụng tới) khi đo lại với bước lấy mẫu mịn hơn (K16). Hai đợt được ghi riêng ở dưới vì chúng trả lời hai câu hỏi khác nhau.

Quy ước mà nhánh này đọc từ câu trên, và chỗ chủ repo cần xác nhận (mục 6 của `refkit/EVALUATION.md`, điều 11):

- **Ngoài vùng thoát.** Dọc mọi track, ngoài vùng thoát 1.5 mm quanh pad cùng net của nó, đồng khác net gần nhất ở mỗi bên (pad, track, via cùng lớp; mép board lùi vào 0.25 mm; không tính vùng đổ đồng vì vùng đổ tự lùi theo track)
  phải cách ít nhất **0.5 mm**; hoặc, khi hành lang hẹp hơn thế, track đứng **giữa hành lang** (lệch không quá 0.1 mm). Đoạn vi phạm ngắn hơn 0.5 mm (track lượn qua góc một pad) không tính.
- **Trong vùng thoát.** Lý do miễn ("bước chân quyết định khe, không phải người vẽ") chỉ đúng với đồng của chính linh kiện mà track đang rời: các pad của nó, track của những net có pad trên nó,
  và via đứng cách một pad cùng net của nó không quá 1.0 mm. Đồng của linh kiện **khác** đứng cách track dưới 0.5 mm ở bất kỳ bên nào là lỗi, kể cả khi track đứng giữa hai thứ đó:
  hành lang ấy do người vẽ dựng lên khi đặt một linh kiện vào đường thoát của track. Phần track nằm trong pad của chính nó không xét; đoạn ngắn hơn 0.5 mm không tính.
- **Cặp vi sai tính như một dây**: hai track của cặp đứng sát nhau là đúng; cái bị bắt là cả cặp đứng sát đồng khác.
- 0.5 mm = hai lần bề rộng track tín hiệu 0.25 mm của bộ này. Con số đó, vùng thoát 1.5 mm, mức 1.0 mm cho via, việc tính cả track nguồn và mép board, và việc coi "đứng giữa hành lang" là đạt ở ngoài vùng thoát
  đều là cách nhánh này diễn giải, không lấy từ chuẩn nào.
- Thứ tự ưu tiên khi sửa: dời track; nếu không đủ thì dời linh kiện; nếu vẫn không đủ thì nới board.

| | Trước (commit `c36b7e3`) | Sau đợt một (commit `b824044`) | Sau đợt hai |
|---|---|---|---|
| Ngoài vùng thoát: track đứng cách đồng khác net dưới 0.5 mm trong khi phía kia còn chỗ (đoạn từ 0.5 mm) | 392.7 mm trong 1601.7 mm (24.5 %), 161 đoạn ở 20 thiết kế | **0** (trong 1660.5 mm) | **0** (trong 1668.5 mm) |
| ... trong đó thuộc cặp USB | 32 đoạn ở 5 thiết kế (T24, T26, T27, T37: 7 đoạn mỗi cái; T28: 4) | 0 | 0 |
| Chỗ như vậy nhưng ngắn hơn 0.5 mm (không tính) | 50 chỗ, 16.8 mm | 25 chỗ, 9.1 mm | 1 chỗ, 0.2 mm |
| Track đứng giữa một hành lang hẹp (hai bên đều dưới 0.5 mm) | 210.8 mm ở 14 thiết kế | 31.5 mm ở 11 thiết kế | 6.4 mm ở 5 thiết kế |
| Trong vùng thoát: track đứng cách đồng của linh kiện khác dưới 0.5 mm (đoạn từ 0.5 mm) | 82.1 mm trong 1395.9 mm (5.9 %), 71 đoạn ở 24 thiết kế | 40.1 mm, 46 đoạn ở 20 thiết kế | **0** (trong 1399.5 mm) |
| ... trong đó thuộc cặp USB | 10 đoạn ở 5 thiết kế | 10 đoạn ở 5 thiết kế | 0 |
| Chỗ như vậy nhưng ngắn hơn 0.5 mm (không tính) | 24 chỗ, 7.6 mm | 13 chỗ, 3.3 mm | 6 chỗ, 1.1 mm |
| Cặp USB đang đi cặp (ngoài vùng thoát): phần có đồng khác net cách phía ngoài của cặp dưới 0.5 mm | 58.8 trong 78.5 mm (74.9 %) | 16.6 trong 83.0 mm (20.0 %): giữa hai điện trở CC, 0.4 / 0.6 mm | 0 trong 83.0 mm |
| Cặp USB dưới thân CH340C (T24, T26, T27, T37) | cách đầu pad cột W 0.375 mm, cột E 1.875 mm | cách đầu pad mỗi cột 1.125 mm | như đợt một |
| Thiết kế có `plan.json` thay đổi | | 20 | 23 (cả hai đợt: 27) |
| Kích thước board | | 12 board to ra | thêm 4 board to ra, 2 board to ra lần nữa (T35, T46); cả hai đợt: 16 board |
| Tổng diện tích 50 board | 22 030 mm² | 22 322 mm² (+1.3 %) | 22 382 mm² (+1.6 % so với trước lần soát) |
| Via | 32 trên net tín hiệu và nguồn, 297 via GND | không đổi | không đổi |
| Đảo đồng GND trên F.Cu | 83 | 81 | 82 |
| Tổng track | 1704 đoạn, 3828.1 mm (bảng ở mục J ghi 3828.3 mm vì cộng số đã làm tròn của từng thiết kế) | 1718 đoạn, 3880.1 mm | 1732 đoạn, 3895.9 mm |
| Track vào pad | 1262 chỗ, cả 1262 vuông góc và đúng trục | 1261 chỗ, cả 1261 | 1262 chỗ, cả 1262 |
| Cặp USB nối tới CH340C: phần đi cặp (phép đo của DRC KiCad) | 28.8–68.5 % | 28.8–65.6 % (hai đuôi vào chân 5/6 dài thêm 0.75 mm) | không đổi |
| DRC native, lỗi hình học chặn, quy ước nối đất, khe đồng đổ, thứ tự dòng nguồn | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| Điểm | trung bình 97.59, thấp nhất 86.4 | trung bình 97.56, thấp nhất 86.5 (10 thiết kế giảm 0.1–0.5, T43 tăng 0.1) | trung bình 97.55, thấp nhất 86.5 (T49 giảm 0.5; T33, T41 tăng 0.1). Cả hai đợt: 10 thiết kế giảm 0.1–0.5, T41 và T43 tăng 0.1 |

Các con số ở cột "trước" và ở bảng dưới đo bằng công cụ sau khi sửa lỗi ở K15; commit `b5530e0` và bản đầu của tài liệu này ghi 391.0 mm / 170 đoạn và "12 thiết kế giảm điểm".

### Đợt một: ngoài vùng thoát

Từng thiết kế (đoạn bị ép / mm ở commit `c36b7e3`; sau đợt một đều bằng 0):

| Thiết kế | Trước | Sát cái gì | Sửa thế nào | Board (mm) | Điểm |
|---|---|---|---|---|---|
| T37 | 21 / 49.0 | UART_TX–UART_RX 0.20 mm; hai đường đó với pad header UART 0.225 mm; cặp USB với đầu pad CH340C 0.375 mm; trunk +5V với pad header SWIM 0.25 mm và mép board 0.15 mm | Cả hai làn UART sang phía W header (0.9 / 1.65 mm từ mép), mỗi đường vào chân của nó từ phía W, đi xuyên pad, ra phía E; CH340C và lõi STM8 dời 0.5 mm về E; cặp USB giữa kênh; trunk +5V cách pad và mép 0.5 mm | 23.25 × 47.3 → 24.35 × 47.7 | 92.7 → 92.5 |
| T27 | 25 / 45.6 | UART0_TX–UART0_RX 0.25 mm suốt 10 mm dưới module; cặp USB 0.375 mm; IO0 với hàng chân bắc của module 0.375 mm; EN với pad R5 0.4 mm | Xem K7 | 23.65 → 25.0 × 46.3 | 88.1 |
| T26 | 15 / 38.5 | cặp USB 0.375 mm; +5V với pad header SWIM và mép board 0.45 / 0.40 mm; +5V với pad GND của tụ VDD 0.2 mm; hai làn UART 0.3 mm | Cả board dời 0.2 mm về E; làn +5V cạnh E và phía nam cách pad, mép ≥ 0.5 mm; hai làn UART cách nhau 0.55 mm; R5 lên 0.5 mm | 18.1 × 33.9 → 18.75 × 34.6 | 98.1 → 97.9 |
| T46 | 16 / 37.6 | thanh cái +5V với mép board 0.25 mm và pad nút 0.3 mm suốt 46 mm; ba đường nút 0.4 mm (bước chân 0.65 mm) | Thanh cái cách pad nút 0.5 mm, cách mép 0.75 mm; ngón +5V đúng giữa khe 1.3 mm của hai nút; đường của nút 3, nút 4 nhích lên 0.2 / 0.4 mm ngay ngoài hàng chân | 39.8 × 20.9 → 40.25 × 21.35 | 90.0 → 89.9 |
| T31 | 2 / 31.5 | trunk +5V của tải với mép board 0.35 mm (17 mm) và 0.15 mm (11 mm); với chân GND của header 0.26 mm | Làn cạnh W dời vào 0.15 mm; đoạn dưới connector tải cách pad 0.5 mm, cách mép 0.75 mm | 19.0 × 27.0 → 27.45 | 98.0 |
| T44 | 9 / 29.4 | bốn đường SPI 0.25 mm suốt 16 mm; CD với thanh +3V3 0.25 mm | Xem K9 | 27.4 × 42.8 → 43.45 | 90.3 → 89.9 |
| T50 | 13 / 29.0 | như T44; RS485_DE với pad chân 14 của module 0.455 mm; thanh +3V3 với via GND 0.45 mm | Xem K9; DE lên 0.07 mm, thanh +3V3 xuống 0.1 mm | 36.15 × 47.9 → 48.4 | 92.9 → 92.7 |
| T24 | 11 / 26.3 | cặp USB 0.375 mm; hai làn UART 0.25 mm; UART với pad tụ V3 và connector UART | Chip dời sang trục cặp; hai làn UART cạnh W cách nhau, cách pad tụ V3 và cách mép board 0.5 mm | 13.5 × 28.6 → 14.35 × 28.75 | 99.1 → 99.0 |
| T25 | 7 / 20.4 | làn +5V cạnh E với mép board 0.3 mm (13 mm) và pad connector UART 0.2 mm; TXD–RXD 0.25 mm | Làn +5V cách pad 0.55 mm, cách mép 0.75 mm; làn RXD cách làn TXD 0.5 mm (`ch340_r180`) | 14.5 → 15.0 × 30.5 | 96.9 → 96.8 |
| T43 | 11 / 15.7 | làn +3V3 với mép board 0.35–0.45 mm; CLK với pad GND của tụ 10u 0.24 mm (góc pad 0.19 mm) và pad pull-up 0.4 mm; D0 (B.Cu) với chân header 0.425 mm | Xem K8 | 17.0 → 17.25 × 28.6 | 86.4 → 86.5 |
| T35 | 5 / 13.7 | SWIM với hàng R+LED trên cùng 0.325 mm; NRST với mép board 0.425 mm | Bốn hàng R+LED lùi 0.175 mm; NRST cách hàng dưới cùng và mép 0.5 mm; bốn chỗ gập so le 0.42 mm | 27.3 × 11.7 → 11.95 | 98.8 → 98.3 |
| T42 | 6 / 12.3 | SDA–SCL 0.25 mm suốt 4.8 mm; +3V3 (B.Cu) với pad J2 0.325 mm | Làn SDA cách SCL 0.5 mm; làn B.Cu dời 0.2 mm về W và hạ 0.3 mm sau header | không đổi | 95.5 |
| T48 | 2 / 10.8 | NRST với mép board 0.425 mm (10 mm); trunk +5V với pad GND của tụ lọc 0.425 mm | NRST lên 0.1 mm (`stm8_east_n`, tham số `south`); trunk lên 0.15 mm | không đổi | 99.7 |
| T28 | 7 / 9.6 | cặp USB với pad điện trở CC1 0.3 mm (phía CC2 còn 1.0 mm); +3V3 dưới chip với đầu pad cột W 0.45 mm; TXD–RXD 0.25 mm | Xem K8 | không đổi | 99.3 → 99.2 |
| T34 | 1 / 7.3 | +5V với mép board 0.35 mm | Hàng header – diode – R – transistor xuống 0.15 mm: +5V cách pad anode 0.5 mm, cách mép 0.75 mm | không đổi | 100 |
| T20 | 3 / 5.7 | +5V với mép board 0.35 mm; SWIM với BTN_IN 0.28 mm | Đoạn +5V cạnh S cách pad nút 0.5 mm, cách mép 0.75 mm; chỗ gập của SWIM lùi 0.5 mm về E | 21.9 × 19.1 → 19.35 | 98.7 |
| T33 | 3 / 4.3 | LOAD2 với pad cathode D2 0.3 mm (và pad anode D1 0.35 mm, trong vùng thoát) | Xem K8 | không đổi | 98.2 → 98.1 |
| T49 | 2 / 2.6 | trunk +3V3 với pad R2 0.3 mm, via VIN 0.4 mm | R2 và via lùi 0.2 mm | không đổi | 93.4 |
| T03, T22 | 1 / 1.7 mỗi cái | tuyến nối hai pad VBUS với chữ U của đường dữ liệu 0.275 mm | Đoạn ngang của tuyến nối lên 0.225 mm (`vbus_link(data=True)`), cách chữ U 0.5 mm | không đổi | 97.7; 93.8 |

### Đợt hai: trong vùng thoát

Từng thiết kế (đoạn bị chèn / mm ở commit `b824044`; sau đợt hai đều bằng 0):

| Thiết kế | Trước | Sát cái gì | Sửa thế nào | Board (mm) | Điểm |
|---|---|---|---|---|---|
| T37 | 5 / 4.8 | UART_RX với pad R kéo NRST 0.25 mm và với UART_TX 0.2 mm, ngay trước chân 2/3 của STM8; cặp USB với pad CC2 0.4 mm; nhánh nối hai pad D- với pad CC1 0.3 mm; trunk +5V với pad GND của tụ bulk 0.405 mm | Xem K13 và K14 | không đổi | 92.5 |
| T26 | 5 / 4.7 | như T37 | Xem K13 và K14 | không đổi | 97.9 |
| T24 | 2 / 2.0 | cặp USB với pad CC2 0.4 mm suốt 1 mm | Xem K14 | không đổi | 99.0 |
| T27 | 4 / 3.2 | cặp USB với pad CC2 0.4 mm; nhánh D- với pad CC1 0.3 mm; RTS với via DTR 0.34 mm | Xem K14; via dưới của nhánh DTR dời 0.2 mm xuôi theo đoạn chéo của DTR (0.54 mm) | không đổi | 88.1 |
| T03, T25 | 3 / 2.1 mỗi cái | VBUS với pad CC1 0.275 mm suốt 0.95 mm; CC1 với track D- 0.25 mm và với pad chân 4 của IC ESD 0.3 mm | Xem K14 | không đổi | 97.7; 96.8 |
| T22 | 4 / 3.8 | như T03; trunk +5V lên LDO với chân vỏ connector 0.28 mm suốt 1.7 mm | Xem K14; tụ bulk và LDO dời 0.25 mm về E | không đổi | 93.8 |
| T50 | 1 / 1.7 | trunk +5V lên LDO với chân vỏ connector 0.28 mm | Tụ bulk dời 0.25 mm, LDO 0.1 mm về E: 0.53 mm tới chân vỏ, 0.525 mm tới pad GND của tụ vào | không đổi | 92.7 |
| T28 | 2 / 1.2 | đoạn chéo của cặp USB với góc pad CC1 0.39 mm | R của CC1 lệch 0.15 mm về E; tụ bulk lệch theo 0.15 mm và hạ 0.1 mm, khối LDO hạ 0.1 mm (lần dựng đầu hỏng DRC, xem K15) | không đổi | 99.2 |
| T30, T32, T33 | 1 / 0.6 mỗi cái | đoạn chéo của PWM2 với góc pad chân 11 của STM8 0.23 mm | Hàng MOSFET lùi xuống 0.4 mm (xem K14) | dài thêm 0.4 mm: 20.5 × 23.6; 25.1 × 25.2; 20.5 × 30.8 | 98.2; 94.5; 98.1 → 98.2 |
| T31 | 3 / 2.3 | PWM2 chạy ngang giữa hàng chân (0.475 mm) và via GND của R kéo kênh 1 (0.28 mm); NRST với làn PWM1 0.325 mm | Via đó sang phía E pad GND, giữa hai điện trở của kênh (`nmos_channel(via="e")`); PWM2 hạ 0.05 mm; làn NRST dời 0.4 mm về E (0.725 mm mỗi bên) | không đổi | 98.0 |
| T35 | 1 / 0.6 | làn NRST đi lên giữa bốn via GND của LED (0.29 mm) và hàng pad header SWIM (0.33 mm) | Header SWIM dời 0.44 mm về E (0.515 / 0.525 mm); thêm: SWIM nhích lên 0.1 mm ngay ngoài hàng pad, cách LED4 0.5 mm thay cho 0.4 mm suốt 1.4 mm | 27.3 → 27.75 × 11.95 | 98.3 |
| T46 | 3 / 3.6 | ngón +5V với pad nút 0.42–0.45 mm | Bước nút 9.3 → 9.6 mm: khe giữa hai nút 1.6 mm, ngón là một đường thẳng cách pad nút 0.6 mm mỗi bên | 40.25 → 41.15 × 21.35 | 89.9 |
| T48 | 1 / 0.7 | đoạn chéo của SWIM với góc pad tụ lọc ADC 0.28 mm | Tụ lọc, R trên và NTC dời 0.32 mm về E, header SWIM 0.1 mm | không đổi | 99.7 |
| T49 | 2 / 2.1 | VIN_ADC 0.4 mm trong hành lang 1.1 mm giữa hai hàng tụ (0.33 / 0.38 mm) | Tụ EN, R kéo EN, trunk +3V3 và header +3V3 lên 0.32 mm: 0.51 mm mỗi bên | không đổi | 93.4 → 92.9 |
| T41 | 2 / 2.0 | SDA với pad +3V3 của pull-up SCL 0.37 mm suốt 1.4 mm; nhánh +3V3 với pad GND của tụ 100n 0.275 mm | Pull-up SCL treo phía dưới đường SCL; pull-up SDA và nhánh của nó dời 0.25 mm về E | 14.0 × 11.9 → 12.5 | 98.5 → 98.6 |
| T06 | 1 / 0.9 | đoạn chéo của VBUS với góc pad GND của điện trở CC2 0.32 mm | D1 và tụ 22u hạ 0.3 mm (0.53 mm) | không đổi | 100 |
| T11 | 1 / 0.8 | nhánh +5V với chân GND của header 0.45 mm (phía tụ vào 0.625 mm) | Nhánh dời 0.1 mm về E (0.55 / 0.525 mm) | không đổi | 100 |
| T18, T19, T20, T30, T32, T33, T35, T46, T48 | 0 ở bước 0.2 mm; 1 / 0.6 mỗi cái ở bước 0.05 mm (ngoài vùng thoát) | nhánh +5V lên R kéo NRST với chân GND tròn của header nguồn 0.475 mm suốt 0.55 mm | Xem K16: R kéo NRST và nhánh dời 0.04 mm về E (0.515 mm); T30, T32, T33 thêm: via NRST dưới chip dời 0.05 mm về W | không đổi | không đổi |

Bài toán gặp khi làm:

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| K1 | Không công cụ nào hỏi "bên cạnh còn chỗ không". DRC chỉ có mức tối thiểu; nâng mức tối thiểu lên 0.5 mm thì mọi chỗ thoát pad TSSOP bước 0.65 mm đều thành lỗi | `refkit/room.py`: cứ 0.2 mm dọc track lấy một mẫu; tìm đồng khác net gần nhất ở bên trái và bên phải (chỉ tính vật nằm trong hình quạt 45° quanh pháp tuyến: pad đích ở phía trước không tính). Mẫu bị ép khi khe bên chật < 0.5 mm **và** khe bên chật < trung bình hai khe − 0.1 mm. Trong 1.5 mm quanh pad cùng net dùng phép đo ở K12. `--png` tô từng đoạn kèm khe | `refkit/room.py`; `python -m refkit.room board.kicad_pcb --topo T37 --house --png room.png` |
| K2 | Cặp vi sai: hai track của cặp cách nhau 0.25 mm là đúng, nhưng phép đo ở K1 sẽ báo chúng ép nhau | Ở mẫu mà net kia của cặp đi sát bên (khe ≤ 0.35 mm), hai phía của "dây" là phía ngoài của track này và phía ngoài của track kia. Cặp lấy từ lớp `diff` của topology; board ngoài: theo hậu tố tên net như KiCad. Phép thử: T24 không khai cặp thì D+ và D- bị báo, khai cặp thì không | `room.survey` (`partner`), `pairs_of`, `pairs_by_name` |
| K3 | Cặp USB đi dọc đầu pad chân 1–4 của CH340C vì chip đứng lệch 0.75 mm so với trục cặp (để chân 16 nằm dưới pad VBUS) | Tâm chip dời sang trục cặp (`chip_x = cx − 0.5`): cặp đi thẳng xuống giữa kênh 2.99 mm, cách đầu pad mỗi cột 1.125 mm. Connector vì thế đứng lệch 0.5 mm về E so với chip: T24 rộng thêm 0.85 mm, T27 1.35 mm. Hai đuôi rẽ vào chân 5/6 dài thêm 0.75 mm: phần đi cặp 65.9 → 62.9 % | `usb_ch340_r0`, `ch340_r0` trong `_src/common.py` |
| K4 | Phép đo của chính tôi sai, lần một: khi tính tay làn +5V phía nam T26 thì thấy `room.py` coi mép board xa hơn thật 0.5 mm (trừ nhầm dấu của dải sát mép) | Sửa một dòng, đo lại cả bộ (T31 từ 2.5 lên hơn 31 mm; 20 thiết kế thay cho 19). Các con số sai còn nằm trong nhật ký, kèm chỗ đính chính. Lần hai: xem K15 | [JOURNAL.md](JOURNAL.md), mục 2 |
| K5 | Track chạy dọc mép board (thanh cái, làn nguồn vòng ngoài): một bên là hàng pad, bên kia là mép. Đặt giữa thì cách mỗi bên 0.25–0.3 mm; nhưng ra khỏi hàng pad thì phía trong trống, phép đo báo ép vào mép | Coi mép board như đồng: cách dải 0.25 mm sát mép 0.5 mm, tức mép track cách mép board 0.75 mm, và cách pad 0.5 mm. Board phải nới: T46 +0.45 × +0.45 mm, T31 +0.45, T25 +0.5, T43 +0.25, T20 +0.25, T35 +0.25 mm. T34 và T48 dời được linh kiện, không nới | T20, T25, T31, T34, T35, T43, T46, T48 |
| K6 | Chân TSSOP bước 0.65 mm: các đường rời chân kề nhau chạy song song cách nhau 0.4 mm xa hơn vùng thoát (T46: 5.8 mm; T35: SWIM cạnh LED4) | Ngay ngoài hàng pad, mỗi đường nhích sang phía còn trống bằng một đoạn 45° (T46: 0.2 và 0.4 mm; T35 ở đợt hai: SWIM 0.1 mm), hoặc đường ngắn rẽ đi trước khi ra khỏi vùng thoát của đường dài (T35: bốn chỗ gập so le 0.42 mm, bốn đoạn chéo cách nhau 0.51 mm). Lần dựng đầu của T35 để so le 0.41 mm: `room` báo khe 0.4995 mm | T35, T46 |
| K7 | T27 là thiết kế trả giá đắt nhất của đợt một. Chip dời sang trục cặp (K3) thì phía W của chip cần 8.15 mm cho hai làn UART0, via +3V3 của V3 và tụ V3, mỗi thứ cách thứ bên cạnh 0.5 mm; hàng TVS – tụ bulk – tụ vào – AMS1117 bám theo connector và đã xếp sát courtyard; mép vùng cấm anten của module phải trùng cạnh E | Board rộng thêm 1.35 mm (1095 → 1158 mm²). Đã cân và bỏ: cho cặp D+/D- lượn 1.3 mm để connector khỏi dời (thêm hai chỗ uốn trên cặp); hạ tụ vào xuống dưới đường +5V (pad GND của nó chắn nhánh +3V3 sang chip); xoay AMS1117 90° (chồng cụm transistor). Via đầu của nhánh V3–VCC ra khỏi kênh dưới chip (để lại thì cách D- 0.23 mm): đoạn B.Cu dài 12.6 mm (trước 8.8). IO0 đi đúng giữa hàng chân dưới của chip và hàng chân bắc của module rồi vào chân 27 từ phía W; hai đường UART0 dưới hàng chân nam cách nhau, cách pad và cách mép ≥ 0.5 mm mà board không dài thêm. Lần dựng đầu nâng R4 để cách đường RTS 0.5 mm → courtyard chồng Q1: nâng cả Q1 | T27 |
| K8 | Ba chỗ không dời track được, phải dời linh kiện. **T33**: LOAD2 rẽ 90° trong pad anode D2 rồi lách giữa pad anode D1 và pad cathode D2 (0.35 / 0.3 mm). **T43**: CLK phải quay về E bên dưới via GND của tụ 100n, sát đoạn chéo của D0 (0.29 mm). **T28**: cặp USB chéo sang W ngay cạnh góc pad điện trở CC1 | T33: D2 xoay nằm ngang cùng hàng với D1, anode dưới chân D của Q2; LOAD2 đi xuyên pad rồi chéo 1.6 mm về connector (bốn cách giữ D2 đứng dọc đều hỏng: vào pad lệch tâm, hết chỗ cho PWM2, hoặc phải lượn hai lần). T43: via GND của tụ 100n lên phía trên pad, CLK quay về E sớm hơn, giữa pad GND và hàng pad thẻ (0.6 / 0.7 mm); hai pull-up phía W dời 0.3 mm. T28: R của CC1 hạ 0.3 mm để cặp chéo xong (0.6 mm) rồi mới đi ngang pad của nó, cách 0.5 mm | T28, T33, T43 |
| K9 | Khối khe thẻ microSD (T44, T50): bó SPI bốn track chụm lại, cách nhau 0.25 mm suốt 16 mm; ở T44 đường CD và thanh +3V3 của thẻ nằm trong hành lang 1.45 mm giữa hàng chân nam của module và tụ 10u (0.35 / 0.25 / 0.25 mm) | Một bảng làn dùng chung (`SD_LANES`): bốn track cách nhau 0.5 mm, làn trong cùng cách pad vỏ của khe thẻ 0.5 mm; ở T50 bốn làn lấp vừa hành lang 3.3 mm giữa pad vỏ và cột chân W của module. Hành lang CD – thanh +3V3: đã cân chia đều ba khe 0.28 mm, đưa +3V3 sang phía E bằng 13.6 mm B.Cu (xẻ mặt GND dưới bó SPI), xoay tụ 10u, dời cả khối sang W; chọn lùi khối thẻ xuống 0.65 mm (T44) và 0.5 mm (T50): CD, thanh +3V3 và pad GND của tụ 10u cách nhau 0.5 mm | `SD_LANES` trong `_src/common.py`; T44, T50 |
| K10 | Có nên trừ điểm board được chấm khi track đứng sát nhau không | Không. Cùng phép đo, cùng thông số, trên 12 board ngoài: **2388.3 trong 8135.4 mm track ngoài vùng thoát bị ép (29.4 %)**, từng board 0.0–44.0 %; chỉ ba board dưới 5 % (hai breakout RS-485 và board PowerSwitch). **Trong vùng thoát: 439.9 trong 2759.8 mm bị chèn (15.9 %)**, từng board 0.0–45.5 %, chỉ một board không có đoạn nào. Riêng phần cặp vi sai đang đi cặp (5 board): 79.9 trong 135.6 mm (58.9 %) có đồng khác net cách phía ngoài của cặp dưới 0.5 mm, 41.9 % bị dồn về một phía. Board mẫu `ez-uart-adapter` (cũng CH340C SOIC-16) cũng đưa cặp USB vào đầu trong của chân 5/6 dưới thân chip, từ phía chân 7/8: cặp cách đầu pad hai chân NC đó 0.375–0.455 mm (chỗ gần nhất 0.17 mm); bản cũ ở đây đi ngang đầu pad chân 1–4 (GND, TXD, RXD, V3) ở 0.375 mm. Quy ước này chặt hơn thông lệ của các board đó: nó là chuẩn riêng của `refdesigns/`, bộ chấm chỉ ghi `metrics.room` | `evidence/external/room.json`, `refkit/fetch_refs.py` (`room_evidence`) |
| K11 | Phép kiểm mới phải tự chứng minh là bắt được lỗi, không chỉ cho qua board đúng | `refkit/mutate.py` thêm hai kiểu: `crowd_track` đẩy đoạn thẳng dài nhất của một net sang sát đồng khác net (khe 0.2 mm, đủ cho DRC), kéo dài hai đoạn kề để mọi góc giữ nguyên; `crowd_entry` đặt thêm một via GND cách 0.3 mm cạnh đoạn track vừa rời pad. `refkit/selftest.py`: T24 bị đẩy làn UART_RX sát làn UART_TX → `room` báo cả hai net; T24 thêm via cạnh đuôi D- → phép đo ngoài vùng thoát không thấy, phép đo trong vùng thoát báo; hình học vẫn sạch, `score.py` ghi vào `metrics.room` mà không trừ điểm; 13 phép thử trên board giả (hai track, ba track cách đều, cặp vi sai, cặp cạnh track khác, đúng 0.5 mm, sát mép board; pad của linh kiện khác, pad của chính linh kiện, via của linh kiện khác, via của chính linh kiện, đứng giữa hai linh kiện khác trong và ngoài vùng thoát). Bản đầu của `crowd_entry` đẩy một đoạn thẳng trong vùng thoát về phía linh kiện khác: chỉ áp dụng được ở 1 trong 5 thiết kế thử và làm hỏng hình học, bỏ | `refkit/mutate.py`, `refkit/selftest.py` (mục `room`) |
| K12 | **Vùng thoát che mất đúng chỗ chủ repo đã chỉ.** Sau đợt một, trong vùng ảnh của T37, hai đường UART vẫn chụm lại ngay trước chân 2/3 của STM8: cách nhau 0.2 mm, cách pad R kéo NRST 0.25 mm, trong khi phía W của điện trở trống. Phép đo không báo vì chỗ đó cách pad U2.2/U2.3 dưới 1.5 mm, mà 57 % chiều dài track của bộ nằm trong vùng thoát. Thu vùng thoát xuống 0.5 mm thì bắt thêm 34 đoạn nhưng vẫn sót chỗ này (track "đứng giữa" pad điện trở và track bên cạnh), lại bắt cả chỗ do bước chân quyết định | Phép đo thứ hai cho vùng thoát (`near_runs`): chỉ đồng của chính linh kiện track đang rời (pad của nó, track của net có pad trên nó, via cách pad cùng net của nó không quá 1.0 mm) mới được đứng gần hơn 0.5 mm; không có ngoại lệ "đứng giữa hành lang"; phần track nằm trong pad của chính nó không xét. Đã thử và bỏ: miễn mọi via của net có pad trên linh kiện (sót via GND cách PWM2 0.28 mm ở T31, cách NRST 0.29 mm ở T35, via DTR cách RTS 0.34 mm ở T27). Với hai phép đo, mọi mm track ngoài pad của chính nó đều được xét: 1668.5 mm ngoài vùng thoát, 1399.5 mm trong vùng thoát, 827.8 mm nằm trong pad | `refkit/room.py` (`_of_footprint`, `survey`), `limits.json` (`pad_via_mm`) |
| K13 | R kéo NRST của lõi STM8 đứng ngay trước chân 2 và 3: thiết kế dùng hai chân đó cho UART (T37, T26) phải cho hai track lách qua khe 1.325 mm giữa pad điện trở và hàng chân | Khối `stm8_west` thêm kiểu `pull="sw"`: R kéo đứng dọc ở phía W cột tụ, pad NRST ở trên, cách chân 4 2.8 mm (trước 1.37 mm; mức "good" của bộ chấm 3.0 mm). Ba track vào chân 2, 3, 4 xoè thành ba đoạn chéo song song cách nhau 0.5 mm, điểm gập cách mép pad 0.3 / 0.72 / 1.14 mm. Đã cân và bỏ: hạ R 0.6 mm (courtyard chạm tụ VCAP, hai khe chỉ lên được 0.34 mm), dời R 0.45 mm về W (courtyard chồng header UART), đặt R ngang hàng chân 4 (pad cách pad GND của tụ VCAP 0.125 mm), đưa R ra cạnh header SWIM (cách chân NRST 11 mm). Cái giá ở T37: nguồn MCU nhảy B.Cu 5.2 mm (trước 4.65 mm) vì via dưới dời ra phía W của R, ngay ngoài courtyard header UART, và đi xuyên pad 1 của R | `stm8_west` trong `_src/common.py`; T26, T37 |
| K14 | Linh kiện đứng sát đường thoát của track khác trong các khối dùng chung | `usb_ch340_r0` (T24, T26, T27, T37): điện trở CC2 lệch 0.3 mm về W như CC1, cặp D+/D- đi giữa hai điện trở cách pad 0.7 / 0.6 mm (trước 0.4 / 0.6); hai điện trở hạ 0.2 mm, nhánh nối hai pad D- cách pad CC1 0.5 mm (trước 0.3); trunk +5V hạ 0.1 mm, cách pad GND của tụ bulk 0.505 mm. `usb_esd` (T03, T22, T25): hai điện trở CC hạ 0.25 mm; CC1 rời pad rồi lệch 0.26 mm vào giữa hành lang giữa track D- và via VBUS (0.51 mm mỗi bên; trước: cách D- 0.25 mm suốt 1.6 mm), lệch thêm 0.18 mm để đi dọc pad IC ESD ở 0.515 mm. `_stm8_mosfets` (T30, T32, T33): muốn đoạn chéo của PWM2 cách góc pad chân 11 0.5 mm mà vẫn vào pad R nối tiếp theo trục thì hàng MOSFET phải lùi ít nhất 0.36 mm: lùi 0.4 mm, ba board dài thêm 0.4 mm. **T41**: pull-up SCL đứng trong hành lang 2.54 mm giữa SDA và SCL thì pad +3V3 của nó cách SDA 0.37 mm; đã cân cho SDA gập 0.15 mm (một đường bus đang thẳng lại gập: bỏ), hạ pull-up 0.14 mm (SCL xuyên pad lệch tâm), pull-up nằm ngang (pad +3V3 nằm trên đường SCL); chọn treo pull-up phía dưới đường SCL, board cao thêm 0.6 mm, đoạn +3V3 trên B.Cu dài 10.6 mm (trước 7.3). **T46**: bước nút 9.6 mm để tâm khe trùng cột pad pull-up, board rộng thêm 0.9 mm. **T35**: header SWIM dời 0.44 mm, board rộng thêm 0.45 mm (đã cân: NRST xuống B.Cu, thêm một via tín hiệu ở thiết kế đang không có via nào: bỏ) | `_src/common.py`, `batch_a.py`, `batch_c.py`, `batch_d.py` |
| K15 | **Hai lỗi của chính công cụ**, `refkit.selftest` bắt được. (1) Sau khi `survey` đo cả mẫu trong vùng thoát, `room.pair_share` vấp `KeyError` ở thiết kế có cặp vi sai; `refkit.score` chết giữa chừng và để lại `score.json` cũ, nên lúc dựng T03, T22, T24–T28, T37 dòng tóm tắt in điểm và số DRC của bản trước. (2) Cách gom mẫu thành đoạn phụ thuộc thứ tự track trong file board, mà KiCad ghi track theo UUID: dựng lại cùng một thiết kế có thể cho số đoạn khác | (1) Sửa `pair_share` (chỉ tính mẫu ngoài vùng thoát), dựng lại cả tám: bảy cái đạt đúng như đã ghi, **T28 thật ra hỏng DRC** (courtyard tụ bulk chồng courtyard tụ vào của LDO 0.05 mm sau khi tụ bulk hạ 0.1 mm); khối LDO hạ theo 0.1 mm. Hàm dựng nay xoá `score.json` trước khi chấm. (2) `_runs` gom theo thành phần liên thông, hai vật cách đều thì chọn theo nhãn, toạ độ mẫu làm tròn, cộng bằng `math.fsum`; thử trên 100 board × 3 lần xáo thứ tự và đảo chiều track cho kết quả giống hệt; thêm phép kiểm đó vào `selftest`. Mọi con số trong mục này đo lại bằng công cụ đã sửa: trước lần soát 392.7 mm / 161 đoạn (bản đầu ghi 391.0 / 170), board ngoài 2388.3 mm / 29.4 % (bản đầu ghi 2369.0 / 29.1 %) | `refkit/room.py` (`_runs`, `pair_share`), `refkit/selftest.py`, [JOURNAL.md](JOURNAL.md) |
| K16 | **Bước lấy mẫu 0.2 mm làm chiều dài một đoạn chỉ chính xác tới cỡ một bước**, mà ngưỡng "đoạn từ 0.5 mm" cần chính xác hơn thế. Soát lại danh sách "chỗ ngắn không tính" thì thấy 9 thiết kế có lõi STM8 và header nguồn mắc cùng một chỗ: nhánh +5V lên R kéo NRST đi ngang chân GND tròn của header ở 0.475 mm; tính tay thì đoạn đó dài 0.55 mm, phép đo ghi 0.39 mm (hai mẫu) và bỏ qua | `survey(step=...)` và `--step`: đo lại với bước 0.05 mm. Bộ ở commit `c36b7e3`: 400.0 mm / 173 đoạn ở 24 thiết kế (bước 0.2 mm: 392.7 / 161 / 20); ở `b824044`: 6.9 mm / 12 đoạn ở 9 thiết kế (bước 0.2 mm: 0); 12 board ngoài: 29.2 % và 15.7 % (bước 0.2 mm: 29.4 % và 15.9 %). Sửa: R kéo NRST và nhánh +5V dời 0.04 mm về E, cách chân header 0.515 mm (R không hạ xuống được: courtyard của nó đã sát courtyard header); via NRST dưới chip ở T30, T32, T33 dời 0.05 mm về W, PWM1 cách via 0.525 mm (trước 0.475 mm trên 0.43 mm: chưa tới ngưỡng, nhưng bước 0.1 mm đếm thành 0.5 mm). Bộ hiện tại: 0 đoạn ở bước 0.2, 0.1, 0.05 và 0.02 mm; `selftest` đo lại cả 50 thiết kế ở bước 0.05 mm. Khoảng cách gom mẫu thành đoạn tách khỏi bước lấy mẫu (`JOIN_MM` = 0.4 mm), để đổi bước không đổi định nghĩa của một đoạn. Mọi con số khác trong mục này vẫn là số ở bước mặc định 0.2 mm | `refkit/room.py` (`survey(step=)`, `JOIN_MM`, `--step`), `refkit/selftest.py`; `stm8_west`, `stm8_nrst_bcu` trong `_src/common.py` |

Còn lại, cần biết:

- **Phần còn được miễn trong vùng thoát** là đồng của chính linh kiện track đang rời. Nếu xét cả nó (thu vùng thoát của phép đo thứ nhất xuống 0.5 mm) thì còn 2.3 mm / 4 đoạn ở 4 thiết kế: D+ cạnh track CC2 ở khe 0.38 mm trên 0.58 mm
  (T03, T22, T25: hai track rời hai pad kề nhau của connector; hành lang giữa góc pad VBUS và D+ chỉ cho 0.41 mm mỗi bên) và SD_D0 cạnh SD_D1 0.44 mm trên 0.52 mm (T43). Trước lần soát: 490.9 mm / 210 đoạn; sau đợt một: 31.2 mm / 34 đoạn.
  Cũng thuộc loại này: đoạn chéo của CC1 cách chỗ vát của nhánh D- 0.21 mm trên 0.4 mm ở bốn thiết kế có CH340C không xoay.
- 1 chỗ ngắn hơn 0.5 mm còn lại ngoài vùng thoát: EN qua via GND ở T27, 0.477 mm trên 0.19 mm. (Trước K16 là 13 chỗ, 4.9 mm; 12 chỗ trong đó là hai chỗ đã sửa ở K16.)
  6 chỗ ngắn trong vùng thoát (1.1 mm), chật nhất: EN cạnh pad R kéo ở T27, 0.30 mm trên 0.19 mm; năm chỗ còn lại ở khe 0.48–0.50 mm.
- 6.4 mm track đứng giữa một hành lang hẹp ở 5 thiết kế (ngoài vùng thoát): SDA cạnh chân J3 ở T42 (0.40 / 0.57 mm, 3.5 mm), cột +3V3 chui giữa chân 3 và 4 của header ở T43 (0.31–0.49 mm mỗi bên, 1.9 mm),
  EN giữa pad R kéo và pad tụ EN ở T27 (0.30–0.45 mm mỗi bên, 0.6 mm), và hai mẫu UART_TX ở T25, T28 có khe đúng 0.5 mm ở cả hai bên (0.2 mm mỗi thiết kế).
- Ở T28 cặp USB dưới thân chip cách đầu pad cột W 0.78 mm và cột E 1.48 mm: đạt quy ước nhưng không đứng giữa kênh. Muốn đứng giữa phải dời chip 0.35 mm về W, và via GND của điện trở CC1 không còn chỗ.
- Đường CC1 của khối `usb_esd` giờ có ba chỗ lệch nhỏ (0.26, 0.18, 0.22 mm) trong 2.3 mm. Mỗi chỗ có lý do đo được, nhưng nhìn không thẳng; muốn thẳng thì phải nhận một trong ba khe 0.25–0.3 mm.
- Phép đo là hình học thuần. Nó không tính nhiễu xuyên âm, không biết tín hiệu nào nhanh, coi pad vuông bo góc là hình chữ nhật (khe ở góc pad bị tính nhỏ hơn thật tới 0.09 mm), coi mép board là hình chữ nhật bao của Edge.Cuts,
  không xét vùng đổ đồng, và không xét khoảng cách giữa pad với pad hay via với pad (chỉ track với vật bên cạnh nó).
- Đoạn ngang của tuyến nối hai pad VBUS ở 8 thiết kế có D+/D- (T03, T22, T24–T28, T37) nằm sâu thêm 0.225 mm dưới thân connector USB-C; đồng dưới thân connector vẫn chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12 (khai ở `unverified`).
- Các đường nguồn đi vòng mép board đổi chiều dài chút ít khi lùi vào: T25 42.5 → 43.3 mm từ pad VBUS tới chân VCC, T26 54.8 → 54.6 mm tới chân VDD của STM8, +5V của T46 90.6 → 92.4 mm tổng; vẫn chưa tính sụt áp.
- Giao cắt ratsnest của bố trí đổi ở ba thiết kế vì linh kiện dời chỗ: T28 1 → 0, T41 1 → 2, T48 2 → 3 (`P_CROSS` chấm theo số của chính thiết kế tham chiếu, ghi ở `baselines.json`).
- Không board nào được chế tạo hay đo.

Sáu ảnh dưới do `refkit.room.render` vẽ từ file board (chữ và khung thêm sau): đồng F.Cu đỏ sẫm, track B.Cu lam sẫm; chấm đỏ là mẫu track bị ép ngoài vùng thoát, chấm cam là mẫu thuộc cặp vi sai,
chấm tím là mẫu bị chèn trong vùng thoát, số vàng là khe (mm). Ảnh đầu là đúng vùng chủ repo đã cắt; ảnh thứ hai là chỗ đợt một bỏ sót trong chính vùng đó.

![T37 trước và sau](../refkit/img/gian-ra-truoc-sau-T37.png)

![T37 sau đợt một và sau đợt hai, trước chân 2/3 của STM8](../refkit/img/gian-ra-dot-hai-T37.png)

![T24 trước và sau](../refkit/img/gian-ra-truoc-sau-T24.png)

![T27 trước và sau](../refkit/img/gian-ra-truoc-sau-T27.png)

![T44 trước và sau](../refkit/img/gian-ra-truoc-sau-T44.png)

![T46 trước và sau](../refkit/img/gian-ra-truoc-sau-T46.png)

## L. Via khâu rải đều, hàng via chắn dọc track nguồn, mỗi pad GND một – hai via (lần soát thứ chín)

Chủ repo: *"hàng chắn thì giữ nhưng mà giãn khoảng cách ra, tương tự line nguồn cũng nên bọc via nếu có thể, và dải via đều trên toàn board, gần mỗi pad gnd chỉ cần 1 - 2 via là đủ"*.

Bộ thiết kế ở commit `d1a9382`, đo trước khi sửa:

- 297 via GND, cả 297 là via cạnh pad (lần soát thứ tư: mỗi pad GND dán một via trong 1.0 mm). Không có via khâu nào và không có hàng via chắn nào được đặt có chủ ý.
  Thứ duy nhất trông như một hàng là cột bốn via GND của bốn LED ở T35, bước 1.5 mm, đứng giữa cột LED và làn NRST; hai pad cathode ở giữa cột đó có ba via trong 1.0 mm quanh mình.
- Nhìn cả board (hình chữ nhật bao board, không xét chỗ nào đặt được via): ở thiết kế đứng giữa, 46.1 % diện tích xa mọi chỗ nối hai lớp GND hơn 3.6 mm (từng thiết kế 9.7–79.9 %).
- Tám lần soát trước không hỏi câu này: `refkit/ground.py` chỉ hỏi mỗi pad GND có một via trong tầm không, không phép kiểm nào hỏi phần còn lại của board.

Không có căn cứ đo được để nói các board này cần via khâu dày hơn: tín hiệu nhanh nhất đi ngoài module là USB full-speed 12 Mbit/s. Lần soát này áp một **quy ước của chủ repo**, không sửa một lỗi chức năng.

Câu của chủ repo có chỗ nhánh này phải tự đọc ("hàng chắn" nào, "giãn" bao nhiêu, "đều" là bước mấy). Cách đọc dưới đây cần chủ repo xác nhận (mục 6 của `refkit/EVALUATION.md`, điều 12); thông số nằm ở `refkit/limits.json`, mục `stitch_house`:

- **(1) "gần mỗi pad gnd chỉ cần 1 - 2 via"**: mỗi pad GND dán có không quá **2** via GND trong 1.0 mm quanh mép pad. (Có ít nhất một: `refkit/ground.py` đã kiểm từ lần soát thứ tư.)
- **(2) "giãn khoảng cách ra"**: hai via GND không cùng đứng cạnh một pad thì cách nhau (tâm – tâm) ít nhất **1.6 mm** (bằng bề dày board); via chắn ở cùng một bên track cách nhau cỡ 2.5–5 mm, không đứng sát thành hàng rào.
- **(3) "dải via đều trên toàn board"**: ở mọi chỗ *đặt được* một via khâu, chỗ nối hai lớp GND gần nhất (via GND hoặc chân xuyên lỗ GND) cách không quá **3.6 mm**, tức nửa đường chéo của ô lưới **5 mm**.
- **(4) "hàng chắn thì giữ ... line nguồn cũng nên bọc via nếu có thể"**: dọc **hai bên** mỗi track của net lớp nguồn và lớp cặp vi sai, ở mọi chỗ *đặt được* một via chắn, phải có một chỗ nối đất **cùng bên** trong **2.5 mm**.
  "Nếu có thể": chỗ không đặt được thì không đòi.

*Đặt được* là một phép tính khe hở, dùng chung cho lúc đặt và lúc kiểm: mép via (0.6 / 0.3 mm) cách mép board từ 0.5 mm; cả via nằm trong zone GND của cả hai lớp; mép via cách đồng khác net ở **mọi** lớp từ 0.5 mm
(bằng quy ước "còn chỗ thì giãn ra" ở mục K) và cách mép một track rộng w ít nhất w (dải mà đồng đổ lùi khỏi track đó, mục I); cách mép mọi pad GND dán hơn 1.0 mm (pad đó đã có via của nó);
ngoài courtyard của mọi linh kiện và ngoài vùng cấm via hay cấm đổ đồng. Với các điều kiện đó, 3703.8 mm² trong 22 381.6 mm² diện tích board (16.5 %) là chỗ đặt được via khâu,
và 517.0 mm trong 3876.4 mm chiều dài hai bên track nguồn và cặp vi sai (13.3 %) là chỗ đặt được via chắn.

| | Trước (commit `d1a9382`) | Sau |
|---|---|---|
| Via GND | 297 (cả 297 cạnh pad) | **771**: 295 cạnh pad + 233 via chắn + 243 via khâu |
| Chân xuyên lỗ GND (cũng là chỗ nối hai lớp) | 233 | 233 |
| Via GND trên diện tích board | 1.33 /cm² (từng thiết kế 0.0–4.27, giữa 1.39) | 3.44 /cm² (từng thiết kế 0.9–6.4, giữa 3.41) |
| Pad GND dán theo số via trong 1.0 mm quanh nó (388 pad) | 0 via: 59; 1 via: 282; 2 via: 45; 3 via: 2 (T35) | 0 via: 59; 1 via: 286; 2 via: 43; từ 3 via: **0** |
| Cặp via GND cách nhau dưới 1.6 mm mà không cùng một pad | 1 (T43, 1.02 mm) | **0** |
| Chỗ đặt được via khâu mà xa mọi chỗ nối đất hơn 3.6 mm | 2570.1 mm² trong 3703.8 mm² (69.4 %), 184 vùng, cả 50 thiết kế; xa nhất 19.5 mm (T21) | **0**; xa nhất 3.6 mm |
| Chỗ đặt được via chắn mà bên đó không có chỗ nối đất nào trong 2.5 mm | 456.5 mm trong 517.0 mm, 208 đoạn ở 40 thiết kế | **0** |
| Chiều dài hai bên track nguồn và cặp vi sai có chỗ nối đất cùng bên trong 2.5 mm (kể cả chỗ không đặt được via) | 1307.0 mm trong 3876.4 mm (33.7 %) | 2237.7 mm (57.7 %) |
| ... riêng track nguồn (48 thiết kế) | 1080.6 trong 3254.8 mm (33.2 %) | 1978.1 mm (60.8 %) |
| ... riêng cặp vi sai (12 thiết kế; tính cả phía trong của cặp) | 226.2 trong 621.7 mm (36.4 %) | 259.6 mm (41.8 %) |
| Phần diện tích hình chữ nhật bao board xa mọi chỗ nối đất hơn 3.6 mm (không xét đặt được hay không) | từng thiết kế 9.7–79.9 %, giữa 46.1 % | 4.3–68.5 %, giữa 12.35 % |
| Via chắn: cách chỗ nối đất gần nhất | | 1.69–6.09 mm, giữa 2.55 mm |
| Via khâu: cách chỗ nối đất gần nhất | | 2.52–10.0 mm, giữa 4.12 mm |
| Via trên net tín hiệu và nguồn | 32 ở 16 thiết kế | không đổi |
| Vùng đổ đồng GND đã fill, trên tổng diện tích 50 board: F.Cu / B.Cu | 63.9 % / 90.0 % (từng thiết kế, giữa: 64.3 % / 87.7 %) | 64.7 % / 90.0 % (F.Cu thêm 194 mm²: các túi đồng ở L11) |
| Đảo đồng GND trên F.Cu | 82 | 92 (xem L11) |
| ... trong đó đảo có pad mà chỉ có một chỗ nối xuống B.Cu | 10 đảo ở 7 thiết kế | 8 đảo ở 6 thiết kế |
| Thiết kế có board thay đổi | | cả 50 (48 chỉ thêm via; T35, T43 đổi cả via cạnh pad) |
| Kích thước board, track, bố trí linh kiện | | không đổi |
| DRC native, lỗi hình học chặn, quy ước nối đất, khe đồng đổ, thứ tự dòng nguồn, chỗ trống quanh track | 0 / 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 / 0 |
| Điểm | trung bình 97.55, thấp nhất 86.5 | không thiết kế nào đổi điểm |

12 board ngoài, cùng phép đo (`evidence/external/stitch.json`): 316 via GND (172 đứng cạnh một pad GND dán, 144 không cạnh pad nào) + 159 chân xuyên lỗ GND trên 197.4 cm² (từng board 0.33–11.7 via/cm², giữa 1.69); 338 pad GND dán: 177 không có via nào trong 1.0 mm, 130 có một, 22 có hai,
9 có từ ba (ở 4 board); 60 cặp via GND cách nhau dưới 1.6 mm (ở 4 board); phần board xa mọi chỗ nối đất hơn 3.6 mm: 16.4–76.0 %, giữa 44.95 %; dọc track nguồn và cặp vi sai 1361.2 / 4625.6 mm (29.4 %; từng board 7.2–63.7 %)
có chỗ nối đất cùng bên trong 2.5 mm; ở 7 board có đổ đồng GND cả hai lớp ngoài, 2538.4 / 3187.1 mm² (79.6 %) chỗ đặt được via khâu xa mọi chỗ nối đất hơn 3.6 mm.
Tức là **trước** lần soát này bộ thiết kế tham chiếu giống board ngoài (46.1 % so với 44.95 %; 33.7 % so với 29.4 %; 1.39 so với 1.69 via/cm²), còn **sau** nó dày via GND gấp khoảng hai lần mức giữa của board ngoài.
Vì vậy bộ chấm chỉ ghi `metrics.stitch`, không trừ điểm board nào thiếu via khâu.

Từng thiết kế:

| Thiết kế | Via GND trước → sau | Sau: cạnh pad + via chắn + via khâu | Trước: chỗ đặt được via khâu mà hở (mm²) | Trước: thiếu via chắn (mm) | Phần board xa mọi chỗ nối đất hơn 3.6 mm (%) | Chỗ đặt được via khâu (mm²) | Chỗ đặt được via chắn (mm) |
|---|---|---|---|---|---|---|---|
| T01 | 2 → 3 | 2 + 0 + 1 | 3.8 | 0 | 13.4 → 9.1 | 7 | 0 |
| T02 | 3 → 4 | 3 + 0 + 1 | 5 | 0 | 13.6 → 8.9 | 8.5 | 0 |
| T03 | 5 → 6 | 5 + 0 + 1 | 0.5 | 0 | 9.7 → 8.8 | 16 | 0 |
| T04 | 1 → 3 | 1 + 1 + 1 | 8.2 | 0.9 | 46.2 → 19.4 | 15 | 0.9 |
| T05 | 2 → 5 | 2 + 2 + 1 | 0.5 | 1.4 | 26 → 10.6 | 8.8 | 1.4 |
| T06 | 3 → 7 | 3 + 1 + 3 | 17 | 1 | 31.1 → 10 | 28 | 1 |
| T07 | 2 → 5 | 2 + 0 + 3 | 4 | 0 | 27.7 → 7.6 | 9.8 | 0 |
| T08 | 2 → 3 | 2 + 0 + 1 | 2.2 | 0 | 23.8 → 8.7 | 3.2 | 0 |
| T09 | 3 → 7 | 3 + 2 + 2 | 10.5 | 1.8 | 38.9 → 12.2 | 23.5 | 2.1 |
| T10 | 3 → 5 | 3 + 1 + 1 | 1.8 | 0.2 | 15.7 → 4.6 | 8.5 | 0.2 |
| T11 | 4 → 6 | 4 + 1 + 1 | 1.8 | 0.2 | 14.9 → 4.3 | 5.2 | 0.2 |
| T12 | 4 → 11 | 4 + 2 + 5 | 29.8 | 1.8 | 40.7 → 8.7 | 54.2 | 2.1 |
| T13 | 6 → 11 | 6 + 2 + 3 | 10.8 | 1.6 | 26.5 → 14.2 | 43.8 | 3.3 |
| T14 | 5 → 7 | 5 + 1 + 1 | 7.2 | 0.7 | 13.2 → 6.9 | 14.8 | 0.7 |
| T15 | 9 → 15 | 9 + 3 + 3 | 16.5 | 2.3 | 22 → 9.9 | 56.2 | 4 |
| T16 | 0 → 2 | 0 + 0 + 2 | 5.5 | 0 | 47.4 → 19.5 | 12.5 | 0 |
| T17 | 2 → 4 | 2 + 0 + 2 | 5.2 | 0 | 28 → 13.4 | 18.2 | 0 |
| T18 | 2 → 10 | 2 + 5 + 3 | 15 | 11.2 | 56.7 → 11.1 | 18.8 | 11.2 |
| T19 | 3 → 11 | 3 + 5 + 3 | 5.5 | 11.2 | 52.1 → 11.1 | 7.8 | 11.2 |
| T20 | 5 → 19 | 5 + 8 + 6 | 60.8 | 17.6 | 44.6 → 9 | 81.2 | 19 |
| T21 | 6 → 19 | 6 + 0 + 13 | 157 | 0 | 64 → 30.8 | 170 | 0 |
| T22 | 14 → 24 | 14 + 1 + 9 | 83.2 | 0.7 | 46 → 26.1 | 128.5 | 1.7 |
| T23 | 6 → 18 | 6 + 0 + 12 | 142.2 | 0 | 64.4 → 33.1 | 144.5 | 0 |
| T24 | 6 → 10 | 6 + 0 + 4 | 29 | 0 | 29.8 → 15.2 | 63.8 | 0 |
| T25 | 8 → 19 | 8 + 10 + 1 | 15.5 | 16.9 | 24.8 → 11.6 | 64.5 | 20.4 |
| T26 | 9 → 27 | 9 + 10 + 8 | 49.5 | 21.2 | 40.7 → 9.6 | 125.8 | 25.6 |
| T27 | 12 → 28 | 12 + 6 + 10 | 58 | 11.7 | 55.7 → 28.6 | 106.8 | 12.7 |
| T28 | 8 → 22 | 8 + 7 + 7 | 87.5 | 16.5 | 38.6 → 7.2 | 151.2 | 16.8 |
| T29 | 1 → 6 | 1 + 4 + 1 | 2.5 | 7.7 | 66 → 17.9 | 5.2 | 7.7 |
| T30 | 8 → 22 | 8 + 7 + 7 | 93.2 | 12.3 | 56.4 → 12.5 | 110.5 | 16.5 |
| T31 | 11 → 24 | 11 + 10 + 3 | 45 | 20.1 | 45.5 → 16.8 | 73.5 | 28.8 |
| T32 | 14 → 29 | 14 + 9 + 6 | 103.2 | 19.3 | 54.6 → 15.9 | 116.5 | 23.4 |
| T33 | 8 → 28 | 8 + 16 + 4 | 102.5 | 31.6 | 66.4 → 12.1 | 132.2 | 33 |
| T34 | 1 → 8 | 1 + 1 + 6 | 25 | 0.7 | 78.9 → 33.3 | 44.8 | 0.7 |
| T35 | 6 → 11 | 4 + 6 + 1 | 14 | 12.8 | 55.8 → 19 | 20.2 | 12.8 |
| T36 | 1 → 7 | 1 + 2 + 4 | 34.8 | 3.2 | 49.3 → 12.2 | 45.8 | 4.9 |
| T37 | 18 → 61 | 18 + 28 + 15 | 267 | 63.5 | 53.8 → 8.7 | 367.8 | 67 |
| T38 | 3 → 17 | 3 + 10 + 4 | 24.2 | 19.3 | 53.1 → 6.1 | 48 | 23 |
| T39 | 4 → 19 | 4 + 10 + 5 | 21 | 18.9 | 44.5 → 6.1 | 52.8 | 23.2 |
| T40 | 10 → 36 | 10 + 8 + 18 | 253 | 14.8 | 59.5 → 24.6 | 314.5 | 17.3 |
| T41 | 1 → 6 | 1 + 4 + 1 | 5.5 | 7.8 | 49.7 → 18.1 | 7.5 | 7.8 |
| T42 | 6 → 21 | 6 + 1 + 14 | 163.5 | 0.4 | 61.5 → 31.6 | 176.5 | 0.4 |
| T43 | 8 → 13 | 8 + 4 + 1 | 11.5 | 6.2 | 46.2 → 30.1 | 13.5 | 6.2 |
| T44 | 13 → 34 | 13 + 7 + 14 | 159.8 | 15.6 | 59.4 → 28.2 | 186 | 15.6 |
| T45 | 0 → 3 | 0 + 2 + 1 | 3.8 | 4.9 | 62.3 → 32.4 | 11.2 | 4.9 |
| T46 | 14 → 31 | 14 + 4 + 13 | 109.8 | 8.5 | 45.7 → 9 | 139.2 | 9.9 |
| T47 | 1 → 2 | 1 + 1 + 0 | 6.5 | 0.6 | 79.9 → 68.5 | 6.5 | 0.6 |
| T48 | 4 → 9 | 4 + 4 + 1 | 17.8 | 10.1 | 40.2 → 13.2 | 22.5 | 11.8 |
| T49 | 6 → 19 | 6 + 9 + 4 | 69.8 | 18.5 | 54.7 → 34.9 | 100 | 20 |
| T50 | 24 → 54 | 24 + 18 + 12 | 203.2 | 40.8 | 47 → 25.7 | 313 | 47 |

Bài toán gặp khi làm:

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| L1 | Không công cụ nào hỏi "phần còn lại của board có via GND không". DRC không có luật nào cho việc đó; `ground.py` chỉ nhìn từng pad | `refkit/stitch.py`: bốn điều ở trên, đo trên file board. Lưới dò 0.5 mm cho câu "chỗ này đặt được via không"; dọc track dò mỗi 0.25 mm cho hàng chắn. `--png` tô chỗ đặt được (lục sẫm), chỗ đặt được mà còn hở (đỏ sẫm), chỗ thiếu via chắn (chấm đỏ) | `python -m refkit.stitch board.kicad_pcb --topo T37 --house --png stitch.png` |
| L2 | Nguyên tắc của bộ này là `plan.json` ghi từng toạ độ kèm lý do. 476 via khâu viết tay thì mỗi lần dời một track phải dời lại cả đám, và lý do của từng via đều giống nhau | Ngoại lệ duy nhất, có kiểm: plan chỉ ghi **luật** (`"stitch": {...}`); `refkit/plan.py` lưu board, đọc lại bằng bộ đọc thuần Python, gọi `stitch.place` (hàng chắn → nút lưới 5 mm canh giữa board → lấp chỗ còn hở), đặt đúng các via đó rồi mới fill zone. Phép kiểm dùng chung đoạn mã ấy: bỏ hết via khâu của một board rồi tính lại thì ra đúng các via trong file (kiểm trên cả 50 thiết kế; `selftest` giữ phép thử trên T10). Kết quả không phụ thuộc thứ tự track trong file | `refkit/plan.py`, `stitch.place`, `Design.zone(stitch=True)` |
| L3 | Bản đầu của luật hàng chắn chỉ đòi "có một chỗ nối đất trong 2.5 mm". Via chắn hai bên một track 0.4 mm cách nhau 2.02 mm, nên đặt xong một bên thì bên kia bị coi là đã có: hàng chắn chỉ mọc một bên | Chỗ nối đất phải đứng **cùng bên** track (ngoài mép track ở bên đó). Lỗi lộ ra nhờ phép thử trên board giả "một track nguồn dài 16 mm" đòi via ở cả hai bên; khi đó cả 50 thiết kế đã dựng theo luật cũ và phải dựng lại | `stitch.escorts` |
| L4 | Via đứng cách track rộng 0.8 mm đúng 0.5 mm thì nằm trong dải mà đồng đổ lùi khỏi track đó (0.8 mm, mục I): vành via hở khỏi đồng đổ F.Cu, via không nối gì ở mặt trên | Khe via – track là max(0.5 mm, bề rộng track): cạnh track 0.8 mm tâm via cách trục track 1.51 mm, cạnh track 0.4 mm là 1.01 mm | `Field.track_keep` |
| L5 | T47: zone GND không phủ phía cách ly của opto. Một via rơi đúng lên đường bao zone: nửa trong nửa ngoài | Cả via phải nằm trong đường bao zone GND của cả hai lớp, sâu ít nhất 0.1 mm. T47 vì thế chỉ có 6.5 mm² đặt được via: thêm 1 via chắn, không via khâu nào | `ZONE_INSET_MM` |
| L6 | Via khâu đặt cạnh một pad GND sẽ thành via thứ ba của pad đó, trái điều 1 | Via khâu và via chắn đứng cách mép mọi pad GND dán hơn 1.0 mm. Hai pad đã có ba via từ trước là hai cathode giữa của T35: bốn cathode nay dùng chung **hai** via đứng giữa hai hàng LED (cách mép mỗi pad 0.24 mm), cột bốn via bước 1.5 mm thành hai via cách nhau 3.0 mm | `_src/batch_c.py` (T35) |
| L7 | T43: via của tụ 10u và via của tụ 100n cách nhau 1.02 mm | Via của tụ 10u lên phía trên pad (khe 0.69 mm), giữa đoạn chéo của CLK (F.Cu, 0.53 mm) và của D0 (B.Cu, 0.55 mm): hai via cách nhau 3.9 mm. Đã thử một via chung giữa hai pad: **bỏ**, vì đảo đồng F.Cu của hai tụ khi đó chỉ còn một chỗ nối xuống mặt GND | `_src/batch_f.py` (T43) |
| L8 | Phép kiểm cũ "xoá via cạnh chân GND của LDO, rồi xoá tiếp via gần nhất → `R_GND_TIE`" hỏng: quanh chân đó nay còn via khâu trong tầm 2 mm | Phép kiểm xoá dần từ gần tới xa cho tới khi chân GND xa mọi via hơn ngưỡng, rồi mới đòi `R_GND_TIE`. Đây cũng là một hệ quả thật: board có via khâu thì mất một via cạnh pad ít bị bộ chấm thấy hơn (quy ước nối đất của `reference check` vẫn bắt) | `refkit/selftest.py` |
| L9 | Board ngoài: phép "đặt được" đòi zone GND ở cả hai lớp ngoài. 5 trong 12 board không có (đổ đồng GND chỉ ở một lớp ngoài, mặt đất ở lớp trong của board 4 lớp, hoặc không đổ đồng), nên số "còn hở" của chúng bằng 0 một cách vô nghĩa | Thêm số đo `whole`: từ mọi điểm của hình chữ nhật bao board tới chỗ nối đất gần nhất, không xét đặt được hay không. Đây là số dùng để so với board ngoài; số theo phép "đặt được" chỉ báo cho 7 board có đổ đồng cả hai lớp ngoài | `stitch.whole_board`, `refkit/fetch_refs.py` |
| L10 | File board không ghi via nào đặt để làm gì | `classify()` đoán theo chỗ đứng: trong 1.0 mm quanh một pad GND dán là via cạnh pad; đứng đúng cự ly via chắn cạnh một track cần chắn là via chắn; còn lại là via khâu. Con số 233 / 243 ở bảng trên khớp với số `place()` đã đặt (233 via chắn; 150 nút lưới + 93 via lấp) | `stitch.classify` |
| L11 | Số đảo đồng GND trên F.Cu tăng từ 82 lên 92 | Không phải đồng bị cắt thêm: đó là những túi đồng F.Cu giữa các track mà trước đây KiCad bỏ đi vì không nối vào đâu (zone đặt "bỏ đảo không nối"); nay có một via khâu hay via chắn đứng trong túi nên túi đồng được giữ lại và nối xuống mặt GND (T26 4 → 6, T27 4 → 8, T43 3 → 4, T46 5 → 6, T50 4 → 6). Hai đảo có pad trước chỉ có một chỗ nối (vỏ khe thẻ ở T44, tụ C6 ở T50) nay có thêm chỗ nối | `python -m refkit.ground` |

Cái giá và giới hạn:

- **Số via GND tăng 2.6 lần** (297 → 771), nhiều nhất ở T37 (18 → 61, tức 5.25 via/cm²). Mỗi via là một lỗ khoan và một chỗ mặt đồng B.Cu bị đục; chưa tính chi phí khoan, chưa có board nào được chế tạo.
- **Cặp vi sai gần như không có hàng chắn.** Trong 233 via chắn, 229 đứng cạnh track nguồn và chỉ 4 đứng cạnh cặp RS-485 (T38, T39, T40, T50); cặp USB ở 8 thiết kế không có via chắn nào.
  Dọc cặp vi sai chỉ 7.0 mm trong 621.7 mm (1.1 %) đặt được via: cặp USB dài 8–18 mm, đi giữa hai điện trở CC rồi (ở sáu thiết kế có CH340C) dưới thân chip, nơi kênh giữa hai hàng pad chỉ còn 1.125 mm mỗi bên cặp
  (T28: 0.78 / 1.48 mm); via 0.6 mm với khe 0.5 mm mỗi phía cần 1.6 mm. Muốn có via chắn ở đó phải nhận khe via – track 0.2–0.25 mm và cho via đứng dưới thân chip; nhánh này không làm, chủ repo quyết.
- **"Rải đều" chỉ xét chỗ đặt được**, tức 16.5 % diện tích board. Dưới thân linh kiện không có via khâu: ở thiết kế đứng giữa, 12.35 % diện tích board vẫn xa mọi chỗ nối đất hơn 3.6 mm;
  nhiều nhất là T47 (68.5 %, phía cách ly của opto không có GND), rồi T49, T34, T23, T45, T42, T21, T43 (30–35 %: module ESP32, còi, khe thẻ).
- **86.7 % chiều dài hai bên track nguồn không đặt được via chắn** và không bị tính là thiếu. Vật cản đầu tiên tìm thấy, theo chiều dài: sát pad khác net 45.7 %, trong 1.0 mm quanh pad GND 11.8 %, sát mép board 11.8 %,
  dưới thân linh kiện 8.8 %, sát track khác net 6.2 %. 10 thiết kế (T01, T02, T03, T07, T08, T16, T17, T21, T23, T24) không có via chắn nào.
- Các con số 5 mm, 3.6 mm, 2.5 mm, 1.6 mm là cách nhánh này diễn giải, không lấy từ chuẩn nào. Lưới 5 mm ứng với λ/20 ở khoảng 1.4 GHz trên FR-4 (εr ≈ 4.3, giả định): dư xa so với tín hiệu trên các board này, nên đây là quy ước trình bày, không phải yêu cầu điện đã tính.
- Phép đo là hình học thuần: không tính trở kháng hay điện cảm đường hồi, không mô phỏng, coi pad vuông bo góc là hình chữ nhật, coi mép board là hình chữ nhật bao của Edge.Cuts.
- Chiều dài "hai bên" của cặp vi sai tính cả phía trong của cặp (giữa hai track), nơi không bao giờ đặt được via; nên tỉ lệ "đặt được" của cặp vi sai bị kéo thấp xuống.
- Via khâu chiếm chỗ trên B.Cu: lần tới cần luồn một track qua B.Cu ở vùng đã khâu thì phải dựng lại (via được tính lại theo track mới, nên không phải dời tay).
- Mất một via cạnh pad nay ít bị bộ chấm thấy hơn (L8).
- Không board nào được chế tạo hay đo.

Các ảnh dưới do `refkit.stitch.render` vẽ từ file board (chữ và khung thêm sau), trái là commit `d1a9382`, phải là hiện tại: nền nâu sẫm là vùng đổ đồng GND thật của F.Cu (mặt B.Cu đổ kín bên dưới, không vẽ),
nền đen là chỗ không có đồng (khe quanh track và pad); phủ lên đồng đổ, lục sẫm là chỗ đặt được một via khâu và đỏ sẫm là chỗ đặt được mà còn xa mọi chỗ nối đất; track cam là net nguồn và cặp vi sai; via trắng đứng cạnh pad GND, via lam nhạt là via chắn, via lục là via khâu, vòng vàng sẫm là chân xuyên lỗ GND; chấm đỏ là chỗ đặt được via chắn mà thiếu.

![T37 trước và sau](../refkit/img/via-khau-truoc-sau-T37.png)

![T50 trước và sau](../refkit/img/via-khau-truoc-sau-T50.png)

![T21 trước và sau](../refkit/img/via-khau-truoc-sau-T21.png)

![T46 trước và sau](../refkit/img/via-khau-truoc-sau-T46.png)

## M. Khe giữa hai pad của hai linh kiện (đo ngày 12/12, không thiết kế nào phải sửa)

Chủ repo hỏi: *"làm sao để bạn tránh việc các trace không đi giữa 2 pad hẹp hay luồn dưới bụng linh kiện"*. Nửa sau đã có phép kiểm chặn (`under_body`, mục H). Nửa đầu chưa có phép kiểm nào hỏi thẳng:
`under_body` chỉ xét pad của một linh kiện, DRC chỉ đòi 0.2 mm, và `refkit.room` cho qua một track đứng đúng giữa một hành lang hẹp.

| | Bài toán | Cách giải |
|---|---|---|
| M1 | Không biết 50 thiết kế có track nào chui khe hẹp giữa hai linh kiện hay không | `refkit/gaps.py`: với mỗi cặp pad của hai linh kiện khác nhau có khe đồng–đồng tới 2.5 mm, tìm track khác net có trục cắt đoạn ngắn nhất nối hai pad; chỗ còn lại mỗi bên là (khe − bề rộng track) / 2. Kết quả: 548 chỗ, hẹp nhất 0.3 mm mỗi bên |
| M2 | Đặt mức chặn ở đâu | 0.3 mm mỗi bên, đúng bằng chỗ hẹp nhất đang có (T27: EN qua khe 0.85 mm giữa C8 và R3, hai linh kiện của chính net đó). Mức này giữ nguyên hiện trạng chứ không suy ra từ tiêu chuẩn; 37 chỗ 0.3–0.5 mm được liệt kê ở mức `tight` để xem lại |
| M3 | Phép kiểm sau khi đi dây đến quá muộn: muốn sửa phải dời linh kiện và vẽ lại | chế độ `--lanes` chạy trên board mới bố trí: khe hẹp nhất giữa từng cặp linh kiện và số track đi lọt, n = ⌊(g − 0.5) / (w + 0.5)⌋; khe dưới w + 0.6 mm là khe đóng. Bước 5a của vòng làm việc |
| M4 | Phép kiểm có phân biệt được board tốt và board thường không | 12 board ngoài: 57 chỗ `block` ở 6/12 board, khe hẹp nhất có track đi qua 0.47 mm; 50 thiết kế ở đây: 0 chỗ, 0.85 mm |

Chưa làm: mức `tight` chưa bị chặn và chưa được soát từng chỗ; phép kiểm chưa xét via và track khác như vật chắn của khe.
