# V8 candidate — đặt lại và đi dây lại theo thứ tự ưu tiên (Claude, 2026-11-17)

Mở `stm8_rgb_usb_c_v2.kicad_pro` trong thư mục này. Candidate cô lập: PCB gốc (`stm8_rgb_usb_c_v2/`), V6 của Codex và V7 không bị sửa. **V7 (`v7_claude`) bị thay thế bởi bản này** — V7 chỉ vá lên V6 và vẫn còn trace dưới bụng linh kiện.

## Trạng thái kiểm tra

- **CHƯA chạy DRC/ERC native của KiCad.** Môi trường của Claude không có KiCad. Không được gọi là PASS trước khi làm xong mục "Việc còn lại".
- Đã chạy bộ kiểm hình học độc lập (`tools/drc8.py`, kết quả ở `independent_check.txt`): 0 lỗi clearance / hole / mép board, 0 net hở, 0 đầu track treo, 0 courtyard chồng nhau, 0 trace dưới bụng R/C/D/Q hay giữa hai chân connector. Còn đúng 1 ngoại lệ có chủ ý: cầu nối D− dài 1 mm sát đầu pad J1 (xem dưới).
- Bộ kiểm này cho đúng 8 lỗi clearance với đúng giá trị KiCad 10.0.4 báo trên PCB gốc, và 0 lỗi trên V6. Nó không kiểm silkscreen, solder mask, parity với schematic.
- Schematic, `.kicad_pro`, net của mọi pad: y nguyên V6 (đã so từng pad). J1–J4 không dời. 20 linh kiện còn lại đều được đặt lại; toàn bộ track/via vẽ lại; fill B.Cu lưu trong file được dựng lại cho khớp (KiCad sẽ tính lại khi refill, kể cả thermal relief).

| | SHA256 |
|---|---|
| PCB gốc (không đổi) | `f60b1aa4d082caaa8645a32b0f96bd11d63084f78e21b558d8fe911a13bf38ad` |
| V6 (Codex, nguồn footprint/net) | `eb1739ebcab5500f8df73badab92e9df26c4da921cf86fabcc4588de8f8f287f` |
| V8 (thư mục này) | `d20916ca4db21a0d7bf8af5a1fb5386df8f8789503980781261bb10a3aee3c72` |

Sinh lại được hoàn toàn bằng `tools/build_v8.py` (toạ độ đặt và từng đường đi nằm trong file đó, xếp theo mức ưu tiên).

## Luật đã áp dụng

1. Cấm trace dưới bụng R/C/D, dưới thân SOT-23, giữa hai chân connector, dưới vỏ USB-C. Bộ kiểm đếm được 52 đoạn vi phạm ở V6 (17 cặp linh kiện/net), ở V8 là 0 ngoài ngoại lệ D−.
2. Không route theo thứ tự rồi coi "nối đủ là xong". Thứ tự làm: đặt → route mức 1 → kiểm → nếu mức 1 không đạt thì đặt lại → mức 2 → mức 3.
3. Mức 1 và 2 không được có via, không được đổi lớp. Chỉ mức 3 (tín hiệu chậm) mới được nhảy lớp, và chỉ khi đoạn nhảy ngắn, không nằm dưới đường mức 1.

## Các vòng lặp đã chạy

| Vòng | Nội dung | Kết quả |
|---|---|---|
| 1 | Đặt thử: U2 trái, U1 phải, kênh R phải, G/B trái | Loại: 11 courtyard chồng nhau |
| 2 | Đặt lại hợp lệ, route tay mức 1–2, cho router tự tìm mức 3 | Loại: 11 via tín hiệu, 27 mm B.Cu, có đoạn B.Cu chéo 9 mm dưới U1 |
| 3 | Dời cụm kênh G/B, đổi đường tap J4 và nhánh nguồn U2 | Mức 1–2 đạt; mức 3 vẫn rối quanh chân U1 |
| 4 | Dời U1 lên 1,5 mm, xếp lại C3/C4/R3, định trước làn cho từng net mức 3 | Giữ: bản này |

## Kết quả theo mức ưu tiên

**Mức 1 — nhạy / tốc độ cao**

- USB D+/D−: ra thẳng phía nam J1, đi cặp 0,2/0,2 mm, 0 via, không đổi lớp, plane GND liền bên dưới suốt đường. Dài 22,40 / 21,95 mm, lệch 0,45 mm (V6: lệch 2,53 mm, tách đôi, vòng dưới vỏ J1).
- Decoupling: tụ nằm cạnh chân, mỗi tụ một via GND riêng cách pad ≤ 1,0 mm. C1→U2.16 1,97 mm, C2→U2.4 1,98 mm, C3→U1.9 2,36 mm, C4→U1.8 2,30 mm.
- TVS D1 cách chân VBUS 3,08 mm; C5 10 µF nằm ngay sau D1; R1/R2 nằm ngay dưới chân CC.

**Mức 2 — nguồn và tải**

