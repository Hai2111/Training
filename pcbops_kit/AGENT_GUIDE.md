# Hướng dẫn cho agent dùng pcbops

## 1. Chia việc

| Việc | Agent quyết định (ít token) | Tool làm (lặp lại, hình học) |
|---|---|---|
| Plane GND | lớp, solid hay thermal | zone phủ theo Edge.Cuts, priority 0; giữ zone GND đã có |
| Plane nguồn chia vùng | đa giác vùng, net, lớp | zone; báo `anchors: 0` nếu vùng chưa có via/pad cùng net (sẽ thành đảo đồng) |
| Route nguồn | dòng của net / nhánh, đường tâm trace mồi nếu chưa vẽ | trace mồi một bề rộng, pour rộng w (IPC-2221) bám track, lối vào pad rộng bằng pad, luật khe = w (miễn zone GND và pad của linh kiện mà net chạm), dời via GND nằm trong khe w nếu được phép |
| Cặp vi sai | hành lang (danh sách điểm đường tâm, bội số 45°), width/gap (hoặc lệnh `impedance`) | vát góc 90°, hai track song song khe không đổi, đuôi ra/vào pad thẳng trục và **tự hẹp lại** bằng pad, chọn bên P/N, kiểm khe; **xung đột thì không ghi gì và hoàn lại track cũ** |
| Bù chiều dài | nhóm net, dung sai, (hai pad đầu/cuối nếu net có nhánh) | đo theo **đường đi** giữa hai pad (bỏ nhánh cụt), meander chữ nhật vát 45° chỉ trên đoạn thuộc đường đi, trượt dọc đoạn tìm chỗ trống, hạ biên độ khi vướng; **nhóm không đạt thì hoàn lại** |
| Đổ via GND | bước lưới, net cần bọc, via tay | via cạnh pad GND chưa có via, hàng via bọc pour và net được khai, lưới đều; ngoài courtyard và vùng cấm, cách mép mọi pad ≥ `via_pad_edge`; via tay bị từ chối thì nói lý do |
| Nguồn xung (chỉ đo) | pad của vòng nóng theo thứ tự, net SW, cuộn cảm, net yên, chân FB / điện trở trên / điểm cảm biến, tụ boot | vòng nóng có khép bằng đồng một lớp không, diện tích đa giác nối tâm pad, via và đồng ngoài pad của nút SW, khe net yên tới SW (mặc định = w của pour SW), net yên chồng SW ở lớp kia hay dưới cuộn cảm, FB Kelvin, khoảng tụ boot; **không sửa board** |
| Footprint bước nhỏ | khả năng pad – pad của xưởng (`fab.pad_gap`) | tự thêm luật `PAD_GAP_<ref>` cho cặp pad của chính footprint có khe nhỏ hơn `fab.clearance` (LGA, QFN); khe dưới `fab.pad_gap` thì cảnh báo; track, via, zone vẫn giữ `fab.clearance` |
| Kiểm | đọc tóm tắt, quyết định sửa gì | DRC KiCad (kèm vài mục "chưa nối"), bề rộng track, chạc 90°, pour bị thắt kèm **vật cản**, chiều dài, trở kháng ước tính |

Agent vẫn quyết định: xếp linh kiện, chọn hành lang và đường tâm của từng net, và cách xử lý khi tool báo không làm được. Tín hiệu thường vẽ bằng `power.routes` với `"amps": 0` (tool vẽ đúng đường tâm, không tự tìm đường).

## 2. Quy trình

1. Viết `spec.json` cạnh board (đường dẫn tương đối tính từ thư mục của spec). Không khai `out` thì kết quả ghi vào
   `<pcb>.ops.kicad_pcb`; `out` trùng `pcb` bị từ chối trừ khi khai `"overwrite": true`.
   Tool kiểm spec trước khi chạy: giá trị ngoài miền (dòng âm, `grid` = 0, `pitch` = 0…), net bắt buộc không có, `from`/`to` của cặp
   không đúng net → lỗi mã 1; khoá lạ (gõ nhầm), net/pad tham chiếu không có, `zdiff` mà thiếu `stackup` → dòng `! cảnh báo` (mã 2).
