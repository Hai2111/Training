# refkit.ops — tool làm các việc lặp lại, agent làm phần quyết định

> 16/12/2026: bản độc lập, đầy đủ hơn và đã kiểm trên 50 board nằm ở [../pcbops_kit/](../pcbops_kit/README.md) (đo chiều dài theo đường đi, đuôi cặp vi sai tự hẹp, hoàn lại khi xung đột, kiểm trở kháng, via tay, dời via GND trong khe w). Dùng bản đó; file này giữ cho lịch sử.

`refkit/ops.py` chạy trên **bất kỳ** board KiCad 10 nào (không cần `plan.json` của bộ Training): đổ via, route nguồn + pour theo
dòng, plane/zone, cặp vi sai, bù chiều dài. Agent viết **một file spec JSON** nói ý đồ; tool làm hình học, tự kiểm clearance trước
khi ghi, chạy DRC của KiCad và in **vài dòng tóm tắt** (chi tiết trong `<out>.ops.json`). Mục tiêu: agent không phải tính toạ độ
từng via hay từng đoạn meander, và không phải đọc lại cả file board để biết kết quả.

## 1. Chia việc

| Việc | Agent quyết định (ít token) | Tool làm (lặp lại, hình học) |
|---|---|---|
| Plane GND | lớp nào, solid hay thermal (H24) | zone phủ theo Edge.Cuts, priority 0, giữ zone GND đã có |
| Plane nguồn chia vùng | đa giác vùng, net, lớp | zone + báo nếu vùng chưa có via/pad cùng net (sẽ thành đảo) |
| Route nguồn | dòng của từng net / nhánh (`nets`, `branches`), đường tâm trace mồi nếu chưa vẽ (`routes`, cú pháp `route_lang`) | trace mồi một bề rộng (H14), pour rộng w theo IPC-2221 bám track (H15/H16), lối vào pad rộng bằng pad, luật khe = w trong `.kicad_dru` (H17, miễn zone GND và pad của linh kiện mà net chạm) |
| Cặp vi sai | hành lang: danh sách điểm đường tâm (bội số 45°), bề rộng/khe (hoặc `impedance`) | vát góc 90°, hai track song song khe không đổi, đuôi ra/vào pad thẳng theo trục pad, chọn bên P/N, kiểm khe; **xung đột thì không ghi gì** và báo đoạn nào chạm cái gì |
| Bù chiều dài | nhóm net, dung sai, (biên độ, bước) | meander chữ nhật vát 45°, chia phần thiếu ra nhiều đoạn, hạ biên độ khi vướng; **nhóm không đạt thì hoàn lại** và báo thiếu bao nhiêu |
| Đổ via GND | bước lưới, net cần bọc | 1–2 via cạnh mỗi pad GND dán chưa có via, hàng via bọc pour (cách w) và bọc track được khai, lưới đều; ngoài courtyard, cách mép pad ≥ `via_pad_edge` |
| Kiểm | đọc tóm tắt, quyết định sửa gì | DRC KiCad, bề rộng track, chạc 90°, pour bị thắt **kèm danh sách vật cản**, chiều dài net, số via GND |

Agent vẫn làm tay: xếp linh kiện, chọn hành lang cho tín hiệu, route tín hiệu thường (bằng `plan.json`/`route_lang` hoặc trong
KiCad), quyết định khi tool báo không làm được (dời linh kiện, đổi hành lang, nới tham số).

## 2. Quy trình chuẩn cho một board

1. Xếp linh kiện và route tín hiệu + trace mồi nguồn (agent).
2. Viết `spec.json` (mục 3). Chạy: `"C:\Program Files\KiCad\10.0\bin\python.exe" -m refkit.ops run spec.json`.
3. Đọc tóm tắt. Mỗi dòng `!` là một việc cho agent (mục 4). Sửa board hoặc spec, chạy lại — tool luôn đọc `pcb` gốc và ghi `out`,
   nên chạy lại không chồng kết quả cũ.
