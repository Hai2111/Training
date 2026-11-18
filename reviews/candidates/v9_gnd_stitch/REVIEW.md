
## V10 — gap-fill pass (owner request, 2026-11-18)
- +68 GND vias 0.6/0.3 in free space between components (`fill.py`, 0.25 mm search grid, ≥1.5 mm between GND vias). Exclusion is now the component body (F.Fab bbox + 0.15 mm) instead of the whole courtyard; still no via under any body, inside the /+5V arch or within 0.6 mm of the edge, ≥0.2 mm copper clearance, ≥0.25 mm hole-to-hole.
- Total GND vias: 24 (owner) + 59 (V9) + 68 (V10) = 151. Render: `v10.png`.
- Static check unchanged: 0 clearance / hole / edge, 0 courtyard overlap. Board sha `23b20a98…` (CRLF on PC).
