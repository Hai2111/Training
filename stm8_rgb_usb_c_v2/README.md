# stm8_rgb_usb_c_v2: KiCad project (WIP, not released)

Created 2026-11-15 by Claude with owner approval. Starts from `../stm8_rgb_usb_c` plus the owner-approved changes below.

## Changes from v1

| Item | v1 | v2 |
|---|---|---|
| USB input protection | F1 500 mA fuse (VBUS → +5V) | **No fuse.** **D1** unidirectional TVS 0402, K = +5V, A = GND. Footprint `Diode_SMD:D_0402_1005Metric`, value `TVS_5V_0402`, **MPN TBD** (VRWM 5 V). |
| J1 VBUS pads | net VBUS | net **+5V** |
| PWM_R | PD2 / pin 19 (TIM2_CH3 only with option byte AFR1) | **PA3 / pin 10** (TIM2_CH3 default, DS7147). Pin 19 is no-connect. **Firmware: move PWM_R to PA3.** |
| Placement | auto-placement tests | **v5** = owner topology v4b: CH340C west at 180°, STM8 east at 0°, J1 on the top edge (mouth at the edge), J3 SWIM on the right edge, J4 UART on the left edge, D1 + C5 at the J1 VBUS pads. |

The TVS symbol is in the project-local library `stm8_local.kicad_sym` (`sym-lib-table`, nickname `STM8_Local`).

## Verification status

- Schematic ↔ PCB netlist: checked by script from schematic labels against PCB pads. All pins match. **ERC / DRC NOT RUN** (kicad-cli not available in this session).
- D1 footprint was transcribed by hand from the KiCad `D_0402_1005Metric` pattern. **Run `Tools → Update Footprints from Library` for D1** so it matches the real library.
- Placement metrics (script): signal ratsnest 154 mm, 2 crossings, 13 body crossings, 0 courtyard overlaps, 0 power-order (E1) violations. Satellites are within 3.5 mm of their target pad, except the series gate resistors R4 (4.7 mm) and R6 (7.9 mm).
- No routing. No board-level zones.

## Owner TODO in KiCad

1. Open `stm8_rgb_usb_c_v2.kicad_pro` → Schematic → **ERC**.
2. PCB → **Update Footprints from Library** (D1) → **DRC with schematic parity**.
3. Pick the D1 MPN.
4. Open review items (not changed): UART contention between J4 and CH340C, J3 pin order vs ST-LINK, V3 capacitor value, LED current limiting at J2.

Placement scripts: `../experiments/v5/` (`run_v5.py`, rule set `../experiments/tier/LAYOUT_RULES.md`).
