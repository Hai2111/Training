"""Independent geometric DRC + connectivity check (not KiCad). Shapes: capsule, circle, rounded rect."""
import sys, math, re, json, itertools
sys.path.insert(0,'/home/claude/layoutrule/tools')
from layout_audit import parse_sexpr, kids, kid
EDGE=30.0
def ncl(net): return 0.2 if net=='/+5V' else 0.15
def pt_seg(p,a,b):
    ax,ay=a;bx,by=b;px,py=p;dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-ax-t*dx,py-ay-t*dy)
def seg_int(a,b,c,d):
    def o(p,q,r): return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
    o1,o2,o3,o4=o(a,b,c),o(a,b,d),o(c,d,a),o(c,d,b)
    return (o1*o2<0 and o3*o4<0)
def seg_seg(a,b,c,d):
    if seg_int(a,b,c,d): return 0.0
    return min(pt_seg(a,c,d),pt_seg(b,c,d),pt_seg(c,a,b),pt_seg(d,a,b))
def seg_rect(a,b,x0,y0,x1,y1):
    if x1<x0 or y1<y0:  # degenerate -> segment/point
        xm0,xm1=min(x0,x1),max(x0,x1); ym0,ym1=min(y0,y1),max(y0,y1)
    def inside(p): return x0<=p[0]<=x1 and y0<=p[1]<=y1
    if inside(a) or inside(b): return 0.0
    c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    return min(seg_seg(a,b,c[i],c[(i+1)%4]) for i in range(4))
# shape: ('cap',a,b,r) or ('rr',x0,y0,x1,y1,r)  (rr = inner rect + radius)
def sdist(s,t):
    if s[0]=='cap' and t[0]=='cap': return seg_seg(s[1],s[2],t[1],t[2])-s[3]-t[3]
    if s[0]=='rr' and t[0]=='cap': s,t=t,s
    if s[0]=='cap' and t[0]=='rr': return seg_rect(s[1],s[2],*t[1:5])-s[3]-t[5]
    # rr-rr
    dx=max(t[1]-s[3],s[1]-t[3],0); dy=max(t[2]-s[4],s[2]-t[4],0)
    return math.hypot(dx,dy)-s[5]-t[5]
def load(path):
    t=parse_sexpr(open(path).read()); items=[]; holes=[]
    for fp in kids(t,'footprint'):
        at=kid(fp,'at'); x,y=float(at[1]),float(at[2]); a=float(at[3]) if len(at)>3 else 0
        ref=[p for p in kids(fp,'property') if p[1]=='Reference'][0][2]; r=math.radians(a)
        for p in kids(fp,'pad'):
            pa=kid(p,'at'); px,py=float(pa[1]),float(pa[2]); pr=float(pa[3]) if len(pa)>3 else 0
            ax=x+px*math.cos(r)+py*math.sin(r); ay=y-px*math.sin(r)+py*math.cos(r)
            sz=kid(p,'size'); w,h=float(sz[1]),float(sz[2])
            if round(pr)%180==90: w,h=h,w
            n=kid(p,'net'); net=n[-1] if n else '<none:%s.%s>'%(ref,p[1])
            name='%s.%s'%(ref,p[1]); shape=p[3]; typ=p[2]
            if shape=='roundrect': rr=float(kid(p,'roundrect_rratio')[1])*min(w,h)
            elif shape in('circle','oval'): rr=min(w,h)/2
            else: rr=0
            sh=('rr',ax-w/2+rr,ay-h/2+rr,ax+w/2-rr,ay+h/2-rr,rr)
            layers=['F.Cu','B.Cu'] if typ=='thru_hole' else (['F.Cu'] if typ=='smd' else [])
            for L in layers: items.append(dict(kind='pad',name=name,net=net,layer=L,sh=sh))
            dr=kid(p,'drill')
            if dr:
                if dr[1]=='oval':
                    dw,dh=float(dr[2]),float(dr[3])
                    if round(pr)%180==90: dw,dh=dh,dw
                    rad=min(dw,dh)/2
                    hs=('cap',(ax-(dw/2-rad),ay-(dh/2-rad)),(ax+(dw/2-rad),ay+(dh/2-rad)),rad)
                else: hs=('cap',(ax,ay),(ax,ay),float(dr[1])/2)
                holes.append(dict(name=name+'.hole',net=net,sh=hs))
    for s in kids(t,'segment'):
        a=(float(kid(s,'start')[1]),float(kid(s,'start')[2])); b=(float(kid(s,'end')[1]),float(kid(s,'end')[2]))
        w=float(kid(s,'width')[1]); net=kid(s,'net')[-1]; L=kid(s,'layer')[1]
        items.append(dict(kind='seg',name='seg %s (%.3f,%.3f)-(%.3f,%.3f) w%.2f'%(L,a[0],a[1],b[0],b[1],w),net=net,layer=L,sh=('cap',a,b,w/2),a=a,b=b))
    for v in kids(t,'via'):
        c=(float(kid(v,'at')[1]),float(kid(v,'at')[2])); net=kid(v,'net')[-1]
        for L in ('F.Cu','B.Cu'): items.append(dict(kind='via',name='via (%.3f,%.3f)'%c,net=net,layer=L,sh=('cap',c,c,float(kid(v,'size')[1])/2),c=c))
        holes.append(dict(name='via (%.3f,%.3f).hole'%c,net=net,sh=('cap',c,c,float(kid(v,'drill')[1])/2)))
    return items,holes