2. `run.cmd run spec.json`. Đọc dòng cuối `KẾT QUẢ`. Mã thoát 0 là xong.
3. Mỗi dòng `!` là một việc. Sửa **spec** (hoặc board), chạy lại. Tool luôn đọc lại `pcb` gốc nên chạy lại không chồng kết quả.
4. Cần chi tiết: `<out>.ops.json` (cả báo cáo), `<out>.drc.json` (DRC của KiCad), hoặc `--json`.

## 3. Spec — mọi khoá

```json
{
 "pcb": "in.kicad_pcb", "out": "out/board.kicad_pcb", "overwrite": false, "ground": "GND",
 "fab": {"clearance": 0.2, "via": [0.6, 0.3], "via_pad_edge": 0.30, "edge": 0.3, "min_thickness": 0.2, "pad_gap": 0.15},
 "stackup": {"height": 0.2, "er": 4.3, "copper_um": 35},

 "planes": {"layers": ["F.Cu", "B.Cu"], "pad_connection": "solid",
            "regions": [{"net": "+3V3", "layer": "B.Cu", "polygon": [[5, 25], [12, 25], [12, 31], [5, 31]], "priority": 5}]},

 "power": {"seed_width": 0.25, "rise_c": 10, "copper_um": 35,
           "nets": {"VBUS": 3.0},
           "branches": [{"net": "VBUS", "box": [3.5, 7.0, 4.6, 14.0], "amps": 1.5}],
           "entries": {"J1.A9": 1.4},
           "routes": [{"net": "+5V", "amps": 1.0, "layer": "F.Cu", "path": ["U2.3", "x=10.4", "z:C4.1"]}],
           "relocate_gnd_vias": true},

 "pairs": [{"p": "USB_DP", "n": "USB_DN", "from": ["J1.B6", "J1.A7"], "to": ["U1.5", "U1.6"],
            "path": [[7.35, 9.8], [7.35, 18.97], [6.7, 18.97]], "width": 0.34, "gap": 0.34, "layer": "F.Cu",
            "chamfer": 1.0, "tail_width": 0.3, "clear_box": [4.8, 7.6, 7.8, 20.0], "zdiff": 90, "rise_ns": 0.5}],

 "match": [{"nets": ["USB_DP", "USB_DN"], "tolerance": 0.05},
           {"nets": ["SD_CLK", "SD_CMD"], "tolerance": 0.05, "between": {"SD_CLK": ["U3.5", "J3.5"], "SD_CMD": ["U3.6", "J3.3"]},
            "amplitude": 1.0, "pitch": 0.75, "partial": false, "length": "path"}],

 "stitch": {"grid": 2.4, "spacing": 1.6, "pad_vias": 1, "big_pad_vias": 2, "big_pad_mm2": 4.0, "pad_reach": 1.0,
            "pad_spacing": 1.0, "fence": true, "fence_nets": ["RS485_A", "RS485_B"], "fence_pitch": 2.4, "fence_gap": null,
            "grid_enabled": true, "manual": [[12.0, 30.5]]},
 "smps": {"name": "TPS563200 buck", "layer": "F.Cu", "hot_loop": ["C3.1", "U1.3", "U1.1", "C3.2"], "sw_net": "SW",
          "inductor": "L1", "quiet_nets": ["FB", "EN_BUCK"], "noise_gap_mm": null,
          "fb": {"pin": "U1.4", "top": "R1.1", "sense": "C6.1"}, "boot": {"pads": ["C4.1", "C4.2"], "pins": ["U1.6", "L1.1"]}},
 "check": true
}
```

