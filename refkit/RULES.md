# Luật layout trên một trang

Bản rút gọn của [HAND_LAYOUT.md](HAND_LAYOUT.md) cho agent đang layout một board. Mỗi luật có một con số và một lệnh kiểm. Lý do, ví dụ và cú pháp `plan.json` nằm ở mục ghi trong cột cuối.

Các con số ở đây là **quy ước của bộ 50 thiết kế tham chiếu**, đo trên chính bộ đó. Chưa board nào được gia công hay đo điện; không phép kiểm nào tính trở kháng, dòng hay nhiệt.
`B` là đường dẫn tới file `.kicad_pcb`.

## 1. Thứ tự làm

1. Board thật: `python -m refkit.pick B` để biết khối nào theo thiết kế nào và khối nào không có tham chiếu.
2. Đặt theo thứ tự: đầu nối và linh kiện cơ khí → chuỗi nguồn dọc một cạnh → khối giao tiếp sát đầu nối của nó → lõi MCU (viết thứ tự chân ở cả bốn hướng xoay, chọn hướng ít bắt chéo nhất) → kênh lặp lại → vệ tinh.
3. `python -m refkit.gaps B --lanes --png lanes.png`. Khe đỏ là tường. Đường nào phải băng qua một hàng linh kiện mà không có khe xanh thì nới linh kiện ngay, khi chưa có track nào.
4. Đi dây. Trước mỗi track: đường thẳng nối hai pad có cắt bụng linh kiện hay khe đỏ nào không; hành lang rộng bao nhiêu và mấy net cùng đi; track ra khỏi pad theo hướng nào.
5. Chạy các lệnh ở mục 2. Lỗi nào cũng sửa bằng **xếp lại linh kiện** trước, nắn track sau.

## 2. Luật

| # | Luật | Con số | Lệnh kiểm | Mục trong HAND_LAYOUT.md |
|---|---|---|---|---|
| 1 | Qua DRC của KiCad, không net nào hở | khe 0.2 mm, track từ 0.2 mm, via 0.6 / 0.3 mm | `python -m refkit.drc B` | Vòng làm việc |
| 2 | Track chỉ đi ngang, dọc, 45°; không mẩu vụn, không gập nhọn, không vẽ đè | lệch tối đa 0.5°; đoạn từ 0.12 mm | `python -m refkit.geometry B` | Soát hình học |
| 3 | Track vào pad vuông góc với mép pad và đúng trục pad; đầu track ở tâm pad | lệch tâm tối đa 0.06 mm | `refkit.geometry` (`pad_entry`, `off_centre`) | Track vào pad |
| 4 | Via không đè lên pad dán | mép via cách mép pad từ 0.1 mm | `refkit.geometry` (`via_on_pad`) | Soát hình học |
| 5 | Không track hay via khác net đi qua bụng một linh kiện (vùng giữa các pad dán của nó) | 0 chỗ | `refkit.geometry --bellies under.png` (`under_body`) | Bụng linh kiện |
| 6 | Không track nào chui khe giữa pad của hai linh kiện mà mỗi bên còn dưới 0.3 mm | khe từ w + 0.6 mm; nên w + 1.0 mm | `python -m refkit.gaps B` | Khe giữa hai pad của hai linh kiện |
| 7 | Còn chỗ thì giãn ra: ngoài 1.5 mm đầu tiên quanh pad của nó, track cách đồng khác net và cách nhau từ 0.5 mm; mép track cách mép board từ 0.75 mm | 0.5 mm | `python -m refkit.room B --house` | Chỗ trống quanh track |
| 8 | Pad GND không đi dây: mỗi pad một – hai via đứng cạnh, nối qua vùng đổ đồng hai mặt | via cách mép pad tối đa 1.0 mm; tối đa 2 via mỗi pad; hai via của hai pad khác nhau cách từ 1.6 mm | `python -m refkit.ground B --pads --house` | Nối đất |
| 9 | Vùng đổ đồng cách một track rộng w ít nhất w (khe gốc 0.25 mm) | khe = w | `python -m refkit.ground B --pour --house` | Khe đồng đổ quanh track |
| 10 | Dòng nguồn có thứ tự: nguồn cấp → TVS → pad tụ bulk → chia nhánh → pad tụ decoupling → chân tải. Track đi **xuyên qua pad**, không rẽ nhánh vào tụ | 0 đường đi tắt | `python -m refkit.flow --topo Txx --pcb B --house` | Thứ tự dòng nguồn |
| 11 | Track nguồn đủ rộng; chỉ thắt cổ khi vào pad nhỏ | từ 0.4 mm; cổ tối đa 2.0 mm | `python -m refkit.score` (`R_POWER_WIDTH`) | Kỹ thuật đi dây |
| 12 | Tụ decoupling sát chân nó phục vụ và nằm trên đường nguồn vào chân | khe pad–pad nên trong 1.5 mm, quá 3.0 mm là lỗi (tụ LDO 2.0 / 4.0, tụ bulk 3.5 / 6.0); đường đồng tới chân nên trong 3.0 mm, quá 5.0 mm là lỗi | `refkit.score` (`P_SAT_GAP`, `R_DECOUPLE_PATH`) | Thứ tự quyết định khi bố trí |
| 13 | Cặp vi sai đi cặp bằng một đường tâm, khe không đổi, tách đối xứng ở hai đầu | USB: rộng 0.25, khe 0.25 mm; hai đường lệch dài nên trong 1.0 mm, quá 4.0 mm là lỗi | `python -m refkit.diffpair B --kicad` | Cặp vi sai |
| 14 | Via khâu rải đều; via chắn dọc hai bên track nguồn và cặp vi sai ở chỗ đặt được | không chỗ nào đặt được via mà xa chỗ nối đất hơn 3.6 mm; via chắn trong 2.5 mm | `python -m refkit.stitch B --house` | Via khâu và hàng via chắn |
| 15 | Đổi lớp là lối cuối cùng: chỉ khi đã chứng minh mạch không vẽ phẳng được; đặt trên net trở kháng thấp, ưu tiên dùng chân xuyên lỗ thay via | 34 / 50 thiết kế không có via tín hiệu nào | `refkit.score` (`R_VIA`) | Bụng linh kiện, bước 5 |

