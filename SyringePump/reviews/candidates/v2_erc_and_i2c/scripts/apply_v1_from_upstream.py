import sys, uuid, io
d = sys.argv[1]  # candidate folder
NL = '\r\n'

def rd(n):
    with open(f'{d}/{n}', newline='', encoding='utf-8') as f:
        return f.read()

def wr(n, t):
    with open(f'{d}/{n}', 'w', newline='', encoding='utf-8') as f:
        f.write(t)

def set_value(t, ref, old, new):
    """Change the Value property of the symbol/footprint whose Reference is ref."""
    key = f'(property "Reference" "{ref}"'
    assert t.count(key) == 1, (ref, t.count(key))
    i = t.index(key)
    vkey = '(property "Value" "'
    j = t.index(vkey, i)
    assert j - i < 1500, (ref, 'Value too far from Reference')
    k = j + len(vkey)
    e = t.index('"', k)
    assert t[k:e] == old, (ref, t[k:e], old)
    return t[:k] + new + t[e:]

def rep(t, old, new, count=1):
    assert t.count(old) == count, (old[:50], t.count(old))
    return t.replace(old, new)

# ---- schematic: button labels (SW1 is wired to EN, SW2 to IO0) ----
s = rd('dual_syringe_pump.kicad_sch')
s = set_value(s, 'SW1', 'boot', 'reset')
s = set_value(s, 'SW2', 'reset', 'boot')
wr('dual_syringe_pump.kicad_sch', s)

# ---- schematic: battery sense divider + FB pot ----
s = rd('battery_charger.kicad_sch')
s = set_value(s, 'R24', '2M', '200k')
s = set_value(s, 'R25', '1M', '100k')
s = set_value(s, 'C38', '0.1nF', '100nF')
# RV1 pin 3 (right end at 177.8,93.98) was no-connect: tie it to the wiper/FB node at (175.26,101.6)
nc = ('\t(no_connect' + NL + '\t\t(at 177.8 93.98)' + NL +
      '\t\t(uuid "4cee9292-964f-4951-91c1-43180a23d97a")' + NL + '\t)' + NL)
def wire(x1, y1, x2, y2):
    return ('\t(wire' + NL + '\t\t(pts' + NL + f'\t\t\t(xy {x1} {y1}) (xy {x2} {y2})' + NL + '\t\t)' + NL +
            '\t\t(stroke' + NL + '\t\t\t(width 0)' + NL + '\t\t\t(type default)' + NL + '\t\t)' + NL +
            f'\t\t(uuid "{uuid.uuid4()}")' + NL + '\t)' + NL)
new = wire(177.8, 93.98, 177.8, 101.6) + wire(177.8, 101.6, 175.26, 101.6)
s = rep(s, nc, new)
wr('battery_charger.kicad_sch', s)

# ---- pcb: footprint values + RV1 pad 3 to FB ----
p = rd('dual_syringe_pump.kicad_pcb')
for ref, old, newv in [('SW1', 'boot', 'reset'), ('SW2', 'reset', 'boot'),
                       ('R24', '2M', '200k'), ('R25', '1M', '100k'), ('C38', '0.1nF', '100nF')]:
    p = set_value(p, ref, old, newv)
old_pad = ('\t\t\t(net "unconnected-(RV1-Pad3)")' + NL + '\t\t\t(pinfunction "3_3")' + NL +
           '\t\t\t(pintype "passive+no_connect")')
new_pad = ('\t\t\t(net "/Battery charger/FB")' + NL + '\t\t\t(pinfunction "3_3")' + NL +
           '\t\t\t(pintype "passive")')
p = rep(p, old_pad, new_pad)
def seg(x1, y1, x2, y2):
    return ('\t(segment' + NL + f'\t\t(start {x1} {y1})' + NL + f'\t\t(end {x2} {y2})' + NL +
            '\t\t(width 0.3)' + NL + '\t\t(layer "F.Cu")' + NL + '\t\t(net "/Battery charger/FB")' + NL +
            f'\t\t(uuid "{uuid.uuid4()}")' + NL + '\t)' + NL)
segs = seg(97.99, 102.02, 97.99, 103.4) + seg(97.99, 103.4, 101.24, 103.4) + seg(101.24, 103.4, 101.24, 101.02)
first = '\t(segment' + NL
assert p.count(first) > 100
i = p.index(first)
p = p[:i] + segs + p[i:]
wr('dual_syringe_pump.kicad_pcb', p)
print('ok')