| Khoá | Ý nghĩa | Mặc định |
|---|---|---|
| `fab` | tham số xưởng của board (không phải luật cứng) | như trên |
| `stackup` | chỉ để ước tính trở kháng cặp vi sai trong `check` | không có |
| `planes.regions` | plane nguồn theo vùng; thêm via nối nếu tool báo `anchors: 0` | — |
| `power.nets` | dòng (A) của cả net | — |
| `power.branches` | track nằm trọn trong `box` lấy dòng riêng (nhánh hẹp hơn trục) | — |
| `power.entries` | độ dài lối vào pad (mm từ tâm pad): rộng bằng pad, chỉ giữ khe gốc — dùng khi chân connector bên cạnh nằm trong khe w | phần trong pad + w/2 |
| `power.routes` | trace mồi viết bằng cú pháp đường tâm (`route_lang`): `"z:C1.1"` vào pad đúng trục, `"x=…"`, `"y=…"`, `"ne 0.5"`, `"via"`. `"amps": 0` = chỉ vẽ trace, không pour: dùng để đi dây **tín hiệu** trên board bất kỳ (ví dụ chạy được: `agent/examples/T41_route_signals/` của repo Training). Tool vẽ đúng như viết, không tự tránh vật cản: chạy `check` sau mỗi khối | — |
| `power.relocate_gnd_vias` | bỏ via GND nằm trong khe w của pour mới; `stitch` đặt lại ở chỗ hợp lệ | false |
| `power.via_plating_um` | bề dày mạ lỗ để ước tính dòng qua via (kiểm H19: mỗi chỗ đổi lớp đủ via cho dòng đi qua) | 25 |
| `pairs[].path` | đường tâm, mọi đoạn bội số 45°; góc 90° được vát `chamfer` | chamfer = 2 × (width + gap) |
| `pairs[].tail_width` | bề rộng đuôi; luôn ≤ cạnh nhỏ của pad đích (neck-down tự động) | = width |
| `pairs[].clear_box` | xoá track cũ của hai net nằm trọn trong hộp; **hoàn lại** nếu cặp mới không ghi được | không xoá |
| `pairs[].zdiff`, `rise_ns` | trở kháng yêu cầu và sườn nhanh nhất: `check` báo Zdiff ước tính, độ dài tới hạn, cảnh báo nếu lệch > 10 % khi cần kiểm soát | — |
| `match[].between` | hai pad đầu/cuối của từng net để đo theo đường đi; nhóm trùng một cặp trong `pairs` tự lấy `from`/`to` | hai pad xa nhau nhất |
| `match[].length` | `"path"` (theo đường đi, bỏ nhánh cụt) hoặc `"total"` (tổng track) | `"path"` |
| `match[].partial` | giữ phần đã bù khi nhóm không đạt | false (hoàn lại) |
| `stitch.manual` | via GND agent tự chỉ chỗ; bị từ chối thì báo lý do | — |
| `stitch.pad_reach` | via cạnh pad: mép via cách mép pad không quá giá trị này | 1.0 |
| `fab.pad_gap` | khe pad – pad nhỏ nhất xưởng làm được; sàn cho luật `PAD_GAP_<ref>` của footprint bước nhỏ | 0.15 (JLCPCB) |
| `smps` | một dict hoặc list dict, mỗi bộ nguồn xung một mục; chỉ đo, kết quả ở `result["smps"]` | — |
| `smps.hot_loop` | pad theo thứ tự quanh vòng dòng nóng; hai pad liền nhau cùng net phải nối bằng đồng một lớp (`layer`), khác net phải cùng linh kiện | — |
| `smps.quiet_nets`, `noise_gap_mm` | net yên và khe tối thiểu tới đồng SW | khe = w lớn nhất của pour SW |
| `smps.fb` | `pin` chân FB; `top` pad điện trở trên; `sense` điểm lấy áp (tụ ra): phải có track riêng không chạm pad khác | — |
| `smps.boot` | hai pad tụ boot và hai chân nó nối: báo tổng khoảng cách để so phương án | — |
| `smps.max_sw_vias` | số via tối đa cho phép trên nút SW (tuỳ board) | không giới hạn |

