"""SyringePump v5 - connect the new TVS D7 (SMBJ15A) across the adapter input with pcbkit.
Input: board after the pcbnew step (D7 placed at 91.44,45.32, nets assigned, no copper yet).
Run: <venv python> layout_v5.py <in.kicad_pcb> <out.kicad_pcb>
"""
import sys
import os
_d = os.path.dirname(os.path.abspath(__file__))
while _d and not os.path.exists(os.path.join(_d, 'pcbkit.py')) and os.path.dirname(_d) != _d:
    _d = os.path.dirname(_d)
sys.path.insert(0, _d)   # Training root, where pcbkit.py lives
import numpy as np, cv2, pcbkit
from pcbkit import Board, F, B, Router, write

def _insert_before_top_level_zones(txt, block):
    """pcbkit matches '\\t(zone\\n' which also hits a zone nested in a footprint (ESP32 antenna keep-out)."""
    z = txt.find('\n\t(zone\n')
    z = txt.rfind(')') if z < 0 else z + 1
    return txt[:z] + block + txt[z:]
pcbkit.insert_before_zones = _insert_before_top_level_zones

src, out = sys.argv[1], sys.argv[2]
b = Board(src); b.keep_existing_copper()
for z in b.zones:                       # pcbkit expects the ground net to be called '/GND'
    if z['net'] == 'GND':
        z['net'] = '/GND'
r = Router(b, grid=0.1, b_cost=1.5, via_cost=6.0)
bf = np.zeros((r.gr.ny, r.gr.nx), np.uint8)
for p in b.pads():
    if p['ref'].startswith('TP'):
        ix, iy = r.gr.cell(p['ax'], p['ay'])
        cv2.circle(bf, (ix, iy), int((max(p['aw'], p['ah']) / 2 + 0.55) / r.gr.g) + 1, 1, -1)
r.bf = bf.astype(bool)
ok = r.route('Adapter_+12V', 'D7.1', 'J4.1', 0.8, layers=(F,), allow_via=False, extra_cl=0.0)
print('Adapter_+12V D7.1 -> J4.1:', 'routed' if ok else 'FAILED')
write(b, out)
