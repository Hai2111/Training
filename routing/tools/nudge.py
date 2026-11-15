import pcbnew, sys, math, itertools
from pcbnew import VECTOR2I
inp,out=sys.argv[1],sys.argv[2]
b=pcbnew.LoadBoard(inp)
MM=1000000
def req(n1,n2):
    return int((0.2 if '/+5V' in (n1,n2) else 0.15)*MM)
LEV=[0.004,-0.01,-0.03,-0.05,-0.07,-0.09,-0.11]
class It: pass
items=[]
for t in b.GetTracks():
    it=It(); it.o=t; it.net=t.GetNetname(); 
    if t.GetClass()=='PCB_VIA':
        it.layers=[pcbnew.F_Cu,pcbnew.B_Cu]; it.via=True
    else:
        it.layers=[t.GetLayer()]; it.via=False
    items.append(it)
for f in b.GetFootprints():
    for p in f.Pads():
        it=It(); it.o=p; it.net=p.GetNetname(); it.via=False; it.pad=True
        it.layers=[l for l in (pcbnew.F_Cu,pcbnew.B_Cu) if p.IsOnLayer(l)]
        items.append(it)
def shp(it,l): return it.o.GetEffectiveShape(l)
def bbox(it):
    bb=it.o.GetBoundingBox(); return bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom()
def pairE(a,b2):
    if a.net==b2.net: return 0
    ls=[l for l in a.layers if l in b2.layers]
    if not ls: return 0
    r=req(a.net,b2.net); e=0
    for l in ls:
        sa=shp(a,l); sb=shp(b2,l)
        for lv in LEV:
            if sa.Collide(sb,int(r+lv*MM)): e+=1
            else: break
    return e
pads=[it for it in items if getattr(it,'pad',False)]
trk=[it for it in items if not getattr(it,'pad',False)]
# nodes
from collections import defaultdict
nodes=defaultdict(list)
for it in trk:
    t=it.o
    if it.via: nodes[(t.GetPosition().x,t.GetPosition().y,it.net)].append((it,'v'))
    else:
        s=t.GetStart(); e=t.GetEnd()
        nodes[(s.x,s.y,it.net)].append((it,'s')); nodes[(e.x,e.y,it.net)].append((it,'e'))
def on_pad(x,y,net):
    for p in pads:
        if p.net==net:
            if p.o.HitTest(VECTOR2I(x,y)): return True
    return False
movable=[k for k in nodes if not on_pad(*k)]
print('nodes',len(nodes),'movable',len(movable))
def nb(its,margin=int(0.6*MM)):
    xs=[bbox(i) for i in its]
    l=min(x[0] for x in xs)-margin;t=min(x[1] for x in xs)-margin;r=max(x[2] for x in xs)+margin;bt=max(x[3] for x in xs)+margin
    res=[]
    for o in items:
        if o in its: continue
        a=bbox(o)
        if a[2]<l or a[0]>r or a[3]<t or a[1]>bt: continue
        res.append(o)
    return res
def energy(its,others):
    return sum(pairE(a,o) for a in its for o in others)
def setpos(n,x,y):
    for it,w in nodes[n]:
        if w=='v': it.o.SetPosition(VECTOR2I(x,y))
        elif w=='s': it.o.SetStart(VECTOR2I(x,y))
        else: it.o.SetEnd(VECTOR2I(x,y))
cur={k:(k[0],k[1]) for k in movable}
STEP=int(0.02*MM); R=int(sys.argv[3]) if len(sys.argv)>3 else 14
total0=sum(pairE(a,b2) for a,b2 in itertools.combinations(items,2) )
print('initial total E',total0)
for passno in range(4):
    moved=0
    for k in movable:
        its=[i for i,_ in nodes[k]]
        others=nb(its)
        c=cur[k]
        e0=energy(its,others)
        if e0==0: continue
        best=(e0,0,c)
        cands=sorted(((dx,dy) for dx in range(-R,R+1) for dy in range(-R,R+1)),key=lambda d:d[0]**2+d[1]**2)
        for dx,dy in cands:
            x=k[0]+dx*STEP; y=k[1]+dy*STEP
            if (x,y)==c: continue
            setpos(k,x,y)
            e=energy(its,others)
            sc=e+0.001*math.hypot(dx,dy)
            if sc<best[0]+0.001*math.hypot((c[0]-k[0])/STEP,(c[1]-k[1])/STEP) - 1e-9 and e<best[0]:
                best=(e,0,(x,y))
            if e==0: break
        setpos(k,*best[2]); 
        if best[2]!=c: moved+=1; cur[k]=best[2]
    tot=sum(pairE(a,b2) for a,b2 in itertools.combinations(items,2))
    print('pass',passno,'moved',moved,'total E',tot)
    if moved==0: break
b.Save(out)
for k in movable:
    if cur[k]!=(k[0],k[1]): print(k[2],round(k[0]/MM,4),round(k[1]/MM,4),'->',round(cur[k][0]/MM,4),round(cur[k][1]/MM,4))
