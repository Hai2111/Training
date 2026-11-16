# STM8 Training placement & routing experiments — 2026-11-16

**Status: REJECTED / REVIEW-ONLY**. Experiments used source PCB Git blob 9872eabddd9b3852fbf3be43290a31557d9d7bbd on Training main, **not** the owner's newer local board with every track width 0.2mm. No source PCB was overwritten.

Cloud proof: [B/C run](https://github.com/Hai2111/Training/actions/runs/43809844304), [D/E/F run](https://github.com/Hai2111/Training/actions/runs/43810270472), [G/H/I and width refinement run](https://github.com/Hai2111/Training/actions/runs/43810751567).

## Exact findings

| Trial | R3 XY (mm) | UART_RX (mm/via) | USB DP/DM (mm) | DRC errors | Reason not accepted |
| --- | --- | --- | --- | --- | --- |
| Original | 15.5,17.0 | 19.167 / 2 | 12.921 / 14.653 | 51 | 32 underwidth segments |
| A | 15.5,13.6 | 16.777 / 0 | 13.175 / 23.872 | 38 | USB_DM severe detour; NRST +12.314mm |
| B | 20.75,21.25 | 16.777 / 0 | unchanged | 34 | New R3/U1 courtyard overlap; 0.12mm +5V |
| C | 25.75,10.5 | 16.777 / 0 | unchanged | 39 | NRST length 17.371mm; +5V too narrow |
| D | 20.75,22.10 | 16.777 / 0 | unchanged | 41 | New shorts, three courtyard conflicts |
| E | 21.50,22.10 | 16.990 / 0 | unchanged | 42 | New shorts and unconnected items |
| F | 19.75,22.10 | 16.777 / 0 | unchanged | 38 | New shorts and unconnected items |
| G | 23.50,22.60 | trial generated | unchanged | 46 | New shorts R3↔PWM/GATE/LED |
| H | 24.20,22.60 | trial generated | unchanged | 47 | New shorts to R4/Q3 |
| I | 23.50,23.00 | trial generated | unchanged | 49 | New shorts to R4/LED_B |

**Width correction study G/H/I:** Widened 29 segments below 0.2mm on separate candidate copies. KiCad DRC errors became **19 / 20 / 22**, but included respectively **4 / 5 / 7 new physical shorts**, solder-mask bridges and unconnected items. Low DRC error counts do NOT outweigh shorts. All these candidates rejected.

## Engineering conclusion

- Moving R3 can eliminate the two UART_RX vias while preserving actual USB pair geometry, but no **legal** move has been verified.
- USB_DP/DM must be routed and checked as a coupled functional group; net length and parallel adjacency, reference return and physical pad topology all matter.
- KiCad courtyard and collision preflight must run **before** expensive routing; U1, J2, R4, Q3 and LED_B limit R3's legal envelope.
- Freerouting 2.5.0 plus DSN/SES produced some 0.12mm +5V narrow necks despite the project 0.2mm requirement; never accept router output without native DRC and current budgeting.
- Need multi-component-group placement/fanout planning, not optimizing a single passive in a tight layout.
- Final layout requires ERC/DRC with exact up-to-date owner board, native zone-fill, return-path/USB and current-capacity checks. Not manufacturing ready.

**Next:** Pin newest owner board SHA, use KiCad pad/courtyard collision preflight, allow legal movable group shifts, then route USB as a protected coupled group and evaluate all P0/P1/P2/P3 constraints simultaneously. Retain source and the last valid candidate; never auto-promote to canonical LayoutRule.
