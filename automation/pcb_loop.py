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
import urllib.request

sys.path.insert(0, str(Path(__file__).parent))
from app_server_bridge import BridgeError, run_turn
import chatgpt_review_bridge as external_review
import experiment_batch


TERMINAL = {"published", "converged", "blocked", "controller_error", "duplicate", "budget_exhausted",
            "infrastructure_exhausted"}
INFRA_RETRYABLE = "retryable_failure"
ANALYSIS_RETRYABLE = "analysis_incomplete"
DEFAULT_MAX_ATTEMPTS = 8
REQUIRED_REFERENCE_AREAS = {
    "usb_type_c_ch340c_uart",
    "stm8s003_power_decoupling_swim_uart",
    "rgb_common_anode_low_side_mosfet_power",
}


class InfrastructureError(RuntimeError):
    """A tool/runtime/transport failure that says nothing about PCB quality."""


class ReferenceBlocker(RuntimeError):
    """A missing/unmet mandatory reference gate; never auto-retry as infrastructure."""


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
        raise InfrastructureError(f"Command failed ({result.returncode}): {command[0:3]} "
                                   f"{result.stderr[-1000:]}")
    return result.stdout.strip()


def publish_review_to_github(repo, job, review_round, candidate_hash, verdict, reason, task_hash, pr=4):
    """Post an idempotent internal review callback without exposing credentials."""
    marker = f"<!-- pcb-loop:{job}:review:{review_round}:{candidate_hash} -->"
    credential = subprocess.run(["git", "-c", "credential.interactive=never", "credential", "fill"],
        cwd=repo, input="protocol=https\nhost=github.com\n\n", capture_output=True,
        text=True, encoding="utf-8", errors="replace", timeout=20)
    fields = dict(line.split("=", 1) for line in credential.stdout.splitlines() if "=" in line)
    token = fields.get("password")
    if credential.returncode or not token:
        raise InfrastructureError("GitHub review callback credential unavailable")
    url = f"https://api.github.com/repos/Hai2111/Training/issues/{pr}/comments"
    headers = {"Accept": "application/vnd.github+json", "Authorization": f"Bearer {token}",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "training-pcb-controller"}
    try:
        with urllib.request.urlopen(urllib.request.Request(url + "?per_page=100", headers=headers), timeout=20) as response:
            existing = json.load(response)
        for item in existing:
            if marker in item.get("body", ""):
                return item["html_url"]
        body = (f"{marker}\nPCB loop `{job}` review round {review_round}: **{verdict}**.\n\n"
                f"Candidate SHA-256: `{candidate_hash}`. Task SHA-256: `{task_hash}`.\n\n"
                f"Evidence: {reason[:1800]}\n\n" +
                ("ChatGPT is the independent reviewer. Controller waits for the committed decision; Codex cannot self-approve."
                 if str(review_round).startswith("chatgpt-") else
                 "Independent Codex engineering review (owner-delegated); not owner PCB approval."))
        payload = json.dumps({"body": body}).encode("utf-8")
        request = urllib.request.Request(url, data=payload, headers={**headers,
            "Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.load(response)["html_url"]
    except Exception as exc:
        raise InfrastructureError(f"GitHub review callback failed: {type(exc).__name__}: {exc}") from exc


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
              output_commit TEXT, detail TEXT, updated REAL NOT NULL,
              attempts INTEGER NOT NULL DEFAULT 0);
            CREATE TABLE IF NOT EXISTS events (
              id INTEGER PRIMARY KEY, job TEXT, kind TEXT, data TEXT, time REAL);
        """)
        columns = {r[1] for r in self.db.execute("PRAGMA table_info(jobs)")}
        if "attempts" not in columns:
            self.db.execute("ALTER TABLE jobs ADD COLUMN attempts INTEGER NOT NULL DEFAULT 0")
            self.db.commit()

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
        # Only completed successful work deduplicates by PCB content. A blocked or
        # infrastructure-failed job must remain explicitly retryable.
        repeated = self.db.execute("SELECT id FROM jobs WHERE board_hash=? AND status IN ('published','converged')", (digest,)).fetchone()
        status = "duplicate" if repeated else "queued"
        self.db.execute("INSERT INTO jobs(id,commit_sha,board,board_hash,status,generation,output_commit,detail,updated,attempts) VALUES(?,?,?,?,?,?,NULL,?,?,0)",
                        (job, commit, board, digest, status, generation,
                         f"same PCB as {repeated['id']}" if repeated else "", time.time()))
        self.db.commit()
        self.event(job, status, {"commit": commit, "board": board, "board_sha256": digest})
        return job, status

    def start_attempt(self, job, max_attempts):
        row = self.db.execute("SELECT attempts,status FROM jobs WHERE id=?", (job,)).fetchone()
        if not row or row["status"] not in {"queued", "retryable_failure", "interrupted"}:
            raise ValueError("Only queued/retryable jobs can start an attempt")
        if row["attempts"] >= max_attempts:
            self.status(job, "infrastructure_exhausted", "Bounded retry budget exhausted")
            return False
        self.db.execute("UPDATE jobs SET attempts=attempts+1,status='analyzing',updated=? WHERE id=?",
                        (time.time(), job))
        self.db.commit()
        self.event(job, "attempt_started", {"attempt": row["attempts"] + 1,
                                             "max_attempts": max_attempts})
        return True

    def retry(self, job, max_attempts):
        row = self.db.execute("SELECT status,attempts,output_commit FROM jobs WHERE id=?", (job,)).fetchone()
        if not row:
            raise ValueError(f"Unknown job: {job}")
        status = row["status"]
        if status == "blocked":
            base = self.root / "jobs" / job
            cached = []
            for name in ("review-initial.json", "layout-initial.json"):
                path = base / name
                if path.exists():
                    cached.append(path.read_text(encoding="utf-8", errors="replace"))
            for name in ("review-initial.jsonl", "layout-initial.jsonl"):
                path = base / name
                if path.exists():
                    cached.append(path.read_text(encoding="utf-8", errors="replace"))
            if cached and classify_infrastructure("\n".join(cached)):
                self.status(job, INFRA_RETRYABLE,
                            "Legacy blocked job reclassified from preserved runtime failure evidence")
                status = INFRA_RETRYABLE
        if status not in {INFRA_RETRYABLE, ANALYSIS_RETRYABLE}:
            raise ValueError(f"Job is not an infrastructure failure ({row['status']})")
        if row["attempts"] >= max_attempts:
            raise ValueError("Bounded retry budget exhausted; refusing retry")
        next_status = "candidate_committed" if row["output_commit"] else "queued"
        detail = ("Retry publication of already validated candidate commit" if row["output_commit"]
                  else "Explicit retry requested")
        self.db.execute("UPDATE jobs SET status=?,detail=?,updated=? WHERE id=?",
                        (next_status, detail, time.time(), job))
        self.db.commit()
        self.event(job, "retry_queued", {"next_attempt": row["attempts"] + 1,
                                          "max_attempts": max_attempts,
                                          "resume": "publish_existing_candidate" if row["output_commit"] else "reanalyze_same_pcb"})

    def prepare_retry(self, job, max_attempts):
        """Validate/reclassify before archiving the evidence used for that decision."""
        row = self.db.execute("SELECT status,attempts,board,board_hash FROM jobs WHERE id=?", (job,)).fetchone()
        if not row:
            raise ValueError(f"Unknown job: {job}")
        if row["status"] == "blocked":
            base = self.root / "jobs" / job
            detail = str(self.db.execute("SELECT detail FROM jobs WHERE id=?", (job,)).fetchone()["detail"] or "")
            if detail.startswith("Codex reference gate remains open after bounded remediation: "):
                try:
                    gates = json.loads(detail.split(": ", 1)[1])
                    reasons = [value[1].lower() for value in gates.values() if not value[0]]
                    incomplete = reasons and all("incomplete" in reason or "does not cover" in reason
                                                 or "evidence missing" in reason for reason in reasons)
                    inventory_ok = all(verify_pinned_reference_inventory(base / role)[0]
                                       for role in ("review", "layout"))
                    if incomplete and inventory_ok:
                        self.status(job, ANALYSIS_RETRYABLE,
                                    "Reference study incomplete; pinned source inventory independently verified")
                        row = self.db.execute("SELECT status,attempts FROM jobs WHERE id=?", (job,)).fetchone()
                except (ValueError, TypeError, KeyError, IndexError):
                    pass
        if row["status"] == "blocked":
            base = self.root / "jobs" / job
            cached = []
            for name in ("review-initial.json", "layout-initial.json", "review-initial.jsonl", "layout-initial.jsonl"):
                path = base / name
                if path.exists():
                    cached.append(path.read_text(encoding="utf-8", errors="replace"))
            if cached and classify_infrastructure("\n".join(cached)):
                self.status(job, INFRA_RETRYABLE,
                            "Legacy blocked job reclassified from preserved runtime failure evidence")
                row = self.db.execute("SELECT status,attempts FROM jobs WHERE id=?", (job,)).fetchone()
            elif cached:
                source_board = self.root / "jobs" / job / "source" / row["board"]
                raw_hash = hashlib.sha256(source_board.read_bytes()).hexdigest() if source_board.is_file() else None
                normalized_hash = sha(source_board) if source_board.is_file() else None
                report_text = "\n".join(cached).lower()
                # A narrow migration for legacy Codex sessions that hashed the
                # Windows CRLF checkout while the controller pins normalized LF.
                # This recognizes only the exact raw+normalized pair for this
                # immutable file; real missing/untrusted refs stay blocked.
                if (raw_hash and raw_hash != normalized_hash == row["board_hash"]
                        and raw_hash in report_text and row["board_hash"] in report_text
                        and ("hash" in report_text or "sha256" in report_text)):
                    self.status(job, INFRA_RETRYABLE,
                                "Legacy agent hash-contract failure proven to be Windows CRLF normalization")
                    row = self.db.execute("SELECT status,attempts FROM jobs WHERE id=?", (job,)).fetchone()
        if row["status"] == "blocked":
            base = self.root / "jobs" / job
            # An agent can cite a valid, locally pinned CAD with a mistyped
            # digest. Preserve the report and allow one bounded re-analysis only
            # when the controller independently verifies every cached input.
            detail = str(self.db.execute("SELECT detail FROM jobs WHERE id=?", (job,)).fetchone()["detail"] or "")
            if detail.startswith("Cross-examined") and "CAD hash mismatch" in detail:
                inventory_ok = True
                for role in ("review", "layout"):
                    ok, _ = verify_pinned_reference_inventory(base / role)
                    inventory_ok = inventory_ok and ok
                if inventory_ok:
                    self.status(job, ANALYSIS_RETRYABLE,
                                "Agent reference metadata mismatch; pinned CAD/DRC/image/geometry independently verified")
                    row = self.db.execute("SELECT status,attempts FROM jobs WHERE id=?", (job,)).fetchone()
            if row["status"] == "blocked":
                reports = []
                for role in ("review", "layout"):
                    path = base / f"{role}-initial.json"
                    root = base / role
                    try:
                        report = json.loads(path.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        reports = []
                        break
                    # Validate real pinned CAD/DRC/image coverage independently
                    # of whether geometry comparison has been completed.
                    retry_report = rebase_reference_paths({**report, "reference_ready": True}, root)
                    ok, _ = reference_gate(retry_report, root, require_comparisons=False)
                    if not ok:
                        reports = []
                        break
                    reports.append(report)
                if len(reports) == 2:
                    self.status(job, ANALYSIS_RETRYABLE,
                                "Both agents cited verified pinned references but did not complete the required measurable comparison")
                    row = self.db.execute("SELECT status,attempts FROM jobs WHERE id=?", (job,)).fetchone()
        if row["status"] not in {INFRA_RETRYABLE, ANALYSIS_RETRYABLE}:
            raise ValueError(f"Job is not an explicitly retryable infrastructure/analysis failure ({row['status']})")
        if row["attempts"] >= max_attempts:
            raise ValueError("Bounded retry budget exhausted; refusing retry")
        return row["attempts"]

    def mark_interrupted_retryable(self):
        # In-flight phase states mean the process disappeared before it could
        # classify the outcome. Explicit controller errors and genuine blockers
        # remain non-retryable.
        stale = self.db.execute("SELECT id,status FROM jobs WHERE status IN ('analyzing','executing','validating')").fetchall()
        for row in stale:
            self.status(row["id"], INFRA_RETRYABLE,
                        f"Recovered interrupted phase {row['status']}; explicit bounded retry required")


def classify_infrastructure(text):
    text = str(text).lower()
    markers = ("registered core launch requires an installed app",
               "app runtime provisioning service is unavailable",
               "failed to create unified exec process", "exec_command failed",
               "cua runtime provisioning", "shell runner is unavailable",
               "workspace shell launch failed", "usage limit", "rate limit",
               "quota exceeded", "authentication required", "not authenticated",
               "network is unreachable", "connection reset", "subprocess timed out",
               "operation timed out", "codex request timed out")
    return any(marker in text for marker in markers)


def agent_reports_infrastructure(payload):
    if not isinstance(payload, dict):
        return False
    # A model-selected label is not evidence. Require concrete runtime markers
    # in its evidence/reason; process JSONL logs are independently scanned too.
    evidence = payload.get("infrastructure_evidence", [])
    if isinstance(evidence, str):
        evidence = [evidence]
    concrete = "\n".join(str(item) for item in evidence) + "\n" + str(payload.get("reason", ""))
    return payload.get("blocker_class") == "infrastructure" and classify_infrastructure(concrete)


def archive_failed_analysis(base, attempt, preserve_sessions=False):
    """Keep failed attempt logs while forcing fresh analysis on explicit retry."""
    archive = Path(base) / "attempts" / f"attempt-{attempt:02d}"
    archive.mkdir(parents=True, exist_ok=True)
    names = ("review-initial.json", "layout-initial.json", "review-initial.jsonl",
             "layout-initial.jsonl", "review-initial.prompt.txt", "layout-initial.prompt.txt",
             "review-revision.json", "layout-revision.json", "AGENT_NEXT_TASK.md",
             "layout-result.json", "layout-result.jsonl", "layout-result.prompt.txt",
             "review-app-server-session.json", "layout-app-server-session.json",
             "review-heartbeat.json", "layout-heartbeat.json")
    for name in names:
        if preserve_sessions and (name.endswith("-app-server-session.json") or name.endswith("-heartbeat.json")):
            continue
        source = Path(base) / name
        if source.exists():
            shutil.move(str(source), str(archive / name))
    for source in Path(base).glob("*round-*"):
        if source.is_file():
            shutil.move(str(source), str(archive / source.name))
    for source in Path(base).glob("*external-preflight-*"):
        if source.is_file():
            shutil.move(str(source), str(archive / source.name))


def archive_agent_worktree(repo, worktree_path, archive_path):
    worktree_path, archive_path = Path(worktree_path), Path(archive_path)
    if not worktree_path.exists():
        return
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    if archive_path.exists():
        shutil.rmtree(archive_path)
    shutil.copytree(worktree_path, archive_path, ignore=shutil.ignore_patterns(".git"))


def remove_registered_worktree(repo, worktree_path):
    """Remove only a path Git confirms belongs to this checkout's worktree set."""
    target = Path(worktree_path).resolve()
    entries = run(["git", "worktree", "list", "--porcelain"], repo).splitlines()
    registered = {Path(line.removeprefix("worktree ")).resolve()
                  for line in entries if line.startswith("worktree ")}
    if target not in registered:
        # Some runner restarts leave a standalone checkout at the controller's
        # deterministic path. Keep it; worktree() will validate its exact HEAD.
        return False
    run(["git", "worktree", "remove", "--force", str(target)], repo)
    return True


def rebase_reference_paths(report, root):
    """Normalize copied-agent evidence paths to this isolated worktree only."""
    result = json.loads(json.dumps(report))
    root = Path(root)
    marker = "reference-audit"
    for item in result.get("reference_evidence", []):
        if not isinstance(item, dict):
            continue
        for key in ("cad", "drc", "image"):
            value = item.get(key)
            if not value:
                continue
            parts = list(Path(value).parts)
            matches = [index for index, part in enumerate(parts) if part.lower() == marker]
            if matches:
                suffix = parts[matches[-1] + 1:]
                item[key] = str(root / "reviews" / marker / Path(*suffix))
    return result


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


def geometry_audit(python, script, board, output, cwd):
    """Use KiCad's bundled pcbnew Python to measure immutable board geometry."""
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.is_file():
        cached = json.loads(output.read_text(encoding="utf-8"))
        if (cached.get("sha256_normalized_lf") == sha(board)
                and cached.get("counts", {}).get("footprints", 0) > 0
                and cached.get("counts", {}).get("pads", 0) > 0):
            return output
        raise InfrastructureError(f"Staged KiCad geometry evidence does not match CAD: {board}")
    command_log = output.with_suffix(".command.log")
    run([python, str(script), "--board", str(board), "--output", str(output)],
        cwd=cwd, timeout=180, log=command_log)
    data = json.loads(output.read_text(encoding="utf-8"))
    if data.get("sha256_normalized_lf") != sha(board):
        raise InfrastructureError(f"KiCad geometry audit hash mismatch: {board}")
    return output


def prepare_geometry_audits(python, script, source_board, catalog, root, cwd):
    audit_root = Path(root) / "reviews" / "reference-audit"
    outputs = {"training_board": geometry_audit(
        python, script, source_board, audit_root / "training-board-geometry.json", cwd)}
    for reference in catalog["references"]:
        board = audit_root / reference["directory"] / reference["board"]
        outputs[reference["id"]] = geometry_audit(
            python, script, board,
            audit_root / reference["directory"] / "evidence" / "geometry.json", cwd)
    return outputs


def codex_agent_environment(source=None):
    environment = dict(os.environ if source is None else source)
    for key in list(environment):
        if any(word in key.upper() for word in ("TOKEN", "SECRET", "PASSWORD", "API_KEY",
                                                 "PRIVATE_KEY", "CREDENTIAL", "AUTHORIZATION")):
            environment.pop(key)
    # A child process launched from Codex Desktop has no AppX package identity.
    # Carrying the registered-Core selector into the standalone CLI makes its
    # Windows sandbox launcher choose an impossible packaged-app path. Removing
    # this selector only restores standalone CLI sandbox selection; it does not
    # change --sandbox workspace-write or any filesystem/network permissions.
    environment.pop("CODEX_WINDOWS_REGISTERED_CORE", None)
    # Never inherit a desktop permission override into automation; the CLI is
    # explicitly invoked with --sandbox workspace-write below.
    environment.pop("CODEX_PERMISSION_PROFILE", None)
    return environment


def agent(codex, directory, prompt, output, images, timeout):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    prompt_path = output.with_suffix(".prompt.txt")
    prompt_path.write_text(prompt, encoding="utf-8")
    environment = codex_agent_environment()
    try:
        run_turn(codex, directory, prompt, output, images, timeout, environment)
    except BridgeError as exc:
        raise InfrastructureError(str(exc)) from exc
    text = output.read_text(encoding="utf-8").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise InfrastructureError(f"Agent returned invalid JSON; inspect {output.with_suffix('.jsonl')}") from exc


def install_reference_library(library, root):
    """Stage pinned, locally cached reference CAD/evidence into an isolated agent tree."""
    library, root = Path(library), Path(root)
    catalog_path = library / "catalog.json"
    if not catalog_path.is_file():
        raise InfrastructureError(f"Pinned reference catalog unavailable: {catalog_path}")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    entries = {item["id"]: item for item in catalog.get("references", [])}
    covered = set().union(*(set(item.get("areas", [])) for item in entries.values())) if entries else set()
    missing = REQUIRED_REFERENCE_AREAS - covered
    if missing:
        raise ReferenceBlocker(f"Reference GLOBAL STOP: catalog lacks required areas {sorted(missing)}")
    destination = root / "reviews" / "reference-audit"
    destination.mkdir(parents=True, exist_ok=True)
    shutil.copy2(catalog_path, destination / "catalog.json")
    for reference_id, item in entries.items():
        source = library / item["directory"]
        if not source.is_dir():
            raise InfrastructureError(f"Reference cache missing: {reference_id} at {source}")
        target = destination / item["directory"]
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)
    return destination, catalog