## 4. Đọc tóm tắt

| Dòng | Agent làm |
|---|---|
| `! pour … còn x%` + vật cản | dời vật cản ra khỏi khe w; vật cản là `via GND` → `relocate_gnd_vias: true`; là chân connector cạnh pad nguồn → `entries`; nhánh dòng nhỏ → `branches` |
| `pair … KHÔNG GHI` + `hits` | đổi đường tâm tránh đúng chỗ được báo (track cũ đã được hoàn lại) |
| `! match … bỏ qua: cặp vi sai của nhóm chưa ghi được` | sửa cặp trước |
| `match … CHƯA ĐẠT (đã hoàn lại)` + `thiếu x mm` | nới `amplitude`/`pitch`, khai `between` đúng hai đầu, hoặc dời tuyến cho có chỗ; `partial: true` nếu chấp nhận bù một phần |
| `! impedance …` | đổi width/gap theo gợi ý (hoặc lệnh `impedance`) |
| `! pad GND chưa có via cạnh pad` | thử `stitch.manual` (tool nói lý do nếu từ chối), tăng `pad_reach`, hoặc dời linh kiện |
| `! via tay … bị từ chối: <lý do>` | chọn chỗ khác theo lý do |
| `! chưa nối: …` | đồng bị cắt rời; xem pad được kể |
| `! via: … chỗ đổi lớp … thiếu, cần >= n via` | thêm via ở chỗ đổi lớp đó (H19), hoặc giảm dòng nhánh nếu khai thừa |
| `! cảnh báo: khoá lạ '…'` | sửa chính tả khoá; khoá ghi chú hãy bắt đầu bằng `_` |
| `{"error": "cặp …: from[0] = … thuộc net …"}` | thứ tự `from`/`to` là [P, N] |
| `! <loại DRC>` | lỗi do KiCad báo; xem `<out>.drc.json` |
| `smps … CHƯA ĐẠT` + vấn đề | vòng nóng không khép một lớp → dời tụ vào/diode sát cặp chân, nối GND bằng đồng lớp linh kiện; net yên gần SW hoặc chồng lớp kia → đổi tuyến; FB không Kelvin → kéo track riêng từ tụ ra về điện trở trên |
| `! footprint dưới khả năng xưởng: …` | footprint có hai pad khác net sát hơn `fab.pad_gap`: đổi land pattern hoặc xưởng |

## 5. Giới hạn đã biết

- Cặp vi sai một lớp, không via giữa đường; tool không tự tìm hành lang.
- Bù lệch trong cặp đặt bướu ở đoạn thuộc đường đi còn chỗ, chưa ưu tiên đặt sát chỗ gây lệch.
- Chế độ tự chọn hai đầu của `match` (hai pad xa nhau nhất) có thể chọn hai đầu không tương ứng khi net đi xuyên IC (ví dụ IC chống ESD): khai `between`.
- w của pour (IPC-2221) và trở kháng (IPC-2141A) là **ước tính**; kiểm lại bằng công cụ của xưởng.
- Đổ via chỉ dùng via xuyên; cần zone GND ở cả hai lớp ngoài.
- Tool không dời linh kiện hay track tín hiệu; chỉ báo vật cản.
- `smps` chỉ đo; diện tích vòng nóng là đa giác nối tâm pad (để so phương án của cùng IC), không phải diện tích dòng thật. Vị trí tụ, diode, cuộn cảm vẫn do agent chọn theo bố trí mẫu của đúng IC.
- `power` chưa có "ô công suất" (H31 của sổ luật): mọi net nguồn giữ khe w với nhau; ở bộ nguồn xung dày, pour có thể bị báo thắt.
