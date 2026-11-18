# V6 placement and routing candidate — 500 mA USB total

Open `stm8_rgb_usb_c_v2.kicad_pro` in this directory. This is an isolated candidate; the PCB and schematic in `stm8_rgb_usb_c_v2/` are unchanged.

**Layout review status: REJECTED (2026-11-17).** A later same-layer body-corridor inspection found unrelated-net tracks between the pads of C2 (`/UART_TX`), C4 (`/UART_RX`), R2 (`/+5V`), R4 (`/PWM_G`), R6 (`/UART_RX`) and R8 (`/PWM_G`). The DRC-clean result below does not make this routing acceptable. Do not promote or manufacture this candidate. The footprint body/courtyard geometry and solder-mask slivers require visual confirmation; the listed crossings are derived from pad-center corridors on F.Cu.

The findings are now visually confirmed in `visual_review/README.md`, with a full-board map, three functional-region maps, six tight evidence crops and a KiCad 3D top view. These images show component references, F.Fab bodies, pads, vias, copper layers and net names together.

## Provenance

- Baseline: Training `3801591`, PCB SHA256 `f60b1aa4d082caaa8645a32b0f96bd11d63084f78e21b558d8fe911a13bf38ad`.
- Candidate PCB SHA256 `eb1739ebcab5500f8df73badab92e9df26c4da921cf86fabcc4588de8f8f287f`; `intent_500mA.json` SHA256 `f87aa1689106e518cca6a3b4ffdea4a0aa5319b690c8f40ea3feaa91c5bbe5f7`.
- Canonical LayoutRule pinned commit `6fec72f5efda069975bf50e7b56559aaa2f92e8c`. The optional geometry audit came from **unapproved** LayoutRule proposal `1a401b44abd565bbfbb19324df28843c1a7fb66e`; its thresholds are advisory.
- KiCad 10.0.4; Freerouting 2.5.0. `placement.dsn` → `front_only.ses` → `finishing.dsn` → `finishing.ses` records the routing experiment. Local GND stitching, width correction and a clearance correction were made after SES import.

## Changed geometry

All old copper was removed on a copy. R3, R5, R6, R8, R9, Q3 and C1 were moved. J1–J4 and all pad net assignments are unchanged (`compare.json`). Eighteen 0.6/0.3 mm GND vias connect SMD ground pads to the filled B.Cu plane. One 0.6/0.3 mm via carries `/NRST`. The Power and LED_Load net classes in this candidate specify 0.5 and 0.3 mm respectively; local `/+5V` segments neck down to 0.3 mm. Widths assume **500 mA maximum for the whole USB-powered circuit**, as stated by the owner. The individual LED currents and simultaneous load split remain unmeasured.

| Net | Baseline F.Cu / B.Cu, vias | Candidate F.Cu / B.Cu, vias | Candidate minimum width |
|---|---:|---:|---:|
| `/GND` | 104.38 / 8.36 mm, 0 GND vias | 16.95 / 0 mm, 18 GND vias | 0.2 mm short local stubs to plane |
| `/+5V` | 32.93 / 27.05 mm, 3 | 90.51 / 0 mm, 0 | 0.3 mm |
| `/LED_R` | 1.94 / 6.28 mm, 1 | 7.64 / 0 mm, 0 | 0.3 mm |
| `/LED_G` | 4.10 / 2.81 mm, 1 | 6.97 / 0 mm, 0 | 0.3 mm |
| `/LED_B` | 16.79 / 0 mm, 0 | 6.06 / 0 mm, 0 | 0.3 mm |
| `/USB_DP` | 6.18 / 6.74 mm, 2 | 18.71 / 0 mm, 0 | 0.2 mm |
| `/USB_DM` | 5.15 / 9.50 mm, 2 | 21.23 / 0 mm, 0 | 0.2 mm |
| `/NRST` | 4.19 / 7.57 mm, 1 | 9.33 / 6.59 mm, 1 | 0.2 mm |

Non-GND B.Cu routing fell from 97.8 mm across 11 runs to 6.59 mm in one run. The saved B.Cu GND fill has one connected island. R5.2→Q2.1 is 2.56 mm, R6.2→Q3.1 is 1.53 mm, and Q3.3→J2.4 is 5.62 mm.

## Checks and remaining work

- `drc_saved.json`: 0 errors, 0 unconnected, 0 schematic parity errors; 2 pre-existing J1 silkscreen/board-edge warnings. Native ERC: 0 violations (`erc.json`). Static gate passes (`static_gate.json`).
- Advisory `layout_audit.json`: 16 PASS, 9 NEEDS_REVIEW, 0 FAIL. Power and LED widths pass the 500 mA intent; GND zone is continuous. The three decoupling supply-side distances are 2.26–2.38 mm against the proposal's 2 mm target, while their GND vias are within 0.85–0.95 mm. The three MOSFET drains are 5.62–6.57 mm from J2 against a proposed 5 mm target. USB length difference is 2.53 mm against a proposed 2 mm target.
- The remaining `/NRST` B.Cu run is 6.59 mm, above the proposed 5 mm reference-slot target. An attempted 1.93 mm via relocation caused KiCad clearance/crossing errors and was rejected; the DRC-clean route was retained. This exception needs manual rerouting or explicit acceptance before promoting the candidate.
- Power topology and USB pair geometry need visual/manual review. D1 MPN/polarity, LED current split and firmware pin mapping are not verified. This candidate is **not released for manufacture**.

The original PCB stays in place for comparison. Promote this file to the main project only after the remaining layout and electrical review is resolved.
