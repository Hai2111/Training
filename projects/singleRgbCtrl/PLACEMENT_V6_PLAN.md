# PLACEMENT V6 — Trial after first routed board

**Status**: PROPOSAL ONLY; ***no PCB coordinates or routing changed on `main`***. Based on source `stm8_rgb_usb_c_v2.kicad_pcb` blob `9872eabddd9b3852fbf3be43290a31557d9d7bbd`. Refer to [REVIEW.md](REVIEW.md) for measurements and verification status.

The first 2026-11-17 board had all 237 segments at 0.20mm. Its 19 clearance errors and 2 silk warnings are recorded in [the width review](reviews/REVIEW_2026-11-17.md). Recompute candidate deltas from the latest board when executing this historical plan.

After a scoped clearance repair on the same date, the PCB has 8 clearance errors and 2 silk warnings; see [the latest review](reviews/REVIEW_2026-11-17-layout.md). The gate-resistor and RGB placement candidates in this plan are still unimplemented.

## Why V5 is NOT placement-pass

V5 is not merely a collection of fixed footprints: the actual V2 board already contains 237 routed segments and 18 vias. The routing attempt exposes *cross-block coupling* that a clean ratsnest/zero courtyard collision metric did not capture:

| Functional chain | Routed length / vias | Placement criticism | Try next |
|---|---:|---|---|
| U1 → R4 → Q1 (R) | `GATE_R 4.31 mm / 0` | Already compact; preserve | Keep unless output corridor rearrangement substantially improves GND/power |
| U1 → R5 → Q2 (G) | `GATE_G 21.92 mm / 2` | R5 `(23,13.5)` opposite Q2 `(8,27.5)` | R5 + R8 adjacent **Q2's G pad**, reduce via and gate route |
| U1 → R6 → Q3 (B) | `GATE_B 14.59 mm / 0` | R6 `(26.25,12)` well away from Q3 `(27,22)` | Move series R6 + pulldown R9 to Q3 neighborhood |
| Q1 → J2 R | `LED_R 8.15 mm / 1` | Not terrible but width neckdown exists | Reposition Q1 only if power/route current improves |
| Q2 → J2 G | `LED_G 6.91 mm / 1` | Reasonably short at present | Keep position if other moves can fix GATE_G and no airwire congestion |
| Q3 → J2 B | `LED_B 16.63 mm / 0` | Q3 is on far right, J2 B is left-most output pin | **Strongest case for relocating Q3** toward J2 B, not just moving R6 |
| J1 USB-C → U2 CH340 | `DP 12.92 mm / 2`, `DM 14.65 mm / 2` | Signal corridor crosses routing regions / layer transitions | U2 orientation/position search with C1,C2 constrained; check reference after refill |
| U2 → U1 UART | `TX 17.83 mm / 0`, `RX 19.17 mm / 2` | Two logic ICs separated enough to create congestion | Consider shifting U2 towards U1/J1 only if mechanical and caps stay valid |
| J1 CC2 → R2 | `CC2 13.36 mm / 2` vs CC1 `2.33 / 0` | R2 physically 16.5,10.75; routing geometry poor | R2 corridor improvement AFTER critical paths |

**Do not rank entirely on trace length.** All changes need copper zone, power current/voltage drop, resistor-to-pad distances, USB reference, and physical connector clearance.

## Hard-locked mechanical anchor set
- Board rectangle 30×30 mm; **do not move** J1 USB-C, J2 RGB, J3 SWIM, J4 UART without written owner approval.
- Do not change J3 SWIM pin order (verify actual adapter), connector type, footprints or rotated mounting orientation.
- Maintain J1 shell insertion space and edge contacts.
- Schematic-to-board parity, component mapping, net names, footprints, pin mappings (including U1 PA3 PWM_R) are invariant.

## New route experiment backend
Use [routing/README.md](routing/README.md) for selected-net ripup, KiCad10 DSN/SES Freerouting, protected-track diff and post-import native DRC. It does not replace this placement plan: if R5→Q2 remains >20mm with old coordinates, revise placement first. Check uploaded-vs-GitHub SHA before choosing baseline.

## V6 phases / agent work orders

### Phase 0: freeze and independently validate baseline
1. Fetch latest `main` and verify SHA; save board copy `stm8_rgb_usb_c_v2_routed_baseline.kicad_pcb` outside tracked release file (or separate branch/worktree), save hash.
2. Run KiCad 10 ERC, **DRC with `--refill-zones --schematic-parity --severity-all --all-track-errors`** and log path/commit. If there is an issue parsing KiCad 10, report as tool/environment blocker, do **not** declare PASS.
3. Export current netlist, per-net length/via/width, screenshot top/bottom after zone refill. Record project constraints including 0.2mm global track width.
4. Identify forbidden component moves and D1 MPN/footprint constraints. **Do not compensate DRC failure by reducing min track width without owner/fab signoff.**

