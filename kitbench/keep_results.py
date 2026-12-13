r"""Keep the results of a finished run in the repository: the numbers, and the best placement of every case.

  python -I -B -X utf8 kitbench\keep_results.py <run dir> <kitbench\results\name> [--kit "..."] [--repository "..."]

Copies results.jsonl and state.json, writes a status.json without the paths of this machine, copies the placed
board of the best seed of every case that has a sound one (with the rules of the board) into best\, and writes
REPORT.md and summary.json with bench_report.py. The run folder is only read.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir")
    parser.add_argument("results_dir")
    parser.add_argument("--kit", help="which kit was measured, when state.json does not say or says it too briefly")
    parser.add_argument("--repository", help="which commit of this repository, when state.json does not say")
    args = parser.parse_args()
    run, target = Path(args.run_dir).resolve(), Path(args.results_dir).resolve()
    if not (run / "results.jsonl").is_file():
        sys.exit(f"No results.jsonl in {run}")
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(run / "results.jsonl", target / "results.jsonl")
    state = json.loads((run / "state.json").read_text(encoding="utf-8"))
    if args.kit:
        state["kit"] = args.kit
    if args.repository:
        state["repository"] = args.repository
    status = json.loads((run / "status.json").read_text(encoding="utf-8"))
    status = {key: status[key] for key in ("now", "started", "deadline", "phase", "counts", "seedsPerCase") if key in status}
    for name, value in (("state.json", state), ("status.json", status)):
        with open(target / name, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(json.dumps(value, ensure_ascii=False, indent=1) + "\n")
    done = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(BENCH / "bench_report.py"), str(target), "--final"])
    if done.returncode:
        sys.exit("bench_report.py failed")

    best = target / "best"
    if best.exists():
        shutil.rmtree(best)
    best.mkdir()
    kept, missing = 0, []
    for row in json.loads((target / "summary.json").read_text(encoding="utf-8"))["rows"]:
        pick = row["best"]
        if not pick or not pick["ok"]:
            continue
        source = run / "cases" / row["case"] / "judge" / f"seed{pick['seed']}"
        if not (source / "placed.kicad_pcb").is_file():
            missing.append(f"{row['case']} seed {pick['seed']}")
            continue
        for suffix in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            if (source / ("placed" + suffix)).is_file():
                shutil.copy2(source / ("placed" + suffix), best / f"{row['case']}_seed{pick['seed']}{suffix}")
        kept += 1
    print(f"kept in {target}: results.jsonl, REPORT.md, summary.json, {kept} best placements"
          + (f"; board missing for {', '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
