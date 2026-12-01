# Quy tắc placement — Training STM8 RGB USB-C V2 (hiệu chỉnh sau trial routing)

**Trạng thái bằng chứng:** Các số liệu trial 2026-11-15 ở cuối file là lịch sử. Bản PCB hiện tại đã sửa 32 đoạn trace thiếu bề rộng và giảm lỗi clearance từ 19 xuống 8; KiCad 10.0.4 vẫn báo 2 cảnh báo silk. Xem [review hiện tại](reviews/REVIEW_2026-11-17-layout.md). Các dấu `Code ✔` vẫn chưa được xác minh bằng source placer trong repo này.

Nguồn: quy chuẩn trong `D:\ota`:
- `HoofVision_layout_techniques.md` (§1–§3, §9, §10)
- `agent_workspaces/shared/RULES.md` (gate, verify, owner baseline)
- `codex/reviews/OTA_PLACEMENT_CONSTRAINT_MODEL_2026-11-15.md`
- `codex/reviews/REFDESIGN_PLACEMENT_STUDY_2026-11-15.md`
- `phase1/docs/G1_TO_LAYOUT_ENGINEERING_DELEGATION_2026-11-14.md`

Cộng thêm các quy tắc owner chốt trong chat ngày 2026-11-15.

Mỗi quy tắc có mã để script và báo cáo tham chiếu.
- **H** = cứng: vi phạm thì loại phương án.
- **S** = mềm: chỉ trừ điểm.
- **O** = owner phải xác nhận.
- Cột "Code" ghi trạng thái trong placer: ✔ đã cài, ◐ một phần, ✗ chưa.

## 1. Quy trình (process)

| Mã | Quy tắc | Loại | Code |
|---|---|---|---|
| P1 | Chỉ một file layout chính được sửa. Thử nghiệm ghi ra file mới, không ghi đè baseline. | H | ✔ |
| P2 | Đọc trạng thái trước khi sửa (DRC mới nhất, HANDOFF). Checkpoint trước mỗi bước, không ghi đè checkpoint cũ. | H | ◐ (ghi file mới) |
| P3 | Không tự ý đổi thiết kế: không đổi net, footprint, kích thước board hay thứ tự chân connector khi owner chưa đồng ý. Nếu không đặt được thì báo refdes đang chặn. | H | ✔ |
| P4 | Bản owner sửa tay luôn thắng. File trên máy đổi ngoài phiên thì giữ nguyên, không ghi đè (kiểm tra mtime trước khi ghi). | H | ✔ |
| P5 | Sau mỗi bước, ghi lại vào HANDOFF/RESULTS: số liệu trước/sau và bảng linh kiện đã dời. | H | ✔ |
| P6 | Không tự kết luận "sạch DRC" từ checker cục bộ. Phải có `kicad-cli pcb drc --schematic-parity --severity-all`. Chưa chạy thì ghi **DRC NOT RUN**. | H | ✔ (ghi rõ) |
| P7 | Không tự PASS gate, không xuất Gerber, BOM hay CPL. | H | ✔ |

## 2. Thứ tự đặt (bậc)

| Mã | Quy tắc | Loại | Code |
|---|---|---|---|
| T1 | Bậc 1 là cơ khí: connector, nút, anten, lỗ bắt vít, vùng cấm. Cố định trước mọi linh kiện thụ động. | H | ✔ |
| T2 | Bậc 2 là MCU/CPU. Đặt cùng lượt với tụ bypass, VCAP/V3 và mạch reset của nó. | H | ✔ |
| T3 | Bậc 3 là IC ngoại vi, khối nguồn và linh kiện bảo vệ. Mỗi IC kèm cụm vệ tinh riêng (đảo chức năng). | H | ✔ |
| T4 | Bậc 4 là vệ tinh: tụ, điện trở kéo, điện trở nối tiếp. Đặt sát **đúng pad** chúng phục vụ (gán một-một), rồi nới dần ra theo thứ tự ưu tiên. | H | ✔ |
| T5 | **Giữ chỗ cho vệ tinh trước**: khi đặt IC, chừa một ô nhỏ ngay cạnh từng pad có vệ tinh. IC khác không được chiếm ô đó. | H | ✔ |
| T6 | Bậc dưới được phản hồi ngược một lần: dời/xoay IC nếu điểm tốt hơn rõ (tinh chỉnh theo nhóm). | S | ✔ |

