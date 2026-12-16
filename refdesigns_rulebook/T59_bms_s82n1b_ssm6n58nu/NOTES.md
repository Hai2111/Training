# T59 · Bảo vệ pin 1 cell S-82N1BAA (SNT-6A) + SSM6N58NU (UDFN6)

Đề bài (dataset): Bảo vệ pin 1 cell S-82N1B (SNT-6A) + 2 MOSFET SSM6N58NU (UDFN6): BAT- và P- là hai net, không gộp vào một mặt GND

Board 21.0 x 13.2 mm, 2 lớp. Pin (BAT) cạnh W, pack (PACK) cạnh E, VBAT đi thẳng dọc mép dưới. Phía trên: hai MOSFET (Q1) ở giữa là cầu nối duy nhất giữa vùng BAT- (trái) và vùng P- (phải); IC bảo vệ (U1) ngay dưới Q1, hai điện trở R2/R3 và tụ lọc VDD quanh IC.

## Linh kiện

| Ref | Linh kiện | Giá trị | Footprint |
|---|---|---|---|
| J1 | JST_PH_2 | BAT | `Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical` |
| U1 | S-82N1BAA | S-82N1BAA-I6T1U7 | `Refkit:ABLIC_SNT-6A` |
| Q1 | SSM6N58NU | SSM6N58NU | `Refkit:Toshiba_UDFN6_2x2mm_P0.65mm_2EP` |
| R1 | R_0603 | 330 | `Resistor_SMD:R_0603_1608Metric` |
| C1 | C_0603 | 100n | `Capacitor_SMD:C_0603_1608Metric` |
| R2 | R_0603 | 470 | `Resistor_SMD:R_0603_1608Metric` |
| R3 | R_0603 | 1k | `Resistor_SMD:R_0603_1608Metric` |
| J2 | JST_PH_3 | PACK | `Connector_JST:JST_PH_B3B-PH-K_1x03_P2.00mm_Vertical` |

## Nguồn đối chiếu

- ABLIC S-82N1B Rev.1.2_00: chân SNT-6A (1 PS, 2 CO, 3 DO, 4 VSS, 5 VDD, 6 VM); Figure 14 sơ đồ nối; Table 12: R1 330 Ohm (độ chính xác ngưỡng quá áp bảo đảm với 330 Ohm), C1 0,1 uF, R2 470 Ohm, R3 1 kOhm; S-82N1BAA: VDIOV = 0,039 V, VSHORT = 0,080 V.
- Toshiba SSM6N58NU Rev.7.0: UDFN6 (1 S1, 2 G1, 3 D2, 4 S2, 5 G2, 6 D1), 30 V, 4 A, RDS(ON) điển hình 67 mOhm ở 4,5 V / 84 mOhm ở 2,5 V.

## Bài học của bài

BAT- và P- là hai vùng đồng riêng, chỉ nối qua cặp MOSFET; với hai vỏ này (G1, G2 ở hai cạnh đối nhau của UDFN6) mọi tín hiệu vẫn đi một lớp khi IC nằm dưới MOSFET và S2 nối P- bằng via trong túi; VSS của IC lấy ở vùng BAT- ngoài đường dòng chính.

## Bố trí (trích trường why của plan.json)

