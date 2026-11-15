# Placement V6 Candidate A — result (2026-11-15)

**Disposition: CANDIDATE, native DRC clean; NOT merged into main.** File: `review/candidates/candidate_A.kicad_pcb`, DRC: `review/candidates/candidate_A_drc.rpt`.

Input: PCB raw SHA256 `d6a43a2db9...` (HEAD f2e2db4). Engine: Freerouting 2.5.0 + KiCad 10.0.2 via `routing/route_controller.py` (patched, see route_run report).
Moved parts only: R5 (23.0,13.5)->(4.26,26.55) next to Q2 gate; R6 (26.25,12.0)->(28.04,25.45) next to Q3 gate; R9 (28.0,25.5)->(27.14,28.45) (moved to free R6's spot; 100k pulldown). R8, Q1-Q3, J1-J4, U1, U2 unchanged.
Ripped and re-routed: /GATE_G, /GATE_B, /PWM_G, /PWM_B, /GND (R5/R6/R9 pads touch them; /GND needed because an old GND track blocked the Q2 gate area).

| Net | Baseline | Candidate A |
|---|---|---|
| GATE_G (R5->Q2) | 21.92 mm / 2 vias | 3.73 mm / 0 |
| GATE_B (R6->Q3) | 14.59 mm / 0 | 6.18 mm / 0 |
| PWM_G | 1.59 mm / 0 | 25.16 mm / 2 vias |
| PWM_B | 12.01 mm / 2 | 20.29 mm / 0 |
| GND (F.Cu traces) | 112.64 mm / 0 | 47.73 mm / 6 vias (B.Cu zone does the rest) |
| Total copper | 364.3 mm | 304.7 mm |
| Native DRC | 0 errors, 2 silk warnings | 0 errors, 2 silk warnings; 0 unconnected; 0 parity |

Post-processing applied to Freerouting output (it ignored the 0.2 mm min): 13 segments widened 0.15 -> 0.2 mm, nudge pass for clearance, 3 /+5V via drills restored to 0.30 mm (Freerouting changed them to 0.35 and merged one /+5V segment; geometry same).

Known issues / not verified: PWM_G/PWM_B are now long (the gate series resistor sits at the gate, so the long run is on the PWM side, 20-25 mm); /PWM_B still runs between Q3 pads 1-2 and 2-3; GND zone fill and return path not inspected; no current/Vdrop check; R9 pulldown is ~2.4 mm from R6.
