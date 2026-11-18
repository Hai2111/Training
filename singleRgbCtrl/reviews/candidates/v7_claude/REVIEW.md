> **ĐÃ BỊ THAY THẾ bởi `reviews/candidates/v8_claude` (2026-11-17).** V7 chỉ vá lên V6 và vẫn còn 49 đoạn trace dưới bụng linh kiện / giữa chân connector. Không dùng bản này.

# V7 candidate — review toàn bộ layout V6 và sửa (Claude, 2026-11-17)

Mở `stm8_rgb_usb_c_v2.kicad_pro` trong thư mục này. Đây là **candidate cô lập**; PCB gốc trong `stm8_rgb_usb_c_v2/` và candidate của Codex trong `reviews/candidates/v6_500mA/` không bị sửa.

## Trạng thái kiểm tra (đọc trước)

- **CHƯA chạy DRC/ERC native của KiCad trên V7.** Môi trường của Claude không có KiCad. Không được gọi V7 là PASS cho tới khi chạy xong bước "Việc còn lại" bên dưới.
- Đã chạy: bộ kiểm hình học độc lập `tools/independent_drc.py` (clearance, hole clearance, hole-to-hole, copper-edge, liên thông từng net, đầu track treo). Kết quả V7: 0 vi phạm, 0 net hở, 0 đầu treo (`independent_check.txt`).
- Hiệu chuẩn bộ kiểm: trên PCB gốc nó ra đúng 8 lỗi clearance với đúng các giá trị KiCad 10.0.4 báo (0,1167 / 0,1531 / 0,1592 / 0,1623 / 0,1880 mm); trên V6 ra 0 lỗi, khớp `drc_saved.json` của Codex. Nó không kiểm silkscreen, courtyard, solder mask, parity với schematic.
- Schematic, `.kicad_pro`, vị trí mọi linh kiện, net của mọi pad: giữ nguyên so với V6 (chỉ đổi track/via/fill).

## Provenance

| | SHA256 |
|---|---|
| PCB gốc (không đổi) | `f60b1aa4d082caaa8645a32b0f96bd11d63084f78e21b558d8fe911a13bf38ad` |
| V6 (Codex, đầu vào) | `eb1739ebcab5500f8df73badab92e9df26c4da921cf86fabcc4588de8f8f287f` |
| V7 (thư mục này) | `0fee1afbf51d7e86bdf0f9be693221ee0eadcbbedd564fb4443940436502c740` |

V7 được sinh lại hoàn toàn từ V6 bằng `tools/build_v7.py` (không sửa tay).

## Kết quả review V6

| # | Phát hiện trên V6 | Mức | Xử lý trong V7 |
|---|---|---|---|
| 1 | Nguồn `/+5V` cho U2.16/C1 đi một vòng ~50 mm: chạy **dưới vỏ kim loại cổng USB-C** (y = 4,09 mm, giữa các chân shield), vòng quanh nửa board, bám mép trái cách mép 0,4 mm. Rủi ro chạm vỏ (GND) khi xước mask, vòng anten lớn, tụ C1 nằm cuối một đường rất dài. | Cao | Xoá cả vòng. Cấp U2 bằng nhánh ngắn từ R3.1: via (14,10; 14,30) → 6,36 mm B.Cu chéo dưới thân U2 → via (9,60; 18,80) → U2.16. |
| 2 | Mọi stub GND của đường dòng lớn chỉ rộng 0,2 mm: source Q1/Q2/Q3 (tới 0,5 A), C5, TVS D1, hai chân GND của J1. | Trung bình | Nới lên 0,5 mm (7 stub). |
| 3 | Dòng tải LED (0,5 A) đi qua chính pad VDD U1.9 và đoạn cổ 0,3–0,4 mm dài ~2 mm rồi mới tới C3/J2.1. | Thấp | Giữ nguyên: nới lên 0,4 mm vi phạm clearance 0,2 mm với U1.10. 0,3 mm/1 oz vẫn đủ cho 0,5 A; sụt áp chung ước ~11 mV. |
| 4 | `/NRST` chạy 6,59 mm trên B.Cu dưới U1. | Thấp | Giữ nguyên: muốn rút ngắn phải vượt `/+5V` và `/PWM_G` trên F.Cu, không có đường. Tín hiệu chậm. |
| 5 | USB D+/D− và CC2 đi vòng lên phía bắc dưới vỏ J1, không đi cặp, lệch 2,53 mm, 0 via. | Thấp | Giữ nguyên: chấp nhận được với USB full-speed; đổi được thì phải bỏ vòng nối hai chân VBUS hoặc thêm via cho USB. |
| 6 | `/PWM_G` dài ~60 mm vòng quanh đáy board (chân PWM_G ở góc trên-phải U1, Q2 ở góc dưới-trái). | Thấp | Giữ nguyên: tín hiệu PWM chậm, R5 nằm sát gate. Muốn gọn phải dời cả kênh G sang phải — là thay đổi placement lớn, để vòng sau. |
| 7 | `/UART_RX` vòng 13 mm và chui giữa hai pad R6; `/UART_TX` chui giữa hai pad C2. | Thấp | Giữ nguyên: hợp lệ, tốc độ UART thấp. |

