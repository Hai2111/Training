#!/usr/bin/env python3
"""Tải lại các thiết kế tham chiếu bên ngoài đúng commit đã ghim và đo lại (cần git và mạng).

    python -m refkit.fetch_refs [--dir ext] [--check]

Đọc evidence/external/sources.json. Với mỗi nguồn: lấy đúng commit, chỉ checkout file .kicad_pcb
đã ghi, kiểm SHA256, chạy refkit/measure_ref.py và refkit/geometry.py. --check so kết quả đo với các file
*.measure.json và geometry.json đã commit. CAD của bên ngoài KHÔNG được chép vào repo này: chỉ lưu số đo,
URL, commit và giấy phép.
"""
import argparse
import json
import os
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import geometry, measure_ref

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


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", default=os.path.join(ROOT, "ext"), help="thư mục tạm chứa các repo tải về (không commit)")
    parser.add_argument("--check", action="store_true")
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
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
