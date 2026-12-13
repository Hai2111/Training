# Visual PCB review map

Source: `../stm8_rgb_usb_c_v2.kicad_pcb`, SHA256 `eb1739ebcab5500f8df73badab92e9df26c4da921cf86fabcc4588de8f8f287f`.

These PNGs are a visual-review aid, not an electrical or manufacturing simulation. They are rendered from the actual KiCad coordinates by `routing/render_review_regions.py`.

## What the picture means

- Red: F.Cu track. Blue: B.Cu track. Purple circle: via.
- Gold: copper pad; the white number is the pad number.
- Translucent green rectangle: physical component envelope derived from F.Fab. A trace from an unrelated net crossing this green area is a visual-review defect candidate.
- Bold black text: component reference such as `C2` or `R6`. Small grey text: component value.
- Text printed along a trace is its net name. The renderer labels the longest visible segment of each net/layer in a crop, so repeated short segments may not each carry a label.
- The white background is board area or the crop background. The filled GND zone is intentionally omitted so that individual tracks remain visible.

The full-board image is for orientation. Regions 1–3 review functional groups. Images 04–09 are tight evidence crops and should be inspected at 100% zoom.
`10_top_3d.png` is the independent assembly view: use it to confirm real component bodies, orientation, connector access and body overhang. It does not replace the copper maps because solder mask and 3D bodies obscure net identity.

## Manual review on 2026-11-17

The following findings were confirmed by looking at the rendered geometry, not accepted from the detector alone:

| Crop | Visual finding | Result |
|---|---|---|
| `04_focus_R2.png` | `/+5V` crosses the F.Fab body of R2 between its pads. It is unrelated to both R2 pad nets (`/CC2`, `/GND`). | Reject |
| `05_focus_C2.png` | `/UART_TX` runs vertically through the body of C2 between `/V3` and `/GND`. | Reject |
| `06_focus_C4.png` | `/UART_RX` runs vertically through the body of C4 between `/GND` and `/VCAP`. | Reject |
| `07_focus_R4.png` | `/PWM_G` runs vertically through R4; R4 belongs to `/PWM_R`–`/GATE_R`. | Reject |
| `08_focus_R6.png` | `/UART_RX` runs vertically through R6; R6 belongs to `/PWM_B`–`/GATE_B`. | Reject |
| `09_focus_R8.png` | `/PWM_G` crosses the body of R8; R8 belongs to `/GATE_G`–`/GND`. | Reject |

The wider crops also show routing quality problems that need a second placement/routing pass: very long perimeter traces, multiple routes entering dense pin fields at awkward angles, and load paths that travel much farther than the placement requires. These are visual findings; exact clearance and connectivity still come from KiCad DRC.

## Required review sequence for the next candidate

1. Open `00_full_board.png` to check placement flow and long detours.
2. Inspect USB/power, MCU/decoupling and LED/MOSFET regions separately.
3. Generate tight crops around every two-pad passive and inductor. Reject unrelated-net copper inside the F.Fab body corridor unless the footprint and assembly process explicitly allow it.
4. Compare the top copper map with a 3D/top assembly view for body overhang and connector access.
5. Only after the visual pass, run native DRC/ERC/parity and the geometry audit. A clean DRC does not override a failed visual review.
