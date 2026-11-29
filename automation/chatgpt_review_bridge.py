"""ChatGPT review inbox: immutable packets, exact-SHA decisions, no self-approval.

The trusted control branch is the decision channel; the reviewer label is attribution,
not a separate authentication factor. Agents must not write to that branch.
"""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

CONTROL = "agent/event-driven-layout"
WAITING = "waiting_chatgpt"
DECISION_DIR = "automation/review-decisions"
REQUEST_DIR = "reviews/chatgpt-inbox"
ALLOWED = {"PASS", "FAIL", "BLOCKED"}

def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

def request_identity(job, phase, round_no, subject, source_commit, project, reports, native_ok):
    payload = {"job": job, "phase": phase, "round": round_no, "subject_sha256": subject,
               "source_commit": source_commit, "project_hashes": project,
               "report_hashes": {k: hashlib.sha256(canonical(v)).hexdigest() for k, v in reports.items()},
               "native_ok": native_ok}
    payload["request_id"] = hashlib.sha256(canonical(payload)).hexdigest()[:32]
    return payload

def validate_decision(decision, request, packet_commit):
    if not isinstance(decision, dict):
        raise ValueError("Decision must be an object")
    for key in ("request_id", "job", "phase", "round", "subject_sha256"):
        if decision.get(key) != request[key]:
            raise ValueError("Stale or mismatched decision: " + key)
    if decision.get("evidence_commit") != packet_commit:
        raise ValueError("Decision does not bind immutable evidence commit")
    if decision.get("reviewer") != "ChatGPT" or decision.get("verdict") not in ALLOWED:
        raise ValueError("Invalid reviewer/verdict")
    if not str(decision.get("reason", "")).strip():
        raise ValueError("Decision requires an evidence-based reason")
    if decision["verdict"] == "FAIL" and not str(decision.get("next_task", "")).strip():
        raise ValueError("FAIL requires concrete correction task")
    if request["native_ok"] is False and decision["verdict"] == "PASS":
        raise ValueError("Reviewer cannot override a mandatory native/reference gate")
    return decision

def safe_copy(src, dest):
    src = Path(src)
    if src.is_file() and not src.is_symlink():
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

def publish_packet(loop, args, state, request, reports, board, native, audit_root):
    rid = request["request_id"]
    remote_ref = "refs/heads/review-inbox/" + rid
    packet_rel = Path(REQUEST_DIR) / rid
    existing = loop.run(["git", "ls-remote", "origin", remote_ref], args.repo, timeout=60)
    if existing:
        commit = existing.split()[0]
        loop.run(["git", "fetch", "origin", remote_ref], args.repo, timeout=120)
        remote_request = json.loads(loop.run(["git", "show", commit + ":" + (packet_rel / "request.json").as_posix()], args.repo))
        if remote_request != request:
            raise RuntimeError("Remote request identity differs; refusing overwrite")
        return commit
    work = state.root / "review-inbox" / rid
    if not work.exists():
        work.parent.mkdir(parents=True, exist_ok=True)
        # Base the inbox branch on trusted controller code so its push has the
        # event workflow; the immutable source commit stays pinned in request.json.
        loop.run(["git", "worktree", "add", "--detach", str(work), "origin/" + CONTROL], args.repo)
    packet = work / packet_rel
    existing_request = packet / "request.json"
    if existing_request.exists() and json.loads(existing_request.read_text(encoding="utf-8")) != request:
        raise RuntimeError("Local packet collision")
    loop.write_json(existing_request, request)
    for name, report in reports.items():
        loop.write_json(packet / (name + ".json"), report)
    board = Path(board)
    for suffix in (".kicad_pcb", ".kicad_sch", ".kicad_pro"):
        src = board.with_suffix(suffix)
        safe_copy(src, packet / "project" / src.name)
    for name in ("top.png", "bottom.png", "front.svg", "back.svg", "drc.json", "erc.json", "provenance.json"):
        safe_copy(Path(native) / name, packet / "native" / name)
    if audit_root is not None:
        audit_root = Path(audit_root)
        safe_copy(audit_root / "catalog.json", packet / "reference" / "catalog.json")
        safe_copy(audit_root / "training-board-geometry.json", packet / "reference" / "training-board-geometry.json")
        # Raw third-party CAD is not redistributed unless these two known MIT sources.
        for ref_id in ("stm8-devboard-vcap", "stm8-breakout-vcap"):
            base = audit_root / ref_id
            if not base.is_dir():
                continue
            for name in ("source.json",):
                safe_copy(base / name, packet / "reference" / ref_id / name)
            for folder in ("cad", "upstream", "evidence"):
                directory = base / folder
                if not directory.is_dir():
                    continue
                for src in directory.rglob("*"):
                    if src.suffix.lower() in {".kicad_pcb", ".kicad_sch", ".sch", ".net", ".json", ".svg", ".png", ".log"}:
                        safe_copy(src, packet / "reference" / ref_id / folder / src.relative_to(directory))
    # Stage exact packet only; never stage the agent's worktree or arbitrary logs.
    loop.run(["git", "add", "--", packet_rel.as_posix()], work)
    staged = loop.run(["git", "diff", "--cached", "--name-only"], work).splitlines()
    if staged:
        if any(not p.startswith(packet_rel.as_posix() + "/") for p in staged):
            raise RuntimeError("Unexpected review packet staging")
        loop.run(["git", "-c", "user.name=Training PCB Controller", "-c",
                  "user.email=training-pcb-controller@users.noreply.github.com",
                  "commit", "-m", "Review inbox " + rid], work)
    commit = loop.run(["git", "rev-parse", "HEAD"], work)
    # Verify commit contains the request before publishing.
    committed = json.loads(loop.run(["git", "show", commit + ":" + (packet_rel / "request.json").as_posix()], work))
    if committed != request:
        raise RuntimeError("Review packet not committed correctly")
    loop.run(["git", "push", "origin", commit + ":" + remote_ref], work, timeout=180)
    return commit

