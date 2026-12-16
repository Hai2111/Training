# T53 · Buck đồng bộ TPS563200 (SOT-23-6) 12 V -> 5 V

Đề bài (dataset): Buck đồng bộ TPS563200 12V -> 5V 3A: vòng nóng CIN-VIN-GND, nút SW, tụ boot, phân áp FB Kelvin

Board 28.02 x 17.45 mm, 2 lớp. Bố trí theo EVM 2 lớp TPS563200EVM-652 của TI (SLVUAA3A, hình 5-1..5-3): IC quay để VIN-SW-GND nằm ở hàng trên, tụ vào xếp chồng phía trên IC bắc ngang khe VIN (trái) | GND (phải), SW thoát lên đảo 2 via xuống thanh đồng lớp dưới tới cuộn cảm bên phải, phân áp FB bên trái, tụ boot dưới cuộn cảm, đường cảm biến FB đi lớp dưới.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | JST_XH_2 | 12V IN | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` |
| U1 | TPS563200 | TPS563200DDCR | `Package_TO_SOT_SMD:TSOT-23-6` |
| C1 | C_1206 | 10u 25V | `Capacitor_SMD:C_1206_3216Metric` |
| C2 | C_1206 | 10u 25V | `Capacitor_SMD:C_1206_3216Metric` |
| C3 | C_0603 | 100n | `Capacitor_SMD:C_0603_1608Metric` |
| C4 | C_0603 | 100n | `Capacitor_SMD:C_0603_1608Metric` |
| L1 | L_XAL4030 | 3.3uH Isat>=4A | `Inductor_SMD:L_Coilcraft_XAL4030-XXX` |
| C5 | C_1206 | 22u 10V | `Capacitor_SMD:C_1206_3216Metric` |
| C6 | C_1206 | 22u 10V | `Capacitor_SMD:C_1206_3216Metric` |
| R1 | R_0603 | 54.9k | `Resistor_SMD:R_0603_1608Metric` |
| R2 | R_0603 | 10k | `Resistor_SMD:R_0603_1608Metric` |
| R3 | R_0603 | 10k | `Resistor_SMD:R_0603_1608Metric` |
| J2 | JST_XH_2 | 5V OUT | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` |

## Nguồn đối chiếu

- TI TPS56x200 SLVSCB0E, Layout Guidelines (10 điểm): tụ vào/ra sát IC; "Keep the SW trace as physically short and wide as practical"; "Do not allow switching current to flow under the device"; "A separate VOUT path must be connected to the upper feedback resistor"; FB tránh nút SW.
- TI TPS563200EVM SLVUAA3A: bố trí mẫu (IC xoay, tụ vào xếp chồng phía trên bắc qua VIN|GND, nút SW ra cuộn cảm).

## Bài học của bài

Pinout GND-SW-VIN cùng một cạnh: vòng nóng tụ vào -> VIN -> GND khép trên lớp trên; nút SW buộc phải đổi lớp để tới cuộn cảm nên dùng 2 via lớn và giới hạn định mức 2 A theo via (H19).

## Bố trí (trích trường why của plan.json)

- **J1**: Cạnh W, chân 1 (+12V) cùng hàng với tụ vào trên cùng; thân connector quay ra mép.
- **C1**: 10 uF 1206: pad 1 (VIN) trái, pad 2 (GND) phải, bắc ngang khe VIN|GND như EVM; pad 1 thẳng hàng pad 1 của C3.
- **C2**: 10 uF thứ hai ngay dưới C1, cùng cách bắc ngang.
- **C3**: 100 nF là tụ gần chân nhất: vòng nóng C3 -> VIN (chân 3) -> FET -> GND (chân 1) -> C3 khép hoàn toàn trên lớp trên. Cách IC đúng bằng chỗ của đảo via SW (H22).
- **U1**: Hàng trên VIN - SW - GND quay lên chồng tụ vào; hàng dưới VFB - EN - VBST quay xuống phía yên tĩnh. Đúng hướng của EVM TI.
- **L1**: Cuộn cảm bên phải, pad 1 (SW) quay về IC, cùng độ cao với đảo via SW: thanh SW lớp dưới ngắn nhất.
- **C4**: Tụ boot đứng ngay dưới pad SW của cuộn cảm (pad 2 lên, nối pad SW 1.1 mm); pad 1 (BST) về chân VBST.
- **C5**: 22 uF thứ nhất ngay sau pad ra của cuộn cảm: pad 1 trên đường +5V, pad 2 (GND) quay xuống.
- **C6**: 22 uF thứ hai; điểm cảm biến (Kelvin) của FB lấy ngay ở pad 1 của tụ này.
- **J2**: Cạnh E, chân 1 (+5V) cùng hàng đường ra, chân 2 (GND) phía trên.
- **R2**: Điện trở dưới 10k nằm ngang ngay trái chân VFB: nút FB ngắn, ở phía đối diện nút SW và cuộn cảm.
- **R1**: Điện trở trên 54.9k đứng trên nút FB, pad 2 xuống nút FB, pad 1 nhận đường cảm biến từ tụ ra.
- **R3**: Kéo lên EN 10k như EVM: thẳng dưới chân EN, pad 1 (VIN) quay xuống.

