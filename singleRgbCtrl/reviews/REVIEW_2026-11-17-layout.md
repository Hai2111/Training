# STM8 RGB USB-C V2 — scoped layout repair

Date: 2026-11-17 (Asia/Saigon). Rule source: LayoutRule commit [`6fec72f5efda069975bf50e7b56559aaa2f92e8c`](https://github.com/Hai2111/LayoutRule/commit/6fec72f5efda069975bf50e7b56559aaa2f92e8c). Input Training commit: `6a96749` (PCB SHA256 `926495726cc749f239e38e773ee726385940ee0d3b65a95f967508250ecf9569`). Output PCB SHA256: `f60b1aa4d082caaa8645a32b0f96bd11d63084f78e21b558d8fe911a13bf38ad`.

## Applied board changes

Only connected track vertices were adjusted; component positions, pads, net names, layers, widths, vias, outline, schematic and project rules remain unchanged. The existing 237 tracks and 18 vias remain. This is a local clearance repair, **not a complete placement/routing redesign**.

| Net/area | Change | Reason |
|---|---|---|
| `/LED_B`, `/LED_R` at J2 | Moved three shared route vertices away from J2 +5V pad | Clear three J2 power/output conflicts without moving the connector (LayoutRule A04, R rules) |
| `/PWM_B` near +5V via | Raised two shared B.Cu route vertices by 0.1246 mm | Clear three PWM/power conflicts without changing via count |
| `/+5V` at U1 and R1 | Moved the connected branch point at U1 pin 9 and raised the horizontal segment near R1 | Clear three power/signal conflicts while preserving width and connectivity |
| `/GND` at +5V via and U2 | Shifted two connected GND route sections | Clear two power/GND conflicts |

The small detours add 0.156 mm on `/LED_B`, 0.068 mm on `/LED_R`, 0.183 mm on `/PWM_B`, and 0.241 mm on `/GND`; `/+5V` is 0.014 mm shorter. No via was added. These length changes are geometric; they do not establish current or return path quality.

## Native verification

KiCad CLI 10.0.4 with zone refill in memory and schematic parity. [DRC JSON](evidence/2026-11-17-layout/drc.json) and [ERC JSON](evidence/2026-11-17-layout/erc.json) are tied to the output PCB SHA above.

| Check | Before | After |
|---|---:|---:|
| DRC clearance errors | 19 | **8** |
| DRC silk edge warnings | 2 | 2 |
| New DRC item pairs | — | **0** |
| Underwidth tracks | 0 | 0 |
| Unconnected items / schematic parity issues / ERC violations | 0 / 0 / 0 | 0 / 0 / 0 |

`routing/static_gate.py` passes. KiCad DRC still **fails**; do not fabricate release approval from the lower count.

## Rejected experiments and remaining work

- Trial moves of R5 toward Q2 and R6 toward Q3 reduced selected gate lengths in some runs, but introduced courtyard, short, underwidth or unconnected errors. Freerouting also changed protected +5V via drill sizes in scoped trials. None of those candidate boards was promoted.
- Remaining clearance errors are concentrated at `/UART_TX` around R3 and the +5V via/trace beside U2. This area needs a deliberate reroute and possibly a revised U2/R3 floorplan, with the CH340C bypass group retained. See exact coordinates and item UUIDs in the DRC JSON.
- `/GATE_G` remains 21.922 mm with 2 vias and `/GATE_B` remains 14.586 mm. `/LED_B` remains 16.790 mm. The placement concerns in the V6 plan are **not solved** by this commit.
- J1 silkscreen still has two board-edge warnings. Changing only the embedded footprint graphics caused a library footprint mismatch, so that trial was rejected.
- TVS part/footprint validation, LED current and USB power budget, firmware pin mapping and GND return path still need project-specific evidence.

Status: `SCOPED_CLEARANCE_IMPROVED`; `ERC_PASS`; `DRC_FAIL`; `RELEASE_BLOCKED`.
