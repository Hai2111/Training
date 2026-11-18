"""SyringePump v6 - rip-up & re-route pass driven by CLAUDE.md (K1: no trace under a component body; P1/P2/P3 order).

For every eligible net, one at a time: remove its copper, route its pads again with pcbkit's A* (which keeps out of body
keep-outs, other nets' copper, holes, edges), and keep the new route only if it is K1-clean and not worse than the old
one (shorter by > 10 % or the old one broke K1). Otherwise the old copper is restored, so the board stays valid after
every step. Wide trunks (> 0.5 mm), zone-fed nets, GND and motor-phase nets are left alone.

Run: <venv python> -u layout_v6.py <in.kicad_pcb> <out.kicad_pcb> [max_nets]
"""
import sys, math, time, json
import os
_d = os.path.dirname(os.path.abspath(__file__))
while _d and not os.path.exists(os.path.join(_d, 'pcbkit.py')) and os.path.dirname(_d) != _d:
    _d = os.path.dirname(_d)
sys.path.insert(0, _d)   # Training root, where pcbkit.py lives
import numpy as np, cv2, pcbkit
from pcbkit import Board, F, B, Router, write, check, keepouts

def _insert_before_top_level_zones(txt, block):
    """pcbkit matches '\\t(zone\\n' which also hits a zone nested in a footprint (ESP32 antenna keep-out)."""
    z = txt.find('\n\t(zone\n')
    z = txt.rfind(')') if z < 0 else z + 1
    return txt[:z] + block + txt[z:]
pcbkit.insert_before_zones = _insert_before_top_level_zones

src, out = sys.argv[1], sys.argv[2]
max_nets = int(sys.argv[3]) if len(sys.argv) > 3 else 999
t0 = time.time()
b = Board(src); b.keep_existing_copper()
for z in b.zones:                       # pcbkit expects the ground net to be called '/GND'
    if z['net'] == 'GND':
        z['net'] = '/GND'
zone_nets = {z['net'] for z in b.zones}

r = Router(b, grid=0.1, b_cost=1.5, via_cost=6.0, turn=0.6)
bf = np.zeros((r.gr.ny, r.gr.nx), np.uint8)
for p in b.pads():
    if p['ref'].startswith('TP'):
        ix, iy = r.gr.cell(p['ax'], p['ay'])
        cv2.circle(bf, (ix, iy), int((max(p['aw'], p['ah']) / 2 + 0.55) / r.gr.g) + 1, 1, -1)
r.bf = bf.astype(bool)

def under_body_nets():
    res = check(b, plane_nets=('GND',), verbose=False)
    cnt = {}
    for ref, seg, net in res['under_body']:
        cnt[net] = cnt.get(net, 0) + 1
    return cnt, res
k1_before, res_before = under_body_nets()
print('K1 before:', sum(k1_before.values()), 'in', len(k1_before), 'nets', flush=True)

def net_len(n):
    return sum(math.dist(s['a'], s['b']) for s in b.segs if s['net'] == n)

pads_by_net = {}
for p in b.pads():
    if p['net'] and p['type'] != 'np_thru_hole' and not p['net'].startswith('unconnected'):
        pads_by_net.setdefault(p['net'], []).append(p)

def eligible(n):
    if n == 'GND' or n in zone_nets or n.startswith('Net-(Steper') or len(pads_by_net.get(n, [])) < 2:
        return False
    ws = [s['w'] for s in b.segs if s['net'] == n]
    return bool(ws) and max(ws) <= 0.5

nets = [n for n in pads_by_net if eligible(n)]
# nets that break K1 first, then the longest ones
nets.sort(key=lambda n: (-(k1_before.get(n, 0) > 0), -net_len(n)))
nets = nets[:max_nets]
print('eligible nets:', len(nets), flush=True)

def mst(pads):
    pts = [(p['name'], p['ax'], p['ay']) for p in pads]
    inn, edges = {0}, []
    while len(inn) < len(pts):
        best = None
        for i in inn:
            for j in range(len(pts)):
                if j in inn:
                    continue
                d = math.hypot(pts[i][1] - pts[j][1], pts[i][2] - pts[j][2])
                if best is None or d < best[0]:
                    best = (d, i, j)
        inn.add(best[2]); edges.append((pts[best[1]][0], pts[best[2]][0]))
    return edges

log = []
accepted = 0
for n in nets:
    old_s = [s for s in b.segs if s['net'] == n]
    old_v = [v for v in b.vias if v['net'] == n]
    old_len = sum(math.dist(s['a'], s['b']) for s in old_s)
    w = min(0.5, max(0.2, sorted(s['w'] for s in old_s)[len(old_s) // 2]))
    b.segs = [s for s in b.segs if s['net'] != n]; b.vias = [v for v in b.vias if v['net'] != n]
    ok = True; t1 = time.time()
    for k, (a, c) in enumerate(mst(pads_by_net[n])):
        ok = r.route(n, a if k == 0 else 'tree', c, w, layers=(F, B), allow_via=True, extra_cl=0.0, max_exp=1_500_000)
        if not ok:
            break
    new_len = net_len(n); nv = sum(1 for v in b.vias if v['net'] == n)
    better = ok and ((k1_before.get(n, 0) > 0 and new_len < old_len * 1.6) or new_len < old_len * 0.9 and nv <= len(old_v) + 1)
    if better:
        accepted += 1
        log.append(dict(net=n, status='rerouted', old=round(old_len, 1), new=round(new_len, 1), vias=(len(old_v), nv), k1_old=k1_before.get(n, 0)))
    else:
        b.segs = [s for s in b.segs if s['net'] != n] + old_s
        b.vias = [v for v in b.vias if v['net'] != n] + old_v
        log.append(dict(net=n, status='kept' if ok else 'route-failed', old=round(old_len, 1), new=round(new_len, 1) if ok else None, k1_old=k1_before.get(n, 0)))
    print(f"{n:28s} {log[-1]['status']:12s} old {old_len:6.1f} -> new {new_len:6.1f}  vias {len(old_v)}->{nv}  k1_old {k1_before.get(n, 0)}  {time.time() - t1:5.0f}s", flush=True)

k1_after, res_after = under_body_nets()
print('K1 after:', sum(k1_after.values()), 'in', len(k1_after), 'nets; accepted', accepted, 'of', len(nets), f'in {time.time() - t0:.0f}s', flush=True)
write(b, out)
json.dump(dict(log=log, k1_before=k1_before, k1_after=k1_after), open(out + '.log.json', 'w'), indent=1)
print('written', out)
