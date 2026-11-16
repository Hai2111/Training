# Ten whole-board placement/routing trials — STM8 RGB USB-C V2

**STATUS: DEFINED — NOT PHYSICALLY ROUTED OR NATIVE-DRC-VERIFIED.** This is an executable experiment specification, not 10 successful board outputs.

Target: stm8_rgb_usb_c_v2, 30×30mm, 2 layers, 24 footprints. Connector anchors J1/J2/J3/J4 fixed.

## Source identity blocker

- Current GitHub board blob SHA: 9872eabddd9b3852fbf3be43290a31557d9d7bbd.
- Later owner-edited PCB SHA256 (raw): d6a43a2db978c0d4dca811e8ab9663bd8f70fb64bc210fa27f11c7e132039b31.
- GitHub board 32 underwidth segments (<0.2mm) versus owner-edited file 0. Do NOT silently overwrite the owner's board or compare different baselines.
- Baseline B00: 24 footprints, 237 segments, 18 vias, 21 routed nets, 10 orthogonal two-segment elbows; native ERC/DRC not run.
- Use routing/geometry_gate.py for strict policy detection. This is *not* KiCad DRC or zone-fill analysis.

## All 21 nets (every trial must score every group, not just its theme)

| Domain | Nets | Safety/performance constraints |
|---|---|---|
| Power/return | /+5V, /GND | Voltage drop/current budget and continuous GND return |
| USB PHY | /USB_DP, /USB_DM | CH340C Full Speed; data pair and reference |
| Local IC power | /VCAP, /V3 | IC pad-cap-return inductance |
| RGB outputs | /LED_R, /LED_G, /LED_B | Current capacity and connector ordering |
| Gate paths | /GATE_R, /GATE_G, /GATE_B | Own MOSFET gate resistor locality and pulldown |
| PWM | /PWM_R, /PWM_G, /PWM_B | MCU PWM mapping including PA3 red |
| UART | /UART_TX, /UART_RX | CH340/J4 contention and escape |
| CC config | /CC1, /CC2 | 5.1k pull-downs and USB-C connector escape |
| Debug/reset | /NRST, /SWIM | Programming connector and reset integrity |

## Ten alternatives PLUS baseline (B00 is not counted among 10)

| Trial | Distinct search hypothesis | Placement strategy | Routing and risk review |
|---|---|---|---|
| T01 | Gate-satellite repair | Keep Q1-Q3; move R5+R8 to Q2 gate and R6+R9 to Q3 gate | Reroute gate/PWM, inspect remaining long LED_B and GND |
| T02 | RGB output-first | Q1-Q3+satellites aligned with actual J2 R/G/B output pads | Reroute LED/GATE/PWM; check current and ground return |
| T03 | RGB input-first counterexample | Move Q groups nearer U1 PWM source, keeping J2 fixed | Evaluate short PWM versus longer LED/power loops |
| T04 | USB PHY-first | Move/rotate U2+C1+C2 as a coherent group | Reroute USB/UART/CC; protect FS USB reference |
| T05 | UART-first counterexample | Move U2+C1+C2 toward U1 and J4 | Check UART gain against USB routing/reference regression |
| T06 | USB-C edge management | Relocate CC2 R2 plus validated D1/C5 positions | Route CC, USB, VBUS; no release with unknown D1 MPN |
| T07 | GND-reference-first | Reserve continuous B.Cu reference; reposition movable islands | Reroute signals cutting return; inspect connected zone islands |
| T08 | Power/LED-current-first | Group Q/LED output for effective copper and thermal path | Evaluate current bottlenecks, voltage drop, GND and USB |
| T09 | Joint RGB+USB | Move Q groups+satellites and U2+C1+C2, hold U1+C3+C4 | Full affected-net reroute, global congestion and return analysis |
| T10 | Global floorplan challenge | Allow U1+C3+C4, U2+C1+C2, Q groups to change together | Full routing and DRC; connector J1-J4 still fixed |

Each hypothesis biases candidate generation only. ALL 21 nets, mechanical constraints, power, reference GND, ERC/DRC, placement/legal geometry and manufacturability must be evaluated in each trial. Reject a variant that improves one net but degrades a more critical domain.

## Hard gates, before weighted/Pareto ranking

1. Record exact PCB/SCH/PRO SHA256; reject unexpected owner input edits. Each trial is a new sandbox copy.
2. Preserve netlist, pads, footprints, board outline, stackup and locked J1/J2/J3/J4 position/orientation/pin order.
3. Preserve schematic parity and route completeness: no shorts/opens/new unconnected items; native KiCad ERC/DRC --refill-zones --schematic-parity --severity-all --all-track-errors.
4. Enforce min track width 0.2 mm for this project unless owner/fab formally changes rule. No 90-degree trace bends per owner preference.
5. Check GND plane connectivity/USB reference, ESD return, actual power/LED current capacity, local bypass loops, PCB courtyards.
6. D1 exact part and VBUS fault/current budget unknown: candidate may be TRIAL but cannot be manufacturing-release PASS.
7. No valid native DRC result means UNVERIFIED (never PASS). Avoid any auto-merge to main, Gerbers or release.

## Metrics for every candidate

Record unchanged-source SHA, all 21 per-net lengths/vias/min widths, unrouted count, DRC delta by type, orthogonal bend count, courtyard overlap, GND zone islands/cuts and return continuity, USB pair/via reference, +5V/LED neck width and current assumptions, gate-R to own Q gate-pad distance, V3/VCAP bypass loops, UART/CC escape, footprints moved/rotated, before/after renders, and risk decisions. Compare nondominated verified candidates first, only then score. Do not let a small total length hide a critical risk.

## Execution sequence

1. Reconcile owner PCB vs GitHub SHA and copy exact project including .kicad_pcb/.kicad_pro/.kicad_sch/local symbol tables.
2. Run native baseline ERC, KiCad DRC with zone refill/parity and geometry_gate; record failures.
3. T01..T10 independently: generate legal pad-aware group placement, remove stale copper for affected nets, route affected networks (or all in T10), refill GND, run native KiCad DRC and geometry gate.
4. Save ten candidates plus all failure examples; if impossible route, log blocking pad/keepout and feed into placement rather than repeat same routing.
5. Reject any safety/electrical/parity regression, even if its trace length/via count is shorter. No unchanged protected tracks may be silently rewritten.

## Current capability disclaimer

The chat runtime has no installed KiCad pcbnew/kicad-cli, and the last locally owner-edited PCB isn't accessible as a current project file. Repository Freerouting bridge has not passed end-to-end execution. Therefore the 10 variants are a repeatable experiment matrix, NOT ten completed routed PCB files. No fabricated DRC pass/visual results.