4. Khi tóm tắt sạch: `DRC errors=0 unconnected=0 tees90=0 pinched=0`, các `pair … OK`, `match … OK`.

Lệnh lẻ (chỉ chạy một bước của spec): `planes`, `power`, `pair`, `match`, `stitch` với `--pcb IN --out OUT --spec spec.json`;
`check --pcb X` chỉ kiểm; `lengths --pcb X --nets A,B` in chiều dài; `impedance --target 90 --height 0.2 --er 4.3` gợi ý bề rộng/khe
(không cần KiCad). `--json` in cả báo cáo thay vì tóm tắt.

## 3. Spec

```json
{
 "pcb": "board.kicad_pcb",            "out": "board_ops.kicad_pcb",
 "ground": "GND",
 "fab": {"clearance": 0.2, "via": [0.6, 0.3], "via_pad_edge": 0.30, "edge": 0.3, "min_thickness": 0.2},

 "planes": {"layers": ["F.Cu", "B.Cu"], "pad_connection": "solid",
            "regions": [{"net": "+3V3", "layer": "B.Cu", "polygon": [[5, 25], [12, 25], [12, 31], [5, 31]], "priority": 5}]},

 "power": {"seed_width": 0.25, "rise_c": 10, "copper_um": 35,
           "nets": {"VBUS": 3.0},
           "branches": [{"net": "VBUS", "box": [3.5, 7.0, 4.6, 14.0], "amps": 1.5}],
           "entries": {"J1.A9": 1.4},
           "routes": [{"net": "+5V", "amps": 1.0, "layer": "F.Cu", "path": ["U2.3", "x=10.4", "z:C4.1"]}]},

 "pairs": [{"p": "USB_DP", "n": "USB_DN", "from": ["J1.B6", "J1.A7"], "to": ["U1.5", "U1.6"],
            "path": [[7.35, 9.5], [7.35, 18.97], [6.6, 18.97]], "width": 0.25, "gap": 0.25, "layer": "F.Cu",
            "chamfer": 1.0, "clear_box": [4.8, 7.6, 7.8, 20.0]}],

 "match": [{"nets": ["USB_DP", "USB_DN"], "tolerance": 0.05},
           {"nets": ["SD_CLK", "SD_CMD", "SD_D0"], "tolerance": 0.5, "amplitude": 1.0, "pitch": 0.75, "partial": false}],

 "stitch": {"grid": 2.4, "spacing": 1.6, "pad_vias": 1, "big_pad_vias": 2, "big_pad_mm2": 4.0, "pad_reach": 1.0,
            "fence": true, "fence_nets": ["RS485_A", "RS485_B"], "fence_pitch": 2.4},
 "check": true
}
```

| Khoá | Ý nghĩa | Mặc định |
|---|---|---|
| `pcb`, `out` | đầu vào / đầu ra (đường dẫn tương đối tính từ thư mục của spec). `.kicad_pro`, `.kicad_dru` được chép theo | `out` = `pcb` |
| `fab` | tham số xưởng của board (không phải luật cứng) | như trên |
| `planes.regions` | plane nguồn theo vùng; agent tự đặt via nối nếu tool báo `anchors: 0` | không có |
| `power.nets` | dòng (A) của cả net; `branches`: track nằm trọn trong `box` lấy dòng riêng (luật 1B: nhánh hẹp hơn trục) | — |
| `power.entries` | độ dài lối vào pad (mm, tính từ tâm pad) rộng bằng pad và chỉ giữ khe gốc | phần trong pad + w/2 |
| `power.routes` | trace mồi agent viết bằng cú pháp `route_lang` (`"z:C1.1"`, `"x=…"`, `"via"`…) | không có |
| `pairs[].path` | đường tâm, mọi đoạn bội số 45°, góc 90° được vát `chamfer` (mặc định 2 × (width + gap)) | — |
| `pairs[].clear_box` | xoá track cũ của hai net nằm trọn trong hộp trước khi route | không xoá |
| `match[].target` | chiều dài đích; `"max"` = net dài nhất nhóm | `"max"` |
| `match[].amplitude`, `pitch` | biên độ tối đa và bước bướu | 4 × width, max(3 × width, width + 2 × khe + 0.1) |
| `stitch.fence_nets` | net được bọc via hai bên; net của `pairs` tự được thêm | — |

