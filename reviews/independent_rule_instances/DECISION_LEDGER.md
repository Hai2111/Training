# Engineer review ledger — hypotheses, evidence, competing options

**Not a private reasoning transcript.** This is an inspectable engineering decision record: what the source PCB establishes, what the agent infers, what could disprove it, what it proposes to test and the exact review state. Source pinned to owner board SHA256 `d6a43a2db978c0d4dca811e8ab9663bd8f70fb64bc210fa27f11c7e132039b31`.

**All 12 scenarios below are `PROPOSED_NOT_EXECUTED`, with `owner_review=PENDING`.** These are engineering proposals, not already-tested placement improvements. A separate full downloadable ledger records every one of the 47 topology instances, plus 255 primitive checks.

| ID | Candidate experiment | Evidence → engineering assessment | Cross-effects to test and reason for rejection |
|---|---|---|---|
| E00 | Pin and validate exact PCB/SCH/PRO source | GitHub main differs from owner-uploaded PCB (32 widened segments, 56 endpoint changes, 3 via moves). SHA continuity and native ERC/DRC mandatory | No PCB release when source or netlist parity is ambiguous |
| E01 | Move **Q2+R5+R8** as a channel, or relocate **R5 near Q2** | `R5↔Q2` 20.518 mm by centers; `GATE_G` 21.922 mm/2 vias, `PWM_G` 1.591 mm/0. MCU-side series resistor currently optimizes wrong part of path | Recheck `PWM_G`, `GATE_G`, `LED_G`, J2 and /GND return. Reject new current bottlenecks or DRC |
| E02 | Move **Q3+R6+R9** as functional blue channel | R6↔Q3 10.028 mm; `GATE_B` 14.586 mm; `PWM_B` 12.014 mm/2 vias | Reject if LED_B or power ground-return worsens; reroute PWM_B rather than tolerate long gate |
| E03 | Keep red R4/Q1 as comparative control; trial coordinated RGB floorplan | Red series-gate path 4.314 mm, zero via; shorter than green/blue | Still verify actual pad length, return, output current and thermal; do not assume red is a qualified reference |
| E04 | Test USB **pair-aware** J1→U2 fanout and U2+C2 block candidates | USB DP 12.907 mm/2 via; DM 14.681 mm/2 via. Both have A/B connector branches | Must protect USB pair/return, V3 loop and +5V; cannot use summed segment imbalance as spec-based skew |
| E05 | Optimize CC2 connector breakout independently from CC1 | CC2 13.393 mm/2 vias vs CC1 2.334/0; R2-J1 center distance 8.406 mm and R1-J1 7.170 | Check pad escape/obstacles, USB pair and port ground; no fake equal-length requirement for CC pins |
| E06 | Current-aware +5V distribution J1→J2/U1/U2 | 32 x 0.20-mm +5V segments; Power netclass 0.40-mm routing preset | Current/temperature/copper thickness unknown, therefore neither 0.20 nor 0.40 automatically proves adequate current |
| E07 | Inspect 5 local capacitor instances, not one generic “decap” | C1–C5, especially C2→U2 V3 and C4→U1 VCAP | Validate supply pin-to-cap-pad-to-GND impedance via native pad-global geometry and refill before moving capacitors |
| E08 | Refill and inspect B.Cu GND plane and all critical return loops | One `/GND` zone object and GND trace segments exist; no genuine return model yet | Reject if plane is cut or isolated by route rework, regardless of via savings |
| E09 | Plan all 7 MCU IO fanouts before shifting unrelated passives | PWM×3, UART×2, NRST, SWIM create escape/corridor dependencies | An insulated 0603 body may be routed beneath legally; use actual pad/copper clearance, not blanket visual veto |
| E10 | Check every segment/via and preserve manually fixed geometry | 237 traces at 0.20 mm, 18 vias at 0.6/0.3; 32 +5V netclass advisories | Treat hard geometric minimum separately from preferred width; new shorts are unacceptable even if DRC count falls |
| E11 | Check every NC-labeled pad against correct MCU and device datasheets | 21 one-pad unconnected nets | Don't route NC to fill unrouted metrics; some optional/non-power pins need electrical review before being left floating |

## One rule, three occurrences: MOSFET series gate path

- **Case R4/Q1/R7 (red):** center 3.260 mm, gate net 4.314 mm, 0 via. This is a *comparison*, not a proof of optimality.
- **Case R5/Q2/R8 (green):** center 20.518 mm, gate net 21.922 mm, 2 vias, PWM_G 1.591 mm. Candidate: move gate resistor toward FET instead of preserving ultra-short MCU PWM at cost of long gate. **Possible counterexample:** interference/ground return worsens when shifting group.
- **Case R6/Q3/R9 (blue):** center 10.028 mm, gate net 14.586 mm, PWM_B 12.014 mm, 2 vias. Candidate: optimize group jointly with drain current and power return. **Possible counterexample:** no legal courtyard corridor near Q3/J2 without moving the full RGB block.

## Decision semantics

Every experiment must produce a new append-only event with: `source_sha`, `rule_family`, `instance_id`, `CAD_observation`, `engineering_rationale`, `alternative_options`, `tradeoff`, `required_test`, `native_DRC_ERC`, `per_group_route_delta`, `decision`, `owner_review`.

Allowed review values: `APPROVE_EXPERIMENT`, `REJECT_HYPOTHESIS`, `NEEDS_EVIDENCE`, `DEFER`. **Approval of an experiment does not approve a universal LayoutRule rule.** After testing, record negative results and the next alternative rather than suppressing constraints or erasing failed trials.
