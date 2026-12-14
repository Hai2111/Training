# Layout "bằng tay" cho agent

Bản một trang, chỉ gồm quy ước, con số và lệnh kiểm: [RULES.md](RULES.md). Tài liệu này và trang đó mô tả cách 50 board của `refdesigns/` được làm; luật layout chính thức là [Hai2111/LayoutRule](https://github.com/Hai2111/LayoutRule), và bộ tham chiếu hiện chưa đạt ba quy định của nó (mục 0 của RULES.md).

"Bằng tay" ở đây nghĩa là: **mọi toạ độ linh kiện, mọi điểm gập của track, mọi via đều do người (hoặc agent) viết ra và ghi lý do**.
Không có bước nào tự tìm đường. KiCad chỉ được dùng để đặt đúng những gì đã viết, đổ zone, và kiểm DRC.
Freerouting và mọi autorouter khác bị cấm theo `AGENTS.md`.

Sản phẩm của một bài làm là file `plan.json`. Board `.kicad_pcb` được biên dịch từ nó, nên:

- lịch sử sai–sửa là `git diff` của một file văn bản đọc được, không phải của hàng nghìn dòng S-expression;
- người chấm đọc được **vì sao** từng track đi như vậy;
- cùng một plan luôn cho cùng một board.

## Vòng làm việc

```
0. Chọn tham chiếu         python -m refkit.pick board.kicad_pcb   (board thật, không phải bài T01–T50: khối nào theo thiết kế nào, khối nào không có tham chiếu)
1. Đọc topology            dataset/topologies.json  (linh kiện, net, pad đích, cạnh connector)
2. Đọc bằng chứng          evidence/external/README.md + refkit/limits.json  (khe hở, bề rộng, via thật đo từ CAD)
3. Viết placement          plan.json: "board", "placement"
4. Biên dịch + in pad      python.exe -m refkit.plan --topo Txx --plan … --out … --stage place --pads
5. Chấm bố trí             python -m refkit.score --topo Txx --pcb …        -> PLACED, sửa đến khi hết HARD
5a. Xem khe giữa linh kiện python -m refkit.gaps board.kicad_pcb --lanes --png lanes.png -> vạch đỏ là khe đóng (coi như tường), cam là khe chật, xanh kèm số track đi lọt;
                           đường nào phải băng qua một hàng linh kiện thì hàng đó phải có khe xanh, không thì nới linh kiện ngay ở bước 3
6. Viết routes + zones     plan.json: "routes", "zones"   (toạ độ lấy từ bảng pad ở bước 4)
7. Biên dịch               python.exe -m refkit.plan --topo Txx --plan … --out …   (ghi board.kicad_pcb, .kicad_pro và .kicad_dru: luật "khe đồng đổ = bề rộng track", rồi fill zone theo luật đó)
8. DRC native              python -m refkit.drc board.kicad_pcb             -> drc.json + drc.meta.json
9. Đo cặp vi sai           python -m refkit.diffpair board.kicad_pcb --kicad --json pairs.json   (chỉ khi topology có net lớp diff)
10. Chấm                   python -m refkit.score --topo Txx --pcb … --drc drc.json --out score.json
11. Tô sáng từng net       python -m refkit.geometry board.kicad_pcb --sheet nets.png --bellies under.png   -> "blocking" phải bằng 0; nhìn từng ô của nets.png;
                           under.png: không bụng linh kiện nào tô đỏ (track luồn giữa các pad)
11a. Soát khe hẹp          python -m refkit.gaps board.kicad_pcb --png gaps.png -> "blocking" phải bằng 0: không track nào chui qua khe giữa hai pad của hai linh kiện
                           mà mỗi bên còn dưới 0.3 mm (khoanh đỏ); chỗ khoanh cam (0.3–0.5 mm) xem lại từng chỗ
12. Soát nối đất           python -m refkit.ground board.kicad_pcb --pads --pour --house -> pad GND nào còn track, pad nào xa via, đồng đổ có đứng gần track hơn bề rộng của nó không,
                           via GND nào bị hở khỏi đồng đổ
13. Soát thứ tự dòng nguồn python -m refkit.flow --topo Txx --pcb board.kicad_pcb --house --png flow.png -> tụ, TVS nào không nằm trên đường nguồn cấp -> tải (vạch đỏ trên flow.png)
14. Soát chỗ trống         python -m refkit.room board.kicad_pcb --topo Txx --house --png room.png -> đoạn track nào đứng cách đồng khác net dưới 0.5 mm trong khi phía bên kia còn chỗ (chấm đỏ trên room.png),
                           và đoạn nào vừa rời pad đã đứng sát đồng của một linh kiện khác (chấm tím)
15. Soát via khâu          python -m refkit.stitch board.kicad_pcb --topo Txx --house --png stitch.png -> pad GND nào có quá hai via, hai via GND nào dồn cụm, vùng nào đặt được via khâu
                           mà còn xa mọi chỗ nối đất (nền đỏ sẫm trên stitch.png), đoạn track nguồn nào đặt được via chắn mà thiếu (chấm đỏ). Via khâu do bước 7 đặt theo luật "stitch" của plan
16. Đọc findings, sửa plan.json, quay lại bước 7
```

Bước 0 chỉ dùng cho board thật (mục "Chọn thiết kế tham chiếu cho một board thật"); bước 5a và 11a là hai nửa của cùng một phép kiểm (mục "Khe giữa hai pad của hai linh kiện").

Bước 11 không thay được bằng bước 8 và 10. DRC sạch và điểm cao vẫn để lọt một đoạn xiên 1.6°, một mẩu track 0.05 mm, một track vẽ đè lên chính nó,
một track đâm chéo vào góc pad: 50 thiết kế tham chiếu ở nhánh này từng PASS 50/50 mà vẫn có 131 lỗi kiểu đầu, và sau khi sửa hết số đó vẫn còn
356 chỗ track vào pad chéo, lệch trục hoặc sượt pad, và sau khi sửa hết cả số đó vẫn còn 45 chỗ track luồn giữa hai pad của một linh kiện (xem "Soát hình học" bên dưới).

`python.exe` ở bước 4 và 7 là Python đi kèm KiCad (`C:\Program Files\KiCad\10.0\bin\python.exe`) vì cần `pcbnew`. Các bước còn lại chạy bằng Python 3 bất kỳ.

## Chọn thiết kế tham chiếu cho một board thật

Một board thật không phải là một bài T01–T50; nó là vài bài ghép lại, cộng những khối mà 50 bài không có. Trước khi đặt linh kiện đầu tiên, tách board thành khối
và tìm thiết kế tham chiếu cho từng khối:

```
python -m refkit.pick board.kicad_pcb          # board chỉ cần có footprint và net; chưa bố trí cũng được
```

Công cụ làm đúng ba việc, và người đọc tự làm lại được bằng tay:

1. **Xếp loại từng linh kiện** theo giá trị và footprint (bảng `KINDS` trong `refkit/pick.py`): đầu nối USB-C, LDO SOT-223, IC RS-485, MOSFET kênh N... Điện trở và tụ không có loại riêng.
2. **Dựng khối quanh từng IC, transistor, đầu nối có vai** (I2C, UART, SPI, bus RS-485): khối gồm tâm và những linh kiện nối trực tiếp với nó qua một net không phải GND,
   hoặc qua đúng một linh kiện hai chân nối tiếp. Qua net nguồn chỉ tính linh kiện của đường nguồn (đầu nối, ổn áp, diode, ferrite, TVS), vì net nguồn nối với mọi thứ.
3. **So khối với 50 topology**: một topology được đề nghị khi nó có linh kiện cùng loại với tâm khối và ít nhất 60 % linh kiện chính của nó có mặt trong khối.
   Dòng "board không có: …" nói board thiếu gì so với thiết kế đó. Linh kiện không thuộc họ nào trong 50 bài được in riêng dưới dòng **KHÔNG có thiết kế tham chiếu**.

Phép chọn này chỉ nhìn loại linh kiện và cách chúng nối nhau. Nó không biết dòng điện, không biết khối nào cần cách ly hay nằm sát anten. Đề nghị là chỗ bắt đầu đọc, không phải lời giải.
Tự kiểm: mỗi board trong 50 board tham chiếu, xét cả board, khớp trọn topology của chính nó và không topology nào khớp nhiều hơn (`python -m refkit.pick --selftest`, chạy trong `refkit.selftest`).

### Bảng tra: khối trên board → thiết kế đọc trước

| Khối trên board | Đọc trước | Lấy gì từ đó |
|---|---|---|
| USB-C chỉ lấy nguồn | T01, T02 (có TVS) | hai pad VBUS gặp nhau phía bắc hàng pad; VBUS đi xuyên pad cathode của TVS rồi vào pad tụ bulk, không nhánh rẽ |
| USB-C có D+/D- | T03 (IC ESD), T22 (vào ESP32-S3), T24, T25, T28 (vào CH340C) | IC ESD đặt xuyên dòng; cặp đi cặp ngay từ hai pad kề nhau của connector (mục "Cặp vi sai") |
| Nguồn vào: chống ngược, OR hai nguồn, lọc | T04 (Schottky), T05 (P-MOS), T06 (OR), T07 (C-FB-C), T08 (header 3V3) | một hàng thẳng theo chiều dòng; nút OR nằm ngay trên pad tụ ra |
| LDO | T09, T12 (SOT-223), T10, T11 (SOT-23-5), T13, T14 (ngay sau USB-C), T15 (hai rail) | một hàng theo chiều dòng: tụ vào, LDO, tụ ra đứng phía tab; trunk +5V đi xuyên pad tụ vào rồi mới tới chân VIN |
| Đường tín hiệu ra ngoài board | T16 (R nối tiếp), T17 (TVS + R) | linh kiện bảo vệ đứng giữa đầu nối và phần còn lại, theo đúng thứ tự tín hiệu đi |
| Lõi MCU có chân (STM8) | T18, T19 (thêm LED), T20 (thêm nút), T48 (NTC) | NRST đi giữa hai hàng chân của chính chip, nguồn vòng phía nam; tụ nằm trên đường nguồn vào chân |
| Module ESP32-S3 | T21, T22 (USB native), T23 (UART0), T49 (ADC) | anten nhô khỏi mép board; cột 100n và tụ EN sát chân, cột 10u và R kéo ở ngoài; xoay module theo cổng bận nhất (T22: -90°) |
| USB-UART (CH340C) | T24, T25 (ESD + TVS), T26 (nối STM8), T27 (tự nạp ESP32), T28 (chạy 3V3) | cặp USB xuống đúng giữa kênh dưới thân SOIC-16; UART vào chân MCU từ phía ngoài để hai đường lồng nhau, không bắt chéo |
| Kênh MOSFET low-side | T29 (1 kênh), T30 (2), T31 (3, RGB), T32 (4), T33 (tải cảm + diode dập) | xoay MCU cho thứ tự chân PWM khớp thứ tự kênh; các kênh lặp lại cùng một bước; chỗ không hướng xoay nào khớp thì đổi lớp một lần (T32) |
| Transistor lái tải, công tắc high-side | T34 (NPN + còi), T36 (P-MOS lái bằng NPN) | chuỗi thẳng theo chiều dòng, chân D quay về tải |
| Dãy LED, dãy nút | T35 (4 LED), T46 (4 nút), T20 (1 nút) | các hàng lồng nhau cách 0.5 mm; bước nút chọn sao cho đường đi lên rơi đúng giữa khe hai nút kề nhau (T46: 9.6 mm) |
| RS-485 | T38, T39 (TVS), T40 (với ESP32) | A và B là ảnh gương qua điện trở đầu cuối; TVS đứng ngay sau connector; DE đi giữa hai hàng chân của chính SOIC-8 |
| I2C | T41 (header + pull-up), T42 (hai cổng với ESP32) | pull-up treo dưới trunk +3V3; hành lang giữa SDA và SCL để trống |
| microSD, SPI | T43 (khe thẻ + header), T44 (với ESP32), T45 (R nối tiếp gần nguồn phát) | bó tín hiệu ngược thứ tự thì vòng qua đầu hàng pad, không bắt chéo trong bó; mỗi đường một làn riêng, cách nhau 0.5 mm |
| Ngõ vào cách ly | T47 (PC817) | phía vào một bên, phía MCU một bên, opto ở giữa làm hàng rào |
| Cách các khối ghép với nhau | T37 (USB-C, CH340C, STM8, 3 MOSFET), T50 (USB-C, LDO, ESP32-S3, RS-485, microSD), T22, T27 | nguồn chạy dọc một cạnh; mỗi khối giao tiếp quay mặt ra connector của nó; lõi MCU đặt sau cùng trong các khối lớn |

Bảng đầy đủ kèm ảnh, kích thước và kỹ thuật chính của từng thiết kế ở [refdesigns/CATALOG.md](../refdesigns/CATALOG.md).

### Lấy gì, không lấy gì

- **Lấy thứ tự và hướng**: linh kiện nào đứng trước linh kiện nào trên đường tín hiệu và đường nguồn, IC quay hàng chân nào về phía nào. Đây là thứ quyết định có bắt chéo hay không.
- **Lấy con số đã đo**: khe pad–pad của vệ tinh, khoảng cách giữa các làn (0.5 mm), khe cặp vi sai, bề rộng track nguồn. Chúng nằm trong `plan.json` (mục `rules`) và `NOTES.md` của thiết kế.
- **Không chép toạ độ.** Board thật có kích thước và connector khác. Chép toạ độ từ một board 13 × 16 mm sang một board 60 × 60 mm cho ra một cụm dồn ở góc và những đường dài vô cớ.
- **Không ép một khối vào thiết kế chỉ phủ 60 %.** Đọc dòng "board không có": thiếu một TVS thì bố trí vẫn dùng được; thiếu chính linh kiện làm nên bài đó (T27 mà không có hai NPN) thì thiết kế đó không còn nói gì về khối này.

### Khối không có tham chiếu

Bộ tham chiếu chỉ phủ các họ linh kiện có trong 50 topology (bảng tra ở trên). Mọi linh kiện từ ba pad trở lên nằm ngoài các họ đó được `refkit.pick` in dưới dòng
"KHÔNG có thiết kế tham chiếu", kèm số pad và bước chân. Công cụ không đoán loại của chúng và không có lời khuyên riêng cho từng loại. Với những khối này:

1. Đọc mục layout trong datasheet của chính IC đó trước mọi thứ khác.
2. Áp các quy ước không phụ thuộc loại mạch của tài liệu này: thứ tự dòng nguồn, pad GND không đi dây, bụng linh kiện, khe giữa hai pad, còn chỗ thì giãn ra.
3. Ghi vào `unverified` của `plan.json` rằng khối đó không có tham chiếu.

### Thứ tự đặt các khối trên một board nhiều khối

1. **Đầu nối và linh kiện cơ khí** (vị trí do vỏ hộp quyết định). Mọi khối khác xếp theo chúng.
2. **Chuỗi nguồn**, từ đầu nối nguồn đi vào: bảo vệ → tụ bulk → ổn áp → tụ ra. Đặt dọc một cạnh board để trunk nguồn không cắt ngang vùng tín hiệu (T13, T15, T37).
3. **Khối giao tiếp nào có đầu nối riêng** (RS-485, USB, thẻ nhớ): đặt sát đầu nối của nó, quay hàng chân phía bus ra đầu nối, hàng chân phía logic vào trong board.
4. **Lõi MCU**: xoay để mỗi nhóm chân nhìn về khối nó phục vụ. Viết ra thứ tự chân ở cả bốn hướng xoay rồi chọn hướng ít bắt chéo nhất (mục "Bụng linh kiện", bước 2).
5. **Kênh lặp lại** (MOSFET, LED, nút): đặt một kênh, kiểm nó, rồi lặp lại với cùng một bước.
6. **Vệ tinh** của từng IC (mục "Thứ tự quyết định khi bố trí" ngay dưới đây).
7. Chạy `python -m refkit.gaps board.kicad_pcb --lanes --png lanes.png` trước khi vẽ track đầu tiên.

### Mỗi loại net đi theo hình nào

| Loại net | Hình đi | Mục |
|---|---|---|
| Nguồn | một chuỗi có thứ tự: nguồn cấp → (TVS) → pad tụ bulk → chia nhánh → pad tụ decoupling → chân tải; track đi **xuyên qua pad**, không đi thẳng rồi rẽ một nhánh vào tụ | "Thứ tự dòng nguồn" |
| GND | không có track: mỗi pad GND một – hai via đứng cạnh, nối qua vùng đổ đồng | "Nối đất" |
| Cặp vi sai | hai đường đi cặp bằng một đường tâm, khe không đổi, tách ra đối xứng ở hai đầu | "Cặp vi sai" |
| Bó tín hiệu song song (SPI, SD, UART, PWM nhiều kênh) | các làn lồng nhau theo đúng thứ tự pad ở hai đầu, cách nhau 0.5 mm; bó bị ngược thứ tự thì cả bó vòng qua đầu hàng pad | "Kỹ thuật đi dây", T44, T26, T35 |
| Kênh lặp lại (MOSFET, LED, nút) | mỗi kênh cùng một hình và cùng một bước; kênh nào không khớp được thì chỉ kênh đó đổi lớp | T32, T35, T46 |
| Tín hiệu đơn | đường ngắn nhất theo phương ngang, dọc, 45° mà không đi qua bụng linh kiện nào và không chui khe hẹp | "Bụng linh kiện", "Khe giữa hai pad của hai linh kiện" |

## Thứ tự quyết định khi bố trí

Làm theo thứ tự này; mỗi bước chỉ được dùng tự do mà bước trước để lại.

1. **Connector trước**, vì cạnh của chúng đã bị topology cố định (`edge`). Chọn góc quay sao cho thứ tự chân của connector trùng thứ tự chân của IC nó nối tới.
   Ví dụ T09: xoay header 180° để `+5V` ở dưới, `GND` ở trên, trùng với VIN dưới / GND trên của SOT-223: không net nào bắt chéo.
2. **IC chính**: quay sao cho mỗi cột chân nhìn về connector mà nó phục vụ. T38: SP3485 xoay 180° để A/B nhìn ra bus, RO/DI nhìn về MCU.
3. **Vệ tinh có pad đích** (`target`): đặt pad cùng net **thẳng hàng** với pad đích, khe hở trong ngưỡng "good" của loại đó. Tụ nằm *trên* đường nguồn đi vào chân IC, không nằm bên cạnh nó: track đi **xuyên qua pad tụ** rồi mới tới chân, không đi thẳng rồi rẽ một nhánh vào tụ, và không vào chân trước rồi mới ra tụ. Thứ tự trên cả net nguồn là **nguồn cấp → TVS → tụ bulk → (chia nhánh) → tụ decoupling → chân tải**: đặt TVS và tụ bulk ngay sau pad nguồn, trên đường đi, trước khi nghĩ tới tải (mục "Thứ tự dòng nguồn" bên dưới; `python -m refkit.flow` kiểm).
4. **Kiểm giao cắt ratsnest** (`P_CROSS`). Giao cắt còn lại phải có lời giải cụ thể bằng **cách xếp linh kiện**: xoay IC cho thứ tự chân khớp thứ tự nơi nhận, đổi góc một connector, dời linh kiện sang phía bên kia đường, nới khe giữa hai linh kiện cho track đi giữa chúng. Không được giải bằng cách cho track luồn giữa hai pad của một linh kiện (xem "Bụng linh kiện" bên dưới). Chỉ khi chứng minh được mạch không vẽ phẳng được mới đổi lớp. Không có lời giải thì quay lại bước 1.
5. **Kích thước board** quyết định sau cùng, từ courtyard thật. Không tin `board.w_mm` của dataset (xem `EVALUATION.md` mục D3).

## Kỹ thuật đi dây đã dùng trong `refdesigns/`

| Kỹ thuật | Khi nào | Ví dụ | Số liệu |
|---|---|---|---|
| Nguồn đi **qua pad tụ** rồi mới vào chân IC | mọi tụ decoupling, tụ LDO | T10: `J1.1 → C1.1 → U1.1` là một đoạn thẳng | đường đồng tụ–chân 2.16 mm |
| **Một đường nguồn có thứ tự**: pad nguồn → TVS → tụ bulk → tải | mọi net nguồn | T13: pad VBUS → pad cathode TVS → pad tụ bulk → pad tụ vào → chân VIN, một trunk thẳng dọc cạnh W | 95 tụ, 10 TVS trên net nguồn của 43 thiết kế đều nằm trên đường (`refkit.flow`) |
| **Còn chỗ thì giãn ra**: làn song song cách nhau 0.5 mm, track cách pad khác net và mép board 0.5 mm, hoặc đứng giữa hành lang | mọi track: ngoài vùng thoát 1.5 mm quanh pad của nó với mọi đồng khác net; trong vùng thoát với đồng của linh kiện khác | T24: cặp USB đúng giữa kênh dưới thân CH340C (1.125 mm mỗi bên), hai làn UART cạnh W cách nhau, cách tụ V3 và cách mép board 0.5 mm | 0 đoạn bị ép trên 1668.5 mm track ngoài vùng thoát và 0 đoạn bị chèn trên 1399.5 mm trong vùng thoát của 50 thiết kế (`refkit.room`); trước: 392.7 mm, 161 đoạn và 82.1 mm, 71 đoạn |
| Hai pad VBUS của USB-C **gặp nhau trước mọi linh kiện** | connector có hai pad nguồn | mọi thiết kế USB: tuyến nối phía bắc hàng pad, 0.4 mm, thắt 0.25 mm ở hai chỗ lách qua lỗ định vị; chỉ một pad có đường đi tiếp | 10.3 mΩ; hai cổ thắt 0.79 mm, tổng 1.6 mm (luật bề rộng cho 2 mm) |
| Tụ ra của LDO SOT-223 đứng **phía tab** | tải lấy nguồn từ tab | T12: chân VOUT → tab → pad tụ ra → R → LED | khe tab–tụ 0.53 mm; tụ dưới tab (T22, T27, T50): 1.98 mm |
| Net của **chính IC** đi giữa hai hàng chân của nó | chân cần nối nằm ở cột quay lưng lại nơi nhận | T38: `+3V3` và `DE` dưới SOIC-8; T18: `NRST` dưới TSSOP-20; T10: `EN` nối `VIN` dưới SOT-23-5 | khe giữa hai hàng pad: SOIC 3.0 mm, TSSOP-20 4.25 mm, SOT-23-5 0.95 mm; ghi nhận ở `under_own`, không chặn |
| **Xoay IC** cho thứ tự chân khớp thứ tự nơi nhận | nhiều chân của một IC đi tới một hàng kênh hay một connector | T31: STM8 xoay -90°, ba chân PWM theo thứ tự PA3 - PD3 - PD4 trùng thứ tự ba kênh | 0 via PWM; bản trước cho PWM3 chui giữa hai pad của bốn điện trở |
| Nguồn đi **vòng theo mép board**, ngón đi lên giữa các linh kiện | đường nguồn ngang cắt các cột tín hiệu dọc | T46: thanh cái +5V dọc mép W-S-E, ba ngón giữa bốn nút; T20; T33: +5V vòng phía nam hàng chân connector | khe giữa pad hai nút 1.3 mm cho ngón 0.4 mm; 0 via |
| **Không** đi giữa hai pad của điện trở, tụ, diode | một net muốn băng qua một linh kiện khác net | T26: hai đường UART vào chân từ phía ngoài nên không còn phải đổi chỗ; T27: mạch tự nạp không phẳng, hai via trên DTR | lỗi chặn `under_body`; trước lần soát thứ năm có 45 chỗ ở 19 thiết kế |
| **Hai chữ U lồng nhau** tại USB-C | nối A6–B6 và A7–B7 mà không via | T24: D+ nối phía bắc hàng pad, D− nối phía nam; net đi tiếp tách khỏi chữ U tại một điểm gập, không vẽ đè lên nhánh của chữ U | lệch cặp 0.60 mm, 0 via |
| **Cặp vi sai viết bằng một đường tâm** | hai net lớp `diff` có chỗ để đi cạnh nhau | T24: D+/D− rời hai pad kề nhau B6/A7 và đi cặp 10.3 mm xuống dưới thân CH340C; T25: sau IC ESD hai đường chụm lại rồi mới đi cặp | hai track 0.25 mm, khe 0.25 mm; T24 đi cặp 62.9 % chiều dài (trước lần soát thứ ba là 5.7 %) |
| Vào pad từ **đầu trong** | thứ tự cặp tín hiệu ngược với thứ tự chân | T24: D+/D− vào chân 5/6 của CH340C từ dưới thân | thay cho một cặp via đổi chỗ |
| **Chân xuyên lỗ làm via** | pad GND dán nằm cạnh chân vỏ/chân header | T01: pad GND của USB-C cách chân vỏ 0.27 mm trên vùng đổ đồng | 0 via thêm, 0 track |
| Via GND **ngay cạnh pad, không track** | mọi pad GND dán | mọi thiết kế: 295 via cho 388 pad GND dán | mép via cách mép pad 0.13–0.93 mm, trung vị 0.27 mm; mỗi pad không quá hai via |
| **Via chắn và via khâu đặt theo luật**, không ghi từng toạ độ | mọi thiết kế có zone GND hai lớp | T37: 28 via chắn dọc hai bên trunk +5V, 15 via khâu theo lưới 5 mm ở phần board còn trống | 233 via chắn + 243 via khâu ở 50 thiết kế; mọi chỗ đặt được via khâu có chỗ nối đất trong 3.6 mm (`refkit.stitch`) |
| **Một via cho hai pad GND kề nhau** | hai pad GND cách nhau 0.9–1.3 mm | T10: via giữa chân GND của LDO và tụ vào; T18: via giữa chân VSS và tụ VCAP; T01: via giữa hai điện trở CC | mỗi pad cách via 0.2–0.45 mm |
| Via trong **hốc giữa bốn pad** | pad GND bị vây kín mọi phía | T21: via chung của tụ 10u và tụ 100n của module | 0.13 mm tới hai pad GND, 0.24 mm tới pad +3V3; không dời linh kiện nào |

Bảng trên là các kỹ thuật của 8 thiết kế đầu tiên cộng cách nối đất dùng ở cả 50. Toàn bộ các bài toán đi dây gặp ở 50 thiết kế, kèm cách giải và nơi dùng, ở [`refdesigns/PROBLEMS.md`](../refdesigns/PROBLEMS.md).

Quy tắc hình học:

- Không gập 90°. Dùng `d:` / `s:` hoặc `ne/nw/se/sw` để vát 45°. Bộ chấm đếm góc ≥ 90° (`R_CORNER`).
- **Vào pad cho thẳng.** Track cắt mép một pad chữ nhật phải **vuông góc với mép và nằm trên trục pad**; chỗ gập đầu tiên cách mép pad ít nhất nửa bề rộng track,
  để đồng của đoạn chéo không lấn vào pad. Hai pad lệch nhau thì độ lệch dồn vào **một** đoạn chéo 45° nằm giữa khe hai mép pad: token `z:` tính đúng chỗ đó
  và báo lỗi khi khe không đủ. Khe không đủ thì **dời linh kiện** cho hai tâm pad thẳng hàng hoặc cho khe rộng ra; không kéo đoạn chéo vào góc pad.
  Pad tròn nhận track hướng tâm theo bội số 45° bất kỳ. Pad ô-van (chân vỏ USB-C, chân JST) chỉ được cắt bằng đoạn song song với một trục của pad.
  Mép pad dài từ 1.4 mm (tab SOT-223, pad diode SMA) được vào vuông góc lệch trục khi cả bề rộng track còn cách hai đầu mép 0.1 mm; 50 thiết kế ở đây không dùng tới ngoại lệ này.
- **Cặp vi sai đi như một cặp.** Hai net lớp `diff` viết bằng **một** route `"pair"`: một đường tâm, công cụ sinh hai track song song, khe không đổi, gập cùng lúc.
  Không viết thành hai route rời rồi trông cho chúng song song. Cặp tách ra ở đâu thì ở đó phải có lý do nhìn thấy được trên board: hai pad của connector,
  hai kênh của IC ESD, hai chân của IC đích. Đo lại bằng `python -m refkit.diffpair`; phần không ghép được ghi vào `accepted`. Xem mục "Cặp vi sai" bên dưới.
- Mọi đoạn nằm đúng phương ngang, dọc hoặc chéo 45°. Hai pad cần nối mà lệch nhau 0.05 mm thì **dời linh kiện**, không kéo một đoạn xiên:
  pad của R 0603 cách tâm 0.825 mm, của C 0603 0.775 mm, của 0805 0.95 mm, nên một R và một C đặt cùng tung độ thì pad của chúng lệch nhau 0.05 mm. Bộ chấm trừ điểm đoạn lệch quá 0.5° (`R_OFF_ANGLE`).
- Track bắt đầu và kết thúc đúng tâm pad, tâm via, hoặc một điểm nằm trên trục track cùng net. Track đi qua một pad thì đi qua tâm pad đó.
- Không để lại mẩu track ngắn hơn 0.12 mm: chọn điểm gập sao cho đoạn chéo kết thúc đúng tâm pad (ví dụ `x=6.6` thay cho `x=6.65` trước `d:C2.1`).
- Không vẽ đè lên đoạn đã có. Muốn tách nhánh thì bắt đầu route mới tại một điểm gập hoặc một điểm trên trục của route cũ.
- Chỗ lệch giữa hai bước chân (1.27 mm của IC, 2.0 hay 2.54 mm của connector) dồn vào **một** đoạn chéo, không chia thành nhiều bậc nhỏ; đoạn chéo đó nằm giữa hai pad, không nằm vắt qua mép pad.
- Via không đè lên pad dán, và đồng của via cách mép pad cùng net ít nhất 0.1 mm để còn chỗ cho dải solder mask (ở 50 thiết kế này: 0.15 mm trở lên, trừ 13 via ở 0.125–0.127 mm: via GND dưới thân IC ESD của USB, via GND trong hốc giữa hai tụ của module ESP32, và via +3V3 đáp ngay ngoài pad tụ V3 của T27). Track đi dọc trục một pad thì không rộng hơn pad: rời pad bằng bề ngang pad rồi mới mở rộng.
- **Pad GND không đi dây.** Không route nào của net GND có `path`: mỗi pad GND dán nối qua vùng đổ đồng tới một via đặt ngay cạnh nó (`via_at`), hoặc tới một chân
  xuyên lỗ GND nằm sát nó. Xem mục "Nối đất" bên dưới.
- **Không track nào đi qua bụng một linh kiện khác net**: không luồn giữa hai pad của điện trở, tụ, diode; không đi dưới thân SOT-23 hay IC của net khác. Thiếu chỗ thì xếp lại linh kiện. Xem mục "Bụng linh kiện" bên dưới.
- **Dòng nguồn có thứ tự.** Trên mỗi net nguồn: pad nguồn → pad TVS → pad tụ bulk → tải; tụ decoupling đứng giữa nhánh của nó và chân IC. Track đi xuyên pad của từng linh kiện đó; không nhánh nào rẽ vào một tụ hay một TVS rồi quay ra, và không tải nào lấy nguồn ở phía trước tụ bulk. Xem mục "Thứ tự dòng nguồn" bên dưới.
- **Còn chỗ thì giãn ra.** Ngoài vùng thoát 1.5 mm quanh pad của nó, track cách đồng khác net (pad, track, via, mép board) ít nhất 0.5 mm, hoặc đứng giữa hành lang khi hành lang hẹp hơn thế; trong vùng thoát, chỉ đồng của chính linh kiện track đang rời mới được đứng gần hơn 0.5 mm; cặp vi sai tính như một dây. Khe 0.2 mm của DRC là mức tối thiểu để thoát pad, không phải bước xếp làn. Xem mục "Chỗ trống quanh track" bên dưới.
- B.Cu để trống cho mặt GND. Chỉ đổi lớp khi đã thử hết các cách xếp linh kiện ở bảng trên và chỉ ra được vì sao mạch không vẽ phẳng được; ghi lý do và cái giá vào `why` và `accepted`.
- Bề rộng: tín hiệu 0.25 mm; nguồn ≥ 0.4 mm, chỉ thắt cổ ≤ 2 mm khi vào pad nhỏ; đường mang dòng tải 0.8 mm.
- Đồng dưới thân một linh kiện là hợp lệ về DRC nhưng **phải ghi vào `unverified`** nếu chưa đối chiếu bản vẽ của linh kiện đó (connector, module có anten).

## Cú pháp `plan.json`

```json
{
 "topology": "T10",
 "board": {"w": 12.5, "h": 7.2, "why": "…"},
 "placement": {"U1": {"at": [8.0, 3.5], "rot": 0, "why": "…"}},
 "zones": [{"net": "GND", "layers": ["F.Cu", "B.Cu"], "solid": true, "why": "…"}],
 "stitch": {"net": "GND", "grid_mm": 5.0, "reach_mm": 3.6, "fence_reach_mm": 2.5, "fence_classes": ["power", "diff"], "gap_mm": 0.5, "edge_mm": 0.5, "via_mm": [0.6, 0.3], "why": "…"},
 "routes": [{"net": "+5V", "layer": "F.Cu", "width": 0.5, "path": ["J1.1", "C1.1", "U1.1"], "why": "…"},
            {"net": "GND", "via_at": ["C1.2", "s 1.05"], "why": "…"}],
 "accepted": ["điểm bị trừ nào được chấp nhận và vì sao"],
 "unverified": ["cái gì chưa kiểm"]
}
```

Gốc toạ độ ở góc trên trái của board, mm, Y hướng xuống. `rot` theo KiCad (dương = ngược chiều kim đồng hồ).
Với footprint hai chân nằm ngang ở `rot: 0`, `rot: -90` đưa pad 1 lên trên, `rot: 90` đưa pad 1 xuống dưới.

Token của `path` (đọc từ trái sang phải, token đầu là điểm xuất phát):

| Token | Nghĩa |
|---|---|
| `"J1.A5"` | tâm pad A5 của J1 |
| `"J1.SH#2"` | pad thứ 2 trong các pad cùng mang số SH (bắt buộc ghi `#n` khi trùng số) |
| `"U1.3@0.4,-0.2"` | lệch khỏi tâm pad (dx, dy) |
| `[12.5, 7.0]` | điểm tuyệt đối |
| `"n 1.2"`, `"e"`, `"s"`, `"w"` | đi thẳng 1.2 mm theo hướng đó |
| `"ne 0.5"`, `"nw"`, `"se"`, `"sw"` | chéo 45°, 0.5 mm theo mỗi trục |
| `"x=9.0"`, `"x=R1.1"` | đi ngang tới hoành độ đó |
| `"y=4.2"`, `"y=R1.1"` | đi dọc tới tung độ đó |
| `"d:R1.1"` | tới đích: đoạn chéo 45° trước, rồi đoạn thẳng (đừng dùng khi đang đứng trong một pad chữ nhật: đoạn chéo sẽ cắt mép pad đó) |
| `"s:R1.1"` | tới đích: đoạn thẳng trước, rồi đoạn chéo 45° (đừng dùng khi đích là pad chữ nhật: đoạn chéo sẽ đâm vào pad) |
| `"z:R1.1"` | vào pad cho thẳng: đoạn thẳng, **một** đoạn chéo 45° nuốt hết độ lệch, rồi đoạn thẳng vào tâm pad theo trục pad. Đoạn chéo được đặt chính giữa khe giữa mép pad vừa rời và mép pad đích; khe hẹp hơn độ lệch cộng bề rộng track thì báo lỗi |
| `"via"` | đặt via tại đây và đổi lớp |
| `"w=0.5"` | đổi bề rộng từ đây |
| `"layer=B.Cu"` | đổi lớp không qua via (chỉ trên chân xuyên lỗ; hoặc quay lại F.Cu sau một via GND) |

`d:`, `s:` và `z:` vẫn là quyết định của người viết: chúng chỉ là cách ghi gọn hai hoặc ba đoạn có hình dạng xác định, không tìm đường. `z:` cần kích thước pad nên chỉ dùng được khi biên dịch bằng `refkit.plan`.

Một route có `via_at` thay cho `path` **chỉ đặt một via, không vẽ track**: `via_at` là lời chỉ chỗ gồm điểm đầu (pad mà via phục vụ) rồi các bước đi như một tuyến, và via nằm ở điểm cuối
(`["C1.2", "s 1.05"]`: 1.05 mm phía nam tâm pad C1.2; `["U1.7", [6.2, 6.9]]`: tại toạ độ đó). Nó không nhận `via`, `w=` hay `layer=`. Trong Python: `d.gv("C1.2", "s 1.05", why="…")`.
Zone nhận thêm `"clearance"` (khe giữa đồng đổ và đồng khác net, mặc định 0.25 mm) và `"rect"` (chỉ đổ trong một hình chữ nhật, như phía MCU của T47).
`"stitch"` là luật đặt via khâu và hàng via chắn, không phải danh sách via: `refkit.plan` tính chỗ đứng của từng via từ luật đó sau khi vẽ xong mọi route, rồi mới fill zone (mục "Via khâu và hàng via chắn").

Một cặp vi sai là **một** mục trong `routes`, viết bằng đường tâm của cặp:

```json
{"pair": ["USB_DP", "USB_DN"], "from": ["J1.B6", "J1.A7"], "path": ["y=18.035"],
 "tails": [["sw 0.3", "U1.5"], ["y=19.305", "sw 0.3", "U1.6"]], "width": 0.25, "gap": 0.25, "why": "…"}
```

| Trường | Nghĩa |
|---|---|
| `pair` | hai net, theo thứ tự của `from` và `tails` |
| `from` | điểm đầu của từng net (pad hoặc toạ độ). Hai điểm phải cách nhau đúng `width + gap` và nằm vuông góc với hướng đi đầu tiên; sai thì báo lỗi |
| `path` | token của **đường tâm**, bắt đầu từ trung điểm của hai điểm đầu. Dùng mọi token ở bảng trên trừ `via`, `w=`, `layer=`; mỗi chỗ gập không quá 90° |
| `tails` | phần mỗi net tự đi tiếp từ cuối đoạn đi cặp tới pad của nó (toả ra hai chân IC). Token như một route thường |
| `width`, `gap` | bề rộng mỗi track và khe đồng–đồng giữa hai track, mặc định 0.25 và 0.25 mm |

`refkit/route_lang.py` (`expand_pair`) dựng hai track cách đường tâm mỗi bên `(width + gap) / 2`. Tại chỗ gập, track phía ngoài dài hơn track phía trong
`2 × (width + gap) × tan(góc gập / 2)`: 0.41 mm cho một chỗ gập 45° ở bước 0.5 mm. Công cụ cặp vi sai nào cũng vậy; muốn bù thì gập ngược lại ở chỗ khác
hoặc bù ở chữ U của connector (T28). Toạ độ được làm tròn tới 0.1 µm nhưng mỗi đoạn giữ đúng phương ngang, dọc hoặc chéo 45°, vì DRC của KiCad chỉ tính
hai đoạn là ghép cặp khi chúng song song tuyệt đối.

## Cặp vi sai

KiCad có công cụ đi cặp vi sai: **Route → Route Differential Pair** (phím 6), kèm các công cụ chỉnh chiều dài và độ lệch của cặp. Chúng chỉ chạy tương tác:
người vẽ bấm chuột trên canvas, bộ định tuyến đẩy–lách chạy theo con trỏ. Trên KiCad 10.0.4 đã thử ba đường gọi không cần giao diện và không đường nào tới được nó:
`kicad-cli pcb` chỉ có `drc`, `export`, `import`, `render`, `upgrade`; `pcbnew` Python không lộ bộ định tuyến (chỉ có kiểu dữ liệu `DIFF_PAIR_DIMENSION`);
IPC API đọc và ghi item, còn `RunAction` của nó chỉ bật một công cụ trong cửa sổ đang mở (KiCad ghi rõ đó không phải API), bật xong vẫn phải có người đưa chuột.
`plan.json` được biên dịch không giao diện, nên **không gọi được công cụ đó**.
Thay vào đó có ba việc, và cả ba đều kiểm được:

1. **Viết cặp bằng một đường tâm** (route `"pair"`, xem "Cú pháp `plan.json`"). Hình học cùng kiểu với thứ công cụ của KiCad vẽ ra: hai track cùng bề rộng, khe không đổi, gập cùng lúc,
   toả ra ở hai đầu. Khác ở chỗ mọi toạ độ vẫn do người viết quyết định và ghi lý do. Nó chưa được so với đầu ra thật của công cụ đó, vì không chạy được công cụ.
2. **Net class `DiffPair`** trong `board.kicad_pro` (DP Width 0.25 mm, DP Gap 0.25 mm) cho các cặp KiCad nhận ra theo tên net. Ai mở board trong KiCad và bấm phím 6 lên D+
   sẽ được đúng bề rộng và khe đó, không phải mặc định của KiCad.
3. **Đo lại bằng phép đo của chính KiCad.** `refkit/diffpair.py` chép lại phép kiểm cặp vi sai trong DRC của KiCad 10.0.4 (`drc_test_provider_diff_pair_coupling.cpp`) bằng Python thuần,
   và với `--kicad` thì chạy luôn `kicad-cli pcb drc` với luật dò `diff_pair_gap` / `diff_pair_uncoupled` / `skew` trên một bản sao của board rồi so hai kết quả.
   Con số của KiCad được lưu trong `pairs.json` cạnh board; `python -m refkit.reference check` (và CI) kiểm rằng phép đo Python trên đúng file đó cho cùng con số.

```
python -m refkit.diffpair board.kicad_pcb                          # mọi cặp KiCad nhận ra theo tên net
python -m refkit.diffpair board.kicad_pcb --pair RS485_A RS485_B    # thêm một cặp gọi đích danh
python -m refkit.diffpair board.kicad_pcb --kicad --json pairs.json # đo cả bằng DRC của KiCad, lưu lại
```

KiCad coi hai đoạn track là **ghép cặp** khi: cùng lớp; hai đường thẳng chứa chúng không cắt nhau (song song tuyệt đối trên toạ độ nanomet, hoặc lệch ít tới mức giao điểm nằm ngoài ±2147 mm);
có hình chiếu chung; và thanh nối hai điểm gần nhất không chạm đồng nào khác, trừ pad mà chính hai track đó đi ra và track nối trực tiếp vào đầu mút của chúng.
Chiều dài không ghép cặp = chiều dài net dài hơn trừ tổng các đoạn ghép cặp có khe nằm trong cửa sổ của luật. `refkit` dùng cửa sổ **khe ≤ 0.3 mm** (`diff_tight_gap_mm` trong `limits.json`):
ở 9 cặp USB trên 6 board ngoài, khe chính của đoạn đi cặp là 0.20–0.30 mm.

| Thiết kế | Chiều dài (mm) | Trước (commit `ed14abf`) | Sau | Lệch chiều dài trước → sau (mm) |
|---|---|---|---|---|
| T24, T26, T27, T37: USB-C → CH340C | 15.70 | đi cặp 0.91 mm = 5.7 %; còn 9.24 mm song song nhưng khe 0.5 mm | **10.34 mm = 65.9 %**, khe 0.25 mm | 0.73 → 0.60 |
| T28: USB-C → CH340C xoay 180° | 14.13 | 1.29 mm = 8.9 %; 6.05 mm song song ở khe 0.5 mm | **8.84 mm = 62.6 %**, khe 0.25 mm | 0.63 → 0.34 |
| T25: USB-C → IC ESD → CH340C | 15.97 | 1.00 mm = 6.0 % | **4.59 mm = 28.8 %**, khe 0.25 mm | 0.72 → 0.01 |
| T03: USB-C → IC ESD | 8.80 | 1.00 mm = 11.4 % | không đổi | 0.82 |
| T22: USB-C → IC ESD → ESP32-S3 | 11.71 | 1.00 mm = 8.6 % | không đổi | 0.56 |
| 9 cặp USB trên 6 board ngoài | 5.99–43.18 | | 7.2–86.8 %, trung vị 56.2 %; khe chính 0.20–0.30 mm | 0.00–2.82 |

Sau lần soát thứ bảy (thứ tự dòng nguồn) chỉ cặp của T27 đổi: CH340C lùi xuống 1.3 mm nhường chỗ cho cột nguồn, cặp dài 17.00 mm, đi cặp 11.64 mm = 68.5 %, lệch vẫn 0.60 mm. Năm thiết kế kia giữ nguyên số ở bảng.

Sau lần soát thứ tám (chỗ trống quanh track) cặp đi **đúng giữa kênh** dưới thân CH340C (tâm chip nằm trên trục cặp), nên hai đuôi rẽ vào chân 5/6 dài thêm 0.75 mm: T24, T26, T37 dài 15.84 / 16.45 mm, đi cặp 10.34 mm = 62.9 %;
T27 17.14 / 17.75 mm, 11.64 mm = 65.6 %; T28 (chéo sang W 0.6 mm thay cho 0.4) 14.08 / 14.42 mm, 9.13 mm = 63.3 %; T25 không đổi (28.8 %). Lệch chiều dài như cũ. Bảng trên là số của lần soát thứ ba.

Cả 8 cặp của thiết kế tham chiếu và 11 cặp KiCad nhận ra trên board ngoài (9 USB, 2 Ethernet) đều cho **cùng chiều dài không ghép cặp** ở hai phép đo, tới 0.1 µm.

![T25 trước và sau](img/cap-vi-sai-truoc-sau-T25.png)

![T24 trước và sau](img/cap-vi-sai-truoc-sau-T24.png)

Chỗ cặp **không** ghép được, và vì sao:

- **Connector USB-C 16 chân**: mỗi đường dữ liệu có hai pad (A6/B6, A7/B7) xen kẽ nhau, phải nối lại bằng chữ U. Phần đó là đồng của một net, không có net kia đi cùng.
- **IC ESD xuyên dòng** (USBLC6-2SC6): hai kênh vào ra ở hai cột chân cách nhau 1.9 mm. T25 chụm hai đường lại sau IC và đi cặp 3.6 mm. T22 chỉ còn 2.2 mm từ IC tới chân module
  (bước chân 1.27 mm); T03 không có nơi nhận, cặp kết thúc ở IC. Board ngoài cũng vậy ở đúng đoạn này: connector → IC ESD đi cặp 14.7 % ở ez-uart-adapter và 15.9 % ở RP2040-designguide
  (cùng connector và cùng IC ESD với thiết kế ở đây); cặp USB của devkit ESP32-S3 (HeyPCB) 7.2 %.
- **Hai chân IC đích** cách nhau 1.27 mm: cặp phải toả ra 0.4–1.3 mm trước khi vào pad.
- **RS-485** (T38, T39, T40, T50): `RS485_A`/`RS485_B` là tên do dataset đặt; KiCad chỉ nhận cặp có hậu tố `+`/`-` hoặc `P`/`N`, nên công cụ cặp vi sai và các ràng buộc `diff_pair_*` của nó
  bỏ qua hai net này. Ở đây A và B đi đối xứng (lệch 0.00 mm), song song cách nhau 1.7 mm hai bên điện trở đầu cuối 120 Ω, chụm về 0.97 mm ở chân 6/7 của SP3485.
  Ba board RS-485 ngoài đi cặp 0 %, 0 % và 31 % chiều dài. Muốn dùng công cụ của KiCad cho RS-485 thì phải đổi tên net trong dataset (ví dụ `RS485_P`/`RS485_N`): việc của chủ repo.

Giới hạn vật lý, không phải do cách vẽ: hai track 0.25 mm khe 0.25 mm trên board 2 lớp 1.6 mm có trở kháng vi sai ước lượng 154 Ω (IPC-2141; ngoài vùng chính xác của công thức),
không phải 90 Ω của chuẩn USB, và chồng lớp này không cho phép chỉnh về 90 Ω với bề rộng track dùng được. Đường dài nhất 16 mm, trễ khoảng 0.1 ns, ngắn về điện so với cạnh 4–20 ns
của USB full-speed (CH340C, USB gốc của ESP32-S3), nên chấp nhận được; không áp dụng cho high-speed. Lệch chiều dài ở bảng trên là hiệu **tổng đồng** của hai net, kể cả chữ U của connector;
lệch thật giữa hai đường tín hiệu còn tuỳ chiều cắm đầu USB-C và chưa được tính riêng.

## Nối đất: pad GND không đi dây

Quy ước của bộ tham chiếu, theo yêu cầu của chủ repo: **không vẽ track nào cho net GND; đặt via gần pad và đổ zone**. Zone GND đổ cả hai lớp. Mỗi pad GND dán nối qua
vùng đổ đồng F.Cu tới một via nằm ngay cạnh nó, via đưa nó xuống mặt B.Cu. Chân xuyên lỗ GND (chân header, chân vỏ connector) tự nó nối hai lớp nên pad nằm sát nó
không cần via riêng. 50 thiết kế hiện có 0 đoạn track GND (trước là 486 đoạn, 577.7 mm), 295 via GND đứng cạnh pad cho 388 pad GND dán (cộng 476 via chắn và via khâu do trình biên dịch đặt, xem mục "Via khâu và hàng via chắn").

Cách này chỉ chạy được khi năm điều sau cùng đúng; `refkit/plan.py` đặt ba điều đầu, `python -m refkit.reference check` kiểm cả năm:

| Điều kiện | Giá trị | Vì sao |
|---|---|---|
| Zone nối đặc vào pad | `"solid": true` | nan nhiệt là bốn cổ hẹp nằm đúng trên đường hồi; pad nhỏ bị kẹp còn thiếu nan (`starved_thermal`) |
| Khe hở của zone | 0.25 mm (`"clearance"`, `ground_house.zone_clearance_mm`) | mặc định của KiCad là 0.5 mm. Tâm đầu pad VSS của TSSOP-20 bước 0.65 mm chỉ cách góc hai pad bên cạnh 0.45 mm, nên với 0.5 mm đồng đổ không chạm được đầu pad ở bất kỳ điểm nào và DRC báo chưa nối; với 0.25 mm nó chạm trọn bề ngang pad. 12 board ngoài dùng 0.2–0.508 mm, nhiều nhất là 0.254 mm |
| Khe giữa vùng đổ và một **track rộng w** | bằng w, tối thiểu là khe hở gốc 0.25 mm (`ground_house.pour_gap_over_track_width` = 1.0; `board.kicad_dru`) | yêu cầu của chủ repo: "pour zone cho trace nguồn với độ rộng w thì clearance phải bằng với w". Xem mục "Khe đồng đổ quanh track" bên dưới |
| Mỗi pad có via hoặc chân xuyên lỗ GND **nhìn thẳng tới được trên đồng** | mép pad tới mép via ≤ 1.0 mm (`ground_house.tie_max_mm`) | "gần" phải đo được. Via ở gần mà giữa nó và pad có đồng khác net (một pad, một track) thì đồng đổ phải đi vòng: không tính. Ở 50 thiết kế: trung vị 0.27 mm, 383/388 pad trong 0.5 mm, xa nhất 0.93 mm |
| Đồng đổ **phủ kín vành** của mọi via GND | vành via hở khỏi đồng đổ không quá 0.06 mm (`ground_house.via_uncovered_max_mm`) | via đặt sát một track rộng vẫn qua DRC (luật đồng–đồng chỉ đòi 0.2 mm) nhưng nằm trong dải đồng đổ đã lùi khỏi track đó: pad cạnh nó không còn nối với nó qua vùng đổ. 0.06 mm = khe hở gốc 0.25 mm trừ 0.2 mm, cộng sai số làm tròn |

Chọn chỗ đặt via, theo thứ tự ưu tiên:

1. Pad đã nằm sát một chân xuyên lỗ GND (dưới 1 mm): không cần via (pad GND của USB-C và chân vỏ, 60 pad ở 50 thiết kế).
2. Hai pad GND kề nhau (tụ và chân GND của IC nó phục vụ): **một via trong khe giữa hai pad**, cách mỗi pad 0.15–0.45 mm. Vòng tụ–chân khép kín ngay trên đồng đổ F.Cu, via đưa cả hai xuống B.Cu
   (AP2112K: chân GND và tụ vào; AMS1117: chân GND và tụ ra; STM8: chân VSS và tụ VCAP; hai điện trở CC của USB-C).
3. Ngay ngoài đầu pad, về phía chân GND của connector hoặc phía dòng hồi đi về (chân S của MOSFET, anode của TVS).
4. Dưới thân linh kiện khi bốn phía ngoài đã kín (chân 1 và 40 của module ESP32, pad GND của nút nhấn, pad vỏ của khe thẻ). Ghi vào `unverified` nếu chưa đối chiếu bản vẽ của linh kiện.
5. Hốc giữa các pad, khi không còn chỗ nào khác; khe tới pad cùng net không dưới 0.1 mm.

Ở mọi trường hợp, via phải đứng **ngoài dải lùi** của các track rộng quanh nó: tâm via cách mép một track rộng w ít nhất w + bán kính via
(track 0.4 mm: 0.7 mm; 0.5 mm: 0.8 mm; 0.8 mm: 1.1 mm với via 0.6 mm). Pad GND nằm sát một track rộng thì đặt via ở phía bên kia của pad.

Công cụ chỉ **tính khe hở**, không tự đặt via; toạ độ vẫn do người viết chọn và ghi lý do:

```
python -m refkit.ground board.kicad_pcb --pads           từng pad GND dán: có track không, via gần nhất cách bao xa, có nhìn thẳng tới không
python -m refkit.ground board.kicad_pcb --spots U1.7     24 vị trí quanh pad (8 hướng x 3 cự ly) kèm khe hở còn dư và vật cản gần nhất
python -m refkit.ground board.kicad_pcb --via 6.2,6.9    khe hở còn dư của một via đặt tại toạ độ đó (thêm --pad-gap 0.1 để thử hốc hẹp)
python -m refkit.ground board.kicad_pcb --house          kiểm cả board theo quy ước; mã thoát 1 nếu vi phạm
python -m refkit.ground board.kicad_pcb --islands        từng đảo đồng GND của từng lớp: diện tích, số via, số chân xuyên lỗ, pad dán nằm trên nó
python -m refkit.ground board.kicad_pcb --pour           khe nhỏ nhất giữa đồng đổ và track theo từng bề rộng track; via GND nào bị hở khỏi đồng đổ
python -m refkit.ground board.kicad_pcb --png gnd.png    ảnh soi nối đất (cần Pillow); thêm --region x0,y0,x1,y1 --scale 80 để soi một góc
```

Ảnh `--png` vẽ **vùng đổ đồng thật** (đa giác fill KiCad lưu trong file, không phải đường bao zone) màu lục sẫm, pad GND lục sáng, via GND trắng,
track GND cam, đồng net khác đỏ sẫm, track của lớp kia xanh lam. Mỗi pad GND dán có một vạch vàng tới via hoặc chân xuyên lỗ được tính là chỗ nối đất của nó;
pad không đạt được khoanh đỏ: via gần nhất bị đồng khác net chắn hoặc xa quá 1.0 mm (vạch tới nó cũng đỏ), pad không chạm vùng đổ đồng, hoặc đảo đồng của nó không có via nào.
Via GND bị hở khỏi đồng đổ cũng được khoanh đỏ, và track nào có đồng đổ đứng gần hơn bề rộng của chính nó thì có một vạch đỏ dọc tâm.
Nhìn ảnh này trước khi tin con số: một cổ đồng hẹp, một đảo đồng bị track cắt rời hiện ra ngay, còn bảng `--pads` thì không cho thấy.

Đồng đổ F.Cu thường **không phải một khối**: track cắt nó thành đảo (20/50 thiết kế tham chiếu có 2–6 đảo F.Cu). Vì vậy via phải nằm trên chính đảo của pad,
và mặt GND liền khối là B.Cu (một đảo trên cả 50 thiết kế). `--islands` in từng đảo; đảo có pad mà chỉ có một via thì mọi dòng hồi của pad đó đi qua đúng lỗ ấy:
đủ cho tụ lọc và điện trở, cần thêm via khi pad là đường về của dòng tải.

`--spots` và `--via` xét mép board, pad và track khác net, pad dán cùng net (0.15 mm), lỗ của via và pad khác (0.25 mm), **dải lùi của đồng đổ quanh mỗi track rộng** (mép via cách mép track rộng w ít nhất w − 0.06 mm,
để đồng đổ còn phủ kín via), và **vùng cấm vẽ sẵn trong footprint**
(khe thẻ microSD DM3AT có năm vùng cấm đồng: via đặt vào đó bị DRC báo `items_not_allowed`). Trọng tài vẫn là DRC của KiCad sau khi fill.

Giới hạn cần biết:

- Dòng: một via lỗ 0.3 mm (thành mạ 20 µm) chịu khoảng 1.5 A theo công thức IPC-2221 trên tiết diện thành lỗ. Chân S của mỗi MOSFET ở T30–T33 và T37 có hai via (~3.0 A, nhiều hơn track tải 0.8 mm ~2.0 A):
  khi đồng đổ đã lùi khỏi các track tải, chân S của các kênh giữa nằm trên một đảo đồng riêng và toàn bộ dòng tải về B.Cu qua các via đó. T29 có một via cộng đồng đổ F.Cu liền tới chân GND của header.
  Topology không cho biết dòng tải (`unverified`).
- Nối đặc tản nhiệt nhanh: hàn tay một pad nối đặc vào mặt đồng lớn khó hơn hàn pad có nan nhiệt, và ở 12 board ngoài nan nhiệt phổ biến hơn (16 kiểu zone GND dùng nan nhiệt, 8 nối đặc, 5 chỉ nối chân xuyên lỗ).
  Bộ tham chiếu nối đặc vì pad bước 0.65 mm chỉ ra được một nan (`starved_thermal`) và nhắm tới hàn lò; đổi `"solid": false` thì phải đo lại, vì đồng chỉ còn đi qua các nan.
- Đây **không phải** thói quen chung và **không phải** luật trừ điểm. Trên 12 board ngoài, 155/199 pad GND nằm trên vùng đổ đồng (77.9 %) vẫn có track GND, và chỉ 44/338 pad (13.0 %) nối thuần bằng đồng đổ
  (`evidence/external/ground.json`). Bộ chấm không trừ điểm một board vì đi dây GND; nó chỉ trừ khi pad GND cách mọi via và chân xuyên lỗ hơn 2 mm (`R_GND_TIE`).

### Khe đồng đổ quanh track: bằng bề rộng track

Yêu cầu của chủ repo: *"nếu pour zone cho trace nguồn với độ rộng w thì clearance phải bằng với w."* Nhánh này áp cho **mọi track**: vùng đổ đồng cách một track rộng w đúng w,
và không bao giờ dưới khe hở gốc 0.25 mm của zone. Track tín hiệu 0.2–0.25 mm vì thế không đổi gì; track 0.3 / 0.4 / 0.5 / 0.6 / 0.8 mm có khe 0.3 / 0.4 / 0.5 / 0.6 / 0.8 mm.
Trong 50 thiết kế, mọi track rộng hơn 0.25 mm đều là đường nguồn hoặc đường tải (net lớp `power`, và VEXT, V3, LOADn, LED_x, BUZ_N, LOAD_HS), trừ cặp RS-485 rộng 0.3 mm ở bốn thiết kế.
Pad và via của net nguồn giữ khe 0.25 mm: yêu cầu nói về trace.

KiCad không có ô nào ghi "khe hở = bề rộng track", và ngôn ngữ luật riêng của nó không tính được biểu thức trong ràng buộc. `refkit/plan.py` vì thế viết **mỗi bề rộng có trên board một luật**
vào `board.kicad_dru` (Board Setup → Design Rules → Custom Rules), các khoảng bề rộng không chồng nhau:

```
(rule "pour_gap_track_0.4mm"
  (condition "A.Type == 'Zone' && B.Type == 'Track' && B.Width >= 0.4mm && B.Width < 0.5mm")
  (constraint clearance (min 0.4mm)))
(rule "pour_gap_track_0.5mm"
  (condition "A.Type == 'Zone' && B.Type == 'Track' && B.Width >= 0.5mm")
  (constraint clearance (min 0.5mm)))
```

Zone filler và DRC của KiCad cùng đọc file này: vùng đổ lùi ra khi fill, và DRC báo `clearance` nếu một vùng đổ cũ còn đứng gần hơn
(chạy DRC trên board T10 của commit trước kèm file luật mới: 8 lỗi "rule 'pour_gap_track_0.5mm' clearance 0.5000 mm; actual 0.2505 mm"; T32: 24 lỗi).
Một luật riêng **thay** khe hở gốc của zone chứ không cộng thêm, nên không có luật cho track hẹp hơn 0.25 mm.
`python -m refkit.ground board --pour` đo lại trên vùng đổ thật; `python -m refkit.reference check` từ chối board có đồng đổ đứng gần hơn, hoặc có `board.kicad_dru` không khớp các bề rộng track.

Luật này lấy mất đồng đổ, và đó là chỗ phải viết lại layout:

| Việc xảy ra khi chỉ đổi luật | Ở đâu | Sửa trong plan |
|---|---|---|
| Via GND đứng sát một track rộng nằm trong dải lùi: đồng đổ không còn phủ nó (22 via ở 10 thiết kế; ở T31 tâm via của R kéo nằm hẳn ngoài đồng đổ, pad mất chỗ nối đất) | via dưới chân S của MOSFET (cổ track tải 0.6 mm ngay cạnh), via của chân GND LDO (track VIN 0.5 mm), via của TVS (trunk 0.5 mm), mọi via cạnh trunk 0.8 mm của T31 | dời via ra ngoài dải lùi: tâm via cách mép track ít nhất w + bán kính via. Chân S: hai via ở phía W của pad. LDO và TVS: via lệch 0.2 mm khỏi trục pad. T31: trunk dạt ra làn sát mép board |
| Vùng đổ giữa hai track rộng chạy gần nhau biến mất: pad GND ở giữa thành đảo riêng | chân S của các kênh MOSFET giữa: bước kênh 3.6 mm, mỗi track tải 0.8 mm chiếm 2.4 mm kể cả hai dải lùi | đảo nào mang dòng tải thì đặt hai via; không trông vào đồng đổ F.Cu để chia dòng nữa |
| Vùng đổ F.Cu nhỏ đi | cả bộ: 14 708 → 14 159 mm² (−3.7 %); T29 −17.9 %, T31 −14.9 %, T09 −13.1 % | không sửa: đó là cái giá của luật. Mặt B.Cu gần như không đổi (−0.2 %) |
| Khe trong mặt GND B.Cu dưới một track nguồn B.Cu rộng ra từ w + 0.5 lên 3w | 81 mm track nguồn 0.4–0.5 mm trên B.Cu ở 9 thiết kế (T42: 45 mm) | giữ đoạn nguồn B.Cu ngắn; mặt B.Cu vẫn liền một khối ở cả 50 thiết kế |

Đây **không phải** thói quen chung và **không phải** luật trừ điểm. Trên 12 board ngoài, vùng đổ dùng một khe hở cho mọi bề rộng track (khe nhỏ nhất đo được quanh track rộng từ 0.4 mm: 0.15–0.29 mm ở năm board): trong 1832 mm track rộng từ 0.4 mm có đồng đổ bên cạnh (5 board),
chỉ 24.4 % có khe không nhỏ hơn bề rộng track, và không board nào giữ được ở mọi đoạn (bitaxe: track 1.5 mm cách đồng đổ 0.254 mm; RP2040 design guide: track 0.5–0.635 mm cách 0.3 mm; HeyPCB: track 0.4 mm cách 0.2 mm).
Với net nguồn tính theo tên: 33.8 % của 965 mm ở 8 board (`evidence/external/ground.json`, mục `pour_gap`).

![T10: khe 0.25 mm thành 0.5 mm quanh track 0.5 mm](img/khe-dong-do-truoc-sau-T10.png)

![T32: chỉ đổi luật thì via dưới chân S bị hở; sau khi dời via](img/khe-dong-do-truoc-sau-T32.png)

## Thứ tự dòng nguồn: nguồn cấp → (TVS) → pad tụ → pad tải

Yêu cầu của chủ repo: *"dòng chảy có thứ tự từ nguồn cấp -> vào tụ -> pad tải"*, và về một TVS nối bằng nhánh rẽ: *"tại sao đang chạy thẳng lại rẽ nhánh vào diode TVS rồi rẽ ra chạy vào tụ"*.
Viết đúng net chưa đủ: track phải **đi xuyên pad** của từng linh kiện đứng trên đường nguồn, theo đúng thứ tự.

```
python -m refkit.flow --topo T26 --pcb board.kicad_pcb --house --png flow.png
C1    cap  +5V       nguồn J1.VBUS (connector cấp nguồn đầu tiên) -> tụ -> U1.16 đạt, U2.9 đạt, R3.1 đạt, J2.1 đạt
C3    cap  +5V       nguồn J1.VBUS (connector cấp nguồn đầu tiên) -> tụ -> U1.16 đạt
C5    cap  +5V       nguồn J1.VBUS (connector cấp nguồn đầu tiên) -> tụ -> U2.9 đạt
D1    tvs  +5V       nguồn J1.VBUS (connector cấp nguồn đầu tiên) -> TVS -> C1.1 đạt, C3.1 đạt, C5.1 đạt, U1.16 đạt, U2.9 đạt, R3.1 đạt, J2.1 đạt
{"parts": 4, "ordered": 4, "unordered": [], "unknown": [], "pairs": 13, "pairs_ordered": 13, "kinds": {"cap": {"count": 3, "ordered": 3}, "tvs": {"count": 1, "ordered": 1}}}
```

Công cụ làm ba việc. (1) Suy ra **ai là nguồn, ai là tải** của từng net lớp `power` từ topology: chân ra của ổn áp; nếu không có thì đầu ra của phần tử nối tiếp (cathode Schottky, ferrite, P-MOS);
nếu không có thì connector cấp nguồn đầu tiên. Mọi pad khác là tải, trừ tụ, TVS và IC ESD. (2) Dựng đồ thị đồng của net, cắt mọi track ở chỗ nối chữ T, via và tâm pad.
(3) **Bỏ pad của linh kiện khỏi đồ thị** rồi hỏi: tải còn nối với nguồn không? Còn nối nghĩa là có một đường đồng không qua pad đó: tụ treo trên nhánh, tụ đứng sau chân tải, hoặc một đường song song vòng qua tụ.
Mã thoát 1 và từng dòng `THỨ TỰ DÒNG NGUỒN: …` kèm chiều dài đường đi tắt; `--png` vẽ đường đó bằng vạch đỏ.

| Linh kiện trên net nguồn | Phải thế nào | Viết trong plan |
|---|---|---|
| Tụ bulk ở connector, tụ ra của LDO (`target` là chính nguồn) | mọi tải của net lấy nguồn **sau** pad tụ | path đi xuyên pad tụ: `"J1.A4", "C1.1", …`; mọi nhánh khác bắt đầu từ `"C1.1"` hoặc từ một điểm phía sau nó. Không nhánh nào bắt đầu ở pad nguồn hay giữa nguồn và tụ |
| Tụ decoupling của một chân IC | dòng tới chân đó qua pad tụ | `…, "C3.1", "U1.16"`: tụ đứng trước chân trên cùng một path. Net đi tiếp sang chân khác thì rời từ pad tụ hoặc từ sau chân, không từ đoạn giữa nguồn và tụ |
| TVS hai chân | **nối tiếp**: nguồn → pad TVS → pad tụ bulk → tải | pad cathode nằm trên path, ngay sau pad nguồn: `"J1.A9", "D1.1", "z:C1.1"`. TVS đặt sao cho track vào một mép pad và ra mép đối diện (hoặc mép kề), anode quay ra ngoài |
| Chân nguồn của IC ESD (USBLC6 chân 5) | pad cụt giữa hai đường dữ liệu: rẽ ra **trước mọi linh kiện khác** | nhánh của nó bắt đầu ở via ngay dưới pad nguồn, trước TVS |
| LDO SOT-223 (hai pad VOUT: chân 2 và tab) | tụ ra đứng ở phía tải lấy nguồn | `ldo_ams1117(co="e")`: tụ ngay ngoài tab; `co="s"`: tụ dưới tab trên làn đi xuống. Tải viết từ `ldo["out"]` (pad tụ), không từ `U1.2#2` (tab) |

Ba điều rút ra khi sửa 24 chỗ sai ở 14 thiết kế:

- **Connector có nhiều pad nguồn thì chỗ các pad gặp nhau quyết định thứ tự.** USB-C có hai pad VBUS. Chúng phải gặp nhau *trước* TVS và tụ bulk (`vbus_link`: phía bắc hàng pad), và chỉ một pad có đường đi tiếp.
  Tuyến vòng nối hai pad ở phía nam, hay tụ bulk đặt ở pad này còn tải lấy ở pad kia, đều cho dòng của một pad tới tải mà không qua tụ.
- **Chia nhánh sau tụ bulk, không trước.** Trunk rời pad tụ bulk rồi mới tách: mỗi IC một nhánh, tụ decoupling của IC nằm trên nhánh của nó (T26, T37: trunk ngang, chữ T xuống tụ 100n của CH340C, trunk đi tiếp cho MCU và LED).
- **Tải ở phía bên kia một hàng rào tín hiệu** (cặp USB, hai đường UART): đi vòng mép board nếu có lối (T25, T26: 36 và 49 mm sau tụ bulk, không via); nếu mọi phía đều kín thì một cặp via trên chính nhánh nguồn đó, đoạn B.Cu ngắn nhất,
  không cắt dưới cặp vi sai (T37: 5.2 mm dưới hai đường UART). Không lấy nguồn ở pad nguồn "cho gần".

Đây **không phải** thói quen chung và **không phải** luật trừ điểm. Board ngoài không có topology nên không biết nguồn; `flow.pin_cuts` đo điều yếu hơn mà không cần biết nguồn: bỏ pad tụ, chân IC còn nối với linh kiện nào khác không.
Trên 10 board ngoài có tụ decoupling ghép được với chân nguồn IC: 75 cặp, 47 cặp đi bằng track, trong đó **13 cặp (27.7 %)** có pad tụ chặn mọi đường tới chân; 10 cặp pad tụ nằm trên đường nhưng còn đường song song;
24 cặp tụ treo trên nhánh (trung vị 1.82 mm, xa nhất 13.8 mm); 28 cặp cấp qua vùng đổ đồng (`evidence/external/flow.json`). `score.json` ghi `metrics.supply_flow` (số linh kiện đạt và từng chỗ sai) nhưng không trừ điểm;
`python -m refkit.reference check` thì từ chối thiết kế tham chiếu còn chỗ sai.

![T26: tụ bulk và TVS treo ngoài đường; sau khi sửa](img/thu-tu-dong-nguon-truoc-sau-T26.png)

![T12: tụ ra của AMS1117 từ phía chân 2 sang phía tab](img/thu-tu-dong-nguon-truoc-sau-T12.png)

## Chỗ trống quanh track: còn chỗ thì giãn ra

Yêu cầu của chủ repo, khi xem vùng CH340C – header UART của T37: *"còn nhiều không gian nhưng lại xếp sát vào nhau"*. DRC chỉ hỏi khe có đủ mức tối thiểu (0.2 mm) không.
Một board có thể sạch DRC mà hai track tín hiệu chạy cách nhau đúng 0.2 mm suốt mấy chục mm bên cạnh một vùng trống, hay cặp USB đi dọc đầu pad của một hàng chân IC trong khi kênh dưới chip còn rộng.

```
python -m refkit.room board.kicad_pcb --topo T37 --house --png room.png
XẾP SÁT KHI CÒN CHỖ: UART_TX (F.Cu) đi sát track UART_RX 3.15 mm, từ (4.13, 26.83) tới (7.06, 26.9): khe 0.2 mm (quy ước 0.5 mm hoặc đứng giữa hành lang), phía bên kia còn 0.52 mm
XẾP SÁT KHI CÒN CHỖ: cặp vi sai USB_DP (F.Cu) đi sát pad U1.2 1.39 mm, từ (7.15, 13.96) tới (7.15, 15.15): khe 0.375 mm (quy ước 0.5 mm hoặc đứng giữa hành lang), phía bên kia còn 1.88 mm
XẾP SÁT KHI CÒN CHỖ: UART_RX (F.Cu) vừa rời pad đã đi sát pad R3.2 1.42 mm, …: khe 0.25 mm (trong vùng thoát chỉ đồng của chính linh kiện đang rời mới được đứng gần hơn 0.5 mm)
…
{"judged_mm": 137.76, "squeezed_mm": 49.02, "squeezed_pct": 35.6, "runs": 21, "pair_runs": 7, …, "near_judged_mm": 82.85, "near_mm": 10.93, "near_runs": 8, …}
```

(Trên là T37 ở commit `c36b7e3`; bản hiện tại in `"squeezed_mm": 0.0, "runs": 0, … "near_mm": 0.0, "near_runs": 0` và thoát mã 0.)

Phép đo: cứ 0.2 mm dọc track lấy một mẫu; ở mỗi mẫu tìm đồng **khác net** gần nhất ở bên trái và bên phải (pad, track, via cùng lớp; mép board lùi vào 0.25 mm; không tính vùng đổ đồng). Chỉ vật nằm trong hình quạt 45° quanh
pháp tuyến mới là "ở bên cạnh"; pad đích ở phía trước không tính. Mỗi mẫu thuộc một trong ba vùng:

- **Ngoài vùng thoát** (cách pad cùng net của nó từ 1.5 mm). Mẫu bị ép khi khe ở bên chật nhỏ hơn 0.5 mm **và** track không đứng giữa hành lang (khe bên chật nhỏ hơn trung bình hai khe quá 0.1 mm).
  Tức là: hoặc cách mọi đồng khác net ít nhất 0.5 mm, hoặc, khi hành lang hẹp hơn 1.0 mm cộng bề rộng track, đứng đúng giữa.
- **Trong vùng thoát** (cách pad cùng net dưới 1.5 mm). Ở đây hàng xóm thường là pad bên cạnh của chính linh kiện: bước chân quyết định khe, không phải người vẽ. Nhưng chỉ đồng của **chính linh kiện track đang rời** mới được miễn:
  pad của nó, track của những net có pad trên nó, via cách một pad cùng net của nó không quá 1.0 mm. Đồng của linh kiện khác đứng cách dưới 0.5 mm ở bất kỳ bên nào thì mẫu bị chèn, kể cả khi track đứng giữa hai thứ đó.
- **Trong pad của chính nó**: không xét.

Đoạn ngắn hơn 0.5 mm không tính. Cặp vi sai (net lớp `diff` của topology) được coi là **một dây**: hai phía của nó là phía ngoài của hai track.

| Tình huống | Phải thế nào | Viết trong plan |
|---|---|---|
| Hai track song song đi một quãng dài (hai làn UART, SDA/SCL, bó SPI) | tâm cách tâm 0.75 mm với track 0.25 mm (0.7 mm với track 0.2 mm): khe 0.5 mm | khai hoành độ từng làn bằng một bảng, không cộng dồn `+0.45` vào làn trước (`SD_LANES` trong `_src/common.py`) |
| Làn chạy dọc mép board | mép track cách mép board 0.75 mm (0.5 mm tính từ dải 0.25 mm sát mép) và cách hàng pad bên trong 0.5 mm | tính kích thước board từ làn đó: `width = x_làn + nửa_bề_rộng + 0.75`. Không còn chỗ thì nới board, đừng ép làn vào mép |
| Cặp vi sai đi dưới một IC hai hàng chân | đúng giữa kênh | đặt tâm IC trên trục của cặp (`chip_x = cx - 0.5` trong `usb_ch340_r0`), đừng đặt IC rồi bẻ cặp cho vừa |
| Các đường rời những chân kề nhau của IC bước 0.65 mm | song song ở bước chân chỉ trong vùng thoát 1.5 mm; xa hơn thì toả ra | ngay ngoài hàng pad, mỗi đường nhích sang phía còn trống bằng một đoạn 45° (`"x=14.2", "ne 0.4"`), hoặc đường ngắn rẽ đi sớm, các chỗ gập so le ≥ 0.42 mm |
| Hai, ba track vào các chân kề nhau của một IC từ cùng một phía | xoè ra thành các đoạn chéo song song cách nhau 0.5 mm | so le điểm gập cuối: với bước chân 0.65 mm, mỗi track gập sớm hơn track bên cạnh 0.42 mm (`stm8_west(pull="sw")`: 0.3 / 0.72 / 1.14 mm trước mép pad) |
| Điện trở kéo, tụ lọc, via GND của linh kiện khác đứng trước chân mà track phải vào | không đứng trong 0.5 mm quanh đường thoát của track khác | dời **linh kiện đó** (T37, T26: R kéo NRST sang phía W cột tụ; T48: tụ lọc ADC dời 0.32 mm; T31: via GND của R kéo sang phía bên kia pad), đừng lách track qua khe |
| Track đi giữa hai pad của hai linh kiện khác nhau (ngón nguồn giữa hai nút, cặp USB giữa hai điện trở CC) | cách mỗi pad 0.5 mm; ngoài vùng thoát thì ít nhất đứng đúng giữa | chọn bước linh kiện từ track: T46 bước nút 9.6 mm để khe 1.6 mm trùng cột pad pull-up, ngón là một đường thẳng `[xf, bus], "R4.1"`; `usb_ch340_r0`: điện trở CC lệch 0.3 mm ra xa cặp |
| Một đoạn chéo đi ngang góc pad của linh kiện khác | chéo xong **trước** khi tới mép pad, hoặc cách góc pad 0.5 mm | dời linh kiện vài phần mười mm (T28: R của CC1; T06: diode hạ 0.3 mm; T30, T32, T33: hàng MOSFET lùi 0.4 mm), đừng thu ngắn đoạn chéo |
| Via của một net nằm cạnh track khác | via cũng là đồng: 0.5 mm, hoặc ra khỏi lối đi | T27: via của nhánh V3–VCC ra khỏi kênh dưới chip, via của nhánh DTR dời 0.2 mm xuôi theo track; T43: via GND của tụ 100n lên phía trên pad để CLK quay về sớm hơn |
| Linh kiện treo trên một đường bus bước 2.54 mm (pull-up I2C) | pad kia của nó không nằm trong 0.5 mm quanh đường bên cạnh | treo ra phía ngoài bus (T41: pull-up SCL phía dưới đường SCL), đừng bẻ đường bus |

Bảy điều rút ra khi sửa 161 đoạn ngoài vùng thoát ở 20 thiết kế và 46 đoạn trong vùng thoát ở 20 thiết kế:

- **Xếp làn theo chỗ có, không theo mức tối thiểu của DRC.** Hầu hết 393 mm bị ép đến từ thói quen viết `làn sau = làn trước + bề rộng + 0.2`. Viết làn từ hai mép của hành lang vào: mép này cách vật bên này 0.5 mm, mép kia cách vật bên kia 0.5 mm, rồi chia đều phần giữa.
- **Mép board cũng là hàng xóm.** 8 thiết kế có thanh cái hoặc làn nguồn chạy cách mép 0.4–0.6 mm vì "phía ngoài không có gì". 6 board phải nới 0.25–0.5 mm; 2 dời được linh kiện.
- **Không đủ chỗ thì dời linh kiện trước khi nới board, và nới board trước khi chấp nhận ép.** T33 xoay một diode, T43 dời một via và hai điện trở, T28 hạ một điện trở: không nới. T27 hết cách: rộng thêm 1.35 mm.
- **"Đứng giữa hành lang" chỉ là lối thoát cho hành lang do footprint quyết định** (khe giữa hai chân header). Hành lang do chính mình xếp linh kiện mà ra thì nới nó ra (T44: khối thẻ lùi 0.65 mm; T46: bước nút 9.6 mm; T49: hàng tụ thứ hai lên 0.32 mm).
- **Vùng thoát không phải vùng miễn kiểm.** Đợt một của lần soát này miễn cả 1.5 mm quanh mọi pad, tức 57 % chiều dài track, và bỏ sót đúng chỗ chủ repo đã chỉ: hai đường UART chụm lại 0.2 mm trước chân STM8 vì một điện trở kéo đứng chắn.
  Khi đặt một linh kiện nhỏ cạnh chân IC, hỏi: track nào phải đi ngang qua đây để vào các chân bên cạnh?
- **Ngưỡng tính bằng mm thì bước đo phải nhỏ hơn ngưỡng nhiều lần.** Phép đo lấy mẫu cách nhau 0.2 mm nên chiều dài một đoạn chỉ chính xác tới cỡ 0.2 mm, mà ngưỡng "đoạn từ 0.5 mm" nằm ngay trong tầm đó: 9 thiết kế có một đoạn dài thật 0.55 mm ở khe 0.475 mm bị ghi là 0.39 mm và bỏ qua. Đo lại với `--step 0.05` trước khi nói "0 đoạn"; `selftest` nay làm việc đó cho cả 50 thiết kế.
- **Soi lại ảnh của chính mình trước khi báo xong, và đừng tin dòng tóm tắt khi chưa biết nó đọc file nào.** Chỗ sót ở trên thấy được khi nhìn ảnh "sau". Ở đợt hai bộ chấm chết giữa chừng và để lại `score.json` cũ: dòng tóm tắt báo T28 đạt trong khi DRC báo courtyard chồng nhau.

Đây **không phải** thói quen chung và **không phải** luật trừ điểm. Cùng phép đo trên 12 board ngoài: 2388.3 trong 8135.4 mm track ngoài vùng thoát bị ép (**29.4 %**), từng board 0.0–44.0 %, chỉ ba board dưới 5 %;
trong vùng thoát 439.9 trong 2759.8 mm bị chèn (**15.9 %**), từng board 0.0–45.5 %, chỉ một board không có đoạn nào.
Trên phần cặp vi sai đang đi cặp của 5 board, 58.9 % chiều dài có đồng khác net cách phía ngoài của cặp dưới 0.5 mm (`evidence/external/room.json`). `score.json` ghi `metrics.room` (số mm, số đoạn và từng đoạn) nhưng không trừ điểm;
`python -m refkit.reference check` thì từ chối thiết kế tham chiếu còn đoạn bị ép hay bị chèn. Phép đo là hình học thuần: nó không tính nhiễu xuyên âm, không biết tín hiệu nào nhanh, và không xét khoảng cách pad với pad.

![T37: vùng chủ repo đã cắt, trước và sau](img/gian-ra-truoc-sau-T37.png)

![T37: trước chân 2/3 của STM8, sau đợt một và sau đợt hai](img/gian-ra-dot-hai-T37.png)

![T24: cặp USB dưới thân CH340C và hai làn UART](img/gian-ra-truoc-sau-T24.png)

## Via khâu và hàng via chắn

Yêu cầu của chủ repo: *"hàng chắn thì giữ nhưng mà giãn khoảng cách ra, tương tự line nguồn cũng nên bọc via nếu có thể, và dải via đều trên toàn board, gần mỗi pad gnd chỉ cần 1 - 2 via là đủ"*.
Khi mỗi pad GND đã có via của nó (mục "Nối đất"), phần còn lại của board vẫn có thể là hai mặt đồng đổ chỉ nối với nhau ở vài chỗ: ở T21 trước lần soát thứ chín, có chỗ đặt được via mà cách via GND gần nhất 19.5 mm.

Người viết plan **không ghi toạ độ** của via khâu và via chắn. Plan ghi luật, trình biên dịch đặt via. Đây là ngoại lệ duy nhất của nguyên tắc "mỗi toạ độ một lý do":

```json
"stitch": {"net": "GND", "grid_mm": 5.0, "reach_mm": 3.6, "fence_reach_mm": 2.5, "fence_classes": ["power", "diff"],
           "gap_mm": 0.5, "edge_mm": 0.5, "via_mm": [0.6, 0.3], "why": "…"}
```

Trong Python, `d.zone()` tự thêm mục đó khi zone phủ cả hai lớp (số lấy từ `stitch_house` của `refkit/limits.json`); `d.zone(stitch=False)` thì không. Sau khi vẽ xong track và via của người viết,
`refkit.plan` lưu board, đọc lại bằng bộ đọc thuần Python rồi đặt theo thứ tự:

1. **Hàng chắn.** Đi dọc từng track của net lớp nguồn và lớp cặp vi sai, mỗi bên một lượt. Tâm via cách mép track đúng bằng khe quy định cộng bán kính via: cạnh track 0.4 mm tâm via cách trục track 1.01 mm, cạnh track 0.8 mm là 1.51 mm.
   Đặt một via ở chỗ đặt được đầu tiên mà **cùng bên đó** chưa có chỗ nối đất nào trong 2.5 mm; các via ở một bên vì thế cách nhau cỡ 2.5–5 mm, không đứng sát thành hàng rào.
2. **Lưới.** Các nút của một lưới vuông 5 mm canh giữa board: nút nào đặt được và cách mọi chỗ nối đất từ 2.5 mm thì đặt.
3. **Lấp.** Chừng nào còn chỗ đặt được mà xa mọi chỗ nối đất hơn 3.6 mm, đặt thêm một via ở chỗ phủ được nhiều chỗ hở nhất.

Một chỗ **đặt được** khi: mép via cách mép board từ 0.5 mm; cả via nằm trong zone GND của cả hai lớp; mép via cách đồng khác net ở mọi lớp từ 0.5 mm và cách mép một track rộng w ít nhất w
(via đứng trong dải mà đồng đổ lùi khỏi track sẽ hở khỏi đồng đổ); cách mép mọi pad GND dán hơn 1.0 mm (pad đó đã có via của nó: via khâu không được thành via thứ ba của pad);
ngoài courtyard của mọi linh kiện và ngoài vùng cấm via hay cấm đổ đồng. "Chân xuyên lỗ GND" cũng là một chỗ nối đất.

```
python -m refkit.stitch board.kicad_pcb --topo T37 --house --png stitch.png
VIA KHÂU: vùng 82.75 mm² quanh (3.79, 40.4) đặt được via khâu nhưng chỗ nối đất gần nhất cách 10.81 mm (quy ước: không quá 3.6 mm)
VIA KHÂU: +5V (F.Cu): 11.44 mm dọc một bên track, từ (16.61, 13.58) tới (16.61, 24.9), đặt được via chắn nhưng bên đó không có chỗ nối đất nào trong 2.5 mm
…
{"ties": 24, "vias": 18, "through": 6, …, "able_mm2": 367.8, "bare_mm2": 267.0, "bare_regions": 8, "far_mm": 11.03, …, "whole_beyond_pct": 53.8, …, "fence_able_mm": 67.0, "fence_open_mm": 63.5, "fence_open_runs": 16}
```

(Trên là T37 ở commit `d1a9382`; bản hiện tại in `"vias": 61, … "bare_mm2": 0.0, … "whole_beyond_pct": 8.7, … "fence_open_mm": 0.0` và thoát mã 0.)
`--plan` in những via mà trình biên dịch sẽ đặt thêm trên một board, không ghi gì: dùng để xem trước.

Việc của người viết plan vì thế nằm ở **trước** bước đặt via:

| Tình huống | Phải thế nào | Viết trong plan |
|---|---|---|
| Hai, ba pad GND đứng gần nhau (cathode của một hàng LED, pad GND của hai tụ kề nhau) | mỗi pad một – hai via trong 1.0 mm; không pad nào có ba | cho các pad kề nhau **dùng chung** một via đứng giữa chúng (T35: bốn cathode, hai via: `d.gv("D4.1", "e 0.9", "s 0.75")`), miễn là đảo đồng của chúng vẫn còn ít nhất hai chỗ nối xuống mặt GND |
| Hai via GND của hai pad khác nhau đứng cách nhau dưới 1.6 mm | cách nhau từ 1.6 mm, hoặc gộp thành một via chung | dời một via sang phía kia của pad (T43: via của tụ 10u lên phía trên pad, cách via của tụ 100n 3.9 mm thay cho 1.02 mm) |
| Track nguồn chạy dọc mép board | muốn có via chắn ở phía mép thì mép track phải cách mép board ít nhất khe + đường kính via + 0.5 mm (track 0.5 mm: 1.6 mm) | thường không đáng nới board vì việc đó: phía mép để trống, phía trong có hàng chắn. Phép kiểm không đòi chỗ không đặt được |
| Track nguồn đi sát một hàng pad | không đặt được via chắn ở phía đó | giữ nguyên; đừng lách via vào khe dưới 0.5 mm |
| Muốn có via khâu trong một vùng trống nhỏ giữa các track | vùng đó phải rộng ít nhất đường kính via cộng hai lần 0.5 mm (1.6 mm) giữa hai track 0.25 mm | xếp làn theo mục "Chỗ trống quanh track": hai track cách nhau 0.5 mm thì không có via giữa chúng, và phép kiểm không đòi |
| Zone GND không phủ hết board (phía cách ly của opto ở T47) | via khâu chỉ đứng trong đường bao zone của cả hai lớp, sâu ít nhất 0.1 mm | không làm gì thêm: luật tự loại vùng ngoài zone |

Bốn điều rút ra:

- **Đặt via bằng luật thì phép kiểm phải dùng đúng đoạn mã đặt via.** `stitch.place` vừa là thứ trình biên dịch gọi, vừa là thứ phép kiểm so lại: bỏ hết via khâu của một board rồi tính lại phải ra đúng các via trong file. Hai đoạn mã riêng sẽ lệch nhau ở chính các chỗ sát biên (0.5 mm tròn).
- **"Có via trong tầm" chưa phải là "được chắn".** Bản đầu của luật hàng chắn nhận mọi chỗ nối đất trong 2.5 mm; via đặt ở một bên track cách bên kia 2.02 mm nên bên kia được coi là xong, và hàng chắn chỉ mọc một bên. Via ở bên này không chắn cho bên kia: luật phải hỏi *cùng bên*.
- **Kiểm luật trên một board giả có đáp án tính tay được** (một track thẳng 16 mm trên board trống: phải có via ở cả hai bên, cách trục 1.01 mm, cách nhau từ 2.5 mm). Lỗi một bên ở trên chỉ lộ ra ở phép thử đó; trên 50 board thật nó trông như "chỗ kia không đặt được".
- **Via khâu không thay được via cạnh pad.** Via khâu đứng cách pad GND hơn 1.0 mm; dòng hồi của một tụ decoupling vẫn đi qua via của chính nó.

Đây **không phải** thói quen chung và **không phải** luật trừ điểm. Cùng phép đo trên 12 board ngoài (`evidence/external/stitch.json`): từng board 0.33–11.7 via GND/cm², giữa 1.69 (bộ này: trước 1.39, nay 3.41);
phần board xa mọi chỗ nối đất hơn 3.6 mm ở board đứng giữa là 44.95 % (bộ này: trước 46.1 %, nay 12.35 %); dọc track nguồn và cặp vi sai 29.4 % chiều dài có chỗ nối đất cùng bên trong 2.5 mm (bộ này: trước 33.7 %, nay 57.7 %);
9 trong 338 pad GND dán có từ ba via, 60 cặp via GND đứng cách nhau dưới 1.6 mm. `score.json` ghi `metrics.stitch` nhưng không trừ điểm; `python -m refkit.reference check` thì từ chối thiết kế tham chiếu trái một trong bốn điều.
Giới hạn: không đặt via dưới thân linh kiện (chỉ 16.5 % diện tích board là chỗ đặt được); cặp USB của bộ này không có via chắn nào vì không có chỗ; phép đo là hình học thuần, không tính trở kháng hay điện cảm đường hồi,
và các con số 5 / 3.6 / 2.5 / 1.6 mm là cách nhánh này đọc câu của chủ repo, không lấy từ chuẩn nào.

![T37: via GND trước và sau lần soát thứ chín](img/via-khau-truoc-sau-T37.png)

## Khi DRC hoặc bộ chấm báo lỗi

| Báo | Thường do | Sửa trong plan |
|---|---|---|
| `clearance` | track sát pad/track khác net | dời điểm gập đúng bằng phần thiếu; vát sớm hơn; giảm bề rộng trong đoạn cổ |
| `starved_thermal` | pad GND bị kẹp, zone chỉ ra được một nan | `"solid": true` cho zone (nối đặc) |
| `unconnected_items` trên GND | đồng đổ không tới được pad: khe hở zone quá lớn so với bước chân, hoặc pad nằm trên một đảo đồng không có via | giữ khe hở zone 0.25 mm; đặt một via GND **trên chính đảo đồng của pad** (`python -m refkit.ground board --spots REF.PAD`). Không thêm track GND |
| `items_not_allowed` tại một via | via nằm trong vùng cấm vẽ sẵn trong footprint (khe thẻ microSD có năm vùng) | `--spots` và `--via x,y` của `refkit.ground` đọc các vùng cấm đó: chọn hướng khác |
| `Nối đất: Txx: …` (`refkit.reference check`, `refkit.ground --house`) | còn track GND; pad GND không nằm trên đồng đổ; via gần nhất xa hơn 1.0 mm hoặc bị đồng khác net chắn | bỏ `path` của route GND, thay bằng `via_at` ngay cạnh pad; hai pad kề nhau thì một via ở giữa |
| `Nối đất: Txx: via GND tại (x, y): … hở … mm` hoặc `tâm via nằm ngoài đồng đổ` | via đứng trong dải mà đồng đổ phải lùi khỏi một track rộng | dời via: tâm cách mép track rộng w ít nhất w + bán kính via; hoặc dời track. `python -m refkit.ground board --pour` in từng via bị hở |
| `Nối đất: Txx: track … rộng w: đồng đổ … cách mép track … < w`, hoặc DRC báo `clearance` với `rule 'pour_gap_track_…'` | board được fill khi chưa có luật cho bề rộng đó (sửa bề rộng trong KiCad, hoặc thiếu `board.kicad_dru`) | dựng lại bằng `refkit.plan`: nó viết lại `board.kicad_dru` từ các bề rộng track rồi fill; trong KiCad thì thêm luật cho bề rộng mới rồi bấm B (Fill All Zones) |
| `courtyards_overlap` / `G_OVERLAP` | hai courtyard chạm nhau | dời linh kiện đúng bằng độ sâu báo trong thông báo + 0.1 mm |
| `G_UNROUTED` | đầu track không nằm trong pad | kết thúc path bằng tên pad, không bằng toạ độ gõ tay |
| `R_DECOUPLE_PATH` | tụ nằm cạnh chứ không nằm trên đường nguồn | đổi thứ tự path thành `nguồn → pad tụ → chân IC` |
| `Thứ tự dòng nguồn: Txx: C1 (+5V): J1.VBUS tới U1.16 có đường … mm không qua pad tụ … tụ treo trên nhánh` (`refkit.reference check`, `refkit.flow --house`) | tải lấy nguồn ở phía trước tụ: từ pad nguồn kia của connector, từ tab của LDO, từ một chữ T nằm giữa nguồn và tụ | cho path đi xuyên pad tụ và bắt đầu mọi nhánh tải từ pad tụ trở đi; tụ ở sai phía thì dời tụ sang phía tải lấy nguồn. `--png` vẽ đường đi tắt |
| `… có đường song song từ nguồn tới pad này không qua pad tụ` (nhánh 0.0 mm) | pad tụ nằm trên đường nhưng net còn một vòng kín hoặc một đường thứ hai (hai pad VBUS nối nhau ở phía sau tụ) | bỏ đường thứ hai, hoặc cho hai đường gặp nhau **trước** tụ |
| `Thứ tự dòng nguồn: Txx: D1 (…): … không qua pad TVS` | TVS nối bằng một nhánh rẽ, hoặc một pad nguồn khác đi vòng qua nó | đặt pad cathode của TVS **trên** path ngay sau pad nguồn (`"J1.A9", "D1.1", …`); các pad nguồn gặp nhau trước TVS |
| `… chân nguồn của IC ESD lấy nguồn sau C1.1` | nhánh của chân đó tách ra sau tụ hay sau TVS | cho nhánh bắt đầu ở via ngay dưới pad nguồn |
| `Chỗ trống quanh track: Txx: NET (F.Cu) đi sát track/pad/via … mm …: khe 0.25 mm …, phía bên kia còn trống` (`refkit.reference check`, `refkit.room --house`) | làn xếp theo mức tối thiểu của DRC; track ôm một hàng pad trong khi phía kia trống | dời làn ra đúng bằng phần thiếu tới 0.5 mm; hai làn song song: tâm cách tâm 0.75 mm. `--png` tô đỏ đoạn đó kèm khe |
| `… đi sát mép board …` | làn hoặc thanh cái chạy cách mép dưới 0.75 mm trong khi phía trong còn chỗ | dời làn vào; nếu phía trong là hàng pad cách chưa tới 0.5 mm thì dời hàng linh kiện, hoặc nới board |
| `… cặp vi sai NET … đi sát pad U1.2 …` | cặp ôm một hàng chân trong khi kênh còn rộng | đặt IC (hoặc đoạn chéo đưa cặp vào) sao cho trục cặp nằm giữa hai vật hai bên |
| `… phía bên kia còn 0.6 mm` với khe 0.3–0.45 mm | hành lang hẹp hơn 1.0 mm cộng bề rộng track và track không đứng giữa | cho track đứng đúng giữa hành lang (lệch dưới 0.1 mm là đạt), hoặc nới hành lang |
| `Chỗ trống quanh track: Txx: NET (F.Cu) vừa rời pad đã đi sát pad R3.2 … mm …: khe 0.25 mm (trong vùng thoát chỉ đồng của chính linh kiện đang rời mới được đứng gần hơn 0.5 mm)` | một linh kiện khác (điện trở kéo, tụ lọc, via GND của linh kiện bên cạnh) đứng trong 1.5 mm đầu của đường track rời pad; hai track vừa rời hai chân kề nhau đã phải chụm lại để lách qua | dời **linh kiện chắn** ra khỏi đường thoát (đồng của nó cách track ít nhất 0.5 mm), hoặc cho track rời pad theo hướng khác; các track vào những chân kề nhau thì xoè so le ngay từ mép pad. Ở đây "đứng giữa khe" không được tính là đạt. `--png` tô tím đoạn đó kèm khe |
| `Via khâu: Txx: pad GND D2.1 có 3 via GND trong 1 mm quanh nó` (`refkit.reference check`, `refkit.stitch --house`) | mỗi pad một via riêng trong khi các pad đứng cách nhau chưa tới 2 mm | cho hai pad kề nhau dùng chung một via đứng giữa chúng |
| `Via khâu: Txx: hai via GND tại … và … cách nhau 1.02 mm` | via của hai pad khác nhau đặt về cùng một phía | dời một via sang phía kia của pad, hoặc gộp thành một via chung nếu đảo đồng vẫn còn hai chỗ nối |
| `Via khâu: Txx: vùng … mm² quanh (x, y) đặt được via khâu nhưng chỗ nối đất gần nhất cách … mm` | board được sửa tay sau khi biên dịch (dời track, xoá via), hoặc plan không có mục `"stitch"` | dựng lại bằng `refkit.plan`: via khâu được tính lại theo track mới. `python -m refkit.stitch board --topo Txx --plan` in các via sẽ được đặt |
| `Via khâu: Txx: NET (F.Cu): … mm dọc một bên track, …, đặt được via chắn nhưng bên đó không có chỗ nối đất nào trong 2.5 mm` | như trên; hoặc via chắn chỉ có ở phía bên kia track | dựng lại; via ở bên kia track không tính cho bên này |
| `G_DRC_STALE` | sửa board sau khi chạy DRC | chạy lại `refkit.drc` |
| `off_angle` / `R_OFF_ANGLE` | hai pad định nối thẳng lại lệch nhau vài chục µm | dời một linh kiện để hai tâm pad thẳng hàng; hoặc ghi rõ đoạn chéo bằng `s:` / `d:` |
| `sliver` | `d:` / `s:` tới một đích không nằm trên đường 45° của điểm trước nó, để lại mẩu 0.02–0.08 mm | đổi điểm gập ngay trước đó đúng bằng chiều dài mẩu |
| `retrace` | route thứ hai bắt đầu ở pad rồi đi lại đúng đoạn của route thứ nhất | cho route thứ hai bắt đầu tại điểm gập nơi nó rời route thứ nhất |
| `off_centre` | path kết thúc bằng `x=…` / `y=…` hoặc `@dx,dy` nằm trong pad | kết thúc path bằng tên pad; cho track đi qua tâm pad |
| `loose_end` | toạ độ gõ tay không còn nằm trên trục track mà nó định cắm vào | tính lại toạ độ từ tâm pad của track kia |
| `via_on_pad` | `x=…` rồi `via` quá gần pad | dời via ra để mép via cách mép pad ít nhất 0.1 mm; hai via so le dưới thân IC mà thiếu chỗ thì dời làn track bên cạnh, không ép via vào sát pad |
| `under_body` (`foreign`) | track hoặc via của net khác đi giữa các pad của một linh kiện | không nắn track: xếp lại linh kiện. Dời linh kiện hẳn về một phía của đường đó; xoay IC cho thứ tự chân khớp; cho đường đó đi vòng theo mép board. Mạch không phẳng thì một cặp via trên net có trở kháng thấp |
| `under_body` (`own`) | track cùng net đi vào khe giữa hai pad của một linh kiện nhỏ mà không nối hai pad đó | rời pad qua cạnh ngoài của nó (đầu xa pad kia), không qua khe giữa hai pad |
| `pad_entry` (`diagonal`) | `s:` kết thúc ở pad, `d:` bắt đầu trong pad, hoặc `ne/se…` chạy vào pad | thay bằng `z:`; hoặc kết thúc đoạn chéo ở ngoài pad rồi ghi tên pad |
| `pad_entry` (`off_axis`) | track đi thẳng tới một pad không cùng hoành độ/tung độ với pad trước nó | dời linh kiện cho thẳng hàng, hoặc `z:` nếu khe giữa hai pad đủ chỗ cho một đoạn chéo |
| `pad_entry` (`grazes`) | chỗ gập nằm sát mép pad hơn nửa bề rộng track; hoặc một track cùng net chạy sượt qua cạnh pad | lùi chỗ gập ra xa mép pad; thu hẹp track ở đoạn cổ; nối chữ T vào tâm pad thay vì cạnh pad |
| `z:` báo "khoảng trống … không đủ" | hai pad quá gần nhau so với độ lệch | nới khe giữa hai pad đúng bằng phần thiếu, hoặc xếp lại để hai tâm pad thẳng hàng |
| `cặp vi sai: hai điểm đầu cách nhau …` | hai điểm trong `from` không cách nhau đúng `width + gap` | bắt đầu cặp ở hai pad kề nhau có bước đúng bằng đó, hoặc cho hai net chụm lại bằng hai route thường rồi bắt đầu cặp tại hai toạ độ đã chụm (T25) |
| `refkit.diffpair` báo đi cặp ít hơn chờ đợi | một đoạn bị làm tròn lệch khỏi 45°; hoặc pad, track khác chen giữa hai track | viết lại bằng route `"pair"`; nhìn danh sách "song song nhưng xa nhau" để biết đoạn nào đang ở khe nào |
| `Cặp vi sai: Txx: pairs.json không thuộc board này` | sửa board sau khi đo cặp | chạy lại bước 9 |

## Soát hình học bằng cách tô sáng từng net

`refkit/geometry.py` làm việc mà người vẽ làm trong KiCad bằng phím tô sáng net: mọi đồng chuyển xám, một net sáng lên, và nhìn net đó từ đầu đến cuối.

```
python -m refkit.geometry board.kicad_pcb                      # bảng kiểm (JSON); mã thoát 1 nếu còn lỗi chặn
python -m refkit.geometry board.kicad_pcb --sheet nets.png     # mỗi net một ô, lỗi chặn khoanh đỏ
python -m refkit.geometry board.kicad_pcb --net EN --png en.png --scale 90
python -m refkit.geometry board.kicad_pcb --overview all.png   # cả board, mỗi net một màu
python -m refkit.geometry "refdesigns/*/board.kicad_pcb"       # mọi board, mỗi board một dòng (CI chạy lệnh này)
```

Ảnh do module này vẽ bằng Pillow từ file `.kicad_pcb`; đó không phải ảnh chụp màn hình KiCad.

| Phép kiểm | Bắt cái gì | Chặn? | 12 board ngoài (6750 đoạn) | 50 thiết kế ở đây: trước → sau |
|---|---|---|---|---|
| `off_angle` | đoạn lệch quá 0.5° khỏi bội số 45° | có, và bị trừ điểm | 1 đoạn, ở 1 board | 25 → 0 |
| `sliver` | đoạn ngắn hơn 0.12 mm | có | 435, ở 11 board | 37 → 0 |
| `retrace` | hai đoạn cùng net đi đè lên nhau | có | 165, ở 7 board | 6 → 0 |
| `acute_bend` | gập nhỏ hơn 90° ngoài pad | có (đã nằm trong `R_CORNER`) | 14, ở 3 board | 0 → 0 |
| `off_centre` | track chạm pad mà không qua tâm pad | có | 218, ở 12 board | 51 → 0 |
| `loose_end` | đầu track không ở tâm pad, tâm via hay trục track khác | có | 98, ở 6 board | 0 → 0 |
| `via_on_pad` | via đè lên pad dán cùng net, hoặc đồng của via cách pad dưới 0.1 mm | có | 159, ở 7 board | 12 → 0 (lần soát đầu, chỉ tính via đè pad); 4 → 0 (lần hai, tính cả via sát pad) |
| `pad_entry` | track cắt mép pad chữ nhật không vuông góc (`diagonal`) hoặc không đúng trục pad (`off_axis`); đồng của một đoạn lấn vào pad mà trục đoạn đó không vào pad (`grazes`); track cắt chéo pad ô-van | có | 1088, ở 12 board | 356 → 0 (lần soát thứ hai) |
| `acute_branch` | nhánh tách khỏi trục chính dưới 90° | không | 121, ở 10 board | 6 → 5 |
| `wider_than_pad` | track đi dọc trục pad mà rộng hơn pad | không | 61, ở 5 board | 5 → 0 |
| `loop` | vòng kín bằng track trong một net | không | 53, ở 9 board | 3 → 0 |

"Chặn" là chuẩn của bộ thiết kế tham chiếu này (`python -m refkit.reference check` và CI từ chối nếu khác 0). Nó **không** phải chuẩn của bộ chấm:
board thật do người vẽ có mẩu vụn, đầu track lệch tâm, via trên pad ở 6–12 trên 12 board đã đo, và track vào pad chéo hay lệch trục ở cả 12 board
(`evidence/external/geometry.json`), nên `refkit/score.py` chỉ ghi các số đó vào `metrics.geometry` và `metrics.pad_entry`.
Riêng đoạn lệch góc thì 11/12 board ngoài không có đoạn nào, nên nó bị trừ điểm (`R_OFF_ANGLE`).
Năm `acute_branch` còn lại đều là nhánh 45° tách khỏi một trunk đi thẳng (T15, T26, T27, T37, T42).

Bảng kiểm chỉ bắt được cái đo được. Nhìn từng net còn thấy những thứ không có ngưỡng: một đường nguồn lên xuống hai bậc để ghé hai pad lệch nhau,
một tín hiệu rẽ sang phải rồi mới quay sang trái. Các chỗ như vậy đã sửa ở lần soát này được ghi trong `refdesigns/PROBLEMS.md` mục D.

### Track vào pad

Lần soát đầu chỉ hỏi track có *tới tâm pad* không. Chủ repo chỉ ra ở T22 rằng thế là chưa đủ: track tới tâm pad nhưng đâm chéo qua góc pad, đi thẳng vào pad
lệch khỏi trục, via nằm sát cạnh pad. Phép kiểm `pad_entry` đo đúng chỗ đó, ở **mọi chỗ trục track cắt mép một pad cùng net**:

| | Số chỗ track cắt mép pad | Vuông góc và đúng trục | Chéo | Lệch trục | Sượt pad | Via cách pad dưới 0.1 mm |
|---|---|---|---|---|---|---|
| 12 board ngoài | 2072 | 64.9 % (từng board: 47.3–91.1 %) | 493 | 235 | 360 | 159 via ở 7 board |
| 50 thiết kế ở đây, trước (commit `b64bd4c`) | 1737 | 84.6 % | 160 | 108 | 88 | 4 via ở 4 board |
| 50 thiết kế ở đây, sau | 1717 | 100 % | 0 | 0 | 0 | 0 |
| 50 thiết kế ở đây, sau khi bỏ hết track GND | 1259 | 100 % | 0 | 0 | 0 | 0 (via gần nhất cách pad 0.125 mm) |

Cách sửa không phải là nắn từng đầu track mà là xếp lại: 14 trong 17 khối dùng chung của `refdesigns/_src/common.py` được viết lại hoặc thêm mới để tâm các pad cần nối nằm thẳng hàng
(tụ bulk của USB-C nằm đúng trên tuyến VBUS, R termination RS-485 nằm ngang giữa A và B, tụ của STM8 dời theo bước chân TSSOP…), chỗ nào bước chân hai linh kiện
không khớp thì dùng `z:`. Cái giá: 14 board phải to ra 0.1–2.0 mm mỗi chiều (tổng diện tích 50 board tăng 1.1 %), và 114 tụ, điện trở vệ tinh xa pad đích hơn trước
(trung vị thêm 0.36 mm; tụ của lõi STM8 từ 0.68 lên 1.23 mm), vì đoạn chéo nằm ngoài pad cần khe rộng ít nhất bằng độ lệch cộng bề rộng track. Chi tiết ở `refdesigns/PROBLEMS.md` mục E. Tám thiết kế gốc trước đây viết tay từng toạ độ (T01, T09, T10, T14, T18, T24, T29, T38)
nay sinh từ chính các khối đó (`refdesigns/_src/batch_h.py`) để không lệch khỏi khối đã sửa.

Còn lại, đều đạt phép kiểm nhưng nên biết khi nhìn ảnh:

- 5 đoạn chéo lệch ngang dưới 0.2 mm (T27 `+3V3` 0.15 mm, T37 `NRST` 0.175 mm, ba ngón `+5V` của T46 0.15 mm): bước chân hai linh kiện lệch nhau đúng chừng đó và không còn chỗ dời; ở T46 ngón đi giữa khe của hai nút rồi mới chéo sang cột pad pull-up. (Ngay sau lần soát thứ hai là 6 chỗ; sau lần soát thứ bảy là 3; lần soát thứ tám bỏ chỗ của T44 và thêm ba chỗ của T46.)
- 122 chỗ track rời pad chữ nhật rồi gập hoặc rẽ nhánh có đoạn thẳng ngoài pad ngắn hơn 0.2 mm (ngắn nhất 0.105 mm, luôn từ nửa bề rộng track trở lên); 60 chỗ trong đó là chỗ gập cách mép pad VBUS 0.14 mm của tuyến nối hai pad VBUS phía bắc hàng pad. Sau lần soát thứ bảy là 128 (trong 620 chỗ rời pad có gập hoặc rẽ nhánh); trước đó 100 trong 643. Mẫu số chưa đếm lại sau lần soát thứ tám.
- 42 trong 329 via cách pad cùng net của nó dưới 0.2 mm (45 trước lần soát thứ tám), 13 trong đó dưới 0.15 mm (gần nhất 0.125 mm; ngưỡng của `via_on_pad` là 0.1 mm); board để mặc định của KiCad là phủ mask lên via.
- 6 track vào chân tròn xuyên lỗ theo đường chéo 45° hướng tâm (T26, T35, T38, T39, T43, T48). Pad GND của USB-C không còn track nào: chúng cách chân vỏ ô-van 0.27 mm trên vùng đổ đồng.

![T22: USB-C, IC ESD, LDO và hàng pad module, trước và sau](img/pad_entry_T22.png)

![T32: lõi STM8 và bốn kênh MOSFET, trước và sau](img/pad_entry_T32.png)

### Bụng linh kiện

Chủ repo chỉ ra ở T27: một track chui giữa hai pad của điện trở base thay vì các linh kiện được xếp cách nhau cho track đi giữa chúng. DRC không báo, vì khe 0.85 mm giữa hai pad 0603
đủ luật cho một track; các phép kiểm trước cũng không hỏi. Phép kiểm chặn `under_body` hỏi đúng câu đó.

**Bụng** của một linh kiện là vùng giữa các pad dán của nó trên chính lớp có pad: bao lồi của tâm các pad (linh kiện hai pad: cả hai pad và khe giữa chúng; SOT-23: tam giác dưới thân;
IC: vùng giữa hai hàng chân).

```
python -m refkit.geometry board.kicad_pcb                       # under_body: lỗi chặn; under_own: chỉ ghi nhận
python -m refkit.geometry board.kicad_pcb --bellies under.png   # vẽ bụng từng linh kiện; đỏ là bụng có track hay via khác net
```

| Mục | Nghĩa | Xử lý |
|---|---|---|
| `under_body`, `why: foreign` | track hoặc via **khác net** đi qua bụng của bất kỳ linh kiện nào | chặn |
| `under_body`, `why: own` | track **cùng net** đi qua bụng một linh kiện có không quá 6 pad dán mà không nối hai pad cùng net của nó | chặn |
| `under_own`, `how: bridge` | cầu nối hai pad cùng net của một linh kiện: chân 2 và tab của SOT-223, EN–VIN của AP2112K, đường dữ liệu xuyên IC ESD, hai pad cùng số của nút nhấn | ghi nhận |
| `under_own`, `how: fanout` | track của một IC đi giữa các hàng chân của chính nó | ghi nhận |
| `under_own`, `how: via` | via cùng net dưới thân linh kiện | ghi nhận |

Track ở B.Cu đi dưới một linh kiện nằm ở F.Cu không tính. Phép kiểm chỉ xét pad dán: track đi giữa hai chân xuyên lỗ của một header không bị tính.

Khi một đường muốn đi qua một linh kiện, làm theo thứ tự:

1. **Hỏi chỗ bắt chéo có thật không.** T26: hai đường UART từng vào chân 2/3 của STM8 từ đầu trong của pad, đi lối đó thứ tự bị đảo nên phải có một điện trở vắt ngang. Vào từ phía ngoài thì làn ngoài tới đúng chân thấp hơn: không còn gì để đổi chỗ.
2. **Xoay IC.** Viết ra thứ tự các chân nhìn từ hàng linh kiện nhận, ở cả bốn hướng xoay. Chân ở hàng quay về phía nhận đi thẳng ra; chân ở hàng đối diện đi vòng qua đầu chip gần nó nhất nên nằm ngoài cùng về phía đó; khi hai hàng chân nằm dọc hai bên, chân ở xa phía nhận hơn phải đi làn ngoài hơn chân ở gần.
   STM8S003 với PD4, PD3, PA3 ở chân 1, 20, 10: 0° cho 3-1-2, 180° cho 2-1-3 hoặc 2-3-1, +90° cho 2-1-3, -90° cho 3-2-1. T31 dùng -90°, xếp kênh 3-2-1 và xoay connector tải 180°.
3. **Dời linh kiện hẳn về một phía của đường đó**, hoặc nới khe giữa hai linh kiện cho đường đi giữa chúng (T33: diode đứng về phía E của đường tải; T46: bước nút từ 8.5 lên 9.3 mm ở lần soát đó, nay là 9.6 mm).
4. **Đi vòng theo mép board**, kể cả dưới thân nhựa của một connector xuyên lỗ (T20, T46, T31, T33).
5. **Chứng minh là không phẳng rồi mới đổi lớp.** T27: ba linh kiện quanh hai net DTR/RTS phải cùng nối ra module, mà thứ tự chân chỉ cho hai trong ba quay về cùng một phía. T32: không hướng xoay nào khớp bốn kênh.
   Chỗ đổi lớp đặt trên net có trở kháng thấp, ưu tiên bắt đầu hoặc kết thúc ở một chân xuyên lỗ (T41, T43, T49: một via thay cho hai).

| | Linh kiện hai pad | Có track khác net đi giữa hai pad | Lỗi chặn `under_body` | `under_own`: cầu nối / track của IC / via |
|---|---|---|---|---|
| 12 board ngoài | 324 | 32 (9.9 %), ở 6/12 board | 182 ở 11/12 board | 26 / 142 / 226 |
| 50 thiết kế ở đây, trước (commit `2a7c687`) | 309 | 42 (13.6 %), ở 19 thiết kế | 45 | 29 / 59 / 68 |
| 50 thiết kế ở đây, sau | 309 | 0 | 0 | 29 / 52 / 69 |

Cái giá: 7 via thêm trên net tín hiệu và nguồn (23 → 30), 8 board to ra 0.6–4.4 mm một chiều, điểm trung bình của 50 thiết kế từ 97.67 xuống 97.37. Chi tiết từng thiết kế ở `refdesigns/PROBLEMS.md` mục H.
Bộ chấm không trừ điểm `under_body`: một nửa số board ngoài cũng có. Đây là chuẩn riêng của `refdesigns/`, bắt buộc bởi `python -m refkit.reference check`.

![T27: mạch tự nạp, trước và sau](img/bung-linh-kien-truoc-sau-T27.png)

![T31: lõi STM8 và ba kênh MOSFET, trước và sau](img/bung-linh-kien-truoc-sau-T31.png)

### Khe giữa hai pad của hai linh kiện

Bụng linh kiện là khe giữa các pad của **một** linh kiện. Còn một chỗ nữa track hay chui vào: khe giữa pad của **hai** linh kiện đứng sát nhau.
Khe 0.65 mm giữa hai điện trở 0603 đủ luật DRC cho một track 0.25 mm (0.2 mm mỗi bên), nên DRC không báo; `refkit.room` cũng cho qua vì track đứng đúng giữa một hành lang hẹp.

```
python -m refkit.gaps board.kicad_pcb --lanes --png lanes.png   # SAU KHI BỐ TRÍ, trước khi đi dây: khe nào đi qua được
python -m refkit.gaps board.kicad_pcb --png gaps.png            # SAU KHI ĐI DÂY: track nào đã chui khe hẹp; mã thoát 1 nếu có chỗ chặn
```

Với khe đồng–đồng g giữa hai pad khác net và track rộng w đứng giữa khe, chỗ còn lại mỗi bên là (g − w) / 2.

| Mỗi bên còn | Mức | Xử lý |
|---|---|---|
| dưới m (mặc định 0.3 mm, `--block`) | `block` | chặn: dời linh kiện hoặc đi lối khác |
| từ m tới s (mặc định 0.5 mm, `--good`) | `tight` | xem lại: chỉ giữ khi track đang rời chính hai linh kiện đó (`own_parts`) hoặc không còn lối nào khác |
| từ s | `ok` | đạt mức "còn chỗ thì giãn ra" |

Số track rộng w đi lọt một khe g, mỗi track cách pad và cách nhau s: n = ⌊(g − s) / (w + s)⌋; khe hẹp hơn w + 2m là khe đóng. Hai mức m và s là tham số: board có lớp gia công hay bề rộng track khác thì đổi chúng, công thức giữ nguyên.
Với m = 0.3 mm và s = 0.5 mm, khe tối thiểu là:

| Track | Khe tối thiểu (0.3 mm mỗi bên) | 1 track thoải mái | 2 track | 3 track |
|---|---|---|---|---|
| 0.25 mm | 0.85 mm | 1.25 mm | 2.00 mm | 2.75 mm |
| 0.40 mm | 1.00 mm | 1.40 mm | 2.30 mm | 3.20 mm |
| 0.50 mm | 1.10 mm | 1.50 mm | 2.50 mm | 3.50 mm |

Đổi ra bước đặt linh kiện: pad của R 0603 rộng 0.95 mm theo chiều ngang thân, nên hai điện trở 0603 đứng song song muốn có một track 0.25 mm đi giữa phải cách tâm nhau
ít nhất 0.95 + 0.85 = 1.80 mm, thoải mái là 0.95 + 1.25 = 2.20 mm, hai track là 2.95 mm. Xếp hai điện trở sát nhau ở bước 1.6 mm (khe 0.65 mm) là đóng luôn lối đó.

**Cách dùng khi bố trí.** Chạy `--lanes` ngay sau khi đặt linh kiện. Vạch đỏ là khe đóng: khi đi dây coi nó như một bức tường. Với mỗi hàng linh kiện mà đường ratsnest phải băng qua,
đếm số net cần băng qua và tìm khe xanh có đủ số track; không có thì nới linh kiện ngay lúc đó, khi chưa có track nào phải vẽ lại. Một hàng tụ decoupling xếp khít là một bức tường
dài bằng cả hàng: nếu có đường phải qua, chừa một cửa (bỏ trống một bước) ở đúng chỗ đường đó đi tới.

![T27: khe giữa các linh kiện quanh mạch tự nạp. Đỏ: khe đóng; cam: lọt một track 0.25 mm với 0.3 mm mỗi bên; xanh: số track đi lọt](img/khe-giua-hai-pad-T27.png)

**Vì sao là 0.3 mm.** Đó là chỗ hẹp nhất đang có trong 50 thiết kế tham chiếu: net EN của T27 đi qua khe 0.85 mm giữa pad của C8 và R3, hai linh kiện mà chính nó nối tới.
Ngưỡng được đặt để giữ nguyên hiện trạng của bộ tham chiếu, không suy ra từ một tiêu chuẩn nào. Mục tiêu khi còn chỗ vẫn là 0.5 mm.

| | Chỗ track đi giữa hai pad của hai linh kiện (khe ≤ 2.5 mm) | `block` | `tight` | Khe hẹp nhất có track đi qua |
|---|---|---|---|---|
| 12 board ngoài | 1359 | 57, ở 6/12 board | 109 | 0.47 mm |
| 50 thiết kế ở đây | 548 | 0 | 37 | 0.85 mm |

Phép kiểm chỉ xét pad của hai linh kiện khác nhau; via, track khác và mép board là việc của DRC và `refkit.room`. Pad ô-van tính theo hình chữ nhật bao, nên khe đo được hẹp hơn thật một chút.
`python -m refkit.gaps "refdesigns/*/board.kicad_pcb"` chạy trong CI.

### Ba câu hỏi trước khi vẽ một track

Hai phép kiểm trên bắt lỗi sau khi đã vẽ. Để khỏi vẽ ra lỗi, mỗi track trả lời ba câu này trước khi có toạ độ đầu tiên:

1. **Đường thẳng nối hai pad có cắt bụng linh kiện nào, hay khe đỏ nào không?** Có thì chưa vẽ. Quay lại bố trí và làm theo thứ tự năm bước của mục "Bụng linh kiện":
   chỗ bắt chéo có thật không → xoay IC → dời linh kiện về một phía hoặc nới khe → đi vòng theo mép board → chứng minh không phẳng rồi mới đổi lớp.
2. **Hành lang sẽ đi rộng bao nhiêu, và bao nhiêu net cùng đi qua đó?** Lấy số từ bảng trên. Thiếu chỗ thì nới linh kiện, không thu nhỏ khoảng cách.
3. **Track ra khỏi pad theo hướng nào?** Vuông góc với mép pad, đúng trục pad, và hướng ra phía có hành lang đã chọn ở câu 2 (mục "Track vào pad").

Việc sửa luôn nằm ở bố trí. Nắn lại một track vài phần mười milimét không làm khe rộng ra và không đưa nó ra khỏi bụng linh kiện.

### Ba ví dụ của lần soát đầu

![T21: net EN và nhánh +3V3 trước và sau](img/geometry_T21_core.png)

![T03: khối USB-C + IC ESD trước và sau](img/geometry_T03_usb.png)

![T38: cặp RS-485 trước và sau](img/geometry_T38_ab.png)

Mỗi lần thử lưu vào một thư mục `aN/` mới (theo `README.md` mục 4); không ghi đè lần trước.
