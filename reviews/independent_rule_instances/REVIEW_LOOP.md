# Reviewable agent loop — repeat rule applications across every applicable location

Status: **PROPOSED WORKFLOW**, no automatic LayoutRule/main promotion and no unapproved edits to Training PCB. Owner board SHA for this batch: `d6a43a2db978c0d4dca811e8ab9663bd8f70fb64bc210fa27f11c7e132039b31`.

## Cadence of one audit cycle

1. **Observe:** Read exact owner's PCB/SCH/PRO and libraries. Record SHA and previous run SHA. If file changed, treat the change as possibly intentional **user work**: generate revision diff (footprint positions, each segment UUID and endpoints/widths, via UUID/geometry), do not revert.
2. **Discover independently:** Iterate every matching topology to apply every rule family. Example, Rgate→FET checks for **all 3 channels**, capacitor-return checks for **all 5 caps**, LED sink current checks for **all 3 channels**, USB CC for **both resistors**, IO pad escape for **7 branches**, and fabrication minima for **every 237 segments and 18 vias**. Log absence of expected topology too.
3. **Explain one occurrence:** Produce: input facts, rule ID, matched refs/pads/nets, geometry metrics, physical mechanism, alternative hypotheses, possible tradeoffs, conditions where rule is not applicable, expected validation. Mark facts vs engineering inference separately.
4. **Assign electrical constraints per functional group:** P0 all nets (pin-net, actual clearance/current, keepout, copper continuity, no new short); P1 USB pair/power/ground/cap gate+load; P2 PWM, CC, RESET; P3 UART/SWIM. These priority tiers govern **evaluation**, not fixed routing order. Pad escape for P3 may be planned early if necessary to preserve a corridor.
5. **Make a *group* of placement candidates:** For a green gate issue consider R5/Q2/R8, not only R5. For data, consider U2+C2 versus J1; for RGB load consider Q1/Q2/Q3 + Rgate/pulldowns + J2, not a single trace.
6. **Native preflight BEFORE autorouting:** KiCad global pad positions/courtyard/copper/keepouts/locked components; score collision feasibility, fanout corridors and return plane. Passing a trace beneath an insulated 0603 body is not automatically illegal: only the exact pad/copper clearance and manufacturing rules decide.
7. **Trial route multiple candidates on immutable copies:** Protect coupled D+/D− and return, V3/VCAP bypass, current branches, gate resistor→FET, CC and all unrelated P0 nets. Try alternate legal route order, limited rip-up and placement changes. Never rewrite the user's newest PCB.
8. **Judge the entire design:** Full native KiCad DRC/ERC+zone refill and per-group before/after; check no new short, no pad-net discrepancy, no break in current/return, no USB pair detour, no illegal courtyard overlap, no narrow source power track. Evaluate via/length metrics **after** physical invariants. Missing tool => `NOT_RUN`, not PASS.
9. **Keep the best *legal* candidate and its failures:** Any failed option is retained as a diagnostic observation, not discarded from learning. Retry bounded alternatives; if all fail, deliver a ranked shortlist with exact blockers and next safe experiment, never fake a pass.
10. **Owner reviews all proposals:** Append an owner disposition for *each rule instance* and any new general rule. A downstream Training success or failure never automatically writes back to LayoutRule; only explicit owner review can promote a general reusable rule.

## Stable, append-only artifact contract

Use `runs/<source-sha12>/` for independent source revisions. Do not replace logs of previous SHA. Each scan writes:

- `INSTANCE_EVIDENCE.json`: all topology-rule instance IDs and every trace/via primitive check, matched refs/pads/nets, metrics, physical rationale and counterexamples
- `ENGINEERING_DECISION_LOG.jsonl`: events `CAD_OBSERVATION`, `ENGINEERING_PROPOSAL`, `TEST_EXECUTION`, `NATIVE_DRC_RESULT`, `OWNER_DECISION` with timestamps and exact input/candidate SHA
- `EXPERIMENT_BACKLOG.json`: 12 experiment opportunities, priorities, cross-net consequences, alternative hypotheses, reject/accept conditions
- `GITHUB_MAIN_TO_USER_SNAPSHOT_DIFF.json`: SHA- and UUID-based source changes, preserved exactly
- `INDEPENDENT_REVIEW.md`: high-priority cases and per-instance auditable engineering rationale
- `MANIFEST.json`: status, counts and source/provenance

**No continuous execution is implied**: the tools run when the user/CI invokes them. Never pretend a background agent is active.

## Independent engineering review is not an unfiltered thought transcript

The ledger is intended to expose **verifiable reasoning summaries, competing designs, expected outcomes and falsification tests** so the owner can review choices. It does not present unobservable internal deliberation as factual evidence.

## What has NOT been done in this batch

No new legal KiCad routed placement was produced here; no native KiCad 10 DRC was run on the exact owner board SHA; source snapshots and research are static. Rule promotions and PCB release remain owner-controlled.
