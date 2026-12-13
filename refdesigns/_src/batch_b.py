"""Đợt B: nguồn vào từ USB-C."""
from common import Design, usb_power, usb_esd, ldo_ap2112, ldo_ams1117


def T03():
    d = Design("T03", 12.8, 15.3, "193 mm2 (gợi ý 225).")
    usb_esd(d, 6.2)
    d.zone()
    d.accept("Cặp D+/D- không có đoạn nào đi cặp ngoài 1.0 mm ở hai pad kề nhau của connector: IC ESD đứng cách connector 2 mm, hai kênh của nó cách nhau 1.9 mm, "
             "và cặp kết thúc ngay ở đó.")
    d.unverify("Topology T03 không có nơi nhận D+/D-: cặp dữ liệu kết thúc tại chân 1 và 3 của IC ESD.")
    return d


def T06():
    d = Design("T06", 13.5, 22.9, "309 mm2; gợi ý 15x15 không khả thi (courtyard 216 mm2 = 96%). Ngắn hơn bản trước 1.2 mm: không còn tuyến VBUS vòng phía nam hai điện trở CC, nên D1 đứng ngay dưới khối USB.")
    taps = usb_power(d, 6.5, net="VBUS")
    d.at("D1", 6.6, 14.0, 180, "Schottky của nhánh USB nằm ngay dưới khối USB (courtyard cách courtyard hai điện trở CC 0.32 mm): anode nhận VBUS đi xuống từ pad tụ bulk, cathode quay về E. "
                               "Thấp hơn bản trước 0.3 mm để đoạn chéo của VBUS vào anode cách góc pad GND của điện trở CC2 0.53 mm (trước 0.32 mm).")
    d.at("C2", 11.3, 13.05, 90, "Tụ 22u tại nút OR, pad GND quay lên: pad 1 cùng tung độ cathode D1 (khe 0.73 mm) và cùng hoành độ cathode D2, nên cả hai cathode vào pad tụ bằng đoạn thẳng đúng trục.")
    d.at("J2", 3.5, 18.2, -90, "Cạnh W; chân 1 (VEXT) thẳng hàng với D2.")
    d.at("D2", 9.3, 18.2, 180, "Schottky của nhánh ngoài, song song dưới D1, cathode cùng phía và thẳng dưới pad 1 của tụ.")
    d.r("VBUS", taps["left"], "y=11.75", "se 1.05", "D1.2", w=0.5,
        why="VBUS rời pad tụ bulk xuống dưới theo trục pad (nguồn -> pad tụ -> tải), một đoạn chéo 1.05 mm (cách góc pad GND của điện trở CC2 0.53 mm) rồi 0.3 mm thẳng vào anode D1 từ phía trên theo trục pad.")
    d.r("+5V", "D1.1", "C2.1", w=0.6, why="Cathode D1 thẳng vào tụ.")
    d.r("+5V", "D2.1", "C2.1", w=0.5, why="Cathode D2 thẳng lên pad 1 của tụ: nút OR nằm ngay trên pad tụ, 3.1 mm.")
    d.r("VEXT", "J2.1", "D2.2", w=0.6, why="Thẳng.")
    d.gv("C2.2", "n 1.05")
    d.zone()
    d.unverify("Topology T06 không có connector ra cho +5V.")
    return d


def T13():
    d = Design("T13", 15.6, 20.2, "315 mm2; gợi ý 15x15 không khả thi (courtyard 200 mm2 = 89%). Một trunk +5V thẳng dọc cạnh W: pad VBUS -> TVS -> tụ bulk -> tụ vào -> chân VIN.")
    taps = usb_power(d, 6.5, net="+5V", tvs="D1", C="C1")
    ldo_ams1117(d, 8.7, 16.1, U="U1", CI="C2", CO="C3", ci="trunk")
    d.r("+5V", taps["left"], "C2.1", "U1.3", w=0.6,
        why="+5V rời pad tụ bulk thẳng xuống 5.6 mm, vào pad tụ vào của LDO từ phía trên đúng trục, rồi rời pad về E sang chân VIN: nguồn -> TVS -> tụ bulk -> tụ vào -> chân VIN, không nhánh rẽ.")
    d.zone()
    d.unverify("Topology T13 không có connector ra cho +3V3.")
    return d


def T15():
    d = Design("T15", 15.6, 23.9, "373 mm2 (gợi ý 400). Ba khối xếp dọc: USB, AMS1117, AP2112K; một trunk +5V chạy thẳng dọc cạnh W và đi xuyên pad tụ vào của từng LDO.")
    taps = usb_power(d, 6.5, net="+5V", tvs="D1", C="C1")
    ldo_ams1117(d, 8.7, 16.1, U="U1", CI="C2", CO="C3", ci="trunk")
    ldo_ap2112(d, 9.0, 21.6, U="U2", CI="C4", CO="C5", vin="+5V", vout="+3V3_AUX")
    d.r("+5V", taps["left"], "C2.1", "U1.3", w=0.6,
        why="+5V rời pad tụ bulk thẳng xuống, vào pad tụ vào của AMS1117 từ phía trên đúng trục, rồi rời pad về E sang chân VIN.")
    d.r("+5V", "C2.1", "y=20.15", "se 0.5", "C4.1", "U2.1", w=0.5,
        why="Trunk đi tiếp: rời pad tụ vào của AMS1117 qua mép dưới (trunk đi XUYÊN pad tụ), xuống AP2112K, vát 45° rồi vào pad tụ vào của nó từ phía W đúng trục, tiếp tới chân VIN. "
            "Mỗi LDO có tụ vào riêng nằm trên đường của nó.")
    d.zone()
    d.unverify("Topology T15 không có connector ra cho hai rail 3V3.")
    return d
