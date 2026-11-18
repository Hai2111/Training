# STM8 RGB USB-C V2 — independent check and next steps (Claude, 2026-11-17)

Input: `stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb`, SHA256 `f60b1aa4d082caaa8645a32b0f96bd11d63084f78e21b558d8fe911a13bf38ad` (Training commit "Repair scoped STM8 copper clearances…"). Nothing in the KiCad project was modified by this review. Files here are a report, not an approved rule or a routed candidate.

Tooling: `tools/layout_audit.py` from LayoutRule PR #3 (branch `proposal/agent-layout-playbook`, commit `1a401b4`, **PROPOSED, not owner-approved**), run with `layout_intent_scenario.json`; full output in `layout_audit.json`. The audit is geometry only.

## 1. Codex's report: confirmed
- PCB SHA matches the review. 24 footprints, 237 segments, 18 vias, all tracks 0.2 mm.
- `reviews/evidence/2026-11-17-layout/drc.json` (KiCad 10.0.4): 8 clearance errors, 2 silk-edge warnings, 0 unconnected, 0 parity. All 8 errors are `/UART_TX` against `/+5V` (R3 pad 1, and the +5V via at 11.20/16.35 next to U2 pin 3).
- The status `DRC_FAIL / RELEASE_BLOCKED` is correct.

## 2. What the clearance repair does not touch (functional problems)
These matter more than the 8 clearance errors. Fixing clearances on this routing will give a board that passes DRC and still has a poor power and ground system.

| # | Finding | Measured | Rule |
|---|---|---|---|
| F-A | **`/GND` has 0 vias.** The B.Cu GND zone is reached only through 3 through-hole pads (J1 shield, J3.4, J4.1). All 20 SMD GND pads (U1.7, U2.1, Q1–Q3 sources, C1–C5, D1, R1/R2/R7–R9, J1 A1/A12/B1/B12) are chained by 112.7 mm of 0.2 mm track. | 104.4 mm F.Cu + 8.4 mm B.Cu, 0.2 mm | R06, G02, PT06 |
| F-B | **LED load current returns through that 0.2 mm GND chain.** Q1–Q3 source pads have no direct path to the zone. | — | R04, RE06 |
| F-C | `/+5V` is 60 mm of 0.2 mm track with 3 single-via layer changes; one 21.4 mm run is on B.Cu. | est. 81 mΩ on a 33 mm path | R04, V01 (proposed) |
| F-D | B.Cu carries 97.8 mm of non-GND track in 11 runs (longest: +5V 21.4, GATE_G 15.9, PWM_B 9.9, USB_DM 9.5, CC2 8.7 mm). The zone is cut up before it is even filled; the file has no saved fill. | 11 runs | R05, R06 |
| F-E | Decoupling returns are long: capacitor GND pad to IC GND pin is 4.4 mm (C3), 3.5 mm (C4), 6.75 mm (C1), 5.66 mm (C2), all by thin track. Supply-side distances are fine (1.8–2.4 mm). | see audit | P04, PT03 |
| F-F | Gate resistors sit at the MCU, not at the gates: R5→Q2 19.97 mm, R6→Q3 10.98 mm (R4→Q1 2.34 mm is fine). Q3 drain→J2.4 is 13.66 mm. | see audit | RE05, V6 plan |
| OK | TVS D1 is 1.82 mm from J1 VBUS. USB pair: 12.92 / 14.65 mm, skew 1.73 mm, 2 vias each (acceptable for full speed; each line spends 7–9 mm on B.Cu). | | P06, R07 |

Width and via results depend on load current, which the owner has not stated. The scenario assumed 0.5 A per LED channel and 1.5 A on +5V. At 0.2 mm / 1 oz the IPC-2221 estimate for 10 °C rise is roughly 0.7 A, so the present widths are only defensible if the whole board stays under about 0.5 A.

## 3. Why the scoped trials kept failing
The Freerouting trials moved R5/R6 and rerouted two nets at a time on top of a board whose B.Cu is already used as a second signal layer and whose GND is a track chain. Every local change collides with that. This is a placement and layer-strategy problem; per LayoutRule RE09/PT08 the answer is to go back to placement, not to keep nudging vertices.

## 4. Next steps, in order
**Step 0 — one owner input (blocks widths only, not placement):** maximum current per LED channel and the USB source assumption (500 mA default, or 1.5/3 A Type-C). Until answered, design for 0.5 A per channel / 1.5 A total and record it as an assumption.

**Step 1 — write the intent before touching copper.** Start from `layout_intent_scenario.json`; correct the currents; add net classes in a *copy* of the project so `/+5V`, `/LED_*` and `/GND` are not routed at signal width.

**Step 2 — V6 placement on a copy** (keep J1–J4 fixed, keep manual locks):
1. Each MOSFET group as a unit next to J2: Q, its gate resistor at the gate, its pull-down. Target: gate-R pad to gate ≤ 3 mm, drain to its J2 pin ≤ 5 mm, sources of Q1–Q3 adjacent so they share one GND area.
2. U2 (CH340C) between J1 and U1 with C1/C2 on the side of pins 16/4 *and* a short path from their GND pads to U2 pin 1.
3. Rotate U1 so PWM pins face the MOSFET row and UART pins face U2 (try all 4 rotations; pick the fewest ratsnest crossings).
4. Gate: audit `PROXIMITY` and `DECAP` rows have no FAIL; courtyard DRC clean.

**Step 3 — route in this order, rip up all existing copper on the copy:**
1. GND first: B.Cu zone outline; one GND via within 1.5 mm of every SMD GND pad (two at each MOSFET source and at C5/D1). No GND track chains.
2. Load path: `/+5V` J1 → C5/D1 → J2.1 and each `/LED_x` drain → J2 on F.Cu, width from the current (≥ 0.5 mm at 1 A, ≥ 1.0 mm at 2 A); no layer change if placement allows, otherwise ≥ 2 vias side by side across the track.
3. Decoupling: supply reaches the IC pin through the capacitor pad; capacitor GND pad to its own via.
4. USB D+/D− as a pair on F.Cu over unbroken GND; CC1/CC2.
5. `/+5V` branches to U1/U2/J3/R3 at 0.3–0.4 mm.
6. Gates, PWM, UART, SWIM/NRST. Only here may Freerouting be used, with everything above locked. Afterwards remove any B.Cu run longer than 5 mm and reroute it by hand.
7. Refill, **save the fill**, native DRC/ERC/parity.

**Step 4 — gates before calling it a candidate:** KiCad DRC 0 errors and 0 unconnected; `layout_audit.py` with the corrected intent shows no FAIL in `W-POWER`, `VIA-POWER`, `DECAP-GND`, `REF-SLOT`; `REF-ZONE` = 1 island; B.Cu non-GND total well under the present 97.8 mm. Record before/after SHA, per-net length and via count in `REVIEW.md`.

**Do not** spend more effort on the 8 clearance errors of the current routing; they disappear with the reroute. **Do not** promote a candidate on DRC alone.

## 5. Limits of this check
No KiCad was run here; DRC numbers are read from Codex's JSON. The audit thresholds are proposed starting values (mostly common practice, not sourced standards). Voltage-drop figures are estimates from track length and width. Firmware pin mapping, D1 MPN/polarity and LED supply budget remain unverified.
