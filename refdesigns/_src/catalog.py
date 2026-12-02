"""Sinh refdesigns/CATALOG.md: danh sách 50 thiết kế tham chiếu theo nhóm, kèm số liệu đo từ score.json.

    python refdesigns/_src/catalog.py

Cột "Kỹ thuật chính" là ghi chú viết tay bên dưới; các cột còn lại đọc từ dataset và từ kết quả chấm.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

GROUPS = [("power_input", "Nguồn vào"), ("regulation", "Ổn áp"), ("protection", "Bảo vệ"), ("mcu_core", "Lõi MCU"), ("usb_uart", "USB-UART"),
          ("driver", "Mạch lái"), ("interface", "Giao tiếp"), ("input", "Ngõ vào"), ("system", "Hệ thống")]

TECHNIQUE = {
    "T01": "Hai pad VBUS nối bằng track chui dưới thân hai điện trở CC",
    "T03": "Hai chữ U lồng nhau cho D+/D-; IC ESD đặt xuyên dòng, D- là một đoạn thẳng từ pad tới chân IC",
    "T06": "Hai Schottky OR xếp song song, cathode cùng phía",
    "T13": "Khối USB và khối LDO xếp dọc, +5V đi giữa tụ bulk và R CC",
    "T15": "Một trunk +5V dọc cạnh W cấp hai LDO, mỗi LDO có tụ vào riêng",
    "T18": "NRST chui dưới thân TSSOP ra phía bắc; nguồn vòng phía nam",
    "T21": "Anten nhô khỏi mép board; cột 100n/tụ EN sát chân, cột 10u/R kéo ở ngoài",
    "T22": "Module xoay -90° để anten xa USB; D- thẳng một đường từ pad USB qua IC ESD xuống chân IO19",
    "T23": "Mỗi net UART một via, đầu kia của đoạn B.Cu là chân xuyên lỗ của header",
    "T24": "Cặp USB chui dưới thân SOIC-16 vào đầu trong của pad",
    "T25": "CH340C xoay 180° để nhận cặp USB đúng thứ tự sau IC ESD",
    "T26": "R 1k vắt ngang đường UART kia: hai net đổi chỗ không cần via",
    "T27": "Chỉ ra chỗ bắt chéo bắt buộc (TXD/RXD), đặt jumper B.Cu 3 mm ngay cạnh chip",
    "T28": "V3 nối VCC bằng track dưới thân SOIC",
    "T30": "PWM chui dưới thân TSSOP xuống kênh MOSFET",
    "T31": "PWM thứ ba chạy ngang dưới thân bốn điện trở 0603",
    "T32": "Bốn kênh lặp lại cách nhau 3.6 mm, cùng thứ tự với chân connector",
    "T33": "Hai diode SMA xếp dọc; LOAD1 chui giữa hai pad của D2",
    "T37": "Chân xuyên lỗ của header UART/SWIM làm chỗ đổi lớp: mỗi net một via",
    "T38": "DE đi dưới chân RO rồi chui dưới thân SOIC-8; A/B đối xứng",
    "T39": "TVS đứng ngay sau connector, trước mọi linh kiện khác",
    "T40": "Khối RS-485 đặt ngang hàng các chân IO17/IO18/IO8",
    "T42": "+3V3 sang cạnh E bằng B.Cu giữa hai chân xuyên lỗ: không via",
    "T43": "Hai làn phía bắc header, chui xuống giữa hai chân; CLK chui giữa pad hai tụ",
    "T44": "Bó SPI ngược thứ tự: vòng qua đầu hàng pad, vào pad từ phía nam dưới khe thẻ",
    "T49": "Trunk +3V3 thắt 0.3 mm chui giữa hai pad của R cầu chia",
    "T50": "Ghép các khối đã kiểm: USB+LDO, RS-485, microSD, lõi ESP32",
}


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def fallback(why):
    """Câu cuối của lý do chọn kích thước board, nếu nó nói về cách bố trí chứ không phải về diện tích."""
    last = why.split(". ")[-1].rstrip(".")
    return "—" if not last or "mm2" in last or "gợi ý" in last.lower() else last


def main():
    topologies = load(os.path.join(ROOT, "dataset", "topologies.json"))["topologies"]
    rows = {}
    for topology in topologies:
        folder = os.path.join(ROOT, "refdesigns", f"{topology['id']}_{topology['name']}")
        score = load(os.path.join(folder, "score.json"))
        plan = load(os.path.join(folder, "plan.json"))
        metrics = score["metrics"]
        vias = metrics.get("vias_by_class", {})
        other_vias = sum(count for kind, count in vias.items() if kind != "gnd")
        rows[topology["id"]] = {
            "topology": topology, "folder": os.path.basename(folder), "score": score["score"], "status": score["status"],
            "board": metrics["board_mm"], "area": metrics["area_mm2"], "suggested": metrics.get("suggested_area_mm2"),
            "vias": f"{other_vias} / {vias.get('gnd', 0)}", "crossings": metrics.get("ratsnest_crossings", 0),
            "parts": len(topology["parts"]), "nets": len(topology["nets"]),
            "technique": TECHNIQUE.get(topology["id"]) or fallback(plan["board"].get("why", "")),
            "accepted": len(plan.get("accepted", [])), "unverified": len(plan.get("unverified", [])),
            "geometry": metrics.get("geometry", {}), "pad_entry": metrics.get("pad_entry", {}),
        }
    scores = [row["score"]["total"] for row in rows.values()]
    passed = sum(1 for row in rows.values() if row["status"] == "PASS")
    blocking = ("off_angle", "sliver", "retrace", "acute_bend", "off_centre", "loose_end", "via_on_pad", "pad_entry")
    clean = sum(1 for row in rows.values() if not sum(row["geometry"].get(name, 0) for name in blocking))
    crossings = sum(row["pad_entry"].get("crossings", 0) for row in rows.values())
    faulty = sum(row["pad_entry"].get(name, 0) for row in rows.values() for name in ("diagonal", "off_axis"))
    grazes = sum(row["pad_entry"].get("grazes", 0) for row in rows.values())
    lines = ["# Danh sách thiết kế tham chiếu", "",
             "Sinh bởi `python refdesigns/_src/catalog.py` từ `score.json` và `plan.json` của từng thiết kế.", "",
             f"**{passed} / {len(rows)} thiết kế PASS** (DRC native KiCad: 0 lỗi, 0 chưa nối). Điểm thấp nhất {min(scores)}, cao nhất {max(scores)}, "
             f"trung bình {sum(scores) / len(scores):.1f}. "
             f"**{clean} / {len(rows)} không còn lỗi hình học chặn** khi kiểm từng net bằng `python -m refkit.geometry` (đoạn lệch góc, mẩu vụn, track đè, đầu track lệch tâm pad, "
             f"via trên hoặc sát pad, track vào pad chéo hay lệch trục). Trên cả {len(rows)} board có {crossings} chỗ trục track cắt mép pad chữ nhật hoặc ô-van: "
             f"{crossings - faulty} chỗ vuông góc và đúng trục, {faulty} chỗ chéo hoặc lệch trục, {grazes} chỗ đồng của đoạn gập lấn vào pad.", "",
             "- *Điểm* chấm bằng `refkit/score.py` với chính thiết kế này làm mốc giao cắt ratsnest (`baselines.json`), nên `P_CROSS` không bị trừ. "
             "Điểm cao chỉ nói thiết kế qua mọi phép kiểm hiện có, không nói nó tối ưu.",
             "- *Via*: số via trên net tín hiệu và nguồn / số via GND.",
             "- *Giao cắt*: số cặp đường ratsnest cắt nhau ở bố trí này (không tính GND). Mỗi giao cắt đã được giải bằng một kỹ thuật đi dây, không phải bằng cách bỏ qua.",
             "- *Chấp nhận / chưa kiểm*: số mục người viết tự khai trong `plan.json` (xem `NOTES.md` của từng thiết kế).",
             "- Cách giải từng loại bài toán: [PROBLEMS.md](PROBLEMS.md).", ""]
    for key, title in GROUPS:
        members = [row for row in rows.values() if row["topology"]["category"] == key]
        if not members:
            continue
        lines += [f"## {title} ({len(members)})", "",
                  "| ID | Bài | Linh kiện / net | Board (mm) | mm² (gợi ý) | Điểm | Via | Giao cắt | Chấp nhận / chưa kiểm | Kỹ thuật chính |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for row in members:
            topology = row["topology"]
            suggested = f"{row['area']:.0f} ({row['suggested']:.0f})" if row["suggested"] else f"{row['area']:.0f}"
            lines.append(f"| [{topology['id']}]({row['folder']}/NOTES.md) | {topology['intent']} ([ảnh]({row['folder']}/board.png)) | {row['parts']} / {row['nets']} | "
                         f"{row['board'][0]} x {row['board'][1]} | {suggested} | {row['score']['total']} | {row['vias']} | {row['crossings']} | "
                         f"{row['accepted']} / {row['unverified']} | {row['technique']} |")
        lines.append("")
    with open(os.path.join(ROOT, "refdesigns", "CATALOG.md"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines))
    print(f"{passed}/{len(rows)} PASS; điểm {min(scores)}..{max(scores)}")


if __name__ == "__main__":
    main()
