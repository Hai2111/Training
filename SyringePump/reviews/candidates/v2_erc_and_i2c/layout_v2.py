"""SyringePump v2 - route the second I2C bus (J3 -> U1 IO15/IO16) with pcbkit.

Input  : board after the pcbnew step (J3 branch cut, R26/R27 added, nets assigned; no copper for the new nets yet).
Output : candidate board with /SDA2, /SCL2 and the R26/R27 +3.3V pull-up feeds routed.
Run    : <venv python> layout_v2.py <in.kicad_pcb> <out.kicad_pcb>
A* is only a helper here (priority P3: slow I2C); check/DRC decide, never this script.
"""
import sys, os
import os
_d = os.path.dirname(os.path.abspath(__file__))
while _d and not os.path.exists(os.path.join(_d, 'pcbkit.py')) and os.path.dirname(_d) != _d:
    _d = os.path.dirname(_d)
sys.path.insert(0, _d)   # Training root, where pcbkit.py lives
from pcbkit import Board, F, B, Router, write, check, render

import pcbkit

def _insert_before_top_level_zones(txt, block):
    """pcbkit's version searches '\\t(zone\\n', which also matches a zone nested inside a footprint (the ESP32-S3
    footprint carries an antenna keep-out) and puts the new copper inside U1. Match only a top-level zone."""
    z = txt.find('\n\t(zone\n')
    z = txt.rfind(')') if z < 0 else z + 1
    return txt[:z] + block + txt[z:]

pcbkit.insert_before_zones = _insert_before_top_level_zones   # proposed upstream fix, see REVIEW.md

src, out = sys.argv[1], sys.argv[2]
b = Board(src)
print('courtyard conflicts:', b.place_check(skip_edge=['J1', 'J2', 'J3', 'J4', 'U1']))
b.keep_existing_copper()
# pcbkit assumes the ground net is '/GND'; this project calls it 'GND'. Tell the router that zones on GND are
# the ground plane (in memory only - zone text in the file is not rewritten).
for z in b.zones:
    if z['net'] == 'GND':
        z['net'] = '/GND'
# grid 0.1 / width 0.2 / low via cost were needed: with the defaults (0.05 grid, 0.3 mm) the corridor to U1 is closed.
r = Router(b, grid=0.1, b_cost=1.5, via_cost=6.0)
# the router ignores SMD pads on B.Cu; the test points (TP*) have a rear pad, so keep B.Cu tracks away from them
import numpy as np, cv2
bf = np.zeros((r.gr.ny, r.gr.nx), np.uint8)
for p in b.pads():
    if p['ref'].startswith('TP'):
        ix, iy = r.gr.cell(p['ax'], p['ay'])
        cv2.circle(bf, (ix, iy), int((max(p['aw'], p['ah']) / 2 + 0.55) / r.gr.g) + 1, 1, -1)
r.bf = bf.astype(bool)
W = 0.2
ok = {}
# pull-ups first (short), then the long run to the MCU
ok['SDA2 J3->R26'] = r.route('/SDA2', 'J3.5', 'R26.2', W, layers=(F, B), allow_via=True, extra_cl=0.0)
ok['SCL2 J3->R27'] = r.route('/SCL2', 'J3.4', 'R27.2', W, layers=(F, B), allow_via=True, extra_cl=0.0)
ok['+3.3V R26'] = r.route('+3.3V', 'R26.1', 'J2.1', 0.3, layers=(F, B), allow_via=True)
ok['+3.3V R27'] = r.route('+3.3V', 'R27.1', 'J2.1', 0.3, layers=(F, B), allow_via=True)
ok['SDA2 ->U1.8'] = r.route('/SDA2', 'tree', 'U1.8', W, layers=(F, B), allow_via=True, extra_cl=0.0, max_exp=6_000_000)
ok['SCL2 ->U1.9'] = r.route('/SCL2', 'tree', 'U1.9', W, layers=(F, B), allow_via=True, extra_cl=0.0, max_exp=6_000_000)
for k, v in ok.items():
    print(f'{k:16s}', 'routed' if v else 'FAILED')
write(b, out)
if len(sys.argv) > 3:
    render(b, os.path.splitext(out)[0] + '.png', 'SyringePump v2 (scripted)', region=tuple(map(float, sys.argv[3].split(','))))
