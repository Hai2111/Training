# T57 · Cây nguồn AP63205 (buck 5 V) + S-1335 (LDO 3,3 V)

Đề bài (dataset): Cây nguồn 12V -> AP63205 5V -> S-1335 3V3: chia vùng ồn (SMPS) / vùng yên (LDO), thứ tự dòng chảy

Board 34.38 x 14.64 mm, 2 lớp. Cây nguồn chia hai vùng theo dòng chảy: vùng ồn bên trái (AP63205, tụ vào dưới IC, cuộn cảm, tụ ra) và vùng yên bên phải (S-1335, tụ của LDO, hai điện trở kéo lên), nối nhau bằng một thanh +5V; LDO cách cuộn cảm khoảng 9 mm.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | JST_XH_2 | 12V IN | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` |
| U1 | AP63205 | AP63205WU-7 | `Package_TO_SOT_SMD:TSOT-23-6` |
| C1 | C_1206 | 10u 50V | `Capacitor_SMD:C_1206_3216Metric` |
| C2 | C_0603 | 100n | `Capacitor_SMD:C_0603_1608Metric` |
| L1 | L_5040 | 4.7uH Isat>=3A | `Inductor_SMD:L_Sunlord_SWPA5040S` |
| C3 | C_1206 | 22u 10V | `Capacitor_SMD:C_1206_3216Metric` |
| C4 | C_1206 | 22u 10V | `Capacitor_SMD:C_1206_3216Metric` |
| J2 | HDR_2 | 5V OUT | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` |
| U2 | S-1335J33 | S-1335J33-M5T1U3 | `Package_TO_SOT_SMD:SOT-23-5` |
| C5 | C_0603 | 4.7u | `Capacitor_SMD:C_0603_1608Metric` |
| C6 | C_0603 | 4.7u | `Capacitor_SMD:C_0603_1608Metric` |
| R1 | R_0603 | 10k | `Resistor_SMD:R_0603_1608Metric` |
| R2 | R_0603 | 10k | `Resistor_SMD:R_0603_1608Metric` |
| J3 | HDR_2 | 3V3 OUT | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` |

## Nguồn đối chiếu

- Diodes AP63200/1/3/5 DS41326 Rev.3-2, PCB Layout: tụ VIN sát IC; linh kiện FB sát FB; Figure 25 bố trí mẫu.
- ABLIC S-1335 Rev.1.5_00 (LDO, VIN tối đa 5,5 V: đầu ra 5 V của AP63205 nằm trong giới hạn).

## Bài học của bài

Cây nguồn chia vùng theo dòng chảy: vùng ồn (buck, cuộn cảm, nút SW) và vùng yên (LDO) nối bằng một thanh +5V lấy sau tụ ra; LDO cách cuộn cảm khoảng 9 mm.

## Bố trí (trích trường why của plan.json)

- **J1**: Cạnh W, chân 1 (+12V) cùng hàng tụ vào, thân quay ra mép.
- **C1**: Tụ vào 10 uF nằm ngang ngay dưới IC: pad 1 thẳng dưới chân VIN, pad 2 thẳng dưới chân GND (hai chân kề nhau ở cùng đầu vỏ): vòng nóng khép trên lớp trên, không qua via.
- **U1**: VIN và GND quay xuống tụ vào; SW quay sang cuộn cảm; BST trên phải; FB trên trái, xa SW.
- **C2**: Tụ boot phía trên: pad 1 thẳng trên chân BST, pad 2 xuống đầu trên pad SW của cuộn cảm.
- **L1**: Cuộn cảm ngay phải IC, pad 1 (SW) cùng hàng chân SW (0.9 mm).
- **C3**: Tụ ra 22 uF thứ nhất ngay sau cuộn cảm; điểm cảm biến FB ở pad 1.
- **C4**: Tụ ra 22 uF thứ hai; header 5V và LDO lấy điện sau tụ này.
- **J2**: Header 5V ra cạnh N, chân 1 thẳng trên pad 1 của C4.
- **C5**: Tụ vào của LDO (CIN = CL = 4.7 uF) trên thanh +5V ngay trước chân VIN.
- **U2**: S-1335 ở vùng yên: VIN và VOUT trên hàng thanh nguồn, ON/OFF và SST ở hàng dưới.
- **C6**: Tụ ra của LDO ngay sau chân VOUT.
- **J3**: Header 3V3 cạnh E, chân 1 cùng hàng ra.
- **R1**: Kéo lên ON/OFF đứng thẳng dưới chân 3 (như T51).
- **R2**: Kéo lên SST đứng thẳng dưới chân 4.

## Đi dây và đồng đổ

- +12V: Nguồn vào -> tụ vào -> thẳng lên chân VIN.
- +12V: EN nối VIN (datasheet: nối VIN hoặc để hở).
- SW: Chân SW sang pad SW của cuộn cảm.
- BST: Chân BST thẳng lên tụ boot.
- SW: Đầu SW của tụ boot xuống đầu trên pad SW của cuộn cảm.
- +5V: Thanh +5V theo thứ tự dòng chảy: cuộn cảm -> hai tụ ra -> tụ vào của LDO -> chân VIN của LDO.
- +5V: Header 5V lấy điện ở pad tụ ra cuối cùng.
- +5V: Đường cảm biến (AP63205 bản 5 V: FB nối thẳng VOUT) từ pad 1 của C3 vòng phía trên tụ boot về chân FB.
- +3V3: Chân VOUT -> tụ ra LDO -> header.
- EN_LDO: ON/OFF thẳng xuống điện trở kéo lên.
- LDO_SST: SST thẳng xuống điện trở kéo lên.
- +5V: Nhánh +5V cho hai điện trở kéo lên tách SAU tụ vào của LDO, xuống khe giữa C5 và LDO.
- GND: Via GND của tụ vào.
- GND: Via GND ngay phải chân GND.
- GND: Via hồi của C3.
- GND: Via hồi của C4.
- GND: Via GND của tụ vào LDO.
- GND: Via GND của tụ ra LDO.
- Zone GND (F.Cu, B.Cu): GND đổ cả hai lớp; pad GND của tụ vào nối chân GND của AP63205 bằng đồng lớp trên.

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: +12V 1 A, SW 2 A, +5V 2 A, +3V3 0.15 A.
- Lý do: AP63205 ra 5 V / 2 A (gồm 150 mA cho LDO); vào 12 V: 5 x 2 / 12 / 0.88 = 0.95 A; S-1335 ra tối đa 150 mA
- H31 ô công suất: +12V, SW, BST, GND, +5V. H31: ô công suất của AP63205; vùng LDO (EN_LDO, LDO_SST, +3V3) không thuộc ô

## Số đo bộ nguồn xung (refkit/smps.py)

- AP63205 buck đồng bộ (vùng ồn): vòng nóng C1.1 -> U1.3 -> U1.4 -> C1.2, diện tích 5.212 mm², chu vi 9.272 mm, khép trên một lớp: có.
- Nút SW: 0 via; đồng ngoài pad F.Cu 2.997 mm², B.Cu 0.0 mm².
- Net yên EN_LDO: cách đồng SW 11.55 mm (yêu cầu >= 0.8 mm), chồng SW lớp kia: không, dưới cuộn cảm: không.
- Net yên LDO_SST: cách đồng SW 13.825 mm (yêu cầu >= 0.8 mm), chồng SW lớp kia: không, dưới cuộn cảm: không.
- Net yên +3V3: cách đồng SW 13.825 mm (yêu cầu >= 0.8 mm), chồng SW lớp kia: không, dưới cuộn cảm: không.
- FB: đường cảm biến 19.823 mm, Kelvin: có, chạm pad khác: không.
- Tụ boot: khoảng cách chân 6.549 mm.
- Kết luận: ĐẠT.

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, nằm trên đồng đổ, via được đồng phủ kín; pad có via gần nhất xa hơn 1 mm: U2.2 3.027 mm, U1.4 1.6 mm (không còn chỗ đặt via cách mọi pad >= 0,30 mm theo H22; đồng đổ vẫn nối).

## Chưa kiểm / giả định

- S-1335 chịu tối đa 5.5 V vào: AP63205 ra 5 V +-1.5 % nằm trong giới hạn; nhiệt LDO (5 - 3.3) x 0.15 = 0.26 W.
- Dòng 5 V định mức 2 A gồm cả 150 mA của LDO.
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
