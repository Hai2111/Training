"""v7 PCB step 1 (KiCad Python): follow the schematic pin re-assignment on U1's pads and drop the zone that sat under the
old module position.  Run: python -I apply_v7_pcb.py <candidate folder>"""
import sys, pcbnew
d = sys.argv[1]
p = f'{d}/dual_syringe_pump.kicad_pcb'
b = pcbnew.LoadBoard(p)
def net(name):
    n = b.FindNet(name)
    if n is None:
        n = pcbnew.NETINFO_ITEM(b, name); b.Add(n)
    return n
NEW = {'4': 'EN_2', '6': 'DIR_1', '8': 'STEP_1', '9': 'EN_1', '24': '/SDA2', '25': '/SCL2', '31': '/SPI_EN',
       '12': 'unconnected-(U1-IO8-Pad12)', '32': '/SDA',
       '33': 'unconnected-(U1-IO40-Pad33)', '34': 'unconnected-(U1-IO41-Pad34)'}
u1 = b.FindFootprintByReference('U1')
for pad in u1.Pads():
    if pad.GetNumber() in NEW:
        pad.SetNet(net(NEW[pad.GetNumber()]))
removed = 0
for z in list(b.Zones()):
    if z.GetZoneName() == 'esp-gnd':
        b.Remove(z); removed += 1
b.BuildListOfNets()
pcbnew.SaveBoard(p, b)
print('pad nets updated:', {n: u1.FindPadByNumber(n).GetNetname() for n in NEW}, '; zones removed:', removed)
