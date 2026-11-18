import sys, re, pcbnew
d, x, y, rot = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
pcb_path = f'{d}/dual_syringe_pump.kicad_pcb'
sch = open(f'{d}/battery_charger.kicad_sch', encoding='utf-8').read()
b = pcbnew.LoadBoard(pcb_path)
mm, FromMM = pcbnew.ToMM, pcbnew.FromMM
i = sch.index('(property "Reference" "D7"'); s = sch.rindex('(uuid "', 0, i)
uid = re.match(r'\(uuid "([0-9a-f-]{36})"', sch[s:]).group(1)
d5 = b.FindFootprintByReference('D5')
f = pcbnew.Cast_to_FOOTPRINT(d5.Duplicate(False))
f.SetReference('D7'); f.SetValue('SMBJ13A')
f.SetPosition(pcbnew.VECTOR2I(FromMM(x), FromMM(y)))
f.SetOrientationDegrees(rot)
d5_path = d5.GetPath().AsString()                      # '/<sheet uuid>/<symbol uuid>'
f.SetPath(pcbnew.KIID_PATH(d5_path.rsplit('/', 1)[0] + '/' + uid))
nets = {'1': b.FindNet('Adapter_+12V'), '2': b.FindNet('GND')}
for p in f.Pads():
    p.SetNet(nets[p.GetNumber()])
b.Add(f)
b.BuildListOfNets()
pcbnew.SaveBoard(pcb_path, b)
for p in f.Pads():
    q = p.GetPosition(); print('pad', p.GetNumber(), p.GetNetname(), round(mm(q.x), 2), round(mm(q.y), 2))
