# Training STM8 — Full net priorities, ColdChain-derived rules (2026-11-16)

**TARGET:** `Hai2111/Training` STM8 RGB USB-C, NOT ColdChain. **REFERENCE:** ColdChain rule proposals CC01–CC16 only. This is experimental evidence, not an approved manufacturing layout.

**Source snapshot:** User-uploaded STM8 board SHA256 `d6a43a2db978c0d4dca811e8ab9663bd8f70fb64bc210fa27f11c7e132039b31`, 24 footprints, 237 segments all 0.20mm, 18 vias, one B.Cu GND zone. Repo `main` source is older and has 32 under-width traces, so do not assume files are identical. A KiCad native ERC/DRC run on this exact user SHA has **NOT** been completed.

**P0 for ALL 42 net labels:** pin/netlist identity, electrical clearance, zone return, current capacity, courtyard, mechanical, no new shorts/disconnects. **21 actual functional nets**, **21 NC one-pad nets**. No net is left unclassified.

| Tier | Functional net | Copper segment sum (mm) | Via | Segment count | Important actual pads / rule intent |
|---|---|---:|---:|---:|---|
| P1 | `/USB_DP` | 12.91 | 2 | 9 | J1 A6/B6 U2.5 |
| P1 | `/USB_DM` | 14.68 | 2 | 10 | J1 A7/B7 U2.6 |
| P1 | `/+5V` | 60.24 | 3 | 32 | J1 J2 J3 U1 U2 C1/C3/C5 D1 R3 |
| P1 | `/GND` | 112.64 | 0 | 72 | 1 zone B.Cu, 26 pad, inspect return |
| P1 | `/V3` | 2.41 | 0 | 2 | U2.4 C2.1 |
| P1 | `/VCAP` | 1.91 | 0 | 2 | U1.8 C4.1 |
| P1 | `/LED_R` | 8.18 | 1 | 7 | Q1.3 J2.2 |
| P1 | `/LED_G` | 6.91 | 1 | 4 | Q2.3 J2.3 |
| P1 | `/LED_B` | 16.66 | 0 | 12 | Q3.3 J2.4 |
| P1 | `/GATE_R` | 4.31 | 0 | 4 | Q1.1 R4.2 R7.1 |
| P1 | `/GATE_G` | 21.92 | 2 | 8 | Q2.1 R5.2 R8.1 |
| P1 | `/GATE_B` | 14.59 | 0 | 10 | Q3.1 R6.2 R9.1 |
| P2 | `/NRST` | 11.76 | 1 | 8 | U1.4 J3.3 R3.2 |
| P2 | `/CC1` | 2.33 | 0 | 2 | J1.A5 R1.1 |
| P2 | `/CC2` | 13.39 | 2 | 11 | J1.B5 R2.1 |
| P2 | `/PWM_R` | 5.04 | 0 | 2 | U1.10 R4.1 |
| P2 | `/PWM_G` | 1.59 | 0 | 2 | U1.20 R5.1 |
| P2 | `/PWM_B` | 12.01 | 2 | 9 | U1.1 R6.1 |
| P3 | `/UART_RX` | 19.17 | 2 | 8 | U1.3 U2.2 J4.3 |
| P3 | `/UART_TX` | 17.84 | 0 | 19 | U1.2 U2.3 J4.2 |
| P3 | `/SWIM` | 3.81 | 0 | 4 | U1.18 J3.2 |

**Important:** Segment totals contain branches (USB-C A/B fan-in, UART debug connector) and cannot be used as true point-to-point delay or skew. UART_TX/RX are NOT a differential pair. USB_DP/DM ARE coupled route-group signals, and need matched routing topology, return plane, no gratuitous detours. Electrical tiers do not mandate strict routing order: fanout corridor allocation may run early for P3 UART.

## Actual placement failures to fix before any full routing

