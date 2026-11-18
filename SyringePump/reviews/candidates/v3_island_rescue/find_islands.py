"""List GND copper islands (filled outlines with no GND pad/via inside) using KiCad's own zone filler.
Run with KiCad's Python:  python -I find_islands.py <board.kicad_pcb> [out.json]
Read-only: the board is filled in memory and never saved."""
import sys, json, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
zs = b.Zones()
pcbnew.ZONE_FILLER(b).Fill(zs)
anch = []
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetNetname() == 'GND':
            anch.append(p.GetPosition())
for t in b.GetTracks():
    if t.GetClass() == 'PCB_VIA' and t.GetNetname() == 'GND':
        anch.append(t.GetPosition())
out = []
for z in zs:
    if z.GetNetname() != 'GND' or z.GetIsRuleArea():
        continue
    for L in (pcbnew.F_Cu, pcbnew.B_Cu):
        if not z.IsOnLayer(L):
            continue
        ps = z.GetFilledPolysList(L)
        for i in range(ps.OutlineCount()):
            ol = ps.COutline(i)
            if any(ol.PointInside(a) for a in anch):
                continue
            pts = [(mm(ol.CPoint(k).x), mm(ol.CPoint(k).y)) for k in range(ol.PointCount())]
            out.append(dict(layer=b.GetLayerName(L), area=round(abs(ol.Area()) / 1e12, 2), pts=pts))
print('islands', len(out))
for o in sorted(out, key=lambda o: -o['area']):
    xs = [p[0] for p in o['pts']]; ys = [p[1] for p in o['pts']]
    print(o['layer'], o['area'], 'mm2', 'bbox', round(min(xs), 1), round(min(ys), 1), round(max(xs), 1), round(max(ys), 1))
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], 'w'))