## 3. Cơ khí và connector

| Mã | Quy tắc | Loại | Code |
|---|---|---|---|
| M1 | Miệng cắm connector quay **ra mép board** (cắm ngang) hoặc **lên trên** (cắm đứng). Kiểm tra trên cạnh Fab hoặc thân footprint, không suy từ vị trí pad. | H | ✔ (J1) |
| M2 | Trước miệng cắm không có linh kiện cao hay courtyard nào chặn. Phần nhô ra ngoài board chỉ cho phép ở phía miệng cắm. | H | ◐ |
| M3 | Courtyard của lỗ bắt vít không chạm connector. | H | ✗ (board này không có lỗ) |
| M4 | **Thứ tự chân connector cố định**, trừ khi owner đánh dấu đổi được. STM8: **J2 (R/G/B) và J4 (UART)** đổi được. **J3 (SWIM) cố định** để khớp adapter nạp. | H/O | ✔ |
| M5 | Vùng cấm anten: không đồng, không linh kiện, không test pad. | H | n/a (STM8) |

## 4. Nguồn

| Mã | Quy tắc | Loại | Code |
|---|---|---|---|
| E1 | **Theo topology nguồn thực:** V2 KHÔNG có fuse F1; D1 TVS là nhánh **song song** từ `+5V` xuống GND, không phải linh kiện nối tiếp trước C5. Đặt TVS/đường dòng xung và C5 gần cổng, kiểm tra mạch nguồn VBUS→MCU/CH340/RGB theo dòng và return; không có luật dây nguồn một chiều hình học. | H (topology), S (thứ tự hình học) | Chưa xác minh code; audit TR03/TR04 |
| E2 | TVS sát vùng VBUS cổng và đường dòng xung GND ngắn; **4 mm không phải quy định phổ quát**. Nếu mạch có fuse, fuse phải đặt *nối tiếp* đường nguồn đúng chức năng; nếu không có, cảnh báo bảo vệ quá dòng để owner duyệt. | CONDITIONAL | Chưa xác minh code / D1 MPN TBD |
| E3 | Mỗi bộ ổn áp (LDO, hoặc ổn áp nội như V3/VCAP) có tụ vào/ra sát chân. Tụ của ổn áp nội ưu tiên sát chân hơn tụ VDD. | H | ✔ (thứ tự đặt C4, C2 trước) |
| E4 | **Tụ bypass phải có loop power-pin → cap power-pad → cap GND-pad → ground return ngắn/ít inductance.** Không ép pad GND ở xa IC hoặc dùng điều kiện góc từ tâm footprint để PASS/FAIL; kiểm tra theo pad và plane. | CONDITIONAL | Chưa xác minh code; cần bỏ constraint góc cứng |
| E5 | Dây nguồn không chui dưới IC. Trục nguồn đi vòng theo chu vi khi có thể. | S | ✗ (giai đoạn route) |

## 5. Tín hiệu và vùng

