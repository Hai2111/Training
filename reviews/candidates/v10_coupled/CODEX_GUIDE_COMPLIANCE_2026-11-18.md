# V10 compatibility review — freshly merged CODEX_ROUTING_GUIDE.md

**Date:** 2026-11-18  
**Scope:** Read-only process audit of experimental V10. No PCB source, routed candidate, official LayoutRule, or `main` file modified by this report.

## Verified source and exact revision

- Canonical repo: `Hai2111/LayoutRule`
- Merge PR #3: `071417f97627be75038025cb625b223387dbd552` (MERGED)
- Guide: `CODEX_ROUTING_GUIDE.md` blob SHA `09dd745481f6b5c66f08897d531dc7ed1fdac84f`
- Supporting: `AGENT_LAYOUT_PLAYBOOK.md`, `LESSONS_LEARNED.md`, `rules/layout_defaults.json`, `tools/drc_body_keepout.py`, `tools/layout_audit.py`.
- **Governance caveat:** guide's own status text still says **PROPOSED** and "awaiting owner"; merge of the document is not automatically owner approval of all numerical rules. Per `GOVERNANCE.md`, downstream must pin source and retain exceptions and source-specific electrical priority.

## Current V10 source / evidence

- Implementation: `routing/v10_coupled.py`
- Current V10 evidence: `reviews/candidates/v10_coupled/results.json`.
- Evidence status: `NO_CANDIDATE_PASSED`, baseline untouched.
- Four KiCad-routed candidates: C1 body=7/open=0, C2 body=4/open=0, C3 body=4/open=0, C4 body=8/open=1.
- Native DRC after width normalization has no `track_width` counts; each candidate has 24 CI footprint library warnings and 2 silkscreen edge warnings. C1 has 2 native copper-clearance findings, C4 has 1.
- **None is accepted**: body K1 must be zero, entire netlist connected, electrical checks complete, and no critical DRC error. No "good" visual benchmark asserted.

## What complies and what does not

| Guide item | V10 observed | Decision |
|---|---|---|
| Preserve original board | baseline SHA unchanged | OK |
| Fixed J1–J4 | immutable placement anchors in search | OK |
| Look at neighboring nets rather than net-ID order (K2) | 21-net weighted pad-MST and 8-direction pad-escape lookup before autorouting | PARTIAL: static placement estimate, no joint copper rip-up feedback |
| Write source-specific `layout_intent.json` **before** trial | V10 lacks an own intent file | **FAIL** |
| Place → route P1 → body check before P2 (K3) | one full 21-net Freerouting call, body check after | **FAIL** |
| No copper under R/C/L/D/SOT-23/shell (K1) | candidate body checks 7/4/4/8 | **FAIL** |
| Preserve USB FS topology, decap and power return | not proven by static MST or 0 unconnected | UNVERIFIED |
| P2 current/voltage drop and P3 B.Cu hop limits | not fully implemented in V10 gate | UNVERIFIED |
| Native KiCad DRC/ERC | DRC ran and counted; ERC report completeness not evidenced in candidate review | PARTIAL |
| Review including SHA, placement rounds, intentional FAIL, all-net metrics | JSON exists; guide-style REVIEW.md absent | **FAIL** |

## Essential correction to search/routing architecture

1. Copy the exact merged rulebook commit into the **candidate manifest**; read exact board and schematic; create V10 `layout_intent.json` with current sources, pin mapping and assumptions. No guessing the LED current.
2. Make P1/P2/P3 **priority gates**, not "route net N to completion then freeze forever." Inside each phase, inspect the local **neighborhood**: all nearby pads/nets, corresponding device bodies, return reference and alternative 45-degree escapes.
3. Use multi-net local negotiation, e.g. choose a `neighborhood = {pads, nets, bodies, channels}`, propose 2–5 partial short fanouts, evaluate conflicting net escape options, move/rotate one of the surrounding passives, then reroute the **whole neighborhood**. No one-net finish criterion.
4. If a P1 local body or pad gap violation persists, **rollback to placement**; do not preserve a bad P1 segment and simply route P2 around it. K3 permits repeated placement before P1 gate.
5. When P1 is body/return clean, reserve its mandatory constraints while routing P2 and P3, yet permit local *re-optimization* of an already-routed piece if the new all-net candidate passes P1 again. Commit no regression to previous P1 constraints.
6. Feed native KiCad **body violations and copper clearance coordinates** into placement search as rejection/repair targets, not only into a final after-the-fact report. Avoid a simplistic rectangle shell prohibition that would block required USB pad escape; exact topology exceptions must be documented.
7. Validate DRC/ERC plus GND zone fill/reference, P3 hop length, full connectivity, 21-net deltas, and visual route quality before comparing to Claude V8. Mere 0 open nets or shorter weighted MST is not success.

## Evidence caveats and conflicts to adjudicate — do not silently turn into universal thresholds

- Guide USB FS skew `<=1 mm` versus same repo `rules/layout_defaults.json` FS target `2 mm` / review `5 mm`; actual interface and project intent take precedence; record both and the applied gate.
- Guide P2 trunk `0.8 mm min` vs fallback D-WIDTH for `<=0.5 A` `0.3 mm` and project-specific widths. The trunk requirement needs owner current and voltage-drop/thermal evidence.
- Guide says "one GND via per capacitor" and "supply→cap pad→IC"; treat as a topology check sensitive to component pin/gnd layout, not a universal claim that every multi-pin rail must be forced through a 0603 pad.
- `CODEX_ROUTING_GUIDE.md` itself is a consolidated *PROPOSED* document. Do not auto-promote its numerical defaults to canonical APPROVED electrical rules.

## Decision

**Guide successfully read. V10 as committed before this review is NOT COMPLIANT with mandatory K3 and has zero accepted candidates.** Do not call the previous Freerouting-only attempt a successful guide-based implementation. Next revision must demonstrate staged, multi-net *local* negotiation with explicit P1 rollback and all-21-net validation, not simply add more reroute retries.
