# Sổ luật layout PCB — bản viết lại

Quyết định của Hải và nguồn đối chiếu. Bản 16/12/2026: bản 15/12 (trả lời 1B, 2A, 3A, 4B, 5 — không có giới hạn cố định) cộng mục 4b (H30–H39: nguồn xung, LDO, bảo vệ pin, cảm biến bước nhỏ) và mục 8c (hiệu chỉnh bộ 50 bài).

## 0. Cách dùng

- Mọi luật trong sổ áp dụng cho mọi layout. Hải, 15/12: "các luật trên đều có thể áp dụng cho mọi layout". Luật không chứa số của riêng một board; số nằm trong Bảng tham số board (mục 6).
- Không có ngưỡng cố định cho "gần", "hẹp", "sát", "thoáng", "đủ xa". Hải, 15/12: "vốn chả có giới hạn cố đinh nào chỉ là sự thích ứng trên từng board thôi, ít nhất đảm bảo clearance trong khả năng gia công và cách xa khỏi những nguồn nhiễu về mặt điện học". Vì vậy mọi khoảng cách có hai mốc: sàn cứng là khả năng gia công của xưởng đã chọn; trên sàn đó, khoảng cách tới nguồn nhiễu được chọn và ghi lý do theo từng board (H11).
- Mức: CỨNG = vi phạm là lỗi; ĐIỀU KIỆN = bắt buộc khi board có khối hoặc net liên quan; KINH NGHIỆM = nên theo, không theo thì ghi lý do. Tương ứng HARD / CONDITIONAL / HEURISTIC của LayoutRule. Mức hiện do Vector gán, Hải sửa nếu khác.
- Mã H01–H39 (H30–H39 thêm 16/12) thay C01–C15, R01–R04 và "7 điều" của bản cũ, để không trùng mã A/P/R/G của LayoutRule và C1–C8 của đề xuất Training. Bảng đổi mã ở mục 9.
- Khi hai luật chạm nhau: thử cả hai phương án rồi so (LayoutRule Q27). Thạch anh, anten, IC nguồn xung: theo hướng dẫn layout của đúng linh kiện trước (H13, H27).
- Mục ghi "Chờ Hải quyết" để trống, không tự điền. Số ước tính của Vector ghi rõ "ước tính, chưa kiểm".
- Ngày của các câu trích từ chat Vector là đợt review 02–04/12; ngày chính xác từng câu cần đối chiếu nhật ký chat.

## 1. Đặt linh kiện

### H01 · Cụm chức năng · CỨNG
**Luật:** Xếp theo cụm chức năng. Vệ tinh (tụ, điện trở kéo, thạch anh…) quanh IC theo quy luật. Cân bằng cả cụm thay vì cứu một linh kiện.
**Kiểm:** Ảnh toàn vùng IC thấy đủ vệ tinh; mỗi vệ tinh nằm trong cụm của IC mà nó phục vụ.
**Nguồn:** C01 bản cũ [Review Hải].

### H02 · Từ xa đến gần, dừng đúng lúc · CỨNG
**Luật:** Đặt rộng, thử dây từ xa vào gần, rồi thu khoảng cách. Chỉ giữ neo cơ khí thật. Bị kẹt thì dời/xoay cả nhóm hoặc đổi lớp, không nắn riêng một đoạn dây.
**Điểm dừng (4B):** thu gọn đến khi mọi trace đi giữa hai linh kiện vẫn đạt (a) clearance của xưởng và (b) khoảng cách tới nguồn nhiễu của board (H11), rồi dừng; board càng nhỏ càng tốt trong giới hạn vỏ. Không giãn chỉ để trông "thoáng"; không xếp sát khi còn chỗ mà làm trace vi phạm (a) hoặc (b).
**Tham số board:** kích thước tối đa hoặc cố định theo vỏ.
**Kiểm:** danh sách trace đi giữa pad của hai linh kiện khác nhau, mỗi trace có khe đo được hai bên; không trace nào dưới (a) hoặc (b).
**Nguồn:** C02, C14 ("càng gọn càng tốt sau khi đường đi đạt"); Hải: "còn nhiều không gian nhưng lại xếp sát vào nhau ?"; trả lời 4B ngày 15/12.

### H03 · Cơ khí trước · CỨNG
**Luật:** Cổng, connector, lỗ vít đặt theo vỏ. Mặt tiếp xúc connector ra sát biên, không linh kiện chắn. Chừa chỗ hàn, sửa, đo. Board có MCU: có test point nguồn và cổng debug/UART. Không sửa footprint pad để chữa route.
**Nguồn:** điều 2 bản cũ; C13; C14 (RJ45 ra mép, không đụng footprint pad).

### H04 · Vòng dòng ngắn · ĐIỀU KIỆN (có tụ nguồn, có buck/boost)
**Luật:** Đặt tụ để vòng chân nguồn → tụ → GND ngắn. Buck/boost: thu nhỏ hot loop và vùng đồng SW; mở đồng vào pad SW–cuộn đủ cho dòng ripple, không nới vùng SW không có mục đích; review riêng keepout của cuộn.
**Nguồn:** điều 3; C11.

## 2. Đi dây tín hiệu

### H05 · Quét theo thân thật · CỨNG
**Luật:** Lấy hình thân linh kiện theo lớp CAD/Fab cùng vị trí, góc xoay; quét từng linh kiện, từng lớp. Trace khác net đi giữa hai pad hoặc xuyên vùng thân (dưới bụng) được đánh dấu và sửa cùng mức ưu tiên. Một khe là "hẹp/sát" khi trace qua đó không đạt clearance xưởng hoặc khoảng cách nhiễu của board (không có số cố định).
**Kiểm:** liệt kê mọi trace đi giữa pad của hai linh kiện khác nhau kèm khe hai bên; xem ảnh thật, không chỉ chiều dài. Công cụ có sẵn: `refkit/gaps.py` trên nhánh `vector/refkit-2026-12-01` của Training (chưa merge).
**Nguồn:** C03; Hải: "dù sửa bao lần những vẫn không biết phân tách các linh kiện ra mà đi đi vào giữa bụng ?".