## Đi dây và đồng đổ

- +12V: Nguồn vào -> hai tụ 10 uF -> tụ 100 nF -> chân VIN: dải VIN bên trái khe VIN|GND.
- SW: Chân SW lên đảo via giữa IC và tụ 100 nF (đảo nằm trong vòng nóng, như EVM TI).
- SW: Via SW thứ nhất xuống thanh đồng SW lớp dưới, sang via ở đầu cuộn cảm, lên pad SW của L1.
- SW: Via SW thứ hai song song: 2 via khoan 0.4 mm mỗi đầu cho 2 A (H19: 2 x 1.15 A).
- +5V: Đường ra: cuộn cảm -> hai tụ 22 uF -> connector.
- BST: Chân VBST xuống rồi sang tụ boot.
- SW: Đầu SW của tụ boot nối thẳng lên pad SW của cuộn cảm (như EVM).
- FB: Nút FB: chân VFB -> điện trở dưới, 1 mm.
- FB: Điện trở trên vào nút FB.
- +5V: Đường cảm biến Kelvin từ pad 1 của C6 (điểm điều chỉnh) về điện trở trên, đi lớp dưới dọc mép trên board như EVM TI: không chung đồng với dòng tải, xa thanh SW.
- EN_BUCK: EN thẳng xuống điện trở kéo lên.
- +12V: Nhánh VIN cho điện trở kéo lên EN, tách SAU tụ 100 nF, chạy vòng bên trái và mép dưới; dòng micro-ampe nên giữ trace mồi.
- GND: Via GND cạnh pad GND của C1.
- GND: Via GND cạnh pad GND của C2.
- GND: Via GND cạnh pad GND của C3.
- GND: Via GND ngay phải chân GND của IC.
- GND: Via hồi của C5.
- GND: Via hồi của C6.
- GND: Via GND của điện trở dưới phân áp.
- Zone GND (F.Cu, B.Cu): GND đổ cả hai lớp; vùng GND lớp trên chiếm nửa phải chồng tụ vào và chảy xuống chân GND của IC qua khe giữa đảo via SW và via ở đầu cuộn cảm: nửa vòng nóng phía GND không qua via.

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: +12V 0.95 A, SW 2 A, +5V 2 A.
- Lý do: Ra 5 V / 2 A (định mức của board, giới hạn bởi via SW theo H19); vào 12 V: 5 x 2 / 12 / 0.9 = 0.93 A; nút SW mang dòng cuộn cảm 2 A
- H31 ô công suất: +12V, SW, BST, GND, +5V. H31: ô công suất của bộ buck; FB và EN_BUCK không thuộc ô nên vẫn giữ khe w với mọi pour của ô

## Số đo bộ nguồn xung (refkit/smps.py)

- TPS563200 buck đồng bộ: vòng nóng C3.1 -> U1.3 -> U1.1 -> C3.2, diện tích 5.714 mm², chu vi 10.084 mm, khép trên một lớp: có.
- Nút SW: 4 via; đồng ngoài pad F.Cu 4.499 mm², B.Cu 3.935 mm².
- Net yên FB: cách đồng SW 1.11 mm (yêu cầu >= 0.8 mm), chồng SW lớp kia: không, dưới cuộn cảm: không.
- Net yên EN_BUCK: cách đồng SW 0.95 mm (yêu cầu >= 0.8 mm), chồng SW lớp kia: không, dưới cuộn cảm: không.
- FB: đường cảm biến 32.167 mm, Kelvin: có, chạm pad khác: không.
- Tụ boot: khoảng cách chân 5.588 mm.
- Kết luận: ĐẠT.

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, mỗi pad có via trong 1 mm.

## Chưa kiểm / giả định

- Dòng ra định mức của board là 2 A (TPS563200 chịu 3 A): giới hạn bởi 2 via SW khoan 0.4 mm mỗi đầu theo ước tính H19 thận trọng (1.15 A/via).
- Cuộn cảm 3.3 uH cần Isat >= 4 A, DCR thấp; footprint XAL4030 dùng làm đại diện cỡ 4x4 mm.
- Nhiệt của IC và cuộn cảm chưa tính; chưa mô phỏng EMI.
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
