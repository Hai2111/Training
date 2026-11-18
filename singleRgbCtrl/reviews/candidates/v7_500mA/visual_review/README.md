# Visual review map

Color key in every image: F.Cu red, B.Cu blue, pads yellow, vias purple and
F.Fab component bodies green. Net names are printed on tracks so a crop answers
both “where is the copper?” and “which net is it?”.

| Image | Meaning / review question |
| --- | --- |
| `00_full_board.png` | Board-wide topology, long detours and reference-layer slots. |
| `01_usb_power.png` | J1, CC resistors, D1 and C5; inspect USB pair, VBUS and surge-return geometry. |
| `02_uart_mcu.png` | U2/U1/J3/J4, decoupling and the repaired NRST/+5 V layer changes. |
| `03_led_mosfet.png` | J2, Q1-Q3 and gate networks; inspect load loops and gate-resistor placement. |
| `04_focus_R2.png` | Tight same-layer body-corridor check for R2. |
| `05_focus_C2.png` | Tight same-layer body-corridor and local-return check for C2. |
| `06_focus_C4.png` | C4 body corridor and the new GND stitch outside its body. |
| `07_focus_R4.png` | R4 body corridor and Q1 gate route. |
| `08_focus_R6.png` | R6 body corridor, Q3 gate route and the B.Cu PWM_B transition. |
| `09_focus_R8.png` | R8 body corridor and Q2 gate pull-down route. |

Review outcome: no unrelated F.Cu trace crosses the F.Fab body corridor of the
cropped two-pad passives. Blue copper visible below a front-side body is on the
opposite layer, not a same-layer under-body route.

