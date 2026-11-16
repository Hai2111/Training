# Independent repeated-rule review — STM8 Training (2026-11-16)

**Target:** Hai2111/Training STM8 RGB USB-C, NOT ColdChain Tracker. ColdChain is a reference source only. **Status:** RESEARCH / OWNER REVIEW, not an approved layout nor an approved LayoutRule ruleset.

**Exact analyzed source** was the user's updated KiCad board SHA256 `d6a43a2db978c0d4dca811e8ab9663bd8f70fb64bc210fa27f11c7e132039b31` (24 footprints, 237 track segments, 18 vias, 1 GND zone). This SHA **differs from repo main** (`485e9ccc32ee8e5d3be2473085f8506293a9b1c526966d8d5da58e99bed9ec10`). **Never replace the owner's updated board with main while applying the rules.**

## Principle: a rule is a reusable test predicate, not a one-time user correction

Every rule must be discovered across all matching pad-net structures. One rule can fire 0, 1, or hundreds of times. Every occurrence records a case ID, observed CAD evidence, proposed engineering explanation, counterexamples, alternative trials, validation requirements, source SHA, and owner-review disposition. The agent must identify additional issues without waiting for the user to mention UART, R3, MOSFET gate nets, etc.

### 302 independently evaluated rule applications, 11 rule families

| Reusable family | Applications | Example subjects |
|---|---:|---|
| Gate resistor local to FET gate | **3** | R4/Q1/R7, R5/Q2/R8, R6/Q3/R9 |
| LED output current loop | **3** | J2 with Q1, Q2, Q3 and +5V/GND |
| USB-C CC pull-down Rd | **2** | R1/CC1, R2/CC2 |
| IC capacitor and return loop | **5** | C1–C5 |
| Coupled USB D+/D− | **1** | J1→U2 |
| Per-load +5V source branch | **4** | J1, J2, U1, U2 |
| Individual IO pad-escape/net branch | **7** | PWM×3, UART×2, NRST, SWIM |
| GND return graph | **1** | B.Cu GND zone + affected groups |
| NC pad semantics | **21** | One per unconnected pad label |
| Every copper track minimum width | **237** | All 237 segments |
| Every via diameter/drill/annular | **18** | All 18 vias |

**Interpretation:** 47 functional/topology instances + 255 low-level copper checks = **302 rule applications**, not 302 defects. All saved 237 segments are 0.20 mm and all 18 vias are 0.60/0.30 mm, satisfying *static* project geometry minima. Native KiCad DRC/ERC was **not run on this exact owner file**.

**Separate advisory:** 32 saved `/+5V` segments are 0.20 mm, while the project's Power netclass has a 0.40-mm routing *preset*. This is **not automatically a hard failure**: legal width and current capacity must be evaluated against actual copper and load current.

## New independent observations

1. **Green gate group is a stronger placement candidate than UART:** R5↔Q2 center gap **20.518 mm**; `/GATE_G` copper segment sum **21.922 mm**, 2 vias. `/PWM_G` only **1.591 mm**, 0 vias. The current floorplan favors MCU→R5 while making R5→Q2 gate very long. Propose R5+R8 nearer Q2, or move Q2+R5+R8 as a *functional block*. Test the resulting PWM_G, LED_G, +5V/GND and the USB group too.
2. **Blue gate group repeats the same issue:** R6↔Q3 center gap **10.028 mm**, `/GATE_B` **14.586 mm**; `/PWM_B` **12.014 mm / 2 vias**. Treat as another instance of the **same** gate-locality rule, not a separate arbitrary “Blue” rule.
3. **Red channel provides an internal comparison, not a golden reference:** R4↔Q1 **3.260 mm**, `/GATE_R` **4.314 mm / 0 vias**. May be better but not certified for EMI/current.
4. **CC2 is a fanout/escape candidate, not a length-matching error:** CC2 **13.393 mm / 2 vias** vs CC1 **2.334 mm / 0 vias**. However R2→J1 center distance **8.406 mm** vs R1→J1 **7.170 mm**. Length detour cannot be explained just by center proximity: inspect pad escape and obstacles. CC1/CC2 are independent DC signals, **not differential pairs**.
5. **USB remains a coupled functional constraint:** D+ **12.907 mm / 2 vias** vs D− **14.681 mm / 2 vias**; values are branched copper-segment sums, not actual USB electrical skew. Preserve topology, pair adjacency, return and legitimate escapes.
6. **RGB power distribution must be reviewed independently:** J2 +5V output supply plus 3 MOSFET drain branches and GND return; there is no confirmed maximum LED load current for copper/thermal dimensioning.
7. **C1–C5 must be inspected individually:** C2 belongs to U2 V3, C4 to U1 VCAP. Local pad↔cap↔GND return is the constraint; nearest IC center alone cannot prove correct placement.
8. **The existing GND zone object is not proof of continuous return copper:** require zone refill, island/return checks and current paths for USB, power, PWM and LED.

## Source revision protection (verified through original KiCad object UUIDs)

Compared with the older GitHub main PCB, the user's updated snapshot has **32 track width changes** (30 from 0.15→0.20 mm, 2 from 0.10→0.20 mm), **56 changed track endpoints** and **3 repositioned vias**. All 237 track UUIDs and all 18 via UUIDs are retained; **zero footprints moved**. These edits must be considered intentional manual input, not reset by an automation.

## Review and release boundaries

- Prioritize all electrical groups simultaneously. Signal criticality is not identical to early fanout scheduling.
- A net-length reduction or lower total DRC count **cannot offset** new short, loss of current capability, invalid local bypass or impaired USB differential route.
- Copper under the insulated body of a 0603 can be legal **if the native pad/copper clearance and stackup constraints pass**. Do not infer a DRC violation from a visual overlap alone.
- All proposals must be tested on cloned KiCad PCBs with source hashes, legal courtyard/pad-escape preflight, native ERC/DRC, zone refill and cross-group deltas.
- Do **not** modify Training/main or LayoutRule/main as part of documenting these candidate rules. Owner approves experimental moves and upstream rule promotion separately.

See [decision ledger and experiments](DECISION_LEDGER.md) and [review loop specification](REVIEW_LOOP.md). The complete case-level JSON and reproducible Python scanner are available in the generated research package for this analysis; this repo commit summarizes the exact results without pretending to contain a different owner board revision.
