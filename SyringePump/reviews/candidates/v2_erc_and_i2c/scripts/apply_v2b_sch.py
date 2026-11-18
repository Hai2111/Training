"""v2 step 2: drop the two no-connect markers that sat on U1 IO15/IO16 (now wired to /SDA2, /SCL2)."""
import sys, re
fn = f'{sys.argv[1]}/dual_syringe_pump.kicad_sch'
t = open(fn, newline='', encoding='utf-8').read()
NL = '\r\n'
for y in ('74.93', '77.47'):
    pat = re.compile(r'\t\(no_connect' + NL + r'\t\t\(at 27\.94 ' + re.escape(y) + r'\)' + NL + r'\t\t\(uuid "[0-9a-f-]{36}"\)' + NL + r'\t\)' + NL)
    assert len(pat.findall(t)) == 1, y
    t = pat.sub('', t)
open(fn, 'w', newline='', encoding='utf-8').write(t)
print('ok')
