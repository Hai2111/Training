# ColdChain → Training: independent rule-learning review v1.1

**Scope:** infer what matters in a good human ColdChain layout and apply the *reasoning principles* to Training. **DO NOT copy electrical/package/vendor dimensions**; **DO NOT change Training PCB**. Reference ZIP previously extracted; raw original ZIP could not be rematerialized in this run. Provenance and numbers from the prior extraction, not fresh KiCad DRC.

## Quick executive view

| Decision | How many | Interpretation |
|---|---:|---|
| Direct-transfer candidates | 13 | meaningful on Training, but not 13 implemented automated validators |
| Direct conditional | 1 | USB topology must match actual data chain; no imaginary USB ESD IC |
| Conditional/not currently applicable | 4 | boost/charger, external crystal, RF, RS485 inactive on Training |
| Fully/partially static-auditable | 7 rule IDs | evidence only, native DRC still required |
| Read-only CI | 7/7 tests pass on GitHub Actions 43884769898 | test correctness, not fabrication pass |

## 1 — Reference interpretation: positive design idea ≠ certified CAD success

ColdChain **USB** has connector→data ESD→modem; pre-ESD U_P/U_N 5.221/6.096mm, post-ESD USB_P/N 60.339/59.010mm with two vias each, high near-parallel fraction after ESD (~96-97% sampling). Generalizable insight: route constrained **regions**, not 100% paired from Type-C pads. Training J1→U2 CH340 Full-Speed does **not** have a series data ESD protector; D1 is a VBUS shunt. A rule requiring ESD-stage split would create a nonexistent part/path.

ColdChain **GND**: 545 of 630 vias GND. Generalizable: ensure both ends of vias/return path actually connect after polygon fill and near layer changes. Not generalizable: via density; 12 closely pitched drill pairs may even need manufacturing review. More vias ≠ better GND by definition.

ColdChain **power**: charger+boost have distinct hot loops; loop topology before placement compactness. Training is a USB +5V / RGB switching load board with no switching regulator, so there is no SW-node hot-loop rule to apply. What transfers is branch current + effective width + return. Data: ColdChain 684/895 copper segments narrower than project .20mm; 626 via sizes under stored minimum. Do not inherit those dimensions, especially because no native DRC on reference was executed.

ColdChain **oscillator/RF/RS485**: good transferable *modular logic*, but no equivalent parts on Training; agent must disable modules, not invent critical routing nets.

## 2 — Evidence from actual Training board (automated CI source audit)

These numbers are **pad-center Euclidean distances**, not routed copper, measured from original Training board blob `9872eabddd9b3852fbf3be43290a31557d9d7bbd`:

| Chain | U1 PWM pad→series R | Series R→MOSFET gate | Pulldown→gate | MOSFET drain→J2 |
|---|---:|---:|---:|---:|
| Red, R4/Q1/R7 | 4.66 | 2.34 | 1.80 | 6.57 |
| Green, R5/Q2/R8 | 1.58 | **19.97** | 1.73 | 6.25 |
| Blue, R6/Q3/R9 | 7.91 | **10.98** | 1.73 | **13.66** |

**Independent interpretation:** the pulldowns already sit ~1.7–1.8mm from their gates, whereas the series gate resistors do not. A naive fixed `series R nearest MCU` policy may appear to optimize one route but leave undamped gate trace much longer. Any relocation must compare PWM→R, R→gate, drain→J2, power supply and GND return **together**. No scalar gain is enough to declare a winner.

Unrelated trace through two-pad passive center (static ADVISORY, not proven DRC failure): R1/+5V; R3/UART_TX; R4/LED_B; C5/CC2. Real pad clearance and any needed escape must be inspected in KiCad. Do not claim inter-pad routes are universally illegal.

## 3 — Rule priority and acceptance semantics

