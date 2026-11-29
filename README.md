# Training — STM8 RGB USB-C PCB layout training

**Last reviewed:** 2026-11-17 against [LayoutRule commit 6fec72f](https://github.com/Hai2111/LayoutRule/commit/6fec72f5efda069975bf50e7b56559aaa2f92e8c). This repository contains **one STM8 RGB USB-C V2 KiCad 10 project**; **not manufacturing-ready**.

## Start here
- [Current layout review](reviews/REVIEW_2026-11-17-layout.md) — applied copper changes, native ERC/DRC results and remaining violations.
- [Previous KiCad review](reviews/REVIEW_2026-11-17.md) — width correction baseline.
- [Previous review](REVIEW.md) — static inspection of the 2026-11-15 board revision.
- [PLACEMENT V6 PLAN](PLACEMENT_V6_PLAN.md) — group/candidate placement changes with output metrics and acceptance conditions.
- [ROUTING RULES](ROUTING_RULES.md), [router implementation](routing/README.md), [engine survey](ROUTER_REPO_EVALUATION.md) — scoped route experiments for Claude; needs KiCad10+Freerouting and native DRC.
- [CLAUDE.md](CLAUDE.md) and [.claude/commands/route.md](.claude/commands/route.md) — project agent runbook and `/route` Claude command.
- [routing/static_gate.py](routing/static_gate.py) and [GitHub Action](.github/workflows/routing-static.yml) — automatic **static** min-width/GND check on source commits; does **not** run native KiCad DRC. The corrected board passes this gate.
- [LAYOUT RULES](LAYOUT_RULES.md) — updated design heuristics (especially correct MOSFET gate resistors, USB-C and shunt TVS); old implementation checkmarks remain **unverified** because experiment code is not committed.
- [KiCad project](stm8_rgb_usb_c_v2/) — `stm8_rgb_usb_c_v2.kicad_pro/.kicad_sch/.kicad_pcb`.
- [Legacy board A review](reviews/REVIEW_legacy_boardA_2026-11-15.md) — archive only; previous GND/Power naming issues are no longer true for the current file.

## Source provenance
The 2026-11-15 owner upload differs from the earlier GitHub board in endpoints as well as widths; see [routing/baseline_upload_2026-11-15.json](routing/baseline_upload_2026-11-15.json). This revision starts from the GitHub board and changes only 32 segment widths. It is **not** a replacement with that upload. Verify the actual file SHA before routing.

## Current board summary
| Metric | Verified from current PCB source |
|---|---|
| Size and copper | 30×30mm, 2-layer |
| Footprints | 24 |
| Routed tracks / vias | **237 / 18** |
| GND zone | B.Cu `/GND`, **defined but no saved fill data** |
| Width rule | `min_track_width=0.2mm`; all 237 segments now 0.2mm |
| Power netclass | `/+5V` correctly assigned; 0.4mm is a routing default, not inherently a hard minimum |
| Native KiCad ERC / DRC / schematic parity | KiCad 10.0.4: ERC 0; DRC **8 clearance errors and 2 silk warnings**; 0 unconnected and 0 parity issues |
| Placement V6 | **Proposed only, not applied to PCB** |

## Routing status
The routing adapter completed scoped KiCad 10.0.4 → Freerouting 2.5.0 → KiCad trials, but the resulting boards failed candidate gates; no automatic route was promoted. Native ERC/DRC was run on the committed board independently. See `routing/README.md`.

## Main next engineering steps
1. Confirm D1 TVS MPN, PCB footprint polarity, USB source and RGB current/short protection.
2. Keep J1–J4 and local decouplers constrained; evaluate relocating Q3, R5 and R6 as complete MOSFET satellite groups near J2.
3. Reassess U2 position vs J1 USB-C and U1 UART to reduce congestion; keep CH340C V3/VCC decoupling loop intact.
4. Repair the 8 remaining clearance errors around R3/U2, inspect the refilled ground zone and return paths, then rerun **native KiCad 10 ERC/DRC + schematic parity** on the candidate.
5. Promote a candidate to the baseline **only after** comparing current vs candidate DRC, power/return path, current paths, routes and explicit owner changes.

**Project integrity:** The first 2026-11-17 edit corrected 32 segment widths; the subsequent layout repair moved connected route vertices on five nets and reduced clearance errors from 19 to 8. Schematic, project settings, netlist, connectors and component positions were not changed. This is an intermediate training revision, not a release candidate.
Push-event smoke probe 2026-11-29. Documentation-only change to confirm the self-hosted PCB event workflow starts. No PCB was routed.
