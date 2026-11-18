"""SyringePump v7 - re-place the MCU/UI cluster and re-route every net that touches it (CLAUDE.md pha 2-3).

 1. apply placement_v7.PLACE (ESP32-S3 on the right edge, UI regrouped)
 2. rip up all copper of the nets that touch a moved part (GND: only stubs/vias at the old pad positions), plus any
    other copper that now collides with a moved part
 3. route in priority order with pcbkit's A* (K1 keep-outs enforced): driver bus -> UART -> SPI -> I2C -> boot/USB
    test -> others -> +3.3V
 4. give every moved GND pad its own stub + via and put the 3x3 via grid back under the module's exposed pad
Run: <venv python> -u layout_v7.py <stage1.kicad_pcb> <out.kicad_pcb>
"""
import sys, os, math, time, json
import os
_d = os.path.dirname(os.path.abspath(__file__))
while _d and not os.path.exists(os.path.join(_d, 'pcbkit.py')) and os.path.dirname(_d) != _d:
    _d = os.path.dirname(_d)
sys.path.insert(0, _d)   # Training root, where pcbkit.py lives
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, pcbkit
from pcbkit import Board, F, B, Router, write, keepouts
import placement_v7 as PL

def _insert_before_top_level_zones(txt, block):
    z = txt.find('\n\t(zone\n')
    z = txt.rfind(')') if z < 0 else z + 1
    return txt[:z] + block + txt[z:]
pcbkit.insert_before_zones = _insert_before_top_level_zones

src, out = sys.argv[1], sys.argv[2]
T0 = time.time()
b = Board(src); b.keep_existing_copper()
moved = set(PL.PLACE)
old_pad_xy = [(p['ax'], p['ay']) for p in b.pads() if p['ref'] in moved]
PL.place(b)
for z in b.zones:
    if z['net'] == 'GND':
        z['net'] = '/GND'
pads = b.pads()
by_net = {}
for p in pads:
    if p['net'] and p['type'] != 'np_thru_hole' and not p['net'].startswith('unconnected'):
        by_net.setdefault(p['net'], []).append(p)
moved_pads = [p for p in pads if p['ref'] in moved and p['type'] != 'np_thru_hole']
zone_nets = {z['net'] for z in b.zones}

# ---------------- 2. rip-up ----------------
rip = {p['net'] for p in moved_pads if p['net'] and not p['net'].startswith('unconnected')} - {'GND'}
# the local analog nets around the TMC2209s (VREF, 5VOUT, charge pump) run in front of the signal pins: re-route them too
for p in pads:
    if p['ref'] in ('U4', 'U5') and p['net'] and not p['net'].startswith(('unconnected', 'Net-(Steper', 'Net-(U4-BR', 'Net-(U5-BR')) \
            and p['net'] not in ('GND', 'VSYS'):
        rip.add(p['net'])
rip -= {n for n in rip if n in zone_nets}
old_w = {}
for s in b.segs:
    if s['net'] in rip:
        old_w.setdefault(s['net'], []).append(s['w'])

def near_old(pt, r):
    return any(math.dist(pt, q) < r for q in old_pad_xy)
def in_old_ep(pt):
    return 118.5 < pt[0] < 128.0 and 126.0 < pt[1] < 134.0

def pad_gap(pt, p):
    return math.hypot(max(abs(pt[0] - p['ax']) - p['aw'] / 2, 0), max(abs(pt[1] - p['ay']) - p['ah'] / 2, 0))
def seg_pts(s, step=0.25):
    n = max(1, int(math.dist(s['a'], s['b']) / step))
    return [(s['a'][0] + (s['b'][0] - s['a'][0]) * k / n, s['a'][1] + (s['b'][1] - s['a'][1]) * k / n) for k in range(n + 1)]
bodies = {r: b.body(r) for r in moved}
def hits_moved(s_net, pts, half):
    for p in moved_pads:
        if p['net'] == s_net:
            continue
        if any(pad_gap(q, p) < half + 0.25 for q in pts):
            return True
    for r, (x0, y0, x1, y1) in bodies.items():
        if r[0] in 'RCLDQ' and any(x0 - half < q[0] < x1 + half and y0 - half < q[1] < y1 + half for q in pts):
            return True
    return False

keep_s, keep_v, extra = [], [], set()
for s in b.segs:
    n = s['net']
    if n in rip:
        continue
    if n == '/GND':
        continue
    if n == 'GND':
        if near_old(s['a'], 1.3) or near_old(s['b'], 1.3) or in_old_ep(s['a']) or in_old_ep(s['b']) or hits_moved(n, seg_pts(s), s['w'] / 2):
            continue
    elif hits_moved(n, seg_pts(s), s['w'] / 2):
        extra.add(n)
    keep_s.append(s)