### H06 · Vào và ra pad · CỨNG
**Luật:** Vào pad thẳng theo trục pad, không xiên. Đi xuyên một pad cùng net: vào một cạnh, ra cạnh khác, không rẽ nhánh ở lối vào. Áp dụng mọi net.
**Nguồn:** C04; Hải: "trace đi vào pad quá tệ".

### H07 · Cặp vi sai · ĐIỀU KIỆN (board có cặp vi sai)
**Luật:** Route bằng Differential Pair Router của KiCad; không route hai dây đơn rồi gọi là cặp. Hai dây song song suốt đường, khe đều. Width và gap tính theo stackup của board để đạt trở kháng mục tiêu. Reference GND liền dưới cặp. Net khác nhường hành lang. Không xếp cặp sát nhau hoặc sát vật khác khi còn chỗ. Skew/độ dài tối ưu sau cùng nhưng vẫn phải kiểm.
**Đề xuất, chưa duyệt:** khi pad có bước nhỏ hơn bề rộng cặp, thu hẹp (neck-down) đoạn ngắn nhất có thể ngay trước pad.
**Tham số board:** trở kháng mục tiêu, width, gap, cách tính (solver/công cụ xưởng).
**Nguồn:** C05, C12, C14, điều 9; Hải: "cặp vi sai mà đi như vậy ?? khôn chạy song song ?", "differential routing kicad có tool mà ?", "CẶP VI SAI ĐI NHƯ NÀY THÌ LỖI HẲN, còn nhiều không gian nhưng lại xếp sát vào nhau ?".

### H08 · Hành lang ưu tiên và bó bus · CỨNG
**Luật:** Chừa lối trước cho clock, USB/Ethernet, RF, đường đo. Hành lang matching có quyền ưu tiên; net cắt qua phải đi vòng. Bus (SPI, SDIO…) gom thành bó; nguồn không chen giữa các line trong bó; clock cách nguồn nhiễu (H11) hoặc có via bảo vệ.
**Nguồn:** C05, C10, điều 4.

### H09 · Giữ một lớp khi có thể · KINH NGHIỆM
**Luật:** Giữ đường trên một lớp, cả nguồn lẫn tín hiệu, nhất là analog. Tránh đổi lớp qua lại; bị kẹt thì đổi vị trí/góc xoay linh kiện trước.
**Nguồn:** điều 7; C11 (VBUS một lớp).

### H10 · Đổi lớp tín hiệu nhanh · ĐIỀU KIỆN
**Luật:** Đặt via GND hồi sát via tín hiệu, nối được hai mặt GND tham chiếu. Không có đường hồi phù hợp thì đổi cách đi, không thêm via cho có.
**Nguồn:** điều 9 (hướng dẫn TI).

### H11 · Tách khỏi nguồn nhiễu · CỨNG
**Luật:** Mỗi board liệt kê nguồn nhiễu (nút SW, cuộn, hot loop, clock, thạch anh, anten, đường nguồn xung) và net nhạy (analog, đo, clock, RF, cặp vi sai). Khoảng cách giữa chúng chọn theo board và ghi lý do; luôn ≥ clearance xưởng. Không chạy tín hiệu sát hoặc song song lâu với nguồn xung; không xâm phạm vùng cấm anten.
**Kiểm:** bảng cặp (net nhạy ↔ nguồn nhiễu) với khoảng cách đo được và lý do chọn.
**Nguồn:** trả lời câu 5 ngày 15/12; điều 4, điều 10 (hướng dẫn Espressif).

### H12 · Vùng analog và đo · ĐIỀU KIỆN
**Luật:** Dây không thuộc vùng không cắt qua, kể cả ở lớp khác. Bỏ đồng GND cùng lớp chen sát trace đo; xem đường hồi ở lớp tham chiếu; bọc via phù hợp.
**Tham số board:** khe quanh trace đo (ví dụ AFE: 0,50 mm từng được yêu cầu thử).
**Nguồn:** C09.

### H13 · Thạch anh và anten · ĐIỀU KIỆN
**Luật:** Bố trí theo hướng dẫn layout của đúng IC, thạch anh, anten. Khi hướng dẫn không nói gì: không đổ GND dưới thạch anh. Khi hướng dẫn nói khác: theo hướng dẫn và ghi trích dẫn vào bảng tham số.
**Nguồn:** C11; điều 4.

## 3. Nguồn

### H14 · Trace mồi một bề rộng · CỨNG
**Luật:** Một width trace mồi chung cho cả board; net bắt buộc có width riêng thì ghi lý do. Đoạn 0°/45°, gấp 135°, không arc, không chạc 90°.
**Nguồn:** R01 bản cũ (POWER_ROUTING trên LayoutRule main, OVR-20261129).

### H15 · Dòng lớn phải pour · CỨNG
**Luật:** Đường tải dòng lớn, nhất là hot loop của SMPS, tăng tiết diện bằng pour cùng net bám trace mồi đến tận pad. Không đổ tràn, không bỏ trống vùng tiếp xúc pad, không short qua ferrite; solid tại pad. Zone nguồn ưu tiên hơn GND, outline 0°/45°.
**Nguồn:** đoạn của Hải trong bản cũ: "khi tải dòng lớn bắt buộc phải pour, đặc biệt là trong hotloop của smps topology"; C06; R01.

### H16 · Bề rộng pour theo cây dòng (1B) · CỨNG
**Luật:** Trục chính rộng hơn nhánh, vì dòng trục bằng tổng dòng các nhánh ("hình dung như khi đi từ nhà máy nước tới các nhà dân"). Trong một đoạn, bề rộng giữ đều; chỉ đổi tại điểm chia nhánh và lối vào pad. Bề rộng mỗi đoạn tính từ dòng của đoạn đó, sụt áp và độ tăng nhiệt cho phép. "Không thắt cổ chai" nghĩa là không đoạn nào hẹp hơn bề rộng tính cho dòng của nó.
**Tham số board:** dòng từng nhánh, sụt áp và độ tăng nhiệt cho phép, độ dày đồng.
**Kiểm:** với mỗi net nguồn, vẽ cây từ nguồn tới tải; đoạn cha rộng ≥ đoạn con; bề rộng không đổi giữa hai điểm chia nhánh.
**Thay:** R02 bản cũ (cabde30: "đồng nhất suốt đường đi"), nay chỉ đúng trong một đoạn.
**Nguồn:** trả lời 1B ngày 15/12; đoạn "nhà máy nước" của Hải; C06 (04/12 cho phép điều chỉnh nhánh nhỏ).

