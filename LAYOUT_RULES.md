# Quy tắc sắp xếp linh kiện (placement): chuẩn dùng cho placer phân bậc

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
| E1 | Đường nguồn đi theo **một chiều**: nguồn vào → fuse/ESD → tụ bulk → trục nguồn → decoupling → bypass → chân tải. Không vòng ngược. | H | ✔ (F1 sát VBUS, C5 sát F1, tải xa J1 hơn C5) |
| E2 | Fuse/ESD đặt **ngay sau** chân nguồn của connector (pad VBUS cách pad fuse ≤ 4 mm). | H | ✔ |
| E3 | Mỗi bộ ổn áp (LDO, hoặc ổn áp nội như V3/VCAP) có tụ vào/ra sát chân. Tụ của ổn áp nội ưu tiên sát chân hơn tụ VDD. | H | ✔ (thứ tự đặt C4, C2 trước) |
| E4 | Hướng tụ bypass: chân nguồn IC → pad tải của tụ → thân tụ → pad GND quay về phía via GND. Cài bằng: \|góc(tâm→pad nối, tâm→pad đích)\| < 90° và pad GND xa IC hơn pad nối. | H | ✔ |
| E5 | Dây nguồn không chui dưới IC. Trục nguồn đi vòng theo chu vi khi có thể. | S | ✗ (giai đoạn route) |

## 5. Tín hiệu và vùng

| Mã | Quy tắc | Loại | Code |
|---|---|---|---|
| S1 | Đảo chức năng gom quanh IC tiêu thụ tín hiệu. Không xếp linh kiện thụ động thành hàng chung chung. Không lấp hành lang trung tâm chỉ để board trông đầy. | S | ✔ (thông qua vệ tinh) |
| S2 | Giữ trước **hành lang route** (corridor) cho các bus quan trọng (USB, SDIO, MDI): không có linh kiện lạ nằm trong hành lang. | H | ◐ (USB: trọng số ×3) |
| S3 | USB: cặp D± ngắn, song song, đi thẳng tới chân PHY. Chỗ chéo bắt buộc A6/B6–A7/B7 của USB-C nối bằng một via sát connector, không tính vào điểm bắt chéo. | H | ✔ |
| S4 | Thạch anh và tụ tải là một cụm, sát chân IC, không via, không dây khác chạy qua. | H | n/a (STM8 dùng HSI) |
| S5 | Điện trở nối tiếp đặt **ở phía nguồn tín hiệu**, trục lệch dưới 45° so với đường nối hai pad đích. | S | ✔ |
| S6 | Ít bắt chéo ratsnest. Không có ratsnest đi xuyên thân IC. Không trace luồn giữa hai pad của 0603/0402. | S | ✔ (C, H) / ✗ (khe 0603: lúc route) |
| S7 | Linh kiện cùng loại cùng hướng, cực tính dễ đọc, chừa chỗ cho silkscreen (cỡ chữ ≥ 0,8 mm). | S | ✗ |

## 6. Chấp nhận một bản placement

1. Ảnh render có số liệu: chiều dài ratsnest tín hiệu, số bắt chéo, số lần xuyên thân, chồng courtyard = 0, khoảng cách vệ tinh tới pad đích, số vệ tinh sai góc = 0.
2. **Bảng mọi linh kiện đã dời hoặc xoay**, ghi lý do theo mã quy tắc.
3. Danh sách quy tắc **O** cần owner xác nhận.
4. DRC native kèm parity do owner chạy, hoặc ghi **DRC NOT RUN**.
5. Định dạng file KiCad 10: giữ CRLF, net theo tên. Góc pad và text là góc tuyệt đối nên cập nhật theo góc xoay mới. Số đúng 4 chữ số thập phân. Đếm ngoặc `(` = `)` và số footprint trước/sau.
