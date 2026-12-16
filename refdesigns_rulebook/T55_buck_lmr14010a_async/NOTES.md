# T55 · Buck không đồng bộ LMR14010A (SOT-23-6) + diode Schottky

Đề bài (dataset): Buck không đồng bộ LMR14010A 12V -> 5V 1A + Schottky SOD-123: diode nằm trong vòng nóng CIN-VIN-SW-D-GND

Board 18.48 x 21.83 mm, 2 lớp. Vòng nóng của buck không đồng bộ là CIN -> VIN -> FET trên -> SW -> diode -> GND -> CIN: IC quay để VIN và SW cùng ở cột trái, tụ 100 nF ngay trái chân VIN, diode ngay dưới chân SW, anode diode thẳng dưới pad GND của tụ (nối GND một nét dọc). Cuộn cảm dưới diode, đường ra đi sang phải; phân áp FB ở phía phải trên, xa nút SW.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | JST_XH_2 | 12V IN | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` |
| U1 | LMR14010A | LMR14010ADDCR | `Package_TO_SOT_SMD:TSOT-23-6` |
| C1 | C_1206 | 10u 25V | `Capacitor_SMD:C_1206_3216Metric` |
| C2 | C_0603 | 100n | `Capacitor_SMD:C_0603_1608Metric` |
| C3 | C_0603 | 100n | `Capacitor_SMD:C_0603_1608Metric` |
| L1 | L_5040 | 22uH Isat>=1.5A | `Inductor_SMD:L_Sunlord_SWPA5040S` |
| D1 | B5819W | B5819W | `Diode_SMD:D_SOD-123` |
| C4 | C_1206 | 22u 10V | `Capacitor_SMD:C_1206_3216Metric` |
| R1 | R_0603 | 54.9k | `Resistor_SMD:R_0603_1608Metric` |
| R2 | R_0603 | 10k | `Resistor_SMD:R_0603_1608Metric` |
| J2 | JST_PH_2 | 5V OUT | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` |

## Nguồn đối chiếu

- TI LMR14010A SLUSD87A, Layout Guidelines: FB network sát chân FB, xa cuộn cảm; CIN sát VIN; L1 sát SW; "COUT close to the junction of L1 and the diode D1"; GND của diode, CIN, COUT gom về một điểm.

## Bài học của bài

Buck không đồng bộ: vòng nóng gồm tụ vào -> VIN -> SW -> diode -> GND tụ vào; diode đặt ngay dưới chân SW, tụ boot chạm anode/cathode của nút SW.

## Bố trí (trích trường why của plan.json)

- **J1**: Cạnh N, chân 1 (+12V) thẳng trên dải VIN, thân connector quay ra mép.
- **C1**: 10 uF 1206 trên dải VIN đi xuống: pad 1 (VIN) phải, pad 2 (GND) trái.
- **C2**: 100 nF là tụ của vòng nóng: pad 1 (VIN) ngay trái chân VIN, pad 2 (GND) thẳng trên anode diode.
- **U1**: VIN và SW ở cùng cột trái, quay về tụ và diode; FB và GND ở cột phải, phía yên tĩnh.
- **D1**: Schottky ngay dưới chân SW: cathode (pad 1) thẳng dưới chân SW 1.1 mm, anode (pad 2) thẳng dưới pad GND của C2.
- **L1**: Cuộn cảm đứng dưới cathode diode, pad 1 (SW) quay lên: nút SW = chân SW + cathode + pad cuộn cảm trên một trục dọc.
- **C3**: Tụ boot dưới IC: pad 1 (CB) sát chân CB, pad 2 (SW) chạm cạnh pad cathode diode.
- **C4**: 22 uF ra ngay phải cuộn cảm: pad 1 (+5V) trên đường ra, pad 2 (GND) quay lên.
- **J2**: Cạnh E, chân 1 (+5V) cùng hàng đường ra, chân 2 (GND) phía trên.
- **R2**: Điện trở dưới 10k ngang ngay phải chân FB, xa SW (cột trái) và cuộn cảm (dưới).
- **R1**: Điện trở trên 54.9k đứng trên nút FB; pad 1 nhận đường cảm biến Kelvin.

## Đi dây và đồng đổ

- +12V: Nguồn vào -> 10 uF -> 100 nF -> chân VIN.
- SW: Nút SW một trục dọc: chân SW -> cathode diode -> pad cuộn cảm.
- BST: Chân CB ra đầu pad rồi xuống tụ boot (không chui giữa hai pad của tụ).
- SW: Đầu SW của tụ boot chạm cạnh phải pad cathode.
- +5V: Đường ra: cuộn cảm -> tụ 22 uF -> connector.
- FB: Nút FB: chân FB -> điện trở dưới.
- FB: Điện trở trên vào nút FB.
- +5V: Đường cảm biến Kelvin rời pad 1 của C4 theo hướng ngược dòng tải (xuống), qua via sang lớp dưới, đi dọc phía phải lên điện trở trên (như EVM TI).
- GND: Via GND của tụ vào.
- GND: Via GND của anode diode.
- GND: Via GND của tụ 10 uF.
- GND: Via GND ngay phải chân GND của IC.
- GND: Via hồi của tụ ra.
- GND: Via GND của điện trở dưới phân áp.
- Zone GND (F.Cu, B.Cu): GND đổ cả hai lớp; pad GND của C2 và anode diode nối nhau bằng đồng đổ lớp trên (một nét dọc 1.9 mm), không qua via.

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: +12V 0.5 A, SW 1 A, +5V 1 A.
- Lý do: Ra 5 V / 1 A (LMR14010A); vào 12 V: 5 x 1 / 12 / 0.85 = 0.49 A; nút SW và diode mang dòng cuộn cảm 1 A
- H31 ô công suất: +12V, SW, BST, GND, +5V. H31: ô công suất của bộ buck

## Số đo bộ nguồn xung (refkit/smps.py)

- LMR14010A buck không đồng bộ: vòng nóng C2.1 -> U1.5 -> U1.6 -> D1.1 -> D1.2 -> C2.2, diện tích 9.811 mm², chu vi 12.553 mm, khép trên một lớp: có.
- Nút SW: 0 via; đồng ngoài pad F.Cu 1.94 mm², B.Cu 0.0 mm².
- Net yên FB: cách đồng SW 1.733 mm (yêu cầu >= 0.35 mm), chồng SW lớp kia: không, dưới cuộn cảm: không.
- FB: đường cảm biến 18.55 mm, Kelvin: có, chạm pad khác: không.
- Tụ boot: khoảng cách chân 3.431 mm.
- Kết luận: ĐẠT.

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, mỗi pad có via trong 1 mm.

## Chưa kiểm / giả định

- SHDN để hở (nguồn dòng kéo lên bên trong: luôn bật) như datasheet LMR14010A; chưa đặt phân áp UVLO.
- Diode B5819W (1 A, 40 V) theo khuyến nghị dòng diode = dòng ra tối đa và áp ngược >= 1.25 x VIN max (16 V).
- Cuộn cảm 22 uH cần Isat >= 1.5 A; footprint SWPA5040 làm đại diện cỡ 5x5 mm.
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