def bbox(sh):
    if sh[0]=='cap': return (min(sh[1][0],sh[2][0])-sh[3],min(sh[1][1],sh[2][1])-sh[3],max(sh[1][0],sh[2][0])+sh[3],max(sh[1][1],sh[2][1])+sh[3])
    return (sh[1]-sh[5],sh[2]-sh[5],sh[3]+sh[5],sh[4]+sh[5])
def check(path,verbose=True):
    items,holes=load(path); V=[]
    for i,j in itertools.combinations(range(len(items)),2):
        a,b=items[i],items[j]
        if a['layer']!=b['layer'] or a['net']==b['net']: continue
        need=max(ncl(a['net']),ncl(b['net'])); d=sdist(a['sh'],b['sh'])
        if d<need-1e-4: V.append(('clearance %.3f<%.2f'%(d,need),a['layer'],a['name']+' ['+a['net']+']',b['name']+' ['+b['net']+']'))
    for h in holes:
        for a in items:
            if a['net']==h['net'] or a['name']+'.hole'==h['name']: continue
            d=sdist(h['sh'],a['sh'])
            if d<0.25-1e-4: V.append(('hole_clearance %.3f<0.25'%d,a['layer'],h['name'],a['name']+' ['+a['net']+']'))
    for h,g in itertools.combinations(holes,2):
        d=sdist(h['sh'],g['sh'])
        if h['name']!=g['name'] and d<0.25-1e-4 and d> -0.6: V.append(('hole_to_hole %.3f'%d,'',h['name'],g['name']))
    for a in items:
        x0,y0,x1,y1=bbox(a['sh'])
        if a['kind']!='pad' and min(x0,y0,EDGE-x1,EDGE-y1)<0.3-1e-4: V.append(('edge %.3f'%min(x0,y0,EDGE-x1,EDGE-y1),a['layer'],a['name'],''))
    # connectivity: union-find; B.Cu GND zone joins all GND vias/THT GND pads
    par=list(range(len(items)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    def u(i,j): par[f(i)]=f(j)
    byname={}
    for i,a in enumerate(items):
        if a['kind'] in('via','pad'):
            if a['name'] in byname: u(i,byname[a['name']])
            byname[a['name']]=i
    plane=None
    for i,a in enumerate(items):
        if a['net']=='/GND' and a['layer']=='B.Cu' and a['kind'] in('via','pad'):
            if plane is None: plane=i
            u(i,plane)
    for i,j in itertools.combinations(range(len(items)),2):
        a,b=items[i],items[j]
        if a['layer']==b['layer'] and a['net']==b['net'] and sdist(a['sh'],b['sh'])<=1e-6: u(i,j)
    nets={}
    for i,a in enumerate(items):
        if a['kind']=='pad' and not a['net'].startswith('<none') and not a['net'].startswith('unconnected'):
            nets.setdefault(a['net'],{}).setdefault(f(i),set()).add(a['name'])
    U=[(n,[sorted(v) for v in g.values()]) for n,g in nets.items() if len(g)>1]
    # dangling track ends
    D=[]
    for i,a in enumerate(items):
        if a['kind']=='seg':
            for e in (a['a'],a['b']):
                ok=any(j!=i and b['layer']==a['layer'] and b['net']==a['net'] and sdist(('cap',e,e,0.0),b['sh'])<=1e-6 for j,b in enumerate(items))
                if not ok: D.append((a['name'],e))
    if verbose:
        print(path); print(' violations:',len(V))
        for v in V: print('  ',v)
        print(' unconnected nets:',U); print(' dangling ends:',D)
        print(' counts: segs %d vias %d'%(sum(1 for a in items if a['kind']=='seg'),sum(1 for a in items if a['kind']=='via')//2))
    return V,U,D
if __name__=='__main__':
    for p in sys.argv[1:]: check(p)
