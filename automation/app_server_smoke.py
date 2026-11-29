"""Live App Server task/review/correction smoke test; does not edit PCB files."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

from pcb_loop import agent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--codex", default="codex")
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    events = []
    layout = agent(args.codex, args.repo,
        'Architecture smoke task. Return JSON only: {"candidate":1,"status":"done"}. '
        'Do not edit files or run tools.', args.output / "layout-initial.json", [], 120)
    events.append({"phase": "layout_task_completed", "result": layout})
    reviewer = agent(args.codex, args.repo,
        f'Architecture smoke review: candidate={layout["candidate"]}. Return JSON only: '
        '{"verdict":"FAIL","next_task":"Return candidate 2"}. Do not edit files or run tools.',
        args.output / "review-initial.json", [], 120)
    events.append({"phase": "review_callback", "result": reviewer})
    if reviewer.get("verdict") != "FAIL":
        raise RuntimeError("Expected a real FAIL callback")
    layout = agent(args.codex, args.repo,
        f'Reviewer task: {reviewer["next_task"]}. Return JSON only: '
        '{"candidate":2,"status":"done"}. Do not edit files or run tools.',
        args.output / "layout-revision.json", [], 120)
    events.append({"phase": "repair_task_completed", "result": layout})
    reviewer = agent(args.codex, args.repo,
        f'Architecture smoke final review: candidate={layout["candidate"]}. Return JSON only: '
        '{"verdict":"PASS","reason":"candidate 2 received"}. Do not edit files or run tools.',
        args.output / "review-revision.json", [], 120)
    events.append({"phase": "review_callback", "result": reviewer})
    sessions = {}
    for role in ("layout", "review"):
        sessions[role] = json.loads((args.output / f"{role}-app-server-session.json").read_text(encoding="utf-8"))["thread_id"]
    if reviewer.get("verdict") != "PASS" or layout.get("candidate") != 2 or sessions["layout"] == sessions["review"]:
        raise RuntimeError("Live App Server handoff did not converge")
    result = {"status": "passed", "kind": "orchestration_only_no_pcb_edit",
              "time_epoch": time.time(), "sessions": sessions, "events": events}
    (args.output / "result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
