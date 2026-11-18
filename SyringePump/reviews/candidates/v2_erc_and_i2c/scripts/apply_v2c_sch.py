"""v2 step 3: remove the two 1.27 mm stub wires that ended at the (removed) no-connect markers on U1 IO15/IO16."""
import sys, re
fn = f'{sys.argv[1]}/dual_syringe_pump.kicad_sch'
t = open(fn, newline='', encoding='utf-8').read()
NL = '\r\n'
n = 0
for y in ('74.93', '77.47'):
    pat = re.compile(r'\t\(wire' + NL + r'\t\t\(pts' + NL + r'\t\t\t\(xy (?:27\.94 ' + y + r'\) \(xy 29\.21 ' + y + r'|29\.21 ' + y + r'\) \(xy 27\.94 ' + y + r')\)' + NL +
                     r'\t\t\)' + NL + r'\t\t\(stroke' + NL + r'(?:\t\t\t.*' + NL + r')*?\t\t\)' + NL + r'\t\t\(uuid "[0-9a-f-]{36}"\)' + NL + r'\t\)' + NL)
    m = pat.findall(t)
    assert len(m) == 1, (y, len(m))
    t = pat.sub('', t); n += 1
open(fn, 'w', newline='', encoding='utf-8').write(t)
print('removed', n, 'stub wires')
