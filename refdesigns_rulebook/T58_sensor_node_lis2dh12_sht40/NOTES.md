# T58 · Nút cảm biến I2C: LIS2DH12 (LGA-12) + SHT40 (DFN-4)

Đề bài (dataset): Nút cảm biến I2C: LIS2DH12 (LGA-12 bước 0.5) + SHT40 (DFN-4), tụ 0402, cổng JST 6 chân; thoát chân LGA không đi giữa pad, nhóm chân bị kẹp nối bằng via

Board 15.0 x 15.5 mm, 2 lớp. Connector cạnh W (chân 1 trên cùng); LIS2DH12 giữa board, hàng chân I2C quay về connector, SCL thẳng hàng J1.5; SHT40 góc dưới phải, xa connector; trục +3V3 chạy mép trên rồi mép phải, rẽ nhánh vào tụ của LIS và xuống tụ của SHT40.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | JST_PH_6 | SENSOR | `Connector_JST:JST_PH_B6B-PH-K_1x06_P2.00mm_Vertical` |
| U1 | LIS2DH12 | LIS2DH12TR | `Package_LGA:LGA-12_2x2mm_P0.5mm` |
| C1 | C_0402 | 100n | `Capacitor_SMD:C_0402_1005Metric` |
| C2 | C_0402 | 100n | `Capacitor_SMD:C_0402_1005Metric` |
| C3 | C_0603 | 10u | `Capacitor_SMD:C_0603_1608Metric` |
| U2 | SHT40 | SHT40-AD1F | `Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad` |
| C4 | C_0402 | 100n | `Capacitor_SMD:C_0402_1005Metric` |

## Nguồn đối chiếu

- ST TN0018 (MEMS LGA): không track, via hay đồng ở lớp trên dưới thân cảm biến; vùng đó là vùng cấm.
- ST LIS2DH12 datasheet: chân LGA-12 (1 SCL, 2 CS, 3 SDO/SA0, 4 SDA, 5 Res -> GND, 6-8 GND, 9 VDD, 10 VDD_IO, 11 INT2, 12 INT1); tụ 100 nF + 10 uF sát chân VDD.
- Sensirion SHT4x datasheet v7.3 §5.3: không hàn pad giữa và không để pad đồng hở dưới nó (thành tản nhiệt, heater sai thông số); chân 1 SDA, 2 SCL, 3 VDD, 4 VSS.
- JLCPCB capabilities: khe pad dán - pad dán khác net nhỏ nhất 0,15 mm (LGA-12 bước 0,5 mm có khe đúng 0,15 mm).

## Bài học của bài

LGA bước 0,5 mm: thoát chân ra ngoài vòng pad, không đi giữa pad; nhóm chân bị hai đường khác kẹp (CS/SA0 giữa SCL và SDA, túi đóng ở connector) thì nối bằng một via ngay ngoài footprint; khe pad trong footprint theo land pattern (luật pad_gap riêng), không hạ khe của cả board.

## Bố trí (trích trường why của plan.json)

- **J1**: Cạnh W, thân quay ra mép; thứ tự chân 1 +3V3, 2 GND, 3 INT2, 4 INT1, 5 SCL, 6 SDA khớp thứ tự chân của LIS2DH12 đi ngược chiều kim đồng hồ, nên các đường tín hiệu không cắt nhau trên lớp trên.
- **U1**: Cột chân trái (SCL, CS, SA0, SDA) quay về connector, SCL cùng hàng J1.5; hàng trên INT1/INT2 thoát lên; cột phải VDD_IO/VDD quay sang tụ, GND (5-8) ở góc dưới phải nối bằng đồng đổ.
- **C1**: 100 nF của VDD_IO: pad 1 dưới, trên hàng nhánh +3V3; nối chân 10 bằng một đoạn ngang - chéo - ngang (không thoát được thẳng vì chân 9 ngay dưới).
- **C2**: 100 nF của VDD: pad 1 cùng hàng chân 9, thẳng vào chân; pad 2 (GND) đối diện chân GND 7-8.
- **C3**: 10 uF của VDD trên hàng nhánh, trước hai tụ 100 nF (nguồn -> tụ khối -> tụ cao tần -> chân).
- **U2**: SHT40 góc dưới phải, xa connector và đường nguồn chính: SDA (trên trái) nhận nhánh SDA, SCL (dưới trái) nhận SCL từ via, VDD (dưới phải) sang tụ.
- **C4**: 100 nF của SHT40: pad 1 cùng hàng chân VDD, pad 2 (GND) cạnh chân VSS.