for v in b.vias:
    n = v['net']
    if n in rip:
        continue
    if n == 'GND' and (near_old(v['c'], 1.6) or in_old_ep(v['c']) or hits_moved(n, [v['c']], v.get('size', 0.6) / 2)):
        continue
    if n != 'GND' and hits_moved(n, [v['c']], v.get('size', 0.6) / 2):
        extra.add(n)
    keep_v.append(v)
extra = {n for n in extra if n in by_net and n not in zone_nets}
print('rip:', len(rip), 'nets; extra nets hit by new placement:', sorted(extra), flush=True)
rip |= extra
b.segs = [s for s in keep_s if s['net'] not in rip]
b.vias = [v for v in keep_v if v['net'] not in rip]

# ---------------- 3. routing ----------------
r = Router(b, grid=0.1, b_cost=1.5, via_cost=6.0, turn=0.8)
bf = np.zeros((r.gr.ny, r.gr.nx), np.uint8)
for p in pads:
    if p['ref'].startswith('TP'):
        ix, iy = r.gr.cell(p['ax'], p['ay'])
        cv2.circle(bf, (ix, iy), int((max(p['aw'], p['ah']) / 2 + 0.55) / r.gr.g) + 1, 1, -1)
r.bf = bf.astype(bool)

# --- escape stubs for fine-pitch pads (QFN 0.5 mm): a 1.3 mm stub along the pad axis, away from the IC centre ---
FINE = {}
for n in rip:
    for p in by_net.get(n, []):
        if min(p['aw'], p['ah']) <= 0.35:
            same = [q for q in pads if q['ref'] == p['ref']]
            cx = sum(q['ax'] for q in same) / len(same); cy = sum(q['ay'] for q in same) / len(same)
            d = ((1 if p['ax'] > cx else -1), 0) if p['aw'] >= p['ah'] else (0, (1 if p['ay'] > cy else -1))
            end = (round(p['ax'] + d[0] * 1.3, 3), round(p['ay'] + d[1] * 1.3, 3))
            b.seg((p['ax'], p['ay']), end, 0.2, n, F)
            FINE[p['name']] = end
print('escape stubs:', len(FINE), flush=True)
_orig_pad = Board.pad
def _pad(self, name):
    if name.startswith('STUB:'):
        e = FINE[name[5:]]; d = dict(_orig_pad(self, name[5:])); d.update(ax=e[0], ay=e[1], drill=None, type='smd'); return d
    return _orig_pad(self, name)
Board.pad = _pad

def mst(pl):
    pts = [('STUB:' + p['name'] if p['name'] in FINE else p['name'], p['ax'], p['ay']) for p in pl]
    inn, edges = {0}, []
    while len(inn) < len(pts):
        best = None
        for i in inn:
            for j in range(len(pts)):
                if j not in inn:
                    d = math.hypot(pts[i][1] - pts[j][1], pts[i][2] - pts[j][2])
                    if best is None or d < best[0]:
                        best = (d, i, j)
        inn.add(best[2]); edges.append((pts[best[1]][0], pts[best[2]][0]))
    return edges

ORDER = [
    ['STEP_1', 'DIR_1', 'EN_1', 'STEP_2', 'DIR_2', 'EN_2'],
    ['RX_TX_TMC', 'Net-(U1-IO17)'],
    ['/SPI_EN', '/CS', '/MOSI', '/SCK', '/MISO', '/DC', '/INT'],
    ['/SCL', '/SDA', '/SCL2', '/SDA2'],
    ['/esp_EN', '/esp_boot', '/RX', '/TX', 'V_bat%', '/TP_D+', '/TP_D-'],
]
seq = []
for grp in ORDER:
    seq += [n for n in grp if n in rip]
rest = sorted([n for n in rip if n not in seq and n != '+3.3V'], key=lambda n: -len(by_net.get(n, [])))
seq += rest
if '+3.3V' in rip:
    seq.append('+3.3V')