def exchange(loop, args, state, row, phase, round_no, subject, board, native, reports, native_ok, audit_root=None):
    board = Path(board)
    project = {p.suffix: loop.sha(p) for p in (board, board.with_suffix(".kicad_sch"), board.with_suffix(".kicad_pro")) if p.is_file()}
    request = request_identity(row["id"], phase, round_no, subject, row["commit_sha"], project, reports, native_ok)
    rid = request["request_id"]
    base = state.root / "jobs" / row["id"] / "chatgpt-review"
    record = base / (rid + ".json")
    if record.exists():
        saved = json.loads(record.read_text(encoding="utf-8"))
        if saved["request"] != request:
            raise RuntimeError("Stored review request mismatch")
        commit = saved["packet_commit"]
    else:
        commit = publish_packet(loop, args, state, request, reports, board, native, audit_root)
        loop.write_json(record, {"request": request, "packet_commit": commit})
    url = "https://github.com/Hai2111/Training/tree/" + commit + "/" + REQUEST_DIR + "/" + rid
    callback = loop.publish_review_to_github(args.repo, row["id"], "chatgpt-" + rid, subject,
        "WAITING_CHATGPT", "CHATGPT_REVIEW_REQUEST " + json.dumps(dict(request, evidence_commit=commit)) +
        "\nImmutable review packet: " + url + "\nDecision file: " + DECISION_DIR + "/" + rid + ".json",
        rid, getattr(args, "review_pr", 4))
    decision_file = Path(args.repo) / DECISION_DIR / (rid + ".json")
    if not decision_file.is_file():
        state.status(row["id"], WAITING, "ChatGPT review requested: " + rid)
        state.event(row["id"], "chatgpt_review_requested", {"request_id": rid, "phase": phase,
                    "packet_commit": commit, "url": callback, "packet": url})
        return None
    # Only committed decision files on trusted controller checkout are accepted.
    tracked = loop.run(["git", "show", "HEAD:" + decision_file.relative_to(args.repo).as_posix()], args.repo)
    decision = json.loads(tracked)
    validated = validate_decision(decision, request, commit)
    loop.write_json(base / (rid + "-decision.json"), validated)
    state.event(row["id"], "chatgpt_decision_received", {"request_id": rid, "phase": phase,
                "verdict": validated["verdict"], "evidence_commit": commit})
    return validated
