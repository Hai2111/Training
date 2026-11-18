"""Placement + priority routing kit (2-layer, 0.05 mm grid). Geometry is re-verified by drc8.py."""
import sys, math, re, heapq, uuid, json
import numpy as np, cv2
sys.path.insert(0,'/home/claude/layoutrule/tools')
from layout_audit import parse_sexpr, kids, kid
SRC='/mnt/user-data/uploads/Training/reviews/candidates/v6_500mA/stm8_rgb_usb_c_v2.kicad_pcb'
G=0.05; N=601; SS=4; HI=(N-1)*SS+1          # routing grid / supersampled raster (0.0125 mm)
F,B=0,1
def ncl(n): return 0.2 if n=='/+5V' else 0.15
class Board:
    def __init__(s):
        s.txt=open(SRC).read(); t=parse_sexpr(s.txt); s.fp={}
        for fp in kids(t,'footprint'):
            at=kid(fp,'at'); ref=[p for p in kids(fp,'property') if p[1]=='Reference'][0][2]
            rot=float(at[3]) if len(at)>3 else 0.0; pads=[]
            for p in kids(fp,'pad'):
                pa=kid(p,'at'); sz=kid(p,'size'); n=kid(p,'net'); dr=kid(p,'drill'); rr=kid(p,'roundrect_rratio')
                pads.append(dict(num=p[1],type=p[2],shape=p[3],x=float(pa[1]),y=float(pa[2]),la=(float(pa[3]) if len(pa)>3 else 0)-rot,
                    w=float(sz[1]),h=float(sz[2]),rr=float(rr[1]) if rr else 0,net=n[-1] if n else '',drill=dr[1:] if dr else None))
            cy=[g for g in fp if isinstance(g,list) and g[0] in('fp_rect','fp_line','fp_poly') and kid(g,'layer')[1]=='F.CrtYd']
            pts=[]
            for g in cy:
                for k in('start','end'):
                    q=kid(g,k)
                    if q: pts.append((float(q[1]),float(q[2])))
                q=kid(g,'pts')
                if q: pts+=[(float(a[1]),float(a[2])) for a in q[1:]]
            fb=[]
            for g in fp:
                if isinstance(g,list) and g[0] in('fp_rect','fp_line','fp_poly') and kid(g,'layer')[1]=='F.Fab':
                    for k in('start','end'):
                        q=kid(g,k)
                        if q: fb.append((float(q[1]),float(q[2])))
                    q=kid(g,'pts')
                    if q: fb+=[(float(a[1]),float(a[2])) for a in q[1:]]
            s.fp[ref]=dict(fab=(min(p[0] for p in fb),min(p[1] for p in fb),max(p[0] for p in fb),max(p[1] for p in fb)),orig=(float(at[1]),float(at[2]),rot),pos=(float(at[1]),float(at[2]),rot),pads=pads,
                           crt=(min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)))
        s.segs=[]; s.vias=[]      # dict(a,b,w,layer,net) / dict(c,net)
    def place(s,ref,x,y,rot): s.fp[ref]['pos']=(x,y,rot)
    def xf(s,ref,px,py):
        x,y,rot=s.fp[ref]['pos']; r=math.radians(rot)
        return (x+px*math.cos(r)+py*math.sin(r), y-px*math.sin(r)+py*math.cos(r))
    def pads(s):
        out=[]
        for ref,f in s.fp.items():
            for p in f['pads']:
                ax,ay=s.xf(ref,p['x'],p['y']); w,h=p['w'],p['h']
                if round(p['la']+f['pos'][2])%180==90: w,h=h,w
                d=dict(p); d.update(ref=ref,ax=ax,ay=ay,aw=w,ah=h,name='%s.%s'%(ref,p['num'])); out.append(d)
        return out
    def pad(s,name):
        r=[p for p in s.pads() if p['name']==name]; assert r,name; return r[0]
    def P(s,name): p=s.pad(name); return (p['ax'],p['ay'])
    def crt(s,ref):
        x0,y0,x1,y1=s.fp[ref]['crt']; c=[s.xf(ref,a,b) for a in(x0,x1) for b in(y0,y1)]
        return (min(p[0] for p in c),min(p[1] for p in c),max(p[0] for p in c),max(p[1] for p in c))
    def place_check(s):
        bad=[]; R=list(s.fp)
        for i,a in enumerate(R):
            A=s.crt(a)
            if a!='J1' and (A[0]<0.2 or A[1]<0.2 or A[2]>29.8 or A[3]>29.8): bad.append((a,'edge',A))
            for b in R[i+1:]:
                Bb=s.crt(b)
                if A[0]<Bb[2]-1e-6 and Bb[0]<A[2]-1e-6 and A[1]<Bb[3]-1e-6 and Bb[1]<A[3]-1e-6: bad.append((a,b))
        return bad
    def seg(s,a,b,w,layer,net):
        if math.hypot(a[0]-b[0],a[1]-b[1])>1e-6: s.segs.append(dict(a=(round(a[0],4),round(a[1],4)),b=(round(b[0],4),round(b[1],4)),w=w,layer=layer,net=net))
    def poly(s,pts,w,net,layer=F):
        for a,b in zip(pts,pts[1:]): s.seg(a,b,w,layer,net)
    def via(s,c,net): s.vias.append(dict(c=(round(c[0],4),round(c[1],4)),net=net))
    # ---------- raster helpers ----------
    def _px(s,v): return int(round(v/G*SS))
    def keepouts(s):
        """F.Cu no-route regions [(rect, inflate_by_halfwidth)]: between the two pads of every R/C/D, under every
        SOT-23 body, between connector pins, under the USB-C shell."""
        out=[]
        for ref,f in s.fp.items():
            ps=[p for p in s.pads() if p['ref']==ref and p['type']!='np_thru_hole']
            if ref[0] in 'RCD':
                a,b=ps
                if abs(a['ax']-b['ax'])>abs(a['ay']-b['ay']):
                    lo,hi=sorted([a,b],key=lambda p:p['ax'])
                    out.append(((lo['ax']+lo['aw']/2,min(a['ay']-a['ah']/2,b['ay']-b['ah']/2),hi['ax']-hi['aw']/2,max(a['ay']+a['ah']/2,b['ay']+b['ah']/2)),True))
                else:
                    lo,hi=sorted([a,b],key=lambda p:p['ay'])
                    out.append(((min(a['ax']-a['aw']/2,b['ax']-b['aw']/2),lo['ay']+lo['ah']/2,max(a['ax']+a['aw']/2,b['ax']+b['aw']/2),hi['ay']-hi['ah']/2),True))
            elif ref[0]=='Q':
                x0,y0,x1,y1=f['fab']; c=[s.xf(ref,u,v) for u in(x0,x1) for v in(y0,y1)]
                out.append(((min(p[0] for p in c),min(p[1] for p in c),max(p[0] for p in c),max(p[1] for p in c)),True))
            elif ref=='J1':
                sm=[p for p in ps if p['type']=='smd']; sh=[p for p in ps if p['type']=='thru_hole']
                out.append(((min(p['ax']-p['aw']/2 for p in sh),0.0,max(p['ax']+p['aw']/2 for p in sh),min(p['ay']-p['ah']/2 for p in sm)),True))
            elif ref[0]=='J':
                q=sorted(ps,key=lambda p:(p['ax'],p['ay']))
                for a,b in zip(q,q[1:]):
                    out.append(((min(a['ax']+a['aw']/2,b['ax']-b['aw']/2) if abs(a['ax']-b['ax'])>0.1 else a['ax']-a['aw']/2,
                                 a['ay']-a['ah']/2 if abs(a['ax']-b['ax'])>0.1 else a['ay']+a['ah']/2,
                                 max(a['ax']+a['aw']/2,b['ax']-b['aw']/2) if abs(a['ax']-b['ax'])>0.1 else a['ax']+a['aw']/2,
                                 a['ay']+a['ah']/2 if abs(a['ax']-b['ax'])>0.1 else b['ay']-b['ah']/2),False))
        return out
    def ic_zones(s):
        out=[]
        for ref in s.fp:
            if ref[0]=='U':
                ps=[p for p in s.pads() if p['ref']==ref]
                out.append((min(p['ax'] for p in ps),min(p['ay'] for p in ps),max(p['ax'] for p in ps),max(p['ay'] for p in ps)))
        return out
    def blocked(s,net,layer,hw,extra_cl=0.0,for_via=False):
        """True where a track centre (half-width hw) of `net` may not go on `layer`."""
        m=np.zeros((HI,HI),np.uint8); mg=0.02
        def infl(other): return hw+max(ncl(net),ncl(other))+extra_cl+mg
        for p in s.pads():
            if p['type']=='np_thru_hole' or p['drill']:
                dr=p['drill']; 
                if dr[0]=='oval':
                    dw,dh=float(dr[1]),float(dr[2])
                    if round(p['la']+s.fp[p['ref']]['pos'][2])%180==90: dw,dh=dh,dw
                else: dw=dh=float(dr[0])
                if p['net']!=net or p['type']=='np_thru_hole' or for_via:
                    r=min(dw,dh)/2; d=r+0.25+hw+mg
                    a=(p['ax']-(dw/2-r),p['ay']-(dh/2-r)); b=(p['ax']+(dw/2-r),p['ay']+(dh/2-r))
                    cv2.line(m,(s._px(a[0]),s._px(a[1])),(s._px(b[0]),s._px(b[1])),1,max(1,2*s._px(d)))
            if p['type']=='np_thru_hole' or p['net']==net: continue
            if p['type']=='smd' and layer!=F: continue
            d=infl(p['net'] or '?')
            cv2.rectangle(m,(s._px(p['ax']-p['aw']/2-d),s._px(p['ay']-p['ah']/2-d)),(s._px(p['ax']+p['aw']/2+d),s._px(p['ay']+p['ah']/2+d)),1,-1)
        L='F.Cu' if layer==F else 'B.Cu'
        for g in s.segs:
            if g['net']!=net and g['layer']==layer:
                d=infl(g['net'])+g['w']/2
                cv2.line(m,(s._px(g['a'][0]),s._px(g['a'][1])),(s._px(g['b'][0]),s._px(g['b'][1])),1,max(1,2*s._px(d)))
        for v in s.vias:
            if v['net']!=net: cv2.circle(m,(s._px(v['c'][0]),s._px(v['c'][1])),s._px(0.3+infl(v['net'])),1,-1)
            elif for_via: cv2.circle(m,(s._px(v['c'][0]),s._px(v['c'][1])),s._px(0.15+0.25+0.15+mg),1,-1)
        e=s._px(0.3+hw+mg+0.1); m[:e,:]=1; m[-e:,:]=1; m[:,:e]=1; m[:,-e:]=1
        if layer==F:
            own=np.zeros((HI,HI),np.uint8)
            for p in s.pads():
                if p['net']==net and p['type']=='smd':
                    cv2.rectangle(own,(s._px(p['ax']-p['aw']/2),s._px(p['ay']-p['ah']/2)),(s._px(p['ax']+p['aw']/2),s._px(p['ay']+p['ah']/2)),1,-1)
            ko=np.zeros((HI,HI),np.uint8)
            for (x0,y0,x1,y1),inf in s.keepouts():
                d=hw if inf else 0
                cv2.rectangle(ko,(s._px(x0-d),s._px(y0-d)),(s._px(x1+d),s._px(y1+d)),1,-1)
            if for_via: m|=ko
            else: m|=(ko&(1-own))
        return m[::SS,::SS].astype(bool)

