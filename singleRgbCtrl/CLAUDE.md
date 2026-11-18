# Claude Code instructions — Training STM8 RGB KiCad

> **singleRgbCtrl is closed (rev 1.0, 2026-11-18).** The layout process, rules and lessons for every project are in `../CLAUDE.md`; it supersedes the routing tasks below (kept for history). For repo sync / DRC-ERC / tagging of this project see `CLAUDE_CODE_GUIDE.md`.

## Start / trust
1. Read `README.md`, `TRAINING_README.md`, `reviews/REVIEW_2026-11-17-layout.md`, `ROUTING_RULES.md`, `routing/README.md`, `REVIEW.md`, `PLACEMENT_V6_PLAN.md`, `LAYOUT_RULES.md`.
2. Read **the current target KiCad source**, not the README as a proxy. Print its SHA256, Git HEAD and matched `.kicad_pro/.kicad_sch` status. Owner's local PCB may differ from `main`; preserve it.
3. **Never modify original schematic/PCB or overwrite manually edited baseline.** All route experiments and reports go into a new work directory.
4. A planning response is not routing. To claim routing execution, produce actual `.dsn`, `.ses`, candidate `.kicad_pcb` and native KiCad DRC JSON, with the installed Freerouting and KiCad versions.
5. No unsupported claims that KiCad CLI directly autoroutes; `pcbnew` DSN/SES bridge + Freerouting JAR is the tested architecture **by source inspection**, not yet run by us.

## Task
- Classify existing net constraints and decide candidate scope **one net group at a time**.
- First attempt: group `/GATE_G`, `/GATE_B`; but when gate traces remain long, feed placement changes R5/R6/Q2/Q3 into V6 before rerouting.
- After that: `/LED_B`, `/UART_TX`, `/UART_RX`, then `/USB_DP`+`/USB_DM` as matched group. CC2 last. Do not treat high-current/power net reroute as valid without load budget and return analysis.
- Read official source repositories (freerouting/freerouting, LGAI-Research/PCBWorld) and `LayoutRule` for decision support; do not copy repo code without license review.

## Execute when desktop dependencies exist
1. `python routing/audit_pcb.py <board>` and save manifest; hash file.
2. `python routing/route_controller.py --board <board> --net /GATE_G --net /GATE_B` (plan-only).
3. If KiCad Python + Freerouting dependencies validated, repeat with `--execute --pcb-python <KiCad-python> --jar <freerouting.jar>`.
4. Inspect `run.json`, `routing_diff.json`, native `baseline_drc.json` and `candidate_drc.json`. Reject on protected changes, broken parity, new hard DRC, no actual route or worse return current path.
5. Evaluate phase changes and update `REVIEW.md` with before/after **source SHA, net length, via and DRC**, then consider another candidate. Never label PASS on static reports alone.

Do not ask the owner to repeatedly approve ordinary candidate changes in a sandbox. Do ask only for genuine electrical constraints (LED max current, external UART drive conflict, D1 MPN) that cannot be inferred. The first published route must remain a candidate until native checks pass.

## LayoutRule upstream governance
- The canonical rules live in [Hai2111/LayoutRule](https://github.com/Hai2111/LayoutRule); consume an explicitly pinned commit or release. Training may generate PCB data, review reports and proposals, **not automatically edit, push or merge upstream rules**.
- Send proposed improvements as local `reviews/layout_rule_proposals/*.md` or an unmerged proposal with before/after geometry, source PCB hashes, evidence, constraints and counterexamples. The owner must expressly approve the exact canonical change before it becomes applicable.
- The owner controls LayoutRule governance; a successful Training DRC or autorouting experiment is not sufficient for automatic rule promotion.
- Preserve all local manual edits and do not claim branch protection is configured merely because governance documentation exists.