def width(n):
    if n == '+3.3V':
        return 0.5
    w = sorted(old_w.get(n, [0.25]))[len(old_w.get(n, [0.25])) // 2]
    return min(0.5, max(0.2, w))

PARAMS = [dict(w=None, via=6.0, bc=1.5, xcl=0.0, exp=2_000_000),
          dict(w=0.2, via=3.0, bc=1.0, xcl=0.0, exp=3_500_000)]
results = {}
for n in seq:
    t1 = time.time(); done = False
    for k, P in enumerate(PARAMS):
        r.via_cost, r.b_cost = P['via'], P['bc']
        w = P['w'] or width(n)
        mark_s, mark_v = len(b.segs), len(b.vias)
        ok = True
        for i, (a, c) in enumerate(mst(by_net[n])):
            if not r.route(n, a if i == 0 else 'tree', c, w, layers=(F, B), allow_via=True, extra_cl=P['xcl'], max_exp=P['exp']):
                ok = False; break
        if ok:
            done = True; break
        del b.segs[mark_s:]; del b.vias[mark_v:]
    L = sum(math.dist(s['a'], s['b']) for s in b.segs if s['net'] == n)
    results[n] = dict(routed=done, length=round(L, 1), vias=sum(1 for v in b.vias if v['net'] == n), pads=len(by_net[n]))
    print(f"{n:26s} {'ok ' if done else 'FAIL'} {L:7.1f} mm  vias {results[n]['vias']:2d}  pads {len(by_net[n]):2d}  {time.time() - t1:5.0f}s", flush=True)

# ---------------- 4. GND stubs + vias for moved parts ----------------
VR, CL = 0.3, 0.25
all_pads = pads
def legal(p, own_pad=None):
    x, y = p
    X0, Y0, X1, Y1 = b.outline
    if x - X0 < 0.65 or X1 - x < 0.65 or y - Y0 < 0.65 or Y1 - y < 0.65:
        return False
    for s in b.segs:
        if s['net'] != 'GND':
            for q in (s['a'], s['b'], ((s['a'][0] + s['b'][0]) / 2, (s['a'][1] + s['b'][1]) / 2)):
                pass
    for s in b.segs:
        if s['net'] != 'GND' and pcbkit.pt_seg(p, s['a'], s['b']) < VR + CL + s['w'] / 2:
            return False
    for v in b.vias:
        d = math.dist(p, v['c'])
        if (v['net'] != 'GND' and d < VR + v.get('size', 0.6) / 2 + CL) or (v['net'] == 'GND' and d < 1.0):
            return False
    for q in all_pads:
        if q['type'] == 'np_thru_hole' or pad_gap(p, q) < VR + CL:
            return False
    for z in b.zones:
        if z['net'] not in ('/GND', 'GND') and z['pts'] and 'F.Cu' in z['layers']:
            if pcbkit_inside(z['pts'], p):
                return False
    return True
def pcbkit_inside(poly, p):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c

gnd_ok, gnd_fail = 0, []
for p in moved_pads:
    if p['net'] != 'GND' or p['ref'] == 'U1':
        continue
    if p['type'] == 'thru_hole':
        continue
    c = (p['ax'], p['ay']); placed = None
    for rad in np.arange(1.0, 2.6, 0.1):
        for ang in range(0, 360, 15):
            q = (round(c[0] + rad * math.cos(math.radians(ang)), 3), round(c[1] + rad * math.sin(math.radians(ang)), 3))
            if not legal(q):
                continue
            # the stub must not touch another net's pad or segment
            ok = True
            for t in np.linspace(0.15, 0.85, 8):
                m = (c[0] + (q[0] - c[0]) * t, c[1] + (q[1] - c[1]) * t)
                if any(pad_gap(m, o) < 0.25 + 0.15 for o in all_pads if o['ref'] != p['ref'] or o['num'] != p['num']) \
                        and not any(o['net'] == 'GND' and pad_gap(m, o) < 0.01 for o in all_pads):
                    pass
                if any(o['net'] != 'GND' and pad_gap(m, o) < 0.4 for o in all_pads):
                    ok = False; break
                if any(s['net'] != 'GND' and pcbkit.pt_seg(m, s['a'], s['b']) < 0.15 + 0.2 + s['w'] / 2 for s in b.segs):
                    ok = False; break
            if ok:
                placed = q; break
        if placed:
            break
    if placed:
        b.seg(c, placed, 0.3, 'GND', F); b.via(placed, 'GND'); gnd_ok += 1
    else:
        gnd_fail.append(p['name'])
print('GND stubs placed:', gnd_ok, 'failed:', gnd_fail, flush=True)
ep = next(p for p in pads if p['ref'] == 'U1' and p['num'] == '41')
for dx in (-1.2, 0, 1.2):
    for dy in (-1.2, 0, 1.2):
        b.via((round(ep['ax'] + dx, 3), round(ep['ay'] + dy, 3)), 'GND')
print('EP via grid at', round(ep['ax'], 2), round(ep['ay'], 2))

for z in b.zones:                       # restore the real net name (memory only anyway)
    if z['net'] == '/GND':
        z['net'] = 'GND'
write(b, out)
json.dump(dict(results=results, gnd_fail=gnd_fail, rip=sorted(rip), seconds=round(time.time() - T0)), open(out + '.log.json', 'w'), indent=1)
print('done', len(results), 'nets; failures:', [n for n, v in results.items() if not v['routed']], f'{time.time() - T0:.0f}s', flush=True)