Luật 1 là cổng cứng của bộ chấm. Luật 2–6 là lỗi chặn của `refkit.geometry` và `refkit.gaps` (mã thoát 1) và bắt buộc với `refdesigns/`; khi chấm bài làm của agent, bộ chấm hiện chỉ trừ điểm đoạn lệch góc trong số đó.
Luật 7–10 và 14 là quy ước riêng của `refdesigns/` (`--house`): bộ chấm ghi lại nhưng không trừ điểm, vì phần lớn board ngoài không giữ được chúng.

## 3. Khi nào được nới

Cột "Trạng thái" nói luật nới đó đã có bằng chứng hay chưa. **Đề xuất** nghĩa là chưa có trong công cụ, chưa có board tham chiếu nào chứng minh, và chờ chủ repo duyệt.

| Chỗ | Luật gốc | Được nới thành | Trạng thái |
|---|---|---|---|
| 1.5 mm đầu tiên quanh pad track vừa rời | 0.5 mm (luật 7) | pad kề bên của **chính linh kiện đó**, cùng track và via của các pad ấy, được đứng gần tới mức DRC. Đồng của linh kiện khác thì không | đang áp dụng, 0 vi phạm ở 50 board |
| Hành lang do footprint quyết định (giữa hai chân header, giữa hai hàng chân IC) hẹp hơn w + 1.0 mm | 0.5 mm mỗi bên | track đứng đúng giữa hành lang, lệch tối đa 0.1 mm | đang áp dụng |
| Hành lang do chính mình xếp linh kiện mà ra | 0.5 mm mỗi bên | không nới: nới linh kiện | đang áp dụng |
| Khe giữa pad của hai linh kiện, track đang rời chính hai linh kiện đó | w + 1.0 mm (luật 6) | w + 0.6 mm | đang áp dụng (T27, một chỗ) |
| Net của chính IC đi giữa hai hàng chân của nó; cầu nối hai pad cùng net của một linh kiện | bụng linh kiện (luật 5) | được phép, ghi nhận ở `under_own` | đang áp dụng |
| Track B.Cu dưới một linh kiện F.Cu; track giữa hai chân xuyên lỗ của một header | bụng linh kiện | không tính | đang áp dụng |
| Chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net) | via khâu 3.6 mm (luật 14) | miễn | đang áp dụng |
| Track nguồn vào pad hẹp hơn nó | rộng từ 0.4 mm (luật 11) | thắt cổ tối đa 2.0 mm chiều dài | đang áp dụng |
| Hàng chân bước 0.65 mm (TSSOP), track 0.25 mm | 0.5 mm giữa hai làn | 0.40 mm giữa hai làn kề nhau ở chân, 0.33 mm tới pad bên cạnh; toả 45° cùng lúc còn 0.21 mm | đang áp dụng tới 5 chân kề nhau cùng đi ra (T35; 12 board có TSSOP-20). Dùng cả hàng chân: chưa có board nào |
| Hàng chân bước 0.5 mm (USB-C, LQFP, QFN), track 0.25 mm | 0.5 mm | 0.25 mm giữa hai làn, 0.23 mm tới pad bên cạnh. Với track 0.2 mm: 0.30 và 0.25 mm | đang áp dụng tới 5 chân kề nhau cùng đi ra (T03; 15 board có USB-C bước 0.5 mm, đều dùng track 0.25 mm) |
| Hàng chân bước 0.5 mm, từ 6 chân kề nhau trở lên (LQFP, QFN dùng cả hàng) | ra khỏi 1.5 mm phải đạt 0.5 mm | **không toả 45° cả bó cùng một chỗ**: hai đoạn chéo song song chỉ còn 0.10 mm (track 0.25) hoặc 0.15 mm (track 0.2), dưới mức DRC 0.2 mm. Dùng track 0.2 mm, cho bó đi thẳng theo bước chân, mỗi làn tách khỏi bó ở chỗ gập riêng của nó; sau chỗ gập đó phải đạt 0.5 mm. Bó 12 làn cần toả ngang 1.1 mm mỗi phía | **đề xuất**. `refkit.room --house` hiện sẽ báo phần bó đi thẳng quá 1.5 mm |
| Chân GND của IC bước dưới 0.75 mm, đồng đổ không len được vào giữa hai chân | pad GND không đi dây (luật 8) | một đoạn track GND ngắn từ chân ra phía ngoài tới via, hoặc vào pad lộ giữa bụng IC | **đề xuất**; pcb-agent-kit (`39fd4b8`) đã nối chân GND của QFN qua pad lộ |
| Pad lộ giữa bụng QFN, từ 2 × 2 mm | via không đè lên pad (luật 4) | via GND đặt trong pad lộ | **đề xuất**; footprint module ESP32-S3 đã có sẵn 12 via như vậy |