### Phase 1: preserve good placements and reserve corridors
1. Preserve U1, C3, C4, U2, C1, C2 as groups for first candidate. Preserve R1/CC1 & J1 anchors.
2. Reserve high-priority USB D+/D− routing corridor and continuous or properly transferred GND return, with dedicated power corridor from J1/+5V to MCU, CH340 and RGB.
3. Zone GND reference must be understood **before choosing MOSFET route paths**; do not assume an empty saved filled-polygon record implies electrically zero copper after refill.

### Phase 2: RGB placement candidates (compare, not blindly replace)
- **Candidate A, low-risk:** keep Q1/Q2/Q3 where they are but co-locate R5+R8 with Q2 and R6+R9 with Q3; reroute gate only. This repairs `GATE_*` but may leave `LED_B` 16.63mm.
- **Candidate B, output-first:** move Q3+R6+R9 toward J2 pin B at x≈13,y≈26, while keeping connector courtyard clear. Shift Q2/Q1 if necessary so each LED drain faces its matching pin (R ≈17, G ≈15, B ≈13). The exact target xy/rotation **must be calculated by courtyard/DRC/escape feasibility**; do not hard-code approximate pin coordinates as actual component centers.
- **Candidate C, block re-optimization:** if A/B cannot route with valid GND, move both gate MOSFET groups and slightly change U1 placement/rotation only with a full comparison, preserving decoupling constraints and pin mappings. This is a last resort.

**For every candidate:** check all 3 series resistors and all 3 pulldown resistors remain associated with their intended AO3400A pad; verify LED load current, AO3400A dissipation, 5V branch capacity.

### Phase 3: USB / UART candidate
- Test relocating/rotating CH340C group **U2+C1+C2** (do not displace J4) to reduce both USB DP/DM layer transitions and UART congested routes.
- Never move V3 C2 away from U2 V3 pad; check pin-to-cap power/return path rather than geometric center.
- Reroute USB first, UART second, CC2 third. Preserve USB-C CC1/CC2 5.1k to GND and avoid unnecessary vias.
- This is Full-Speed USB through CH340C; avoid applying High-Speed USB impedance/skew limits without interface justification. Still ensure reference GND current path and data symmetry where practical.

### Phase 4: reroute and metric comparison
- Fix all `width<0.2 mm` segments. Maintain signal widths `>=0.2 mm` under current project settings; power trace target depends on **measured load**, not the 0.4mm default alone.
- Refill B.Cu `/GND` zone and inspect copper island and GND connectivity. Add near-pad or return transfer GND vias as needed (no mandatory fixed pitch).
- Keep useful traces not implicated by placement changes, unless plane continuity/DRC fails.
- Run DRC and schematic parity for candidate; compare against *same input* with identical stackup/rules and document new risks.

### Phase 5: acceptance gates (NOT just a score)
| Metric | Baseline | Candidate goal | Level |
|---|---:|---|---|
| Netlist/pads/footprints/outline | Source snapshot | Exactly preserved | HARD |
| Unauthorized movement of J1/J2/J3/J4 | 0 authorized | 0 | HARD |
| Native KiCad ERC/DRC/parity | NOT RUN IN REPO | zero unresolved hard violations & attached logs | HARD |
| Segments <0.2mm | 32 | **0** (or explicit documented fab rule change) | HARD |
| Gate G `R5→Q2` | 21.92mm / 2 vias | materially shorter; target ideally 0 vias, no GND cuts | HEURISTIC |
| Gate B `R6→Q3` | 14.59mm / 0 vias | materially shorter, no added switching noise risk | HEURISTIC |
| LED_B `Q3→J2` | 16.63mm / 0 vias | reduced where feasible with no worse thermal/load path | HEURISTIC |
| USB DP / DM | 12.92 / 14.65mm; 2vias each | reduce total transitions if reference remains intact; vendor-aware | CONDITIONAL |
| CC2 | 13.36mm / 2 vias | reduce after critical fixes if possible | HEURISTIC |
| B.Cu GND zone | defined; no saved fill | refill; inspect actual continuity and reference | HARD to check |
| D1 TVS / supply current / adapter / firmware | unresolved | MPN/current/operation confirmed | HARD release acceptance |

No candidate `PASS` merely for fewer vias or shortest tracks: current return, protected input, analog stability, IO pin, thermal constraints can outweigh simple length.

## Output format for Codex/Claude (once executed)

```text
baseline_hash.txt
review/current_source_revision.json
review/baseline_erc.rpt
review/baseline_drc.rpt
review/baseline_metrics.json
review/candidates/candidate_A.kicad_pcb
review/candidates/candidate_B.kicad_pcb
review/placement_diff.csv
review/compare_before_after.md
review/final_erc.rpt
review/final_drc.rpt
```

*Do not commit generated Gerbers/BOM/CPL to main before full release verification. Place candidate boards in separate branch or `review/` and preserve source baseline. Only show candidate positions as confirmed after actual KiCad geometry checks.*
