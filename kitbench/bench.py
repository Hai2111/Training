r"""The placement kit against the reference designs: the kit places every topology with seed after seed,
a plain router judges every placement, and the hand placement of the reference design is judged the same way.

  python -I -B -X utf8 kitbench\bench.py run   [--hours 10] [--workers 4]    the run
  python -I -B -X utf8 kitbench\bench.py watch [--hours 10] [--workers 4]    the run, started again if it dies
  options: --kit DIR (a checkout of pcb-agent-kit with pipeline\trial_route.py; default: the environment variable
           PCB_AGENT_KIT, else ..\pcb-agent-kit beside this repository)
           --kicad-bin DIR (default C:\Program Files\KiCad\10.0\bin)
           --run-dir DIR (default kitbench\run)  --cases T01,T22  --max-seeds N  --copy-report FILE
           --priority normal|below

Until the hours are over, or a file named STOP appears in the run folder, or --max-seeds is reached:
  1. once per topology: the hand placement of the reference design is routed by the judge (the kit's
     pipeline\trial_route.py), and the kit reads the board (its dataset and logic steps);
  2. then round after round: one more seed of the kit's placement for every topology, routed by the same judge
     and scored by refkit.
Every result is one line in results.jsonl; REPORT.md is rewritten every few minutes by bench_report.py.
A run that is started again goes on from its results.jsonl.
Only the run folder is written, the generated boards under kitbench\inputs, and the copy of the report asked for
with --copy-report.
"""
import argparse
import concurrent.futures
import ctypes
import datetime
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

BENCH = Path(__file__).resolve().parent
REPO = BENCH.parent                     # the Training repository: refkit, dataset, refdesigns
INPUTS = BENCH / "inputs"               # written by prepare_inputs.py
QUIET = subprocess.CREATE_NO_WINDOW     # no console window for anything the run starts
STEPS = 60000                           # the kit's own default for one placement
FIRST = 6                               # the seeds the kit tries by default: their boards are always kept
KEEP = 5                                # besides those, the boards of the best seeds of a topology are kept
REPORT_EVERY = 600                      # seconds between two rewrites of REPORT.md
LOW_DISK = 3 * 1024 ** 3                # bytes: the run stops rather than fill the disk
GIVE_UP = 4                             # failures of the tools in a row after which a topology is left alone
HOPELESS = 12                           # a case with this many seeds judged and none standing ...
SLOW = 5                                # ... gets a seed only every fifth turn from then on
NOISE = "duplicate image handler"
LINGER = 20                             # seconds a process gets to end once its result is written


def default_kit():
    return os.environ.get("PCB_AGENT_KIT") or str(REPO.parent / "pcb-agent-kit")


def commit_of(folder):
    """Short commit of a git checkout, with a mark when it has changes; None when it is not one."""
    try:
        done = subprocess.run(["git", "-C", str(folder), "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              creationflags=QUIET)
        if done.returncode:
            return None
        dirty = subprocess.run(["git", "-C", str(folder), "status", "--porcelain", "--untracked-files=no"],
                               capture_output=True, text=True, creationflags=QUIET).stdout.strip()
        return done.stdout.strip() + (" with changes" if dirty else "")
    except OSError:
        return None


def now_text():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def write_json(path, value):
    """Written beside and moved into place: a reader never sees half a file."""
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(temporary, path)


def awake(below_normal=False):
    """The PC does not go to sleep while this process lives. With below_normal, this process and everything it
    starts step back for other programs; that starves the run when other programs keep every core busy."""
    kernel = ctypes.windll.kernel32
    if below_normal:
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x00004000)
    kernel.SetThreadExecutionState(0x80000000 | 0x00000001)


def kill_tree(pid):
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)


