import re, uuid, math, sys, shutil
SRC='/mnt/user-data/uploads/Training/reviews/candidates/v6_500mA/stm8_rgb_usb_c_v2.kicad_pcb'
OUT='out/stm8_rgb_usb_c_v2.kicad_pcb'
WID=dict(Q1=float(sys.argv[1]),Q2=float(sys.argv[2]),Q3=float(sys.argv[3]),C5=float(sys.argv[4]),D1=float(sys.argv[5]),J1a=float(sys.argv[6]),J1b=float(sys.argv[7]),neck=float(sys.argv[8]))
txt=open(SRC).read()
seg_re=re.compile(r'\t\(segment\n\t\t\(start ([\d.\-]+) ([\d.\-]+)\)\n\t\t\(end ([\d.\-]+) ([\d.\-]+)\)\n\t\t\(width ([\d.]+)\)\n\t\t\(layer "([^"]+)"\)\n\t\t\(net "([^"]+)"\)\n\t\t\(uuid "[^"]+"\)\n\t\)\n')
def key(a,b): return tuple(sorted([(a[0],a[1]),(b[0],b[1])]))
def find(D,k):
    for d in D:
        if all(abs(d[i][j]-k[i][j])<0.002 for i in(0,1) for j in(0,1)): return d
    return None
DEL=[((26.279,8.181),(26.279,5.807)),((24.742,9.717),(26.279,8.181)),((26.279,5.807),(24.564,4.092)),((24.564,4.092),(11.083,4.092)),((11.083,4.092),(1.306,13.869)),((1.306,13.869),(1.306,15.520)),((0.655,16.171),(1.306,15.520)),((0.655,16.666),(0.655,16.171)),((2.126,18.137),(0.655,16.666)),((4.212,18.137),(2.126,18.137)),((5.275,19.200),(4.212,18.137))]
DEL={key(a,b) for a,b in DEL}
W={key((22.550,25.062),(22.550,24.000)):WID['Q1'],key((7.062,28.450),(7.062,29.300)):WID['Q2'],key((7.050,21.562),(7.050,20.650)):WID['Q3'],key((18.5,11.95),(18.5,12.95)):WID['C5'],key((23.5,10.485),(24.4,10.485)):WID['D1'],key((17.75,7.695),(17.75,8.8)):WID['J1a'],key((24.25,7.695),(24.25,8.8)):WID['J1b'],
   key((17.045,20.424),(17.988,20.275)):WID['neck'],key((16.275,21.194),(17.045,20.424)):WID['neck'],key((16.275,21.75),(16.275,21.194)):WID['neck'],key((17.988,20.275),(18.137,20.275)):WID['neck']}
nd=nw=0
def rep(m):
    global nd,nw
    k=key((float(m[1]),float(m[2])),(float(m[3]),float(m[4])))
    if m[7]=='/+5V' and find(DEL,k): nd+=1; return ''
    if m[7] in('/GND','/+5V') and find(W,k):
        nw+=1; return m[0].replace('(width %s)'%m[5],'(width %g)'%W[find(W,k)])
    return m[0]
txt=seg_re.sub(rep,txt)
assert nd==11 and nw==11,(nd,nw)
def seg(a,b,w,layer,net): return '\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'%(a[0],a[1],b[0],b[1],w,layer,net,uuid.uuid4())
def via(c,net): return '\t(via\n\t\t(at %g %g)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'%(c[0],c[1],net,uuid.uuid4())
A=(14.1,14.3); B=(9.6,18.8)
new =seg((14.675,13.5),(14.1,14.075),0.3,'F.Cu','/+5V')+seg((14.1,14.075),A,0.3,'F.Cu','/+5V')
new+=seg(A,B,0.3,'B.Cu','/+5V')
new+=seg(B,(8.955,19.445),0.3,'F.Cu','/+5V')+seg((8.955,19.445),(7.525,19.445),0.3,'F.Cu','/+5V')
new+=via(A,'/+5V')+via(B,'/+5V')
i=txt.index('\t(zone\n'); txt=txt[:i]+new+txt[i:]
# ---- cut the hop out of the saved B.Cu fill (keyhole, same form KiCad uses) ----
m=re.search(r'(\t\t\(filled_polygon\n\t\t\t\(layer "B.Cu"\)\n\t\t\t\(pts\n)(.*?)(\n\t\t\t\)\n\t\t\))',txt,re.S)
pts=[(float(x),float(y)) for x,y in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)',m[2])]

