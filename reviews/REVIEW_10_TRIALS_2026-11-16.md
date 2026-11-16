# REVIEW — 10 Layout Trial Programme (2026-11-16)

> **STATUS: EXPERIMENT DESIGN + STATIC AUDIT.** No ten KiCad routed candidates have been produced, no native KiCad ERC/DRC/parity report exists for this trial programme, no placement winner can be asserted.
> **Scope:** `Hai2111/Training` → `stm8_rgb_usb_c_v2`. All proposed changes belong to branch `experiments/ten-layout-trials-2026-11-16`; `main` PCB is not modified.

## 1. Evidence and source revision

| Item | Result | Confidence |
|---|---|---|
| GitHub PCB blob | `9872eabddd9b3852fbf3be43290a31557d9d7bbd` | directly fetched |
| PCB on GitHub | 30×30 mm; 2 copper layers; 24 footprints; 237 routed segments; 18 vias; 21 nets carrying segments | direct text-board audit |
| Widths on GitHub PCB | 205×0.20 mm, 30×0.15 mm, 2×0.10 mm; 32 under 0.20-mm project minimum | direct static audit |
| 90-degree two-segment elbows | 10 same-net, same-layer shared endpoints | static geometry audit; NOT pad-aware DRC |
| Recent local owner board | raw SHA256 `d6a43a2db978c0d4dca811e8ab9663bd8f70fb64bc210fa27f11c7e132039b31`; 237×0.20mm segments | recorded in `routing/baseline_upload_2026-11-15.json` |
| Native ERC / DRC / schematic parity | **NOT RUN** on currently selected revision | blocked |
| GND zone | B.Cu `/GND` zone definition; connectivity/refill NOT checked | static board only |
| Test workflow | Geometry unit tests **5/5 passed** in GitHub Actions run `43840322689`; static width and new geometry gates FAIL on old committed board as expected | CI run log |

Reference baseline review: `REVIEW.md` is for the *older GitHub board*, not the locally modified PCB. A user-edited version must be reconciled by SHA before physical experiments. Do not overwrite it.

## 2. Entire-net audit (not one-net optimization)

| Domain | Nets | Review emphasis |
|---|---|---|
| Power and return | `/+5V`, `/GND` | voltage drop, return/zone integrity, current & thermal |
| USB PHY | `/USB_DP`, `/USB_DM` | Full-Speed D± route, reference & layer changes |
| IC local power | `/V3`, `/VCAP` | actual pin-cap-return loop |
| RGB output | `/LED_R`, `/LED_G`, `/LED_B` | real connector pin order, MOSFET current loop |
| MOSFET gate | `/GATE_R`, `/GATE_G`, `/GATE_B` | series gate resistor near its own Q gate |
| PWM | `/PWM_R`, `/PWM_G`, `/PWM_B` | STM8 pin mapping and route congestion |
| UART | `/UART_TX`, `/UART_RX` | U1/U2/J4 connectivity and contention |
| Type-C CC | `/CC1`, `/CC2` | resistor placement and connector escape |
| Programming/reset | `/SWIM`, `/NRST` | J3 pin/order, reliable debug |

All **21 routed nets** must be evaluated on each of the 10 variants. Ground and VBUS are not optional because a shorter signal net can create a worse return or supply path.

## 3. Findings, severity and disposition

| ID | Priority | Finding | Action / acceptance |
|---|---|---|---|
| R10-01 | **P0** | Local owner PCB differs from committed file | obtain exact local revision + SCH/PRO and freeze hashes before 10 trial run |
| R10-02 | **P0** | Native KiCad ERC/DRC/parity not available | run on exact baseline/candidates; NEVER mark PASS without logs |
| R10-03 | **P0** | GitHub baseline has 32 underwidth traces | fix on candidate or use owner's newer corrected revision after hash check |
| R10-04 | **P1 policy** | 10 detected orthogonal elbows on legacy GitHub PCB | newly added `routing/geometry_gate.py` enforces owner's no-90° design preference; review pad junctions/complex T intersections separately |
| R10-05 | **P1** | `/GATE_G` 21.92mm/2 vias, `/GATE_B` 14.59mm | try near-gate series R placement, compare full gate/PWM/output loop |
| R10-06 | **P1** | `/LED_B` 16.63mm against J2 left-most B pad | compare RGB output-first placement; verify power/copper current |
| R10-07 | **P1** | `/USB_DP` 12.92mm/2 vias; `/USB_DM` 14.65mm/2 vias | test U2+C1+C2 placement and reference, not via count alone |
| R10-08 | **P1** | B.Cu `/GND` zone not natively refilled/checked | refill and inspect actual connected islands, PTH return, USB ground |
| R10-09 | **P0 release** | D1 TVS MPN unknown, VBUS/LED current budget undefined | check part/polarity, load/current, adapter/firmware before board release |
| R10-10 | **P1 tooling** | Freerouting bridge not yet proven end-to-end; current CI only static | run smoke test KiCad 10 DSN/SES and native DRC, save engine/version logs |

90° here is a user-defined geometry preference/gate, not a claim that right-angle PCB bends automatically fail universal manufacturing DRC or necessarily cause SI failure.

## 4. Ten trials: reviewed hypotheses, NOT completed PCB files

| Trial | Bias | Status |
|---|---|---|
| T01 | Repair gate resistor satellites | **NOT RUN** |
| T02 | RGB output/connector-first | **NOT RUN** |
| T03 | RGB input/PWM-first counterexample | **NOT RUN** |
| T04 | USB CH340 placement-first | **NOT RUN** |
| T05 | UART placement-first counterexample | **NOT RUN** |
| T06 | USB-C CC/VBUS edge optimization | **NOT RUN** |
| T07 | GND reference-first floorplan | **NOT RUN** |
| T08 | Power/LED-current-first floorplan | **NOT RUN** |
| T09 | Joint RGB+USB placement | **NOT RUN** |
| T10 | Global constrained floorplan | **NOT RUN** |

Trial specification and acceptance gates: `routing/10_trial_matrix.md`. Do not rank these by promise; preserve all failures as negative training evidence.

## 5. Current tool validation

- Committed in experiment branch: `routing/geometry_gate.py`, `routing/test_geometry_gate.py`, `routing/10_trial_matrix.md`, plus CI workflow update.
- GitHub Actions run: https://github.com/Hai2111/Training/actions/runs/43840322689
- The five synthetic geometry unit tests succeeded; old GitHub board fails both existing width static gate and new geometry gate (expected legacy regression detection, not evidence of new PCB completion).
- The rule evaluates two-segment, same-layer 90° elbows. T-junctions and multi-segment endpoints require review and are not automatically labelled a forbidden turn. It does not read footprint pad shapes or replace DRC.

## 6. Resume and definition of done

1. Reconcile exact owner PCB revision. Freeze PCB/SCH/PRO + local libraries to a named snapshot before editing.
2. Run KiCad native baseline ERC, DRC with refill, schematic parity and all track errors; capture build/tool versions.
3. Generate 10 legal placements in isolated directories and route affected/all nets; each with PCB, placement-diff, native reports, 21-net metrics, images, topology/return review.
4. Reject failures on electrical, DRC, physical/mechanical, width or owner routing geometry rules before any score aggregation.
5. Only after native validation compare Pareto-optimal trials and name a winner with documented trade-offs. Do not merge trials to `main` without owner review.

**Latest result**: review file and test tools are now present; **ten routed variants remain pending**, as does verified native DRC. Main branch remains untouched.
