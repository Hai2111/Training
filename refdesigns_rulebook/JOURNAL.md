# Nhật ký: bộ tham chiếu theo sổ luật 15/12/2026

Sổ luật: `So_luat_layout_viet_lai_2026-12-15` (H01–H29) trong thư mục của chủ repo. Câu trả lời 15/12 của chủ repo cho 5 câu hỏi:
**1B** pour trục chính rộng hơn nhánh, đều trong một đoạn, chỉ đổi ở chỗ rẽ nhánh và chỗ vào pad; **2A** khe quanh pour nguồn = w;
**3A** via GND rải đều toàn board + 1–2 via cạnh mỗi pad GND + via dọc line nguồn, hàng chắn giữ nhưng giãn ra; **4B** thu nhỏ tới
khi mọi track giữa hai linh kiện vừa đủ khe gia công và khoảng cách nhiễu thì dừng; **5** không có giới hạn số cố định, thích ứng
theo từng board. Sau đó: *"trừ gnd zone không phải giữ clearance với trace nguồn thì các trace còn lại đều phải giữ nhé"*.

## 1. Thử tay trên T02 (15/12)

- T02 v1 (`T02_theo_so_luat/board.kicad_pcb`): hai nhánh VBUS hình chữ U.
- Chủ repo chỉ hướng: hai nhánh VBUS gặp nhau tại pad tụ C1.1 (nút chung), nhánh phải đi chéo 45°; "GND bám sát pad".
- T02 v2 (`T02_theo_so_luat_v2/board.kicad_pcb`): theo hướng trên, zone GND miễn khe w bằng luật
  `!(B.Type == 'Zone' && B.NetName == 'GND')` trong `board.kicad_dru`; DRC 0/0. Chủ repo duyệt: "ok đó sửa lại các bài khác đi".

## 2. Công cụ `refkit/rulebook.py`

Mỗi luật là nguyên tắc + tham số của board, không chỉnh riêng cho một bài:

- H14: một bề rộng trace mồi mỗi board (bề rộng nhỏ nhất của plan, trần 0,25 mm; T43/T44/T50 là 0,2 mm); token `w=` của plan về bề rộng mồi.
- H15/H16: pour nguồn dựng từ hình học route đã giãn (hợp chữ nhật + bát giác, priority riêng, đặc); w theo IPC-2221 (35 µm, +10 °C)
  làm tròn lên 0,05 mm, chỉ khi lớn hơn bề rộng mồi. Dòng của từng route ghi trong `rulebook_params.json` (`currents`, `route_amps`,
  `entry` = đoạn vào pad giữ bề rộng pad), kèm lý do.
- H17: luật KiCad riêng cho từng zone pour (khe = w), miễn zone GND và pad của linh kiện nằm trên chính route đó.
- H22: via GND của plan cách mép pad < 0,30 mm được dời (32 hướng, tới 3,0 mm, có kiểm khe); via tín hiệu trượt ra kèm track kéo dài
  theo hướng của nó.
- Chạc 90° (hai nhánh thẳng hàng + một nhánh vuông góc) nối lại ở 45°; chạc chữ Y giữ nguyên.
- H21: lưới via GND 2,4 mm + hàng via bọc pour ở w + r, ngoài courtyard, trong zone GND cả hai lớp.
- Kiểm: bề rộng, pour bị thắt (fill so với hình vẽ trừ đồng cùng net; < 97 % là lỗi), chạc, khe via–pad, KiCad DRC (kicad-cli).

## 3. Các lượt chạy

- Lượt đầu (commit `e020024`): 30/50 đạt; 20 bài còn lỗi liệt kê trong README.
- Sửa công cụ: via tín hiệu trượt kèm track, nối lại chạc, mở rộng vùng tìm chỗ dời via GND → thêm T21, T22, T23, T27, T40, T42, T44, T49, T50 đạt.
- Sửa plan (mỗi chỗ có `why`): T01, T02 (bố cục T02 v2), T03 (nút C1.1, nhánh trái qua B.Cu dọc cạnh W và cạnh S, R1/R2 hạ xuống,
  board 13,6 × 16,5 mm), T15 (R2 dời), T22 (via GND chân 2 của IC ESD), T25, T31 (tách route ở chỗ rẽ nhánh), T32, T36, T37 (R1 dời,
  trục nguồn y 12,85, board rộng 24,6 mm).
- T25 là bài cuối: via GND của IC ESD bị ghim giữa hai hàng chân, cách pad +5V 0,175 mm (lỗi DRC và ngoại lệ H22). Sửa: D+/D- từ
  chân 1 và chân 3 đi thẳng thêm 0,8 mm rồi mới chụm cặp; via GND đứng dưới chân 2, cách mọi pad >= 0,30 mm, cách mỗi track dữ liệu
  0,52 mm. Bỏ `pinned_vias` của T25. Không còn ngoại lệ nào.
- Lượt chạy cuối (commit `a2eb270`): **50/50 đạt**.

## 4. Số liệu lượt chạy cuối

| | |
|---|---|
| KiCad DRC | 0 lỗi, 0 chưa nối trên cả 50 bài (còn cảnh báo: 48 silk sát mép board, 12 silk chồng, 7 lỗ trùng tâm, 3 lỗ sát lỗ — từ footprint, không phải lỗi) |
| Trace mồi | 0,25 mm ở 47 bài, 0,2 mm ở 3 bài |
| Pour nguồn | 62 zone ở 19 bài (T01–T09, T12, T13, T15, T29–T33, T36, T37); w 0,35 / 0,55 / 0,6 / 0,8 / 1,4 mm |
| Via GND thêm | 1472 via lưới + 84 via bọc pour |
| Công cụ tự sửa | 53 chạc 90° nối lại ở 45°; 212 via GND dời cho đủ 0,30 mm |
| Chạc 90°, pour thắt, via–pad < 0,30 mm | 0 |

## 5. Giả định và việc còn chờ

- Dòng điện từng bài là giả định của Vector (`refkit/rulebook_params.json`); chủ repo sửa theo tải thật rồi chạy lại.
- Chỉ zone GND được miễn khe w; pad GND vẫn giữ w.
- Chờ chủ repo: giới hạn trên của w (H17) và via GND giữ w hay khe gốc; 0,30 mm (H22) cố định hay theo board; pad GND đặc hay thermal (H24).
- `refkit/score.py` cũ vẫn chấm theo track nguồn rộng, nên bộ này nằm riêng ở `refdesigns_rulebook/`.
- Khi chạy `--all`, tiến trình python của KiCad đôi khi bật hộp "wxWidgets Debug Alert" lúc thoát; kết quả không đổi.
