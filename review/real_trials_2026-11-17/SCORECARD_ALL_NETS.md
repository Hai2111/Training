# First actual routed layout score — owner review required

Date: 2026-11-17 Asia/Bangkok. **NOT A PASS**. This scorecard is based on actual KiCad 10.0.8 exports/imports + Freerouting 2.5.0; all three KiCad DRC text reports were inspected, all 21 Training routed nets compared. The original `main` board remains unchanged; candidate generated/committed on an experiment branch only.

## Before / after (KiCad source, NOT schematic montage)

| Criterion | B00 GitHub baseline | T01 Q2 locked / Q3 moved | T02 grouped RGB |
|---|---:|---:|---:|
| Footprints | 24 | 24 | 24 |
| Routed nets | 21 | 21 | 21 |
| Copper segments | 237 | 208 | 213 |
| Vias | 18 | 16 | 15 |
| Approx straight-segment length | 363.77mm | 311.72mm | 305.92mm |
| Native DRC total findings (includes environment warnings) | 77 | 53 | 63 |
| Track width under 0.2mm | 32 | 27 | 35 |
| Copper clearance findings | 19 | 0 | 2 |
| Footprint-library warning (CI environment) | 24 | 24 | 24 |
| Silkscreen edge warnings | 2 | 2 | 2 |
| Unconnected pads | 0 | 0 | 0 |
| Right-angle 2-segment elbows (owner style) | 10 | 18 | 18 |
| Native DRC pass | **NO** | **NO** | **NO** |

**CRITICAL:** Sum of /GND segment lengths across boards with a ground zone is **not** a direct return-path metric; decreased total copper length does not establish better layout. Freerouting candidate may change path architecture and zone/thermal behavior, which require independent checks. Board manufacturer min 0.2mm remains violated in both trials; reject both as final.

## All 21 nets: straight routed length (mm), not airwire

| Net | B00 | T01 | T02 | Vias T01 | Vias T02 |
|---|---:|---:|---:|---:|---:|
| /+5V | 60.00 | 65.82 | 59.38 | 2 | 1 |
| /CC1 | 2.33 | 2.33 | 2.33 | 0 | 0 |
| /CC2 | 13.36 | 7.01 | 7.01 | 2 | 2 |
| /GATE_B | 14.59 | 4.74 | 5.37 | 0 | 0 |
| /GATE_G | 21.92 | 28.16 | 4.30 | 2 | 0 |
| /GATE_R | 4.31 | 4.31 | 4.31 | 0 | 0 |
| /GND | 112.50 | 46.57 | 57.94 | 4 | 3 |
| /LED_B | 16.63 | 4.93 | 4.89 | 0 | 0 |
| /LED_G | 6.91 | 6.91 | 6.92 | 0 | 0 |
| /LED_R | 8.15 | 8.21 | 8.21 | 0 | 0 |
| /NRST | 11.76 | 16.94 | 11.10 | 1 | 1 |
| /PWM_B | 11.98 | 19.34 | 22.66 | 2 | 2 |
| /PWM_G | 1.59 | 1.59 | 26.01 | 0 | 2 |
| /PWM_R | 5.04 | 5.04 | 5.04 | 0 | 0 |
| /SWIM | 3.81 | 3.81 | 3.81 | 0 | 0 |
| /UART_RX | 19.17 | 17.47 | 17.48 | 0 | 0 |
| /UART_TX | 17.83 | 31.77 | 22.37 | 1 | 2 |
| /USB_DM | 14.65 | 13.03 | 13.03 | 2 | 2 |
| /USB_DP | 12.92 | 19.41 | 19.41 | 0 | 0 |
| /V3 | 2.41 | 2.41 | 2.41 | 0 | 0 |
| /VCAP | 1.91 | 1.91 | 1.91 | 0 | 0 |

## What can and cannot be learned

- **T01 positive local gain:** /LED_B improves 16.63→4.93mm and /GATE_B 14.59→4.74mm, 0 native DRC clearance findings, 0 unconnected; but /UART_TX 17.83→31.77mm, /USB_DP 12.92→19.41mm and /GATE_G 21.92→28.16mm. One block improved, other important paths regressed.
- **T02 counterexample:** /GATE_G 21.92→4.30mm sounds promising, but /PWM_G 1.59→26.01mm (moved the long connection upstream); /PWM_B 11.98→22.66mm. No acceptance based on isolated gate length.
- Both candidates violate the project's 0.2mm minimum and the owner's 90-degree trace style (18 90° elbows each versus baseline 10). Rule documents did **not** cause Freerouting to avoid such geometry. This is evidence of **rule-to-router execution gap**.
- 24 footprint-library warnings are mainly CI installation/footprint configuration, not proven copper faults; must be fixed in environment before comparing 3D/footprint parity.
- **B.Cu ground plane and USB return risk:** zone refill DRC ran, but no quantitative return-current/crossing reference measurement. Power current budget and D1 MPN still unknown. Do not certify as best layout.
- **Not scored against newer owner-local PCB** with all 237 segments previously at 0.20mm. The GitHub board is an older revision; compare only within this same old baseline.

## Implementation / reproducibility

- Branch: `experiments/routed-visual-score-2026-11-17`.
- `routing/real_kicad_trials.py` runs real KiCad10 `pcbnew.ExportSpecctraDSN()`, Freerouting v2.5.0 CLI, `pcbnew.ImportSpecctraSES()`, KiCad SVG and native KiCad PCB DRC with schematic parity and zone refill.
- CI: https://github.com/Hai2111/Training/actions/runs/43980192711
- Source snapshot: 160,520 bytes, SHA256 `485e9ccc32ee8e5d3be2473085f8506293a9b1c526966d8d5da58e99bed9ec10`.
- T01 candidate SHA256 `e31a637a652a07ac976315fb6ccb5e35d9895a2e86404d99e82d3000e265d18c`.
- T02 candidate SHA256 `4a7eeb6ac23b2206794e33aecadbe8381f9d9ab393a3fe203d097db1a3957c23`.
- Evidence: `review/real_trials_2026-11-17/{B00_baseline,T01_Q2_locked,T02_RGB_grouped}/` includes native SVG front/back and DRC logs; T01/T02 additionally include KiCad PCB, DSN, SES, Freerouting logs.

**Decision for owner score:** T01 is a possible placement-learning example but is NOT a valid improvement in all domains. T02 is a strong negative example of blind series-gate-resistor optimization. Neither should be merged to `main` or promoted into rulebook as validated success.
