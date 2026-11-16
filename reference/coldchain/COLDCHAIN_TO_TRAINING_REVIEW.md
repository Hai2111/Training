# ColdChain → Training: transferable layout rules (18 candidates)

> **Learning-only evidence transfer.** This does NOT alter any Training PCB or existing canonical layout rules. All 18 rules are `PROPOSED_NOT_VALIDATED`. No native KiCad DRC/ERC performed. The current tool runtime could not re-open the raw `Kicad.zip`; evidence comes from its 2026-11-16 source extraction (`COLDCHAIN_REFERENCE_REVIEW.md`, `LAYOUT_RULE_CANDIDATES.json`).

## What is being learned

```text
COLDCHAIN REFERENCE (not a universal optimal PCB)
   → inspect pin-net chain + real geometry
   → isolate a reason it works
   → detect a counterexample / DRC mismatch
   → translate to Training domain and exact nets
   → define automatic check + native verifier
   → owner review → only then approved rule
```

## Evidence summary

| Evidence from previous ColdChain source extraction | Generalizable lesson |
|---|---|
| 76.8×57.0mm, 155 footprints, 2 Cu, 24 keepouts | mechanical anchors and functional zone planning, **not** copied coordinates |
| USB pre-ESD U_P/U_N 5.221/6.096mm; post-ESD USB_P/N 60.339/59.010mm, 2 vias each | split bus into **connector escape**, **protection**, **main pair**, **return path** |
| nRF IC200↔Y200 5.231/5.596mm, zero via | treat oscillator+decoupling as pad-level local island |
| Charger IC302 and boost IC301 with distinct inductor/diode/cap topology | power placement follows **hot loop**, not body-centroid distance |
| 545 of 630 vias are GND | stitch strategically by return continuity, not via count |
| 684 of 895 straight segments under stored .20mm min; 626 vias Ø.45 vs .50mm min | source can be physically intentional yet have unresolved fab rules: **do not copy measurements verbatim** |
| `.history` PCB byte SHA different but same geometry | distinguish real manual layout improvement from save-only change |

## Transfer decisions

**Direct in Training**: hard input/courtyard/fab/pad mapping; power/USB/return; functional satellites; escape corridors; 21-net regressions; input owner protection; microsegment audit.

**Conditional**: power-switching hot-loop logic (there is no charger/boost on Training), external crystal (STM8 current board HSI), exact USB ESD placement (Training D1 is VBUS shunt, not USB DP/DM protector).

**Not applicable on this Training PCB**: LTE/GNSS/BLE RF feeds, RS485 transceiver/SM712/120Ω. Keep these triggers disabled rather than creating phantom rules.

## Net coverage: every one of 21 routed nets

- **power_return:** `/+5V`, `/GND`
- **usb:** `/USB_DP`, `/USB_DM`, `/CC1`, `/CC2`
- **local_supply:** `/V3`, `/VCAP`
- **rgb_load:** `/LED_R`, `/LED_G`, `/LED_B`
- **rgb_gates:** `/GATE_R`, `/GATE_G`, `/GATE_B`
- **pwm:** `/PWM_R`, `/PWM_G`, `/PWM_B`
- **serial_debug:** `/UART_TX`, `/UART_RX`, `/SWIM`, `/NRST`

## Concrete checklist for Training agent

| Phase | Must produce | Rejection example |
|---|---|---|
| 00 snapshot | exact SHA for local owner PCB/SCH/PRO + branch; hash provenance | stale GitHub board overwriting latest owner edit |
| 01 source graph | each of 21 nets, pad endpoints, part roles, current/PHY/return needs | net class guessed from name |
| 02 floorplan | fixed J1..J4 + full courtyard/mating envelopes, no unrelated obstacles in pad exits | Trial proposed Q3 overlapping real J2 courtyard |
| 03 source-specific islands | U1+C4 VCAP, U2+C2 V3, Q1-3 + own gate/pulldown resistors | moving R5 near Q2 but PWM_G gains same detour |
| 04 route corridors | J1 D± pair with return, CC escapes, +5V/GND/RGB load | /UART_TX crosses R3 passive gap by congestion |
| 05 candidate | full all-net reroute or explicitly labeled partial scope with untouched others | ranking a partially routed option as better |
| 06 verify | native refill zones ERC/DRC/parity, current/return, body/courtyard, no known blocker | static parser says PASS without native KiCad |
| 07 learn | before/after image, rule firing, counterexample, exact reason + owner approval | promoting a byte-only edit as layout improvement |

