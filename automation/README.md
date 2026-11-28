# Event-driven PCB review runner

Branch agent/event-driven-layout. Baseline Candidate E f82546d.

## Dependencies and startup

Requires Windows, Python 3.11+, Git, authenticated Codex CLI, KiCad 10, and a repository-scoped GitHub Actions self-hosted runner with labels Windows and training-pcb. Run under the Windows account whose Codex and Git credentials are configured. Local probes found Codex 0.169.0 and KiCad at D:/Setup/kicad/bin/kicad-cli.exe.

The desktop MCP offers thread tools during an interactive App session. A supported unattended desktop endpoint was not established. The controller starts fresh codex exec processes, using the local CLI login. It does not depend on desktop thread creation.

Register the runner from GitHub Settings > Actions > Runners > New self-hosted runner. Extracted runner binaries are currently in D:/codex/Training-runner. Use GitHub's displayed registration command, append --labels training-pcb, then run run.cmd. For restart recovery, configure the runner as a Windows service under the same authorized account using GitHub runner installation instructions.

Candidate publication uses the account's Git credential helper. The default GITHUB_TOKEN cannot trigger a successor workflow from its own push. Supply a scoped GitHub App/PAT credential via the local Git credential manager. Never print or commit credentials. Workflow accepts only Hai2111 pushes to agent/event-driven-layout or pcb-loop/** and only PCB file changes. Do not give untrusted collaborators write access to these branches on a privileged local runner.

## Operation and recovery

Push a changed .kicad_pcb on an allowed branch. Workflow passes the actual GitHub event file into pcb_loop.py. Logs/report changes do not trigger it.

SQLite WAL database and immutable event worktrees are stored in D:/codex/Training-loop-state. OS file locks prevent concurrent controllers. Fresh review/layout initial sessions receive the same source and privately record conclusions before task handoff. Reference evidence files, hashes and applicability are required before layout execution.

After restarting the runner, inspect/recover interrupted work. Recovery marks an unclassified in-flight process loss retryable but does not automatically loop; an operator must explicitly request a bounded retry:

```powershell
python automation/pcb_loop.py recover --repo D:/codex/Training-event --state-dir D:/codex/Training-loop-state --push
python automation/pcb_loop.py status --repo D:/codex/Training-event --state-dir D:/codex/Training-loop-state
```

Agent interruptions remain retryable. Completed commit publication resumes from recorded commit. Blocked jobs require diagnosis and a new authorized input revision. Duplicate PCB hashes are skipped. Four generations is a resource bound recorded as budget_exhausted, never electrical convergence. Source copies and candidate branches preserve rollback evidence.

Infrastructure failures are classified separately from reference/electrical blockers. Retry the same immutable PCB hash with a controlled workflow dispatch (`operation=retry`, `retry_job=<24-char job id>`); default maximum is three attempts. Failed JSON/JSONL/prompt/task files and agent worktrees are archived under `jobs/<id>/attempts/attempt-NN/` before a fresh analysis. If both agents cite all pinned references correctly but omit the required geometry comparison, the result is `analysis_incomplete`; an explicit retry is allowed only after the controller verifies both agents' pinned CAD hashes, revisions, native DRC and images. A genuine missing-reference or electrical blocker stays blocked. A validated candidate commit whose push was interrupted resumes publication without re-layout.

The runner also requires a local, pinned reference cache at `D:/codex/Training-reference-library` (override with `--reference-library`). The catalog binds each CAD file to a source revision and SHA-256, and records native KiCad DRC/ERC, actual rendered board images, license and applicability limits. All three required domains must pass preflight: USB-C/CH340C/UART, STM8/debug/power/decoupling, and common-anode RGB low-side MOSFET power. The cache is intentionally outside Git because one reference has no redistribution license. An unavailable cache is an infrastructure failure; incomplete or non-applicable reference coverage is a GLOBAL STOP.

## Verification status and limitations (2026-11-29)

Baseline Candidate E remains unchanged at `f82546d`. Workflow syntax was parsed locally: YAML parsed with `main`, `agent/event-driven-layout`, and `pcb-loop/**` push branches, plus `workflow_dispatch`; the embedded PowerShell run block parsed successfully. `automation/pcb_loop.py` compiled with Python 3.11. KiCad CLI 10.0.2 validated the isolated test project including its matching schematic: 0 unconnected items, 0 schematic parity issues, 0 ERC violations, one DRC warning for the USB-C footprint library mismatch. The probe adds a Dwgs.User text marker only; it is an event-system test, not an electrical layout improvement.

The first actual PCB push (`ddd0f7a`) reached self-hosted runner `training-pcb-local` (runner ID 21) but failed because the machine PowerShell execution policy blocked the Actions temporary script. Workflow commit `996f27c` applies `-ExecutionPolicy Bypass` to that step. A controlled dispatch on the actual PCB range then completed successfully as run `46169039834`: the runner created an immutable job, generated native KiCad PNG/SVG, DRC, ERC and provenance evidence, started two fresh Codex CLI sessions, recorded `review-initial.json` and `layout-initial.json`, and created `AGENT_NEXT_TASK.md`.

This was **not** a completed autonomous layout loop. Both agents reported that `exec_command` was unavailable because Codex could not launch the installed Core app; CUA runtime provisioning also failed. The reviewer returned `reference_ready=false`, and the controller correctly marked the job `blocked: Reference preflight incomplete` before task execution or candidate publication. The task file exists, but the layout agent did not receive or execute it. No successor PCB push/review occurred. Actual run evidence: [runner failure run 46168611878](https://github.com/Hai2111/Training/actions/runs/46168611878), [review/preflight run 46169039834](https://github.com/Hai2111/Training/actions/runs/46169039834).

The runtime failure was isolated to the inherited `CODEX_WINDOWS_REGISTERED_CORE` selector: it directs the child CLI's shell tool to an AppX registered-Core launcher that is unavailable in the self-hosted runner context (`Failed to create unified exec process: registered Core launch requires an installed app`). Removing only that selector from the Codex child environment restores standalone CLI execution; `--sandbox workspace-write` remains explicit. `CODEX_PERMISSION_PROFILE` is also not inherited, so desktop permission overrides cannot weaken the automation sandbox. A fresh local Codex execution reproduced the failure with the selector present, then read `AGENTS.md` and the smoke PCB, ran KiCad 10.0.2, and wrote only under the candidate-only probe directory after selector removal. Logs and file hashes are under `reviews/autonomous/runtime-probe/`. KiCad emitted Windows profile/registry access warnings in the sandbox while returning version 10.0.2; a native DRC command still exited 0 with 24 warnings, 0 errors, 0 unconnected items and 0 schematic parity issues.

The reference cache was copied into isolated review/layout worktrees and its integrity gate was exercised against all three pinned, locally tested CAD references. The integrated preflight requires each independent agent to compare all three required areas with measurable pad/net/track/via/return-path details, in addition to catalog revisions, CAD hashes, actual KiCad DRC JSON and rendered images. Regression suite: 21 tests passing; Python compilation, YAML parse, embedded PowerShell parse and `git diff --check` pass. The first actual retry reached both independent analyses and task generation, then correctly stopped because the reviewer lacked measured route comparisons. A bounded third attempt will run after this prompt/gate update. Until a real attempt reaches task delivery/layout/native candidate validation/publication and its successor push fires another review, do not treat the end-to-end acceptance criterion as passed.
