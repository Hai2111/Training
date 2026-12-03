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
    d = Design("T06", 13.5, 24.1, "325 mm2; gợi ý 15x15 không khả thi (courtyard 216 mm2 = 96%). Dài hơn 0.6 mm so với trước: D1 lùi xuống để trunk VBUS không phải đi giữa hai pad của điện trở CC.")
    taps = usb_power(d, 6.5, net="VBUS", c_via="west", trunk=True)
    d.at("D1", 6.6, 14.9, 180, "Schottky của nhánh USB nằm ngay dưới khối USB: anode nhận VBUS đi xuống từ pad tụ bulk, cathode quay về E. Thấp hơn tuyến vòng VBUS 1.6 mm để đoạn chéo của trunk nằm trọn giữa tuyến vòng và mép pad anode.")
    d.at("C2", 11.3, 13.95, 90, "Tụ 22u tại nút OR, pad GND quay lên: pad 1 cùng tung độ cathode D1 (khe 0.73 mm) và cùng hoành độ cathode D2, nên cả hai cathode vào pad tụ bằng đoạn thẳng đúng trục.")
    d.at("J2", 3.5, 19.4, -90, "Cạnh W; chân 1 (VEXT) thẳng hàng với D2.")
    d.at("D2", 9.3, 19.4, 180, "Schottky của nhánh ngoài, song song dưới D1, cathode cùng phía và thẳng dưới pad 1 của tụ.")
    d.r("VBUS", taps["left"], "y=12.6", "se 1.05", "D1.2", w=0.5,
        why="VBUS rời pad tụ bulk xuống dưới theo trục pad, đi thẳng qua điểm chữ T của tuyến vòng (y=12.2), rồi một đoạn chéo 1.05 mm và 0.35 mm thẳng vào anode D1 theo trục pad.")
    d.r("+5V", "D1.1", "C2.1", w=0.6, why="Cathode D1 thẳng vào tụ.")
    d.r("+5V", "D2.1", "C2.1", w=0.5, why="Cathode D2 thẳng lên pad 1 của tụ: nút OR nằm ngay trên pad tụ, 3.1 mm.")
    d.r("VEXT", "J2.1", "D2.2", w=0.6, why="Thẳng.")
    d.gv("C2.2", "n 1.05")
    d.zone()
    d.accept("R_DETOUR trên VBUS: tuyến nối hai pad VBUS vòng phía nam hai điện trở CC.")
    d.unverify("Topology T06 không có connector ra cho +5V.")
    return d


def T13():
    d = Design("T13", 15.6, 21.4, "334 mm2; gợi ý 15x15 không khả thi (courtyard 200 mm2 = 89%).")
    taps = usb_power(d, 6.5, net="+5V", c_via="west", tvs="D1", C="C1", trunk=True)
    ldo_ams1117(d, 11.0, 16.1, U="U1", CI="C2", CO="C3")
    d.r("+5V", taps["left"], "y=17.9", "se 0.5", "C2.1", "U1.3", w=0.6, why="+5V xuống khối LDO giữa tụ bulk và R2, qua pad tụ vào rồi tới chân VIN.")
    d.gv("C3.2", "n 1.05")
    d.zone()
    d.accept("R_DETOUR trên +5V: tuyến nối hai pad VBUS vòng phía nam hai điện trở CC.")
    d.unverify("Topology T13 không có connector ra cho +3V3.")
    return d


def T15():
    d = Design("T15", 15.6, 25.3, "395 mm2 (gợi ý 400). Ba khối xếp dọc: USB, AMS1117, AP2112K; một trunk +5V chạy dọc cạnh W.")
    taps = usb_power(d, 6.5, net="+5V", c_via="west", tvs="D1", C="C1", trunk=True)
    ldo_ams1117(d, 11.0, 16.1, U="U1", CI="C2", CO="C3")
    ldo_ap2112(d, 9.0, 23.0, U="U2", CI="C4", CO="C5", vin="+5V", vout="+3V3_AUX")
    d.r("+5V", taps["left"], "y=17.9", "se 0.5", "C2.1", "U1.3", w=0.6, why="Nhánh vào AMS1117 qua pad tụ vào.")
    d.r("+5V", [taps["left_x"], 17.9], "y=21.55", "se 0.5", "C4.1", "U2.1", w=0.5, why="Trunk đi tiếp xuống AP2112K: mỗi LDO có tụ vào riêng trên nhánh của nó.")
    d.gv("C3.2", "n 1.05")
    d.zone()
    d.accept("R_DETOUR trên +5V: tuyến nối hai pad VBUS vòng phía nam hai điện trở CC, và trunk đi dọc cạnh W để cấp hai LDO.")
    d.unverify("Topology T15 không có connector ra cho hai rail 3V3.")
    return d
