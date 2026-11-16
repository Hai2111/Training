# PCB LAYOUT REVIEW — STM8 RGB USB-C V2 (2026-11-16)

> **SUBJECT: ACTUAL PCB PLACEMENT AND COPPER ROUTING**, not ten-trial planning. Source board is the legacy PCB on GitHub branch `experiments/ten-layout-trials-2026-11-16`. Findings are **source geometry inspection** with exact coordinates and per-net measurements; no claim of native KiCad DRC/ERC, board display, simulation, or manufacturability approval.

## 0. Source control / applicability

- Path: `stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb`; board blob `9872eabddd9b3852fbf3be43290a31557d9d7bbd`; 30×30mm, 2 layers.
- 24 footprints; 237 copper segments; 18 vias; 21 routed nets; B.Cu `/GND` zone defined but no cached filled polygons in the checked-in PCB.
- GitHub board: **32 segments below 0.2mm**; 10 two-segment, same-net/same-layer perpendicular corners. Current `.kicad_pro` global min track width is 0.2mm. 0.4mm Power netclass routing default is *not* automatically a hard min.
- **Owner-edited local board is newer/different**: recorded SHA256 raw `d6a43a2db978c0d4dca811e8ab9663bd8f70fb64bc210fa27f11c7e132039b31`, 237 segments each 0.2mm; slight segment endpoint differences. It is **not** the GitHub board reviewed here. Revalidate geometric evidence against that exact file before making layout edits.
- Coordinates below are KiCad board XY in mm. Static line/footprint intersections are not proof of copper shorts or DRC failures.

## 1. Executive verdict

**Layout status: REQUIRES REWORK / NATIVE DRC NOT RUN.** Main issues are cross-functional floorplan (RGB gate resistors and MOSFET output positions), F.Cu routes through the inter-pad region of SMD passive footprints, long USB/UART paths and layer changes, plus unverified +5V/GND integrity. The raw total of 363.8mm is NOT the sole objective. Prioritize connectivity, voltage-drop/current, return path, clearance, decoupling and functional escape before minimizing length.

## 2. Routing through passive body / inter-pad corridor (direct board-coordinate evidence)

| Ref | Footprint at (mm) | Trace crossing / nearest center | Source geometry | Assessment |
|---|---|---|---|---|
| **R3 0603** | `(15.50,17.00)`, 0° | `/UART_TX`, F.Cu, 0.20mm | vertical `x=15.5`, `y=16.274→17.3401`; crosses footprint center | **P1 owner geometry policy**: unrelated net between 0603 pads (`/+5V`, `/NRST`); reroute with pad escape rather than treating the resistor gap as a corridor |
| **R4 0603** | `(23.25,22.75)`, 0° | `/LED_B`, F.Cu, 0.20mm | vertical `x=23.25`, `y=22.3864→23.0638`; crosses footprint center | **P1**: an LED output net passes between R4's `/PWM_R` and `/GATE_R` pads; stronger placement-level symptom of remote Q3 |
| **R1 0603** | `(22.00,10.75)`, -90° | `/+5V`, F.Cu, 0.15mm | horizontal `y=10.576`, `x=19.9596→22.6177`; within 0.174mm of footprint center | **P1/P0 width on legacy**: power trace passes through resistor body corridor while under 0.2mm rule |
| **C5 0805** | `(18.50,11.00)`, -90° | `/CC2`, F.Cu | horizontal `y=11.1262`, `x=19.4094→18.3903`, within 0.126mm of center; adjacent 0.15mm segments | **P1**: CC net routes through VBUS bulk capacitor inter-pad region; audit clearance and give CC2 another escape |

**Important:** SMD body overlap is a geometric/component-servicing rule, not automatic KiCad DRC failure. A different-net copper trace in an inter-pad gap *can* be electrically legal when actual pad-to-track clearances permit. However, treating these narrow corridors as default routing channels is fragile and contrary to the intended human layout style. Validate with actual pad geometry and native DRC; don't declare a proven short based on centerline detection.

## 3. Placement assessment — exact functional blocks