Bước chân từ 0.75 mm trở lên (SOT-23, SOIC, module 1.27 mm) không cần nới gì: hai làn kề nhau đã cách từ 0.5 mm.

## 4. Khi một luật báo lỗi

1. Chỗ bắt chéo có thật không? Đổi phía track vào chân có thể làm nó biến mất.
2. Xoay IC cho thứ tự chân khớp thứ tự nơi nhận.
3. Dời linh kiện hẳn về một phía của đường đó, hoặc nới khe giữa hai linh kiện theo bảng: một track 0.25 mm cần khe 1.25 mm, hai track 2.00 mm, ba track 2.75 mm.
4. Đi vòng theo mép board.
5. Chứng minh mạch không phẳng rồi mới đổi lớp.

Bảng tra từng thông báo lỗi và cách sửa trong `plan.json`: mục "Khi DRC hoặc bộ chấm báo lỗi" của HAND_LAYOUT.md.

## 5. Luật này không nói gì về

- **Khối không có trong 50 thiết kế**: ổn áp xung, Ethernet, thạch anh rời, IC lái động cơ, CAN, mạch sạc, MCU nhiều chân. Đọc mục layout trong datasheet của chính IC đó, áp các luật không phụ thuộc loại mạch (2–10), và ghi vào `unverified`.
- **Board bốn lớp trở lên, board lớn hơn 24 linh kiện.** Cả bộ là board hai lớp nhỏ.
- **Hàn và lắp ráp.** Vùng đổ đồng nối đặc vào mọi pad GND; chưa ai đánh giá rủi ro linh kiện nhỏ dựng đứng khi hàn lò hay khó sửa tay. Đổi sang nan nhiệt là việc chủ repo quyết ([EVALUATION.md](EVALUATION.md) mục 7).
- **Điện.** Trở kháng cặp vi sai, dòng qua track và via, nhiệt của ổn áp, anten: 60 mục còn nằm trong `unverified` của các `plan.json`.
