"""SyringePump v4 - give J1's corner GND pads (A1, B12, A12, B1) the 0.25 mm hole clearance by trimming each pad
on the side that faces the connector's locating hole (NPTH, 0.65 mm).  Run with KiCad's Python:
    python -I trim_j1.py <in.kicad_pcb> <out.kicad_pcb> [cut_mm]
Only these four pads change; everything else is saved as loaded."""
import sys, pcbnew
src, out = sys.argv[1], sys.argv[2]
cut = float(sys.argv[3]) if len(sys.argv) > 3 else 0.10
mm, FromMM = pcbnew.ToMM, pcbnew.FromMM
b = pcbnew.LoadBoard(src)
f = b.FindFootprintByReference('J1')
holes = [p for p in f.Pads() if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH]
def bbox(p):
    r = p.GetBoundingBox(); return (mm(r.GetLeft()), mm(r.GetTop()), mm(r.GetRight()), mm(r.GetBottom()))
for p in f.Pads():
    if p.GetNumber() not in ('A1', 'B12', 'A12', 'B1'):
        continue
    x0, y0, x1, y1 = bbox(p)
    # nearest hole decides which side to trim (here the holes sit at smaller x than the pads)
    h = min(holes, key=lambda h: (mm(h.GetPosition().x) - (x0 + x1) / 2) ** 2 + (mm(h.GetPosition().y) - (y0 + y1) / 2) ** 2)
    hx = mm(h.GetPosition().x)
    assert hx < x0, 'hole is not on the -x side of the pad; adjust the script'
    w0 = x1 - x0
    s = p.GetSize()
    for axis in ('x', 'y'):                                   # whichever local axis is the board x-length
        ns = pcbnew.VECTOR2I(s.x - FromMM(cut), s.y) if axis == 'x' else pcbnew.VECTOR2I(s.x, s.y - FromMM(cut))
        p.SetSize(ns)
        nx0, _, nx1, _ = bbox(p)
        if abs((nx1 - nx0) - (w0 - cut)) < 0.005:
            break
        p.SetSize(s)
    else:
        raise SystemExit('could not find the pad length axis')
    q = p.GetPosition()
    p.SetPosition(pcbnew.VECTOR2I(q.x + FromMM(cut / 2), q.y))   # keep the +x edge where it was
    a0, _, a1, _ = bbox(p)
    print(p.GetNumber(), 'x-extent %.3f..%.3f -> %.3f..%.3f' % (x0, x1, a0, a1), 'gap to hole edge %.3f' % (a0 - (hx + mm(h.GetSize().x) / 2)))
pcbnew.SaveBoard(out, b)
print('saved', out)
