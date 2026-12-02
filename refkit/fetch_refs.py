#!/usr/bin/env python3
"""Tải lại các thiết kế tham chiếu bên ngoài đúng commit đã ghim và đo lại (cần git và mạng).

    python -m refkit.fetch_refs [--dir ext] [--check]

Đọc evidence/external/sources.json. Với mỗi nguồn: lấy đúng commit, chỉ checkout file .kicad_pcb
đã ghi, kiểm SHA256, chạy refkit/measure_ref.py, refkit/geometry.py và refkit/diffpair.py. --check so kết quả đo với các file
*.measure.json, geometry.json và pairs.json đã commit. CAD của bên ngoài KHÔNG được chép vào repo này: chỉ lưu số đo,
URL, commit và giấy phép.

    python -m refkit.fetch_refs --kicad-cli "C:\\Program Files\\KiCad\\10.0\\bin\\kicad-cli.exe"

ghi thêm vào pairs.json con số DRC của chính KiCad cho từng cặp vi sai (xem refkit/diffpair.py). Không có --kicad-cli thì
số của KiCad đã lưu được giữ nguyên, và --check vẫn kiểm rằng phép đo Python khớp với chúng.
"""
import argparse
import json
import os
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import diffpair, geometry, measure_ref

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE = os.path.join(ROOT, "evidence", "external")


def git(folder, *arguments):
    subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, text=True)


def fetch(source, base):
    folder = os.path.join(base, source["repo"].rsplit("github.com/", 1)[1].replace("/", "__"))
    if not os.path.isdir(os.path.join(folder, ".git")):
        os.makedirs(folder, exist_ok=True)
        git(folder, "init", "--quiet")
        git(folder, "remote", "add", "origin", source["repo"])
    git(folder, "fetch", "--quiet", "--depth", "1", "--filter=blob:none", "origin", source["commit"])
    git(folder, "sparse-checkout", "set", "--no-cone", "/" + source["pcb"])
    git(folder, "checkout", "--quiet", "FETCH_HEAD")
    return os.path.join(folder, *source["pcb"].split("/"))


def geometry_evidence(fetched):
    """fetched: [(nguồn trong sources.json, đường dẫn file .kicad_pcb), ...] -> nội dung evidence/external/geometry.json."""
    boards = {}
    for source, pcb in fetched:
        board = model.Board(pcb)
        found = geometry.audit(board)
        name = source["repo"].rsplit("github.com/", 1)[1].replace("/", "__")
        boards[name] = {"repo": source["repo"], "commit": source["commit"], "pcb": source["pcb"], "pcb_sha256": source["pcb_sha256"],
                        "segments": sum(1 for segment in board.segments if segment["kind"] == "segment"), "vias": len(board.vias), "pads": len(board.pads()),
                        "summary": geometry.summary(found), "pad_entry": geometry.entry_stats(board, found), "off_angle": found["off_angle"]}
    segments = sum(item["segments"] for item in boards.values())
    entries = {name: sum(item["pad_entry"][name] for item in boards.values()) for name in ("crossings", "diagonal", "off_axis", "grazes")}
    entries["clean_pct"] = round(100.0 * (entries["crossings"] - entries["diagonal"] - entries["off_axis"]) / entries["crossings"], 1) if entries["crossings"] else None
    return {"_note": ("Kiểm hình học từng net (python -m refkit.geometry <board.kicad_pcb>) trên các board tham chiếu ngoài của sources.json, đúng commit và SHA256 ghi ở đó. "
                      "'segments' chỉ đếm đoạn thẳng (cung tròn không xét góc). Dùng để quyết định phép kiểm nào đủ căn cứ để trừ điểm: chỉ off_angle và acute_bend "
                      "(acute_bend đã nằm trong R_CORNER). Các mục còn lại có ở phần lớn board thật nên refkit/score.py chỉ ghi vào metrics.geometry. "
                      "'pad_entry' của mỗi board: 'crossings' là số chỗ trục track cắt mép pad chữ nhật cùng net, 'clean_pct' là phần trăm chỗ cắt vuông góc và đúng trục pad; "
                      "'grazes' đếm riêng (đồng của track lấn vào pad mà trục track không vào pad). Mọi board ngoài đều có lỗi này, nên pad_entry là chuẩn riêng của "
                      "thiết kế tham chiếu trong repo (bắt buộc bằng 0), không phải căn cứ để trừ điểm board được chấm."),
            "tool": "refkit/geometry.py",
            "thresholds": {"off_angle_deg": geometry.ANGLE_TOLERANCE_DEG, "sliver_mm": geometry.SLIVER_MM, "centre_mm": geometry.CENTRE_MM,
                           "entry_skew_deg": geometry.ENTRY_SKEW_DEG, "long_edge_mm": geometry.LONG_EDGE_MM, "edge_margin_mm": geometry.EDGE_MARGIN_MM,
                           "graze_mm": geometry.GRAZE_MM, "via_pad_gap_mm": geometry.VIA_PAD_GAP_MM},
            "total": {"boards": len(boards), "segments": segments,
                      "findings": {name: sum(item["summary"][name] for item in boards.values()) for name in geometry.CHECKS},
                      "boards_with_any": {name: sum(1 for item in boards.values() if item["summary"][name]) for name in geometry.CHECKS},
                      "pad_entry": entries},
            "boards": boards}


