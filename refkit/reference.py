#!/usr/bin/env python3
"""Quản lý bộ thiết kế tham chiếu trong refdesigns/ (Python thuần, không cần KiCad).

    python -m refkit.reference rebuild   chấm lại mọi thiết kế, ghi score.json, baselines.json, NOTES.md, README.md
    python -m refkit.reference check     chấm lại và so với file đã commit; khác là lỗi (dùng trong CI)

Mỗi thư mục refdesigns/Txx_<tên>/ gồm:
  plan.json          bản layout viết tay: vị trí, tuyến, lý do (nguồn sự thật)
  board.kicad_pcb    do refkit/plan.py biên dịch từ plan.json bằng KiCad
  board.kicad_pro    luật thiết kế đã dùng
  drc.json           DRC native của KiCad;  drc.meta.json: SHA256 của board lúc chạy DRC
  score.json         kết quả refkit/score.py (metrics.geometry: kiểm hình học từng net; metrics.pad_entry: cách track vào pad; đều từ refkit/geometry.py)
  board.png          ảnh hai lớp đồng
  NOTES.md           sinh tự động từ các file trên
"""
import glob
import json
import math
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import geometry
from refkit import score as scoring

ROOT = scoring.ROOT
BASELINE_KEYS = ("ratsnest_crossings", "area_mm2", "hpwl_mm", "track_len_mm", "vias")


def carries(width_mm, rise=10.0, copper_um=35.0):
    """Dòng (A) theo công thức đồ thị IPC-2221 cho dây dẫn lớp ngoài. Ước lượng."""
    area_mil2 = (width_mm / 0.0254) * (copper_um / 25.4)
    return 0.048 * rise ** 0.44 * area_mil2 ** 0.725


def designs():
    out = []
    for folder in sorted(glob.glob(os.path.join(ROOT, "refdesigns", "T[0-9][0-9]_*"))):
        if os.path.exists(os.path.join(folder, "plan.json")) and os.path.exists(os.path.join(folder, "board.kicad_pcb")):
            out.append((os.path.basename(folder)[:3], folder))
    return out


def score_design(topology_id, folder, baseline):
    drc = os.path.join(folder, "drc.json")
    return scoring.score_file(topology_id, os.path.join(folder, "board.kicad_pcb"), drc if os.path.exists(drc) else None, baseline=baseline)


