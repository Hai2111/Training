# T03 usbc_sink_tvs_esd_data — thiết kế tham chiếu

> USB-C sink + TVS + ESD array cho D+/D-

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 97.7 · bố trí 100.0 · đi dây 95.8 |
| Board | 12.8 x 15.3 mm = 195.8 mm² (dataset gợi ý 225 mm²; tổng courtyard 130.4 mm²) |
| Track / via | 41 đoạn, 40.9 mm / 8 via ({'power': 2, 'gnd': 6}) |
| Giao cắt ratsnest / HPWL | 4 / 53.8 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0, pad_entry 0, under_body 0); mục chỉ để xem xét: under_own 3 |
| Nối đất (`refkit/ground.py`) | 9 pad GND dán, 9 pad chỉ nối bằng vùng đổ đồng, 0 đoạn track GND; 6 via GND; via hoặc chân xuyên lỗ GND gần nhất cách mép pad: trung vị 0.27 mm, xa nhất 0.305 mm (quy ước của bộ tham chiếu: ≤ 1.0 mm, nhìn thẳng tới được trên đồng) |
| Khe đồng đổ quanh track (`board.kicad_dru`) | track 0.25 mm: khe nhỏ nhất 0.25 mm; track 0.4 mm: khe nhỏ nhất 0.4 mm (quy ước: khe = 1 × bề rộng track, tối thiểu 0.25 mm); 0 via GND bị hở khỏi đồng đổ |
| Thứ tự dòng nguồn (`refkit/flow.py`) | 1/1 tụ, 1/1 TVS, 1/1 chân nguồn IC ESD đứng đúng trên đường nguồn cấp → (TVS) → pad tụ → pad tải; 1/1 cặp (linh kiện, pad phía sau) mà mọi đường đồng từ nguồn đều qua pad linh kiện |
| Chỗ trống quanh track (`refkit/room.py`) | 0.0 / 5.63 mm track (ngoài vùng thoát 1.5 mm quanh pad của nó) đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ; 0 đoạn; trong vùng thoát: 0.0 / 21.32 mm track đứng cách đồng không thuộc linh kiện nó đang rời dưới 0.5 mm, 0 đoạn |
| Via khâu và hàng via chắn (`refkit/stitch.py`) | 6 via GND (5 cạnh pad GND, 0 via chắn, 1 via khâu) và 4 chân xuyên lỗ GND (5.11 chỗ nối hai lớp trên mỗi cm²); pad GND dán theo số via trong 1.0 mm quanh nó: 4 pad có 0 via, 3 pad có 1 via, 2 pad có 2 via (quy ước: không quá 2); 0 cặp via GND không cùng một pad đứng cách nhau dưới 1.6 mm; rải đều: 0.0 / 16.0 mm² chỗ đặt được via khâu còn xa mọi chỗ nối đất hơn 3.6 mm (xa nhất 2.74 mm); tính cả chỗ không đặt được via (dưới thân linh kiện, sát đồng khác net), 8.8 % diện tích board xa mọi chỗ nối đất hơn 3.6 mm; hàng chắn: dọc hai bên 66.5 mm track nguồn và cặp vi sai, 0.0 mm đặt được via chắn, 0.0 mm trong đó chưa có chỗ nối đất nào cùng bên trong 2.5 mm; tính cả chỗ không đặt được, 27.0 mm có một chỗ nối đất cùng bên trong tầm đó |
| Track vào pad | 25 chỗ trục track cắt mép pad cùng net: 100.0 % vuông góc và đúng trục (0 chéo, 0 lệch trục, 0 chỗ đồng của đoạn gập lấn vào pad) |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 2 cảnh báo {'warning:silk_edge_clearance': 2} |
| DRC thuộc đúng file này | có (SHA256 `21495f61b4461ad0…`, chạy 2026-12-04T03:12:38Z; kèm luật riêng `board.kicad_dru` SHA256 `699b9d41295c769f…`) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 193 mm2 (gợi ý 225).

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| J1 | USB_C_16P USB-C 16P | 6.2, 3.65 | 180° | Miệng USB-C ra cạnh N. Sau khi xoay 180°, hàng pad từ W sang E: GND, VBUS, CC2, SBU1, D+, D-, D+, D-, CC1, SBU2, VBUS, GND. |
| U1 | USBLC6-2SC6 USBLC6-2SC6 | 6.0, 12.2 | 90° | IC ESD xuyên dòng ngay dưới connector (khe 1.98 mm tới pad D-; tham chiếu 1.66–2.70): hàng trên là chân 6 (D+), 5 (VBUS), 4 (D-), khớp thứ tự D+ W / D- E của connector; chân 4 nằm đúng dưới pad B7. |
| R2 | R_0603 5.1k | 3.55, 11.7 | -90° | CC2 ở bên trái IC ESD; khe 2.06 mm tới pad CC2 (tham chiếu 1.26–2.40). |
| R1 | R_0603 5.1k | 8.75, 11.7 | -90° | CC1 ở bên phải IC ESD, cùng tung độ với điện trở CC2; khe 2.06 mm: mép trên pad 1 cách nhánh VBUS chạy ngang phía trên 0.525 mm (trước đợt hai của lần soát thứ tám: 0.275 mm suốt 0.95 mm). |
| D1 | TVS_0402 TVS 5V | 10.0, 10.235 | -90° | TVS: cathode nằm trên nhánh VBUS đi ra, cùng tung độ với pad 1 của tụ bulk; khe 1.27 mm tới pad VBUS phải. |
| C1 | C_0805 10u | 11.55, 10.7 | -90° | Tụ bulk ở cuối nhánh VBUS, sau TVS. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| R1 | cc | J1.A5 | 2.16 mm | 2.5 / 5.0 mm |  |
| R2 | cc | J1.B5 | 2.07 mm | 2.5 / 5.0 mm |  |
| D1 | esd | J1.A4 | 1.27 mm | 2.0 / 4.0 mm |  |
| U1 | esd | J1.B6 | 1.98 mm | 2.0 / 4.0 mm |  |
| C1 | bulk | J1.A4 | 2.05 mm | 3.5 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| USB_DN | F.Cu | 0.25 | `J1.A7 → y=6.7 → ne 0.2 → x=6.75 → se 0.2 → J1.B7` | Hai pad D- nối bằng chữ U phía bắc hàng pad, dưới thân connector. |
| USB_DP | F.Cu | 0.25 | `J1.B6 → y=8.7 → se 0.2 → x=6.25 → ne 0.2 → J1.A6` | Hai pad D+ nối bằng chữ U phía nam; hai chữ U lồng nhau thay cho cặp via. |
| USB_DN | F.Cu | 0.25 | `J1.B7 → U1.4 → U1.3` | D- thẳng xuống chân 4, đi tiếp dưới thân IC sang chân 3 (xuyên dòng): một đường thẳng. |
| USB_DP | F.Cu | 0.25 | `[5.45, 8.7] → sw 0.4 → U1.6 → U1.1` | D+ tách khỏi chữ U ở cuối nhánh xuống từ pad B6 (không vẽ đè lên nhánh đó, không gập ngược hướng): chéo 0.4 mm sang cột chân 6, xuống chân 6 rồi đi tiếp dưới thân IC sang chân 1. |
| CC2 | F.Cu | 0.25 | `J1.B5 → z:R2.1` | Thẳng ra khỏi pad, một đoạn chéo 0.9 mm sang trái nằm giữa khe 1.8 mm, rồi thẳng xuống pad điện trở theo trục pad. |
| CC1 | F.Cu | 0.25 | `J1.A5 → y=8.6 → se 0.26 → y=9.6 → se 0.18 → y=10.655 → se 0.22 → R1.1` | Rời pad 0.18 mm rồi lệch ngay 0.26 mm về E, vào giữa hành lang giữa track D- và nhánh VBUS (0.51 mm mỗi bên; đi thẳng dưới pad thì chạy cách D- 0.25 mm suốt 1.6 mm). Khi nhánh VBUS đã rẽ về E, lệch thêm 0.18 mm để đi dọc pad chân 4 của IC ESD ở khe 0.515 mm (trước 0.3 mm), rồi vát 45° và vào pad điện trở từ phía W theo trục pad (0.17 mm thẳng trước mép pad). Ba chỗ lệch nhỏ, mỗi chỗ một lý do: pad connector bước 0.5 mm, via VBUS, pad IC ESD. |
| VBUS | F.Cu | 0.4 | `J1.A9 → y=7.17 → w=0.25 → y=6.83 → ne 0.32 → w=0.4 → ne 0.835 → x=7.495 → se 0.835 → w=0.25 → se 0.32 → y=7.17 → w=0.4 → J1.A4` | Nối hai pad VBUS phía bắc hàng pad, dưới thân connector, giữa hai lỗ định vị. Rộng 0.4 mm; chỉ thắt còn 0.25 mm ở hai chỗ lách qua lỗ định vị (mỗi chỗ 0.79 mm: từ trong pad ra tới hết 0.45 mm đầu của đoạn chéo), để chỗ gập nằm cách mép pad 0.14 mm (không đoạn chéo nào lấn vào pad) mà đồng vẫn cách lỗ định vị 0.28 mm. Hai cổ thắt cộng lại 1.6 mm, dưới mức 2 mm mà quy tắc bề rộng net nguồn cho phép. Đoạn ngang ở y = 5.675: cách chữ U của đường dữ liệu bên dưới 0.5 mm. |
| VBUS | F.Cu | 0.4 | `J1.A4 → y=9.35 → se 0.4 → D1.1 → C1.1` | Nhánh VBUS ra phía E: xuống, vát 45°, rồi một đoạn thẳng qua pad TVS tới pad tụ bulk. |
| VBUS | F.Cu | 0.4 | `[8.65, 9.0] → via → s:6.0,9.95 → via → layer=F.Cu → U1.5` | Chân VBUS của IC ESD nằm giữa D+ và D-: không có đường cùng lớp, phải nhảy 3.0 mm qua B.Cu bằng hai via; via đầu nằm trên đoạn VBUS đi xuống, ngay dưới pad. |
| GND | via, không track | — | `U1.2 → y=12.25` | Chân GND của IC ESD: via nằm dưới thân IC, giữa pad GND (khe 0.13 mm) và pad VBUS (khe 0.23 mm), để trục giữa hai đường dữ liệu phía sau IC trống cho cặp D+/D- chụm lại. |
| GND | via, không track | — | `D1.2 → s 0.9` | Anode TVS xuống mặt GND. |
| GND | via, không track | — | `R2.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `R1.2 → s 0.975` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | via, không track | — | `C1.2 → s 1.05` | Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng track của net nguồn | Dòng ước lượng |
|---|---|
| 0.4 mm | 1.23 A |

GND không có track: dòng hồi đi qua vùng đổ đồng và via. Một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo cùng công thức; net GND mang dòng tải lớn hơn thế phải có thêm via ở chân linh kiện công suất.

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: VBUS ×1.34, CC1 ×1.19, CC2 ×1.08, USB_DP ×1.2, USB_DN ×1.32.

Cặp vi sai USB_DP/USB_DN: 7.98 mm / 8.8 mm, lệch 0.82 mm (1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm. Hai net đi cặp 1.0 mm = 11.4 % chiều dài, khe 0.25 mm (đoạn song song có khe ≤ 0.3 mm theo phép đo cặp vi sai của DRC KiCad, `refkit/diffpair.py`). DRC của KiCad 10.0.4 trên chính file này, luật dò khe 0–0.3 mm: không ghép cặp 7.7932 mm trên 8.7982 mm, skew -0.8193 mm (`pairs.json`).

## Điểm bị trừ và lý do chấp nhận

- **R_VIA** (−4): 0 via trên net tín hiệu, 2 via trên net nguồn.
- **R_DETOUR** (−0.14): net VBUS: track 16.5 mm so với cây ngắn nhất 12.3 mm (x1.34).
- **R_DETOUR** (−0.08): net USB_DN: track 8.8 mm so với cây ngắn nhất 6.6 mm (x1.32).

- Hai via trên VBUS cho chân 5 của USBLC6: chân này bị kẹp giữa hai đường dữ liệu.
- Cặp D+/D- không có đoạn nào đi cặp ngoài 1.0 mm ở hai pad kề nhau của connector: IC ESD đứng cách connector 2 mm, hai kênh của nó cách nhau 1.9 mm, và cặp kết thúc ngay ở đó.

## Chưa kiểm chứng

- Đồng F.Cu dưới thân connector USB-C (chữ U của D- và tuyến nối hai pad VBUS): chưa đối chiếu bản vẽ vùng cấm đồng của HRO TYPE-C-31-M-12.
- Topology T03 không có nơi nhận D+/D-: cặp dữ liệu kết thúc tại chân 1 và 3 của IC ESD.
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
