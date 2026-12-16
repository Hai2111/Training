# T54 · Boost MT3608 (SOT-23-6) 3,7 V -> 5 V

Đề bài (dataset): Boost MT3608 pin Li-ion -> 5V 1A: vòng nóng ở phía ra SW-diode-COUT-GND, diode SOD-123F

Board 26.72 x 13.59 mm, 2 lớp. Vòng nóng của boost nằm ở phía RA: chân SW -> diode -> tụ ra -> GND -> chân GND. IC quay để SW và GND ở cột phải: diode ngang ngay phải chân SW, tụ ra thứ nhất ngay trên diode với pad GND sát chân GND. Cuộn cảm dưới IC nối chân SW một nét dọc; nguồn pin vào từ trái, 5 V ra phải; phân áp FB phía trên, xa nút SW.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | JST_PH_2 | BAT | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` |
| U1 | MT3608 | MT3608 | `Package_TO_SOT_SMD:SOT-23-6` |
| C1 | C_1206 | 22u 10V | `Capacitor_SMD:C_1206_3216Metric` |
| L1 | L_5040 | 4.7uH Isat>=3A | `Inductor_SMD:L_Sunlord_SWPA5040S` |
| D1 | PMEG3020EH | PMEG3020EH | `Diode_SMD:D_SOD-123F` |
| C2 | C_1206 | 22u 10V | `Capacitor_SMD:C_1206_3216Metric` |
| C3 | C_1206 | 22u 10V | `Capacitor_SMD:C_1206_3216Metric` |
| R1 | R_0603 | 73.2k | `Resistor_SMD:R_0603_1608Metric` |
| R2 | R_0603 | 10k | `Resistor_SMD:R_0603_1608Metric` |
| J2 | JST_PH_2 | 5V OUT | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` |

## Nguồn đối chiếu

- Aerosemi MT3608, Layout Consideration: tụ vào/ra sát IC nối mặt GND; "SW node ... should be kept at a small area"; linh kiện FB sát IC, xa linh kiện ồn.

## Bài học của bài

Boost: vòng nóng là SW -> diode -> tụ ra -> GND về chân GND; tụ ra đặt cạnh diode với pad GND ngay chân GND của IC.

## Bố trí (trích trường why của plan.json)

- **J1**: Cạnh W, chân 1 (VBAT) trên hàng VBAT, chân 2 (GND) bên dưới, thân quay ra mép.
- **C1**: Tụ vào 22 uF ngay trước cuộn cảm: pad 1 trên hàng VBAT, pad 2 (GND) quay xuống.
- **L1**: Cuộn cảm dưới IC: pad 1 nhận VBAT từ trái, pad 2 (SW) thẳng dưới chân SW 1.2 mm.
- **U1**: SW và GND ở cột phải quay về diode và tụ ra; IN/EN ở cột trái quay về nguồn pin; FB ở góc trên phải.
- **D1**: Diode ngang cùng hàng chân SW: anode (pad 2, trái) cách đầu chân SW 0.68 mm, cathode (phải) dưới tụ ra.
- **C2**: Tụ ra thứ nhất ngay trên diode: pad 1 (+5V) trên cathode, pad 2 (GND) sát chân GND của IC: vòng nóng khép trên lớp trên.
- **C3**: Tụ ra thứ hai trên đường ra; điểm cảm biến FB lấy ở pad 1 của tụ này.
- **J2**: Cạnh E, chân 1 (+5V) cùng hàng đường ra, chân 2 (GND) phía trên.
- **R2**: Điện trở dưới 10k đứng ngay trên chân FB (pad 1 = FB xuống chân), xa nút SW ở góc dưới phải.
- **R1**: Điện trở trên 73.2k đứng cạnh trái R2: pad 2 (FB) cùng hàng pad 1 của R2, pad 1 (trên) nhận đường cảm biến từ C3.

## Đi dây và đồng đổ

- VBAT: Pin -> tụ vào -> cuộn cảm, một hàng.
- VBAT: Nhánh nuôi IC (chân IN) tách sau tụ vào, dòng nhỏ.
- VBAT: EN nối IN (luôn bật), hai chân kề nhau.
- SW: Chân SW sang anode diode, 0.68 mm.
- SW: Pad SW của cuộn cảm thẳng lên chân SW.
- +5V: Cathode lên tụ ra thứ nhất (cạnh +5V của vòng nóng).
- +5V: Đường ra: cathode -> tụ ra thứ hai -> connector.
- FB: Chân FB thẳng lên điện trở dưới.
- FB: Điện trở trên vào nút FB.
- +5V: Đường cảm biến từ pad 1 của C3 đi lên mép trên rồi sang điện trở trên, vòng phía trên tụ ra và phân áp.
- GND: Via GND của tụ ra / chân GND.
- GND: Via GND của tụ vào.
- GND: Via GND của tụ ra thứ hai.
- GND: Via GND của điện trở dưới phân áp.
- Zone GND (F.Cu, B.Cu): GND đổ cả hai lớp; pad GND của tụ ra và chân GND của IC nối nhau bằng đồng đổ lớp trên.

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: VBAT 1.8 A, SW 1.8 A, +5V 1 A.
- Lý do: Ra 5 V / 1 A từ pin 3.0-4.2 V: dòng vào và dòng cuộn cảm trung bình 5 x 1 / 3.0 / 0.9 = 1.85 A; diode và tụ ra mang dòng ra 1 A (xung tới dòng đỉnh cuộn cảm)
- H31 ô công suất: VBAT, SW, GND, +5V. H31: ô công suất của bộ boost; FB không thuộc ô

## Số đo bộ nguồn xung (refkit/smps.py)

- MT3608 boost: vòng nóng U1.1 -> D1.2 -> D1.1 -> C2.1 -> C2.2 -> U1.2, diện tích 10.148 mm², chu vi 13.321 mm, khép trên một lớp: có.
- Nút SW: 0 via; đồng ngoài pad F.Cu 3.762 mm², B.Cu 0.0 mm².
- Net yên FB: cách đồng SW 1.25 mm (yêu cầu >= 0.7 mm), chồng SW lớp kia: không, dưới cuộn cảm: không.
- FB: đường cảm biến 15.748 mm, Kelvin: có, chạm pad khác: không.
- Kết luận: ĐẠT.

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, nằm trên đồng đổ, via được đồng phủ kín; pad có via gần nhất xa hơn 1 mm: U1.2 2.598 mm (không còn chỗ đặt via cách mọi pad >= 0,30 mm theo H22; đồng đổ vẫn nối).

## Chưa kiểm / giả định

- Dòng ra 1 A từ pin 3.0-4.2 V: dòng đỉnh cuộn cảm khoảng 2 A, cần cuộn 4.7 uH Isat >= 3 A; diode 2 A 30 V.
- MT3608 không có pad tản nhiệt; nhiệt độ IC ở 1 A chưa tính.
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