def reference_gate(review, root, require_comparisons=True):
    evidence = review.get("reference_evidence", [])
    if not isinstance(evidence, list) or not evidence:
        return False, "Reference evidence missing"
    catalog_path = Path(root) / "reviews" / "reference-audit" / "catalog.json"
    if not catalog_path.is_file():
        return False, "Pinned reference catalog not staged"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    catalog_entries = {item["id"]: item for item in catalog.get("references", [])}
    covered = set()
    for item in evidence:
        if not isinstance(item, dict):
            return False, "Malformed reference evidence entry"
        reference_id = item.get("reference_id")
        entry = catalog_entries.get(reference_id)
        if not entry:
            return False, f"Reference is not in pinned catalog: {reference_id}"
        if item.get("revision") != entry.get("revision"):
            return False, f"Reference revision mismatch: {reference_id}"
        stated_areas = set(item.get("areas", []))
        if not stated_areas or not stated_areas.issubset(set(entry.get("areas", []))):
            return False, f"Reference applicability is not catalog-backed: {reference_id}"
        covered.update(stated_areas)
        for key in ("cad", "drc", "image"):
            path = Path(item.get(key, ""))
            if not path.is_absolute():
                path = Path(root) / path
            if not path.is_file():
                return False, f"Missing reference {key} evidence"
        cad_path = Path(item["cad"])
        if not cad_path.is_absolute():
            cad_path = Path(root) / cad_path
        drc_path = Path(item["drc"])
        if not drc_path.is_absolute():
            drc_path = Path(root) / drc_path
        image_path = Path(item["image"])
        if not image_path.is_absolute():
            image_path = Path(root) / image_path
        try:
            drc = json.loads(drc_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return False, f"Invalid native DRC evidence: {reference_id}"
        if "violations" not in drc:
            return False, f"Reference DRC evidence has no violations field: {reference_id}"
        expected_cad = Path(root) / "reviews" / "reference-audit" / entry["directory"] / entry["board"]
        expected_drc = Path(root) / "reviews" / "reference-audit" / entry["directory"] / "evidence" / "drc.json"
        expected_image = Path(root) / "reviews" / "reference-audit" / entry["directory"] / "evidence" / "top.png"
        if cad_path.resolve() != expected_cad.resolve():
            return False, f"CAD path does not match pinned reference: {reference_id}"
        if drc_path.resolve() != expected_drc.resolve() or image_path.resolve() != expected_image.resolve():
            return False, f"Native DRC/image paths do not match pinned reference: {reference_id}"
        if image_path.stat().st_size == 0:
            return False, f"Empty rendered image: {reference_id}"
        if sha(cad_path) != entry.get("board_sha256") or item.get("cad_sha256") != entry.get("board_sha256"):
            return False, "Reference CAD hash mismatch"
        if not item.get("applicability") or not item.get("limitations"):
            return False, "Reference applicability/limitations missing"
        if require_comparisons:
            comparisons = item.get("comparisons", [])
            required_fields = ("feature", "reference_measurement", "training_correspondence",
                               "electrical_mechanism", "limitation")
            invalid_comparisons = (not isinstance(comparisons, list) or not comparisons
                                   or any(not isinstance(comp, dict) for comp in comparisons)
                                   or any(any(not str(comp.get(field, "")).strip() for field in required_fields)
                                          for comp in comparisons))
            if invalid_comparisons:
                return False, f"Reference geometry comparison incomplete: {reference_id}"
    missing_areas = REQUIRED_REFERENCE_AREAS - covered
    if missing_areas:
        return False, f"Reference GLOBAL STOP: evidence does not cover {sorted(missing_areas)}"
    if require_comparisons and review.get("reference_ready") is not True:
        return False, "Agent reference study incomplete"
    return True, "Pinned CAD hashes, revisions, native DRC, images, applicability and all required areas verified"


def verify_pinned_reference_inventory(root):
    """Verify cached reference inputs independent of an agent's JSON claims."""
    root = Path(root)
    audit_root = root / "reviews" / "reference-audit"
    catalog_path = audit_root / "catalog.json"
    if not catalog_path.is_file():
        return False, "Pinned catalog missing"
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        entries = catalog["references"]
        covered = set()
        for entry in entries:
            base = audit_root / entry["directory"]
            cad = base / entry["board"]
            drc = base / "evidence" / "drc.json"
            image = base / "evidence" / "top.png"
            geometry = base / "evidence" / "geometry.json"
            if not all(path.is_file() for path in (cad, drc, image, geometry)):
                return False, f"Pinned reference input missing: {entry.get('id')}"
            expected = entry["board_sha256"]
            if sha(cad) != expected:
                return False, f"Cached reference CAD hash mismatch: {entry.get('id')}"
            native = json.loads(drc.read_text(encoding="utf-8"))
            measured = json.loads(geometry.read_text(encoding="utf-8"))
            if "violations" not in native or measured.get("sha256_normalized_lf") != expected:
                return False, f"Pinned native/geometry evidence mismatch: {entry.get('id')}"
            if image.stat().st_size == 0:
                return False, f"Pinned image empty: {entry.get('id')}"
            covered.update(entry.get("areas", []))
        if REQUIRED_REFERENCE_AREAS - covered:
            return False, f"Pinned inventory lacks required areas: {sorted(REQUIRED_REFERENCE_AREAS - covered)}"
    except (KeyError, OSError, ValueError, json.JSONDecodeError) as exc:
        return False, f"Pinned inventory cannot be verified: {exc}"
    return True, "All pinned CAD, source hashes, native DRC, KiCad images and pcbnew geometry verified"


def process_job(args, state, job):
    row = state.db.execute("SELECT * FROM jobs WHERE id=?", (job,)).fetchone()
    if row["status"] in TERMINAL:
        return
    if row["status"] == INFRA_RETRYABLE:
        return
    if row["status"] == "candidate_committed":
        if args.push:
            run(["git", "push", "origin", f"{row['output_commit']}:refs/heads/pcb-loop/{job}"], args.repo)
            state.status(job, "published", "Recovered candidate publication", row["output_commit"])
        return
    if row["generation"] >= args.max_generations:
        state.status(job, "budget_exhausted", "Generation budget reached; electrical convergence unproven")
        return
    if row["status"] == "queued":
        if not state.start_attempt(job, args.max_attempts):
            return
    base = state.root / "jobs" / job
    base.mkdir(parents=True, exist_ok=True)
    source = worktree(args.repo, base / "source", row["commit_sha"])
    review_root = worktree(args.repo, base / "review", row["commit_sha"])
    layout_root = worktree(args.repo, base / "layout", row["commit_sha"])
    ref_root, reference_catalog = install_reference_library(args.reference_library, review_root)
    install_reference_library(args.reference_library, layout_root)
    board = source / row["board"]
    if sha(board) != row["board_hash"]:
        raise RuntimeError("Immutable source board hash changed")
    geometry_script = args.repo / "automation" / "kicad_geometry_audit.py"
    review_geometry = prepare_geometry_audits(args.kicad_python, geometry_script, board,
                                              reference_catalog, review_root, args.repo)
    layout_geometry = prepare_geometry_audits(args.kicad_python, geometry_script, board,
                                              reference_catalog, layout_root, args.repo)
    evidence = base / "evidence"
    if not (evidence / "provenance.json").exists():
        artifacts(args.kicad_cli, board, evidence)
    for root in (review_root, layout_root):
        shutil.copytree(evidence, root / "reviews" / "reference-audit" / "training-native",
                        dirs_exist_ok=True)
    def images_for(root):
        native = root / "reviews" / "reference-audit" / "training-native"
        return [native / "top.png", native / "bottom.png"] + [root / "reviews" / "reference-audit" / ref["directory"] / "evidence" / "top.png"
                         for ref in reference_catalog["references"]]

    context = (f"Read AGENTS.md and {args.rulebook}/ELECTRICAL_REASONING_PIPELINE.md. "
               f"Pinned PCB {row['board']} SHA256 {row['board_hash']}. Open this exact PCB and its schematic under your own worktree. Native DRC/ERC, images, SVGs and provenance are under your own reviews/reference-audit/training-native. "
               "For KiCad PCB hashes on Windows, normalize CRLF to LF before SHA-256; the pinned source digest is normalized. "
               "Pinned catalog and full native reference CAD, DRC/ERC, images and source.json live under each role's own reviews/reference-audit directory. "
               "For every required domain, inspect reference source/revision, schematic/net topology, CAD geometry, native DRC and actual board image. "
               "Before declaring reference_ready, measure concrete geometry in both the reference and Training CAD: reference/Training footprint and pad IDs, pad numbers and net names, coordinates in mm, relevant track widths and segment endpoints, via count/location, zones and return path. "
               "For each reference_evidence entry include comparisons=[{feature,reference_measurement,training_correspondence,electrical_mechanism,limitation}]. "
               "A reference is usable only for a measured, matching functional mechanism; explicitly say when connector pitch or topology differs (including 2.00 mm RGB header) and limit applicability accordingly. "
               "Required areas: usb_type_c_ch340c_uart, stm8s003_power_decoupling_swim_uart, rgb_common_anode_low_side_mosfet_power. "
               "Report reference_evidence entries with reference_id, revision, areas (catalog area IDs), cad (path under reference-audit), "
               "cad_sha256 (also normalize CRLF to LF before hashing PCB), drc (path under reference-audit), image (actual KiCad top.png), applicability and limitations. "
               "Do not claim reference DRC passes: catalog explicitly records known violations and scope limits. "
               "Inspect native KiCad copper SVGs and rendered images, schematic, pin/net topology. "
               "Freerouting prohibited. Preserve original PCB. No git push/commit. No rulebook writes. "
               "Never infer electrical quality solely from DRC, trace length, via count or copper area. "
               "Machine-measured pcbnew geometry JSON for the Training board and every reference is staged beside each CAD file as evidence/geometry.json (Training file: training-board-geometry.json). Read it; cite exact ref/pad/net coordinates, trace widths/endpoints, via locations, zone outlines and edge dimensions. "
               f"Audits were generated with KiCad Python {args.kicad_python}; native CLI is {args.kicad_cli}. If a fresh check fails, return blocker_class=infrastructure only with infrastructure_evidence containing the exact command and stderr/error marker; inability inferred from PATH or unsupported tools is not enough. "
               "Run native CLI using its absolute path if needed; if checks are not possible, report the exact failure rather than claim unavailable. "
               "Research vendor/reference CAD, validate relevant geometry, native DRC and images before any edits. ")
    startup_request = args.repo / "automation" / "requests" / "start-layout-r001.md"
    if startup_request.is_file():
        context += ("Historical input: read reviews/candidates/v6_500mA/intent_500mA.json and REVIEW.md; "
                    "owner previously specified 500 mA total USB load, not 500 mA per channel simultaneously. "
                    "1 oz copper is an assumption; USB FS nominal 90 ohm target is not measured impedance. "
                    "Read the pinned new STM8 VCAP reference CAD, matching legacy schematic/netlist and source.json. "
                    "Native DRC or legacy parity limitations must be scoped; inspect actual filled return copper, "
                    "do not rely on zone outline. Never declare reference_ready without the required evidence. "
                    "Observe both copper layers first and assess applicability independently. "
                    "The R001 App Server startup diagnostic already ran in a separate controller phase; "
                    "the role-specific thread executing this task proves App Server availability. "
                    "Do not launch a nested App Server or treat a nested home-directory failure as a PCB reference blocker. "
                    "The reference and electrical gates still require their own measured evidence. ")
    initial_contract = ('Return JSON only: {"findings":[],"hypotheses":[],"counterexamples":[], '
                        '"reference_ready":false,"reference_evidence":[{"cad":"path","cad_sha256":"hash",'
                        '"reference_id":"catalog id","revision":"pinned SHA","areas":["catalog area"],'
                        '"drc":"path","image":"path","applicability":"text","limitations":"text",'
                        '"comparisons":[{"feature":"exact route or path","reference_measurement":"pad/net/coords/width/vias/return path",'
                        '"training_correspondence":"exact footprint/pad/net/coords/width/vias/return path or absence",'
                        '"electrical_mechanism":"why comparable","limitation":"counterexample/uncertainty"}]}],'
                        '"next_task":"detailed scoped instructions","status":"needs_work|converged|blocked",'
                        '"reason":"evidence","blocker_class":"none|infrastructure|reference|electrical|unknown"}. '
                        'Do not modify the project board in this phase.')
    # Separate worktrees and fresh sessions. Neither sees the other's initial conclusion.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs = []
        for role, root in (("review", review_root), ("layout", layout_root)):
            output = base / f"{role}-initial.json"
            if output.exists():
                jobs.append(json.loads(output.read_text(encoding="utf-8")))
            else:
                jobs.append(pool.submit(agent, args.codex, root, context +
                        f"Your role-specific catalog, reference files and machine-measured pcbnew geometry are under {root / 'reviews' / 'reference-audit'}. "
                                        f"Your role is independent {role} engineer. " + initial_contract,
                                        output, images_for(root), args.agent_timeout))
        initial = [v.result() if hasattr(v, "result") else v for v in jobs]
    review, design = initial
    write_json(base / "review-initial.json", review)
    write_json(base / "layout-initial.json", design)
    state.event(job, "independent_analyses_recorded", {"review": str(base / "review-initial.json"),
                                                      "layout": str(base / "layout-initial.json")})
    initial_logs = "\n".join((base / f"{role}-initial.jsonl").read_text(encoding="utf-8", errors="replace")
                              for role in ("review", "layout") if (base / f"{role}-initial.jsonl").exists())
    if any(agent_reports_infrastructure(item) for item in (review, design)) or classify_infrastructure(initial_logs):
        state.status(job, INFRA_RETRYABLE,
                     "Initial analysis reports Codex runtime/auth/quota infrastructure failure")
        return
    task = base / "AGENT_NEXT_TASK.md"
    task.write_text(f"# Layout task for {job}\n\nSource {row['commit_sha']}\nPCB {row['board_hash']}\n\n"
                    + review.get("next_task", "") + "\n\n## Independent layout analysis\n"
                    + json.dumps(design, indent=2, ensure_ascii=False), encoding="utf-8")
    state.event(job, "task_created", {"path": str(task), "sha256": sha(task)})
    revisions = []
    for role, root, own, other in (("review", review_root, review, design),
                                   ("layout", layout_root, design, review)):
        revised_path = base / f"{role}-revision.json"
        if revised_path.exists():
            revised = json.loads(revised_path.read_text(encoding="utf-8"))
        else:
            revised = agent(args.codex, root, context +
                            f"Your role-specific catalog, reference files and machine-measured pcbnew geometry are under {root / 'reviews' / 'reference-audit'}. "
                            "The other agent may cite its own worktree's absolute paths; re-resolve references under your own reviews/reference-audit and return your local paths. "
                            f"Your role remains independent {role} engineer. Cross-examine your own initial analysis "
                            f"against the other agent's initial analysis. Own initial: {json.dumps(own, ensure_ascii=False)} "
                            f"Other initial: {json.dumps(other, ensure_ascii=False)}. Cite evidence and explicitly "
                            "revise, retain, or withdraw each material claim. Do not edit project files. Return JSON only "
                            "with findings, hypotheses, counterexamples, reference_ready, reference_evidence including measurable comparisons "
                            "per required area (pads/nets/coordinates/width/vias/return path). Preserve or improve your own valid initial measurements; do not drop them during cross-examination. "
                            "Copy each CAD SHA exactly from the pinned catalog and verify against geometry.json; do not retype hashes. Normalize CRLF to LF for PCB hashes. "
                            "next_task, status, reason, and blocker_class (none|infrastructure|reference|electrical|unknown).",
                            revised_path, images_for(root), args.agent_timeout)
            write_json(revised_path, revised)
        revisions.append(revised)
    review, design = revisions
    state.event(job, "claims_cross_examined", {"review": str(base / "review-revision.json"),
                                                "layout": str(base / "layout-revision.json")})
    revision_logs = "\n".join((base / f"{role}-revision.jsonl").read_text(encoding="utf-8", errors="replace")
                                for role in ("review", "layout") if (base / f"{role}-revision.jsonl").exists())
    if any(agent_reports_infrastructure(item) for item in revisions) or classify_infrastructure(revision_logs):
        state.status(job, INFRA_RETRYABLE,
                     "Cross-examination reports Codex runtime/auth/quota infrastructure failure")
        return
    # Owner delegated independent review back to the existing Codex review thread.
    # Reuse all verified evidence and the direct ChatGPT FAIL task; no attempt reset.
    prior_task = args.repo / "automation/review-decisions/5802c8fae437ee405855ba10c976ab2d.json"
    owner_context = args.repo / "automation/reviewer/CORE_CONTEXT.md"
    if owner_context.is_file():
        context += "\n" + owner_context.read_text(encoding="utf-8")
    provenance_followup = args.repo / "automation/requests/reference-provenance-followup.md"
    if provenance_followup.is_file():
        context += "\nIndependent host observation to reproduce, not an automatic gate PASS:\n" + provenance_followup.read_text(encoding="utf-8")
    for preflight_round in range(0, 4):
        gates = {role: reference_gate(report, root) for role, report, root in
                 (("review", review, review_root), ("layout", design, layout_root))}
        native_reference_ok = all(ok for ok, _ in gates.values())
        if native_reference_ok:
            break
        if preflight_round >= 3:
            reasons = [reason for ok, reason in gates.values() if not ok]
            status = (ANALYSIS_RETRYABLE if all("incomplete" in reason.lower() or
                      "does not cover" in reason.lower() or "evidence missing" in reason.lower()
                      for reason in reasons) else "blocked")
            state.status(job, status, "Codex reference gate remains open after bounded remediation: " + json.dumps(gates))
            return
        correction = ("Resolve the exact failed reference gates, not repeat broad analysis. "
                      + json.dumps(gates) + "\nIndependent review findings:\n" + json.dumps(review, ensure_ascii=False))
        if job == "063ec00c358a9f52e2cb3ee9" and prior_task.is_file():
            prior = json.loads(prior_task.read_text(encoding="utf-8"))
            if prior.get("subject_sha256") == row["board_hash"]:
                correction += "\nPrior direct ChatGPT findings/task:\n" + prior["reason"] + "\n" + prior["next_task"]
        repaired = []
        for role, root, report in (("review", review_root, review), ("layout", layout_root, design)):
            # Resume existing remediation result if the previous handoff completed it.
            path = base / f"{role}-external-preflight-{preflight_round+1:02d}.json"
            if path.exists():
                value = json.loads(path.read_text(encoding="utf-8"))
            else:
                value = agent(args.codex, root, context +
                    f"Owner delegated review to independent Codex threads. Your role is {role}. "
                    f"Execute this concrete evidence-remediation task: {correction}. "
                    f"Your previous report: {json.dumps(report, ensure_ascii=False)}. "
                    "Perform reproducible read-only tests, preserve original CAD/PCB hashes and actual filled copper evidence. "
                    "Do not route before both reference gates pass. No edits to canonical rules or external cache. "
                    "Do not invent results. Return full reference report. " + initial_contract,
                    path, images_for(root), args.agent_timeout)
                write_json(path, value)
            repaired.append(value)
        review, design = repaired
        if any(agent_reports_infrastructure(item) for item in repaired):
            state.status(job, INFRA_RETRYABLE, "Codex reference remediation encountered infrastructure failure")
            return
        state.event(job, "codex_preflight_correction_completed", {"round": preflight_round+1})
    else:
        state.status(job, "blocked", "Preflight remediation budget reached")
        return
    if sha(review_root / row["board"]) != row["board_hash"] or sha(layout_root / row["board"]) != row["board_hash"]:
        state.status(job, "blocked", "An analysis agent modified the pinned source PCB; candidate execution refused")
        return
    task.write_text(f"# Layout task for {job}\n\nSource {row['commit_sha']}\nPCB {row['board_hash']}\n\n"
                    + review.get("next_task", "") + "\n\n## Independent layout cross-examination\n"
                    + json.dumps(design, indent=2, ensure_ascii=False), encoding="utf-8")
    state.event(job, "task_updated_after_cross_exam", {"path": str(task), "sha256": sha(task)})
    # Owner requires a measured 20-start exploration even if both agents believe
    # the baseline has converged. A genuine reference blocker still stops above.
    # Owner feedback is a shared engineering input, not a replacement for independent review.
    corrective_path = args.repo / "automation" / "requests" / "candidate-e-geometry-corrective.md"
    if corrective_path.is_file():
        corrective = corrective_path.read_text(encoding="utf-8")
        task.write_text(task.read_text(encoding="utf-8") + "\n\n## Baseline corrective-action requirements\n" + corrective,
                        encoding="utf-8")
        state.event(job, "corrective_action_attached", {"path": str(corrective_path), "sha256": sha(corrective_path),
                                                       "task_sha256": sha(task)})
    state.status(job, "executing", "Layout agent receiving independent Codex review and analysis")
    result_file = base / "layout-result.json"
    if result_file.exists():
        result = json.loads(result_file.read_text(encoding="utf-8"))
    else:
        result = agent(args.codex, layout_root, context +
                       f"Your role-specific catalog and reference files are under {layout_root / 'reviews' / 'reference-audit'}. "
                       f"Read task {task}. Challenge reviewer conclusions using your recorded initial analysis. "
                       f"Reference evidence: {json.dumps(review['reference_evidence'])}, rooted at {review_root}. "
                       f"Write candidates only under reviews/autonomous/{job}/. Copy complete project first. "
                       "Explore at least 20 causally justified, meaningfully different placement starts, each preserved as a separate start PCB and final PCB. "
                       "For every experiment record id, start_board, board, hypothesis, predicted_effect, placement_rationale, observed_effect, tradeoff. "
                       "Preserve actual native KiCad images and electrical comparison for every final PCB. Reject random/no-op proposals and continue exploration. "
                       "Return JSON only {\"status\":\"candidate|blocked\",\"candidate\":\"relative PCB path\","
                       "\"reason\":\"text\",\"experiments\":[],\"knowledge\":[]}. "
                       "A blocker must be reported honestly, never fabricate a changed candidate.",
                       result_file, images_for(layout_root), args.agent_timeout)
        write_json(result_file, result)
    state.event(job, "layout_received_task", {"result": str(result_file)})
    if result.get("status") != "candidate":
        state.status(job, "blocked", result.get("reason", "Layout agent blocked"))
        return
    allowed = (layout_root / "reviews" / "autonomous" / job).resolve()
    for batch_round in range(1, 7):
        try:
            experiment_batch.validate_manifest(result, layout_root, allowed, row["board_hash"], sha)
            starts = []
            baseline = json.loads(review_geometry.read_text(encoding="utf-8"))
            for item in result["experiments"]:
                source_start = (layout_root / item["start_board"]).resolve()
                source_final = (layout_root / item["board"]).resolve()
                start_json = geometry_audit(args.kicad_python, geometry_script, source_start,
                    source_start.parent / (source_start.stem + ".geometry.json"), args.repo)
                final_json = geometry_audit(args.kicad_python, geometry_script, source_final,
                    source_final.parent / (source_final.stem + ".geometry.json"), args.repo)
                starts.append((item["id"], json.loads(start_json.read_text(encoding="utf-8")),
                               json.loads(final_json.read_text(encoding="utf-8"))))
            experiment_batch.validate_geometry(starts, baseline)
            break
        except ValueError as exc:
            state.event(job, "experiment_batch_rejected", {"round": batch_round, "reason": str(exc)})
            if batch_round == 6:
                state.status(job, "budget_exhausted", "Six non-causal or duplicate batch submissions; evidence preserved")
                return
            correction_path = base / f"layout-batch-correction-{batch_round:02d}.json"
            if correction_path.exists():
                result = json.loads(correction_path.read_text(encoding="utf-8"))
            else:
                result = agent(args.codex, layout_root, context +
                    f"Experiment batch rejected: {exc}. Continue in the same isolated job. "
                    "Produce at least 20 unique starting placements with causal hypothesis, prediction, actual "
                    "observation and tradeoff for every design; preserve distinct start and final KiCad boards. "
                    "Do not make random or no-op changes, and do not modify Candidate E. Return the full layout "
                    "result JSON contract with experiments and selected candidate.",
                    correction_path, images_for(layout_root), args.agent_timeout)
                write_json(correction_path, result)
            if result.get("status") != "candidate":
                state.status(job, "blocked", result.get("reason", "Layout agent found a real blocker"))
                return
    try:
        experiments = experiment_batch.validate_manifest(result, layout_root, allowed, row["board_hash"], sha)
        geometry_records, batch_results = [], []
        baseline_geometry = json.loads(review_geometry.read_text(encoding="utf-8"))
        for item in experiments:
            start_board = (layout_root / item["start_board"]).resolve()
            final_board = (layout_root / item["board"]).resolve()
            start_audit = geometry_audit(args.kicad_python, geometry_script, start_board,
                                         start_board.parent / (start_board.stem + ".geometry.json"), args.repo)
            final_audit = geometry_audit(args.kicad_python, geometry_script, final_board,
                                         final_board.parent / (final_board.stem + ".geometry.json"), args.repo)
            geometry_records.append((item["id"], json.loads(start_audit.read_text(encoding="utf-8")),
                                     json.loads(final_audit.read_text(encoding="utf-8"))))
            native = final_board.parent / (final_board.stem + "-validation")
            artifacts(args.kicad_cli, final_board, native)
            drc = json.loads((native / "drc.json").read_text(encoding="utf-8"))
            erc_file = native / "erc.json"
            erc = json.loads(erc_file.read_text(encoding="utf-8")) if erc_file.exists() else {}
            hard = (any(v.get("severity") == "error" for v in drc.get("violations", []))
                    or bool(drc.get("unconnected_items")) or bool(drc.get("schematic_parity"))
                    or any(v.get("severity") == "error" for sheet in erc.get("sheets", [])
                           for v in sheet.get("violations", [])))
            batch_results.append({"id": item["id"], "board": item["board"], "sha256": sha(final_board),
                                  "start_sha256": sha(start_board), "native_ok": not hard,
                                  "top_image": str(native / "top.png"), "bottom_image": str(native / "bottom.png"),
                                  "hypothesis": item["hypothesis"], "prediction": item["predicted_effect"],
                                  "observation": item["observed_effect"], "tradeoff": item["tradeoff"]})
        experiment_batch.validate_geometry(geometry_records, baseline_geometry)
        if sha(layout_root / row["board"]) != row["board_hash"]:
            raise ValueError("Layout batch modified the original PCB")
        write_json(base / "experiment-batch.json", batch_results)
        state.event(job, "experiment_batch_validated", {"count": len(batch_results),
                    "report": str(base / "experiment-batch.json")})
    except ValueError as exc:
        state.status(job, "analysis_incomplete", "Experiment batch rejected: " + str(exc))
        return
    batch_review_file = base / "review-experiment-batch.json"
    if batch_review_file.exists():
        batch_review = json.loads(batch_review_file.read_text(encoding="utf-8"))
    else:
        batch_review = agent(args.codex, review_root, context +
            "Independently review every one of these 20+ distinct placement/routing experiments. "
            "Inspect each actual KiCad top/bottom image, DRC/ERC/parity and geometry; challenge predictions, "
            "identify random or non-causal changes, and compare power/return, USB, VCAP, RGB, thermal and assembly. "
            "Do not choose by via/trace counts alone. Return JSON only with evaluations "
            "[{id,verdict:PASS|FAIL,reason}], selected_id and reason. "
            "All experiment evidence: " + json.dumps(batch_results, ensure_ascii=False),
            batch_review_file, [], args.agent_timeout)
        write_json(batch_review_file, batch_review)
    evaluations = batch_review.get("evaluations", [])
    ids = {entry["id"] for entry in batch_results}
    if (not isinstance(evaluations, list) or len(evaluations) != len(ids)
            or {entry.get("id") for entry in evaluations} != ids):
        state.status(job, "analysis_incomplete", "Reviewer did not evaluate every experiment")
        return
    selected_id = batch_review.get("selected_id")
    selected_record = next((entry for entry in batch_results if entry["id"] == selected_id), None)
    if (selected_record is None or not selected_record["native_ok"]
            or next(entry for entry in evaluations if entry["id"] == selected_id).get("verdict") != "PASS"):
        state.status(job, "analysis_incomplete", "No independently approved, native-clean batch selection")
        return
    result["candidate"] = selected_record["board"]
    state.event(job, "experiment_batch_reviewed", {"count": len(evaluations), "selected_id": selected_id,
                 "selected_sha256": selected_record["sha256"]})
    seen_candidates = {row["board_hash"]}
    for review_round in range(1, args.max_review_rounds + 1):
        candidate = (layout_root / result["candidate"]).resolve()
        if not candidate.is_relative_to(allowed) or candidate.suffix != ".kicad_pcb":
            raise RuntimeError("Candidate outside isolated output directory")
        digest = sha(candidate)
        if digest in seen_candidates:
            state.status(job, "blocked", "No-op or repeated candidate; source retained")
            return
        seen_candidates.add(digest)
        if sha(layout_root / row["board"]) != row["board_hash"]:
            raise RuntimeError("Layout agent modified original board")
        output = candidate.parent / "validation"
        artifacts(args.kicad_cli, candidate, output)
        drc = json.loads((output / "drc.json").read_text(encoding="utf-8"))
        erc_path = output / "erc.json"
        erc = json.loads(erc_path.read_text(encoding="utf-8")) if erc_path.exists() else {}
        erc_errors = [v for sheet in erc.get("sheets", []) for v in sheet.get("violations", [])
                      if v.get("severity") == "error"]
        native_ok = not (any(v.get("severity") == "error" for v in drc.get("violations", []))
                         or drc.get("unconnected_items") or drc.get("schematic_parity") or erc_errors)
        # A reviewer sees a private copy, never the layout agent's writable tree.
        feedback_dir = review_root / "reviews" / "autonomous" / job / f"review-round-{review_round:02d}"
        shutil.copytree(candidate.parent, feedback_dir, dirs_exist_ok=True)
        review_file = base / f"review-candidate-round-{review_round:02d}.json"
        if review_file.exists():
            verdict = json.loads(review_file.read_text(encoding="utf-8"))
        else:
            verdict = agent(args.codex, review_root, context +
                f"Independent candidate review round {review_round}. Read candidate {feedback_dir / candidate.name}, "
                f"its matching schematic, validation JSON and native KiCad images under {feedback_dir / 'validation'}. "
                f"Source PCB SHA {row['board_hash']}; candidate SHA {digest}. Native checks pass: {native_ok}. "
                "Challenge electrical mechanisms and predicted effects; do not edit files. "
                'Return JSON only {"verdict":"PASS|FAIL|BLOCKED","reason":"evidence",'
                '"next_task":"specific scoped correction", "unresolved":[]}.',
                review_file, [feedback_dir / "validation" / "top.png",
                              feedback_dir / "validation" / "bottom.png"], args.agent_timeout)
            write_json(review_file, verdict)
        state.event(job, "review_callback", {"round": review_round, "verdict": verdict.get("verdict"),
                                               "candidate_sha256": digest, "native_ok": native_ok})
        review_url = publish_review_to_github(args.repo, job, review_round, digest,
            verdict.get("verdict", "UNKNOWN"), verdict.get("reason", ""), sha(task),
            getattr(args, "review_pr", 4))
        state.event(job, "github_review_published", {"round": review_round, "url": review_url})
        if verdict.get("verdict") == "PASS" and native_ok:
            break
        if verdict.get("verdict") == "BLOCKED":
            state.status(job, "blocked", verdict.get("reason", "Reviewer found a real blocker"))
            return
        if review_round >= args.max_review_rounds:
            state.status(job, "budget_exhausted", "Review/correction round budget reached; no eligible candidate")
            return
        correction = (verdict.get("next_task") or verdict.get("reason") or "Repair candidate")
        if not native_ok:
            correction += "\nNative KiCad DRC/ERC/parity failed; inspect validation reports and repair."
        task.write_text(task.read_text(encoding="utf-8") +
                        f"\n\n## Review FAIL, round {review_round}\n{correction}\n", encoding="utf-8")
        state.event(job, "review_task_delivered", {"round": review_round, "task_sha256": sha(task)})
        next_file = base / f"layout-result-round-{review_round + 1:02d}.json"
        if next_file.exists():
            result = json.loads(next_file.read_text(encoding="utf-8"))
        else:
            result = agent(args.codex, layout_root, context +
                f"Reviewer returned FAIL for candidate {digest}. Read updated task {task}; "
                "make a meaningful repair in a new isolated candidate copy. Return JSON only "
                '{"status":"candidate|blocked","candidate":"relative PCB path",'
                '"reason":"text","experiments":[],"knowledge":[]}.',
                next_file, images_for(layout_root), args.agent_timeout)
            write_json(next_file, result)
        if result.get("status") != "candidate":
            state.status(job, "blocked", result.get("reason", "Layout agent blocked after review"))
            return
    else:
        state.status(job, "budget_exhausted", "No reviewer-approved candidate")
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
    parser.add_argument("action", choices=["run", "recover", "retry", "status", "external-review"])
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--state-dir", required=True, type=Path)
    parser.add_argument("--event", type=Path)
    parser.add_argument("--rulebook", type=Path, default=Path("D:/codex/LayoutRule"))
    parser.add_argument("--reference-library", type=Path, default=Path("D:/codex/Training-reference-library"))
    parser.add_argument("--kicad-cli", default="D:/Setup/kicad/bin/kicad-cli.exe")
    parser.add_argument("--kicad-python", default="D:/Setup/kicad/bin/python.exe")
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--agent-timeout", type=int, default=1800)
    parser.add_argument("--max-generations", type=int, default=4)
    parser.add_argument("--max-review-rounds", type=int, default=3)
    parser.add_argument("--max-attempts", type=int, default=DEFAULT_MAX_ATTEMPTS)
    parser.add_argument("--job")
    parser.add_argument("--adopt-review-job")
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
        if args.action == "retry":
            if not args.job:
                parser.error("retry requires --job")
            row = state.db.execute("SELECT * FROM jobs WHERE id=?", (args.job,)).fetchone()
            if not row:
                parser.error("unknown job")
            base = state.root / "jobs" / args.job
            # Preserve the exact old failure evidence, while ensuring no layout
            # or electrical blocker is made retryable by operator convenience.
            state.prepare_retry(args.job, args.max_attempts)
            preserve_sessions = str(row["detail"] or "").startswith("Recovered interrupted phase")
            archive_failed_analysis(base, row["attempts"], preserve_sessions=preserve_sessions)
            for name in ("review", "layout"):
                path = base / name
                if path.exists():
                    archive_agent_worktree(args.repo, path,
                                           base / "attempts" / f"attempt-{row['attempts']:02d}" / "worktrees" / name)
                    remove_registered_worktree(args.repo, path)
            state.retry(args.job, args.max_attempts)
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
        if args.action == "recover":
            state.mark_interrupted_retryable()
        if args.action == "external-review":
            if args.adopt_review_job:
                old = state.db.execute("SELECT * FROM jobs WHERE id=?", (args.adopt_review_job,)).fetchone()
                if old and old["status"] == ANALYSIS_RETRYABLE and "reference preflight" in str(old["detail"]).lower():
                    base = state.root / "jobs" / old["id"]
                    if not all((base / name).is_file() for name in ("review-revision.json", "layout-revision.json")):
                        raise ValueError("Cannot adopt job without exact cached independent evidence")
                    state.status(old["id"], external_review.WAITING, "Adopt existing preflight evidence; no retry reset")
            pending = state.db.execute("SELECT id FROM jobs WHERE status=? ORDER BY updated",
                                       (external_review.WAITING,)).fetchall()
        else:
            pending = state.db.execute("SELECT id FROM jobs WHERE status IN ('queued','candidate_committed') ORDER BY updated").fetchall()
        for row in pending:
            try:
                process_job(args, state, row["id"])
            except (InfrastructureError, subprocess.TimeoutExpired, OSError) as exc:
                attempt = state.db.execute("SELECT attempts FROM jobs WHERE id=?", (row["id"],)).fetchone()["attempts"]
                status = INFRA_RETRYABLE if attempt < args.max_attempts else "infrastructure_exhausted"
                state.status(row["id"], status, f"{type(exc).__name__}: {exc}")
                raise
            except ReferenceBlocker as exc:
                state.status(row["id"], "blocked", f"Reference blocker: {exc}")
            except Exception as exc:
                state.status(row["id"], "controller_error", f"Unclassified controller failure: {exc}")
                raise


if __name__ == "__main__":
    main()