### H17 · Clearance quanh pour nguồn bằng w (2A) · CỨNG
**Luật:** Pour nguồn rộng w thì mọi trace, via và pad khác net cách nó ít nhất w của đoạn đó (ví dụ pour 2 mm thì hở 2 mm). Riêng pour GND không phải giữ khe w: nó ôm sát pour nguồn và pad với clearance gốc của board. Pad của chính linh kiện mà pour nối vào giữ khe do footprint quyết định. Chỉ áp cho pour nguồn, không phải clearance mặc định của cả board.
**Kiểm:** luật riêng của KiCad (custom rule) cho từng pour nguồn, loại trừ zone GND; sau khi đổ đồng đo khe GND–pour (bằng clearance gốc) và khe trace/via–pour (≥ w).
**Chờ Hải quyết:** có giới hạn trên khi w lớn không? Via GND có được coi như pour GND (chỉ giữ clearance gốc) không?
**Nguồn:** Hải: "nếu pour zone cho trace nguồn với độ rộng w thì clearance phải bằng với w"; đoạn của Hải: "việc giữ clearance = width để đảm bảo luật cơ bản nhất về clearance"; trả lời 2A ngày 15/12; Hải 15/12: "trừ gnd zone không phải giữ clearance với trace nguồn thì các trace còn lại đều phải giữ nhé"; C06.

### H18 · Thứ tự trên đường cấp · CỨNG
**Luật:** Dòng chảy theo sơ đồ: nguồn vào → bảo vệ (TVS/ESD sát cổng) → tụ lọc → chân tải. Trace chạy xuyên qua pad theo đúng thứ tự đó; không rẽ nhánh cụt vào TVS hoặc tụ rồi quay ra.
**Kiểm:** dọc mỗi net nguồn, thứ tự pad gặp trên đường đi khớp sơ đồ; không có nhánh cụt tới tụ lọc hoặc TVS.
**Nguồn:** C06; điều 4; Hải: "đang đi thẳng thì rẽ nhánh vào tụ ?", "dòng chảy có thứ tự từ nguồn cấp -> vào tụ -> pad tải", "tại sao đang chạy thẳng lại rẽ nhánh vào diode tvs rồi rẽ ra chạy vào tụ ??".

### H19 · Đổi lớp nguồn đủ via · CỨNG
**Luật:** Số và cỡ via tại mỗi điểm chuyển lớp tính theo dòng của nhánh, cấu tạo via thực, sụt áp và nhiệt. Không mặc định một số via cho mọi nhánh. "Một via đủ rộng" chỉ đúng khi kết quả tính cho phép.
**Nguồn:** điều 8; C11.

## 4. GND và via

### H20 · Pad GND không đi trace · CỨNG
**Luật:** Không nối các pad GND bằng trace nhỏ chuyền nhau. Nối bằng pour GND và 1–2 via cạnh mỗi pad GND, ngoài pad, ở phía dây thoát; hạn chế via-in-pad. Refill rồi xem đồng thật tới từng pad và kiểm đường hồi.
**Nguồn:** C07; Hải: "pad gnd thì không cần phải tracing đâu cứ đặt via gần và pour zone là được", "gần mỗi pad gnd chỉ cần 1 - 2 via là đủ".

### H21 · Via GND trên toàn board (3A) · CỨNG
**Luật:** Via GND rải đều trên toàn board. Bọc via dọc line nguồn khi có thể. Hàng chắn (via fence) cạnh đường nhạy thì giữ nhưng giãn khoảng cách. Bước lưới và khoảng cách fence là tham số board, không có số cố định. Có thể bỏ fence ở vùng cụ thể để mở hành lang khi Hải yêu cầu.
**Thay:** R03 và điều 12 bản cũ ("không rải via theo bước cố định", "không rải cho đều chỉ để đẹp").
**Nguồn:** Hải: "hàng chắn thì giữ nhưng mà giãn khoảng cách ra, tương tự line nguồn cũng nên bọc via nếu có thể, và dải via đều trên toàn board, gần mỗi pad gnd chỉ cần 1 - 2 via là đủ", "pour gnd zone đi nhé"; trả lời 3A ngày 15/12; C10.

### H22 · Khoảng cách via tới pad · CỨNG
**Luật:** Mép via cách mép pad ≥ 0,30 mm, kể cả cùng net.
**Chờ Hải quyết:** giữ 0,30 mm cố định cho mọi board, hay chuyển thành tham số board theo câu 5? (Câu 5 nói không có giới hạn cố định; R01 của LayoutRule là số cố định.)
**Áp dụng thử (15/12):** trên 50 bài Training, 0,30 mm đạt được ở cả 50 bài: công cụ tự dời 212 via GND, T25 phải đổi đường D+/D- để via GND của IC ESD đứng dưới chân 2. Chưa có bài nào kẹt vì số cố định này.
**Nguồn:** R01 bản cũ (POWER_ROUTING main).

### H23 · Đường hồi liền · CỨNG
**Luật:** Tín hiệu nhanh không băng qua khe cắt GND. Đổi lớp thì chừa đường hồi. Không cắt mặt GND chỉ vì thấy nhãn AGND/DGND.
**Nguồn:** điều 5.

### H24 · Pad hở do thermal relief · ĐIỀU KIỆN
**Luật:** Refill thấy pad GND hở do thermal relief: xóa trace GND của cụm đó, đổi kết nối zone của cụm sang Solid, refill và kiểm lại.
**Chờ Hải quyết:** mặc định kết nối pad GND trên toàn board là solid hay thermal relief? (C08 bản cũ nói không suy ra cho mọi pad; R01 ghi solid tại pad cho zone nguồn.)
**Nguồn:** C08.

