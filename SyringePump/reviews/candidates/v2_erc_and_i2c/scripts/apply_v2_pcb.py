import sys, re, pcbnew
d = sys.argv[1]
pcb_path = f'{d}/dual_syringe_pump.kicad_pcb'
sch = open(f'{d}/dual_syringe_pump.kicad_sch', encoding='utf-8').read()
b = pcbnew.LoadBoard(pcb_path)
mm, FromMM = pcbnew.ToMM, pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(FromMM(x), FromMM(y))

def near(p, x, y, tol=0.06):
    return abs(mm(p.x) - x) < tol and abs(mm(p.y) - y) < tol

def find_seg(net, a, e):
    for t in b.GetTracks():
        if t.GetClass() == 'PCB_VIA' or t.GetNetname() != net:
            continue
        s, en = t.GetStart(), t.GetEnd()
        if (near(s, *a) and near(en, *e)) or (near(s, *e) and near(en, *a)):
            return t
    raise SystemExit(f'segment not found {net} {a} {e}')

# ---- 1) cut J3's branch of /SDA and /SCL (J2 junction stays on the bus) ----
targets = [find_seg(net, a, e) for net, a, e in [
    ('/SDA', (129.5, 72.98), (129.5, 82.86)), ('/SDA', (129.5, 82.86), (129.49, 82.87)),
    ('/SCL', (126.96, 72.98), (126.95, 72.99)),
    ('/SCL', (126.96, 72.98), (126.96, 71.12)), ('/SCL', (126.96, 71.12), (127.84, 70.24)),
    ('/SCL', (127.84, 70.24), (131.55, 70.24)), ('/SCL', (131.55, 70.24), (134.88, 73.57)),
    ('/SCL', (134.88, 73.57), (134.88, 76.53)),
]]
# the vertical SCL leg to J2 pad 4 now starts at y=76.53 and joins a new horizontal leg to TP4
leg = find_seg('/SCL', (126.95, 72.99), (126.95, 82.87))
for t in targets:
    b.Remove(t)
if near(leg.GetStart(), 126.95, 72.99):
    leg.SetStart(V(126.95, 76.53))
else:
    leg.SetEnd(V(126.95, 76.53))
h = pcbnew.PCB_TRACK(b)
h.SetStart(V(126.95, 76.53)); h.SetEnd(V(134.88, 76.53)); h.SetWidth(FromMM(0.3))
h.SetLayer(pcbnew.F_Cu); h.SetNet(b.FindNet('/SCL'))
b.Add(h)

# ---- 2) new nets ----
def net(name):
    n = b.FindNet(name)
    if n is None:
        n = pcbnew.NETINFO_ITEM(b, name)
        b.Add(n)
    return n
n_sda2, n_scl2, n_33 = net('/SDA2'), net('/SCL2'), b.FindNet('+3.3V')

j3 = b.FindFootprintByReference('J3')
for p in j3.Pads():
    if p.GetNumber() == '4': p.SetNet(n_scl2)
    if p.GetNumber() == '5': p.SetNet(n_sda2)
u1 = b.FindFootprintByReference('U1')
for p in u1.Pads():
    if p.GetNumber() == '8': p.SetNet(n_sda2)    # IO15
    if p.GetNumber() == '9': p.SetNet(n_scl2)    # IO16

# ---- 3) pull-up resistors (clone R7 footprint) ----
def sym_uuid(ref):
    i = sch.index(f'(property "Reference" "{ref}"')
    s = sch.rindex('(uuid "', 0, i)
    return re.match(r'\(uuid "([0-9a-f-]{36})"', sch[s:]).group(1)

root = '/ee5c52c4-f8da-4392-ab5f-47f422475151'
r7 = b.FindFootprintByReference('R7')
positions = [tuple(map(float, a.split(','))) for a in sys.argv[2:4]]   # R26 x,y,rot ; R27 x,y,rot
for ref, (x, y, rot), pnet in zip(['R26', 'R27'], [p for p in positions], [n_sda2, n_scl2]):
    f = pcbnew.Cast_to_FOOTPRINT(r7.Duplicate(False))
    f.SetReference(ref)
    f.SetPosition(V(x, y))
    f.SetOrientationDegrees(rot)
    f.SetPath(pcbnew.KIID_PATH(f'{root}/{sym_uuid(ref)}'))
    for p in f.Pads():
        p.SetNet(n_33 if p.GetNumber() == '1' else pnet)
    b.Add(f)
    for fld in (f.Reference(), f.Value()):
        pass
b.BuildListOfNets()
pcbnew.SaveBoard(pcb_path, b)
print('saved')