- Trunk `/+5V` J1→J2.1: 38 mm, rộng 0,8 mm (cổ 0,5 mm ở D1/C5), 0 via, ước 26 mΩ ≈ 13 mV ở 0,5 A. Đi vòng phía đông J3 rồi mép dưới. Không còn đi dưới thân U1 và không còn đi qua pad VDD của MCU như V6.
- MCU lấy nguồn bằng nhánh riêng 0,3 mm rẽ từ trunk, vào tụ C3 trước rồi mới tới chân VDD.
- U2 lấy nguồn bằng nhánh riêng 0,3 mm từ chân VBUS phía tây (25 mm, 0 via), vào C1 trước.
- Đường tải LED 0,4 mm, 0 via: Q3→J2.4 3,7 mm, Q1→J2.2 6,8 mm, Q2→J2.3 13,8 mm. Stub source→via GND rộng 0,5 mm; Q1 có 2 via.
- Trở gate cách gate 1,5–2,3 mm.

**Mức 3 — tín hiệu chậm**

- SWIM, UART (kể cả tap ra J4): toàn bộ trên F.Cu, 0 via.
- NRST và ba đường PWM: mỗi đường đúng 1 lần nhảy B.Cu, dài 1,6 / 1,9 / 2,15 / 3,15 mm (tổng 8,8 mm, 8 via). Ba đường PWM nhảy dưới nhánh nguồn MCU (dòng vài chục mA), NRST nhảy dưới hai đường UART. Không đoạn nào nằm dưới USB, trunk hay đường tải LED.

## Những chỗ chủ board cần quyết định

1. **Dây nối hai chân VBUS trên B.Cu (16,4 mm, hình chữ U dưới thân J1, 2 via mỗi đầu).** Hai chân VBUS của USB-C nằm hai bên cặp D+/D−, muốn nối chúng mà không cắt ngang cặp USB thì chỉ có ba cách: đi F.Cu dưới vỏ J1 (V6), đi B.Cu, hoặc không nối. Tôi chọn B.Cu, vòng phía sau đầu pad nên không tín hiệu nào chạy ngang qua khe. Audit advisory báo FAIL `REF-SLOT` cho đoạn này (mốc 5 mm) — đây là vi phạm có chủ ý.
2. **Cầu D− dài 1 mm sát đầu pad J1 (y = 6,62).** Connector 16 chân xếp D+/D− xen kẽ; một trong hai cầu nối bắt buộc vòng qua đầu pad. Nó lấn 0,35 mm vào vùng tôi tự cấm dưới vỏ.
3. **Trace F.Cu dưới thân IC (không phải R/C/L):** cặp USB vào U2 giữa hai hàng chân (5 mm), hai tap UART ra J4 dưới U2 (3 mm mỗi đường), PWM_B và PWM_G dưới U1 (6,2 mm mỗi đường). Với pinout hiện tại tôi không tìm được placement nào bỏ được các đoạn này mà không thêm đoạn B.Cu dài.
4. **PWM_G dài 32 mm** vì chân PWM_G ở góc trên-phải U1 còn J2.3 nằm bên trái. Không đủ chỗ đặt hai kênh ở góc dưới-phải.
5. Như cũ: tải LED thật ≤ 0,5 A, MPN/cực tính D1, mapping chân firmware.

## Audit advisory (proposal LayoutRule `1a401b4`, chưa duyệt)

`layout_audit.json`: 21 PASS, 5 NEEDS_REVIEW, 1 FAIL (V6: 16 / 9 / 0). FAIL là mục 1 ở trên. NEEDS_REVIEW: hai khoảng cách tụ MCU (2,30 và 2,36 mm, mốc 2,0), Q1→J2 5,5 mm và Q2→J2 9,8 mm (mốc 5), tổng B.Cu 25,2 mm.

## So với V6

| | V6 | V8 |
|---|---:|---:|
| Đoạn trace dưới bụng linh kiện / giữa chân connector / dưới vỏ J1 | 52 | 3 (cầu D−) |
| USB: lệch dài, đi cặp | 2,53 mm, không | 0,45 mm, có |
| `/+5V` dưới vỏ J1 trên F.Cu | ~8 mm | 0 |
| Trunk tải đi qua pad VDD MCU | có | không |
| Via tín hiệu / via nguồn | 1 / 0 | 8 / 4 |
| B.Cu không phải GND: tín hiệu / nguồn | 6,59 / 0 mm | 8,80 / 16,36 mm |
| Via GND | 18 | 18 |

## Việc còn lại trước khi promote

1. Trong KiCad 10.0.4: mở project, refill zone (phím B), chạy DRC và ERC, lưu `drc.json`, `erc.json` vào đây. Kỳ vọng 0 error, 0 unconnected, 0 parity. Có thể có warning silkscreen vì linh kiện đã dời. Nếu có error thì candidate này bị loại.
2. Kiểm bằng mắt: cụm quanh J1, vùng giữa U2 và U1, ba lỗ nhảy PWM dưới U1.
3. Chủ board trả lời 5 mục ở trên.

> Superseded: these sandbox scripts (hard-coded paths) are kept for history. The portable version is `pcbkit/` at the repo root; `pcbkit/examples/singleRgbCtrl_v8.py` reproduces this candidate exactly.
