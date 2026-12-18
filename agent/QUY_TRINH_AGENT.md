# Quy trình cho agent: layout một board 2 lớp theo sổ luật

Hai đường:

- **A. Board thật** (bất kỳ, đã có footprint và net): bước 1–10 dưới đây.
- **B. Bài trong dataset (T01–T59) hoặc biến thể của nó:** viết `plan.json`, biên dịch bằng `refkit.plan`, áp sổ luật bằng
  `refkit.rulebook`; xem `refkit/HAND_LAYOUT.md` mục "Vòng làm việc". Tiêu chí đạt như bước 9.

Quy ước trong file này: `KPY` = `"C:\Program Files\KiCad\10.0\bin\python.exe"`; `run.cmd` = `pcbops_kit\run.cmd`; mọi lệnh chạy từ gốc
repo. Làm trên bản sao; mỗi bước ghi ra file mới (`b1_placed.kicad_pcb`, `b2_signals.kicad_pcb`, ...) để quay lại được.

## Luật dừng chung

Dừng và hỏi người khi:

- thiếu tham số bắt buộc (bước 1);
- một phép kiểm vẫn không đạt sau 3 vòng sửa;
- hai luật chạm nhau và cả hai phương án đều không đạt: tra datasheet / bố trí mẫu của đúng IC trước, rồi mới hỏi (H27); không tự nới luật;
- phải đổi thứ người dùng đã cố định: vị trí connector, kích thước board, linh kiện, sơ đồ;
- điểm dừng bắt buộc: sau bước 5 (bố trí) và trước khi giao (bước 10).

## 1. Tham số board

Điền `board_params.json` theo `agent/board_params.template.json` (ví dụ đã điền: `agent/board_params.vi_du_T53.json`).

- **Bắt buộc, thiếu thì hỏi:** xưởng và năng lực (clearance, via, khe pad); số lớp, độ dày, độ dày đồng; dòng của từng net nguồn và
  nhánh lớn (lấy từ tải thật: datasheet IC, định mức connector, không lấy từ bề rộng track có sẵn); cặp vi sai và trở kháng nếu có;
  kích thước board, connector và lỗ bắt vít cố định.
- **Có mặc định, dùng và ghi là giả định:** trace mồi 0,25 mm; tăng nhiệt 10 °C; via 0,6/0,3 mm; các câu còn chờ chủ repo theo bảng
  trong `agent/BAT_DAU_O_DAY.md`.

Đạt: mọi mục bắt buộc có giá trị và nguồn.

## 2. Nhận board, chọn tham chiếu

- Board có footprint và net (KiCad: Update PCB from Schematic), Edge.Cuts kín.
- `python -m refkit.pick board.kicad_pcb` → mỗi khối của board ứng với bài tham chiếu nào, khối nào không có tham chiếu.
- Với mỗi khối có tham chiếu: đọc `refdesigns_rulebook/<bài>/NOTES.md` và `plan.json` (vị trí tương đối, góc xoay, đường tâm và
  trường `why`). Khối không có tham chiếu: đọc mục layout trong datasheet / tài liệu EVM của đúng IC, ghi nguồn.

Đạt: mỗi khối có một tham chiếu hoặc một nguồn datasheet.

## 3. Cơ khí và vùng cấm (H03, H13, H37)

- Đặt trước: connector ra mép, lỗ bắt vít, linh kiện người dùng cố định.
- Vùng cấm: anten (theo hướng dẫn của module), dưới cảm biến MEMS và cảm biến ẩm (H37): thêm rule area trong KiCad, cấm
  track / via / zone theo lớp.

Đạt: mọi mục cố định đúng toạ độ người dùng cho.

## 4. Bố trí (H01, H02, H04, H30)

Thứ tự đặt:

1. vòng nóng của bộ nguồn xung: tụ vào sát cặp chân VIN–GND, diode và cuộn cảm theo bố trí mẫu của IC (H30);
2. IC chính và tụ decoupling sát chân nguồn của nó;
3. bảo vệ (TVS, ESD) sát connector, trên đường đi vào (H18);
4. phần còn lại theo luồng tín hiệu; linh kiện vệ tinh quanh đúng chân của nó.

Thu nhỏ tới khi mọi track giữa hai linh kiện vừa đủ khe gia công và khoảng cách tới nguồn nhiễu thì dừng (H02).

Lệnh:

```
KPY agent/tools/place_from_json.py b0.kicad_pcb placement.json b1_placed.kicad_pcb
run.cmd check --pcb b1_placed.kicad_pcb
python -m refkit.gaps b1_placed.kicad_pcb --lanes --png lanes.png
```

`placement.json`: `{"U1": {"at": [x, y], "rot": 90, "side": "F"}, ...}` — toạ độ tuyệt đối của KiCad (mm), là tâm footprint.
Ở bước này DRC báo "chưa nối" là bình thường; courtyard chồng nhau là lỗi.

Đạt: 0 courtyard chồng nhau, 0 footprint ra ngoài Edge.Cuts; mọi hành lang mà một net phải đi qua có khe xanh đủ số track
(khe đỏ là tường: nới linh kiện ngay ở bước này).

## 5. ĐIỂM DỪNG: người duyệt bố trí

Gửi người dùng: ảnh `lanes.png` và ảnh cả board (`python -m refkit.geometry b1_placed.kicad_pcb --overview placed.png`), bảng khối →
tham chiếu, các giả định. Chờ duyệt rồi mới đi dây.

## 6. Đi dây tín hiệu (H05–H13)

