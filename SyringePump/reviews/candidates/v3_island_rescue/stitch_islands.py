"""SyringePump v3 - rescue isolated GND copper with ONE via per island (CLAUDE.md section 7, 'island rescue').

1. find_islands.py (KiCad Python) dumps the islands KiCad's own zone filler reports -> islands.json
2. For each island pick the point farthest from the island outline that is legal for a 0.6/0.3 GND via on BOTH
   layers: >= 0.25 mm from every pad/hole, >= 0.25 mm copper gap to other-net tracks/vias on any layer, outside every
   other-net zone (F.Cu or B.Cu), >= 1.0 mm from another GND via, >= 0.65 mm from the board edge.
   Islands with no legal spot (e.g. B.Cu copper sitting under a motor-phase zone) get no via.
3. The GND pour is set to island_removal_mode 0 (always remove) so whatever could not be rescued is deleted,
   as in singleRgbCtrl.
Run: <venv python> stitch_islands.py <in.kicad_pcb> <islands.json> <out.kicad_pcb>
"""
import sys, json, math, re
import os
_d = os.path.dirname(os.path.abspath(__file__))
while _d and not os.path.exists(os.path.join(_d, 'pcbkit.py')) and os.path.dirname(_d) != _d:
    _d = os.path.dirname(_d)
sys.path.insert(0, _d)   # Training root, where pcbkit.py lives
import numpy as np, cv2
import pcbkit
from pcbkit import Board, write

def _insert_before_top_level_zones(txt, block):
    """pcbkit matches '\\t(zone\\n' which also hits a zone nested in a footprint (ESP32 antenna keep-out)."""
    z = txt.find('\n\t(zone\n')
    z = txt.rfind(')') if z < 0 else z + 1
    return txt[:z] + block + txt[z:]

pcbkit.insert_before_zones = _insert_before_top_level_zones

VR, CL = 0.3, 0.25          # via radius, copper/hole gap

def inside(poly, p):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c

def pt_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

src, jpath, out = sys.argv[1:4]
islands = json.load(open(jpath))
b = Board(src)
b.keep_existing_copper()
n0 = len(b.vias)
X0, Y0, X1, Y1 = b.outline
pads = list(b.pads())
zones = [z for z in b.zones if z['net'] != 'GND' and z['pts']]
placed = [tuple(v['c']) for v in b.vias if v['net'] == 'GND']

def legal(p):
    x, y = p
    if x - X0 < 0.65 or X1 - x < 0.65 or y - Y0 < 0.65 or Y1 - y < 0.65:
        return False
    for s in b.segs:
        if s['net'] != 'GND' and pt_seg(p, s['a'], s['b']) < VR + CL + s['w'] / 2:
            return False
    for v in b.vias:
        d = math.dist(p, v['c'])
        if v['net'] != 'GND' and d < VR + v.get('size', 0.6) / 2 + CL:
            return False
    if any(math.dist(p, q) < 1.0 for q in placed):
        return False
    for pd in pads:
        dx = max(abs(x - pd['ax']) - pd['aw'] / 2, 0); dy = max(abs(y - pd['ay']) - pd['ah'] / 2, 0)
        if math.hypot(dx, dy) < VR + CL:
            return False
    for z in zones:
        if inside(z['pts'], p):
            return False
        if min(pt_seg(p, a, c) for a, c in zip(z['pts'], z['pts'][1:] + z['pts'][:1])) < VR + CL:
            return False
    return True

chosen, none = [], []
for isl in sorted(islands, key=lambda i: -i['area']):
    if isl['layer'] != 'F.Cu':
        # a B.Cu island is only rescued if GND copper exists above it on F.Cu; here it sits under the motor-phase
        # zones (the 4.5 mm band under Steper_1/2), where a via would be dangling -> let island removal delete it.
        none.append(isl); continue
    xs = [q[0] for q in isl['pts']]; ys = [q[1] for q in isl['pts']]
    g = 0.1; x0, y0 = min(xs), min(ys)
    W, H = int((max(xs) - x0) / g) + 3, int((max(ys) - y0) / g) + 3
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array([((x - x0) / g + 1, (y - y0) / g + 1) for x, y in isl['pts']], np.int32)], 1)
    dt = cv2.distanceTransform(m, cv2.DIST_L2, 5) * g
    cand = np.argwhere(dt >= 0.35)
    order = cand[np.argsort(-dt[cand[:, 0], cand[:, 1]])]
    pick = None
    for j, i in order[:4000]:
        p = (round(x0 + (i - 1) * g, 3), round(y0 + (j - 1) * g, 3))
        if legal(p):
            pick = (p, round(float(dt[j, i]), 2)); break
    if pick:
        chosen.append((isl, pick)); placed.append(pick[0])
    else:
        none.append(isl)

print('islands', len(islands), '-> vias', len(chosen), ', no legal spot', len(none))
for isl, (p, room) in chosen:
    print(f"  {isl['layer']} {isl['area']:7.2f} mm2 -> via {p} (room {room} mm)")
for isl in none:
    xs = [q[0] for q in isl['pts']]; ys = [q[1] for q in isl['pts']]
    print(f"  NO SPOT {isl['layer']} {isl['area']} mm2 bbox {min(xs):.1f},{min(ys):.1f} {max(xs):.1f},{max(ys):.1f}")
b.vias += [dict(c=p, net='GND', size=0.6, drill=0.3) for _, (p, _) in chosen]
write(b, out)
# the rest of the islands: always remove (GND pour only)
txt = open(out, newline='', encoding='utf-8').read()
i = txt.index('(name "GND pour")')
j = txt.index('(island_removal_mode 2)', i)
assert j - i < 600
txt = txt[:j] + '(island_removal_mode 0)' + txt[j + len('(island_removal_mode 2)'):]
open(out, 'w', newline='', encoding='utf-8').write(txt)
print('vias', n0, '->', len(b.vias), '; GND pour island_removal_mode 2 -> 0')
