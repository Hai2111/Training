# Visual layout review — actual KiCad placement candidates

> Two actual KiCad `.kicad_pcb` **PLACEMENT-ONLY** files generated. These candidates intentionally contain **zero track segments and zero vias**; all old routing was removed from candidate copies, not the owner/source board. No KiCad native DRC, ERC, schematic parity, net completion, GND fill or current/thermal validation. They are NOT optimized routed PCBs.

## Important correction to previous proposed RGB positions

J2 (JST PH 1x04, at 19,26,180°) courtyard derived from its `F.CrtYd` has world bounding box **x=10.55..21.45 mm, y=22.70..28.20 mm**. Earlier suggested Q2/Q3 centers at ~11–12 mm, y23–28 would place their courtyard within J2 courtyard and are **INVALID** as direct layout placements. Do not implement those coordinates. This is a corrected geometry-first review, not a claim of KiCad DRC pass.

## Source and invariants

- GitHub PCB blob SHA `9872eabddd9b3852fbf3be43290a31557d9d7bbd`, 24 footprints, 237 segments, 18 vias; original board remains unchanged.
- The user's later local edit (237 traces all 0.20mm) is not in this GitHub revision and may be more current. Reconcile SHA before replacing any local file.
- 24 footprints and every pad-net mapping retained; J1, J2, J3, J4, U1, U2, Q1, VCAP/V3 bypass group positions held fixed.
- For each candidate, a conservative axis-aligned bounding rectangle derived from actual KiCad courtyard primitives was transformed with footprint angle and compared across every pair of 24 footprints. **No geometric courtyard overlaps** were found. This is a *static check*, NOT native KiCad DRC or connector-assembly margin approval.

## Candidate 01 — Q2 fixed, Q3 moves

PCB: `routing/candidates/T01_Q2_locked/stm8_rgb_usb_c_v2.kicad_pcb`.

| Ref | Original XY / angle | Trial XY / angle |
|---|---|---|
| Q3 | (27,22) 180° | (8,23.9) 0° |
| R6 | (26.25,12) 0° | (4,23) 0° |
| R9 | (28,25.5) -90° | (4,24.8) 0° |
| R8 | (7,24) 90° | (4,29) 0° |

Q2 kept at (8,27.5). T01 has **0 courtyard overlaps** by static check, but only approx **0.20 mm** vertical courtyard gap between Q2 and relocated Q3 (and 0.22mm clearance from C1 to Q3). These narrow buffers deserve assembly/courtyard verification even if technically nonoverlapping.

## Candidate 02 — Group gate resistors and both RGB transistors

PCB: `routing/candidates/T02_RGB_grouped/stm8_rgb_usb_c_v2.kicad_pcb`.

| Ref | Original XY / angle | Trial XY / angle |
|---|---|---|
| Q2 | (8,27.5) 0° | (8.3,23.75) 0° |
| R5 | (23,13.5) 180° | (4.2,23) 0° |
| R8 | (7,24) 90° | (4.4,24.8) 180° |
| Q3 | (27,22) 180° | (8,28) 0° |
| R6 | (26.25,12) 0° | (4.1,26.55) 0° |
| R9 | (28,25.5) -90° | (3.9,28.7) 180° |

Conservative global courtyard bbox check: zero overlaps; PCB border contained. **Not a claim** that power/GND, pad clearance or routing escape is valid.

## Per-net straight-airwire minimum spanning tree lower bounds (mm)

| Net | Baseline | Trial 01 | Trial 02 |
|---|---:|---:|---:|
| PWM_G | 1.58 | 1.58 | 21.97 |
| GATE_G | 20.66 | 24.56 | 4.16 |
| LED_G | 6.25 | 6.25 | 6.19 |
| PWM_B | 7.91 | 16.93 | 18.78 |
| GATE_B | 12.71 | 4.68 | 4.35 |
| LED_B | 13.66 | 4.57 | 4.53 |
| **Sum only these six nets** | **62.77** | **58.57 (-6.7%)** | **59.98 (-4.4%)** |

These are **straight-line pad-to-pad MST bounds**, not actual routed copper. They do not account for pad escapes, USB/power/GND, via/clearance, return, corridor congestion or any electrical tradeoff. T01 retains a long GATE_G; T02 moves that long segment before series resistor but creates a long PWM_G. Neither is a validated winner.

## Next check

1. Prepare project companion schematic and settings from original project by running `python routing/candidates/prepare_project.py` in an experimental clone. This copies missing files only, never overwrites modified files or candidate PCBs.
2. Open candidate projects in KiCad 10 and verify native courtyard with 3D/footprint. Run placement-only DRC to inspect mechanical issues, expected intentional unrouted nets; status is NOT PASS.
3. Route impacted nets *and all required remaining nets* with minimum 0.2mm, continuous ground reference, appropriate USB FS routing, power budget and local bypass. Review R3/R4/C5/R1 through-passive corridors.
4. Re-run all-net DRC/parity/return-current and compare 21 nets before picking a candidate. A route length improvement is not sufficient.

**Priority recommendation:** test T01 routing first because fewer components were moved and its six-net MST bound is slightly lower; use T02 as a counterexample and possible better gate-noise topology. Do **not** promote either to main without evidence.