- **J1**: Cạnh W: chân 1 (VBAT) dưới cùng hàng VBAT, chân 2 (BAT-) phía trên đi vào vùng BAT-.
- **J2**: Cạnh E, thân quay ra mép: chân 1 (VBAT) cùng hàng VBAT, chân 2 PS, chân 3 (P-) trên cùng trong vùng P-.
- **Q1**: S1 (trên trái) quay về vùng BAT-, S2 (dưới phải) về vùng P-, G1 bên trái và G2 bên phải nhận DO và CO từ IC bên dưới; hai pad drain giữa nối nhau bằng một cầu ngắn.
- **U1**: Hàng trên DO-CO-PS quay lên Q1 và sang phải; hàng dưới VSS-VDD-VM: VSS về vùng BAT-, VDD xuống tụ lọc, VM sang R2. Với vỏ SNT-6A và UDFN6 này, đây là hướng duy nhất mọi tín hiệu đi một lớp không cắt nhau.
- **C1**: Tụ 100 nF: pad 1 thẳng dưới chân VDD, pad 2 (BAT-) cạnh chân VSS: vòng VDD-C1-VSS nhỏ nhất.
- **R1**: 330 Ohm từ VBAT vào pad 1 của C1 (VBAT -> R1 -> tụ -> chân VDD); datasheet: độ chính xác ngưỡng quá áp được bảo đảm với R1 = 330 Ohm.
- **R2**: 470 Ohm từ VM xuống P-: pad 2 nằm trong vùng P-.
- **R3**: 1 kOhm bảo vệ chân PS, trên đường từ PS của IC sang chân 2 của J2.

## Đi dây và đồng đổ

- VBAT: VBAT thẳng từ pin sang pack dọc mép dưới.
- VBAT: R1 lấy VBAT bằng một nhánh ngắn xuống thanh VBAT.
- PROT_VDD: R1 -> tụ -> chân VDD (nguồn -> tụ -> tải).
- PROT_DO: DO lên dọc mép trái Q1, vào G1 từ bên trái.
- PROT_CO: CO vòng dưới rồi lên dọc mép phải Q1, vào G2 từ bên phải; chừa túi cho via P- của S2.
- PROT_PS: PS sang điện trở bảo vệ.
- PS_CTRL: Điện trở bảo vệ -> chân PS của connector pack.
- PROT_VM: VM sang R2.
- PROT_DRAIN: Cầu nối hai drain chung (D1-D2) giữa hai pad lộ; dòng pin đi qua đây.
- GND: Via P- trong túi cạnh S2 (CO bao quanh): dòng pack xuống lớp dưới.
- GND: Via P- thứ hai cạnh S2.
- GND: Via P- của pad 2 R2.
- BAT_NEG: Via BAT- cạnh S1.
- BAT_NEG: Via BAT- chung cho chân VSS và pad 2 của C1.
- Zone BAT_NEG (F.Cu, B.Cu): Vùng BAT- (âm pin, cũng là VSS của IC) đổ hai lớp ở nửa trái; không gộp với P-.
- Zone GND (F.Cu, B.Cu): Vùng P- (âm pack, GND của tải) đổ hai lớp ở nửa phải; hai vùng chỉ nối qua hai MOSFET.

## Tham số sổ luật (refkit/rulebook_params.json)

- Dòng giả định: VBAT 0.3 A, BAT_NEG 0.3 A, GND 0.3 A, PROT_DRAIN 0.3 A.
- Lý do: S-82N1BAA cắt quá dòng xả ở VDIOV = 0.039 V trên 2 x RDS(on) của SSM6N58NU (khoảng 70-80 mOhm điển hình mỗi con): khoảng 0.25-0.3 A; dưới ngưỡng pour

## Kết quả kiểm

- KiCad DRC: 0 lỗi, 0 chưa nối.
- `refkit.geometry`: 0 lỗi chặn (không đi giữa pad, không luồn dưới bụng, vào pad đúng trục).
- `refkit.ground --house`: pad GND không đi dây, mỗi pad có via trong 1 mm.

## Chưa kiểm / giả định

- Ngưỡng quá dòng xả của S-82N1BAA: VDIOV = 0.039 V trên hai MOSFET nối tiếp; với RDS(on) điển hình khoảng 70-80 mOhm mỗi con thì cắt ở khoảng 0.25-0.3 A. Board định mức 0.3 A; cần dòng lớn hơn phải đổi MOSFET hoặc biến thể IC.
- Footprint SNT-6A và UDFN6 lấy từ thư viện của chủ repo, chưa đối chiếu land pattern của ABLIC/Toshiba.
- Footprint có `verify: true` trong dataset: đối chiếu lại land pattern với datasheet đúng mã đặt hàng trước khi đặt mạch.
