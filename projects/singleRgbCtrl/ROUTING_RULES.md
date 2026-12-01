# ROUTING RULES v0.1 — KiCad10 / STM8 RGB USB-C

Status: evidence-based design decisions, **not a claim that a router obeys every rule automatically**. Apply to uploaded board only after input hash reconciliation (see `routing/README.md`). Sources: [KiCad 10 PCB](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html), [KiCad CLI](https://docs.kicad.org/10.0/en/cli/cli.html), [Freerouting CLI](https://github.com/freerouting/freerouting/blob/master/docs/command_line_arguments.md), [Freerouting KiCad](https://github.com/freerouting/freerouting/blob/master/integrations/KiCad/README.md), [PCBWorld](https://github.com/LGAI-Research/PCBWorld/blob/main/docs/ENVIRONMENT.md), [TI SLLA414A USB](https://www.ti.com/lit/an/slla414a/slla414a.pdf).

## Hard gates (failure rejects candidate)
| ID | Requirement | Measurement / verifier |
|---|---|---|
| RR01 | Protect input board and owner edits; do not overwrite main PCB or change schematic/pad mapping | SHA-256 before/after + footprint position/pad net snapshot |
| RR02 | Native DRC/ERC parity must be run on **the same** revision before declaring routing PASS | `kicad-cli pcb drc --refill-zones --schematic-parity --severity-all --all-track-errors --format json` |
| RR03 | Do not short, disconnect, leave accidental stubs/unrouted paths | KiCad native DRC + visual check of remaining airwires |
| RR04 | Obey global track width 0.20 mm minimum on this project. `Power.track_width = 0.4mm` is **not automatically hard minimum** | Extract widths, KiCad DRC; keep data and constraints independent |
| RR05 | Mechanical anchors and no-swap connectors untouched; net names + pin mapping unchanged | J1–J4 xy/rot + pad/net refs; original vs candidate |
| RR06 | Candidate may change only selected nets unless explicitly approved; protect all other tracks | `routing_diff.json` per-net geometry |
| RR07 | Never assume copper GND zone is filled/connected from a defined zone object | Refill B.Cu GND, verify pads/PTH and return path continuity; add GND via only if needed |
| RR08 | Do not release with unknown load/thermal/USB source budget, TVS MPN or driver interface contention | Owner electrical review + component-specific datasheets |
| RR09 | Explicit version/engine constraints. DSN export can omit KiCad min-width/custom rules; pass project and custom DRU to Freerouting, then run native DRC | Freerouting CLI logs, KiCad project setup and post-import DRC |

## Routing priority (soft objectives; adjust using risk)
| ID | Class | Strategy and rationale | Applied nets |
|---|---|---|---|
| RR10 | Ground return | Reserve B.Cu ground reference; route only necessary B.Cu signal escapes, with local return transfer if needed | `/GND`, USB, high-current |
| RR11 | Power | Place/route `/+5V` for measured LED peak, inrush, fault current and copper/via capacity; avoid 0.2 mm bottlenecks where unsuitable | `/+5V`, `/LED_R/G/B` |
| RR12 | USB | Route D+/D− near each other with continuous reference, minimize avoidable layer changes; USB Full Speed from CH340C, **do not blindly impose HS USB figures** | `/USB_DP`, `/USB_DM` |
| RR13 | MOSFET gate | Series-R near own gate; keep **R5→Q2** and **R6→Q3** short where practical, avoid return splits. R4→Q1 was already compact | `/GATE_G`, `/GATE_B`, `/GATE_R` |
| RR14 | RGB load | Group Q1/Q2/Q3 around J2 pin order and minimize high-current loop **as output constraints allow**; don't reduce GND integrity to save a via | `/LED_B`, `/LED_R`, `/LED_G` |
| RR15 | Noncritical signals | UART and USB-C CC only after critical corridors defined; CC2 13.39 mm should be improved, but it is low-speed, not the most critical net | `/UART_TX/RX`, `/CC1/CC2` |

## Objective, not an absolute ranking
1. **Reject** source corruption, broken parity/opens/shorts, rule violations, protected-net change, current/power errors.
2. **Compare** native DRC errors vs baseline on same setting and board snapshot; do not accept new hard violations merely for a shorter route.
3. **Measure** signal-return continuity, power trace narrowest neck, USB via count/corridor, hot-loop geometry, gate resistor-to-gate pad distance.
4. **Optimize** per-net length, number of vias, crossing/congestion; 90° corners are not intrinsically illegal, and `minimize-vias` alone is not an electrical metric.
5. **If repeated failures:** revert routing experiment and feed congestion back to `PLACEMENT_V6_PLAN.md`. Merely retrying identical impossible floorplan is not progress.

## Scorecard required after routing
`input_sha, engine_version, selected_net_ids, cleaned_net_only, primary_net_count, DRC_before, DRC_after, pad/net invariants, changed_protected_nets, track_min_width, high-current Vdrop estimate, GND return-risk, USB vias, candidate_file, disposition`.
No claims of `DRC PASS` or `layout optimized` until logs and geometry support it.

### Applicability note
No EVM or tutorial source makes a universal rule for all copper thickness, ground via pitch, USB skew, current density or angle. Candidate-specific net/stackup data takes precedence.
