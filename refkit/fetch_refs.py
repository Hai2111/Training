#!/usr/bin/env python3
"""Tải lại các thiết kế tham chiếu bên ngoài đúng commit đã ghim và đo lại (cần git và mạng).

    python -m refkit.fetch_refs [--dir ext] [--check]

Đọc evidence/external/sources.json. Với mỗi nguồn: lấy đúng commit, chỉ checkout file .kicad_pcb
đã ghi, kiểm SHA256, chạy refkit/measure_ref.py. --check so kết quả đo với file *.measure.json
đã commit. CAD của bên ngoài KHÔNG được chép vào repo này: chỉ lưu số đo, URL, commit và giấy phép.
"""
import argparse
import json
import os
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import measure_ref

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


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", default=os.path.join(ROOT, "ext"), help="thư mục tạm chứa các repo tải về (không commit)")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with open(os.path.join(EVIDENCE, "sources.json"), encoding="utf-8") as handle:
        sources = json.load(handle)["sources"]
    failed = []
    for source in sources:
        pcb = fetch(source, args.dir)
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
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