PAIR_KEYS = ("nets", "kicad_recognises", "len_mm", "mismatch_mm", "total_mm", "tight_mm", "tight_pct", "gap_mm", "uncoupled_mm", "arcs")


def pair_evidence(fetched, saved=None, cli=None):
    """fetched -> nội dung evidence/external/pairs.json: mọi cặp vi sai của từng board, đo bằng refkit/diffpair.py.

    Trả về (nội dung, danh sách chỗ phép đo Python khác con số DRC của KiCad ghi kèm).
    """
    boards, wrong = {}, []
    for source, pcb in fetched:
        name = source["repo"].rsplit("github.com/", 1)[1].replace("/", "__")
        made = diffpair.record(pcb, source.get("pairs", []), kicad=bool(cli), cli=cli)
        if not made["pairs"]:
            continue
        before = ((saved or {}).get("boards", {}).get(name) or {})
        kept = {tuple(item["nets"]): item.get("kicad") for item in before.get("pairs", [])} if before.get("pcb_sha256") == made["pcb_sha256"] else {}
        pairs, segments = [], model.Board(pcb).segments
        for item in made["pairs"]:
            said = item.get("kicad") or kept.get(tuple(item["nets"]))
            wide = {}
            for section in item["sections"]:
                if section["gap_mm"] > item["tight_gap_max_mm"] + diffpair.DRC_EPSILON_NM / 1e6:
                    key = f"{section['gap_mm']:.2f}"
                    wide[key] = wide.get(key, 0.0) + section["len_mm"]
            tracks = [segment for segment in segments if segment["net"] in item["nets"]]
            entry = {**{key: item[key] for key in PAIR_KEYS}, "width_mm": sorted({segment["w"] for segment in tracks}),
                     "layers": sorted({segment["layer"] for segment in tracks}), "parallel_but_wide_mm": {gap: round(length, 2) for gap, length in sorted(wide.items(), key=lambda pair: float(pair[0])) if round(length, 2)}}
            if said:
                entry["kicad"] = said
                wrong += [f"{name} {'/'.join(item['nets'])}: {text}" for text in diffpair.disagreements({**item, "kicad": said})]
            pairs.append(entry)
        boards[name] = {"repo": source["repo"], "commit": source["commit"], "pcb": source["pcb"], "pcb_sha256": source["pcb_sha256"], "pairs": pairs}
        version = made.get("kicad_cli_version") or before.get("kicad_cli_version")
        if version and any("kicad" in item for item in pairs):
            boards[name]["kicad_cli_version"] = version
    note = ("Cặp vi sai trên các board tham chiếu ngoài của sources.json (python -m refkit.diffpair <board.kicad_pcb> [--pair P N] [--kicad]). "
            "'tight_mm' là chiều dài hai net chạy song song với khe đồng-đồng <= tight_gap_max_mm theo phép đo của DRC KiCad, viết lại bằng Python thuần; "
            "'total_mm' = max(dài P, dài N); 'parallel_but_wide_mm' = {khe: chiều dài} của các đoạn song song xa hơn ngưỡng đó. "
            "'kicad' (nếu có) là con số chính KiCad in ra khi chạy `kicad-cli pcb drc` với luật dò khe 0..tight_gap_max_mm trên cùng file: "
            "uncoupled_mm của hai phía phải bằng nhau. Cặp có kicad_recognises = false mang tên net KiCad không coi là cặp vi sai "
            "(RS-485 A/B), khai trong sources.json mục 'pairs'; KiCad không đo được chúng.")
    return {"_note": note, "tool": "refkit/diffpair.py", "tight_gap_max_mm": diffpair.TIGHT_GAP_MM, "boards": boards}, wrong


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", default=os.path.join(ROOT, "ext"), help="thư mục tạm chứa các repo tải về (không commit)")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--kicad-cli", help="đo thêm cặp vi sai bằng DRC của KiCad và ghi vào pairs.json")
    args = parser.parse_args()
    with open(os.path.join(EVIDENCE, "sources.json"), encoding="utf-8") as handle:
        sources = json.load(handle)["sources"]
    failed, fetched = [], []
    for source in sources:
        pcb = fetch(source, args.dir)
        fetched.append((source, pcb))
        result = measure_ref.measure(pcb, links=[tuple(item.split(":")) for item in source["links"]])
        target = os.path.join(EVIDENCE, source["measure"])
        same_file = result["sha256"] == source["pcb_sha256"]
        if args.check:
            with open(target, encoding="utf-8") as handle:
                same_numbers = json.load(handle) == json.loads(json.dumps(result))
        else:
            same_numbers = True
            with open(target, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
        print(f"{'ok  ' if same_file and same_numbers else 'KHÁC'} {source['repo']} @ {source['commit'][:12]}  sha256 {'khớp' if same_file else 'KHÔNG khớp'}")
        if not (same_file and same_numbers):
            failed.append(source["repo"])
    shapes = geometry_evidence(fetched)
    target = os.path.join(EVIDENCE, "geometry.json")
    if args.check:
        with open(target, encoding="utf-8") as handle:
            same_shapes = json.load(handle) == json.loads(json.dumps(shapes))
    else:
        same_shapes = True
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(shapes, indent=1, ensure_ascii=False) + "\n")
    print(f"{'ok  ' if same_shapes else 'KHÁC'} geometry.json: {shapes['total']['segments']} đoạn trên {shapes['total']['boards']} board, {shapes['total']['findings']}")
    if not same_shapes:
        failed.append("geometry.json")
    target = os.path.join(EVIDENCE, "pairs.json")
    saved = None
    if os.path.exists(target):
        with open(target, encoding="utf-8") as handle:
            saved = json.load(handle)
    pairs, wrong = pair_evidence(fetched, saved, None if args.check else args.kicad_cli)
    same_pairs = True
    if args.check:
        same_pairs = saved == json.loads(json.dumps(pairs))
    else:
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(pairs, indent=1, ensure_ascii=False) + "\n")
    count = sum(len(item["pairs"]) for item in pairs["boards"].values())
    asked = sum(1 for item in pairs["boards"].values() for pair in item["pairs"] if "kicad" in pair)
    print(f"{'ok  ' if same_pairs and not wrong else 'KHÁC'} pairs.json: {count} cặp trên {len(pairs['boards'])} board; {asked} cặp có số đo của DRC KiCad, {len(wrong)} chỗ không khớp")
    for text in wrong:
        print("     " + text)
    if not same_pairs or wrong:
        failed.append("pairs.json")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
