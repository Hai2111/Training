# Quy ước layout của bộ tham chiếu, trên một trang

> **Đây không phải luật đã duyệt.** Luật layout chính thức nằm ở [Hai2111/LayoutRule](https://github.com/Hai2111/LayoutRule) và chỉ đổi khi owner duyệt (`GOVERNANCE.md` của repo đó).
> Trang này ghi các quy ước mà 50 board của `refdesigns/` đang giữ, ở trạng thái **PROPOSED**. Chỗ nào trang này khác LayoutRule thì LayoutRule thắng.
> Đề xuất gửi owner, kèm số đo và các chỗ đang đụng nhau: [reviews/layout_rule_proposals/PR_reference-set-conventions_2026-12-14.md](../reviews/layout_rule_proposals/PR_reference-set-conventions_2026-12-14.md).

Bản rút gọn của [HAND_LAYOUT.md](HAND_LAYOUT.md). Quy ước ở đây phát biểu bằng **tham số của board**, không bằng tên một board hay một linh kiện: board nào cũng dùng được cùng một phát biểu, chỉ thay giá trị tham số.
Lý do, ví dụ và cú pháp `plan.json` nằm ở mục ghi trong cột cuối của bảng.

Cột "Mặc định" là giá trị mà bộ thiết kế tham chiếu dùng (board hai lớp, khe DRC 0.2 mm, track tín hiệu 0.25 mm). Các giá trị đó chưa được kiểm bằng gia công hay đo điện;
không phép kiểm nào tính trở kháng, dòng hay nhiệt. `B` là đường dẫn tới file `.kicad_pcb`.

## 0. Ba chỗ trang này đang trái LayoutRule

Đối chiếu với LayoutRule `main` commit `ddb8127` (2026-11-29). Chưa chỗ nào được sửa; owner chưa phân xử.

| LayoutRule quy định | Trang này và 50 board | Số đo |
|---|---|---|
| Một bề rộng trace cho cả board; dòng lớn đi bằng đồng đổ dọc theo trace (`POWER_ROUTING.md`) | quy ước 9 và 11 dùng track nguồn rộng | 44 / 50 board có hơn một bề rộng |
| Via cách mọi pad ít nhất 0.3 mm, kể cả pad cùng net (`POWER_ROUTING.md`) | quy ước 4 chỉ đòi 0.1 mm; quy ước 8 đặt via sát pad GND | 215 / 803 via dưới 0.3 mm |
| Chạc ba không có góc 90° (`POWER_ROUTING.md`) | quy ước 2 không cấm | 65 chạc ở 29 board |

## 1. Tham số

| Ký hiệu | Nghĩa | Mặc định |
|---|---|---|
| c | khe hở đồng–đồng nhỏ nhất theo luật DRC của board | 0.2 mm |
| w | bề rộng của track đang xét | tín hiệu 0.25 mm; nguồn từ 0.4 mm |
| s | khoảng giãn: khoảng cách muốn có giữa một track và đồng khác net khi còn chỗ | 0.5 mm |
| m | chỗ còn lại tối thiểu mỗi bên khi một track đi qua khe giữa hai pad | 0.3 mm |
| e | vùng thoát: đoạn đầu của track tính từ pad nó vừa rời | 1.5 mm |
| z | khe hở gốc của vùng đổ đồng | 0.25 mm |
| p | bước chân của một hàng pad | theo footprint |
| g | khe đồng–đồng giữa hai pad | đo trên board |

Khi board có lớp gia công khác (c khác) hay bề rộng track khác, đổi tham số rồi áp nguyên các công thức dưới đây. `refkit.gaps` nhận m và s qua `--block` và `--good`.

## 2. Thứ tự làm

1. Tách board thành khối: mỗi IC, transistor, đầu nối cùng các linh kiện nối trực tiếp với nó. `python -m refkit.pick B` tra giúp khối nào có thiết kế tham chiếu trong repo.
2. Đặt theo thứ tự: đầu nối và linh kiện có vị trí cơ khí → chuỗi nguồn → khối giao tiếp sát đầu nối của nó → IC trung tâm → kênh lặp lại → vệ tinh.
   Với mỗi IC, viết thứ tự chân ở cả bốn hướng xoay rồi chọn hướng ít bắt chéo nhất.
3. Trước khi đi dây: `python -m refkit.gaps B --lanes --png lanes.png`. Khe nào hẹp hơn w + 2m là tường. Đường nào phải băng qua một hàng linh kiện thì hàng đó phải có khe đủ rộng; không có thì nới linh kiện ngay.
4. Trước mỗi track, trả lời ba câu: đường thẳng nối hai pad có cắt bụng linh kiện hay khe hẹp nào không; hành lang sẽ đi rộng bao nhiêu và mấy net cùng đi; track rời pad theo hướng nào.
5. Chạy các lệnh kiểm ở mục 3. Lỗi nào cũng sửa bằng xếp lại linh kiện trước, nắn track sau.

## 3. Quy ước

| # | Quy ước | Điều kiện | Mặc định | Lệnh kiểm | Mục trong HAND_LAYOUT.md |
|---|---|---|---|---|---|
| 1 | Qua DRC của KiCad, không net nào hở | theo luật của board | c = 0.2; via 0.6 / 0.3 mm | `python -m refkit.drc B` | Vòng làm việc |
| 2 | Track chỉ đi ngang, dọc, 45°; không mẩu vụn, không gập nhọn, không vẽ đè lên chính nó | lệch góc ≤ 0.5°; mỗi đoạn ≥ 0.12 mm | | `python -m refkit.geometry B` | Soát hình học |
| 3 | Track vào pad vuông góc với mép pad và đúng trục pad; đầu track ở tâm pad | lệch tâm ≤ 0.06 mm | | `refkit.geometry` (`pad_entry`, `off_centre`) | Track vào pad |
| 4 | Via không đè lên pad dán | mép via cách mép pad ≥ 0.1 mm | | `refkit.geometry` (`via_on_pad`) | Soát hình học |
| 5 | Không track hay via khác net đi qua bụng một linh kiện: vùng giữa các pad dán của nó, trên lớp có pad | 0 chỗ | | `refkit.geometry --bellies under.png` (`under_body`) | Bụng linh kiện |
| 6 | Track chỉ đi qua khe giữa pad của hai linh kiện khi khe đủ rộng | bắt buộc g ≥ w + 2m; nên g ≥ w + 2s; n track cùng đi: g ≥ n·w + (n + 1)·s | 0.85 / 1.25 mm cho một track 0.25 mm | `python -m refkit.gaps B` | Khe giữa hai pad của hai linh kiện |
| 7 | Còn chỗ thì giãn ra: ngoài vùng thoát e, track cách đồng khác net và cách track khác ít nhất s; mép track cách mép board ít nhất s + 0.25 mm | s | 0.5 mm; mép board 0.75 mm | `python -m refkit.room B --house` | Chỗ trống quanh track |
| 8 | Pad GND không đi dây: mỗi pad một – hai via đứng cạnh, nối qua vùng đổ đồng | via cách mép pad ≤ 1.0 mm; ≤ 2 via mỗi pad; via của hai pad khác nhau cách ≥ 1.6 mm | | `python -m refkit.ground B --pads --house` | Nối đất |
| 9 | Vùng đổ đồng cách một track ít nhất bằng bề rộng của track đó | khe = max(z, w) | z = 0.25 mm | `python -m refkit.ground B --pour --house` | Khe đồng đổ quanh track |
| 10 | Dòng nguồn có thứ tự: nguồn cấp → linh kiện bảo vệ → pad tụ bulk → chia nhánh → pad tụ decoupling → chân tải. Track đi xuyên qua pad, không rẽ nhánh vào tụ | không có đường đồng nào đi tắt qua một linh kiện trong chuỗi | | `python -m refkit.flow --topo Txx --pcb B --house` | Thứ tự dòng nguồn |
| 11 | Track nguồn đủ rộng; chỉ thắt cổ khi vào pad hẹp hơn nó | w nguồn ≥ mức của board; đoạn cổ ≤ 2.0 mm | 0.4 mm | `python -m refkit.score` (`R_POWER_WIDTH`) | Kỹ thuật đi dây |
| 12 | Linh kiện vệ tinh sát chân nó phục vụ; tụ nằm trên đường nguồn vào chân | khe pad–pad và đường đồng tới chân trong mức "tốt" của loại vệ tinh đó | tụ decoupling 1.5 mm, đường đồng 3.0 mm; các loại khác ở `limits.json` | `refkit.score` (`P_SAT_GAP`, `R_DECOUPLE_PATH`) | Thứ tự quyết định khi bố trí |
| 13 | Cặp vi sai đi cặp bằng một đường tâm: hai track cùng bề rộng, khe không đổi, tách đối xứng ở hai đầu | bề rộng và khe theo net class của cặp; hai đường lệch dài trong mức cho phép | lệch dài nên ≤ 1.0 mm | `python -m refkit.diffpair B --kicad` | Cặp vi sai |
| 14 | Via khâu rải đều trên vùng đổ đồng; via chắn dọc hai bên track nguồn và cặp vi sai ở chỗ đặt được | chỗ nào đặt được via thì cách chỗ nối đất gần nhất ≤ 3.6 mm; via chắn trong 2.5 mm | | `python -m refkit.stitch B --house` | Via khâu và hàng via chắn |
| 15 | Đổi lớp là lối cuối cùng | chỉ khi đã chứng minh mạch không vẽ phẳng được; đặt trên net trở kháng thấp; ưu tiên dùng chân xuyên lỗ thay cho via | | `refkit.score` (`R_VIA`) | Bụng linh kiện, bước 5 |

Quy ước 1 là cổng cứng của bộ chấm. Quy ước 2–6 là lỗi chặn của `refkit.geometry` và `refkit.gaps` (mã thoát 1).
Quy ước 7–10 và 14 chạy với `--house`: bộ chấm ghi lại nhưng không trừ điểm, vì số đo trên board ngoài cho thấy phần lớn board thật không giữ được chúng ở mọi chỗ.

## 4. Chỗ quy ước cho phép khác đi

Mỗi dòng là một ngoại lệ đã nằm trong chính phép kiểm, áp cho mọi board như nhau.

| Chỗ | Quy ước | Được phép |
|---|---|---|
| Trong vùng thoát e của pad track vừa rời | 7 | pad kề bên của **chính linh kiện đó**, cùng track và via của các pad ấy, được đứng gần tới c. Đồng của linh kiện khác thì không |
| Hành lang do footprint quyết định (giữa hai chân, giữa hai hàng chân) hẹp hơn w + 2s | 7 | track đứng đúng giữa hành lang, lệch tối đa 0.1 mm |
| Hành lang do cách xếp linh kiện mà ra | 7 | không ngoại lệ: nới linh kiện |
| Khe giữa pad của hai linh kiện mà track đang rời chính hai linh kiện đó | 6 | g từ w + 2m, dù chưa tới w + 2s |
| Net của chính một IC đi giữa các hàng chân của nó; cầu nối hai pad cùng net của một linh kiện | 5 | được phép, phép kiểm ghi ở `under_own` |
| Track ở lớp bên kia của board; track giữa hai chân xuyên lỗ | 5 | không tính |
| Chỗ không đặt được via: dưới thân linh kiện, sát đồng khác net | 14 | miễn |
| Track nguồn vào pad hẹp hơn nó | 11 | thắt cổ, đoạn cổ tối đa 2.0 mm |

## 5. Hàng chân: hệ quả của các quy ước trên

Một hàng chân bước p, mỗi chân một track rộng w đi thẳng ra:

- Track rộng nhất dùng được: w ≤ p − c.
- Hai làn kề nhau cách nhau p − w. Nếu p ≥ w + s thì hàng chân tự đạt quy ước 7, không cần ngoại lệ nào.
- Nếu p < w + s, các làn chỉ được đứng gần nhau trong vùng thoát e (dòng đầu của mục 4) và phải toả ra tới s trước khi rời vùng đó. n làn toả đều về hai phía cần mỗi phía một khoảng ngang (n − 1) / 2 · (w + s − p).
- Cả bó chỉ được gập 45° cùng một chỗ khi hai đoạn chéo song song còn cách nhau ít nhất c, tức p / √2 − w ≥ c. Không đạt thì mỗi làn gập ở một chỗ riêng.

Với c = 0.2 mm, s = 0.5 mm:

| Bước p (mm) | w lớn nhất (mm) | w dùng (mm) | Hai làn kề nhau cách (mm) | Cần vùng thoát | Gập 45° cùng lúc (khe còn lại, mm) | 8 làn toả ngang mỗi phía (mm) |
|---|---|---|---|---|---|---|
| 0.40 | 0.20 | 0.20 | 0.20 | có | **không** (0.08) | 1.05 |
| 0.50 | 0.30 | 0.25 | 0.25 | có | **không** (0.10) | 0.88 |
| 0.65 | 0.45 | 0.25 | 0.40 | có | được (0.21) | 0.35 |
| 0.80 | 0.60 | 0.25 | 0.55 | không | được (0.32) | 0.00 |
| 0.95 | 0.75 | 0.25 | 0.70 | không | được (0.42) | 0.00 |
| 1.27 | 1.07 | 0.25 | 1.02 | không | được (0.65) | 0.00 |

Ở cột gập 45°, khe còn lại nhỏ hơn s thì chỗ gập đó phải nằm trong vùng thoát.

Giới hạn của bằng chứng: trong bộ tham chiếu, hàng chân bước 0.5 và 0.65 mm đạt mọi quy ước với nhiều nhất 5 làn kề nhau cùng đi ra. Bó nhiều làn hơn mà e không đủ chỗ để toả thì **chưa có quy ước**; xem mục 7.

## 6. Khi một phép kiểm báo lỗi

1. Chỗ bắt chéo có thật không? Đổi phía track vào chân có thể làm nó biến mất.
2. Xoay IC cho thứ tự chân khớp thứ tự nơi nhận.
3. Dời linh kiện hẳn về một phía của đường đó, hoặc nới khe giữa hai linh kiện tới n·w + (n + 1)·s.
4. Đi vòng theo mép board.
5. Chứng minh mạch không vẽ phẳng được rồi mới đổi lớp.

Bảng tra từng thông báo lỗi và cách sửa: mục "Khi DRC hoặc bộ chấm báo lỗi" của HAND_LAYOUT.md.

## 7. Phạm vi

Các quy ước trên là hình học, nên phát biểu được cho mọi board. Còn những điều sau thì **chưa có quy ước nào**, với mọi board:

- Bó nhiều làn rời một hàng chân có p < w + s mà vùng thoát e không đủ chỗ để toả ra.
- Pad GND mà vùng đổ đồng không len tới được vì khe quanh nó nhỏ hơn 2z cộng bề rộng đồng nhỏ nhất.
- Via đặt trong một pad tản nhiệt lớn (quy ước 4 hiện cấm mọi via trên pad dán).
- Board từ bốn lớp trở lên: quy ước 8, 9, 14 viết cho vùng đổ đồng GND ở hai mặt.
- Hàn và lắp ráp: nối đặc hay nan nhiệt, khoảng cách giữa các thân linh kiện cho máy gắp.
- Điện: trở kháng, dòng qua track và via, nhiệt, nhiễu.

Bằng chứng hiện có chỉ là bộ thiết kế tham chiếu của repo (board hai lớp nhỏ) và số đo hình học trên board ngoài. Linh kiện không thuộc họ nào trong bộ tham chiếu thì không có thiết kế mẫu: đọc mục layout trong datasheet của chính nó và LayoutRule.
