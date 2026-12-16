# T52 · Sạc Li-ion MCP73831 (SOT-23-5) từ USB-C

Đề bài (dataset): Sạc Li-ion MCP73831 (SOT-23-5, pinout khác S-1335) từ USB-C, PROG 2k = 500 mA, LED STAT sáng khi sạc đầy

Board 16.4 x 18.98 mm, 2 lớp. Khối USB-C giữ nguyên hình học đã kiểm của T14 (miệng ra cạnh N, cầu nối hai nhóm pad VBUS, điện trở CC ngay dưới pad CC); dưới đó là bộ sạc: VBUS vào chân VDD (trên trái), VBAT ra (trên phải) sang connector pin cạnh E.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | USB_C_16P | USB-C 16P | `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12` |
| R1 | R_0603 | 5.1k | `Resistor_SMD:R_0603_1608Metric` |
| R2 | R_0603 | 5.1k | `Resistor_SMD:R_0603_1608Metric` |
| C1 | C_0805 | 10u | `Capacitor_SMD:C_0805_2012Metric` |
| U1 | MCP73831 | MCP73831T-2ACI/OT | `Package_TO_SOT_SMD:SOT-23-5` |
| C2 | C_0805 | 4.7u | `Capacitor_SMD:C_0805_2012Metric` |
| C3 | C_0805 | 4.7u | `Capacitor_SMD:C_0805_2012Metric` |
| R3 | R_0603 | 2k | `Resistor_SMD:R_0603_1608Metric` |
| R4 | R_0603 | 1k | `Resistor_SMD:R_0603_1608Metric` |
| D1 | LED_0603 | red | `LED_SMD:LED_0603_1608Metric` |
| J2 | JST_PH_2 | BAT | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` |

## Nguồn đối chiếu

- Microchip MCP73831/2 DS20001984H: chân SOT-23-5 (1 STAT, 2 VSS, 3 VBAT, 4 VDD, 5 PROG); dòng sạc = 1000 V / R_PROG (2 kOhm -> 500 mA); tụ 4,7 uF ở VDD và VBAT như mạch ứng dụng.
- Khối USB-C (J1, R CC 5,1 kOhm) lấy nguyên hình học đã kiểm của T14.

## Bài học của bài

Bộ sạc tuyến tính: VBUS -> tụ -> VDD, VBAT -> tụ -> connector pin; PROG và STAT thoát ra ngay cạnh chân; công suất tản (5 - 3,0) V x 0,5 A = 1 W trên SOT-23-5 là giới hạn thật (IC tự giảm dòng khi nóng).

## Bố trí (trích trường why của plan.json)

- **J1**: Như T14: miệng USB-C ra cạnh N, hàng pad quay vào trong tại y = 7.695.
- **R2**: CC2 5.1k như T14.
- **R1**: CC1 5.1k như T14.
- **C1**: Tụ khối 10 uF ngay dưới pad VBUS trái; pad 1 thẳng hàng dải VBUS đi xuống tụ của chân VDD.
- **C2**: Tụ 4.7 uF của chân VDD (datasheet: 4.7 uF vào): pad 1 ngay trái chân VDD, dải VBUS đi xuống qua C1 rồi C2 rồi vào chân.
- **U1**: MCP73831 quay 180°: VDD trên trái nhận VBUS, VBAT trên phải ra pin, VSS giữa phải, STAT dưới phải, PROG dưới trái. Cùng vỏ SOT-23-5 với S-1335 (T51) nhưng không chân nào trùng chức năng.
- **C3**: Tụ 4.7 uF ra pin đứng dọc: pad 1 cùng hàng chân VBAT, pad 2 (GND) dưới.
- **J2**: Connector pin cạnh E, chân 1 (VBAT) dưới, chân 2 (GND) trên; hạ thấp để courtyard không chạm thân USB-C.
- **R3**: PROG 2k (IREG = 1000 V / 2 kOhm = 500 mA) ngay trái chân PROG, pad 2 về GND.
- **R4**: Điện trở LED ngay dưới chân STAT.
- **D1**: LED STAT: anode nối điện trở, cathode về GND; sáng khi STAT lên mức cao (sạc xong).

## Đi dây và đồng đổ

- VBUS: Cầu nối hai nhóm pad VBUS của USB-C phía trên hàng pad (lấy nguyên từ T14).
- VBUS: Pad VBUS trái xuống tụ khối.
- VBUS: Tụ khối -> tụ chân VDD -> chân VDD (nguồn -> tụ -> tải).
- CC2: Như T14.
- CC1: Như T14.
- VBAT: Chân VBAT -> tụ ra -> connector pin.
- PROG: Chân PROG sang điện trở đặt dòng, ngắn.
- CHG_STAT: STAT xuống điện trở LED.
- CHG_LED: Điện trở sang anode LED.
- GND: Như T14: via hồi tụ khối.
- GND: Như T14: via chung hai điện trở CC.
- GND: Via GND cạnh pad GND của C2 (và gần pad GND của R3).
- GND: Via GND của tụ ra pin.
- GND: Via GND của cathode LED.
- Zone GND (F.Cu, B.Cu): GND đổ cả hai lớp; chân VSS và pad GND của các tụ nối bằng đồng đổ, có via cạnh pad.

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: VBUS 0.55 A, VBAT 0.5 A.
- Lý do: MCP73831 PROG 2k: 500 mA; dưới ngưỡng pour

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, nằm trên đồng đổ, via được đồng phủ kín; pad có via gần nhất xa hơn 1 mm: U1.2 1.275 mm (không còn chỗ đặt via cách mọi pad >= 0,30 mm theo H22; đồng đổ vẫn nối).

## Chưa kiểm / giả định

- Tản nhiệt: (5 - 3.0) V x 0.5 A = 1 W lúc pin cạn trên SOT-23-5; MCP73831 có điều chỉnh nhiệt nên dòng sẽ tự giảm. Chưa tính diện tích đồng tản nhiệt.
- VBUS và VBAT 0.5 A: dưới ngưỡng pour, giữ trace mồi 0.25 mm (IPC-2221 ~0.13 mm).
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