def run_process(command, timeout, env=None, written=None):
    """(exit code, output, seconds). The exit code is None when the process had to be stopped.

    written: a function that says whether the process has written its result. A KiCad program sometimes writes its
    result and then does not end; when the result has been there for LINGER seconds, the process is stopped and
    counts as ended (code 0)."""
    started = time.time()
    process = subprocess.Popen([str(c) for c in command], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                               encoding="utf-8", errors="replace", creationflags=QUIET, env=env)
    output, code, there_since, note = "", None, None, ""
    while True:
        try:
            output, _ = process.communicate(timeout=2)
            code = process.returncode
            break
        except subprocess.TimeoutExpired:
            pass
        if written is not None:
            there_since = (there_since or time.time()) if written() else None
        lingering = there_since is not None and time.time() - there_since > LINGER
        if lingering or time.time() - started > timeout:
            kill_tree(process.pid)
            try:
                output, _ = process.communicate(timeout=20)
            except Exception:
                output = ""
            code = 0 if lingering else None
            note = "\nits result was written but it did not end: stopped" if lingering else f"\nstopped after {timeout} s"
            break
    text = "\n".join(line for line in ((output or "") + note).splitlines() if NOISE not in line)
    return code, text, round(time.time() - started, 1)


class Failed(Exception):
    def __init__(self, stage, text):
        super().__init__(stage)
        self.stage, self.text = stage, text


def short_judge(report):
    return {"toRoute": report["toRoute"], "laid": report["connectionsLaid"], "open": len(report["open"]),
            "openNets": sorted({entry.split(":", 1)[0] for entry in report["open"]})[:10],
            "vias": report["vias"], "backMm": report["trackOnBackMm"], "trackMm": report["trackMm"], "treeMm": report["treeMm"],
            "ties": report.get("groundViasPlaced"), "tiesAdded": report.get("groundViasAdded"),
            "padsNoVia": len(report.get("groundPadsWithoutVia", [])), "cutOff": len(report.get("groundPadsCutOff", [])),
            "errors": report.get("kicadErrors"), "unconnected": report.get("kicadUnconnected"),
            "kinds": report.get("kicadByKind", {}), "order": report.get("order"), "retries": report.get("checkRetries"),
            "narrowed": len(report.get("narrowed", [])),
            "tries": [[t["order"], len(t["laidFirst"]), t["open"], t["vias"], t["backMm"]] for t in report.get("tries", [])],
            "timedOut": any(t.get("timedOut") for t in report.get("tries", [])), "seconds": report.get("totalSeconds")}


def short_kit(result):
    how = list(result.get("arranged", {}).values())
    return {"score": result["score"], "crossings": result.get("ratsnest_crossings"), "footprints": result["footprints"],
            "placed": result["placed"], "unplaced": len(result["unplaced"]), "tight": len(result["placed_with_tight_margins"]),
            "split": len(result["split_blocks"]), "overlaps": len(result["courtyard_overlaps"]), "offBoard": len(result["off_board"]),
            "ratsnestMm": result["weighted_ratsnest_mm"], "overWanted": result["relations_over_wanted"],
            "relations": result["relations_total"], "inLine": result.get("in_line"), "ragged": result.get("ragged"),
            "rows": how.count("rows"), "search": how.count("search")}


def short_score(score):
    lost = {}
    for finding in score.get("findings") or []:
        if str(finding.get("check", "")).startswith("P_"):
            lost[finding["check"]] = round(lost.get(finding["check"], 0.0) + finding.get("lost", 0.0), 1)
    return {"status": score.get("status"), "total": score["score"]["total"], "placement": score["score"]["placement"],
            "routing": score["score"]["routing"], "hard": score.get("hard_count"),
            "gates": sorted({str(gate.get("check")) for gate in score.get("gates") or []})[:8], "placementLost": lost,
            "crossings": score.get("metrics", {}).get("ratsnest_crossings"), "hpwl": score.get("metrics", {}).get("hpwl_mm")}


def fresh_folder(folder):
    """An empty folder; a file still held by a process that has just ended gets a few seconds."""
    for attempt in range(6):
        try:
            if folder.exists():
                shutil.rmtree(folder)
            folder.mkdir(parents=True)
            return
        except OSError:
            if attempt == 5:
                raise
            time.sleep(2)