| Block | Current placement evidence | Issue / routing consequence | Recommended next placement experiment |
|---|---|---|---|
| RGB gate G | `R5 (23,13.5,180°)` vs `Q2 (8,27.5,0°)`, pulldown `R8 (7,24,90°)` | `/GATE_G` 21.922mm / 2 vias; R5 series resistor is far from the MOSFET gate pad; R8 near Q2 | Move R5 into **Q2 gate/R8 group**, rotate to permit direct gate escape; move Q2 only if output G/J2 or GND loop improves |
| RGB gate B | `R6 (26.25,12,0°)` vs `Q3 (27,22,180°)`, pulldown `R9 (28,25.5,-90°)` | `/GATE_B` 14.586mm, 3 segments underwidth and 1 orthogonal corner; R6 far from Q3 gate | Place R6 next to Q3 gate with R9; optimize Q3 drain **jointly** with J2 B |
| RGB output B | Q3 `(27,22)` and J2 B pad ≈`(13,26)` | `/LED_B` 16.63mm; long route runs across RGB/PWM area and through R4 0603 corridor | Reposition Q3 with its resistors near J2 actual B pad *subject to courtyard, return and current* |
| RGB R/G | Q1 `(23.5,26)` to J2 R, Q2 `(8,27.5)` to J2 G | `/LED_R` 8.15mm/1via; `/LED_G` 6.91mm/1via; should not shorten G at cost of GND | Seek grouped Q placement by J2 physical R/G/B pins; keep paths meeting current rating |
| USB-UART | J1 `(21,3.65)` U2 `(10,15,180°)` U1 `(21,18,0°)` J4 `(2.7,14.2)` | `/USB_DP` 12.92/2via, `/USB_DM` 14.65/2via; TX 17.83mm and RX 19.17mm | Jointly test U2+C1+C2 location/rotation for **both USB and UART**, keep J1/J4 fixed |
| IC decoupling | U1 `(21,18)` C4 `(15.5,19.75)` C3 `(15.5,21.75)`; U2 `(10,15)` C2 `(15.5,15.25)` C1 `(6.75,21.25)` | VCAP/V3 routed short by wire length; verify actual pad-cap-ground loops | Move as IC groups only; never improve an unrelated corridor by scattering required bypass caps |
| Connectors/mechanics | J1 USB, J2 RGB, J3 SWIM, J4 UART fixed on 30×30mm outline | External connector clearance / SWIM adapter order not negotiable | Keep fixed, preserve J3 pad mapping and board outline |

## 4. Full routed-net inventory (all 21 nets)

**Measurements from source segment centerlines, approximate mm, not pad-to-pad loop impedance.** `N<0.2` is **the old committed PCB**. Elbows are two-segment 90° contacts, not automatically unlawful copper.

| Net | Length mm | Segments | Vias | N<0.2 | 90° elbows | Priority | Review |
|---|---:|---:|---:|---:|---:|---|---|
| /+5V | 60.00 | 32 | 3 | 5 | 1 | P0 | Host 5V/VBUS and RGB supply; validate copper bottlenecks, return and 27.05mm B.Cu occupancy |
| /GND | 112.50 | 72 | 0 | 6 | 4 | P0 | 104.14mm routed on F.Cu; B.Cu GND zone unfilled in source; inspect real return |
| /USB_DP | 12.92 | 9 | 2 | 2 | 0 | P1 | USB FS via transitions / GND reference |
| /USB_DM | 14.65 | 10 | 2 | 0 | 0 | P1 | USB FS pair near DP with asymmetric transitions |
| /V3 | 2.41 | 2 | 0 | 0 | 0 | P1 | CH340C V3 capacitor local, check loop and GND pad |
| /VCAP | 1.91 | 2 | 0 | 0 | 0 | P1 | STM8 VCAP C4 local; avoid collateral placement move |
| /LED_R | 8.15 | 7 | 1 | 2 | 1 | P1 | LED current, connector return, 1 via, right-angle elbow |
| /LED_G | 6.91 | 4 | 1 | 0 | 1 | P1 | Already reasonable length; current and via review |
| /LED_B | 16.63 | 12 | 0 | 0 | 1 | P1 | Q3 far from J2 pin B, trace crosses R4 footprint gap |
| /GATE_R | 4.31 | 4 | 0 | 0 | 0 | P2 | Baseline good; protect unless placement changes |
| /GATE_G | 21.92 | 8 | 2 | 0 | 0 | P1 | R5 far from Q2 gate, 2 vias |
| /GATE_B | 14.59 | 10 | 0 | 3 | 1 | P1 | R6 far from Q3 gate, perimeter detour/underwidth |
| /PWM_R | 5.04 | 2 | 0 | 0 | 0 | P2 | Confirm PA3 mapping, keep compact |
| /PWM_G | 1.59 | 2 | 0 | 0 | 0 | P2 | Already compact |
| /PWM_B | 11.98 | 9 | 2 | 0 | 0 | P1 | 2 vias; placement vs routing tradeoff |
| /UART_TX | 17.83 | 19 | 0 | 8 | 1 | P1 | Under R3 0603, 2×0.10mm legacy segments; congested |
| /UART_RX | 19.17 | 8 | 2 | 0 | 0 | P1 | 2 vias, CH340/STM8/J4 route topology |
| /CC1 | 2.33 | 2 | 0 | 0 | 0 | P2 | Short; preserve |
| /CC2 | 13.36 | 11 | 2 | 2 | 0 | P1 | Via-heavy versus CC1; passes through C5 gap |
| /NRST | 11.76 | 8 | 1 | 2 | 0 | P1 | U1 programming/reset R3/J3 connectivity and width |
| /SWIM | 3.81 | 4 | 0 | 2 | 0 | P1 | Programmer connection 1.27mm header and 0.15mm legacy width |

