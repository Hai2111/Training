# singleRgbCtrl — rev 1.0 (closed 2026-11-18)

Single RGB LED controller: USB-C → CH340C USB-UART → STM8S003F3P6, three AO3400A low-side drivers for one 4-pin RGB output. KiCad 10, 30 × 30 mm, 2 layers.

Archived from `Training/stm8_rgb_usb_c_v2/` (that folder is left untouched). Only the project name changed: files renamed to `singleRgbCtrl.*`, the name replaced inside `.kicad_pro/.kicad_prl/.kicad_sch/.kicad_pcb`, title block added (title, date, rev 1.0). Board geometry is identical to the source board (sha `49b868f7…`).

## Blocks
| Block | Parts |
|---|---|
| USB-C input | J1 HRO TYPE-C-31-M-12, R1/R2 5.1 k CC pull-downs, D1 VBUS TVS (0402), C5 10 µ bulk |
| USB-UART | U2 CH340C (SOIC-16), C2 1 µ V3, C1 100 n |
| MCU | U1 STM8S003F3P6 (TSSOP-20), C4 1 µ VCAP, C3 100 n, R3 10 k NRST |
| RGB driver | Q1–Q3 AO3400A, R4–R6 100 R gate, R7–R9 100 k pull-down, J2 JST-PH 4-pin `+5V, R, G, B` |
| Debug | J3 SWIM 1×4 1.27 mm, J4 UART 1×3 1.27 mm |

## Layout (final)
- Placement and priority routing from the V8 rebuild, then owner edits: `/+5V` on F.Cu with a `/+5V` zone arch over the J1 pad tips joining both VBUS pads; MCU 5 V branch straight at y = 22.
- GND: B.Cu plane + F.Cu `GND_TOP` pour (priority below the `/+5V` arch), 60 GND vias (fence along `/+5V` and the USB pair, island and coverage stitching, none on pads) + 8 signal vias (NRST, PWM_R/G/B B.Cu hops).
- Board centred on the A4 sheet: outline (133.5, 90)–(163.5, 120); aux (drill/place) origin and grid origin = board bottom-left (133.5, 120).
- Netclasses: Default 0.2 / 0.15, LED_Load 0.3 (`/LED_R/G/B`), Power 0.5 / 0.2 (`/+5V`, `/GND`).

## Known exceptions (accepted by the owner)
- `/+5V` arch and the J1 D− bridge sit under the J1 shell.
- GND stubs under Q1 and Q3 bodies, `/UART_TX` between J4 pins.
- `PWM_G` ≈ 32 mm (pin location vs load).

## Open before manufacture
1. Native KiCad 10 DRC/ERC with zones refilled — save the JSON reports next to this file.
2. D1 exact MPN and pin-1 polarity check.
3. Maximum LED current / load type and USB source limit (sizes `/+5V`, GND and driver copper).
4. Firmware pin map: `PWM_R` on PA3 (pin 10, TIM2_CH3).

History and reviews: `REVIEW.md`, `reviews/candidates/v8_claude/`, `reviews/candidates/v9_gnd_stitch/`. Earlier Training notes: `TRAINING_README.md`. Source project with owner backups: `stm8_rgb_usb_c_v2/` (`backups/`).