class Bench:
    def __init__(self, args):
        self.args = args
        self.kit = Path(args.kit).resolve()
        self.kicad_bin = Path(args.kicad_bin)
        self.kicad_python = self.kicad_bin / "python.exe"
        for needed, what in ((self.kicad_python, "KiCad's Python (--kicad-bin)"),
                             (self.kit / "pipeline" / "place_grid.py", "the placement kit (--kit)"),
                             (self.kit / "pipeline" / "trial_route.py",
                              "pipeline\\trial_route.py in the kit: the kit is older than the judge, update it")):
            if not needed.is_file():
                sys.exit(f"Not found: {needed}\n  {what}")
        self.run_dir = Path(args.run_dir).resolve()
        self.run_dir.mkdir(parents=True, exist_ok=True)
        self.prepare()
        self.results = self.run_dir / "results.jsonl"
        self.stop_file = self.run_dir / "STOP"
        self.config = self.run_dir / "kit_config.json"
        if not self.config.is_file():      # no LayoutRule folder: its audit of an unrouted board is not used here
            write_json(self.config, {"work_root": str(self.run_dir), "kicad_bin": str(self.kicad_bin),
                                     "layout_rule_dir": str(self.run_dir / "no_layout_rule"), "blocked_dirs": []})
        self.env = dict(os.environ, PCB_AGENT_KIT_CONFIG=str(self.config))
        self.state = self.load_state()
        self.cases = self.load_cases()
        self.done = {}                     # ("reference", topology) | ("setup", case) | ("seed", case, n) -> ok
        self.ranks = {}                    # case -> [(key of the judge, seed)] of the seeds that were judged
        self.kept = {}                     # case -> seeds whose boards are on disk
        self.failures = {}                 # case -> failures of the tools in a row
        self.next_seed = {}                # case -> the next seed number to hand out
        self.asked = set()                 # cases whose setup has been handed out
        self.busy = set()                  # cases with a piece of work running
        self.cursor = 0                    # whose turn it is
        self.turns = {}                    # case -> turns passed since it was found hopeless
        self.unrelaxable = set()           # cases with nothing to relax
        self.counts = {"reference": 0, "setup": 0, "seed": 0, "failed": 0}
        self.last = ""
        self.read_results()

    # ------------------------------------------------------------ state
    def prepare(self):
        """The boards under kitbench\\inputs are written from the reference designs when one of them is missing."""
        listing = INPUTS / "inputs.json"
        if listing.is_file() and all((INPUTS / item["id"] / "bare.kicad_pcb").is_file()
                                     for item in json.loads(listing.read_text(encoding="utf-8"))):
            return
        code, text, _ = run_process([self.kicad_python, "-I", "-B", "-X", "utf8", BENCH / "prepare_inputs.py",
                                     "--kit", self.kit], 900)
        if code != 0:
            sys.exit("prepare_inputs.py failed:\n" + text[-3000:])

    def load_state(self):
        path = self.run_dir / "state.json"
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
        started = time.time()
        state = {"started": started, "deadline": started + self.args.hours * 3600, "hours": self.args.hours,
                 "startedText": now_text(), "workers": self.args.workers,
                 "deadlineText": (datetime.datetime.now() + datetime.timedelta(hours=self.args.hours)).strftime("%Y-%m-%d %H:%M:%S"),
                 "kit": f"pcb-agent-kit {commit_of(self.kit) or 'not a git checkout'}",
                 "repository": f"Training {commit_of(REPO) or 'not a git checkout'}"}
        write_json(path, state)
        return state

    def load_cases(self):
        listing = json.loads((INPUTS / "inputs.json").read_text(encoding="utf-8"))
        cases = [{"id": item["id"], "topology": item["id"], "logic": INPUTS / item["id"] / "logic.json"} for item in listing]
        by_hand = INPUTS / "T50h_logic.json"
        if by_hand.is_file():              # the same board with the design logic written by hand in an earlier session
            cases.append({"id": "T50h", "topology": "T50", "logic": by_hand})
        if self.args.cases:
            wanted = set(self.args.cases.split(","))
            cases = [case for case in cases if case["id"] in wanted]
        known = {case["id"] for case in cases}
        for logic in sorted((self.run_dir / "variants").glob("*_logic.json")):     # added by an earlier start of this run
            name = logic.name[:-len("_logic.json")]
            if name[:3] in known and name not in known:
                cases.append({"id": name, "topology": name[:3], "logic": logic})
        return cases

    def read_results(self):
        if not self.results.is_file():
            return
        for line in self.results.read_text(encoding="utf-8").splitlines():
            try:
                entry = json.loads(line)
            except ValueError:             # a line cut short by a crash
                continue
            self.note(entry)

    def note(self, entry):
        kind, case = entry["kind"], entry["case"]
        key = (kind, case, entry["seed"]) if kind == "seed" else (kind, case)
        self.done[key] = entry["ok"]
        self.counts[kind] += 1
        if not entry["ok"]:
            self.counts["failed"] += 1
        if kind == "seed" and entry["ok"]:
            self.ranks.setdefault(case, []).append((self.judge_key(entry), entry["seed"]))
            self.kept.setdefault(case, set()).add(entry["seed"])

    @staticmethod
    def judge_key(entry):
        kit, judge = entry["kit"], entry["judge"]
        broken = bool(kit["unplaced"] or kit["overlaps"] or kit["offBoard"] or judge["open"] or judge["errors"]
                      or judge["unconnected"])
        return (broken, judge["open"], judge["vias"], judge["backMm"], judge["trackMm"])

    def log(self, text):
        line = f"{now_text()} {text}"
        with open(self.run_dir / "progress.log", "a", encoding="utf-8") as stream:
            stream.write(line + "\n")
        self.last = line

    def record(self, entry):
        entry = {"at": now_text(), **entry}
        with open(self.results, "a", encoding="utf-8") as stream:
            stream.write(json.dumps(entry, ensure_ascii=False) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        self.note(entry)

    def failure(self, name, error):
        folder = self.run_dir / "failures"
        folder.mkdir(exist_ok=True)
        (folder / f"{name}_{error.stage}.log").write_text(error.text[-20000:], encoding="utf-8")
        tail = [line for line in error.text.splitlines() if line.strip()][-3:]
        return {"ok": False, "stage": error.stage, "error": " | ".join(tail)[-600:]}

    # ------------------------------------------------------------ the three kinds of work
    def guarded(self, entry, name, work):
        """A piece of work never takes the run down: whatever goes wrong becomes a line in the results."""
        try:
            return {**entry, "ok": True, **work()}
        except Failed as error:
            return {**entry, **self.failure(name, error)}
        except Exception:
            return {**entry, **self.failure(name, Failed("bench", traceback.format_exc()))}

    def judge(self, placed, folder, topology, name):
        """Route a placed board and score the result. Returns (judge, refkit, seconds of each)."""
        code, text, judge_seconds = run_process(
            [self.kicad_python, "-I", "-X", "utf8", self.kit / "pipeline" / "trial_route.py", placed, folder / "routed.kicad_pcb",
             "--report", folder / "report.json", "--seconds", "300"], 1200, written=(folder / "report.json").is_file)
        if code != 0 or not (folder / "report.json").is_file():
            raise Failed("judge", text)
        report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
        if report.get("kicadErrors") is None:
            raise Failed("judge", text + "\nKiCad's check gave no result: " + str(report.get("kicadNote")))
        # score.py ends with code 1 when the board has a hard fault, and still writes its file
        _, text, score_seconds = run_process(
            [sys.executable, "-I", "-B", "-X", "utf8", REPO / "refkit" / "score.py", "--topo", topology,
             "--pcb", folder / "routed.kicad_pcb", "--out", folder / "score.json"], 900)
        try:
            refkit = short_score(json.loads((folder / "score.json").read_text(encoding="utf-8")))
        except Exception:                  # the judge's result stands without it
            refkit = None
            (self.run_dir / "failures").mkdir(exist_ok=True)
            (self.run_dir / "failures" / f"{name}_refkit.log").write_text(text[-20000:], encoding="utf-8")
        return short_judge(report), refkit, {"judge": judge_seconds, "score": score_seconds}

    def reference(self, topology):
        """The hand placement of the reference design, routed by the judge."""
        folder = self.run_dir / "reference" / topology

        def work():
            fresh_folder(folder)
            for suffix in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
                shutil.copy2(INPUTS / topology / ("bare" + suffix), folder / ("placed" + suffix))
            judge, refkit, seconds = self.judge(folder / "placed.kicad_pcb", folder, topology, f"{topology}_reference")
            return {"judge": judge, "refkit": refkit, "seconds": seconds}

        return self.guarded({"kind": "reference", "case": topology}, f"{topology}_reference", work)

    def setup(self, case):
        """The first steps of the kit's pipeline (run_pipeline.py 1-3), called one by one: the board and its rules
        into the work folder, the dataset, the logic. The placement itself is seed 0 of the seed phase. The later
        steps of the pipeline (picture, audit, report) are left out: the run does not use them."""
        folder = self.run_dir / "cases" / case["id"]
        kit = folder / "kit"

        def work():
            text = ""
            for _ in range(2):             # once more when the first time fails
                fresh_folder(folder / "in")
                fresh_folder(kit)
                for suffix in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
                    shutil.copy2(INPUTS / case["topology"] / ("bare" + suffix), folder / "in" / ("bare" + suffix))
                shutil.copy2(case["logic"], folder / "in" / "logic.json")
                shutil.copy2(folder / "in" / "bare.kicad_pcb", kit / "original.kicad_pcb")
                shutil.copy2(folder / "in" / "bare.kicad_pcb", kit / "arranged.kicad_pcb")
                for suffix in (".kicad_pro", ".kicad_dru"):      # under another name, as the pipeline does
                    shutil.copy2(folder / "in" / ("bare" + suffix), kit / ("board_rules" + suffix))
                _, first, seconds_a = run_process(
                    [self.kicad_python, "-I", "-B", "-X", "utf8", self.kit / "pipeline" / "extract_dataset.py", kit], 420, self.env,
                    written=(kit / "dataset.json").is_file)
                _, second, seconds_b = run_process(
                    [sys.executable, "-I", "-B", "-X", "utf8", self.kit / "pipeline" / "connectivity.py", kit,
                     "--override", folder / "in" / "logic.json"], 300, self.env)
                text = first + "\n" + second
                if (kit / "dataset.json").is_file() and (kit / "logic.json").is_file():
                    (kit / "setup.log").write_text(text, encoding="utf-8")
                    return {"seconds": {"setup": round(seconds_a + seconds_b, 1)}}
                time.sleep(5)
            raise Failed("setup", text)

        return self.guarded({"kind": "setup", "case": case["id"]}, f"{case['id']}_setup", work)

    def seed(self, case, number):
        """One more placement of the kit, routed by the judge."""
        folder = self.run_dir / "cases" / case["id"]
        kit, placed_in = folder / "kit", folder / "kit" / "seeds" / f"seed{number}"

        def work():
            place_seconds = 0.0
            if not (placed_in / "result.txt").is_file() or not (placed_in / "arranged.kicad_pcb").is_file():
                if placed_in.exists():
                    shutil.rmtree(placed_in)
                _, text, place_seconds = run_process(
                    [self.kicad_python, "-I", "-B", "-X", "utf8", self.kit / "pipeline" / "place_grid.py", kit, placed_in,
                     "--seed", number, "--steps", STEPS], 900, self.env, written=(placed_in / "result.txt").is_file)
                if not (placed_in / "result.txt").is_file() or not (placed_in / "arranged.kicad_pcb").is_file():
                    raise Failed("place", text)
            result = json.loads((placed_in / "result.txt").read_text(encoding="utf-8"))
            judged = folder / "judge" / f"seed{number}"
            fresh_folder(judged)
            shutil.copy2(placed_in / "arranged.kicad_pcb", judged / "placed.kicad_pcb")
            for suffix in (".kicad_pro", ".kicad_dru"):
                if (kit / ("board_rules" + suffix)).is_file():
                    shutil.copy2(kit / ("board_rules" + suffix), judged / ("placed" + suffix))
            judge, refkit, seconds = self.judge(judged / "placed.kicad_pcb", judged, case["topology"], f"{case['id']}_seed{number}")
            return {"kit": short_kit(result), "judge": judge, "refkit": refkit, "seconds": {"place": place_seconds, **seconds}}

        return self.guarded({"kind": "seed", "case": case["id"], "seed": number}, f"{case['id']}_seed{number}", work)

    # ------------------------------------------------------------ housekeeping
    def clean(self, case):
        """Boards are kept for the kit's first seeds and for the best seeds of the judge; of the others the numbers stay."""
        ranks = self.ranks.get(case, [])
        keep = {seed for _, seed in ranks if seed < FIRST} | {seed for _, seed in sorted(ranks)[:KEEP]}
        kept = self.kept.setdefault(case, set())
        for seed in sorted(kept - keep):
            for folder in (self.run_dir / "cases" / case / "judge" / f"seed{seed}",
                           self.run_dir / "cases" / case / "kit" / "seeds" / f"seed{seed}"):
                for path in folder.glob("*"):
                    if path.is_file() and path.name not in ("report.json", "result.txt"):
                        try:
                            path.unlink()
                        except OSError:
                            pass
            kept.discard(seed)

    def heartbeat(self, phase, running):
        left = self.state["deadline"] - time.time()
        seeds = {}
        for key in self.done:
            if key[0] == "seed":
                seeds[key[1]] = seeds.get(key[1], 0) + 1
        write_json(self.run_dir / "status.json", {
            "now": now_text(), "pid": os.getpid(), "started": self.state["startedText"], "deadline": self.state["deadlineText"],
            "hoursLeft": round(max(0.0, left) / 3600, 2), "phase": phase, "running": running, "counts": self.counts,
            "seedsPerCase": [min(seeds.values()) if seeds else 0, max(seeds.values()) if seeds else 0],
            "last": self.last, "stopFile": str(self.stop_file)})

    def report(self, final=False):
        command = [sys.executable, "-I", "-B", "-X", "utf8", BENCH / "bench_report.py", self.run_dir]
        if self.args.copy_report:
            command += ["--copy-to", self.args.copy_report]
        if final:
            command += ["--final"]
        try:
            code, text, _ = run_process(command, 300)
            if code != 0:
                self.log(f"report: failed\n{text[-1500:]}")
        except Exception:
            self.log("report: failed\n" + traceback.format_exc()[-1500:])

    def why_stop(self):
        if self.stop_file.exists():
            return "the STOP file is there"
        if time.time() >= self.state["deadline"]:
            return "the hours are over"
        if shutil.disk_usage(self.run_dir).free < LOW_DISK:
            return "the disk is nearly full"
        return None

    # ------------------------------------------------------------ the run
    def first_work(self):
        work = []
        for topology in dict.fromkeys(case["topology"] for case in self.cases):
            if ("reference", topology) not in self.done:
                work.append(("reference", topology))
        for case in self.cases:
            if ("setup", case["id"]) not in self.done:
                work.append(("setup", case))
        return work

    def next_work(self):
        """The next piece of work of the seed phase: every case in turn gets its setup, then one more seed.
        None when there is nothing to start right now."""
        count = len(self.cases)
        for step in range(count * SLOW):   # several rounds, so the turn of a slowed-down case comes
            case = self.cases[(self.cursor + step) % count]
            name = case["id"]
            if name in self.busy:
                continue
            work = None
            if ("setup", name) not in self.done:
                if name not in self.asked:
                    self.asked.add(name)
                    work = ("setup", case)
            elif self.done[("setup", name)] and self.failures.get(name, 0) < GIVE_UP:
                number = self.next_seed.get(name, 0)
                while ("seed", name, number) in self.done:
                    number += 1
                ranks = self.ranks.get(name, [])
                if len(ranks) >= HOPELESS and all(key[0] for key, _ in ranks):
                    self.turns[name] = self.turns.get(name, 0) + 1
                    if self.turns[name] % SLOW:
                        continue
                if self.args.max_seeds is None or number < self.args.max_seeds:
                    self.next_seed[name] = number + 1
                    work = ("seed", case, number)
            if work:
                self.cursor = (self.cursor + step + 1) % count
                return work
        return None

    def relax(self, name):
        """When the kit places none of its first seeds of a board with the hints of the dataset, the board is tried
        once more as a second case without the hints that are not mechanical: buttons and buzzers are no longer
        held to an edge. Connectors and antennas stay where the dataset and the reference put them."""
        if name != name[:3] or name in self.unrelaxable or any(case["id"] == name + "r" for case in self.cases):
            return
        ranks = self.ranks.get(name, [])
        if len(ranks) < FIRST or not all(key[0] for key, _ in ranks):
            return
        case = next(case for case in self.cases if case["id"] == name)
        logic = json.loads(Path(case["logic"]).read_text(encoding="utf-8"))
        freed = []
        for block in logic["blocks"]:
            if "edge" in block and not block["hub"].startswith("J"):
                del block["edge"]
                freed.append(block["hub"])
        if not freed:
            self.unrelaxable.add(name)
            return
        logic["design"] += f"; {', '.join(freed)} not held to an edge"
        logic["assumptions"].append("edge hint of the dataset dropped for parts that are not connectors")
        folder = self.run_dir / "variants"
        folder.mkdir(exist_ok=True)
        write_json(folder / f"{name}r_logic.json", logic)
        self.cases.append({"id": name + "r", "topology": name, "logic": folder / f"{name}r_logic.json"})
        self.log(f"{name}: none of its first {len(ranks)} seeds stands; added case {name}r with {', '.join(freed)} not held to an edge")

    def start(self, pool, work):
        if work[0] == "reference":
            return pool.submit(self.reference, work[1]), f"{work[1]} reference"
        self.busy.add(work[1]["id"])
        if work[0] == "setup":
            self.asked.add(work[1]["id"])
            return pool.submit(self.setup, work[1]), f"{work[1]['id']} setup"
        return pool.submit(self.seed, work[1], work[2]), f"{work[1]['id']} seed {work[2]}"

    def finish(self, entry):
        self.record(entry)
        case = entry["case"]
        if entry["kind"] != "reference":
            self.busy.discard(case)
        name = f"{case} {entry['kind']}" + (f" {entry['seed']}" if entry["kind"] == "seed" else "")
        if not entry["ok"]:
            self.failures[case] = self.failures.get(case, 0) + 1
            self.log(f"{name}: FAILED at {entry['stage']}: {entry['error'][:300]}")
            if entry["kind"] == "seed" and self.failures[case] == GIVE_UP:
                self.log(f"{case}: {GIVE_UP} failures in a row, left alone from here")
            return
        self.failures[case] = 0
        seconds = " ".join(f"{key} {value:.0f} s" for key, value in entry["seconds"].items())
        if entry["kind"] == "setup":
            self.log(f"{name}: done ({seconds})")
            return
        judge, refkit = entry["judge"], entry.get("refkit") or {}
        text = (f"judge open {judge['open']} vias {judge['vias']} back {judge['backMm']} mm track {judge['trackMm']} mm "
                f"errors {judge['errors']} unconnected {judge['unconnected']}, refkit placement {refkit.get('placement')}")
        if entry["kind"] == "seed":
            kit = entry["kit"]
            text = f"kit score {kit['score']} crossings {kit['crossings']} unplaced {kit['unplaced']}, " + text
            self.clean(case)
            self.relax(case)
        self.log(f"{name}: {text} ({seconds})")

    def run(self):
        awake(self.args.priority == "below")
        self.log(f"run starts, pid {os.getpid()}, {len(self.cases)} cases, {self.args.workers} workers, until {self.state['deadlineText']}; "
                 f"already there: {self.counts}")
        last_report = time.time()
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.args.workers) as pool:
            first = iter(self.first_work())
            for phase, ask in (("references and setup", lambda: next(first, None)), ("seeds", self.next_work)):
                running = {}
                while True:
                    reason = self.why_stop()
                    while reason is None and len(running) < self.args.workers:
                        work = ask()
                        if work is None:
                            break
                        future, name = self.start(pool, work)
                        running[future] = name
                    if not running:
                        break
                    finished, _ = concurrent.futures.wait(running, timeout=15, return_when=concurrent.futures.FIRST_COMPLETED)
                    for future in finished:
                        name = running.pop(future)
                        try:
                            self.finish(future.result())
                        except Exception:
                            self.busy.discard(name.split(" ")[0])
                            self.log(f"{name}: the run itself failed on it\n{traceback.format_exc()[-1500:]}")
                    self.heartbeat(phase, sorted(running.values()))
                    if time.time() - last_report > REPORT_EVERY:
                        self.report()
                        last_report = time.time()
                if self.why_stop():
                    break
        reason = self.why_stop() or "all the work asked for is done"
        self.log(f"run ends: {reason}; {self.counts}")
        self.heartbeat("ended: " + reason, [])
        self.report(final=True)


