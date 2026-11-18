"""v7 schematic: re-assign ESP32-S3 pins so that all six TMC2209 driver signals sit on pins 4-9 (one side of the module)
and the second I2C bus / SPI_EN use pins on the other sides.

  IO4  EN_2     IO5 DIR_2 (unchanged)  IO6 DIR_1   IO7 STEP_2 (unchanged)  IO15 STEP_1   IO16 EN_1
  IO38 SPI_EN   IO39/40/41 -> no-connect          IO47 SDA2   IO48 SCL2
"""
import sys, re, uuid
d = sys.argv[1]
NL = '\r\n'
fn = f'{d}/dual_syringe_pump.kicad_sch'
t = open(fn, newline='', encoding='utf-8').read()
nu = lambda: str(uuid.uuid4())

def span(t, head, pos_contains):
    """(start,end) of the top-level element that starts with `head` and contains `pos_contains` in its first 300 chars."""
    i = 0
    while True:
        i = t.index(head, i)
        d, j = 0, i + head.index('(')
        while True:
            c = t[j]
            if c == '"':
                j = t.index('"', j + 1)
            elif c == '(':
                d += 1
            elif c == ')':
                d -= 1
                if d == 0:
                    break
            j += 1
        end = j + 1
        if pos_contains in t[i:end]:          # the element itself, not its neighbours
            if t[end:end + 2] == NL:
                end += 2
            return i, end
        i = end

def remove(t, head, contains):
    s, e = span(t, head, contains)
    return t[:s] + t[e:]

# templates
gs, ge = span(t, '\t(global_label "DIR_2"', '(at 21.59 49.53 180)')
G = t[gs:ge]                                    # global label template (rot 180)
ls, le = span(t, '\t(label "SPI_EN"', '(at 21.59 52.07 0)')
L = t[ls:le]                                    # local label template

def glabel(name, x, y, rot):
    b = re.sub(r'\(uuid "[0-9a-f-]{36}"\)', lambda m: f'(uuid "{nu()}")', G)
    b = b.replace('"DIR_2"', f'"{name}"', 1)
    b = re.sub(r'\(at [\d.]+ [\d.]+ \d+\)', f'(at {x} {y} {rot})', b, count=1)
    return b

def llabel(name, x, y, rot, just):
    b = re.sub(r'\(uuid "[0-9a-f-]{36}"\)', lambda m: f'(uuid "{nu()}")', L)
    b = b.replace('"SPI_EN"', f'"{name}"', 1)
    b = re.sub(r'\(at [\d.]+ [\d.]+ \d+\)', f'(at {x} {y} {rot})', b, count=1)
    b = re.sub(r'\(justify [^)]*\)', f'(justify {just})', b, count=1)
    return b

def nc(x, y):
    return f'\t(no_connect{NL}\t\t(at {x} {y}){NL}\t\t(uuid "{nu()}"){NL}\t){NL}'

def replace(t, head, contains, new):
    s, e = span(t, head, contains)
    return t[:s] + new + t[e:]

# --- left side ---
t = replace(t, '\t(no_connect', '(at 29.21 46.99)', glabel('EN_2', 29.21, 46.99, 180))            # IO4
t = replace(t, '\t(label "SPI_EN"', '(at 21.59 52.07 0)', glabel('DIR_1', 21.59, 52.07, 180))      # IO6
t = replace(t, '\t(label "SDA2"', '(at 29.21 74.93 180)', glabel('STEP_1', 29.21, 74.93, 180))     # IO15
t = replace(t, '\t(label "SCL2"', '(at 29.21 77.47 180)', glabel('EN_1', 29.21, 77.47, 180))       # IO16
# --- right side ---
t = replace(t, '\t(global_label "EN_2"', '(at 63.5 57.15 0)', llabel('SPI_EN', 63.5, 57.15, 0, 'left bottom'))   # IO38
for name, y in (('DIR_1', '59.69'), ('STEP_1', '62.23'), ('EN_1', '64.77')):
    t = remove(t, f'\t(global_label "{name}"', f'(at 63.5 {y} 0)')
    t = remove(t, '\t(wire', f'(xy 63.5 {y}) (xy 59.69 {y})') if f'(xy 63.5 {y}) (xy 59.69 {y})' in t else remove(t, '\t(wire', f'(xy 59.69 {y}) (xy 63.5 {y})')
    k = t.index('\t(sheet_instances') if '\t(sheet_instances' in t else t.rindex(')')
    if y == '59.69':      # IO39 takes SDA (bottom pin column, next to the UI parts placed below the module)
        t = t[:k] + llabel('SDA', 59.69, 59.69, 0, 'left bottom') + t[k:]
    else:
        t = t[:k] + nc('59.69', y) + t[k:]
# IO8 (pin 12) no longer carries SDA: drop its label and stub wire, mark no-connect
t = remove(t, '\t(label "SDA"', '(at 21.59 57.15 0)')
t = remove(t, '\t(wire', '(xy 29.21 57.15) (xy 21.59 57.15)') if '(xy 29.21 57.15) (xy 21.59 57.15)' in t else remove(t, '\t(wire', '(xy 21.59 57.15) (xy 29.21 57.15)')
k = t.index('\t(sheet_instances') if '\t(sheet_instances' in t else t.rindex(')')
t = t[:k] + nc('29.21', '57.15') + t[k:]
t = replace(t, '\t(no_connect', '(at 62.23 74.93)', llabel('SDA2', 62.23, 74.93, 0, 'left bottom'))   # IO47
t = replace(t, '\t(no_connect', '(at 62.23 77.47)', llabel('SCL2', 62.23, 77.47, 0, 'left bottom'))   # IO48
open(fn, 'w', newline='', encoding='utf-8').write(t)
print('ok')
