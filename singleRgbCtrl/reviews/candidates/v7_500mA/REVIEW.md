# V7 500 mA placement/routing candidate

Open `stm8_rgb_usb_c_v2.kicad_pro` in this directory. This is an isolated
candidate; the PCB under `stm8_rgb_usb_c_v2/` was not overwritten.

## Result

- Native KiCad 10 DRC with zone refill and schematic parity: **0 errors, 0
  unconnected, 0 parity issues**. `drc.json` contains only the two original J1
  F.Silkscreen-to-edge warnings.
- Native ERC: **0 violations** (`erc.json`).
- Static gate: pass; 24 footprints, 254 track segments, 13 vias, one filled
  B.Cu `/GND` area, minimum width 0.20 mm.
- Geometry audit with the owner-confirmed **500 mA total USB limit**: 18 pass,
  9 needs-review, **0 fail** (`layout_audit.json`).
- J1-J4 and every pad/net assignment are unchanged. The placement comparison
  and the 15 passive-body F.Cu keepouts are recorded in
  `placement_compare.json`.

## What changed after the visual review

The first finish-only route was electrically clean but cut the B.Cu reference
with 39.87 mm of non-GND routing. Region crops showed that moving those tracks
blindly to F.Cu would cross GND, PWM_R, or the +5 V trunk. The accepted repair:

- returns NRST to F.Cu between two short B.Cu crossings;
- replaces the 15.8 mm +5 V back-layer detour with a local C3/U1 bridge;
- adds local GND stitching beside C1 and C4;
- keeps the USB pair on F.Cu with 0 vias and 0.85 mm skew;
- keeps all F.Cu tracks out of the body corridor of two-pad passives.

Total non-GND B.Cu length is now **18.78 mm** in four runs. The remaining
9.95 mm PWM_B run is retained because forcing it through the MCU/decoupling
throat caused crossings; R6 remains 1.53 mm from Q3's gate.

## Power interpretation

The owner specified 500 mA maximum for the complete USB-powered board, not
500 mA per RGB channel. Main +5 V and LED runs target 0.30 mm. Nine short +5 V
neck-down segments remain at the project's legal 0.20 mm minimum where widening
created clearance errors. The local +5 V layer bridge uses one 0.6/0.3 mm via
per transition; the calibrated audit table rates a 0.3 mm drill via at 0.8 A.
`layout_intent_500mA.json` and `layout_defaults_500mA.json` make those decisions
explicit instead of treating proposed fallback targets as universal rules.

## Remaining engineering review

- C3 supply-pad distance is 2.38 mm and its GND return proxy is 2.16 mm: both
  are inside the audit's review band but outside its preferred target.
- Q1/Q2/Q3 drain-to-J2 distances are 6.57/6.25/5.62 mm, also review-band values.
- PWM_B is the largest remaining reference-plane slot. Further reduction needs
  a wider placement change around Q3/R6/U1, not another coordinate-only trace
  edit.
- The two J1 silkscreen warnings were intentionally retained. Removing those
  footprint primitives creates a library-mismatch warning and obscures that J1
  still matches the standard library footprint.

## Evidence

- `finish_input.dsn` and `finish_output.ses`: reproducible finish-only router
  exchange with reviewed F.Cu routing locked.
- `drc.json`, `erc.json`, `static_gate.json`, `audit_pcb.json`,
  `layout_audit.json`: machine-readable checks.
- `visual_review/`: full board, functional regions and tight passive crops with
  component bodies, pad labels, layer colors and net labels visible together.

