# Các bài toán gặp phải và cách giải

Tài liệu này ghi lại những chỗ vướng khi viết tay 50 thiết kế tham chiếu và cách từng chỗ được gỡ. Danh sách thiết kế ở [CATALOG.md](CATALOG.md);
mã nguồn viết tay ở [`_src/`](_src); mỗi thiết kế có `NOTES.md` ghi lý do từng linh kiện và từng tuyến.

Số liệu tổng (đọc từ `score.json` của 50 thiết kế):

- 50/50 qua DRC native của KiCad 10.0.4: 0 lỗi, 0 chưa nối.
- 37/50 không có via nào trên net tín hiệu hay nguồn. 13 thiết kế còn lại dùng tổng cộng 23 via, mỗi via có lý do ghi ở mục `accepted`.
- 29/50 có giao cắt ratsnest trong bố trí (nhiều nhất 22 ở T37). Tất cả được giải bằng các kỹ thuật ở mục B, không phải bằng cách thả lỏng luật.
- 28/50 board lớn hơn diện tích gợi ý của dataset (xem A2).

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
| A10 | Tụ treo trên nhánh cụt: đường nguồn đi thẳng rồi rẽ một nhánh vào tụ, hoặc vào chân IC trước rồi mới ra tụ. Bộ chấm chỉ đo chiều dài tụ–chân nên không thấy (chủ repo phát hiện ở T06) | Sửa khối USB (tụ bulk nằm ngay trên đường VBUS đi xuống), khối RS-485 và T28 (nguồn ra khỏi gầm chip, gặp pad tụ rồi mới vào chân VCC). Bộ chấm ghi thêm `cap_stub_mm` cho từng tụ: 0 nghĩa là dòng đi xuyên qua pad tụ. Chưa trừ điểm vì chưa có ngưỡng đo từ tham chiếu ngoài | T01, T02, T06, T13–T15, T28, T38–T40, T50; `refkit/score.py` |
| A9 | Báo cáo DRC cũ bị dùng cho board mới | `drc.meta.json` lưu SHA256 của board; lệch thì cổng `G_DRC_STALE` | `refkit/drc.py` |

## B. Bài toán đi dây

Nguyên tắc chung: trước khi đặt via, tìm một đường cùng lớp đi **dưới thân linh kiện**. Khe giữa hai pad của 0603 rộng 0.65–0.85 mm, dưới thân
SOIC rộng 3 mm, dưới thân TSSOP-20 rộng 4.2 mm: đều đủ cho một hoặc vài track.

