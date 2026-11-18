
## V10 — gap-fill pass (owner request, 2026-11-18)
- +68 GND vias 0.6/0.3 in free space between components (`fill.py`, 0.25 mm search grid, ≥1.5 mm between GND vias). Exclusion is now the component body (F.Fab bbox + 0.15 mm) instead of the whole courtyard; still no via under any body, inside the /+5V arch or within 0.6 mm of the edge, ≥0.2 mm copper clearance, ≥0.25 mm hole-to-hole.
- Total GND vias: 24 (owner) + 59 (V9) + 68 (V10) = 151. Render: `v10.png`.
- Static check unchanged: 0 clearance / hole / edge, 0 courtyard overlap. Board sha `23b20a98…` (CRLF on PC).

## V11 — owner feedback: less dense, fill the empty pour areas, no via on pads (2026-11-18)
Rebuilt from the owner edit (47d360d5); all 127 V9/V10 vias dropped. `stitch2.py` rasterises the F.Cu GND pour (0.025 mm, zone clearance 0.25, min thickness 0.2) and adds:
- 26 fence vias along `/+5V` and the USB pair, 2.5 mm pitch;
- 4 island vias: every pour island ≥ 0.5 mm² with no GND via gets one (body allowed for this step only): J1 arch interior (19.925, 6.25), (20.075, 9.4), (15.15, 19.925), (17.25, 23.525). The pour under U1 is tied by fence vias at (20.15, 13.725) and (22.18, 20.65);
- 17 coverage vias so no point of the pour is more than 3.5 mm from a GND via.
Total GND vias 24 + 47 = 71 (V10 had 151). Every new via is ≥ 0.25 mm from any pad, including GND pads. One 1.1 mm² sliver (x 18.3–23.2, y 22.3–22.5, between the MCU 5 V branch and PWM_G) is too thin for a via and will be removed by KiCad.
Static check: 0 clearance / hole / edge, 0 courtyard overlap. Board sha `6b6576b5…` (CRLF on PC).

## V12 — board centred on the A4 sheet, origin set (2026-11-18)
- Owner edit on V11: MCU `/+5V` branch straightened (y = 22.0), C3 GND via moved, two island vias removed.
- Whole board translated by (+133.5, +90) mm (`recenter.py`): 30×30 outline now (133.5, 90)–(163.5, 120), centre = A4 landscape centre (148.5, 105). Footprint-internal geometry is relative and unchanged; round-trip translate back gives a byte-identical skeleton with 0 numeric difference.
- `aux_axis_origin` (drill/place origin) and `grid_origin` = board bottom-left (133.5, 120).
