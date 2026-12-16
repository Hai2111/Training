# T51 · LDO S-1335J33 (SOT-23-5) từ pin 1 cell

Đề bài (dataset): LDO S-1335J33 (SOT-23-5, LDO chủ repo hay dùng) từ pin Li-ion ra 3V3: ON/OFF, SST kéo lên VIN

Board 19.0 x 9.8 mm, 2 lớp. Một hàng nguồn y=3.25 từ connector pin (W) qua tụ vào, LDO, tụ ra tới header 3V3 (E); hai điện trở kéo lên nằm thành hàng dưới LDO, thẳng dưới chân ON/OFF và SST.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | JST_PH_2 | BAT | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` |
| U1 | S-1335J33 | S-1335J33-M5T1U3 | `Package_TO_SOT_SMD:SOT-23-5` |
| C1 | C_0603 | 4.7u | `Capacitor_SMD:C_0603_1608Metric` |
| C2 | C_0603 | 4.7u | `Capacitor_SMD:C_0603_1608Metric` |
| R1 | R_0603 | 10k | `Resistor_SMD:R_0603_1608Metric` |
| R2 | R_0603 | 10k | `Resistor_SMD:R_0603_1608Metric` |
| C3 | C_0603 | 100n | `Capacitor_SMD:C_0603_1608Metric` |
| J2 | HDR_2 | 3V3 | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` |

## Nguồn đối chiếu

- ABLIC S-1335 Series Rev.1.5_00: chân SOT-23-5 (1 VIN, 2 VSS, 3 ON/OFF, 4 SST, 5 VOUT); "A 1.0 μF small ceramic capacitor can be used"; SST mức "H" = 0,1 ms, "L" = 1,0 ms; bản có điện trở kéo xuống ở ON/OFF phải kéo lên mới bật.

## Bài học của bài

LDO SOT-23-5 hai chân điều khiển: hàng nguồn đi thẳng (VIN và VOUT cùng một phía vỏ), tụ vào/ra theo thứ tự nguồn -> tụ -> chân, điện trở kéo đặt thẳng dưới chân điều khiển, nhánh kéo lên lấy SAU tụ vào.

## Bố trí (trích trường why của plan.json)

- **J1**: Cạnh W, thân connector quay ra mép; chân 1 (VBAT) trên hàng nguồn, chân 2 (GND) bên dưới.
- **C1**: CIN 4.7 uF ngay sau connector: pad 1 trên hàng nguồn, pad 2 (GND) quay xuống. Datasheet S-1335: CIN = CL >= 1 uF.
- **C3**: Tụ 100 nF là tụ gần chân VIN nhất (sau CIN theo thứ tự nguồn -> tụ -> tải); khe 0.9 mm tới C1 cho nhánh VBAT xuống hai điện trở kéo lên.
- **U1**: Chân 1 VIN và chân 5 VOUT cùng nằm trên hàng nguồn (trên), chân 3 ON/OFF và chân 4 SST ở hàng dưới, chân 2 VSS quay về phía tụ vào.
- **C2**: CL 4.7 uF ngay sau chân VOUT: pad 1 trên hàng nguồn, pad 2 (GND) quay xuống.
- **J2**: Header 3V3 cạnh E: chân 1 (+3V3) trên hàng nguồn, chân 2 (GND) bên dưới.
- **R1**: Kéo lên ON/OFF (bản J có kéo xuống bên trong, phải kéo lên mới bật): đứng thẳng dưới chân 3, pad 2 lên chân, pad 1 (VBAT) xuống thanh VBAT.
- **R2**: Kéo lên SST (mức H = khởi động mềm 0.1 ms, như OTUMU): đứng thẳng dưới chân 4.

## Đi dây và đồng đổ

- VBAT: Đường vào thẳng một hàng: connector -> CIN -> tụ 100 nF -> chân VIN. 150 mA: trace mồi đủ (IPC-2221 ~0.05 mm).
- VBAT: Nhánh cho hai điện trở kéo lên tách khỏi hàng nguồn SAU CIN (giữa C1 và C3), đi xuống khe giữa hai courtyard rồi chạy ngang qua pad 1 của R1 tới R2. Không đi dưới thân linh kiện nào.
- +3V3: Chân VOUT -> CL -> header, một hàng.
- EN_LDO: ON/OFF thẳng xuống điện trở kéo lên, 0.8 mm.
- LDO_SST: SST thẳng xuống điện trở kéo lên.
- GND: Via hồi của CIN ngay dưới pad GND.
- GND: Via hồi chung cho tụ 100 nF và chân VSS: đồng đổ F.Cu nối pad C3.2, via và chân 2 (khe giữa C3.2 và hàng chân trái của U1).
- GND: Via hồi của CL ngay dưới pad GND.
- Zone GND (F.Cu, B.Cu): GND đổ cả hai lớp, nối đặc; pad GND không đi dây, mỗi pad có via ngay cạnh và đồng đổ F.Cu nối pad với via.

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: VBAT 0.15 A, +3V3 0.15 A.
- Lý do: S-1335: tối đa 150 mA, dưới ngưỡng pour (trace mồi 0.25 mm đủ)

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, nằm trên đồng đổ, via được đồng phủ kín; pad có via gần nhất xa hơn 1 mm: U1.2 2.025 mm (không còn chỗ đặt via cách mọi pad >= 0,30 mm theo H22; đồng đổ vẫn nối).

## Chưa kiểm / giả định

- Tản nhiệt: (4.2 - 3.3) V x 0.15 A = 0.14 W trên SOT-23-5, chưa tính nhiệt độ mối nối.
- Board chỉ có header ra 3V3; tải thật nằm ngoài board.
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