| # | Bài toán | Cách giải | Ở đâu |
|---|---|---|---|
| B1 | USB-C 16 chân có hai pad D+ và hai pad D- xen kẽ nhau | Hai chữ U lồng nhau: một net nối phía bắc hàng pad (dưới thân connector), net kia nối phía nam. Không via | T03, T22, T24–T28, T37 |
| B2 | Hai pad VBUS nằm hai đầu hàng pad | Track 0.35–0.4 mm chui dưới thân hai điện trở CC, hoặc dưới thân connector giữa hai chốt định vị | T01, T02, T06, T13, T15, T50 / T24–T28 |
| B3 | Chân VBUS của USBLC6 kẹt giữa D+ và D- | Không có đường cùng lớp: hai via, đoạn B.Cu 2.5 mm. Chấp nhận | T03, T22, T25 |
| B4 | Cặp USB phải vào hai chân giữa hàng của CH340C | Cặp đi thẳng xuống, chui dưới thân SOIC-16 và rẽ vào đầu trong của pad | T24–T28, T37 |
| B5 | CH340C chạy 3.3 V: V3 và VCC ở hai cột chân đối diện | Chip xoay 180°: nối dưới thân SOIC (T28). Chip không xoay: cặp USB chắn đường, phải nhảy 6.4 mm qua B.Cu (T27) | T28, T27 |
| B6 | STM8: chân PWM hay UART nằm ở cột chân quay lưng lại nơi cần đến | Vào đầu trong của pad, chạy theo làn dưới thân TSSOP rồi ra ở đầu chip | T26, T30–T33, T37 |
| B7 | NRST phải sang header SWIM ở phía bên kia chip | Chui dưới thân chip (T18). Khi các hướng đã kín: một via dưới thân chip, đoạn B.Cu kết thúc ngay ở chân xuyên lỗ của header | T18 / T26, T30–T33, T37 |
| B8 | Một tín hiệu phải băng ngang cả hàng kênh MOSFET | Chạy ngang dưới thân bốn điện trở 0603 xếp thẳng hàng | T31, T32, T37 |
| B9 | Hai net phải đổi chỗ cho nhau, hoặc một net phải cắt qua net khác | Cho một net chui giữa hai pad của linh kiện thuộc net kia: R 1k của UART (T26), R base (T27), R cầu chia với trunk +3V3 (T49), tụ decoupling với CLK và pull-up với D0/CS (T43), diode SMA (T33) | T26, T27, T33, T43, T49 |
| B10 | Bus SPI của ESP32 ngược thứ tự so với pad của khe thẻ microSD | Cả bó đi vòng qua đầu hàng pad rồi vào pad từ phía bên kia, dưới thân khe thẻ. Track ngoài cùng của bó tới pad xa nhất nên không cặp nào bắt chéo | T44, T50 |
| B11 | Thứ tự chân header không khớp thứ tự pad của linh kiện | Hai làn chạy phía ngoài hàng chân header, chui xuống giữa hai chân (khe 0.84 mm) đúng chỗ cần | T43 |
| B12 | Bắt chéo không tránh được: TXD/RXD của CH340C và RXD0/TXD0 của ESP32 ngược chiều nhau ở mọi cách xoay phẳng | Chứng minh trước là bắt buộc (xoay không đổi chiều quay), rồi chọn chỗ bắt chéo rẻ nhất theo thứ tự: linh kiện vắt ngang (B9), chân xuyên lỗ làm chỗ đổi lớp, cuối cùng mới là cặp via | T26 (0 via), T37 (1 via mỗi net), T27 (2 via) |
| B13 | Chân xuyên lỗ là chỗ đổi lớp miễn phí | Đoạn B.Cu bắt đầu hoặc kết thúc ở chân header/JST thì không cần via ở đầu đó | T23, T26, T37, T42, T44 |
| B14 | Vùng F.Cu bị track vây kín: pad GND trong đó không nối được với zone, nguồn không vào được | Via GND riêng trong vùng kín; nguồn chui dưới track vây bằng vài mm B.Cu | T43, T44, T50 |
| B15 | Module ESP32: vùng cấm đồng quanh anten, connector phải ở cạnh cho trước | Anten nhô khỏi mép board. Chọn góc xoay theo cạnh của connector: 0° khi cạnh N trống, -90° khi cạnh N có USB | 0°: T21, T23, T40, T42, T44. -90°: T22, T27, T49, T50 |
| B16 | Chân 3V3, EN, IO4 của ESP32 nằm sát nhau, ba linh kiện cùng muốn đứng cạnh | Hai cột: tụ 100n và tụ EN sát chân, tụ 10u và R kéo ở cột ngoài. Net EN đi vào giữa hai cột | T21–T23, T27, T40, T42, T44, T49, T50 |
| B17 | RS-485: thứ tự DI/DE/RE/RO trên chip không khớp thứ tự chân MCU | DE đi dưới chân RO rồi chui dưới thân SOIC-8 vào đầu trong của pad. A/B đi đối xứng, TVS đứng trước mọi linh kiện khác | T38–T40, T50 |
| B18 | Dòng tải không nên đi qua vùng MCU | Trunk nguồn tải riêng dọc mép board, 0.5–0.8 mm, tới thẳng connector tải | T30–T33, T37 |
| B19 | Khối lặp lại nhiều lần | Viết tay một lần thành hàm (`_src/common.py`), kiểm DRC ở một thiết kế, rồi tịnh tiến hoặc xoay bằng `frame()` | 14 khối trong `common.py` |

## C. Chưa giải được hoặc phải chấp nhận

- **Via còn lại.** 23 via trên net tín hiệu và nguồn ở 13 thiết kế (T03, T22, T23, T25, T26, T27, T30–T33, T37, T44, T50). T27 nhiều nhất (4).
- **Tụ còn treo trên nhánh cụt** (`cap_stub_mm` > 0.3 mm), chưa sửa:
  tụ ra của AMS1117 đứng trước chân VOUT 2.4 mm còn tải lấy từ tab (T09, T12, T13, T15, T22, T50);
  tụ bulk ở pad VBUS trái trong khi tải lấy từ pad VBUS phải, 2.8 mm (T24, T27, T28, T37);
  tụ bulk ở cuối nhánh sau TVS, 1.7 mm (T03, T25); tụ V3 của T27 (0.95 mm); tụ RC của EN ở T11 (0.56 mm).
- **Tụ 10u xa chân nguồn.** Ở các bài ESP32 và microSD, tụ 10u cách chân 2.2–2.3 mm (ngưỡng 1.5): chỗ sát chân dành cho tụ 100n. Bị trừ điểm, đã khai ở `accepted`.
- **Đường dài.** T27: UART0 và IO0 dài 35–50 mm vì vòng quanh module tới hàng chân phía nam.
- **Chưa kiểm** (khai ở `unverified` của từng thiết kế): đồng dưới thân connector USB-C và khe thẻ microSD so với bản vẽ nhà sản xuất; hiệu suất anten;
  nhiệt của AMS1117; dòng tải thực; khoảng cách cách ly ở T47. Không có schematic nên chưa chạy ERC; không datasheet nào được đọc trong quá trình làm.
- **Điểm số.** Điểm 89.5–100 chỉ nói thiết kế qua mọi phép kiểm hiện có, không nói nó tối ưu.