| Mã | Quy tắc | Loại | Code |
|---|---|---|---|
| S1 | Đảo chức năng gom quanh IC tiêu thụ tín hiệu. Không xếp linh kiện thụ động thành hàng chung chung. Không lấp hành lang trung tâm chỉ để board trông đầy. | S | ✔ (thông qua vệ tinh) |
| S2 | Giữ trước **hành lang route** (corridor) cho các bus quan trọng (USB, SDIO, MDI): không có linh kiện lạ nằm trong hành lang. | H | ◐ (USB: trọng số ×3) |
| S3 | USB-C A6/B6 D+ và A7/B7 D− phải nối đúng polarity theo footprint; **không bắt buộc đúng 1 via để crossover**. Ưu tiên routing USB D± gọn, ít layer changes, GND reference liên tục, và ràng buộc theo PHY CH340C Full Speed. | H (net mapping), CONDITIONAL (geometry) | Chưa xác minh code; USB DP/DM mỗi net 2 via ở baseline |
| S4 | Thạch anh và tụ tải là một cụm, sát chân IC, không via, không dây khác chạy qua. | H | n/a (STM8 dùng HSI) |
| S5 | **Phân loại điện trở theo mục đích:** source-termination trên đường số dài thường đặt gần driver; **MOSFET gate resistor R4/R5/R6 nên bố trí gần gate Q1/Q2/Q3** để giảm đoạn đường gate chưa giảm chấn và hạn chế nhiễu/rung. Không ép mọi series-R gần MCU hoặc khóa góc 45° nếu làm route tệ hơn. | CONDITIONAL | Cần sửa thuật toán: hiện R5→Q2 21.92 mm, R6→Q3 14.59 mm |
| S6 | Ít bắt chéo ratsnest. Không có ratsnest đi xuyên thân IC. Không trace luồn giữa hai pad của 0603/0402. | S | ✔ (C, H) / ✗ (khe 0603: lúc route) |
| S7 | Linh kiện cùng loại cùng hướng, cực tính dễ đọc, chừa chỗ cho silkscreen (cỡ chữ ≥ 0,8 mm). | S | ✗ |

## 6. Chấp nhận một bản placement

1. Ảnh render có số liệu: chiều dài ratsnest tín hiệu, số bắt chéo, số lần xuyên thân, chồng courtyard = 0, khoảng cách vệ tinh tới pad đích, số vệ tinh sai góc = 0.
2. **Bảng mọi linh kiện đã dời hoặc xoay**, ghi lý do theo mã quy tắc.
3. Danh sách quy tắc **O** cần owner xác nhận.
4. DRC native kèm parity do owner chạy, hoặc ghi **DRC NOT RUN**.
5. Định dạng file KiCad 10: giữ CRLF, net theo tên. Góc pad và text là góc tuyệt đối nên cập nhật theo góc xoay mới. Số đúng 4 chữ số thập phân. Đếm ngoặc `(` = `)` và số footprint trước/sau.


## Đối chiếu trạng thái sau khi thử routing (2026-11-15)

- PCB hiện tại đã route: **24 footprints, 237 segments, 18 vias**, B.Cu zone net `/GND` (chưa có polygon fill lưu). Không phải placement-only.
- `/GATE_G` 21.92mm / 2 vias và `/GATE_B` 14.59mm chứng minh policy đặt series-R gần nguồn tín hiệu cho **mọi loại điện trở** là chưa hợp lý. Cần thay bằng rule nhận biết gate-R và ghép vệ tinh theo đúng pad MOSFET.
- `/LED_B` 16.63mm do Q3 ở phía phải trong khi pin B J2 nằm bên trái. Sửa placement theo **drain output-to-J2 actual pin mapping**, không chỉ làm ngắn ratsnest signal đầu vào.
- CH340C U2 (10,15) → USB/STM8: đánh giá lại floorplan/rotation để giảm các via/trace khi giữ J1,J3,J4 anchored. C1/C2 của CH340C và C3/C4 của STM8 không cần dời nếu không cải thiện đường return.
- **32 segments <0.2mm**, source có cấu hình global minimum 0.2mm. Netclass Power 0.4mm là bề rộng routing mặc định, **không tự động là hard min**. Xem KiCad 10 PCB docs.
- **Mọi dấu “Code ✔” ở trên là trạng thái cũ chưa được chứng thực** vì không có source placer/CI ở repo này. Không dùng chúng để công bố placement engine đã PASS.
- Validation: `kicad-cli pcb drc ... --refill-zones --schematic-parity --severity-all --all-track-errors`; nếu chưa chạy ghi `DRC NOT RUN`.
