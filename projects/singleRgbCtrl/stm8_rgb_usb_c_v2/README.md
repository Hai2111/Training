# STM8 RGB USB-C V2 — KiCad 10 (WIP, routed candidate, NOT released)

**Current board review:** [2026-11-17 layout repair](../reviews/REVIEW_2026-11-17-layout.md), PCB SHA256 `f60b1aa4d082caaa8645a32b0f96bd11d63084f78e21b558d8fe911a13bf38ad`. [Previous width review](../reviews/REVIEW_2026-11-17.md) and [older static review](../REVIEW.md) use earlier board revisions.

## Design intent and V1 → V2 changes
- USB-C receptacle J1, USB Full Speed through U2 CH340C, UART interface to U1 STM8S003F3P6.
- RGB output driver: Q1–Q3 AO3400A, R4–R6 series gates, R7–R9 gate pulldowns; J2 JST 4-pin `+5V,R,G,B`.
- J3 SWIM and J4 UART debug on edge; J3 pin order must match programming adapter.
- V1 fuse F1 removed in V2; D1 unidirectional VBUS TVS, cathode = `/+5V`, anode = `/GND`; **D1 exact MPN TBD**. Not a substitute for system short-circuit/current protection.
- `PWM_R` was moved from PD2/pin19 to PA3/pin10 (TIM2_CH3 default); **firmware mapping must be updated/confirmed**. PD2 has NC.
- Custom TVS symbol: `stm8_local.kicad_sym` loaded by `sym-lib-table`; update and verify D1 footprint against actual part datasheet/library.

## Current repository truth (checked by reading the board file)

| Item | Current value |
|---|---|
| Board | 30×30 mm, 2-layer F.Cu/B.Cu |
| 24 footprint placements | Placed |
| Track segments | **237** — board **has been routed** |
| Vias | **18** |
| Zone | **1**, B.Cu `/GND` (net name corrected); no saved filled-polygon cache |
| `.kicad_pro` Power pattern | `/+5V` (name corrected) |
| KiCad global minimum track width | **0.2 mm**; all 237 segments are 0.2mm |
| Power netclass width | **0.4 mm routing default**, not a hard DRC minimum unless custom rule exists |
| Native KiCad 10 DRC/ERC/parity | KiCad 10.0.4: DRC **8 clearance errors, 2 silk warnings**; ERC 0; 0 unconnected/parity issues. Reports in `../reviews/evidence/2026-11-17-layout/` |
| Approval | **NOT RELEASED** |

**Warning about prior documents:** the first V2 draft README described the placement state as `no routing/no zones`, which is **false for the current pushed board**. Root `REVIEW.md` is now based on the actual routed board and the older findings are archived separately.

## Placement feedback after routing

**Keep initial orientation:** J1 USB-C, J2 RGB, J3 SWIM, J4 UART and the MCU/USB-UART local decoupling groups. C4 VCAP, C2 V3, C1/C3 100n are relatively reasonable by actual pad-to-pad proximity; they are **not** the main reason for long routes.

**Reconsider:** Q1/Q2/Q3 and gate resistor groups near J2: `/GATE_G` has 21.92 mm/2 vias; `/GATE_B` 14.59 mm; `/LED_B` 16.63 mm. Consider U2+local bypass repositioning to reduce USB and UART congestion, then route with a continuous return-reference strategy. Measured details: [../REVIEW.md](../REVIEW.md).

**Next placement candidate**: [../PLACEMENT_V6_PLAN.md](../PLACEMENT_V6_PLAN.md), with alternative candidate A/B/C, review gates and required evidence. Preserve the current corrected PCB as the baseline for further isolated experiments.

## Outstanding decisions before manufacture
1. Select D1 exact MPN and confirm footprint pin1/pin2 polarity, reverse-standoff/ESD and clamping suitability.
2. Define LED strip/load type, maximum RGB current, external current limiting and USB source capability/short protection; then size `/+5V`/GND and driver copper.
3. Confirm UART contention scenario: whether CH340C and external UART debug J4 are simultaneously driven; confirm J3 programmer pin order and voltage.
4. Confirm firmware `PWM_R` pin PA3, VCAP/V3 capacitor value against STM8/CH340C datasheets, and correct any actual errors in schematic.
5. Run ERC/DRC/parity with **KiCad 10** against a saved candidate copy after zone refill; record actual results before claiming completion.

## Verify on a computer with KiCad 10

From this directory, with the `reports` folder created at repo root:
```powershell
New-Item -ItemType Directory -Force ..\reports | Out-Null
kicad-cli sch erc stm8_rgb_usb_c_v2.kicad_sch -o ..\reports\erc_v2.rpt
kicad-cli pcb drc stm8_rgb_usb_c_v2.kicad_pcb --refill-zones --schematic-parity --severity-all --all-track-errors -o ..\reports\drc_v2.rpt
```
Verify command flags with your installed KiCad version: https://docs.kicad.org/10.0/en/cli/cli.html.

## Training provenance / reproducibility
This repository includes `LAYOUT_RULES.md` as **design intent**, not a proven executable placer. Previous experiments noted `../experiments/v5/` and `D:\ota`, which are **not included** in the current Training repository. Therefore placement automation claims/code-state checkmarks have **not** been independently verified here. No code or absent placement scripts should be assumed runnable simply because mentioned.

**Do not overwrite** the current KiCad PCB or silently change schematic/pin/connector constraints while executing V6 experiments.
