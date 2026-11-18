# REVIEW — Historical routed board baseline (2026-11-15)

For the corrected board and native KiCad 10.0.4 ERC/DRC, see [reviews/REVIEW_2026-11-17.md](reviews/REVIEW_2026-11-17.md). The measurements below remain tied to the earlier board blob and must not be used as the current DRC status.

> **HISTORICAL**: document corresponds to the `main` board pushed in commit [e1c321f](https://github.com/Hai2111/Training/commit/e1c321fab9bf25cfa498075acc193df8af46c099). **Do not confuse with legacy board A** archived at [reviews/REVIEW_legacy_boardA_2026-11-15.md](reviews/REVIEW_legacy_boardA_2026-11-15.md).
>
> **Review type**: source-file static geometry / topology inspection by ChatGPT, **not a successful native KiCad DRC/ERC/board-simulation run**.
>
> **PCB blob SHA** `9872eabddd9b3852fbf3be43290a31557d9d7bbd`; **schematic blob SHA** `812ebaf5f426decc14d9dc9429f74160d4869078`; **project blob SHA** `9d56b7ff57d8ad42bcbc18a923545761d8082931`. Revalidate if any of these files change.

## Alert: newer uncommitted owner-uploaded PCB
A file uploaded later on 2026-11-15 is **NOT byte-identical nor LF-normalized-identical** to the PCB in the listed commit. Its 237 track segments are all 0.2mm (correcting the 32 narrow tracks on GitHub), but GATE_G remains 21.922mm, GATE_B 14.586mm, LED_B 16.663mm, USB_DP 12.907mm/2 vias, USB_DM 14.681mm/2 vias. Details: [routing/baseline_upload_2026-11-15.json](routing/baseline_upload_2026-11-15.json). The table below describes the older **GitHub board blob**, not the upload. No current native DRC has been run on either in this review.

The scoped Claude/Freerouting integration and route rules are at [routing/README.md](routing/README.md) and [ROUTING_RULES.md](ROUTING_RULES.md).

## Current truth — board, not stale README

- 30×30 mm, 2 copper layers, **24 footprints**, **237 routed segments**, **18 vias**, **1 GND zone definition** on B.Cu.
- Zone net `/GND` **correct**; Power netclass pattern `/+5V` **correct** as of this commit. The previous board A errors in these *names* are resolved. However there are **no cached filled polygons in the checked-in PCB**, so refill plus native connectivity/DRC is needed.
- No standalone `/GND` vias; PTH GND pads can still connect layers, so `0 ground vias` **does not by itself prove** that B.Cu would float after refill.
- `.kicad_pro`: **`min_track_width = 0.2 mm`** = hard configured DRC global minimum; **Power netclass `track_width=0.4 mm` is a routing default / preferred width, NOT a DRC minimum** unless a custom min-width rule is added. See [KiCad PCB docs](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html).
- No native DRC/ERC result or schematic-parity report committed. An older local report in former `REVIEW.md` was for board A, **not automatically valid on current main**.

## Current routed geometry (source-derived)

| Net | Routed length | Segments | Vias | Narrowest width | Finding |
|---|---:|---:|---:|---:|---|
| `/GND` | 112.50 mm | 72 | 0 | 0.15 mm | Could be partly replaced/reinforced by properly connected B.Cu zone after refill; inspect plane islands |
| `/+5V` | 60.00 mm | 32 | 3 | 0.15 mm | 5 segments below hard minimum; high-current viability cannot be inferred without LED load |
| `/GATE_G` | 21.92 mm | 8 | 2 | 0.20 mm | R5 (23,13.5) is far from Q2 (8,27.5) |
| `/GATE_B` | 14.59 mm | 10 | 0 | 0.15 mm | R6 (26.25,12) far from Q3 (27,22) |
| `/GATE_R` | 4.31 mm | 4 | 0 | 0.20 mm | Good baseline; preserve when possible |
| `/LED_B` | 16.63 mm | 12 | 0 | 0.20 mm | Q3 (27,22) far from J2 B pin around (13,26) |
| `/LED_G` | 6.91 mm | 4 | 1 | 0.20 mm | Good target for other output channels |
| `/LED_R` | 8.15 mm | 7 | 1 | 0.15 mm | Check width/current and compare alternate Q1 placement |
| `/USB_DP` | 12.92 mm | 9 | 2 | 0.15 mm | 2 transitions + insufficient documented return; width violations |
| `/USB_DM` | 14.65 mm | 10 | 2 | 0.20 mm | 2 transitions; check reference continuity and pair routing |
| `/CC1` | 2.33 mm | 2 | 0 | 0.20 mm | Reasonable |
| `/CC2` | 13.36 mm | 11 | 2 | 0.15 mm | Excess routing/2 vias vs CC1; CC is low-speed, fix after USB power/ground issues |
| `/UART_TX` | 17.83 mm | 19 | 0 | 0.10 mm | 2 segments at 0.10 mm, path congested despite no vias |
| `/UART_RX` | 19.17 mm | 8 | 2 | 0.20 mm | Better routing corridor or U2 orientation needed |

**Whole board:** about **363.8 mm copper segments**, with **32/237 segments below global min width 0.2 mm** (**30 at 0.15 mm; 2 at 0.10 mm**). Segment lengths are geometrical, not equivalent to electrical loop inductance, resistance, or net-to-pad paths under a plane.

## Findings by priority

| ID | Severity | Item / evidence | Corrective action | Verification |
|---|---|---|---|---|
| TR01 | **P0 release blocker** | 32 routed segments <0.2 mm, despite global `min_track_width=0.2` | Rip-up/reroute only offending corridors or intentionally change rule **with fab/project approval** | Native KiCad 10 DRC with `--all-track-errors` |
| TR02 | **P0 release blocker** | Native DRC/ERC/parity for **this commit** not available; zone defined but unfilled in saved PCB | Refill zones, run DRC + ERC and schematic parity, save reports with hash | reports tied to correct current PCB and SCH |
| TR03 | **P0 release blocker** | D1 `TVS_5V_0402` MPN **TBD**; hand-transcribed footprint, per project README | Choose part with exact 5 V VBUS, standoff/clamp, SOD/0402 package, pin1 K/pin2 A; update from validated library; ESD return | Datasheet + actual footprint/polarity + BOM approval |
| TR04 | **P0 release blocker** | USB-VBUS feeds MCU + CH340 + RGB output; **no fuse** in V2; max RGB/host source current not specified | Calculate USB source current budget, inrush, short-circuit/TVS protection strategy and track temperature/Vdrop; verify external LED/current-limiter | Load/current/fault test + power path review |
| TR05 | **P1** | Q1/Q2/Q3 placed around board instead of in same output corridor; Q3→J2 B 16.63 mm | Trial regroup *by actual J2 pins* while keeping connector and mechanical keepouts fixed | Compare `LED_R/G/B` length/vias/current rating |
| TR06 | **P1** | R5→Q2 `/GATE_G` 21.92 mm + 2 vias; R6→Q3 `/GATE_B` 14.59 mm | Group gate series resistor + pulldown with corresponding MOSFET (R4/R7→Q1, R5/R8→Q2, R6/R9→Q3) | Compare `GATE_*` length/via before-after; scope gate waveform if needed |
| TR07 | **P1** | USB D+/D- each 2 vias; B.Cu reference not yet validated | Move/rotate U2 only if bypass and J4 fixed constraints still hold; trial F.Cu-biased USB routing with local return transfers if layer change inevitable | Verify PHY routing, plane overlap, zone refill and DRC; do not assume FS USB requires HS impedance numbers |
| TR08 | **P1** | `/GND` 112.5 mm traces, no standalone GND via, plane defined not filled | Refill/review actual connected pours and PTH GND, add localized return stitching where needed. Avoid unnecessary GND trace cuts on B.Cu | zone connectivity/isolated islands, return path review |
| TR09 | **P2** | `/CC2` 13.36 mm/2 vias vs `/CC1` 2.33 mm/0 | Move R2 / reroute as a simple path if compatible with USB connector and R1. CC is low-speed; avoid over-prioritization | 0 or fewer vias and shorter route when feasible |
| TR10 | **P1 owner decision** | Firmware pin change `PWM_R PD2→PA3` and **CH340 + J4 UART connected same nets** | Confirm firmware mapping, UART external-drive contention, and J3 programmer pinout/VCC level before release | adapter pinout and system test |
| TR11 | **P2** | Root rulebook references scripts `D:\ota` absent from Training; README references `../experiments/v5/` which is not committed | Mark all `Code ✔` as **author claim unverified** until code+tests are present; don't claim full placer reproducible | repo tree or committed source scripts |

## Placement assessment AFTER experimental routing

**Keep / protect:** 30×30 mechanical outline, J1 USB-C, J2 RGB, J3 SWIM, J4 UART (unless owner approves), U1 STM8 + its VCAP C4 / 100n C3, U2 CH340C + V3 C2 / 100n C1. By net and pad proximity, these capacitors are **not the chief cause of congestion**; moving them without loop evidence may worsen PDN.

**Change / trial:**
1. **RGB functional corridor** — optimize Q1–Q3 positions relative to J2 actual order (J2 pins `+5V,R,G,B` at x≈19,17,15,13; y≈26 mm) while retaining transistor power/GND clearance. R4/R5/R6 gate series and R7/R8/R9 pulldowns follow their own Q; do not move only resistors and leave an output route across the board.
2. **USB/UART corridor** — U2 at (10,15) is far from J1 (21,3.65) and U1 (21,18). Evaluate shifting/rotating U2 *with its local C1/C2* to reduce both USB net pair and UART route congestion, but J4 UART position and physical USB port are fixed.
3. **GND + power** — do not decide optimal placement until a tentative continuous B.Cu GND reference and low-resistance +5V path are feasible. 72 routed GND segments and layer changes may be artifacts of trying to finish every net before considering plane integrity.
4. **Re-route critical paths, not the complete PCB by default** — rip up most problematic corridors first; retain existing good `GATE_R`, CC1 and decoupling if they pass final checks.

See [PLACEMENT_V6_PLAN.md](PLACEMENT_V6_PLAN.md) for phase-by-phase candidate workflow, impact measures, and acceptance gates.

## Native verification required (KiCad 10 workstation)

From repo's `stm8_rgb_usb_c_v2` directory on a machine with KiCad 10:
```powershell
kicad-cli sch erc stm8_rgb_usb_c_v2.kicad_sch -o ..\reports\erc_v2.rpt
kicad-cli pcb drc stm8_rgb_usb_c_v2.kicad_pcb --refill-zones --schematic-parity --severity-all --all-track-errors -o ..\reports\drc_v2.rpt
```

Run on **a copied candidate** if zone or board saving is enabled, and retain the original PCB baseline. Exact CLI syntax documentation: https://docs.kicad.org/10.0/en/cli/cli.html.

**STATUS**: `STATIC_REVIEW_COMPLETE`; `NATIVE_DRC_NOT_RUN`; `NATIVE_ERC_NOT_RUN`; `PLACEMENT_V6_PROPOSED_NOT_IMPLEMENTED`; `RELEASE_BLOCKED`.

## Candidate V8 — Claude full re-place + re-route (2026-11-17, committed 2026-11-18)

Location: [`reviews/candidates/v8_claude/`](reviews/candidates/v8_claude/REVIEW.md). Baseline `stm8_rgb_usb_c_v2/` untouched.

| | SHA256 |
|---|---|
| Baseline PCB in `main` at commit time | `9bbb6469cd6b1778f51d0006be7fc783ac7739b1f45305370d9bba9667f5c016` |
| Baseline PCB V8 was derived from (per candidate REVIEW) | `f60b1aa4d082caaa8645a32b0f96bd11d63084f78e21b558d8fe911a13bf38ad` |
| V6 (Codex, footprint/net source) | `eb1739ebcab5500f8df73badab92e9df26c4da921cf86fabcc4588de8f8f287f` |
| V8 candidate PCB | `d20916ca4db21a0d7bf8af5a1fb5386df8f8789503980781261bb10a3aee3c72` |

Note: the `main` baseline hash differs from the one V8 was derived from — check that the schematic/netlist did not change before accepting V8.

Static geometry (independent checker, not KiCad): 0 clearance, 0 open nets, 0 courtyard overlap, body-keepout hits V6 = 52 → V8 = 0 (one declared exemption: J1 D− bridge). Intentional: VBUS B.Cu U-strap behind J1 pads.

Tools in `tools/` still carry sandbox `sys.path` lines; the portable checker is `tools/drc_body_keepout.py` in Hai2111/LayoutRule.

**2026-11-18 — owner accepted V8 and applied it to the main project** (`stm8_rgb_usb_c_v2/`). Previous board backed up on the owner's PC at `stm8_rgb_usb_c_v2/backup_before_v8_2026-11-18/` (SHA `f60b1aa4…`). Schematic unchanged.

**STATUS (V8)**: `ACCEPTED_BY_OWNER`; `NATIVE_DRC_NOT_RUN`; `NATIVE_ERC_NOT_RUN`. Not a release until KiCad 10 DRC/ERC are clean.
