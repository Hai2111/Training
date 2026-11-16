#!/usr/bin/env python3
"""Non-destructive scoped routing controller: KiCad 10 + Freerouting JAR.

Default is PLAN ONLY. --execute runs KiCad/Freerouting on copied files.
NEVER touches the input .kicad_pcb. Results are candidates, not released boards.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def invoke(args, logfile, *, allowed=(0,)):
    command = [str(x) for x in args]
    print("+", " ".join(command))
    proc = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, errors="replace", check=False)
    logfile.parent.mkdir(parents=True, exist_ok=True)
    logfile.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode not in allowed:
        raise RuntimeError(f"Command exit={proc.returncode}; log={logfile}")
    return proc.returncode


def check_drc(cli, board, path, log):
    result = invoke([cli, "pcb", "drc", str(board), "--format", "json",
                     "--refill-zones", "--schematic-parity", "--severity-all",
                     "--all-track-errors", "--output", path], log, allowed=(0, 5, 6))
    if not path.is_file():
        raise RuntimeError("KiCad DRC did not generate JSON: " + str(path))
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        raise RuntimeError("KiCad DRC JSON cannot be parsed: " + str(e))
    types = {}
    for k in ("violations", "unconnected_items", "schematic_parity"):
        val = data.get(k)
        if isinstance(val, list):
            types[k] = Counter((item.get("type") or item.get("severity") or "UNKNOWN")
                               for item in val if isinstance(item, dict))
        else:
            types[k] = "UNKNOWN"
    return {"exit": result, "counts": {k: dict(v) if isinstance(v, Counter) else v
                                        for k, v in types.items()}, "raw_json": str(path)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--board", required=True, type=Path)
    ap.add_argument("--net", action="append", default=[], help="Repeat to reroute selected net")
    ap.add_argument("--outdir", type=Path, default=Path("routing_runs"))
    ap.add_argument("--pcb-python", default=sys.executable,
                    help="Interpreter with matching KiCad pcbnew binding")
    ap.add_argument("--jar", type=Path, help="Freerouting JAR, manually installed")
    ap.add_argument("--java", default="java")
    ap.add_argument("--kicad-cli", default="kicad-cli")
    ap.add_argument("--execute", action="store_true", help="Run on a sandboxed copy")
    ap.add_argument("--passes", type=int, default=8)
    a = ap.parse_args()
    a.board = a.board.resolve()
    if not a.board.is_file() or a.board.suffix != ".kicad_pcb":
        ap.error("--board must be a .kicad_pcb file")
    if len(set(a.net)) != len(a.net):
        ap.error("duplicate --net")
    if not a.net:
        ap.error("at least one explicit --net is required; never rip up all nets by default")
    if a.passes < 1 or a.passes > 50:
        ap.error("--passes must be in [1,50]")
    for ext in (".kicad_pro", ".kicad_sch"):
        if not a.board.with_suffix(ext).exists():
            ap.error("missing companion project file: " + str(a.board.with_suffix(ext)))
    source_hash = sha256(a.board)
    mode = {"source": str(a.board), "source_sha256": source_hash,
            "selection": a.net, "kind": "scoped routing experiment",
            "never_mutate_source": True, "status": "PLAN_ONLY"}
    if not a.execute:
        print(json.dumps(mode, indent=2, ensure_ascii=False))
        print("No board written. Add --execute with KiCad pcbnew Python + Freerouting JAR.")
        return
    if not a.jar or not a.jar.is_file():
        ap.error("--execute requires --jar <existing freerouting.jar>")
    run_dir = (a.outdir / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
                           + "_" + source_hash[:10])).resolve()
    if run_dir.exists():
        raise SystemExit("Run directory exists; refusing to overwrite: " + str(run_dir))
    input_dir, prepared, output, logs = (run_dir / x for x in ("input", "prepared", "candidate", "reports"))
    for folder in (input_dir, prepared, output, logs):
        folder.mkdir(parents=True, exist_ok=False)
    stem = a.board.stem
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_sch"):
        shutil.copy2(a.board.with_suffix(ext), input_dir / (stem + ext))
        if ext != ".kicad_pcb":
            shutil.copy2(a.board.with_suffix(ext), prepared / (stem + ext))
            shutil.copy2(a.board.with_suffix(ext), output / (stem + ext))
    # Preserve project-local symbol/footprint library tables for schematic-parity DRC.
    for name in ("sym-lib-table", "fp-lib-table", "stm8_local.kicad_sym"):
        local_file = a.board.parent / name
        if local_file.is_file():
            for folder in (input_dir, prepared, output):
                shutil.copy2(local_file, folder / local_file.name)
    dru = a.board.with_suffix(".kicad_dru")
    if dru.exists():
        for folder in (input_dir, prepared, output):
            shutil.copy2(dru, folder / dru.name)
    input_pcb = input_dir / a.board.name
    prepared_pcb = prepared / a.board.name
    candidate_pcb = output / a.board.name
    dsn, ses = run_dir / "selected.dsn", run_dir / "result.ses"
    worker = Path(__file__).resolve().with_name("kicad_worker.py")
    audit = {**mode, "run_dir": str(run_dir), "status": "IN_PROGRESS", "pcb_python": a.pcb_python,
             "kicad_cli": a.kicad_cli, "java": a.java, "freerouting_jar": str(a.jar)}
    (run_dir / "run.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    try:
        invoke([a.pcb_python, worker, "prepare", "--board", input_pcb,
                "--out", prepared_pcb, "--dsn", dsn, "--nets", *a.net,
                "--manifest", logs / "prepare.json"], logs / "prepare.log")
        # Freerouting 2.5.0 treats the entire -de argument as one input filename;
        # its former 'board.dsn+board.kicad_pro' combination is NOT accepted.
        # Use plain DSN; the actual 0.2 mm neck minimum is provided explicitly.
        # Warning: DSN is insufficient to encode all KiCad custom DRU constraints.
        # Native KiCad DRC/parity after import is mandatory; never report PASS
        # based on Freerouting's own completion status alone.
        invoke([a.java, "-jar", a.jar, "-de", dsn, "-do", ses,
                "--router.autorouter.max_passes=" + str(a.passes),
                "--gui.enabled=false", "--router.neck_width_um=200"],
                logs / "freerouting.log")
        if not ses.is_file() or ses.stat().st_size == 0:
            raise RuntimeError("Freerouting did not write valid SES")
        invoke([a.pcb_python, worker, "import", "--board", prepared_pcb,
                "--out", candidate_pcb, "--ses", ses,
                "--manifest", logs / "import.json"], logs / "import.log")
        invoke([a.pcb_python, worker, "snapshot", "--board", input_pcb,
                "--manifest", logs / "source.json"], logs / "snapshot_original.log")
        invoke([a.pcb_python, worker, "snapshot", "--board", candidate_pcb,
                "--manifest", logs / "candidate.json"], logs / "snapshot_candidate.log")
        orig = json.loads((logs / "source.json").read_text(encoding="utf-8"))["after"]
        cand = json.loads((logs / "candidate.json").read_text(encoding="utf-8"))["after"]
        if orig["footprints"] != cand["footprints"] or orig["zones"] != cand["zones"]:
            raise RuntimeError("Footprint/pad/net/placement or zone identity changed unexpectedly!")
        other_nets = set(orig["tracks_by_net"]) | set(cand["tracks_by_net"])
        protected_changed = sorted(n for n in other_nets if n not in a.net and
                                   orig["tracks_by_net"].get(n) != cand["tracks_by_net"].get(n))
        comparison = {"protected_nets_changed": protected_changed,
                      "selected_nets": a.net, "original_hash": source_hash,
                      "candidate_hash": sha256(candidate_pcb)}
        (logs / "routing_diff.json").write_text(json.dumps(comparison, indent=2), encoding="utf-8")
        if protected_changed:
            raise RuntimeError(f"Freerouting changed protected nets: {protected_changed}. Candidate for manual review ONLY.")
        audit["baseline_drc"] = check_drc(a.kicad_cli, input_pcb, logs / "baseline_drc.json", logs / "baseline_drc.log")
        audit["candidate_drc"] = check_drc(a.kicad_cli, candidate_pcb, logs / "candidate_drc.json", logs / "candidate_drc.log")
        audit["status"] = "CANDIDATE_NEEDS_REVIEW"
        print("Candidate ready (NOT RELEASED):", candidate_pcb)
    except Exception as e:
        audit["status"] = "FAILED_REVIEW_REQUIRED"
        audit["error"] = str(e)
        print("Routing experiment aborted:", e, file=sys.stderr)
        raise
    finally:
        audit["source_unchanged"] = sha256(a.board) == source_hash
        (run_dir / "run.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
        if not audit["source_unchanged"]:
            print("CRITICAL: source board changed during run; do not apply candidate!", file=sys.stderr)


if __name__ == "__main__":
    main()
