# Claude Code instructions — Training STM8 RGB KiCad

## Start / trust
1. Read local [AGENTS.md](AGENTS.md) first: its current reference-CAD preflight and total Freerouting ban are binding. Then read the mandatory engineering method linked there and current applicable pinned LayoutRule sources. Older Freerouting instructions, DSN/SES workflows and fixed net orders in historical files are not execution instructions.
2. Read the actual target KiCad schematic/PCB/project, applicable datasheets, README, ROUTING_RULES, relevant historical review reports and owner feedback. Record source hashes and Git HEAD; preserve owner edits and immutable baseline.
3. Use a new isolated candidate directory. Do not overwrite the original schematic or PCB. Classify all nets and functional blocks; predict interactions and plan placement/routing jointly.
4. Agent directly controls pad escape, corridors, segments, vias and layer choices using permitted KiCad interactive router/API. No Freerouting, including partial runs or proposals. A plan is not execution; actual candidate PCB, native images, geometry and DRC/ERC/parity evidence are required.
5. Apply the engineering method continuously: predict, design, observe, diagnose, challenge and verify. Reopen nonmechanical placements and earlier routes when justified. Follow all existing reference gates and native check requirements. Use meaningful alternatives rather than fixed net order or iteration quotas.
6. Preserve before/after evidence, exact candidate hashes, test outputs and stopping rationale. Do not infer electrical quality or owner approval from DRC. Owner reviews only the final candidate batch; genuine mandatory blockers use the existing BLOCKED report.

## LayoutRule upstream governance
- The canonical rules live in [Hai2111/LayoutRule](https://github.com/Hai2111/LayoutRule); consume an explicitly pinned commit or release. Training may generate PCB data, review reports and proposals, **not automatically edit, push or merge upstream rules**.
- Send proposed improvements as local `reviews/layout_rule_proposals/*.md` or an unmerged proposal with before/after geometry, source PCB hashes, evidence, constraints and counterexamples. The owner must expressly approve the exact canonical change before it becomes applicable.
- The owner controls LayoutRule governance; a successful Training DRC or autorouting experiment is not sufficient for automatic rule promotion.
- Preserve all local manual edits and do not claim branch protection is configured merely because governance documentation exists.