## 4b. Nguồn xung, LDO, bảo vệ pin, cảm biến bước nhỏ (bổ sung 16/12)

Rút từ 9 bài mới T51–T59 (mục 8c). Mọi ngưỡng là tham số của từng board (mục 6), không có số cố định; số đo trong ngoặc là của các bài mẫu, để so, không phải giới hạn.

### H30 · Vòng nóng khép trên một lớp · ĐIỀU KIỆN (buck/boost)
**Luật:** Xác định vòng dòng nóng theo topology trước khi đặt linh kiện. Buck: tụ vào cao tần → chân VIN → chân GND/PGND → về tụ. Boost: SW → diode/FET trên → tụ ra → GND → chân GND. Đặt tụ của vòng sát cặp chân đó để vòng khép bằng đồng ngay trên lớp linh kiện, không qua via, diện tích nhỏ nhất mà pinout cho phép. Dòng chuyển mạch không chạy dưới thân IC. Pinout không cho (chân VIN và GND không cùng phía) thì theo bố trí mẫu/EVM của đúng IC đó và ghi lại.
**Tham số board:** danh sách pad của vòng theo thứ tự; diện tích đo được để so với bố trí mẫu.
**Kiểm:** `refkit/smps.py` (tham số `smps` trong `refkit/rulebook_params.json`): `hot_loop.closed_on_layer = true`, diện tích và chu vi ghi vào `rulebook.json`. (T53 5,7 mm²; T56 5,0; T57 5,2; T55 9,8; T54 10,2.)
**Nguồn:** TI TPS56x200 SLVSCB0E, Layout Guidelines 2 và 5 ("input capacitor … as close to the device as possible", "Do not allow switching current to flow under the device"); TI LMR14010A SLUSD87A, Layout Guidelines 2 và 4; Diodes AP63205 DS41326, PCB Layout 4; Aerosemi MT3608, Layout Consideration; TI TLV62569 SLVSDG1C §10.1–10.2; EVM TPS563200 SLVUAA3A (bố trí mẫu khi pinout tách VIN/GND).

### H31 · Ô công suất của bộ nguồn xung · ĐIỀU KIỆN (SMPS)
**Luật:** Các net của chính vòng công suất (VIN, SW, BST, GND, VOUT của bộ nguồn đó) đứng sát nhau theo khe gia công, không theo khe w của H17, vì vòng nóng phải nhỏ nhất. Mọi net không thuộc ô (FB, EN, tín hiệu, nguồn khác) vẫn giữ khe w với pour của ô, nên H17 tự giữ chúng xa nút SW.
**Tham số board:** `cell_nets` của từng bộ nguồn xung.
**Kiểm:** luật riêng trong `.kicad_dru` (miễn khe w giữa các net trong ô) và DRC của KiCad.
**Nguồn:** mâu thuẫn H17 – H30 gặp khi dựng T53 (pour SW rộng w không thể cách tụ vào và chân VIN w mà vòng nóng vẫn nhỏ); giải theo nguyên tắc "thử cả hai phương án rồi so". Đề xuất của Vector, chờ Hải duyệt (mục 7).

### H32 · Nút SW nhỏ, net yên tránh xa · ĐIỀU KIỆN (SMPS)
**Luật:** Đồng nút SW chỉ đủ nối chân SW với cuộn cảm (và diode, tụ boot), không đổ rộng hơn dòng cần; tránh via trên nút SW, cần đổi lớp thì đủ via theo H19. Net yên (FB, EN, đầu ra LDO, analog) cách đồng SW ít nhất khe w của pour SW, không chạy dưới/trên SW ở lớp kia, không đi dưới thân cuộn cảm. Cây nguồn có cả bộ xung và LDO: chia vùng ồn – vùng yên, nối bằng một thanh lấy sau tụ ra của bộ xung.
**Tham số board:** khe tới nguồn nhiễu (mặc định = w của pour SW).
**Kiểm:** `refkit/smps.py`: `quiet.min_gap_to_sw_mm`, `overlaps_sw_other_layer`, `under_inductor`, `sw.vias`. (T57: LDO cách đồng SW 11,5–13,8 mm.)
**Nguồn:** SLVSCB0E (4: "Keep the SW trace as physically short and wide as practical"; 8: vòng FB xa nút chuyển mạch); MT3608 ("SW node … should be kept at a small area"); SLVSDG1C §10.1 ("Keep these [FB] traces away from SW nodes"); SLUSD87A (1: FB xa cuộn cảm); H11.

### H33 · FB: chia áp sát chân, cảm biến Kelvin · ĐIỀU KIỆN (SMPS có FB)
**Luật:** Điện trở chia áp đặt sát chân FB, nút FB ngắn nhất. Đường cảm biến VOUT là một trace riêng lấy tại tụ ra (hoặc tại tải), không dùng chung đoạn với đường dòng lớn, không chạm pad nào khác trên đường đi.
**Kiểm:** `refkit/smps.py`: `fb.node_span_mm`, `fb.kelvin = true`, `fb.touches_other_pads = []`.
**Nguồn:** SLVSCB0E (6: "A separate VOUT path must be connected to the upper feedback resistor"; 7: Kelvin về chân GND; 9: nút VFB nhỏ nhất); SLUSD87A (1); DS41326 (5).

### H34 · Tụ boot sát chân · ĐIỀU KIỆN (buck có chân BST/CB)
**Luật:** Tụ boot nối chân BST và nút SW bằng đường ngắn nhất, đặt ngay cạnh IC, không qua via nếu pinout cho phép.
**Kiểm:** `refkit/smps.py`: `boot.span_mm` (báo cáo để so giữa các phương án).
**Nguồn:** bố trí mẫu DS41326 Figure 25 và SLVUAA3A (tụ boot cạnh chân BST). Đề xuất của Vector.

