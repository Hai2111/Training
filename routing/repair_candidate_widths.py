#!/usr/bin/env python3
"""Repair experiment: widen sub-minimum tracks on COPIES of routed candidates.

A width change can create clearance collisions; do NOT claim success without
native DRC and trace-connectivity checks on the new file. This script does not
edit its input file or source and does not alter other geometry intentionally.
"""
import argparse
import json
from pathlib import Path
import hashlib
import shutil


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",required=True,type=Path)
    ap.add_argument("--output",required=True,type=Path)
    ap.add_argument("--min-mm",type=float,default=0.2)
    ap.add_argument("--report",required=True,type=Path)
    args=ap.parse_args()
    import pcbnew
    source=args.input.resolve()
    if args.output.resolve()==source:
        ap.error("Output must differ from source")
    before_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    for ext in (".kicad_pro",".kicad_sch"):
        p=source.with_suffix(ext)
        if p.is_file():
            shutil.copy2(p,args.output.with_suffix(ext))
    for name in ("sym-lib-table","stm8_local.kicad_sym"):
        p=source.parent/name
        if p.is_file():shutil.copy2(p,args.output.parent/name)

    board=pcbnew.LoadBoard(str(source))
    minimum=pcbnew.FromMM(args.min_mm)
    changes=[]
    for item in board.GetTracks():
        if isinstance(item,pcbnew.PCB_VIA):
            continue
        if item.GetWidth()<minimum:
            changes.append({"net":str(item.GetNetname()),
                            "from_mm":round(pcbnew.ToMM(item.GetWidth()),4),
                            "to_mm":args.min_mm})
            item.SetWidth(minimum)
    pcbnew.SaveBoard(str(args.output.resolve()),board)
    report={
        "source":str(source),"source_sha256":before_hash,"output":str(args.output),
        "output_sha256":hashlib.sha256(args.output.read_bytes()).hexdigest(),
        "source_unchanged":hashlib.sha256(source.read_bytes()).hexdigest()==before_hash,
        "widened_segment_count":len(changes),
        "widened_by_net":{},"release_status":"NOT_VALIDATED_REQUIRES_NATIVE_DRC"}
    for ch in changes:
        group=report["widened_by_net"].setdefault(ch["net"],{"count":0,"minimum_original_mm":1})
        group["count"]+=1
        group["minimum_original_mm"]=min(group["minimum_original_mm"],ch["from_mm"])
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps(report))
    return 0 if report["source_unchanged"] else 1


if __name__=="__main__":
    raise SystemExit(main())