| Gate | What to do | Current status |
|---|---|---|
| SOURCE | hash original, prefer owner-edited current PCB, record geometry diff | implemented read-only board SHA; owner revision reconciliation manual |
| FAB | derive limits from *target* .kicad_pro + exact fab | width audited; native DRC not run |
| MECHANICAL | board edge, mating envelope, actual polygon courtyard; pin map locks | not automated; do not repeat previous mistake putting Q2/Q3 inside J2 body |
| GRAPH | pin-to-pin signal chains (all 21 routed Training nets) | source coverage + selected pad roles measured |
| USB/POWER/RETURN | pair/reference, current branches, ESD return, bypass | metrics only; electrical and zone check pending |
| GEOMETRY | detect inter-pad corridor, owner 90° style, short microsegments | advisory/geometry only; not proof of short |
| PROMOTION | user review and real KiCad DRC + comparison | NO rule promoted to official LayoutRule/main |

### Distinguish three decisions

1. **Hard FAIL** only for verified source corruption or source-specific validated physical/electrical violations. Zero native DRC means `UNVERIFIED`, not PASS.
2. **Soft advisory** for apparent layout inefficiency: passive inter-pad corridor, an unusually long own-gate segment, dense junction, cosmetic 90° unless owner mandates a style gate. Prefer pad-aware reasoning and explicit counterexample.
3. **No activation** if the net graph lacks the relevant object: RF, RS485, switching regulator, external crystal. This avoids spurious placement constraints.

## 4 — Repeated rule firing, not one-off fixes

The same generic rule may trigger at multiple sites. Example: `functional_passive_ownership` fires at R4/Q1, R5/Q2, R6/Q3 and also C4/U1, C2/U2, with different priority/geometry. The engine must retain an **instance table**: `rule_id`, `source_fp`, `target_fp/pad`, `net`, `evidence`, `counterexample`, `status`. Do not turn each named PCB reference into an immutable global rule.

**Reject universal laws**: zero vias, 45° always electrically superior, no trace under any passive always, 0.65mm USB, GND stitching every 1.365mm, oscillator 2mm threshold, and current capacity from 0.2mm DRC alone.

## 5 — CI audit and reproducibility

- `routing/coldchain_transfer_audit.py`: read-only, uses actual source board + `.kicad_pro` + `COLDCHAIN_TO_TRAINING_RULES.json`; produces per-net metrics for 21 nets, gate chain pad distances, unrelated passive gap advisories, geometry policy flags.
- `routing/test_coldchain_transfer_audit.py`: synthetic parser/rotation/segment math plus real-board identity/coverage tests. **Tests are revision-tolerant**: owner changing actual tracks does not automatically fail because baseline once had 237 segments/18 vias/32 narrow tracks.
- `.github/workflows/coldchain-transfer.yml`: runs audit/tests and uploads an evidence JSON artifact independent from the legacy intentionally-failing static width gate.
- Current baseline recorded separately in `TRAINING_REVIEW_BASELINE_2026-11-16.json`, *not used as immutable test expectations*.
- Provenance: historical ColdChain ZIP source record and earlier 16 CC rules; new 18 `CLT-*` policies are proposed transfers; `.kicad_pcb` untouched.

```bash
python routing/coldchain_transfer_audit.py stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb --json-out coldchain_transfer_audit.json
python -m unittest discover -s routing -p 'test_coldchain_transfer_audit.py' -v
```

## 6 — Reviewable output and follow-up criteria

Current outcome: **7 of 18 proposals have some static execution path, 4 inactive**, remainder awaiting native/electrical implementation. Not all are enforceable by a stateless script. Do not modify Training based only on ColdChain heuristics. Further promotion needs exact source revision, net graph, counterexample, native DRC/return constraints, and owner review.

See `COLDCHAIN_TO_TRAINING_RULES.json` v1.1 for 18 source-grounded rules with implementation_state and activation; `COLDCHAIN_TO_TRAINING_REVIEW.md` for full card explanations.