### H35 · LDO SOT-23-5 có chân điều khiển · ĐIỀU KIỆN
**Luật:** Hàng nguồn đi thẳng: VIN → tụ vào → chân VIN; chân VOUT → tụ ra → tải (H18). Chân điều khiển (ON/OFF, SST, EN) không để hở: kéo đúng mức datasheet, điện trở kéo đặt thẳng dưới chân, nhánh kéo lên lấy SAU tụ vào.
**Kiểm:** thứ tự pad dọc net nguồn (H18); không chân điều khiển nào hở.
**Nguồn:** ABLIC S-1335 Rev.1.5_00 ("A 1.0 μF small ceramic capacitor can be used"; SST mức H = 0,1 ms, L = 1,0 ms; bản có điện trở kéo xuống ở ON/OFF phải kéo lên mới bật). Bài T51, T57.

### H36 · Bảo vệ pin: BAT− và P− là hai vùng · ĐIỀU KIỆN (mạch bảo vệ pin)
**Luật:** Âm pin (B−, cũng là VSS của IC bảo vệ) và âm pack (P−, GND của tải) là hai net, hai vùng đồng riêng, chỉ nối qua cặp MOSFET. Không gộp chúng vào một mặt GND. VSS và tụ lọc VDD nằm trong vùng B− gần S1 nhưng ngoài đường dòng chính B− → S1; VM (qua R2) lấy tại phía P− gần S2. Hai drain chung nối bằng đồng ngắn.
**Tham số board:** ngưỡng quá dòng \(I = V_{DIOV}/(2R_{DS(on)})\) của cặp IC – MOSFET đã chọn (T59: khoảng 0,25–0,3 A).
**Kiểm:** hai zone riêng, DRC không short; vị trí VSS so với đường dòng.
**Nguồn:** ABLIC S-82N1B Rev.1.2_00, Figure 14 (VSS về âm pin, VM qua R2 về EB−) và Table 12 (R1 330 Ω, C1 0,1 μF, R2 470 Ω, R3 1 kΩ); Toshiba SSM6N58NU Rev.7.0 (RDS(on)). Phần Kelvin của VSS/VM là suy luận của Vector, chờ Hải duyệt.

### H37 · Cảm biến MEMS LGA và cảm biến ẩm · ĐIỀU KIỆN
**Luật:** Cảm biến MEMS LGA: lớp trên dưới thân là vùng cấm (không track, via, đồng đổ). Cảm biến ẩm/nhiệt: không đồng đổ dưới thân ở mọi lớp ngoài pad, đặt xa nguồn nhiệt. Ghi vùng cấm vào board (rule area), không chỉ ghi chú.
**Kiểm:** `keepouts` trong plan.json → rule area của KiCad; DRC và zone filler tôn trọng.
**Nguồn:** ST TN0018 (không via hay trace ở lớp trên dưới footprint cảm biến, vùng đó là keepout); Sensirion SHT4x datasheet v7.3 §5.3 (không hàn pad giữa và không để pad đồng hở dưới nó vì nó thành tản nhiệt, heater sai thông số — refkit cấm đổ đồng dưới thân ở cả hai lớp, chặt hơn một bậc, cùng lý do). Bài T58.

### H38 · Chân bị kẹp nối bằng via · ĐIỀU KIỆN
**Luật:** Chân (hay nhóm chân) cần một net mà xung quanh đã bị các trace khác khép kín (ví dụ CS/SA0 của LIS2DH12 nằm giữa SCL và SDA, túi đóng ở connector) thì đổi lớp bằng một via ngay ngoài footprint. Không luồn giữa pad, không vòng dài để tránh.
**Kiểm:** `refkit.geometry`: `under_body = 0`; via ngoài thân linh kiện (H37 nếu là cảm biến).
**Nguồn:** H05; bài T58.

### H39 · Khe pad trong footprint bước nhỏ · CỨNG
**Luật:** Khe giữa các pad của chính một footprint lấy theo land pattern của nhà sản xuất (LGA-12 bước 0,5 mm: 0,15 mm), không thấp hơn khả năng gia công pad – pad của xưởng; mọi khe khác (track, via, zone, pad linh kiện khác) vẫn giữ clearance của board. Không hạ clearance của cả board để chiều một footprint.
**Tham số board:** khe pad – pad nhỏ nhất của xưởng (`fab_min_pad_gap`, mặc định 0,15 mm theo JLCPCB).
**Kiểm:** `refkit/plan.py` tự sinh luật `pad_gap_<ref>` trong `.kicad_dru` cho footprint có khe nhỏ hơn clearance; dừng nếu khe dưới khả năng xưởng; DRC của KiCad.
**Nguồn:** JLCPCB capabilities (track–track 0,10 mm; pad dán – pad dán khác net 0,15 mm); KiCad `LGA-12_2x2mm_P0.5mm`; H25.

## 5. Kiểm tra và bằng chứng

### H25 · Đúng sơ đồ, đúng xưởng · CỨNG
**Luật:** Kiểm chân và footprint. Clearance, lỗ khoan, khoảng cách tới mép, stackup lấy theo xưởng đã chọn; ghi tên xưởng và trang thông số vào bảng tham số trước khi layout. Mức tối thiểu của xưởng là sàn, không phải mục tiêu.
**Nguồn:** điều 1; C14.

### H26 · Chất lượng điện trước gọn gàng · CỨNG
**Luật:** Chấp nhận board lớn hơn hoặc dây dài hơn nếu nhờ vậy giữ được đường đi và đường hồi tốt. Điểm dừng thu gọn theo H02.
**Nguồn:** điều 6.

### H27 · Kẹt thì tra nguồn trước khi nới luật · CỨNG
**Luật:** Tìm datasheet, hướng dẫn layout của đúng linh kiện, thiết kế tham chiếu, thông số xưởng. Đối chiếu số lớp, đường hồi và hình học của board đang làm; không bê con số từ thiết kế khác.
**Nguồn:** điều 11.

### H28 · Bằng chứng tải · CỨNG
**Luật:** Mỗi rail chính kiểm đường cấp và đường hồi tới từng tải (dòng, sụt áp). DRC 0 lỗi không thay bằng chứng tải. Phương án của agent không phải ngoại lệ đã duyệt khi Hải chưa duyệt. Board nhiều rail: tách cây nguồn, rail và reference theo khối.
**Nguồn:** C15.