def notes(topology, folder, plan, report):
    metrics = report["metrics"]
    drc = metrics.get("drc")
    meta_path = os.path.join(folder, "drc.meta.json")
    meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else {}
    lines = [f"# {topology['id']} {topology['name']} — thiết kế tham chiếu", "",
             f"> {topology['intent']}", "",
             "Sinh tự động bởi `python -m refkit.reference rebuild` từ `plan.json`, `score.json`, `drc.json`. Không sửa tay.", "",
             "![hai lớp đồng](board.png)", "",
             "## Kết quả", "",
             "| Mục | Giá trị |", "|---|---|",
             f"| Trạng thái | **{report['status']}** |",
             f"| Điểm | tổng {report['score']['total']} · bố trí {report['score']['placement']} · đi dây {report['score']['routing']} |",
             f"| Board | {metrics['board_mm'][0]} x {metrics['board_mm'][1]} mm = {metrics['area_mm2']} mm² (dataset gợi ý {metrics['suggested_area_mm2']} mm²; tổng courtyard {metrics['courtyard_area_mm2']} mm²) |",
             f"| Track / via | {metrics['tracks']} đoạn, {metrics['track_len_mm']} mm / {metrics['vias']} via ({metrics.get('vias_by_class', {})}) |",
             f"| Giao cắt ratsnest / HPWL | {metrics['ratsnest_crossings']} / {metrics['hpwl_mm']} mm |"]
    shapes = metrics.get("geometry")
    if shapes:
        review = ", ".join(f"{name} {shapes[name]}" for name in geometry.REVIEW if shapes[name]) or "không có"
        lines.append(f"| Hình học từng net (`refkit/geometry.py`) | {sum(shapes[name] for name in geometry.BLOCKING)} lỗi chặn "
                     f"({', '.join(f'{name} {shapes[name]}' for name in geometry.BLOCKING)}); mục chỉ để xem xét: {review} |")
    entries = metrics.get("pad_entry")
    if entries and entries.get("crossings"):
        lines.append(f"| Track vào pad | {entries['crossings']} chỗ trục track cắt mép pad cùng net: {entries['clean_pct']} % vuông góc và đúng trục "
                     f"({entries['diagonal']} chéo, {entries['off_axis']} lệch trục, {entries['grazes']} chỗ đồng của đoạn gập lấn vào pad) |")
    if isinstance(drc, dict):
        lines += [f"| DRC native | KiCad {drc.get('kicad_version')}: {drc['errors']} lỗi, {drc['unconnected']} chưa nối, {drc['warnings']} cảnh báo {drc['by_kind'] if drc['by_kind'] else ''} |",
                  f"| DRC thuộc đúng file này | {'có' if metrics.get('drc_bound_to_this_file') else 'KHÔNG'} (SHA256 `{report['pcb_sha256'][:16]}…`, chạy {meta.get('utc', '?')}) |"]
    lines += ["", "## Bố trí (do người viết quyết định, công cụ chỉ đặt)", "", f"Board: {plan['board'].get('why', '')}", "",
              "| Ref | Linh kiện | x, y (mm) | Góc | Vì sao |", "|---|---|---|---|---|"]
    parts = {part["ref"]: part for part in topology["parts"]}
    for ref, spot in plan["placement"].items():
        lines.append(f"| {ref} | {parts[ref]['part']} {parts[ref].get('value', '')} | {spot['at'][0]}, {spot['at'][1]} | {spot.get('rot', 0)}° | {spot.get('why', '')} |")
    if metrics.get("satellites"):
        lines += ["", "## Vệ tinh so với ngưỡng có căn cứ ngoài", "",
                  "| Ref | Loại | Pad đích | Khe đồng–đồng | Ngưỡng tốt / tối đa | Đường đồng tới chân |", "|---|---|---|---|---|---|"]
        limits = scoring.load_limits()["satellite_gap_mm"]
        for ref, info in metrics["satellites"].items():
            path = metrics.get("decoupling_path_mm", {}).get(ref)
            lines.append(f"| {ref} | {info['kind']} | {info['target']} | {info['gap_mm']} mm | {limits[info['kind']]['good']} / {limits[info['kind']]['max']} mm | {'' if path is None else str(path) + ' mm'} |")
        lines += ["", "Căn cứ của từng ngưỡng: `refkit/limits.json` và `evidence/external/README.md`."]
    lines += ["", "## Đi dây (từng tuyến do người viết chọn; không autorouter)", "",
              "| Net | Lớp | Rộng | Tuyến | Vì sao |", "|---|---|---|---|---|"]
    widths = set()
    klass = {net["name"]: net["class"] for net in topology["nets"]}
    for route in plan.get("routes", []):
        if klass.get(route["net"]) in ("power", "gnd"):
            widths.add(route.get("width", 0.25))
        path = " → ".join(str(token) for token in route["path"])
        lines.append(f"| {route['net']} | {route.get('layer', 'F.Cu')} | {route.get('width', 0.25)} | `{path}` | {route.get('why', '')} |")
    for zone in plan.get("zones", []):
        lines.append(f"| {zone['net']} | zone {', '.join(zone['layers'])} | — | toàn board | {zone.get('why', '')} |")
    lines += ["", "## Kiểm tra vật lý", "",
              "Dòng cho phép theo IPC-2221 (lớp ngoài, đồng 35 µm, tăng 10 °C), chỉ là ước lượng:", "",
              "| Bề rộng dùng cho nguồn/GND | Dòng ước lượng |", "|---|---|"]
    lines += [f"| {width} mm | {carries(width):.2f} A |" for width in sorted(widths)]
    ratios = metrics.get("detour_ratio", {})
    if ratios:
        lines += ["", "Tỉ lệ chiều dài track / cây ngắn nhất qua tâm pad: " + ", ".join(f"{net} ×{ratio}" for net, ratio in ratios.items()) + "."]
    for pair in metrics.get("diff_pairs", []):
        lines += ["", f"Cặp vi sai {pair['nets'][0]}/{pair['nets'][1]}: {pair['len_mm'][0]} mm / {pair['len_mm'][1]} mm, lệch {pair['mismatch_mm']} mm "
                      "(1 mm ≈ 6 ps trên FR-4; USB full-speed 12 Mbit/s có bit 83 ns). Trở kháng không kiểm soát được trên board 2 lớp 1.6 mm."]
    if report["findings"]:
        lines += ["", "## Điểm bị trừ và lý do chấp nhận", ""]
        lines += [f"- **{item['check']}** (−{item['lost']}): {item['msg']}." for item in report["findings"]]
    if plan.get("accepted"):
        lines += [""] + [f"- {text}" for text in plan["accepted"]]
    lines += ["", "## Chưa kiểm chứng", ""]
    lines += [f"- {text}" for text in plan.get("unverified", [])]
    lines += ["- Chưa có schematic `.kicad_sch`: netlist được đối chiếu với `dataset/topologies.json` bằng cổng `G_NET` của `refkit/score.py`, không phải bằng `--schematic-parity` của KiCad.",
              "- Pinout các linh kiện đánh `verify: true` trong `dataset/components.json` chưa được đối chiếu với datasheet đúng MPN.",
              "- Dòng tải thật không có trong topology; bảng IPC-2221 ở trên chỉ nói bề rộng đã dùng chịu được bao nhiêu.",
              "- Chưa chế tạo, chưa đo. Đây là thiết kế đã kiểm hình học và DRC, không phải thiết kế đã xác nhận sản xuất."]
    return "\n".join(lines) + "\n"


