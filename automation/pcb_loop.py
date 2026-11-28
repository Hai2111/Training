"""Push-event PCB controller. Uses fresh Codex CLI sessions and immutable Git worktrees.

No daemon polling, no autorouter and no main-branch writes. SQLite and OS locks live
outside the checkout so a runner restart can resume the same immutable event.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess
import sys
import time


TERMINAL = {"published", "converged", "blocked", "duplicate", "budget_exhausted"}


def sha(path):
    data = Path(path).read_bytes()
    if Path(path).suffix == ".kicad_pcb":
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, path)


def run(command, cwd=None, timeout=180, log=None):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=timeout)
    if log:
        Path(log).write_text(result.stdout + result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"Command failed ({result.returncode}): {command[0:3]} "
                           f"{result.stderr[-1000:]}")
    return result.stdout.strip()


@contextlib.contextmanager
def machine_lock(path):
    """Kernel releases the lock when a crashed process exits; no stale PID guessing."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as stream:
        stream.seek(0)
        if stream.read(1) == b"":
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == "nt":
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)


class State:
    def __init__(self, directory):
        self.root = Path(directory).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.root / "state.sqlite3")
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS jobs (
              id TEXT PRIMARY KEY, commit_sha TEXT NOT NULL, board TEXT NOT NULL,
              board_hash TEXT NOT NULL, status TEXT NOT NULL, generation INTEGER NOT NULL,
              output_commit TEXT, detail TEXT, updated REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS events (
              id INTEGER PRIMARY KEY, job TEXT, kind TEXT, data TEXT, time REAL);
        """)

    def event(self, job, kind, data):
        self.db.execute("INSERT INTO events(job,kind,data,time) VALUES(?,?,?,?)",
                        (job, kind, json.dumps(data, ensure_ascii=False), time.time()))
        self.db.commit()
        print(json.dumps({"job": job, "event": kind, "data": data}), flush=True)

    def status(self, job, status, detail="", output_commit=None):
        self.db.execute("UPDATE jobs SET status=?,detail=?,output_commit=COALESCE(?,output_commit),updated=? WHERE id=?",
                        (status, detail, output_commit, time.time(), job))
        self.db.commit()
        self.event(job, status, {"detail": detail, "output_commit": output_commit})

    def enqueue(self, commit, board, digest, generation):
        job = hashlib.sha256((commit + "\0" + board).encode()).hexdigest()[:24]
        existing = self.db.execute("SELECT * FROM jobs WHERE id=?", (job,)).fetchone()
        if existing:
            return job, existing["status"]
        repeated = self.db.execute("SELECT id FROM jobs WHERE board_hash=? AND status IN ('published','converged','blocked')", (digest,)).fetchone()
        status = "duplicate" if repeated else "queued"
        self.db.execute("INSERT INTO jobs VALUES(?,?,?,?,?,?,NULL,?,?)",
                        (job, commit, board, digest, status, generation,
                         f"same PCB as {repeated['id']}" if repeated else "", time.time()))
        self.db.commit()
        self.event(job, status, {"commit": commit, "board": board, "board_sha256": digest})
        return job, status


def validate_sha(value):
    if not re.fullmatch(r"[0-9a-f]{40}", value):
        raise ValueError("Expected full Git SHA")
    return value


def changed_boards(repo, event):
    if event.get("deleted"):
        return []
    after = validate_sha(event["after"])
    before = validate_sha(event["before"])
    # Git's tree comparison is authoritative, including pushes with truncated commit lists.
    if before == "0" * 40:
        args = ["git", "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", after]
    else:
        args = ["git", "diff", "--name-only", "--diff-filter=AMR", before, after]
    names = run(args, repo).splitlines()
    return [p for p in names if p.endswith(".kicad_pcb") and ".." not in Path(p).parts]


def worktree(repo, directory, commit):
    directory = Path(directory)
    if directory.exists():
        actual = run(["git", "rev-parse", "HEAD"], directory)
        if actual != commit:
            raise RuntimeError("Recovery worktree differs from pinned source")
        return directory
    run(["git", "worktree", "add", "--detach", str(directory), commit], repo)
    return directory


def artifacts(cli, board, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    run([cli, "pcb", "drc", "--refill-zones", "--schematic-parity", "--severity-all",
         "--all-track-errors", "--format", "json", "-o", str(output / "drc.json"), str(board)], timeout=240, log=output / "drc-command.log")
    for side in ("top", "bottom"):
        run([cli, "pcb", "render", "--width", "1400", "--height", "1400", "--zoom", "0.8",
             "--side", side, "-o", str(output / f"{side}.png"), str(board)], timeout=240,
            log=output / f"{side}-render.log")
    for side, layers in (("front", "F.Cu,F.SilkS,Edge.Cuts"), ("back", "B.Cu,Edge.Cuts")):
        run([cli, "pcb", "export", "svg", "--fit-page-to-board", "--exclude-drawing-sheet",
             "--mode-single", "--layers", layers, "-o", str(output / f"{side}.svg"), str(board)], timeout=240)
    schematic = board.with_suffix(".kicad_sch")
    if schematic.exists():
        run([cli, "sch", "erc", "--format", "json", "-o", str(output / "erc.json"), str(schematic)], timeout=240)
    write_json(output / "provenance.json", {"board": str(board), "sha256": sha(board),
                                            "kicad": run([cli, "version"]), "time": time.time()})


def agent(codex, directory, prompt, output, images, timeout):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    prompt_path = output.with_suffix(".prompt.txt")
    prompt_path.write_text(prompt, encoding="utf-8")
    command = [codex, "exec", "--ephemeral", "--json", "--color", "never",
               "-C", str(directory), "--sandbox", "workspace-write", "-o", str(output), "-"]
    for image in images:
        command[2:2] = ["--image", str(image)]
    environment = dict(os.environ)
    for key in list(environment):
        if any(word in key.upper() for word in ("TOKEN", "SECRET", "PASSWORD")):
            environment.pop(key)
    with output.with_suffix(".jsonl").open("w", encoding="utf-8") as log:
        result = subprocess.run(command, input=prompt, text=True, encoding="utf-8",
                                stdout=log, stderr=subprocess.STDOUT, timeout=timeout, env=environment)
    if result.returncode or not output.exists():
        raise RuntimeError(f"Agent failed; inspect {output.with_suffix('.jsonl')}")
    text = output.read_text(encoding="utf-8").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    return json.loads(text)


def reference_gate(review, root):
    evidence = review.get("reference_evidence", [])
    if not evidence or review.get("reference_ready") is not True:
        return False, "Reference preflight incomplete"
    for item in evidence:
        for key in ("cad", "drc", "image"):
            path = Path(item.get(key, ""))
            if not path.is_absolute():
                path = Path(root) / path
            if not path.is_file():
                return False, f"Missing reference {key} evidence"
        if sha(Path(root) / item["cad"]) != item.get("cad_sha256"):
            return False, "Reference CAD hash mismatch"
        if not item.get("applicability") or not item.get("limitations"):
            return False, "Reference applicability/limitations missing"
    return True, "Reference evidence files and hashes verified"


def process_job(args, state, job):
    row = state.db.execute("SELECT * FROM jobs WHERE id=?", (job,)).fetchone()
    if row["status"] in TERMINAL:
        return
    if row["status"] == "candidate_committed":
        if args.push:
            run(["git", "push", "origin", f"{row['output_commit']}:refs/heads/pcb-loop/{job}"], args.repo)
            state.status(job, "published", "Recovered candidate publication", row["output_commit"])
        return
    if row["generation"] >= args.max_generations:
        state.status(job, "budget_exhausted", "Generation budget reached; electrical convergence unproven")
        return
    base = state.root / "jobs" / job
    base.mkdir(parents=True, exist_ok=True)
    source = worktree(args.repo, base / "source", row["commit_sha"])
    review_root = worktree(args.repo, base / "review", row["commit_sha"])
    layout_root = worktree(args.repo, base / "layout", row["commit_sha"])
    board = source / row["board"]
    if sha(board) != row["board_hash"]:
        raise RuntimeError("Immutable source board hash changed")
    evidence = base / "evidence"
    if not (evidence / "provenance.json").exists():
        artifacts(args.kicad_cli, board, evidence)
    images = [evidence / "top.png", evidence / "bottom.png"]
    context = (f"Read AGENTS.md and {args.rulebook}/ELECTRICAL_REASONING_PIPELINE.md. "
               f"Pinned PCB {row['board']} SHA256 {row['board_hash']}. Evidence {evidence}. "
               "Inspect native KiCad copper SVGs and rendered images, schematic, pin/net topology. "
               "Freerouting prohibited. Preserve original PCB. No git push/commit. No rulebook writes. "
               "Never infer electrical quality solely from DRC, trace length, via count or copper area. "
               "Research vendor/reference CAD, validate relevant geometry, native DRC and images before any edits. ")
    initial_contract = ('Return JSON only: {"findings":[],"hypotheses":[],"counterexamples":[], '
                        '"reference_ready":false,"reference_evidence":[{"cad":"path","cad_sha256":"hash",'
                        '"drc":"path","image":"path","applicability":"text","limitations":"text"}],'
                        '"next_task":"detailed scoped instructions","status":"needs_work|converged|blocked",'
                        '"reason":"electrical evidence"}. Do not modify the project board in this phase.')
    state.status(job, "analyzing", "Independent initial sessions started")
    # Separate worktrees and fresh sessions. Neither sees the other's initial conclusion.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = []
        for role, root in (("review", review_root), ("layout", layout_root)):
            output = base / f"{role}-initial.json"
            if output.exists():
                jobs.append(json.loads(output.read_text(encoding="utf-8")))
            else:
                jobs.append(pool.submit(agent, args.codex, root, context +
                                        f"Your role is independent {role} engineer. " + initial_contract,
                                        output, images, args.agent_timeout))
        initial = [v.result() if hasattr(v, "result") else v for v in jobs]
    review, design = initial
    write_json(base / "review-initial.json", review)
    write_json(base / "layout-initial.json", design)
    state.event(job, "independent_analyses_recorded", {"review": str(base / "review-initial.json"),
                                                      "layout": str(base / "layout-initial.json")})
    task = base / "AGENT_NEXT_TASK.md"
    task.write_text(f"# Layout task for {job}\n\nSource {row['commit_sha']}\nPCB {row['board_hash']}\n\n"
                    + review.get("next_task", "") + "\n\n## Independent layout analysis\n"
                    + json.dumps(design, indent=2, ensure_ascii=False), encoding="utf-8")
    state.event(job, "task_created", {"path": str(task), "sha256": sha(task)})
    ready, reason = reference_gate(review, review_root)
    if not ready:
        state.status(job, "blocked", reason)
        return
    if review.get("status") == "converged" and design.get("status") == "converged":
        state.status(job, "converged", review.get("reason", ""))
        return
    state.status(job, "executing", "Layout agent receiving review and initial independent analysis")
    result_file = base / "layout-result.json"
    if result_file.exists():
        result = json.loads(result_file.read_text(encoding="utf-8"))
    else:
        result = agent(args.codex, layout_root, context +
                       f"Read task {task}. Challenge reviewer conclusions using your recorded initial analysis. "
                       f"Reference evidence: {json.dumps(review['reference_evidence'])}, rooted at {review_root}. "
                       f"Write candidates only under reviews/autonomous/{job}/. Copy complete project first. "
                       "Explore multiple meaningful permutations; preserve prediction/action/electrical comparison ledger. "
                       "Return JSON only {\"status\":\"candidate|blocked\",\"candidate\":\"relative PCB path\","
                       "\"reason\":\"text\",\"experiments\":[],\"knowledge\":[]}. "
                       "A blocker must be reported honestly, never fabricate a changed candidate.",
                       result_file, images, args.agent_timeout)
        write_json(result_file, result)
    state.event(job, "layout_received_task", {"result": str(result_file)})
    if result.get("status") != "candidate":
        state.status(job, "blocked", result.get("reason", "Layout agent blocked"))
        return
    candidate = (layout_root / result["candidate"]).resolve()
    allowed = (layout_root / "reviews" / "autonomous" / job).resolve()
    if not candidate.is_relative_to(allowed) or candidate.suffix != ".kicad_pcb":
        raise RuntimeError("Candidate outside isolated output directory")
    if sha(candidate) == row["board_hash"]:
        state.status(job, "blocked", "No-op candidate; cannot claim a completed routing iteration")
        return
    if sha(layout_root / row["board"]) != row["board_hash"]:
        raise RuntimeError("Layout agent modified original board")
    output = candidate.parent / "validation"
    artifacts(args.kicad_cli, candidate, output)
    drc = json.loads((output / "drc.json").read_text(encoding="utf-8"))
    if any(v.get("severity") == "error" for v in drc.get("violations", [])) or drc.get("unconnected_items") or drc.get("schematic_parity"):
        state.status(job, "blocked", "Candidate native verification failed; source retained")
        return
    write_json(candidate.parent / "generation.json", {"generation": row["generation"] + 1,
               "parent_commit": row["commit_sha"], "parent_job": job})
    shutil.copy2(task, candidate.parent / "AGENT_NEXT_TASK.md")
    write_json(candidate.parent / "knowledge.json", {"source_hash": row["board_hash"],
               "candidate_hash": sha(candidate), "status": "hypotheses_pending_independent_review",
               "experiments": result.get("experiments", []), "knowledge": result.get("knowledge", [])})
    # Candidate-only staging. Unexpected tracked edits are never included.
    run(["git", "add", "--", str(allowed)], layout_root)
    staged = run(["git", "diff", "--cached", "--name-only"], layout_root).splitlines()
    prefix = allowed.relative_to(layout_root).as_posix() + "/"
    if not staged or any(not name.startswith(prefix) for name in staged):
        raise RuntimeError("Unexpected staged file")
    run(["git", "commit", "-m", f"PCB candidate from event {row['commit_sha'][:12]}"], layout_root)
    commit = run(["git", "rev-parse", "HEAD"], layout_root)
    state.status(job, "candidate_committed", "Validated candidate ready for independent next review", commit)
    if args.push:
        run(["git", "push", "origin", f"HEAD:refs/heads/pcb-loop/{job}"], layout_root, timeout=180)
        state.status(job, "published", "Candidate pushed; next PCB push event must independently review it", commit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["run", "recover", "status"])
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--state-dir", required=True, type=Path)
    parser.add_argument("--event", type=Path)
    parser.add_argument("--rulebook", type=Path, default=Path("D:/codex/LayoutRule"))
    parser.add_argument("--kicad-cli", default="D:/Setup/kicad/bin/kicad-cli.exe")
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--agent-timeout", type=int, default=1800)
    parser.add_argument("--max-generations", type=int, default=4)
    parser.add_argument("--push", action="store_true")
    args = parser.parse_args()
    args.repo = args.repo.resolve()
    args.rulebook = args.rulebook.resolve()
    if args.state_dir.resolve().is_relative_to(args.repo):
        parser.error("State directory must be outside the checkout")
    state = State(args.state_dir)
    if args.action == "status":
        print(json.dumps([dict(r) for r in state.db.execute("SELECT * FROM jobs")], indent=2))
        return
    with machine_lock(state.root / "controller.lock"):
        run(["git", "fetch", "origin"], args.repo)
        if args.action == "run":
            if not args.event:
                parser.error("run requires --event")
            event = json.loads(args.event.read_text(encoding="utf-8-sig"))
            if event.get("repository", {}).get("full_name") != "Hai2111/Training":
                raise ValueError("Event repository not allowed")
            boards = changed_boards(args.repo, event)
            for board in boards:
                payload = subprocess.check_output(["git", "show", f"{event['after']}:{board}"], cwd=args.repo)
                generation = 0
                try:
                    manifest = run(["git", "show", f"{event['after']}:{Path(board).parent.as_posix()}/generation.json"], args.repo)
                    generation = int(json.loads(manifest)["generation"])
                except RuntimeError:
                    pass
                state.enqueue(event["after"], board, hashlib.sha256(payload.replace(b"\r\n", b"\n")).hexdigest(), generation)
        pending = state.db.execute("SELECT id FROM jobs WHERE status NOT IN ('published','converged','blocked','duplicate','budget_exhausted') ORDER BY updated").fetchall()
        for row in pending:
            try:
                process_job(args, state, row["id"])
            except Exception as exc:
                state.status(row["id"], "interrupted", str(exc))
                raise


if __name__ == "__main__":
    main()
