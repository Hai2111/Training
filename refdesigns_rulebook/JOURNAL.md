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

## 6. refkit.ops — tool cho các việc lặp lại (16/12)

Chủ repo: *"tiếp tục hoàn thiện pcb tool đi, nguyên tắc là tối ưu cho các agent khả năng tự động trong các trường hợp lặp lại như đổ via, route nguồn, route cặp vi sai, plane zone, matching"*.

- `refkit/ops.py` (+ `refkit/opsgeom.py` hình học thuần): chạy trên board KiCad bất kỳ theo một spec JSON; các bước planes, power, pairs, match, stitch, check. Lấy lại logic của `rulebook.py` (pour theo dòng, luật khe = w, lưới via, kiểm thắt) và `route_lang.py` (đường tâm cặp vi sai, dogleg) nhưng không cần plan.json.
- Thêm so với `rulebook.py`: dòng riêng cho nhánh theo hộp vùng (1B), lối vào pad mặc định, danh sách vật cản khi pour bị thắt, cặp vi sai không ghi khi xung đột, meander chia nhiều đoạn và hoàn lại khi nhóm không đạt, vùng plane nguồn có báo đảo đồng, via cạnh pad GND.
- Thử trên board Training (`refkit/ops_selftest.py`, 5 kịch bản, 0 lỗi): T01 bỏ zone/via rồi dựng lại cho DRC 0/0, pour không thắt, w 1,4 / 0,55 / 0,55 mm như bản dựng bằng `rulebook.py`; T24 route lại cặp USB từ một đường tâm 3 điểm rồi bù lệch về 0,0 mm, DRC 0/0; T24 đường tâm cắt chân CH340C thì không ghi và báo đúng chân; T50 đổ 131 via (20 cạnh pad, 109 lưới, 2 bọc RS-485) trong khoảng 5 giây, DRC 0/0; T50 nhóm SD_CLK/CMD/D0 thiếu 4,8 mm không đủ chỗ thì hoàn lại.
- Pha hình học thuần chạy trong CI (python -m refkit.ops_selftest --pure).

## 16/12/2026 — hiệu chỉnh bộ 50 bài, 9 bài mới, sửa công cụ

Yêu cầu của chủ repo: bỏ bài lặp không đáng kể, thêm bài có package khác, LDO SOT-23-5 hay dùng (S-1335), bộ nguồn xung có vòng nóng tối ưu, trace nguồn có luật riêng.

- Rút 9 bài (T10, T12, T19, T20, T30, T31, T39, T42, T44) theo một tiêu chí chung (xem `_retired/README.md`); thư mục kết quả chuyển vào `_retired/`.
- Thêm 9 bài T51–T59, plan viết tay trong `refdesigns_rulebook/<bài>/plan.json`, mỗi bài một `NOTES.md` (datasheet đối chiếu, số đo, giả định):
  T51 LDO S-1335 SOT-23-5; T52 sạc MCP73831 SOT-23-5 + USB-C; T53 buck TPS563200 (bố trí theo EVM SLVUAA3A); T54 boost MT3608; T55 buck LMR14010A + Schottky;
  T56 buck TLV62569 SOT-23-5 (theo Figure 20 TI); T57 cây nguồn AP63205 + S-1335; T58 LIS2DH12 LGA-12 + SHT40 DFN-4; T59 bảo vệ pin S-82N1B SNT-6A + SSM6N58NU UDFN6.
- Công cụ:
  - `refkit/smps.py` (mới): đo vòng nóng (khép trên một lớp, diện tích), nút SW (via, đồng ngoài pad), net yên (khe tới SW, chồng lớp kia, dưới cuộn cảm), FB Kelvin, tụ boot.
  - `refkit/rulebook.py`: tham số `smps` và `cell_nets` (H31: các net của chính ô công suất miễn khe w với nhau); luật khe pad cho footprint bước nhỏ; bước bẻ chạc 45° và trượt via tín hiệu
    không còn sinh mẩu track < 0,15 mm hay chỗ gập sát pad (trước đó 16 bài cũ có lỗi hình học chặn do chính hai bước này); bước đặt thêm via GND cho pad chưa có via trong 1 mm khi còn chỗ hợp lệ.
  - `refkit/plan.py`: `keepouts` (rule area: vùng cấm đổ đồng dưới cảm biến, ST TN0018 / Sensirion SHT4x); `footprint_gap_rules` (luật `pad_gap_<ref>` theo land pattern,
    sàn = khả năng pad-pad của xưởng, mặc định 0,15 mm JLCPCB); `fp-lib-table` cạnh board cho thư viện `Refkit` (footprint riêng: ABLIC SNT-6A, Toshiba UDFN6 — chân drain và pad lộ cùng số là jumper).
- Sửa plan bài cũ để hết lỗi hình học: T01, T02 (CC2 vào R2 đúng trục, R2 hạ 0,15 mm, bỏ mẩu VBUS treo), T03 (CC1/CC2 vào điện trở từ cạnh bên, VBUS vào tụ thẳng), T32 (đoạn chéo +5V dừng cách J3 0,175 mm),
  T37 (trunk +5V lên y 12,5 trong route của tụ bulk, chạc tới tụ 100 nF bẻ 45° được, J4 vào thẳng).
- Kết quả: 50/50 DRC 0 lỗi 0 chưa nối, không chạc 90°, không pour thắt, `refkit.geometry` 0 lỗi chặn, 5/5 SMPS đạt. Quy ước GND: 364/382 pad có via trong 1 mm; 18 pad còn lại không có chỗ via
  cách mọi pad >= 0,30 mm (H22) trong 1 mm:
  - T11 U1.2: 1.524 mm
  - T14 U1.2: 1.718 mm
  - T15 U2.2: 1.293 mm
  - T21 C2.2: 2.425 mm
  - T22 C5.2: 2.425 mm
  - T23 C2.2: 2.425 mm
  - T27 C7.2: 2.425 mm
  - T28 U1.2: 1.718 mm
  - T40 C2.2: 2.381 mm
  - T49 C2.2: 2.425 mm
  - T50 C8.2: 1.53 mm
  - T50 C5.2: 2.425 mm
  - T51 U1.2: 2.025 mm
  - T52 U1.2: 1.275 mm
  - T54 U1.2: 2.598 mm
  - T56 R2.2: 4.221 mm
  - T57 U2.2: 3.027 mm
  - T57 U1.4: 1.6 mm
- Sổ luật bản 16/12 (H01–H39, mục 4b và 8c): [SO_LUAT_LAYOUT_2026-12-16.md](SO_LUAT_LAYOUT_2026-12-16.md).
- pcbops_kit 0.3.0: corpus thay bằng 50 bài 16/12 (T59 khai vùng BAT− trong `planes.regions`, 5 bộ nguồn xung khai `smps`); bước `smps` và luật `PAD_GAP_<ref>`; tự kiểm 157/157 phép, phản ví dụ 32/32 (thêm C30–C32).
- CI: `refkit.pick --selftest` lấy board của bài chỉ có bản sổ luật (T51–T59) trong `refdesigns_rulebook/`; `python -m refkit.reference` ghi bài đã rút và bài chỉ theo sổ luật vào `refdesigns/README.md` thay vì báo "chưa có".