### Domain-first interpretation

- **Power/GND:** `/+5V` ≈60.0mm (≈27.05mm on B.Cu) with three vias; track width alone says nothing about maximum LED current. `/GND` ≈112.5mm (≈104.14mm on F.Cu) with no dedicated GND vias; through-hole GND pads may bridge layers. Refill zone and inspect plane continuity, signal return and connected copper islands; do not declare it floating solely because `0` standalone ground vias.
- **USB:** DP and DM each use 2 vias; despite different lengths this is USB Full-Speed and blanket USB High-Speed skew/impedance targets are inappropriate. Focus on reference continuity at both layer changes and no unnecessary detour. Inspect A6/B6 and A7/B7 polarity via pad/net mapping.
- **Load/drive:** Q3 position, R5/R6 source-to-gate series-R function and unexpected LED_B passage under R4 justify revisiting floorplan. R4->Q1 `/GATE_R` and PWM_G/CC1 are useful baselines to preserve unless cross-domain tradeoff improves.
- **UART/other:** `/UART_TX` is 19 routed segments, eight underwidth in legacy, including two 0.10mm. A zero-via route isn't automatically best if it zigzags through tight passive inter-pad space. Check CH340/J4 driver contention as a system issue.

## 5. 90° policy evidence by net

Count by net on GitHub PCB: `/GND` 4, `/+5V` 1, `/GATE_B` 1, `/UART_TX` 1, `/LED_R` 1, `/LED_G` 1, `/LED_B` 1 = **10**. The checker `routing/geometry_gate.py` can report coordinates. This is a user project routing style constraint, **not** a universal PCB physical/DRC prohibition. A near-pad connection or T junction must be reviewed contextually, not blindly altered into more length/vias.

## 6. Repair order — avoid one-net optimization

1. **P0 identity/validation:** reconcile owner PCB SHA with GitHub before any edit; KiCad native DRC+ERC+parity on exact baseline with refill; capture violations and images. No overwrites.
2. **P0 electrical:** establish USB available power, peak RGB load/current budget, VBUS fault path and D1 exact MPN/polarity/ESD return; compute current density/voltage drop (not a visual guess).
3. **P1 floorplan:** place Q1-Q3 relative to actual J2 pin order *with* gate-series and pulldown groups. Repair R5/Q2 and R6/Q3, plus LED_B; reserve B.Cu GND reference and USB corridor in the same loop.
4. **P1 remove undesirable passive-gap routes** at R3, R4, R1, C5, while keeping legal pad-to-pad escape and respecting track width; don't route around a body if doing so compromises USB reference or power.
5. **P1 USB/UART joint placement:** rotate/move U2 with C1/C2 coherently and evaluate USB, UART, CC2, power, GND and J4. If needed rip up connected affected tracks on a copy, never change unrelated tracks without reporting.
6. **P1 geometry and regressions:** eliminate actual 90° elbows under owner style policy and all underwidth tracks; run KiCad DRC after zone refill, inspect courtyard/solder mask, compare all 21 net metrics.
7. **Acceptance:** native DRC/ERC/parity, zero new opens/shorts, load/thermal/return inspection, pad mapping, revisions and chosen tradeoffs documented. A good weighted score cannot override these gates.

## 7. What this document DOES NOT claim

- It does **not** review the bytes of the newer owner local PCB, because that board is absent from the current branch; the edited 0.2mm traces may already resolve width findings.
- It does **not** prove a short, clearance error, thermal failure, EMI/USB malfunction or successful production DRC from these simple static intersections.
- It does **not** show 10 completed placement/routing candidates; see `routing/10_trial_matrix.md` only for experimental hypotheses.

## 8. Evidence links / test

- Actual board: `stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb` (SHA above).
- Geometry detection: `routing/geometry_gate.py` (synthetic CI tests 5/5 PASS in https://github.com/Hai2111/Training/actions/runs/43840322689).
- Prior independent legacy review: root `REVIEW.md`; source mismatch: `routing/baseline_upload_2026-11-15.json`.
- **Disposition:** `STATIC_LAYOUT_REVIEW_COMPLETE`; `NATIVE_DRC_NOT_RUN`; `OWNER_LOCAL_BOARD_NOT_INSPECTED`; `RELEASE_BLOCKED`.
