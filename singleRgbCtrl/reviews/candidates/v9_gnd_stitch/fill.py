"""Add F.Cu GND pour + GND stitching vias (fence along +5V and USB pair, sparse grid) to an owner board."""
import sys, math, uuid, re
sys.path.insert(0,'/home/claude/v7'); sys.path.insert(0,'/home/claude/v8'); sys.path.insert(0,'/home/claude/layoutrule/tools')
import drc as d7, kit
from layout_audit import parse_sexpr, kids, kid
SRC, OUT = sys.argv[1], sys.argv[2]
VR=0.3; DR=0.15                      # via 0.6/0.3
CLR=0.2                              # copper clearance used for placement (> 0.15 default, = +5V netclass)
EDGE=0.3+VR                          # copper-to-edge 0.3
items,holes=d7.load(SRC)
b=kit.Board.__new__(kit.Board); kit.SRC_BAK=kit.SRC; kit.SRC=SRC; b.__init__(); kit.SRC=kit.SRC_BAK
def fabbox(ref):
    x0,y0,x1,y1=b.fp[ref]['fab']; c=[b.xf(ref,a,q) for a in(x0,x1) for q in(y0,y1)]
    return (min(p[0] for p in c),min(p[1] for p in c),max(p[0] for p in c),max(p[1] for p in c))
crts=[fabbox(r) for r in b.fp]
t=parse_sexpr(open(SRC,encoding='utf-8').read())
# non-GND zone outlines (e.g. owner's /+5V arch on F.Cu) are obstacles on their layer
zpolys=[]
for z in kids(t,'zone'):
    n=kid(z,'net')
    if n and n[-1]!='/GND':
        L=kid(z,'layer')[1]; pts=[(float(p[1]),float(p[2])) for p in kid(kid(z,'polygon'),'pts')[1:]]
        zpolys.append((L,pts))
def pip(p,poly):
    x,y=p; c=False
    for i in range(len(poly)):
        (x1,y1),(x2,y2)=poly[i],poly[i-1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def dpoly(p,poly):
    return min(d7.pt_seg(p,poly[i],poly[i-1]) for i in range(len(poly)))
gnd_vias=[it['c'] for it in items if it['kind']=='via' and it['net']=='/GND' and it['layer']=='F.Cu']
gnd_pads=[it for it in items if it['kind']=='pad' and it['net']=='/GND']
new=[]
def ok(p,min_gnd_pitch):
    x,y=p
    if not(EDGE<=x<=30-EDGE and EDGE<=y<=30-EDGE): return False
    for (x0,y0,x1,y1) in crts:                       # never under a component body/courtyard
        if x0-0.15<=x<=x1+0.15 and y0-0.15<=y<=y1+0.15: return False
    sh=('cap',p,p,VR)
    for it in items:
        if it['net']=='/GND': continue
        if d7.sdist(sh,it['sh'])<CLR: return False
    for h in holes:                                   # hole-to-hole 0.25
        if d7.sdist(('cap',p,p,DR),h['sh'])<0.25: return False
    for L,poly in zpolys:
        if pip(p,poly) or dpoly(p,poly)<VR+0.3: return False
    for q in gnd_vias+new:
        if math.dist(p,q)<min_gnd_pitch: return False
    return True
count={'fill':0}
y=0.8
while y<29.3:
    x=0.8
    while x<29.3:
        p=(round(x,3),round(y,3))
        if ok(p,float(sys.argv[3]) if len(sys.argv)>3 else 1.5): new.append(p); count['fill']+=1
        x+=0.25
    y+=0.25
print('new GND vias:',count, 'total', len(new))
# write: vias + F.Cu GND zone (no fill data -> KiCad refills on B / DRC --refill-zones)
txt=open(SRC,encoding='utf-8').read()
nl='\r\n' if '\r\n' in txt else '\n'
blk=''
for (x,y) in new:
    blk+=(f'\t(via{nl}\t\t(at {x:g} {y:g}){nl}\t\t(size 0.6){nl}\t\t(drill 0.3){nl}\t\t(layers "F.Cu" "B.Cu"){nl}'
          f'\t\t(net "/GND"){nl}\t\t(uuid "{uuid.uuid4()}"){nl}\t){nl}')
zone=(f'\t(zone{nl}\t\t(net "/GND"){nl}\t\t(layer "F.Cu"){nl}\t\t(uuid "{uuid.uuid4()}"){nl}\t\t(name "GND_TOP"){nl}'
      f'\t\t(hatch edge 0.5){nl}\t\t(priority 0){nl}\t\t(connect_pads{nl}\t\t\t(clearance 0.25){nl}\t\t){nl}\t\t(min_thickness 0.2){nl}'
      f'\t\t(fill yes{nl}\t\t\t(thermal_gap 0.5){nl}\t\t\t(thermal_bridge_width 0.5){nl}\t\t\t(island_removal_mode 0){nl}\t\t){nl}'
      f'\t\t(polygon{nl}\t\t\t(pts{nl}\t\t\t\t(xy 0.275 0.275) (xy 29.725 0.275) (xy 29.725 29.725) (xy 0.275 29.725){nl}\t\t\t){nl}\t\t){nl}\t){nl}')
i=txt.find(f'{nl}\t(zone')
assert i>0
txt=txt[:i+len(nl)]+blk+('' if 'GND_TOP' in txt else zone)+txt[i+len(nl):]
open(OUT,'w',encoding='utf-8',newline='').write(txt)
import json; json.dump(new,open(OUT+'.vias.json','w'))