## Complete 18 transferable rule cards

### CLT-01 — Freeze revision + distinguish owner geometry changes
**HARD** · DIRECT · SOURCE
**ColdChain:** ColdChain PCB `.history` differed in SHA but matched all 155 footprint positions, 895 segments, 630 via geometry; no observed revision learning.
**Training:** Every experiment uses PCB/SCH/PRO SHA; compare geometry hashes and owner-edited versions before learning.
**Checker:** same source snapshot, all locked refs unchanged, no false geometry-change claim
**Do not blindly copy:** A save-order or text metadata change is not evidence of placement improvement

### CLT-02 — Reconcile project/fabricator constraints before rerouting
**HARD** · DIRECT · FAB
**ColdChain:** ColdChain `.kicad_pro` min width .20, via Ø.50, annular .10 vs 684/895 segments <.20 and 626 vias Ø.45/drill .30 (ring .075).
**Training:** Training .20 global min and manufacturer min must match actual copper/via; inspect width/annular/clearance/hole.
**Checker:** flag under-min geometry and demand native KiCad DRC with exact design rules
**Do not blindly copy:** Do not copy ColdChain Ø.45 or blindly widen tiny tracks; vendor rules may differ

### CLT-03 — Fix connector/enclosure/keepout anchors before groups
**HARD** · DIRECT · MECHANICAL
**ColdChain:** ColdChain 76.8×57.0 board, J300/J301/J201/J200/J100/J101, ANT200 and 24 keepouts.
**Training:** Training J1/J2/J3/J4 mechanical envelopes, mating direction, pin map and board 30×30 are fixed unless explicitly unlocked.
**Checker:** actual courtyard polygons + mating/assembly no-go zones before placement proposals
**Do not blindly copy:** An F.CrtYd center box is not complete mating clearance; do not copy physical positions

### CLT-04 — Classify pin-to-pin functional loops, never just net names
**HARD** · DIRECT · GRAPH
**ColdChain:** ColdChain USB port→ESD→modem; RS485 transceiver→TVS→connector; charger/boost; nRF clock/bypass.
**Training:** Training classify J1→U2 USB; U2↔U1/J4 UART; J1 D1/C5 +5V; U1 VCAP; U1→R4/5/6→Q1/2/3→J2.
**Checker:** record every connected domain and check all 21 routed nets after a move
**Do not blindly copy:** Net named POWER does not indicate current carried by each branch

### CLT-05 — Reserve legal pad escapes before dense placement
**HARD** · DIRECT · FANOUT
**ColdChain:** ColdChain fine-pitch IC200, U100, IC302 and J300 require protected fanout corridors.
**Training:** Trial KiCad pin/pad-aware escapes of J1 USB, U1 TSSOP, U2 SOIC, J2; protect other-net routing corridors.
**Checker:** test 2–3 legal escape directions per critical pad with width/clearance and courtyard; no passive obstruction
**Do not blindly copy:** Via=0 isn't universally optimal if it causes a detour; ignore visual neatness alone

### CLT-06 — Attach each passive to its actual functional pad/loop
**SOFT** · DIRECT · PASSIVE
**ColdChain:** ColdChain C312–C315 nRF bypass; charger/boost companion caps; MCU oscillator Y200 local.
**Training:** Training R4/5/6 belongs to Q1/2/3 gate, R7/8/9 pulldown; C4 to U1 VCAP, C2 to U2 V3; keep source pads and returns together.
**Checker:** evaluate pad-to-pad loop, source and sink, detours created on upstream/downstream nets
**Do not blindly copy:** Do not shorten /GATE_G by shifting equal distance into /PWM_G without full score