DIRS=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
class Router:
    def __init__(s,b,b_forbid=None,b_cost=3.0,via_cost=10.0,ic_cost=4.0,turn=0.25):
        s.b=b; s.bf=b_forbid; s.b_cost=b_cost; s.via_cost=via_cost; s.ic_cost=ic_cost; s.turn=turn
    def cells_of(s,net,layer):
        """grid cells (ix,iy) lying on existing copper of `net` (track centre lines, via centres, pad centres)."""
        b=s.b; c=set()
        for g in b.segs:
            if g['net']==net and g['layer']==layer:
                n=max(1,int(math.hypot(g['b'][0]-g['a'][0],g['b'][1]-g['a'][1])/G*2))
                for k in range(n+1):
                    x=g['a'][0]+(g['b'][0]-g['a'][0])*k/n; y=g['a'][1]+(g['b'][1]-g['a'][1])*k/n
                    if abs(x/G-round(x/G))<1e-3 and abs(y/G-round(y/G))<1e-3: c.add((int(round(x/G)),int(round(y/G))))
        for v in b.vias:
            if v['net']==net: c.add((int(round(v['c'][0]/G)),int(round(v['c'][1]/G))))
        return c
    def route(s,net,src,dst,w,layers=(F,),extra_cl=0.05,allow_via=False,max_exp=3_000_000):
        """src/dst: pad names or 'tree'. Returns True and appends segments/vias."""
        b=s.b; hw=w/2
        blk={L:b.blocked(net,L,hw,extra_cl) for L in (F,B)}
        if allow_via:
            vb=b.blocked(net,F,0.3,0.0,for_via=True)|b.blocked(net,B,0.3,0.0,for_via=True)
        if s.bf is not None: blk[B]=blk[B]|s.bf
        icz=np.zeros((N,N),bool)
        for x0,y0,x1,y1 in b.ic_zones(): icz[int(y0/G):int(y1/G)+1,int(x0/G):int(x1/G)+1]=True
        def padcell(name):
            p=b.pad(name); return (int(round(p['ax']/G)),int(round(p['ay']/G))),(p['ax'],p['ay']),p
        starts={}  # (L,ix,iy)->exact point or None
        if src=='tree':
            for L in (F,B):
                for c in s.cells_of(net,L): starts[(L,)+c]=None
            for p in b.pads():
                if p['net']==net and any(abs(g['a'][0]-p['ax'])+abs(g['a'][1]-p['ay'])<1e-3 or abs(g['b'][0]-p['ax'])+abs(g['b'][1]-p['ay'])<1e-3 for g in b.segs if g['net']==net):
                    starts[(F,int(round(p['ax']/G)),int(round(p['ay']/G)))]=(p['ax'],p['ay'])
                    if p['drill']: starts[(B,int(round(p['ax']/G)),int(round(p['ay']/G)))]=(p['ax'],p['ay'])
        else:
            for nm in ([src] if isinstance(src,str) else src):
                c,ex,p=padcell(nm); starts[(F,)+c]=ex
                if p['drill']: starts[(B,)+c]=ex
        gc,gex,gp=padcell(dst); goals={(F,)+gc}
        if gp['drill']: goals.add((B,)+gc)
        for (L,x,y) in list(starts)+list(goals): blk[L][y,x]=False
        gx,gy=gc
        def h(x,y):
            dx,dy=abs(x-gx),abs(y-gy); return (max(dx,dy)+0.4142*min(dx,dy))*G
        pq=[]; best={}; par={}
        for st in starts:
            if st[0] in layers or True:
                k=st+(8,); best[k]=0.0; heapq.heappush(pq,(h(st[1],st[2]),0.0,k))
        exp=0; end=None
        while pq:
            f,g,k=heapq.heappop(pq)
            if g>best.get(k,1e18)+1e-9: continue
            L,x,y,d=k
            if (L,x,y) in goals: end=k; break
            exp+=1
            if exp>max_exp: break
            for nd,(dx,dy) in enumerate(DIRS):
                nx,ny=x+dx,y+dy
                if not(0<=nx<N and 0<=ny<N) or blk[L][ny,nx]: continue
                if dx and dy and (blk[L][y,nx] or blk[L][ny,x]): continue
                c=(1.4142 if dx and dy else 1.0)*G
                if L==B: c*=s.b_cost
                elif icz[ny,nx]: c*=s.ic_cost
                if d!=8 and nd!=d:
                    t=min((nd-d)%8,(d-nd)%8); c+=s.turn*(1 if t==1 else 3 if t==2 else 20)
                nk=(L,nx,ny,nd); ng=g+c
                if ng<best.get(nk,1e18)-1e-9: best[nk]=ng; par[nk]=k; heapq.heappush(pq,(ng+h(nx,ny),ng,nk))
            if allow_via and not vb[y,x] and (1-L) in layers:
                nk=(1-L,x,y,8); ng=g+s.via_cost
                if ng<best.get(nk,1e18)-1e-9: best[nk]=ng; par[nk]=k; heapq.heappush(pq,(ng+h(x,y),ng,nk))
        if end is None: return False
        path=[end]
        while path[-1] in par: path.append(par[path[-1]])
        path.reverse()
        pts=[(k[0],k[1]*G,k[2]*G) for k in path]
        # exact pad centres at both ends
        s0=starts.get(path[0][:3]); 
        if s0: pts.insert(0,(pts[0][0],s0[0],s0[1]))
        pts.append((pts[-1][0],gex[0],gex[1]))
        run=[pts[0]]
        for i in range(1,len(pts)):
            p=pts[i]
            if p[0]!=run[-1][0]:
                s._emit(run,w,net); b.via((p[1],p[2]),net); run=[p]; continue
            run.append(p)
        s._emit(run,w,net); s.last_cost=best[end]; return True
    def _emit(s,run,w,net):
        if len(run)<2: return
        L=run[0][0]; out=[run[0]]
        for i in range(1,len(run)-1):
            a,p,c=out[-1],run[i],run[i+1]
            if abs((p[1]-a[1])*(c[2]-p[2])-(p[2]-a[2])*(c[1]-p[1]))>1e-9: out.append(p)
        out.append(run[-1])
        for a,c in zip(out,out[1:]): s.b.seg((a[1],a[2]),(c[1],c[2]),w,L,net)