def watch(args):
    """Start the run and start it again if it dies or hangs before its time."""
    awake(args.priority == "below")
    run_dir = Path(args.run_dir).resolve()
    bench = Bench(args)                    # writes state.json on the first start
    restarts = 0
    passed = ["--run-dir", str(run_dir), "--hours", str(args.hours), "--workers", str(args.workers), "--priority", args.priority,
              "--kit", args.kit, "--kicad-bin", args.kicad_bin]
    if args.cases:
        passed += ["--cases", args.cases]
    if args.max_seeds is not None:
        passed += ["--max-seeds", str(args.max_seeds)]
    if args.copy_report:
        passed += ["--copy-report", args.copy_report]
    while True:
        child = subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()), "run"] + passed,
                                 creationflags=QUIET)
        write_json(run_dir / "watch.json", {"watchPid": os.getpid(), "runPid": child.pid, "restarts": restarts, "at": now_text()})
        code = None
        while True:
            try:
                code = child.wait(timeout=60)
                break
            except subprocess.TimeoutExpired:
                status = run_dir / "status.json"
                if status.is_file() and time.time() - status.stat().st_mtime > 1800:
                    kill_tree(child.pid)
                    bench.log("watch: no sign of life for 30 minutes, the run is stopped and started again")
                    code = -1
                    break
        if code == 0 or bench.why_stop() or restarts >= 25:
            break
        restarts += 1
        bench.log(f"watch: the run ended with code {code}, start number {restarts + 1} in 30 s")
        time.sleep(30)
    write_json(run_dir / "watch.json", {"watchPid": os.getpid(), "runPid": None, "restarts": restarts, "at": now_text(), "ended": True})


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", choices=("watch", "run"))
    parser.add_argument("--hours", type=float, default=10.0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--run-dir", default=str(BENCH / "run"))
    parser.add_argument("--kit", default=default_kit(), help="checkout of pcb-agent-kit")
    parser.add_argument("--kicad-bin", default=os.environ.get("KICAD_BIN") or r"C:\Program Files\KiCad\10.0\bin")
    parser.add_argument("--cases", help="only these, comma separated")
    parser.add_argument("--max-seeds", type=int, help="stop when every case has this many seeds")
    parser.add_argument("--copy-report", help="a second place for REPORT.md")
    parser.add_argument("--priority", choices=("normal", "below"), default="normal")
    args = parser.parse_args()
    if args.what == "watch":
        watch(args)
        return
    bench = Bench(args)
    try:
        bench.run()
    except Exception:
        (bench.run_dir / "crash.log").write_text(now_text() + "\n" + traceback.format_exc(), encoding="utf-8")
        bench.log("run: crashed, see crash.log")
        sys.exit(1)


if __name__ == "__main__":
    main()