1. **Gate nodes:** R5 is far from Q2 and R6 far from Q3. `GATE_G` 21.92mm + 2 vias is the standout candidate. Put *Rgate and pulldown near their MOSFET gates*; do not minimize U1-to-R resistor PWM at expense of a long MOSFET gate net. Consider moving Q2 toward J2 and trial whole RGB functional block.
2. **USB and power floorplan:** J1 (21,3.65), CH340C U2 (10,15), STM8 U1 (21,18). Prototype alternate floorplans with U2 closer to J1 while preserving D+/D- coupled routing, C2 V3 loop and J4 debug branching. J1 Type-C CC R1/R2 placement must not occupy USB corridor.
3. **CC2 inefficiency:** CC1 2.33mm / no via; CC2 13.39mm / two vias. CC is DC attach signaling, NOT a differential pair or strict length-matching target. Still look for simpler legal CC2 escape and return.
4. **Power load:** J2 +5V RGB common feed, Q1/Q2/Q3 sinks return to GND. Existing 0.20mm trace width meets only the board `min_track_width`; project Power class has 0.40mm routing width preference for +5V. Without max LED current, thermal/copper capacity is not signed off.
5. **Ground return:** one B.Cu GND zone; no GND-specific vias in this PCB, while GND has 72 trace segments. Need native zone refill and return continuity under USB, PWM and LED current paths.
6. **RESET/UART:** R3 placement is **one issue**, not the whole design. Old Trial A made USB D- worse and Trial B overlapped courtyard; both are rejected. Start by mapping pad escape/courtyards on U1/U2 and anchoring USB/power/gate groups.
7. **Protection scope:** D1 connects `/+5V` to `/GND` as a VBUS TVS; no D+/D− ESD protector is evident in the PCB pad-net map. Flag for electrical requirement review rather than claiming USB data protection.

## Execution workflow for Training (ColdChain rules adapted, not blindly copied)

1. **CC01/CC02:** Verify exact PCB/SCH/PRO hashes and KiCad10 ERC/DRC. Confirm 21 functional net + 21 NC pad labels and fab limits. No fabricated PASS.
2. **CC04:** Lock actual connector/mechanical constraints J1–J4; leave legal envelopes for block movement.
3. **CC03/CC05:** Construct pad-global topology graph; concurrently allocate USB pair, power/return, MOSFET gate, CC and UART/NRST fanout corridors BEFORE density packing.
4. **CC09/CC12:** Place U1 local VCAP C4 and U2 V3 C2, and USB VBUS bulk/ESD return; calculate LED current and return constraints.
5. **CC05/CC15:** Generate multiple **functional group** placement variants: Q1–Q3 with R4–R9 near J2, U2 near USB, U1 between control and load; do not shift R3 alone.
6. **CC06/CC07/CC13:** Route/test coupled USB data with B.Cu GND return; preserve CC Rd; no forced same-layer when legitimate via+return is superior.
7. **CC12/CC15:** Route power and LED current with current-based geometry, gate local loops then PWM; route NRST, UART, SWIM in allocated corridors without altering P1 groups.
8. **CC02/CC15:** KiCad native full-zone DRC/ERC plus board-wide per-group scoring; if a candidate introduces ANY new short/courtyard/width violation, **reject that candidate, not the whole search**. Preserve best known candidate and retry legal moves.
9. **CC16:** Store SHA/before-after/net metrics, do not automatically promote observed project behavior to upstream LayoutRule; owner approval remains mandatory.

**Not applicable in Training:** CC08 switching-regulator hot loop, CC10 RF antenna, CC11 RS485. These may remain in LayoutRule research catalog but must not be imposed on this STM8 board.

**Rulebook mapping:** `routing/net_priority_policy.json` now has full 21-net group coverage on the experimental branch. The classification alone does NOT prove layout quality or replace PCB layout changes. Next practical step is KiCad-native legal placement search with coupled net routing and DRC on the latest source.
