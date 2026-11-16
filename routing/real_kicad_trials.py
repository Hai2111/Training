#!/usr/bin/env python3
"""Experimental REAL DSN/SES routing on two placement variants.

Requires KiCad 10 pcbnew, kicad-cli, Java25, and verified Freerouting 2.5.0 jar.
If unavailable, record precise blocker. Never mutate owner/source PCB.
This is an experiment, not a fabrication release or native DRC PASS.
"""
from __future__ import annotations
import hashlib
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import time
import traceback

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "stm8_rgb_usb_c_v2" / "stm8_rgb_usb_c_v2.kicad_pcb"
CANDIDATES = ROOT / "routing" / "candidates"
OUT = ROOT / "review" / "real_trials_2026-11-17"
TRIALS = ("T01_Q2_locked", "T02_RGB_grouped")
JAR = Path(os.getenv("FREEROUTING_JAR", "/tmp/freerouting-2.5.0.jar"))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def call(args, logfile, timeout=420):
    with logfile.open("w", encoding="utf-8", errors="replace") as fp:
        fp.write("$ " + " ".join(map(str,args)) + "\n")
        fp.flush()
        try:
            p=subprocess.run(list(map(str,args)), stdout=fp,stderr=subprocess.STDOUT,timeout=timeout)
            return p.returncode
        except Exception as e:
            fp.write("TOOL_ERROR: " + repr(e))
            return -1

def evaluate(pcb, dest, cli="kicad-cli"):
    status = {}
    for view, layers in [("front", "F.Cu,F.Silkscreen,Edge.Cuts"),("back","B.Cu,B.Silkscreen,Edge.Cuts")]:
        svg = dest / (view + ".svg")
        rc = call([cli,"pcb","export","svg","--mode-single","--layers",layers,
                   "--fit-page-to-board","--exclude-drawing-sheet","--output",svg,pcb], dest/(view+"_export.log"))
        status[view] = {"command_exit":rc,"exists":svg.exists()}
    drc_path=dest/"drc.txt"
    rc=call([cli,"pcb","drc","--refill-zones","--schematic-parity","--severity-all",
             "--all-track-errors","--output",drc_path,pcb],dest/"drc_exec.log",180)
    import re
    violations = None
    if drc_path.exists():
        m = re.search(r"Found\s+(\d+)\s+DRC violations", drc_path.read_text(errors="replace"))
        if m:
            violations = int(m.group(1))
    status["drc"]={"command_exit":rc,"log_exists":drc_path.exists(),
                   "reported_violations":violations,
                   "native_drc_pass":rc == 0 and violations == 0}
    return status

def run():
    OUT.mkdir(parents=True, exist_ok=True)
    expected = sha(SOURCE)
    board_base = {"sha256":expected, "bytes":SOURCE.stat().st_size}
    print("Input GitHub board", board_base)
    report = {"status":"EXPERIMENTAL_NOT_RELEASED",
              "source_board":str(SOURCE.relative_to(ROOT)), "source":board_base,
              "kicad":None,"freerouting":None,"trials":{},
              "native_drc_pass":False,
              "caveat":"All results are source-revision-specific. The owner has a newer edited local PCB."}
    try:
        import pcbnew
        report["kicad"]=str(pcbnew.GetBuildVersion())
    except Exception as e:
        report["status"]="BLOCKED_NO_PCBNEW"
        report["exception"]=repr(e)
        (OUT/"results.json").write_text(json.dumps(report,indent=2))
        return 2
    if not JAR.is_file():
        report["status"]="BLOCKED_NO_FREEROUTING_JAR"
        (OUT/"results.json").write_text(json.dumps(report,indent=2))
        return 2
    report["freerouting"]=str(JAR)
    if (OUT/"B00_baseline").exists():
        shutil.rmtree(OUT/"B00_baseline")
    (OUT/"B00_baseline").mkdir(exist_ok=True)
    report["baseline_native"]=evaluate(SOURCE,OUT/"B00_baseline")
    for case in TRIALS:
        trial = OUT/case
        if trial.exists():
            shutil.rmtree(trial)
        trial.mkdir(exist_ok=True)
        input_board=CANDIDATES/case/"stm8_rgb_usb_c_v2.kicad_pcb"
        outboard=trial/"stm8_rgb_usb_c_v2.kicad_pcb"
        for suffix in (".kicad_pro", ".kicad_sch"):
            psrc = CANDIDATES/case/("stm8_rgb_usb_c_v2"+suffix)
            if psrc.is_file():
                shutil.copy2(psrc, trial/psrc.name)
        for extra in ("sym-lib-table", "stm8_local.kicad_sym", "fp-lib-table"):
            psrc = CANDIDATES/case/extra
            if psrc.exists():
                shutil.copy2(psrc, trial/psrc.name)
        rec={"status":"START","input_sha256":sha(input_board)}
        report["trials"][case]=rec
        try:
            board=pcbnew.LoadBoard(str(input_board.resolve()))
            dsn=(trial/"board.dsn").resolve()
            if not pcbnew.ExportSpecctraDSN(board,str(dsn)):
                raise RuntimeError("KiCad ExportSpecctraDSN returned false")
            rec["export_dsn_bytes"]=dsn.stat().st_size
            ses=(trial/"result.ses").resolve()
            rc=call(["java","-jar",JAR,"-de",dsn,
                     "-do",ses,"--router.autorouter.max_passes=12",
                     "--router.neck_width_um=200","--gui.enabled=false"],
                    trial/"freerouting.log",600)
            rec["router_exit"]=rc
            rec["ses_bytes"]=ses.stat().st_size if ses.exists() else 0
            if not ses.is_file() or ses.stat().st_size < 128:
                raise RuntimeError(f"Freerouting did not create usable SES, exit={rc}")
            if not pcbnew.ImportSpecctraSES(board,str(ses)):
                raise RuntimeError("KiCad ImportSpecctraSES returned false")
            pcbnew.SaveBoard(str(outboard.resolve()),board)
            rec["output_sha256"]=sha(outboard)
            rec["output_bytes"]=outboard.stat().st_size
            rec["validation"]=evaluate(outboard,trial)
            rec["status"]="ROUTED_NATIVE_DRC_UNVERIFIED" if not rec["validation"]["drc"]["native_drc_pass"] else "ROUTED_DRC_ZERO_REPORTED"
            # Further electrical / current / plane review mandatory even if DRC zero.
        except Exception as e:
            rec["status"]="FAILED_CANDIDATE"
            rec["error"]=repr(e)
            (trial/"error.txt").write_text(traceback.format_exc(),encoding="utf-8")
        (OUT/"results.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        print(case,rec["status"],rec.get("error",""))
    report["status"]="EXPERIMENT_FINISHED_REVIEW_REQUIRED"
    report["source_still_unchanged"] = sha(SOURCE)==expected
    (OUT/"results.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    return 0 if all(r["status"].startswith("ROUTED_") for r in report["trials"].values()) else 3

if __name__ == "__main__":
    sys.exit(run())
