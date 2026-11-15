# Candidate B — applied to main working board (2026-11-15, local commit, NOT pushed)

Baseline kept in git: `f2e2db4` (board A-pre: all 237 segments 0.2 mm, DRC 0 errors). Revert with `git revert <this commit>` or `git checkout f2e2db4 -- stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb`.

## What changed
- Placement = Candidate A: only R5, R6, R9 moved (R5 beside Q2 gate, R6 beside Q3 gate, R9 freed R6's spot). J1-J4, U1, U2, Q1-Q3, caps unchanged. 30x30 outline kept.
- **All** tracks ripped and re-routed with Freerouting 2.5.0 (`routing/tools/fullroute.py`), GND routed as traces (no plane assumption; B.Cu GND zone still present as extra copper), plus **keepout rectangles between adjacent pads** of C1-C5, D1, R1-R9, Q1-Q3 so the router cannot pass between them.
- Post-processing: widen Freerouting 0.15 mm necks to 0.2 mm; clearance nudge (`routing/tools/nudge.py`).

## Results (native KiCad 10.0.2)
| | Baseline f2e2db4 | Candidate A | **B (applied)** |
|---|---|---|---|
| DRC errors | 0 | 0 | **0** (2 J1 silk-overhang warnings) |
| Unconnected / parity | 0 / 0 | 0 / 0 | **0 / 0** |
| Static gate | pass | - | pass (all >= 0.2 mm) |
| Copper length / segments / vias | 364.3 / 237 / 18 | 304.7 / 212 / 22 | 417.2 / 264 / 19 |
| Traces passing between adjacent pads (`gap.py`) | 21 | 17 | **13** |
| GATE_G / GATE_B | 21.9 / 14.6 mm | 3.7 / 6.2 mm | 3.8 / 7.1 mm |

Between-pad hits left in B: 12 on U2 (CH340C SOIC pins 1-6, 10-15) and 1 on J2 (PWM_G on B.Cu). Passives and MOSFETs: 0.
Keepouts on U2 pin gaps -> 8 nets unrouted; on J2 -> 3 unrouted. At 30x30 with this floorplan U2 and J2 must be passed between. Removing these needs a larger board or moving U2/J2 (not done: connectors fixed by owner).

## Trade-offs / not verified
- B uses more copper than A (GND 136 mm of traces, UART 28.5/25.5 mm vs 17.8/19.2 baseline, PWM_G 32 mm).
- GND return path, zone fill islands, +5V current (Power class routes at 0.4 mm), USB DP/DM matching not inspected.
- D1 MPN, LED current budget, UART contention still open (REVIEW.md TR03/TR04).
