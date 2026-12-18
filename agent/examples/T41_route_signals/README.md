# Ví dụ: đặt linh kiện từ JSON và đi dây tín hiệu từ đường tâm (T41)

`in.kicad_pcb` là bài T41 (header I2C + điện trở kéo lên) đã xoá hết track của `I2C_SDA` và `I2C_SCL`. Chạy từ gốc repo:

```
"C:\Program Files\KiCad\10.0\bin\python.exe" agent/tools/pads.py agent/examples/T41_route_signals/in.kicad_pcb J1 R1 R2 J2
pcbops_kit\run.cmd run agent\examples\T41_route_signals\spec.json
python -m refkit.geometry agent/examples/T41_route_signals/out/board.kicad_pcb
python -m refkit.gaps agent/examples/T41_route_signals/out/board.kicad_pcb
```

Kết quả mong đợi của bước 2: `DRC errors=0 unconnected=0 tees90=0 pinched=0` và `KẾT QUẢ: sạch` (mã thoát 0); bước 3 và 4 mã thoát 0.

`spec.json` dùng `power.routes` với `"amps": 0`: tool chỉ vẽ trace mồi đúng như đường tâm, không đổ pour. Đường tâm của `I2C_SCL`:
`["J1.4", "R2.2", [9.5, 9.82], [10.04, 9.28], "J2.4"]` — tâm pad J1.4, qua tâm pad R2.2, tới điểm (9.5, 9.82), chéo 45° tới
(10.04, 9.28), vào tâm pad J2.4. Toạ độ là toạ độ tuyệt đối của KiCad (mm), lấy từ `agent/tools/pads.py`.

Đặt linh kiện: `placement.json` ghi đúng vị trí hiện có, nên lệnh dưới đây cho lại cùng bố trí; sửa toạ độ để thử bố trí khác.

```
"C:\Program Files\KiCad\10.0\bin\python.exe" agent/tools/place_from_json.py agent/examples/T41_route_signals/in.kicad_pcb agent/examples/T41_route_signals/placement.json agent/examples/T41_route_signals/placed.kicad_pcb
```