### H29 · Làm lại board · ĐIỀU KIỆN
**Luật:** Kế thừa schematic đã chốt, không kế thừa layout/trace đã bị loại. Được làm lại placement cả khối.
**Nguồn:** C14.

## 6. Bảng tham số board (điền trước khi layout)

| Tham số | Dùng ở | Ví dụ MyTrace | Ví dụ OTA |
|---|---|---|---|
| Xưởng và trang thông số | H25 | chưa ghi tên xưởng | JLC (mốc kiểm) |
| Số lớp, độ dày, đồng | H07, H16 | 2 lớp, 1,20 mm, 1 oz/mặt | 2 lớp |
| Clearance, track, via tối thiểu của xưởng | H02, H05, H11 | theo xưởng | theo JLC |
| Width trace mồi | H14 | chưa ghi | chưa ghi |
| Dòng, sụt áp, nhiệt từng nhánh nguồn | H16, H19 | chưa ghi | chưa ghi |
| Nguồn nhiễu, net nhạy, khoảng cách chọn | H11 | chưa ghi | chưa ghi |
| Cặp vi sai: trở kháng, width, gap | H07 | 90 Ω ±10%, gap 0,10 mm, width chưa xác nhận | TX±, RX± bằng diff router |
| Cỡ via | H19, H21 | 0,50/0,30 mm | chưa ghi |
| Bước lưới via GND, khoảng cách fence | H21 | chưa ghi | chưa ghi |
| Kích thước board, ràng buộc vỏ | H02, H03 | connector điện cực sát biên | dưới 100 × 100 mm, RJ45 ra mép |
| Hướng dẫn thạch anh/anten áp dụng | H13 | chưa ghi | chưa ghi |
| Khe vùng analog | H12 | — | — (AFE: 0,50 mm thử) |
| Pad của vòng nóng, net của ô công suất | H30, H31 | — | — |
| Khe tới nút SW (mặc định = w của pour SW) | H32 | — | — |
| Ngưỡng quá dòng của mạch bảo vệ pin | H36 | — | — |
| Vùng cấm dưới cảm biến (rule area) | H37 | — | — |
| Khe pad – pad nhỏ nhất của xưởng | H39 | theo xưởng | JLC 0,15 mm |

Ghi chú MyTrace, ước tính của Vector, chưa kiểm bằng solver hay công cụ xưởng: với 2 lớp 1,20 mm, gap 0,10 mm, công thức IPC-2141 cho width khoảng 0,83–0,88 mm ở 90 Ω; width 0,65 mm cho khoảng 100 Ω. Gap 0,10 mm bằng mức tối thiểu 2 lớp của JLC theo trang năng lực của họ (xác nhận lại khi đặt), tức đang chạm sàn của H25.

## 7. Chờ Hải quyết

1. H17: có giới hạn trên khi w lớn không? Via GND giữ khe w như trace hay chỉ giữ clearance gốc như pour GND? (Phần "hở với đồng nào" Hải đã trả lời 15/12: mọi trace giữ w, trừ zone GND.)
2. H22: via–pad 0,30 mm giữ cố định cho mọi board hay thành tham số board?
3. H24: kết nối pad GND mặc định là solid hay thermal relief?
4. Mức CỨNG / ĐIỀU KIỆN / KINH NGHIỆM do Vector gán: Hải sửa nếu khác.
5. H31: chấp nhận "ô công suất" — các net của chính một bộ nguồn xung miễn khe w với nhau để vòng nóng nhỏ — không?
6. H36: VSS lấy ở vùng BAT− ngoài đường dòng chính và VM lấy tại phía P− (kiểu Kelvin) — ABLIC không ghi, Vector suy ra từ cách IC đo áp trên hai MOSFET. Có theo không?
7. H37: cấm đổ đồng dưới cảm biến ẩm ở cả hai lớp (chặt hơn datasheet một bậc) hay chỉ lớp trên?
8. T58: điện trở kéo lên I2C đặt ở board chủ (như bài) hay ngay trên nút cảm biến?
9. T51/T57: SST của S-1335 kéo lên (khởi động mềm 0,1 ms) hay kéo xuống (1 ms)?

## 8. Đã sửa so với bản 15/12

- Ba mâu thuẫn đã giải theo trả lời của Hải: bề rộng pour (R02 → H16), via (R03 và điều 12 → H21), gọn hay thoáng (C01 và điều 6 → điểm dừng ở H02).
- Chữ không đo được đổi thành cách kiểm: "pad hẹp", "đi sát pad" → H05; "thắt cổ chai" → H16; "một via đủ rộng" → H19; "đủ xa" → H11; "thoáng" → H02.
- "7 điều" thực có 12 điều; nay gộp vào H01–H29. "33 mã" sửa thành: LayoutRule main ddb8127 có 41 mã (36 mã A/P/R/G và 5 mã đề xuất V01–V03, N01–N02).
- R04 (quy ước Training chưa duyệt) đã được trả lời phần lớn: dây nguồn rộng 0,4–0,8 mm bị thay bởi H15 (dòng lớn phải pour); lưới via 5 mm thay bởi H21 (bước theo board); chạc 90° bị cấm ở H14; via–pad 0,10 mm chờ câu 2 mục 7.
- Thêm luật còn thiếu, đều lấy từ lời Hải: H18 (thứ tự nguồn → TVS → tụ → tải), H07 dùng diff router cho mọi cặp vi sai, bảng tham số board bắt buộc (mục 6).
- Còn thiếu mà Vector không tự sửa được: 14 trên 25 link nguồn của bản cũ là chat chatgpt.com riêng tư, agent khác không mở được. Nên dán nguyên văn câu chỉ đạo vào sổ như các mục trên.

## 8b. Áp dụng thử lên 50 bài Training (15/12)

