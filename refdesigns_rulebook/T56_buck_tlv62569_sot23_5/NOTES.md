# T56 · Buck đồng bộ TLV62569DBV (SOT-23-5) 5 V -> 3,3 V

Đề bài (dataset): Buck TLV62569 (SOT-23-5, cùng vỏ với LDO T51) 5V -> 3V3 2A: L 2.2uH, tụ feed-forward 6.8 pF

Board 22.652 x 13.3 mm, 2 lớp. Theo hình 20 (TLV62569DBV Layout) của datasheet: IC nằm trên đường chia VIN/VOUT (trên) - GND (dưới); tụ vào trái và tụ ra phải đều đứng dọc bắc qua đường chia; GND chảy vào dưới thân IC qua khe giữa chân VIN và chân FB (vị trí trống của cạnh 2 chân) tới chân GND; cuộn cảm phía trên; phân áp FB phía dưới.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | JST_PH_2 | 5V IN | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` |
| U1 | TLV62569DBV | TLV62569DBVR | `Package_TO_SOT_SMD:SOT-23-5` |
| C1 | C_0805 | 4.7u | `Capacitor_SMD:C_0805_2012Metric` |
| L1 | L_4030 | 2.2uH Isat>=2.5A | `Inductor_SMD:L_Sunlord_SWPA4030S` |
| C2 | C_0805 | 22u | `Capacitor_SMD:C_0805_2012Metric` |
| R1 | R_0603 | 453k | `Resistor_SMD:R_0603_1608Metric` |
| R2 | R_0603 | 100k | `Resistor_SMD:R_0603_1608Metric` |
| C3 | C_0603 | 6.8p | `Capacitor_SMD:C_0603_1608Metric` |
| J2 | JST_XH_2 | 3V3 OUT | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` |

## Nguồn đối chiếu

- TI TLV62569 SLVSDG1C §10.1 Layout Guidelines: tụ vào/ra và cuộn cảm sát IC; "Keep these [FB] traces away from SW nodes"; §10.2 Figure 20 (bố trí mẫu bản DBV).

## Bài học của bài

Theo đúng Figure 20 của TI: IC xoay 180°, GND đi qua khe chân trống dưới thân IC (cầu nối cùng net của chính IC), EN sang lớp dưới.

## Bố trí (trích trường why của plan.json)

- **J1**: Cạnh W, chân 1 (+5V) trên hàng VIN, chân 2 (GND) bên dưới.
- **C1**: Tụ vào 4.7 uF đứng dọc ngay trái IC: pad 1 (VIN) cùng hàng chân VIN, pad 2 (GND) cùng hàng chân FB; GND của nó chảy qua khe dưới thân IC tới chân GND (vòng nóng khép trên lớp trên).
- **U1**: Hướng của hình 20 TI: VIN trên trái, FB dưới trái, SW trên phải, GND giữa phải, EN dưới phải.
- **L1**: Cuộn cảm phía trên: pad 1 (SW) thẳng trục trên chân SW (nút SW là một đoạn thẳng ngắn), pad 2 thẳng trên tụ ra.
- **C2**: Tụ ra 22 uF đứng dọc ngay phải IC: pad 1 (+3V3) dưới pad ra của cuộn cảm, pad 2 (GND) sát chân GND.
- **J2**: Cạnh E, chân 1 (+3V3) cùng hàng đường ra, chân 2 (GND) phía trên.
- **R2**: Điện trở dưới 100k ngay dưới chân FB: pad 1 (FB) thẳng dưới chân, pad 2 (GND) phải.
- **R1**: Điện trở trên 453k: pad 2 (FB) cùng cột nút FB, pad 1 (+3V3) nhận đường cảm biến.
- **C3**: Tụ feed-forward 6.8 pF song song điện trở trên (datasheet: 6.8 pF cho R2 = 100k).

## Đi dây và đồng đổ

- +5V: Nguồn vào -> tụ vào -> chân VIN, một hàng.
- SW: Chân SW thẳng lên pad SW của cuộn cảm (0.9 mm).
- +3V3: Đường ra: cuộn cảm -> tụ ra -> connector.
- FB: Nút FB một cột dọc dưới chân FB: chân -> điện trở dưới -> điện trở trên -> tụ feed-forward.
- +3V3: Đầu +3V3 của điện trở trên và tụ feed-forward.
- +3V3: Đường cảm biến từ chân +3V3 của connector (điểm tải) xuống rồi sang điện trở trên, dưới tụ ra, xa nút SW.
- +5V: EN nối VIN (datasheet: không để hở): tách ở pad tụ vào, đi lớp dưới vòng dưới phân áp, lên chân EN qua via (như hình 20 có via ở chân EN).
- GND: Via GND của tụ vào.
- GND: Via GND của tụ ra.
- Zone GND (F.Cu, B.Cu): GND đổ cả hai lớp; lớp trên chảy vào dưới thân IC qua khe giữa chân VIN và FB để nối pad GND của tụ vào với chân GND (như hình 20 của TI).

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: +5V 1.6 A, SW 2 A, +3V3 2 A.
- Lý do: Ra 3.3 V / 2 A (TLV62569); vào 5 V: 3.3 x 2 / 5 / 0.85 = 1.55 A; nút SW mang dòng cuộn cảm 2 A
- H31 ô công suất: +5V, SW, GND, +3V3. H31: ô công suất của bộ buck; FB không thuộc ô

## Số đo bộ nguồn xung (refkit/smps.py)

- TLV62569 buck đồng bộ SOT-23-5: vòng nóng C1.1 -> U1.4 -> U1.2 -> C1.2, diện tích 4.993 mm², chu vi 10.72 mm, khép trên một lớp: có.
- Nút SW: 0 via; đồng ngoài pad F.Cu 2.514 mm², B.Cu 0.0 mm².
- Net yên FB: cách đồng SW 1.733 mm (yêu cầu >= 0.8 mm), chồng SW lớp kia: không, dưới cuộn cảm: không.
- FB: đường cảm biến 13.265 mm, Kelvin: có, chạm pad khác: không.
- Kết luận: ĐẠT.

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, nằm trên đồng đổ, via được đồng phủ kín; pad có via gần nhất xa hơn 1 mm: R2.2 4.221 mm (không còn chỗ đặt via cách mọi pad >= 0,30 mm theo H22; đồng đổ vẫn nối).

## Chưa kiểm / giả định

- Cuộn cảm 2.2 uH cần Isat >= 2.5 A; footprint SWPA4030 làm đại diện cỡ 4x4 mm.
- Tụ vào 4.7 uF/0805 theo bảng của TI; với cáp vào dài nên thêm tụ khối ở connector.
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
