import sys, re, uuid
d = sys.argv[1]
U1X = float(sys.argv[2]) if len(sys.argv) > 2 else 29.21   # x of U1 IO15/IO16 pin tips
NL = '\r\n'
ROOT = '/ee5c52c4-f8da-4392-ab5f-47f422475151'
fn = f'{d}/dual_syringe_pump.kicad_sch'
t = open(fn, newline='', encoding='utf-8').read()
nu = lambda: str(uuid.uuid4())

def block_around(t, needle):
    """Return (start,end) of the top-level (symbol ...) instance that contains needle."""
    i = t.index(needle)
    s = t.rindex('\t(symbol' + NL, 0, i)
    e = t.index(NL + '\t)' + NL, i) + len(NL + '\t)' + NL)
    return s, e

def clone(block, ref_old, ref_new, x, y):
    b = re.sub(r'\(uuid "[0-9a-f-]{36}"\)', lambda m: f'(uuid "{nu()}")', block)
    b = b.replace(f'"{ref_old}"', f'"{ref_new}"')
    b = b.replace('\t\t(mirror x)' + NL, '')
    b = re.sub(r'\(at -?[\d.]+ -?[\d.]+ (?:0|90|180|270)\)(\s+\(unit)', lambda m: f'(at {x} {y} 0){m.group(1)}', b, count=1)
    return b

# 1) remove #FLG02 (power-output flag sitting on the +3.3V net that U3.VO already drives)
s, e = block_around(t, '(property "Reference" "#FLG02"')
t = t[:s] + t[e:]

# 2) CH340C V3 pin: it is the 3.3 V supply input when VCC = 3.3 V -> power_in in the embedded copy
i = t.index('(symbol "Interface_USB:CH340C"')
j = t.index('(name "V3"', i)
k = t.rindex('(pin power_out line', i, j)
assert j - k < 200
t = t[:k] + '(pin power_in line' + t[k + len('(pin power_out line'):]

# 3) PWR_FLAGs on +5V (#PWR04 pin) and +5V_buck (#PWR07 pin)
s, e = block_around(t, '(property "Reference" "#FLG01"')
flg = t[s:e]
new_blocks = ''
for n, (x, y) in enumerate([(40.64, 172.72), (48.26, 187.96)], start=101):
    b = clone(flg, '#FLG01', f'#FLG{n}', x, y)
    b = re.sub(r'\(at 31\.75 187\.96 180\)', f'(at {x} {y} 180)', b, count=1)
    new_blocks += b

# 4) second I2C bus for J3 (AS5600 has fixed address 0x36): rename J3 labels, label U1 IO15/IO16, add pull-ups
for old, new, y in [('SCL', 'SCL2', '54.61'), ('SDA', 'SDA2', '57.15')]:
    a = f'(label "{old}"{NL}\t\t(at 148.59 {y} 0)'
    assert t.count(a) == 1, (a, t.count(a))
    t = t.replace(a, f'(label "{new}"{NL}\t\t(at 148.59 {y} 0)')

def label(name, x, y, rot, just):
    return (f'\t(label "{name}"{NL}\t\t(at {x} {y} {rot}){NL}\t\t(effects{NL}\t\t\t(font{NL}\t\t\t\t(size 1.27 1.27){NL}'
            f'\t\t\t){NL}\t\t\t(justify {just}){NL}\t\t){NL}\t\t(uuid "{nu()}"){NL}\t){NL}')

new_blocks += label('SDA2', U1X, 74.93, 180, 'right bottom') + label('SCL2', U1X, 77.47, 180, 'right bottom')

rs, re_ = block_around(t, '(property "Reference" "R7"')
r7 = t[rs:re_]
ps = None
for n in range(t.count('(lib_id "power:+3.3V")')):
    pass
m = None
for mm in re.finditer(r'\(lib_id "power:\+3\.3V"\)', t):
    s2 = t.rindex('\t(symbol' + NL, 0, mm.start())
    e2 = t.index(NL + '\t)' + NL, mm.start()) + len(NL + '\t)' + NL)
    blk = t[s2:e2]
    if '(property "Value" "+3.3V"' in blk:
        m = blk
        break
assert m, 'no +3.3V template'
pref = re.search(r'\(property "Reference" "(#PWR\d+)"', m).group(1)
for idx, (x, name) in enumerate([(10.16, 'SDA2'), (15.24, 'SCL2')]):
    ref = f'R{26 + idx}'
    y = 95.25
    rb = clone(r7, 'R7', ref, x, y)
    # keep text tidy: reference/value to the right of the resistor
    rb = re.sub(r'(\(property "Reference" "R\d+"\s+\(at )[\d. -]+( 90\))', lambda q: f'{q.group(1)}{x + 2.54} {y - 1.27} 0)', rb, count=1)
    rb = re.sub(r'(\(property "Value" "5\.1k"\s+\(at )[\d. -]+( 90\))', lambda q: f'{q.group(1)}{x + 2.54} {y + 1.27} 0)', rb, count=1)
    new_blocks += rb
    pb = clone(m, pref, f'#PWR{101 + idx}', x, y - 3.81)
    new_blocks += pb
    new_blocks += label(name, x, y + 3.81, 270, 'right bottom')

# insert before the first symbol-instance block that follows lib_symbols: before '(sheet_instances'
k = t.index('\t(sheet_instances')
t = t[:k] + new_blocks + t[k:]
open(fn, 'w', newline='', encoding='utf-8').write(t)
print('ok')