- Kết quả: **50/50 bài đạt** — KiCad DRC 0 lỗi, 0 chưa nối; không chạc 90°; không pour bị thắt; mọi via cách mép pad ≥ 0,30 mm. Repo Training, nhánh `vector/refkit-2026-12-01`, commit `a2eb270`, thư mục `refdesigns_rulebook/`.
- H14: trace mồi 0,25 mm ở 47 bài, 0,2 mm ở 3 bài (T43, T44, T50).
- H15/H16: 62 zone pour nguồn ở 19 bài; w = 0,35 / 0,55 / 0,6 / 0,8 / 1,4 mm theo dòng giả định của từng route (IPC-2221, 35 µm, +10 °C). Dòng là giả định của Vector, ghi lý do trong `refkit/rulebook_params.json`.
- H17: khe = w quanh mỗi pour, zone GND được miễn; pad GND vẫn giữ w.
- H21: 1472 via lưới GND (bước 2,4 mm) + 84 via bọc pour; không đặt via trong courtyard.
- Công cụ tự sửa: 53 chạc 90° nối lại ở 45°, 212 via GND dời cho đủ 0,30 mm. 10 bài phải sửa vị trí linh kiện hoặc đường đi bằng tay (T01, T02, T03, T15, T22, T25, T31, T32, T36, T37), mỗi chỗ ghi lý do trong `plan.json` của bài.
- Ba câu ở mục 7 vẫn chờ Hải; không câu nào chặn 50 bài này.

## 8c. Hiệu chỉnh bộ 50 bài Training (16/12)

Hải, 16/12: *"hiệu chỉnh lại 50 bài test nếu có lặp lại không đáng kể loại bỏ và bổ sung các bài test mới với các package khác và ldo tôi hay dùng có dạng sot23-5 kiến trúc smps cần dùng có hot loop cần phải tối ưu và các trace nguồn có quy tắc riêng"*.

**Rút 9 bài lặp.** Một tiêu chí cho mọi bài: trong một họ topology lồng nhau, giữ bài gốc nhỏ nhất và bài mà phần thêm mang bài học chưa có; rút bài mà phần thêm chỉ lặp một khối đã có. Số đo: Jaccard có trọng số của tập linh kiện / tỉ lệ linh kiện của bài nằm trong bài phủ nó. Kết quả cũ giữ ở `refdesigns_rulebook/_retired/`.

| Bài rút | Phủ bởi (Jaccard / nằm trong) | Lý do |
|---|---|---|
| T10 LDO AP2112K | T11 0,67 / 1,00 | nằm trọn trong T11; LDO SOT-23-5 cơ bản nay là T51 (S-1335) |
| T12 AMS1117 + LED | T09 0,67 / 0,67 | chỉ thêm một LED báo nguồn, đã có ở T35, T50 |
| T19 STM8 + LED | T35 0,57 / 1,00 | T35 có 4 kênh LED cùng khối |
| T20 STM8 + nút | T46 0,45 / 1,00 | T46 có 4 nút cùng khối |
| T30 STM8 + 2 MOSFET | T33 0,87 / 1,00 | T33 cùng 2 kênh, thêm diode dập |
| T31 STM8 + 3 MOSFET RGB | T32 0,75 / 0,94 | kém T32 một kênh; RGB đủ ở T37 |
| T39 RS485 + TVS | T40 0,50 / 0,89 | TVS cho RS485 đã có ở T40, T50 |
| T42 ESP32 + 2 cổng I2C | T21 0,64 / 0,64 | 2 cổng giống nhau, lặp khối của T41 |
| T44 ESP32 + microSD | T50 0,42 / 0,93 | nằm trọn trong T50; khối microSD riêng ở T43 |

**Thêm 9 bài T51–T59**, mang 14 footprint chưa có trong bộ cũ: TSOT-23-6, SOD-123, SOD-123F, cuộn cảm công suất (Coilcraft XAL4030, Sunlord SWPA4030S, SWPA5040S), tụ 1206 và 0402, LGA-12, DFN-4 (SHT4x), UDFN6 hai pad lộ, SNT-6A, JST XH, JST PH 6 chân. Plan viết tay; mỗi bài một `NOTES.md` (linh kiện, datasheet đối chiếu, số đo, giả định). Định mức là giả định của Vector, ghi lý do trong `refkit/rulebook_params.json`.

| Bài | Khối | Package chính | Định mức của board | Luật chính |
|---|---|---|---|---|
| T51 | LDO S-1335J33 (LDO Hải hay dùng) | SOT-23-5 | 3,3 V / 150 mA | H35, H18 |
| T52 | Sạc pin MCP73831 + USB-C | SOT-23-5 | 500 mA (PROG 2 kΩ) | H18, H35 |
| T53 | Buck đồng bộ TPS563200, 12 → 5 V | TSOT-23-6 | 5 V / 2 A (giới hạn bởi 2 via SW ở mỗi chỗ đổi lớp, H19) | H30–H34 |
| T54 | Boost MT3608, pin 1S → 5 V | SOT-23-6, SOD-123F | 5 V / 1 A | H30, H32 |
| T55 | Buck không đồng bộ LMR14010A + Schottky | TSOT-23-6, SOD-123 | 5 V / 1 A | H30, H34 |
| T56 | Buck đồng bộ TLV62569, 5 → 3,3 V | SOT-23-5 | 3,3 V / 2 A | H30, H33 |
| T57 | Cây nguồn AP63205 + S-1335 | TSOT-23-6, SOT-23-5 | 5 V / 2 A + 3,3 V / 150 mA | H32 (vùng ồn – vùng yên) |
| T58 | Nút cảm biến LIS2DH12 + SHT40 | LGA-12, DFN-4 | khoảng 0,1 A | H37, H38, H39 |
| T59 | Bảo vệ pin S-82N1B + SSM6N58NU | SNT-6A, UDFN6 | cắt quá dòng khoảng 0,25–0,3 A | H36 |

