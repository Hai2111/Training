"""One bounded, owner-requested reference-remediation agent call.
No PCB mutation, no publication, no retry-budget reset. Report/proposal only.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

from pcb_loop import agent, codex_agent_environment

ROOT = Path(__file__).resolve().parents[1]
REQUEST = ROOT / "automation" / "requests" / "reference-remediation-001.md"
OUT = ROOT / "remediation-evidence"
SOURCES = (
    ("stm8-development-board", "https://github.com/kmezynski/stm8_development_board.git", "856847b28b31c45a76af1512ba02e1659f43f01e"),
    ("stm8-breakout", "https://github.com/TLDR-Electronics/STM8S003F3_PCB_Breakout_and_C_examples.git", "f9e07dc972553364f64f204e0351ce0e939eca3a"),
)

def git(*args, cwd=ROOT):
    env = codex_agent_environment()
    env["GIT_TERMINAL_PROMPT"] = "0"
    result = subprocess.run(["git", "-c", "credential.helper=", *args], cwd=cwd,
                            env=env, text=True, capture_output=True, timeout=120)
    if result.returncode:
        raise RuntimeError(result.stderr[-800:])
    return result.stdout.strip()

def main():
    OUT.mkdir(exist_ok=True)
    head = git("rev-parse", "HEAD")
    if git("status", "--porcelain", "--untracked-files=no"):
        raise RuntimeError("Tracked checkout must start clean")
    refs = ROOT / "remediation-reference-inputs"
    refs.mkdir(exist_ok=True)
    fetch_results = []
    for name, url, revision in SOURCES:
        target = refs / name
        try:
            if target.exists():
                raise RuntimeError("Refuse to reuse existing unverified reference directory")
            git("clone", "--no-checkout", "--", url, str(target))
            git("checkout", "--detach", revision, cwd=target)
            if git("rev-parse", "HEAD", cwd=target) != revision:
                raise RuntimeError("Reference revision mismatch")
            fetch_results.append({"name": name, "revision": revision, "status": "fetched", "path": str(target)})
        except (RuntimeError, subprocess.TimeoutExpired, OSError) as exc:
            fetch_results.append({"name": name, "revision": revision, "status": "unavailable", "reason": str(exc)})
    (OUT / "reference-fetch.json").write_text(json.dumps(fetch_results, indent=2), encoding="utf-8")
    prompt = REQUEST.read_text(encoding="utf-8") + "\n\nReference fetch results: " + json.dumps(fetch_results) + (
        "\nUse KiCad CLI D:/Setup/kicad/bin/kicad-cli.exe and KiCad Python D:/Setup/kicad/bin/python.exe. "
        "Existing local reference cache D:/codex/Training-reference-library is read-only. "
        "Read the repository evidence and LayoutRule at D:/codex/LayoutRule; report inaccessible inputs honestly. "
        "Do not execute scripts from third-party CAD repositories. Work within this checkout. "
        "Do not change the workflow or this launcher. Report test evidence, not claims of future work.")
    report = agent(os.environ["REMEDIATION_CODEX"], ROOT, prompt, OUT / "report.json", [], 1800)
    if git("rev-parse", "HEAD") != head:
        raise RuntimeError("Agent changed checkout HEAD; proposal rejected")
    changed = git("diff", "--name-only", "HEAD", "--").splitlines()
    allowed = {"automation/pcb_loop.py", "automation/test_pcb_loop.py"}
    if any(p not in allowed for p in changed):
        raise RuntimeError("Unexpected tracked edits; proposal rejected: " + repr(changed))
    patch = git("diff", "--no-ext-diff", "HEAD", "--", "automation/pcb_loop.py", "automation/test_pcb_loop.py")
    (OUT / "proposal.diff").write_text(patch + "\n", encoding="utf-8")
    if not isinstance(report, dict) or report.get("status") not in {"remediation_proposed", "blocked"}:
        raise RuntimeError("Invalid remediation report status")
    print(json.dumps({"status": report["status"], "source": head, "tracked_changes": changed}))
    # A report is not reference qualification or layout success.
    return 0 if report["status"] == "remediation_proposed" else 2

if __name__ == "__main__":
    sys.exit(main())
