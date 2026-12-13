#!/usr/bin/env python3
"""Chạy DRC native của KiCad trên một board và ghi kèm bằng chứng DRC đó thuộc về đúng file này.

    python -m refkit.drc board.kicad_pcb [--out drc.json] [--kicad-cli "C:\\Program Files\\KiCad\\10.0\\bin\\kicad-cli.exe"]

Sinh hai file:
  drc.json        nguyên văn kết quả `kicad-cli pcb drc --format json --severity-all --all-track-errors`
  drc.meta.json   SHA256 của board lúc chạy, phiên bản kicad-cli, dòng lệnh, thời điểm (UTC), và SHA256 của file luật riêng
                  <board>.kicad_dru nằm cạnh board (KiCad tự nạp file đó khi chạy DRC; None nếu không có)

refkit/score.py chỉ cho PASS khi drc.meta.json khớp SHA256 của file board đang chấm:
sửa board sau khi chạy DRC thì kết quả cũ không còn giá trị.
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys


def find_cli(explicit=None):
    for candidate in (explicit, os.environ.get("KICAD_CLI"), shutil.which("kicad-cli"),
                      r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe", r"C:\Program Files\KiCad\9.0\bin\kicad-cli.exe",
                      "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"):
        if candidate and os.path.exists(candidate):
            return candidate
    raise SystemExit("không tìm thấy kicad-cli; truyền --kicad-cli hoặc đặt biến KICAD_CLI")


def run(pcb, out=None, cli=None, parity=False):
    cli = find_cli(cli)
    pcb = os.path.abspath(pcb)
    out = os.path.abspath(out or os.path.join(os.path.dirname(pcb), "drc.json"))
    with open(pcb, "rb") as handle:
        digest = hashlib.sha256(handle.read().replace(b"\r\n", b"\n")).hexdigest()      # cùng cách băm với refkit/board.py
    rules = os.path.splitext(pcb)[0] + ".kicad_dru"         # luật riêng của board (refkit/plan.py: khe đồng đổ = bề rộng track); kicad-cli tự nạp
    rules_digest = None
    if os.path.exists(rules):
        with open(rules, "rb") as handle:
            rules_digest = hashlib.sha256(handle.read().replace(b"\r\n", b"\n")).hexdigest()
    command = [cli, "pcb", "drc", "--format", "json", "--severity-all", "--all-track-errors", "--output", out]
    if parity:
        command.append("--schematic-parity")
    command.append(pcb)
    done = subprocess.run(command, capture_output=True, text=True)
    if not os.path.exists(out):
        raise SystemExit(f"kicad-cli không tạo được báo cáo: {done.stderr.strip() or done.stdout.strip()}")
    version = subprocess.run([cli, "--version"], capture_output=True, text=True).stdout.strip()
    with open(out, encoding="utf-8") as handle:
        report = json.load(handle)
    violations = [item for item in report.get("violations", []) if not item.get("excluded")]
    summary = {"errors": sum(1 for item in violations if item.get("severity") == "error"),
               "warnings": sum(1 for item in violations if item.get("severity") != "error"),
               "unconnected": len(report.get("unconnected_items", [])), "parity": len(report.get("schematic_parity", []))}
    meta = {"pcb": os.path.basename(pcb), "pcb_sha256": digest, "kicad_cli_version": version,
            "arguments": [os.path.basename(item) if os.path.sep in item else item for item in command[1:]],
            "utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "summary": summary,
            "rules": os.path.basename(rules) if rules_digest else None, "rules_sha256": rules_digest}
    with open(os.path.splitext(out)[0] + ".meta.json", "w", encoding="utf-8") as handle:
        json.dump(meta, handle, indent=1)
    return report, meta


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pcb")
    parser.add_argument("--out")
    parser.add_argument("--kicad-cli")
    parser.add_argument("--schematic-parity", action="store_true", help="chỉ dùng khi cạnh board có .kicad_sch")
    args = parser.parse_args()
    report, meta = run(args.pcb, args.out, args.kicad_cli, args.schematic_parity)
    print(json.dumps(meta["summary"]))
    for item in [v for v in report.get("violations", []) if v.get("severity") == "error" and not v.get("excluded")][:15]:
        position = (item.get("items") or [{}])[0].get("pos", {})
        print(f"  error {item.get('type')}: {item.get('description')} @ ({position.get('x')}, {position.get('y')}) " +
              " | ".join(entry.get("description", "") for entry in item.get("items", [])))
    for item in report.get("unconnected_items", [])[:15]:
        print("  unconnected: " + " | ".join(entry.get("description", "") for entry in item.get("items", [])))
    sys.exit(1 if meta["summary"]["errors"] or meta["summary"]["unconnected"] else 0)


if __name__ == "__main__":
    main()