**Trace nguồn có luật riêng** (áp cho mọi bài, không riêng bài mới). Mỗi net nguồn khai dòng theo từng route trong `refkit/rulebook_params.json`, kèm lý do; nhánh dòng nhỏ (đường cảm biến FB, nhánh kéo lên, đầu SW của tụ boot) khai `route_amps` = 0 để không bị đổ rộng. Dưới ngưỡng pour: trace mồi một bề rộng (H14). Từ ngưỡng: pour rộng w theo cây dòng (H15, H16); khe w quanh pour, miễn zone GND (H17); thứ tự nguồn → tụ → tải (H18); đổi lớp đủ via theo dòng (H19). Riêng bộ nguồn xung: các net của ô công suất miễn khe w với nhau (H31, chờ duyệt), nút SW nhỏ và net yên cách SW ít nhất w (H32).

**Vòng nóng** (H30, đo bằng `refkit/smps.py` trên board đã dựng):

| Bài | Vòng nóng (theo thứ tự pad) | Diện tích đa giác nối tâm pad (mm²) | Khép một lớp | Via trên SW | Net yên cách SW (mm) | FB Kelvin |
|---|---|---|---|---|---|---|
| T53 | C3 → VIN → GND → C3 | 5,7 | có | 4 | 0,95 | có |
| T54 | SW → D1 → C2 → GND | 10,1 | có | 0 | 1,25 | có |
| T55 | C2 → VIN → SW → D1 → C2 | 9,8 | có | 0 | 1,73 | có |
| T56 | C1 → VIN → GND → C1 | 5,0 | có | 0 | 1,73 | có |
| T57 | C1 → VIN → GND → C1 | 5,2 | có | 0 | 11,55 | có |

Diện tích là số đo để so giữa các phương án của cùng một IC, không phải ngưỡng. T53 phải đưa SW qua lớp dưới vì hàng chân TPS563200 là GND – SW – VIN, tụ vào bắc ngang chân SW (theo EVM SLVUAA3A); T54 và T55 có diode trong vòng nên vòng lớn hơn.

**Công cụ sửa để luật kiểm được, không chỉ ghi chữ:** `refkit/smps.py` (mới) đo vòng nóng, nút SW, net yên, FB Kelvin, tụ boot; `refkit/plan.py` thêm `keepouts` (rule area) và `footprint_gap_rules` (luật `pad_gap_<ref>`, sàn = khả năng pad – pad của xưởng); `refkit/rulebook.py` thêm tham số `smps`, `cell_nets` và bước đặt thêm via GND cho pad chưa có via trong 1 mm khi còn chỗ hợp lệ; bước bẻ chạc 45° và trượt via tín hiệu không còn sinh mẩu track < 0,15 mm hay chỗ gập sát pad (trước đó 16 bài cũ có lỗi hình học chặn do chính hai bước này). Plan bài cũ T01, T02, T03, T32, T37 sửa tay để hết lỗi hình học, lý do ghi trong `plan.json`.

**Kết quả lần chạy cuối** (`python -m refkit.rulebook --all`): 50/50 KiCad DRC 0 lỗi 0 chưa nối; không chạc 90°; không pour thắt; via cách mép pad ≥ 0,30 mm; `refkit.geometry` 0 lỗi chặn; 5/5 bộ nguồn xung đạt `refkit.smps`. pcbops_kit dùng cùng 50 bài làm corpus tự kiểm.

**Còn mở:** 364/382 pad GND có via trong 1 mm; 18 pad còn lại (via gần nhất 1,3–4,2 mm, danh sách trong `refdesigns_rulebook/JOURNAL.md`) không còn chỗ đặt via cách mọi pad ≥ 0,30 mm — gắn với câu 2 mục 7. Câu 5–9 mục 7 là câu mới của đợt này; không câu nào chặn 50 bài.

## 9. Bảng đổi mã

| Mã cũ | Mã mới |
|---|---|
| C01 | H01 |
| C02 | H02 |
| C03 | H05 |
| C04 | H06 |
| C05 | H07, H08 |
| C06 | H14, H15, H16, H17, H18 |
| C07 | H20 |
| C08 | H24 |
| C09 | H12 |
| C10 | H08, H21 |
| C11 | H04, H09, H13, H19 |
| C12 | H07 và bảng tham số |
| C13 | H03 |
| C14 | H03, H07, H25, H29 và bảng tham số |
| C15 | H28 |
| R01 | H14, H15, H22 |
| R02 | H16 (thay) |
| R03 | H21 (thay) |
| R04 | mục 8 |
| Điều 1 / 2 / 3 / 4 | H25 / H03 / H04 / H08, H11, H13, H18 |
| Điều 5 / 6 / 7 / 8 | H23 / H26 / H09 / H19 |
| Điều 9 / 10 / 11 / 12 | H07, H10 / H11 / H27 / H15, H21 |

## 10. Nguồn đối chiếu

- Datasheet và tài liệu layout dùng cho H30–H39 (bản PDF tải về máy, trích nguyên văn trong từng luật): TI SLVSCB0E (TPS56x200), SLVUAA3A (EVM TPS563200), SLVSDG1C (TLV62569), SLUSD87A (LMR14010A); Diodes DS41326 (AP6320x); Aerosemi MT3608; ABLIC S-1335 Rev.1.5_00, S-82N1B Rev.1.2_00; Toshiba SSM6N58NU Rev.7.0; Microchip DS20001984H (MCP73831); ST TN0018 và datasheet LIS2DH12; Sensirion SHT4x v7.3; trang năng lực JLCPCB.
- Chat với Hải trong Vector, đợt review 02–04/12 và trả lời ngày 15/12 (nguyên văn trích trong từng luật).
- GitHub LayoutRule main ddb8127; nhánh cleanup cabde30; nhánh tích hợp 22f98dd (chưa vào main, không dùng thay main).
- PCB Agent Kit: INTENT/LESSONS trên dot-orchestrate, trao đổi PR #7/#8/#51 (review của agent, không phải luật).
- Training: refkit/RULES.md trên nhánh vector/refkit-2026-12-01; đề xuất 14/12 chưa là luật.
- Máy của Hải: checkpoint OTA R02, nhật ký MyTrace Rev E, báo cáo R115 T2, thư mục PlantCare. Dùng để xác định phạm vi và ví dụ; kết quả thử không phải luật mới.