### CLT-07 — Route USB by topology region with reference continuity
**HARD** · DIRECT_CONDITIONAL · USB
**ColdChain:** ColdChain port fan-in U_P/U_N 5.221/6.096mm, then ESD USB_P/USB_N 60.339/59.010mm with 2 vias each; post-ESD geometry ~96–97% near-parallel heuristic.
**Training:** Training J1↔U2 CH340 Full-Speed USB_DP/DM; D1 protects VBUS only, so **do not invent a data-ESD stage**; score orientation/polarity, pair reference and transitions.
**Checker:** check J1 A6/B6 DP, A7/B7 DM pad map; DRC with filled GND, both signal layers, skew/return according to FS PHY
**Do not blindly copy:** Do not copy ColdChain 0.65mm trace, 2-via count, 96% pairing as universal USB target

### CLT-08 — Route connector-side ESD/protection by fault current loop
**HARD** · DIRECT · PROTECTION
**ColdChain:** ColdChain IC300 USB data ESD + D300 VBUS; RS485 D201 SM712 near external bus.
**Training:** Training D1 is +5V↔GND shunt TVS (not series), close return to J1 VBUS/GND and C5; verify exact D1 MPN.
**Checker:** check connector→protector branch length, clamp ground loop, polarity and intended failure current
**Do not blindly copy:** Short ESD branch by centroid alone insufficient; choose actual current path

### CLT-09 — Constrain switching supply placement by loop area/current return
**HARD** · CONDITIONAL · POWER
**ColdChain:** ColdChain charger IC302 SGM41513 + L301, boost IC301 SX1308 + L300/D301, different topologies.
**Training:** Training has no buck/boost module; transfer only general power topology lesson to +5V distribution and local decoupling.
**Checker:** if a future Training rev adds regulator, identify source/SW/output/GND hot-loop graph from exact MPN
**Do not blindly copy:** Do not invent a switch node or impose boost hot-loop rules on passive RGB board

### CLT-10 — Rate each power branch by current and neck, not global net length
**HARD** · DIRECT · POWER
**ColdChain:** ColdChain VSYS 94.979mm/7 vias of different widths; VDD_CELL 50mm/1 via; VDD_NRF 143.583mm/5 vias.
**Training:** Training /+5V and LED_R/G/B current path to J2; constrain minimum cross-section, copper weight, vias and source budget.
**Checker:** compute branch-wise peak/average load, Vdrop, heat; inspect B.Cu plane via/thermal legs; hard-fail unsafe bottlenecks
**Do not blindly copy:** A 0.2mm control feed can be fine when a net named +5V also carries a high-current trunk

### CLT-11 — Validate actual GND reference / stitching purpose
**HARD** · DIRECT · GROUND
**ColdChain:** ColdChain 545/630 GND vias, median nearest-neighbor spacing 1.365mm; 17 zones; not connectivity verified.
**Training:** Training B.Cu /GND refill, inspect USB return transitions and LED source current loops; add stitching only with demonstrated connectivity need.
**Checker:** filled-zone island continuity, pad-return path, layer-transition return; DRC and connectivity graph
**Do not blindly copy:** Never copy 545-via density or assume zero GND vias proves a broken plane

### CLT-12 — Protect sensitive clock/oscillator coupled locality
**HARD** · CONDITIONAL · CLOCK
**ColdChain:** ColdChain IC200↔Y200 32MHz routes 5.231/5.596mm, zero vias in static source.
**Training:** Training STM8 HSI on current board; skip external-crystal rule; retain local VCAP/V3 bypass protection.
**Checker:** enable only if exact MCU board contains external crystal; review clock pad guard/return/oscillator guide
**Do not blindly copy:** Do not manufacture a 2mm universal oscillator distance

### CLT-13 — RF feed/matching chain and antenna keepout
**HARD** · NOT_APPLICABLE · RF
**ColdChain:** ColdChain U100 LTE L100/C100 and GNSS L101/C105 with J100/J101; nRF ANT200 keepout.
**Training:** Training has no RF/antenna: register disabled rule, not a mandatory placement penalty.
**Checker:** activation requires actual RF net graph + stackup/impedance/antenna keepout
**Do not blindly copy:** No 50-ohm from a fixed 0.5mm width or copy of ColdChain matching values

