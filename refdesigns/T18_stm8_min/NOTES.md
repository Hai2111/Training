# T18 stm8_min — thiết kế tham chiếu

> STM8S003 tối thiểu: VCAP, VDD, NRST, SWIM

Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.

![hai lớp đồng](board.png)

## Kết quả

| Mục | Giá trị |
|---|---|
| Trạng thái | **PASS** |
| Điểm | tổng 100.0 · bố trí 100.0 · đi dây 100.0 |
| Board | 20.5 x 11.6 mm = 237.8 mm² (dataset gợi ý 225 mm²; tổng courtyard 127.3 mm²) |
| Track / via | 24 đoạn, 54.7 mm / 2 via ({'gnd': 2}) |
| Giao cắt ratsnest / HPWL | 1 / 71.7 mm |
| Hình học từng net (`refkit/geometry.py`) | 0 lỗi chặn (off_angle 0, sliver 0, retrace 0, acute_bend 0, off_centre 0, loose_end 0, via_on_pad 0); mục chỉ để xem xét: không có |
| DRC native | KiCad 10.0.4: 0 lỗi, 0 chưa nối, 0 cảnh báo  |
| DRC thuộc đúng file này | có (SHA256 `a565cc8a0cacb01a…`, chạy 2026-12-02T05:35:04Z) |

## Bố trí (do người viết quyết định, công cụ chỉ đặt)

Board: 238 mm2 (gợi ý 225). Nguồn vào cạnh W vì VSS/VCAP/VDD (chân 7-8-9) nằm ở cột trái của TSSOP; SWIM ra cạnh E vì PD1 (chân 18) ở cột phải.

| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |
|---|---|---|---|---|
| U1 | STM8S003F3 STM8S003F3P6 | 10.4, 5.7 | 0° | Chân 1 ở góc trên trái. Cột trái (NRST, VSS, VCAP, VDD) quay về header nguồn, cột phải (SWIM) quay về header nạp. |
| C1 | C_0603 1u | 5.65, 6.7 | 90° | Tụ VCAP đặt dọc ngay trước chân 7-8: pad 1 ngang chân VCAP (khe 0.68 mm), pad GND ngang chân VSS. Vòng VCAP-tụ-VSS chỉ gồm hai đoạn track ~1.5 mm. Tham chiếu TLDR STM8S003: 2.68 mm. |
| C2 | C_0603 100n | 5.65, 9.7 | -90° | Tụ 100n của VDD ngay dưới C1, pad 1 quay lên phía chân 9 (khe 0.74 mm; tham chiếu 1.34). Đường +5V từ header đi qua pad này trước khi vào chân VDD. |
| R1 | R_0603 10k | 5.05, 3.8 | 0° | R kéo NRST: pad 2 quay về chân 4 (khe 0.58 mm), nằm phía trên C1 để không chắn ba đường thoát của chân 7-8-9. |
| J1 | HDR_2 5V | 1.9, 8.925 | 180° | Cạnh W, xoay 180° để +5V (chân 1) ở dưới cùng tung độ với pad 1 của C2, GND ở trên gần pad GND của C1. |
| J2 | HDR_4 SWIM | 18.6, 9.6 | 180° | Cạnh E, xoay 180°: từ trên xuống là GND, NRST, SWIM, +5V. NRST đến từ phía trên chip, +5V đến từ phía dưới chip nên không net nào bắt chéo. |

## Vệ tinh so với ngưỡng có căn cứ ngoài

| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |
|---|---|---|---|---|---|
| C1 | decoupling | U1.8 | 0.68 mm | 1.5 / 3.0 mm | 1.95 mm |
| C2 | decoupling | U1.9 | 0.74 mm | 1.5 / 3.0 mm | 2.28 mm |
| R1 | other | U1.4 | 0.58 mm | 3.0 / 6.0 mm |  |

Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`.

## Đi dây (từng tuyến do người viết chọn; không autorouter)

| Net | Lớp | Rộng | Tuyến | Vì sao |
|---|---|---|---|---|
| +5V | F.Cu | 0.5 | `J1.1 → C2.1` | Nguồn vào thẳng tới pad tụ 100n. |
| +5V | F.Cu | 0.3 | `U1.9 → x=6.6 → w=0.4 → d:C2.1` | Cổ 0.9 mm rộng 0.3 mm tại pad TSSOP (cao 0.4 mm), sau đó mở ra 0.4 mm; chéo 45° để giữ 0.21 mm với pad VCAP của C1. |
| +5V | F.Cu | 0.4 | `[4.225, 8.925] → R1.1` | Nhánh lên R kéo NRST, đi ngoài hai tụ, thẳng trục pad 1 của R. |
| +5V | F.Cu | 0.4 | `C2.1 → se 0.675 → x=J2.1` | +5V sang header SWIM đi vòng dưới chip (cách hàng pad dưới 0.53 mm), lấy từ pad tụ chứ không từ chân IC. 0.4 mm là bề rộng lớn nhất lọt giữa hai pad của C2. |
| VCAP | F.Cu | 0.25 | `U1.8 → s:C1.1` | 1.9 mm, không nhánh, không via: net nhạy của regulator nội 1.8 V. |
| GND | F.Cu | 0.25 | `U1.7 → x=6.4 → d:C1.2` | VSS về thẳng pad GND của tụ VCAP. |
| GND | F.Cu | 0.3 | `U1.7 → x=9.2 → via` | Via GND dưới thân chip: VSS xuống mặt B.Cu ngay tại chân. |
| GND | F.Cu | 0.4 | `C2.2 → x=6.65 → via` | Via hồi của tụ 100n. |
| NRST | F.Cu | 0.25 | `U1.4 → x=6.65 → d:R1.2` | Chân 4 sang R kéo, 1.5 mm. |
| NRST | F.Cu | 0.25 | `U1.4 → x=8.6 → ne 0.3 → y=2.1 → ne 0.3 → s:J2.3` | NRST sang header nạp: chui dưới thân TSSOP (khe giữa hai cột pad 4.25 mm), ra ở đầu trên chip rồi chạy dọc cạnh N. Không via; cách xa SWIM và các chân PWM bên phải. |
| SWIM | F.Cu | 0.25 | `U1.18 → x=14.3 → d:J2.2` | Ra khỏi hàng pad 0.7 mm rồi mới gập 45° xuống chân 2 của header. |
| GND | zone F.Cu, B.Cu | — | toàn board | GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu không có track tín hiệu nên là mặt hồi liền. Nối đặc để pad nhỏ không bị thermal thiếu nan. |

## Kiểm tra vật lý

Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:

| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |
|---|---|
| 0.25 mm | 0.88 A |
| 0.3 mm | 1.00 A |
| 0.4 mm | 1.23 A |
| 0.5 mm | 1.45 A |

Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: +5V ×1.09, VCAP ×1.03, NRST ×1.3, SWIM ×1.07.

## Điểm bị trừ và lý do chấp nhận

- **R_DETOUR** (−0.01): net NRST: track 16.9 mm so với cây ngắn nhất 13.0 mm (x1.30).

- NRST dài 16.9 mm (×1.30): chân NRST ở cột trái còn header nạp ở cạnh phải; đi dưới thân chip là đường ngắn nhất không cần via.

## Chưa kiểm chứng

- Track NRST chạy dưới thân TSSOP-20 và via GND dưới thân: hợp lệ về DRC; chưa kiểm nhiễu ghép vào NRST (net reset có R kéo 10k, không có tụ trong topology).
- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.
- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.
- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.
- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất.