def index(components, topologies, reports):
    lines = ["# Thiết kế tham chiếu (reference designs)", "",
             "Sinh tự động bởi `python -m refkit.reference rebuild`. Mỗi thiết kế là một `plan.json` viết tay, biên dịch bằng `refkit/plan.py`,",
             "kiểm bằng DRC native của KiCad và chấm bằng `refkit/score.py`. Xem `NOTES.md` trong từng thư mục.", "",
             f"**{len(reports)} / {len(topologies)} topology đã có thiết kế tham chiếu.**", "",
             "| ID | Tên | Khó | Tham chiếu | Trạng thái | Điểm | Board (mm) | Track mm / via | DRC lỗi / chưa nối |", "|---|---|---|---|---|---|---|---|---|"]
    for topology_id, topology in topologies.items():
        if topology_id in reports:
            folder, report = reports[topology_id]
            metrics = report["metrics"]
            drc = metrics.get("drc") if isinstance(metrics.get("drc"), dict) else {}
            lines.append(f"| {topology_id} | {topology['name']} | {topology['difficulty']} | [{os.path.basename(folder)}]({os.path.basename(folder)}/NOTES.md) | **{report['status']}** | "
                         f"{report['score']['total']} | {metrics['board_mm'][0]} x {metrics['board_mm'][1]} | {metrics['track_len_mm']} / {metrics['vias']} | {drc.get('errors', '?')} / {drc.get('unconnected', '?')} |")
        else:
            lines.append(f"| {topology_id} | {topology['name']} | {topology['difficulty']} | — | chưa có | | | | |")
    return "\n".join(lines) + "\n"


def build():
    components, topologies = scoring.load_dataset()
    baselines, reports, files = {}, {}, {}
    for topology_id, folder in designs():
        raw = score_design(topology_id, folder, baseline=None)
        baselines[topology_id] = {key: raw["metrics"].get(key) for key in BASELINE_KEYS}
    files[os.path.join(ROOT, "refdesigns", "baselines.json")] = json.dumps(baselines, indent=1) + "\n"
    for topology_id, folder in designs():
        report = score_design(topology_id, folder, baseline=baselines[topology_id])
        reports[topology_id] = (folder, report)
        with open(os.path.join(folder, "plan.json"), encoding="utf-8") as handle:
            plan = json.load(handle)
        files[os.path.join(folder, "score.json")] = json.dumps(report, indent=1, ensure_ascii=False) + "\n"
        files[os.path.join(folder, "NOTES.md")] = notes(topologies[topology_id], folder, plan, report)
    files[os.path.join(ROOT, "refdesigns", "README.md")] = index(components, topologies, reports)
    return files, reports


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "check"
    files, reports = build()
    if mode == "rebuild":
        for path, content in files.items():
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
    stale = []
    for path, content in files.items():
        if not os.path.exists(path) or open(path, encoding="utf-8").read() != content:
            stale.append(os.path.relpath(path, ROOT))
    for topology_id, (folder, report) in reports.items():
        print(f"{topology_id} {report['status']:18} total={report['score']['total']:5} placement={report['score']['placement']:5} routing={report['score']['routing']}  {os.path.basename(folder)}")
    bad = [topology_id for topology_id, (_, report) in reports.items() if report["status"] != "PASS"]
    rough = [topology_id for topology_id, (_, report) in reports.items()
             if sum(report["metrics"].get("geometry", {}).get(name, 0) for name in geometry.BLOCKING)]
    if stale:
        print("KHÔNG KHỚP với file đã commit:", stale)
    if bad:
        print("Thiết kế tham chiếu không PASS:", bad)
    if rough:
        print("Thiết kế tham chiếu còn lỗi hình học chặn (python -m refkit.geometry <board>):", rough)
    sys.exit(1 if stale or bad or rough else 0)


if __name__ == "__main__":
    main()
