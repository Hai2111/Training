"""GND_TOP pour + minimal stitching: fence (sparse), island rescue, coverage (<= R mm to nearest via). No via on pads."""
import sys, math, uuid, json
import numpy as np, cv2
sys.path.insert(0,'/home/claude/v7'); sys.path.insert(0,'/home/claude/v8'); sys.path.insert(0,'/home/claude/layoutrule/tools')
import drc as d7, kit
from layout_audit import parse_sexpr, kids, kid
SRC,OUT=sys.argv[1],sys.argv[2]
FENCE_PITCH=2.5; COVER_R=3.5
RES=0.025; N=int(30/RES)+1
VR=0.3; ZCL=0.25; PADCL=0.25
items,holes=d7.load(SRC)
b=kit.Board.__new__(kit.Board); kit.SRC_BAK=kit.SRC; kit.SRC=SRC; b.__init__(); kit.SRC=kit.SRC_BAK
t=parse_sexpr(open(SRC,encoding='utf-8').read())
def px(v): return int(round(v/RES))
def draw(img,sh,grow,val=255):
    if sh[0]=='cap':
        (x1,y1),(x2,y2),r=sh[1],sh[2],sh[3]+grow
        cv2.line(img,(px(x1),px(y1)),(px(x2),px(y2)),val,max(1,int(round(2*r/RES))))
        cv2.circle(img,(px(x1),px(y1)),int(round(r/RES)),val,-1); cv2.circle(img,(px(x2),px(y2)),int(round(r/RES)),val,-1)
    else:
        _,x0,y0,x1,y1,r=sh; r+=grow
        cv2.rectangle(img,(px(x0),px(y0-r)),(px(x1),px(y1+r)),val,-1); cv2.rectangle(img,(px(x0-r),px(y0)),(px(x1+r),px(y1)),val,-1)
        for cx in(x0,x1):
            for cy in(y0,y1): cv2.circle(img,(px(cx),px(cy)),int(round(r/RES)),val,-1)
def fabbox(ref):
    x0,y0,x1,y1=b.fp[ref]['fab']; c=[b.xf(ref,a,q) for a in(x0,x1) for q in(y0,y1)]
    return (min(p[0] for p in c),min(p[1] for p in c),max(p[0] for p in c),max(p[1] for p in c))
F=[it for it in items if it['layer']=='F.Cu']
# obstacles for the GND pour on F.Cu
obst=np.zeros((N,N),np.uint8)
for it in F:
    if it['net']!='/GND': draw(obst,it['sh'],ZCL)
for h in holes:
    if h['net']!='/GND': draw(obst,h['sh'],ZCL)
for z in kids(t,'zone'):
    n=kid(z,'net')[-1]
    if n!='/GND' and kid(z,'layer')[1]=='F.Cu':
        pts=np.array([[px(float(p[1])),px(float(p[2]))] for p in kid(kid(z,'polygon'),'pts')[1:]],np.int32)
        cv2.fillPoly(obst,[pts],255); cv2.polylines(obst,[pts],True,255,int(2*ZCL/RES))
e=px(0.3); obst[:e,:]=255; obst[-e:,:]=255; obst[:,:e]=255; obst[:,-e:]=255
pour=(obst==0).astype(np.uint8)
for it in F:                                             # GND copper merges with the pour
    if it['net']=='/GND': draw(pour,it['sh'],0,1)
