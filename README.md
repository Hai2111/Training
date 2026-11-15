# Training — STM8 RGB USB-C PCB layout training

**Last synchronized:** 2026-11-15. This repository currently contains **one STM8 RGB USB-C V2 KiCad 10 project**; **not manufacturing-ready**.

## Start here
- [CURRENT REVIEW](REVIEW.md) — latest static inspection of the **already routed** current board; source blob pinned and quantified.
- [PLACEMENT V6 PLAN](PLACEMENT_V6_PLAN.md) — group/candidate placement changes with output metrics and acceptance conditions.
- [ROUTING RULES](ROUTING_RULES.md), [router implementation](routing/README.md), [engine survey](ROUTER_REPO_EVALUATION.md) — scoped route experiments for Claude; needs KiCad10+Freerouting and native DRC.
- [CLAUDE.md](CLAUDE.md) and [.claude/commands/route.md](.claude/commands/route.md) — project agent runbook and `/route` Claude command.
- [routing/static_gate.py](routing/static_gate.py) and [GitHub Action](.github/workflows/routing-static.yml) — automatic **static** min-width/GND check on source commits; does **not** run native KiCad DRC. Existing GitHub PCB should fail this static gate until its 32 too-narrow segments are fixed and committed.
- [LAYOUT RULES](LAYOUT_RULES.md) — updated design heuristics (especially correct MOSFET gate resistors, USB-C and shunt TVS); old implementation checkmarks remain **unverified** because experiment code is not committed.
- [KiCad project](stm8_rgb_usb_c_v2/) — `stm8_rgb_usb_c_v2.kicad_pro/.kicad_sch/.kicad_pcb`.
- [Legacy board A review](reviews/REVIEW_legacy_boardA_2026-11-15.md) — archive only; previous GND/Power naming issues are no longer true for the current file.

## Source mismatch alert
The latest owner-uploaded board file differs from the PCB in main: owner upload has **237×0.20mm track segments**, main has **32 narrow tracks below 0.20mm**. See [routing/baseline_upload_2026-11-15.json](routing/baseline_upload_2026-11-15.json). Do not overwrite either board; verify the actual file SHA before routing.

## Current board summary
| Metric | Verified from current PCB source |
|---|---|
| Size and copper | 30×30mm, 2-layer |
| Footprints | 24 |
| Routed tracks / vias | **237 / 18** |
| GND zone | B.Cu `/GND`, **defined but no saved fill data** |
| Width rule | `min_track_width=0.2mm`; **32 track segments narrower** |
| Power netclass | `/+5V` correctly assigned; 0.4mm is a routing default, not inherently a hard minimum |
| Native KiCad ERC / DRC / schematic parity | **NOT VERIFIED for this revision** |
| Placement V6 | **Proposed only, not applied to PCB** |

## Routing status
The routing adapter is code-complete enough for Python syntax and plan-only checks, **not yet KiCad10 + Freerouting end-to-end tested**. Only the user machine with KiCad/Java can prove the DSN→SES→DRC execution path. See `routing/README.md`.

## Main next engineering steps
1. Confirm D1 TVS MPN, PCB footprint polarity, USB source and RGB current/short protection.
2. Keep J1–J4 and local decouplers constrained; evaluate relocating Q3, R5 and R6 as complete MOSFET satellite groups near J2.
3. Reassess U2 position vs J1 USB-C and U1 UART to reduce congestion; keep CH340C V3/VCC decoupling loop intact.
4. Refill ground zone, repair sub-0.2mm tracks, reroute candidates, and run **native KiCad 10 ERC/DRC + schematic parity** with timestamped outputs.
5. Promote a candidate to the baseline **only after** comparing current vs candidate DRC, power/return path, current paths, routes and explicit owner changes.

**Project integrity:** The main board is an existing owner project; do not silently replace netlist, connectors, routing or component positions. All changes in this update are **documentation only**; the KiCad PCB/SCH/PRO source files are unchanged.