## Đi dây và đồng đổ

- +3V3: Trục +3V3: chân 1 dọc mép trên rồi xuống mép phải, vào pad 1 của tụ SHT40 từ phía phải.
- +3V3: Nhánh của LIS2DH12 tách khỏi trục: qua tụ 10 uF rồi tụ 100 nF của VDD_IO.
- +3V3: Pad 1 của C1 thẳng xuống pad 1 của C2.
- +3V3: Tụ -> chân VDD_IO: ngang, một đoạn chéo hạ 0.47 mm, ngang vào chân 10.
- +3V3: Tụ -> chân VDD, thẳng.
- +3V3: Tụ -> chân VDD của SHT40, thẳng.
- +3V3: CS và SA0 bị SCL và SDA kẹp (túi đóng ở connector): thoát trái tới via, đi lớp dưới qua dưới thân LIS (TN0018 chỉ cấm lớp trên) tới via cạnh C2, vào pad 1 của C2.
- +3V3: SA0 nhập vào nhánh CS ngay trước via.
- I2C_SCL: SCL thẳng một đoạn từ J1.5 vào chân 1.
- I2C_SCL: Nhánh SCL cho SHT40 phải vượt SDA: đi lớp dưới ngay từ chân xuyên lỗ J1.5, lên lại lớp trên sau khi qua SDA, thẳng vào chân SCL.
- I2C_SDA: SDA từ J1.6 lên chân 4 (lệch 0.5 mm, một đoạn chéo).
- I2C_SDA: Nhánh SDA cho SHT40 tách ở chỗ gập, đi dưới LIS (ngoài courtyard) vào chân SDA.
- ACC_INT1: INT1 thoát lên rồi sang J1.4.
- ACC_INT2: INT2 thoát lên (bên phải INT1) rồi sang J1.3 phía trên INT1: không cắt nhau.
- GND: Via GND cạnh góc dưới phải LIS: chung cho chân GND 7-8 và pad GND của C2, ngoài thân LIS (cách mọi pad >= 0.25 mm).
- GND: Via GND dưới chân 5-6, ngoài courtyard LIS.
- GND: Via GND chung cho pad 2 của C1 và C3, cách cả hai pad >= 0.30 mm (H22).
- GND: Via GND trên pad 2 của C4, gần chân VSS của SHT40.
- Zone GND (F.Cu, B.Cu): GND đổ cả hai lớp; pad GND không đi dây, mỗi pad có via GND trong 1 mm.
- Vùng cấm (F.Cu, cấm zones): ST TN0018: không track, via hay đồng lớp trên dưới thân cảm biến MEMS LGA (vùng giữa vòng pad).
- Vùng cấm (F.Cu, B.Cu, cấm zones): Sensirion SHT4x: không đồng dưới cảm biến ngoài pad (đồng là tản nhiệt, làm sai số đo và heater).

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: +3V3 0.1 A.
- Lý do: SHT40 bật heater 200 mW (khoảng 61 mA ở 3.3 V) + LIS2DH12 dưới 0.2 mA: dưới ngưỡng pour, trace mồi 0.25 mm đủ

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, mỗi pad có via trong 1 mm.

## Chưa kiểm / giả định

- Điện trở kéo lên I2C ở board chủ (SHT4x khuyên 10 kOhm); dây cáp dài thì cần tính lại.
- SHT40: chưa xẻ rãnh cách nhiệt quanh cảm biến (Sensirion design guide) vì board không có nguồn nhiệt; vùng cấm đồng chỉ bằng thân cảm biến.
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