k=int(round(0.1/RES))*2+1                                 # min_thickness 0.2: open with 0.2 mm disk
pour=cv2.morphologyEx(pour,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
# where a new via centre may go: >= VR+0.2 from other-net copper, >= VR+PADCL from ANY pad, hole-to-hole, edge
forbid=np.zeros((N,N),np.uint8)
for it in items:
    if it['kind']=='pad': draw(forbid,it['sh'],VR+PADCL)
    elif it['net']!='/GND': draw(forbid,it['sh'],VR+0.2)
for h in holes: draw(forbid,h['sh'],0.15+0.25)
forbid|=(cv2.erode(pour,np.ones((3,3),np.uint8))==0).astype(np.uint8)*255   # centre must sit inside the pour
eb=px(0.65); forbid[:eb,:]=255; forbid[-eb:,:]=255; forbid[:,:eb]=255; forbid[:,-eb:]=255
body=np.zeros((N,N),np.uint8)
for r in b.fp:
    x0,y0,x1,y1=fabbox(r); cv2.rectangle(body,(px(x0-0.15),px(y0-0.15)),(px(x1+0.15),px(y1+0.15)),255,-1)
vias=[it['c'] for it in items if it['kind']=='via' and it['net']=='/GND' and it['layer']=='F.Cu']
ok_free=(forbid==0)
def place(p):
    vias.append(p); cv2.circle(forbid,(px(p[0]),px(p[1])),int(round(1.0/RES)),255,-1)   # >=1.0 mm between new and any GND via
for v in list(vias): cv2.circle(forbid,(px(v[0]),px(v[1])),int(round(1.0/RES)),255,-1)
added={'fence':[], 'island':[], 'cover':[]}
def valid(x,y,allow_body=False):
    i,j=px(y),px(x)
    if not(0<=i<N and 0<=j<N) or forbid[i,j]: return False
    return allow_body or not body[i,j]
# 1) sparse fence along /+5V and USB pair (both sides)
for it in F:
    if it['kind']!='seg' or it['net'] not in('/+5V','/USB_DP','/USB_DM'): continue
    (ax,ay),(bx,by)=it['a'],it['b']; L=math.dist(it['a'],it['b'])
    if L<1.5: continue
    ux,uy=(bx-ax)/L,(by-ay)/L; nx,ny=-uy,ux; w2=it['sh'][3]
    for k_ in range(int(L//FENCE_PITCH)+1):
        f=min(1,(k_+0.5)*FENCE_PITCH/L); cx,cy=ax+ux*L*f,ay+uy*L*f
        for s in(1,-1):
            for off in np.arange(w2+0.5,w2+1.3,0.1):
                p=(round(cx+s*nx*off,3),round(cy+s*ny*off,3))
                if valid(*p): place(p); added['fence'].append(p); break
# 2) island rescue: every pour island with no GND via / GND THT pad gets one via (body allowed here)
lab_n,lab=cv2.connectedComponents(pour,connectivity=8)
anchored=set()
for v in vias: anchored.add(lab[px(v[1]),px(v[0])])
for h in holes:
    if h['net']=='/GND': c=h['sh'][1]; anchored.add(lab[px(c[1]),px(c[0])])
for L_ in range(1,lab_n):
    if L_ in anchored: continue
    m=(lab==L_)
    area=m.sum()*RES*RES
    if area<0.5: continue                                  # tiny slivers: let KiCad remove them
    cand=m & ok_free & (forbid==0)
    if not cand.any():
        ys,xs=np.nonzero(m); print(' island %.1f mm2 cannot take a via, bbox x %.1f-%.1f y %.1f-%.1f'%(area,xs.min()*RES,xs.max()*RES,ys.min()*RES,ys.max()*RES)); continue
    dt=cv2.distanceTransform(cand.astype(np.uint8),cv2.DIST_L2,5)
    i,j=np.unravel_index(np.argmax(dt),dt.shape); p=(round(j*RES,3),round(i*RES,3))
    place(p); added['island'].append(p); anchored.add(L_)
# 3) coverage: no point of the pour farther than COVER_R from a GND via (outside bodies)
while True:
    src=np.full((N,N),255,np.uint8)
    for v in vias: cv2.circle(src,(px(v[0]),px(v[1])),2,0,-1)
    d=cv2.distanceTransform(src,cv2.DIST_L2,5)*RES
    d[pour==0]=0
    cand=(forbid==0)&(body==0)&(d>COVER_R)
    if not cand.any(): break
    i,j=np.unravel_index(np.argmax(np.where(cand,d,0)),d.shape); p=(round(j*RES,3),round(i*RES,3))
    place(p); added['cover'].append(p)
print({k:len(v) for k,v in added.items()})
new=added['fence']+added['island']+added['cover']
txt=open(SRC,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in txt else '\n'
blk=''.join(f'\t(via{nl}\t\t(at {x:g} {y:g}){nl}\t\t(size 0.6){nl}\t\t(drill 0.3){nl}\t\t(layers "F.Cu" "B.Cu"){nl}\t\t(net "/GND"){nl}\t\t(uuid "{uuid.uuid4()}"){nl}\t){nl}' for x,y in new)
zone='' if 'GND_TOP' in txt else (f'\t(zone{nl}\t\t(net "/GND"){nl}\t\t(layer "F.Cu"){nl}\t\t(uuid "{uuid.uuid4()}"){nl}\t\t(name "GND_TOP"){nl}'
      f'\t\t(hatch edge 0.5){nl}\t\t(priority 0){nl}\t\t(connect_pads{nl}\t\t\t(clearance 0.25){nl}\t\t){nl}\t\t(min_thickness 0.2){nl}'
      f'\t\t(fill yes{nl}\t\t\t(thermal_gap 0.5){nl}\t\t\t(thermal_bridge_width 0.5){nl}\t\t\t(island_removal_mode 0){nl}\t\t){nl}'
      f'\t\t(polygon{nl}\t\t\t(pts{nl}\t\t\t\t(xy 0.275 0.275) (xy 29.725 0.275) (xy 29.725 29.725) (xy 0.275 29.725){nl}\t\t\t){nl}\t\t){nl}\t){nl}')
i=txt.find(f'{nl}\t(zone'); txt=txt[:i+len(nl)]+blk+zone+txt[i+len(nl):]
open(OUT,'w',encoding='utf-8',newline='').write(txt); json.dump(new,open(OUT+'.vias.json','w'))
cv2.imwrite(OUT+'.pour.png',cv2.resize(((pour*200)).astype(np.uint8),(600,600)))