Thứ tự: cặp vi sai → clock và net nhạy → bus → còn lại. Giữ một lớp khi có thể (H09); xa nguồn nhiễu ít nhất khe đã chọn (H11).

- In toạ độ pad: `KPY agent/tools/pads.py b1_placed.kicad_pcb U1 C3`.
- Net thường: pcbops `power.routes` với `"amps": 0` (chỉ vẽ trace mồi, không pour). Cú pháp đường tâm: `"J1.3"` tâm pad,
  `"z:U1.5"` vào pad đúng trục, `[x, y]` điểm tuyệt đối, `"x=…"` / `"y=…"`, `"ne 0.5"` đoạn chéo 45°, `"via"` đổi lớp.
  Đầy đủ ở đầu `pcbops_kit/pcbops/route_lang.py`. Ví dụ chạy được: `agent/examples/T41_route_signals/`.
- Cặp vi sai: pcbops `pairs` (một đường tâm, width/gap từ tham số hoặc `run.cmd impedance`), rồi `match`.
- Tool vẽ đúng như viết, không tự tránh vật cản: sau mỗi khối chạy

```
run.cmd run spec.json                      (DRC của KiCad trong tóm tắt)
python -m refkit.geometry b2.kicad_pcb     (exit 0: không đi giữa pad hẹp, không luồn bụng, vào pad đúng trục, không mẩu ngắn)
python -m refkit.gaps b2.kicad_pcb         (exit 0: không chỗ chặn giữa hai pad khác linh kiện)
```

Đạt: DRC 0 lỗi; "chưa nối" chỉ còn ở net nguồn và GND chưa làm; geometry và gaps exit 0.

## 7. Nguồn (H14–H19, H30–H35)

- Trace mồi một bề rộng, đi xuyên qua pad theo thứ tự nguồn vào → TVS → tụ → chân tải, không nhánh cụt vào tụ hay TVS (H18).
- pcbops `power`: `nets` (dòng cả net), `branches` (nhánh nhỏ hơn trục, 1B), `entries` (lối vào pad), `routes` (trace mồi có `amps`).
  Tool đổ pour rộng w theo dòng, viết luật khe w, kiểm via đổi lớp (H19).
- Bộ nguồn xung: thêm mục `smps` (pad vòng nóng theo thứ tự, net SW, cuộn cảm, net yên, FB, tụ boot).
- LDO: VIN → tụ vào → chân VIN; chân VOUT → tụ ra → tải; nhánh kéo lên của EN/SST lấy sau tụ vào (H35).

Đạt: không pour thắt (dòng `!` kèm vật cản: dời vật cản, khai `entries` hay `branches`); không cảnh báo via; `smps` đạt; **soát
bằng mắt** từng net nguồn dài (ảnh `refkit.geometry --net <NET> --png`) ở mọi chỗ có vật cản gần pour, vì phép đo thắt theo diện tích
có thể bỏ sót chỗ khoét ngắn.

## 8. GND (H20–H24)

- Pad GND không đi trace: via cạnh pad (1–2 via) + zone (H20, H21).
- pcbops `planes` (zone GND hai lớp) và `stitch` (via cạnh pad, hàng via bọc net khai báo, lưới đều).
- `python -m refkit.ground b4.kicad_pcb --house`; pad nào không đặt được via thì `--spots REF.PAD` xem chỗ còn trống.

Đạt: không track GND, mọi pad GND trên đồng đổ, đồng đổ phủ kín via GND; pad GND không có via trong 1 mm thì ghi lý do.

## 9. Kiểm cuối (tiêu chí giao)

| Phép kiểm | Lệnh | Đạt |
|---|---|---|
| DRC của KiCad | `run.cmd check --pcb final.kicad_pcb` | 0 lỗi, 0 chưa nối |
| Hình học | `python -m refkit.geometry final.kicad_pcb` | exit 0 |
| Khe giữa pad | `python -m refkit.gaps final.kicad_pcb` | exit 0 |
| Nối đất | `python -m refkit.ground final.kicad_pcb --house` | exit 0, hoặc ngoại lệ có lý do |
| Nguồn | tóm tắt của pcbops | không pour thắt, không cảnh báo via, không chạc 90°, một bề rộng trace mồi |
| Nguồn xung | mục `smps` | mọi bộ nguồn đạt |
| Cặp vi sai | `python -m refkit.diffpair final.kicad_pcb --kicad` | khe đều, lệch ≤ dung sai |
| Soát bằng mắt | `python -m refkit.geometry final.kicad_pcb --sheet nets.png` | không thấy chỗ thắt, nhánh cụt, đường vòng vô lý |

## 10. Giao và báo cáo

Gửi người dùng (điểm dừng bắt buộc): file board, ảnh `nets.png`, bảng kiểm bước 9, tham số đã dùng, mọi giả định (dòng, xưởng, mặc định
của câu còn chờ), mọi ngoại lệ kèm lý do, phần chưa làm được.

## Ghép tham số board vào spec của pcbops

| `board_params.json` | spec pcbops |
|---|---|
| `fab` | `fab` |
| `seed_width_mm`, `rise_c`, `copper_um` | `power.seed_width`, `power.rise_c`, `power.copper_um` |
| `power.nets.<net>.amps` | `power.nets.<net>` |
| `power.branches` | `power.branches` |
| `smps` | `smps` |
| `diff_pairs`, `stackup_for_impedance` | `pairs[]` (cộng đường tâm do agent viết), `stackup` |
| `sensitive_nets` | `smps.quiet_nets`, khe khi viết đường tâm (H11) |
