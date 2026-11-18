"""v5: add a TVS diode D7 (SMBJ13A) across the 12 V adapter input (Adapter_+12V -> GND) in the battery_charger sheet."""
import sys, re, uuid
d, rot = sys.argv[1], int(sys.argv[2])
NL = '\r\n'
fn = f'{d}/battery_charger.kicad_sch'
t = open(fn, newline='', encoding='utf-8').read()
nu = lambda: str(uuid.uuid4())
X, Y = 20.32, 50.8
span = 3.81

def block_at(t, idx):
    s = t.rindex('\t(symbol' + NL, 0, idx)
    e = t.index(NL + '\t)' + NL, idx) + len(NL + '\t)' + NL)
    return t[s:e]

def clone(blk, old_ref, new_ref, x, y, r):
    b = re.sub(r'\(uuid "[0-9a-f-]{36}"\)', lambda m: f'(uuid "{nu()}")', blk)
    b = b.replace(f'"{old_ref}"', f'"{new_ref}"')
    b = b.replace('\t\t(mirror x)' + NL, '').replace('\t\t(mirror y)' + NL, '')
    b = re.sub(r'\(at -?[\d.]+ -?[\d.]+ (?:0|90|180|270)\)(\s+\(unit)', lambda m: f'(at {x} {y} {r}){m.group(1)}', b, count=1)
    return b

# diode template: D6 (1N5822 symbol)
d6 = block_at(t, t.index('(property "Reference" "D6"'))
d7 = clone(d6, 'D6', 'D7', X, Y, rot)
d7 = re.sub(r'(\(property "Value" ")[^"]*(")', r'\g<1>SMBJ13A\g<2>', d7, count=1)
d7 = re.sub(r'(\(property "Footprint" ")[^"]*(")', r'\g<1>Diode_SMD:D_SMA-SMB_Universal_Handsoldering\g<2>', d7, count=1)
d7_uuid = re.search(r'\(uuid "([0-9a-f-]{36})"\)', d7).group(1)
# power symbol templates
p12 = None
for m in re.finditer(r'\(lib_id "power:\+12V"\)', t):
    blk = block_at(t, m.start())
    if '(property "Value" "Adapter_+12V"' in blk:
        p12 = blk; break
assert p12, 'no Adapter_+12V template'
gm = re.search(r'\(lib_id "power:GND"\)', t)
pg = block_at(t, gm.start())
ref12 = re.search(r'\(property "Reference" "(#PWR\d+)"', p12).group(1)
refg = re.search(r'\(property "Reference" "(#PWR\d+)"', pg).group(1)
top, bot = Y - span, Y + span
# measured with the netlist: for rot 90 the cathode (pin 1) end is at the bottom (y + 3.81)
blocks = d7 + clone(p12, ref12, '#PWR201', X, bot if rot == 90 else top, 0) + clone(pg, refg, '#PWR202', X, top if rot == 90 else bot, 0)
k = t.find('\t(sheet_instances')
if k < 0:
    k = t.index('\t(embedded_fonts') if '\t(embedded_fonts' in t else t.rindex(')')
t = t[:k] + blocks + t[k:]
open(fn, 'w', newline='', encoding='utf-8').write(t)
print('ok', d7_uuid)