from collections import defaultdict
def area(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
def unfracture(pts):
    n=len(pts); edges=[]; hor=defaultdict(list)
    for i in range(n):
        p,q=pts[i],pts[(i+1)%n]
        if p==q: continue
        if p[1]==q[1]: hor[p[1]].append((p[0],q[0]))
        else: edges.append((p,q))
    for y,L in hor.items():
        xs=sorted({x for e in L for x in e})
        for a,b in zip(xs,xs[1:]):
            c=sum((1 if e[0]<e[1] else -1) for e in L if min(e)<=a and max(e)>=b)
            assert c in(-1,0,1),(y,a,b,c)
            if c==1: edges.append(((a,y),(b,y)))
            if c==-1: edges.append(((b,y),(a,y)))
    out=defaultdict(list)
    for e in edges: out[e[0]].append(e[1])
    loops=[]
    while any(out.values()):
        st=next(k for k,v in out.items() if v); loop=[st]; cur=out[st].pop()
        while cur!=st:
            loop.append(cur); assert len(out[cur])==1,(cur,out[cur]); cur=out[cur].pop()
        loop=[p for k,p in enumerate(loop) if abs((p[0]-loop[k-1][0])*(loop[(k+1)%len(loop)][1]-p[1])-(p[1]-loop[k-1][1])*(loop[(k+1)%len(loop)][0]-p[0]))>1e-12]
        loops.append(loop)
    return loops
def fracture(outer,holes):
    pts=list(outer); so=area(outer)
    for h in sorted(holes,key=lambda h:min(p[0] for p in h)):
        h=list(h)
        if area(h)*so>0: h.reverse()
        k=min(range(len(h)),key=lambda i:h[i][0]); h=h[k:]+h[:k]; hx,hy=h[0]; best=None
        for i in range(len(pts)):
            p,q=pts[i],pts[(i+1)%len(pts)]
            if (p[1]<=hy)!=(q[1]<=hy):
                x=p[0]+(hy-p[1])*(q[0]-p[0])/(q[1]-p[1])
                if x<hx and (best is None or x>best[0]): best=(x,i)
        assert best,h[0]
        P=(round(best[0],6),hy); i=best[1]
        pts=pts[:i+1]+[P]+h+[h[0],P]+pts[i+1:]
    return pts
loops=unfracture(pts); loops.sort(key=lambda l:-abs(area(l))); outer,holes=loops[0],loops[1:]
print('unfractured: outer %d pts, %d holes'%(len(outer),len(holes)))
R=0.3+0.25+0.02   # via radius + zone clearance (+margin), used along the whole hop
ang=math.atan2(B[1]-A[1],B[0]-A[0]); N=16; hole=[]
for k in range(N+1): t=ang-math.pi/2+math.pi*k/N; hole.append((round(B[0]+R*math.cos(t),6),round(B[1]+R*math.sin(t),6)))
for k in range(N+1): t=ang+math.pi/2+math.pi*k/N; hole.append((round(A[0]+R*math.cos(t),6),round(A[1]+R*math.sin(t),6)))
pts=fracture(outer,holes+[hole])
body='\n'.join('\t\t\t\t'+' '.join('(xy %s %s)'%(('%.6f'%a).rstrip('0').rstrip('.'),('%.6f'%b).rstrip('0').rstrip('.')) for a,b in pts[j:j+5]) for j in range(0,len(pts),5))
txt=txt[:m.start(2)]+body+txt[m.end(2):]
open(OUT,'w').write(txt)
import json; json.dump(pts,open('fill_pts.json','w'))