### CLT-14 — Field-bus cable protection and termination context
**HARD** · NOT_APPLICABLE · RS485
**ColdChain:** ColdChain IC201 MAX485 5V + D201 SM712/R209/J201, A/B 27.827/27.494mm, 0 vias.
**Training:** Training has no RS485: register as conditional module for future board only.
**Checker:** activation requires field-bus transceiver/netlist, grounding and interface voltage compatibility
**Do not blindly copy:** RS485 A/B are not automatically USB impedance-controlled; 5V vs 1.8V levels need design review

### CLT-15 — Avoid opportunistic unrelated copper through passive body gaps
**SOFT** · DIRECT · PASSIVE_GAP
**ColdChain:** Training static board observed /UART_TX through R3, /LED_B through R4, /+5V near R1, /CC2 through C5; ColdChain fanout corridor principle motivates this.
**Training:** Training pad-gap pass-through is a congestion/courtyard priority alert, not automatically a short: reroute with 45° or legitimate escape, compare whole-board.
**Checker:** detect trace centerline passing between pads of unrelated two-terminal SMD + evaluate actual pad-to-copper clearance with native DRC
**Do not blindly copy:** Legal inter-pad tracks exist; penalize only when unjustified or user routing style disallows

### CLT-16 — Simplify route primitives without worse electrical geometry
**SOFT** · DIRECT · GEOMETRY
**ColdChain:** ColdChain 37 straight segments <0.001mm; 12 drill-pairs risk <.25 hole-edge; geometry can include artifacts.
**Training:** Training detect micro-segments, width exceptions, true two-segment right-angle elbows per owner style; preserve legitimate T junctions.
**Checker:** compare connectivity + DRC before/after removal, detect actual geometric corner and track angles
**Do not blindly copy:** 90° electrically not a universal failure; never trade into more vias/return loss to satisfy cosmetics

### CLT-17 — Reject regressions across full set of nets before optimizing scalar length
**HARD** · DIRECT · OPTIMIZATION
**ColdChain:** ColdChain multiple coupled USB/power/RS485/RF groups; Training Trial B underperformed despite apparent local gate improvements.
**Training:** Training report all 21 nets after trial; USB/GND/power local loops evaluated before sum length; use Pareto/no-new-high-risk acceptance.
**Checker:** per-net delta length/vias/width, reference island, ERC/DRC, courtyard, pad mapping, route completion, graph score
**Do not blindly copy:** No winner from partial router traces or airwire MST; comparison must share identical baseline

### CLT-18 — Learn intent + failure modes with revision-proof owner feedback
**HARD** · DIRECT · LEARNING
**ColdChain:** ColdChain PCB and local history geometrically identical despite byte changes; prior manual user edits are valuable but unverified if hashes missing.
**Training:** Training owner manual edits become candidate examples with source/target geometry diffs, rationale and DRC evidence; keep proposal vs approved separated.
**Checker:** explicit evidence path, rule confidence, counterexample and owner approval; do not silently merge into main
**Do not blindly copy:** Auto-promote only after same-baseline verified geometry + independent reviewer signoff

## Confidence and gate semantics

- `HARD` rules require exact project-specific input and native KiCad (or independent specified electrical measurement) before a PASS; an unrun validator returns `UNVERIFIED`, not FAIL/PASS.
- `SOFT` rules express routing-quality preferences; they must never override clearance, current, return, or actual connector mating conditions.
- `DIRECT_CONDITIONAL` only activates when exact net graph/topology exists; never guess data-ESD on Training.
- Rules and thresholds from **ColdChain** are evidence, **not** automatically permanent and not already implemented in KiCad router.

## Files generated

- `reference/coldchain/COLDCHAIN_TO_TRAINING_RULES.json` (machine-readable transfer / explicit exceptions).
- `reference/coldchain/COLDCHAIN_TO_TRAINING_REVIEW.md` (this human-reviewed evidence & counterexamples).

**No changes to** `stm8_rgb_usb_c_v2/*.kicad_pcb`, `LAYOUT_RULES.md`, `ROUTING_RULES.md` or `main`.
