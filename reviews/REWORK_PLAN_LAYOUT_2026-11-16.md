# Concrete PCB Rework Proposal — STM8 RGB USB-C V2
> **CORRECTION 2026-11-16 — PREVIOUS RGB TARGET XY INVALID:** A courtyard-aware review of the real J2 footprint determined J2 world `F.CrtYd` spans x=10.55..21.45, y=22.70..28.20mm. Earlier tentative Q2/Q3 target centers around x10.5..12.5, y23..28 would collide with J2; **DO NOT USE** those target rectangles. Use the revised candidate PCB placements in `routing/candidates/T01_Q2_locked` and `T02_RGB_grouped` plus `reviews/REVIEW_LAYOUT_VISUAL_TRIALS_2026-11-16.md`. These also remain placement-only and unverified by native KiCad.

Status: **PROPOSAL / NOT ROUTED / NATIVE DRC NOT RUN**. This does not edit the .kicad_pcb file.
Source review: `reviews/REVIEW_LAYOUT_PCB_2026-11-16.md`.
Source PCB blob: `9872eabddd9b3852fbf3be43290a31557d9d7bbd`.
The later owner-edited PCB is a different baseline (all 237 traces widened to 0.2mm); synchronize hashes before any implementation.

## Engineering principle
Optimize the complete functional chain and the other nets, never a single net in isolation.
Moving R5 toward Q2 may shorten `/GATE_G` (baseline 21.92mm/2 vias) but lengthen `/PWM_G` (baseline 1.59mm). This alone is NOT evidence of a better total layout. Reposition Q2 with its resistor/pulldown and J2 G output in mind.
Similarly, moving Q3 toward J2 B reduces `/LED_B` (16.63mm), but may lengthen `/PWM_B` (11.98mm) and affect GND/power. Tradeoffs are part of the score.

## Mechanical constraints and first protected group
- Freeze 30×30mm outline, J1/J2/J3/J4 XY + orientation + pin order.
- Preserve U1+C3+C4, Q1+R4+R7, R1/CC1 on first placement trial until route evidence indicates they block better solutions.
- The 0.2mm global minimum width in .kicad_pro is hard, but LED/VBUS power may require wider copper after current-budget calculation.
- No unnecessary routing through 0603/0805 inter-pad gaps. User style policy rejects 90-degree two-segment elbows; corner style alone does NOT substitute for SI/DRC.

## Proposed staged search (NOT approved final coordinates)

| Stage | Group | Starting XY mm | First candidate search region | Expected benefit | Important downside / test |
|---|---|---|---|---|---|
| 1 | Q2 + R5 + R8 | Q2 (8,27.5), R5 (23,13.5), R8 (7,24) | Q2 center around x10.5–12.5, y22.5–24.0; place R5 at Q2 gate, R8 adjacent ground | reduce entire U1→R5→Q2→J2 G travel rather than shorten GATE_G alone | J2 courtyard, C3/C4, routing PWM_G from U1, GND |
| 1 | Q3 + R6 + R9 | Q3 (27,22), R6 (26.25,12), R9 (28,25.5) | Q3 near x10.5–12.5, y26.5–28; R6/R9 near Q3 gate where legal | remove LED_B long path and R4 inter-pad crossing | J2 mechanical body, Q2 spacing, LED/G gate access |
| 1 | Q1 + R4 + R7 | Q1 (23.5,26) | keep initially | preserve already short GATE_R 4.31mm | may move later only when full routing proves benefit |
| 2 | U2 + C1 + C2 | U2 (10,15) | explore U2 center x11.5–13.5, y11.5–14.0, orientation 180 first; move C1/C2 to correct U2 VCC/V3 pads | co-reduce CH340→J1 USB and CH340→U1 UART | U2 SOIC16 courtyard with R2/C5/R3, J4 UART distance, GND |
| 2 | R2 CC2 / C5 / D1 | R2 (16.5,10.75), C5 (18.5,11), D1 (23.5,10) | R2 near x18.0–19.5, y9.0–10.5 if connector keepout allows; C5/D1 only change with VBUS/ESD evidence | avoid C5 inter-pad CC2; reduce CC2 13.36mm/2vias | do not break USB ESD pulse return, protection or power return |
| 3 | Power/GND topology | J1, C5, U2, U1, J2 loads | route VBUS split branches and a protected B.Cu GND reference | eliminate current/return bottlenecks | cannot size copper without max RGB LED current |

**Placement search rectangles are hypotheses, NOT final legal XY.** Before accepting coordinates compute footprint courtyard overlap, pad-to-trace clearance, connector plug space, J2 housing, and all net escape corridors.

## Routing repair schedule
1. Verify local owner PCB hash, copied project, and native baseline DRC/ERC with zone refill, parity, all track errors. Don't change baseline.
2. Lock mechanical/decoupling constraints. Perform grouped RGB placement (Q2/Q3 + resistors) and remove only stale impacted tracks.
3. Route all RGB chains: `/PWM_R/G/B`, `/GATE_R/G/B`, `/LED_R/G/B`, GND local returns. Gate series R near corresponding MOSFET gate. No power path shortcuts through passive pad gaps.
4. Relocate U2 with C1/C2 if this helps USB + UART together; route `/USB_DP`, `/USB_DM`, `/UART_TX`, `/UART_RX` using a GND reference strategy (USB Full Speed, no unjustified High-Speed length matching).
5. Clean CC2 around C5 and review +5V path near R1; UART_TX under R3 and LED_B under R4 should disappear as a consequence of corridor repair, not as a standalone single-net detour.
6. Refill B.Cu GND, inspect islands and return transfers, add stitching vias only where needed. Check current-specific +5V/LED widths and via capacities.
7. Reevaluate **ALL 21 routed nets** and native DRC/ERC/parity after every candidate; compare against the exact same source baseline.

## Testable target metrics (goals, NOT results)
- 0 unauthorized connector moves, 0 footprint/pad/net-map changes, 0 unconnected/shorts, 0 unapproved 90° elbows.
- 0 segments below global 0.2mm min; 0 native DRC/ERC/parity hard errors. No DRC run = UNVERIFIED.
- `GATE_G` 21.92mm + 2 vias -> candidate target gate-resistor-to-gate route <4mm, ideally 0 vias, **while recording PWM_G change**.
- `GATE_B` 14.59mm -> candidate gate-to-resistor distance <4mm, without creating PWM_B/return degradation.
- `LED_B` 16.63mm -> aim <6mm via J2 B positioning **only if current loop / GND reference stays healthy**.
- `USB_DP/DM` baseline 2 vias each -> reduce transitions where possible with good contiguous reference; no via-count target override.
- `CC2` 13.36mm/2 vias -> aim under 8mm / preferably 0 vias if legal, without affecting USB/5V/ESD.
- `/V3` and `/VCAP` local loops protected; power/LED current path must be reviewed using specified load and copper weight.
- Compare whole-board total length, via count, bends, placement changes, GND continuity, USB reference, estimated +5V loss, RGB loop lengths, and connector clearance.

## Hard blockers before declaring a better PCB
- The owner local board differs from GitHub: input source not yet reconciled.
- No native KiCad ERC/DRC/schematic parity results or filled zone connectivity in repository.
- Unknown external RGB load and USB source current budget, D1 TVS exact MPN/polarity; cannot sign off power layout for manufacturing.
- Proposed coordinates require KiCad courtyard/route feasibility verification, so do not present them as a completed layout.