## 4. Đọc tóm tắt và việc của agent

```
DRC errors=0 unconnected=0 tees90=0 pinched=1 gnd_vias=10
  ! pour PWR_VBUS_F còn 40% (w 1.4): vật cản track CC2 cách -0.125 tại [4.75, 8.67]; pad R2.1 CC2 cách 0.0 tại [5.05, 9.62]
power VBUS: 3.0 A -> w 1.4 mm pour
pair USB_DP/USB_DN: KHÔNG GHI skew 0.83 mm coupled 6.1 mm
  ! {'net': 'USB_DP', 'segment': [[7.1, 15.5], [4.6, 15.5]], 'hits': ['pad U1.4 UART_RX']}
match SD_CLK,SD_CMD,SD_D0: spread 4.769 mm CHƯA ĐẠT {...} (đã hoàn lại)
  ! SD_CLK: thiếu 1.955 mm — hết đoạn thẳng đủ dài và đủ chỗ hai bên: ...
stitch {'added': {'pad': 20, 'fence': 2, 'grid': 109}, ..., 'gnd_pads_without_via': ['C5.2', 'U2.1']}
```

| Dòng | Agent làm |
|---|---|
| `pour … còn x%` + vật cản | dời vật cản ra ngoài khe w (hoặc tách nhánh dòng nhỏ bằng `branches`, hoặc khai `entries` nếu vật cản là chân của connector) |
| `pair … KHÔNG GHI` + `hits` | đổi đường tâm tránh đúng chỗ được báo; tool không ghi nửa vời |
| `match … CHƯA ĐẠT (đã hoàn lại)` | nới `amplitude`/`pitch`, hoặc kéo dài hành lang của net ngắn; `partial: true` nếu chấp nhận bù một phần |
| `gnd_pads_without_via` | pad GND nằm trong vùng dày: đặt via tay hoặc dời linh kiện; không nới `via_pad_edge` khi chưa được duyệt |
| `planes … anchors: 0` | thêm via cùng net vào vùng plane |
| `DRC … ! <loại>` | lỗi do KiCad báo; xem `<out>.drc.json` |

## 5. Giới hạn (đã biết, chưa làm)

- Chiều dài net = tổng chiều dài track của net: đúng cho net hai đầu (cặp vi sai, bus điểm–điểm), không đúng cho net có nhánh.
  Chưa cộng chiều dài qua via hay trong package.
- Cặp vi sai: một lớp, không via giữa đường; đường tâm do agent chọn (tool không tự tìm hành lang). Bù lệch trong cặp đặt bướu ở
  đoạn dài nhất, chưa đặt sát chỗ gây lệch như khuyến nghị của KiCad.
- w của pour theo biểu đồ IPC-2221 (đồng ngoài, tăng nhiệt cho trước) và trở kháng theo IPC-2141A: **ước tính**, kiểm lại bằng
  công cụ của xưởng khi cần.
- Đổ via chỉ dùng via xuyên; vùng không có zone GND ở cả hai lớp thì không đặt.
- Bị cắt pour vì khe w là đúng luật H17; tool báo vật cản nhưng không tự dời linh kiện hay track tín hiệu.

Tự kiểm: `python -m refkit.ops_selftest --pure` (hình học, có trong CI) và
`"C:\Program Files\KiCad\10.0\bin\python.exe" -m refkit.ops_selftest` (5 kịch bản trên board Training: power T01, pair + match T24,
pair xung đột T24, stitch T50, match hoàn lại T50).
