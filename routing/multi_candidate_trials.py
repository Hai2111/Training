#!/usr/bin/env python3
"""Multi-candidate R3 placement -> scoped Freerouting -> native KiCad DRC.

All changes are made to independent project copies. Deliberately preserve the
entire USB D+/D- pair: it is NOT ripped up, even if autorouter could produce a
shorter UART path. A candidate with protected-net mutations is rejected, but
its artifacts are retained for diagnosis.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from audit_pcb import analyze
from evaluate_candidate import evaluate

SOURCE = Path("stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb")
TARGETS = (
    ("G_clear_MCU_J2", 23.50, 22.60),
    ("H_outer_right", 24.20, 22.60),
    ("I_below_MCU", 23.50, 23.00),
)
NETS = ("/UART_RX", "/NRST", "/+5V")
PROTECTED_PAIR = ("/USB_DP", "/USB_DM")


def run(*argv, log):
    args = [str(x) for x in argv]
    r = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, errors="replace")
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("$ " + " ".join(args) + "\n" + r.stdout, encoding="utf-8")
    return r.returncode


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--jar", type=Path, required=True)
    p.add_argument("--python", default="/usr/bin/python3")
    p.add_argument("--cli", default="kicad-cli")
    p.add_argument("--source", type=Path, default=SOURCE)
    p.add_argument("--baseline-drc", type=Path, default=Path("reports/original_drc.json"))
    p.add_argument("--outdir", type=Path, default=Path("routing_runs/round_B"))
    args = p.parse_args()
    import pcbnew

    source = args.source.resolve()
    base_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    base = analyze(source)
    results = []
    for name, x, y in TARGETS:
        entry = {"name": name, "R3_target_xy_mm": [x, y],
                 "source_sha256": base_sha, "selected_nets": list(NETS),
                 "protected_nets": list(PROTECTED_PAIR), "status": "NOT_RUN"}
        folder = args.outdir / name / "source"
        folder.mkdir(parents=True, exist_ok=True)
        for n in (source.name, source.with_suffix(".kicad_pro").name,
                  source.with_suffix(".kicad_sch").name,
                  "stm8_local.kicad_sym", "sym-lib-table"):
            item = source.parent / n
            if item.is_file():
                shutil.copy2(item, folder / n)
        dst = folder / source.name
        try:
            board = pcbnew.LoadBoard(str(dst.resolve()))
            fps = [f for f in board.GetFootprints() if f.GetReference() == "R3"]
            if len(fps) != 1:
                raise RuntimeError("R3 footprint missing or duplicated")
            fp = fps[0]
            entry["from_xy_mm"] = [pcbnew.ToMM(fp.GetPosition().x),
                                   pcbnew.ToMM(fp.GetPosition().y)]
            fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
            pcbnew.SaveBoard(str(dst.resolve()), board)
            del fps, fp, board

            args_route = [args.python, "routing/route_controller.py",
                          "--board", dst, "--net", NETS[0], "--net", NETS[1],
                          "--net", NETS[2], "--outdir", args.outdir / name / "trials",
                          "--execute", "--pcb-python", args.python,
                          "--jar", args.jar, "--kicad-cli", args.cli, "--passes", "6"]
            rc = run(*args_route, log=args.outdir / name / "route.log")
            entry["router_exit"] = rc
            folders = list((args.outdir / name / "trials").glob("*/"))
            if len(folders) != 1:
                raise RuntimeError("Expected one router run, found " + str(len(folders)))
            trial = folders[0]
            entry["run_dir"] = str(trial)
            run_file = trial / "run.json"
            if run_file.exists():
                audit = json.loads(run_file.read_text(encoding="utf-8"))
                entry["route_controller_status"] = audit.get("status")
                entry["route_controller_error"] = audit.get("error")
                entry["immutable_source_confirmed"] = audit.get("source_unchanged")
            candidate = trial / "candidate" / source.name
            if not candidate.is_file():
                raise RuntimeError("Router did not emit a candidate PCB")
            entry["candidate_path"] = str(candidate)

            before = base["nets"]
            after = analyze(candidate)["nets"]
            entry["net_delta"] = {}
            for net in (*PROTECTED_PAIR, "/UART_TX", "/UART_RX", "/NRST", "/+5V"):
                v1, v2 = before.get(net), after.get(net)
                if not v1 or not v2:
                    entry["net_delta"][net] = "MISSING_NET"
                    continue
                entry["net_delta"][net] = {
                    "before_length_mm": v1["length_mm"], "after_length_mm": v2["length_mm"],
                    "delta_mm": round(v2["length_mm"] - v1["length_mm"],3),
                    "vias_before": v1["vias"],"vias_after":v2["vias"],
                    "min_width_after_mm":v2["min_width_mm"]}
            entry["usb_pair_sum_length_imbalance_mm"] = round(
                abs(after["/USB_DP"]["length_mm"] - after["/USB_DM"]["length_mm"]), 3)
            drc = args.outdir / name / "native_candidate_drc.json"
            entry["native_drc_cli_exit"] = run(args.cli,"pcb","drc",candidate,
               "--format","json","--refill-zones","--schematic-parity",
               "--severity-all","--all-track-errors","--output",drc,
               log=args.outdir/name/"drc.log")
            entry["native_drc_json"] = str(drc) if drc.is_file() else None
            if drc.is_file() and args.baseline_drc.is_file():
                score = evaluate(source,candidate,
                                 Path("routing/net_priority_policy.json"),
                                 args.baseline_drc,drc)
                entry["policy_status"]=score["evaluation"]
                entry["release_status"]=score["release_status"]
                entry["P1_regressions"]=score["tier_P1_regression_groups"]
                entry["other_regressions"]=score["other_regression_groups"]
                entry["drc_errors"]=score["drc_candidate"]["total_errors"]
                entry["drc_error_types"]=score["drc_candidate"]["types"]
                entry["native_drc_regressions"]=score["hard_regressions"]
                (args.outdir/name/"policy_report.json").write_text(
                    json.dumps(score,indent=2),encoding="utf-8")
            entry["status"] = ("CANDIDATE_REJECTED" if rc or entry.get("policy_status") !=
                               "PROVISIONAL_REVIEW_REQUIRED" else "PROVISIONAL_NOT_FAB_READY")
        except Exception as exc:
            entry["status"] = "FAILED_WITH_EVIDENCE"
            entry["error"] = str(exc)
        results.append(entry)
        print(json.dumps(entry,ensure_ascii=False),flush=True)

    report={"kind":"multi_candidate_placement_and_routing",
            "baseline_sha256":base_sha,"original_unchanged":
             hashlib.sha256(source.read_bytes()).hexdigest()==base_sha,
            "candidates":results,"note":"No global optimality claimed; do not replace source."}
    args.outdir.mkdir(parents=True, exist_ok=True)
    (args.outdir/"results.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("SUMMARY: "+json.dumps({"original_unchanged":report["original_unchanged"],
      "candidates":[{"name":x["name"],"status":x["status"],
                     "drc_errors":x.get("drc_errors"),"P1":x.get("P1_regressions"),
                     "USB_DM":x.get("net_delta",{}).get("/USB_DM"),
                     "UART_RX":x.get("net_delta",{}).get("/UART_RX")}
                    for x in results]}))
    return 0 if report["original_unchanged"] else 2


if __name__=="__main__":
    raise SystemExit(main())