Không thấy lỗi ở: bề rộng `/+5V` và `/LED_x` cho 0,5 A, khoảng cách trở gate–gate, TVS–VBUS, tụ VCAP, via GND cạnh từng pad GND, tính liên tục của plane GND.

## Thay đổi hình học V6 → V7

| | V6 | V7 |
|---|---:|---:|
| `/+5V` trên F.Cu | 90,51 mm | 50,87 mm |
| `/+5V` trên B.Cu, via | 0 mm, 0 | 6,36 mm, 2 |
| `/+5V` dưới vỏ J1 | ~8 mm | 0 |
| Track cách mép board < 0,5 mm | có (x = 0,655) | không |
| Stub GND dòng lớn | 0,2 mm | 0,5 mm |
| Track không phải GND trên B.Cu | 6,59 mm, 1 đoạn | 12,95 mm, 2 đoạn |
| Tổng segment / via | 227 / 19 | 221 / 21 |

Cái giá của sửa #1: thêm một khe 6,36 mm trên plane GND, nằm dưới thân U2. Khe không nằm dưới D+/D−; nó nằm dưới pad V3 và hai đường UART đi ra J4 (chậm). Via GND của U2.1 (13,45; 19,445) vẫn có đường về J1 không bị khe chắn. Plane vẫn là 1 đảo (kiểm bằng raster 20 µm).

Vùng fill B.Cu lưu trong file đã được cắt sẵn quanh nhánh mới (bán kính 0,57 mm; khe hở đo được 0,26 mm, yêu cầu 0,25 mm), nên file tự nhất quán. KiCad sẽ tính lại khi refill; hình dạng có thể khác vài chục µm.

## Audit hình học (advisory, proposal LayoutRule `1a401b4`, chưa được duyệt)

`layout_audit.json`: 16 PASS, 10 NEEDS_REVIEW, **2 FAIL**.

- 2 FAIL là `VIA-POWER`: rule đòi ≥ 2 via khi net nguồn đổi lớp và tính theo dòng khai báo cho cả net (0,5 A). Nhánh này chỉ cấp CH340C (cỡ vài chục mA theo datasheet — Claude chưa đo). Không đủ chỗ đặt via thứ hai ở đầu R3 mà vẫn giữ clearance với D+. Cần chủ board chấp nhận ngoại lệ này hoặc bác bỏ sửa #1.
- NEEDS_REVIEW mới: khe `/+5V` 6,36 mm (mốc 5 mm). 9 mục còn lại giống V6.

## Việc còn lại trước khi promote

1. Chạy trong KiCad 10.0.4: refill zone (phím B) rồi DRC, và ERC. Lưu `drc.json`, `erc.json` vào thư mục này. Kỳ vọng: 0 error, 0 unconnected, 2 warning silkscreen cũ của J1. Nếu khác thì V7 bị loại, quay về V6.
2. Nhìn bằng mắt: nhánh B.Cu dưới U2, hai via mới, 7 stub GND 0,5 mm.
3. Chủ board quyết định: chấp nhận ngoại lệ VIA-POWER ở trên; tải LED thật ≤ 0,5 A; MPN/cực tính D1; mapping chân firmware.
4. Chỉ sau đó mới chép đè lên `stm8_rgb_usb_c_v2/` và cập nhật `REVIEW.md` gốc.
