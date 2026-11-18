import sys, math; sys.path.insert(0,'/home/claude/layoutrule/tools')
from layout_audit import parse_sexpr, kids, kid
def load(path):
    t=parse_sexpr(open(path).read()); B={'pads':[], 'segs':[], 'vias':[], 'fps':{}, 'tree':t}
    for fp in kids(t,'footprint'):
        at=kid(fp,'at'); x,y=float(at[1]),float(at[2]); a=float(at[3]) if len(at)>3 else 0
        ref=[p for p in kids(fp,'property') if p[1]=='Reference'][0][2]
        B['fps'][ref]=(x,y,a)
        r=math.radians(a)
        for p in kids(fp,'pad'):
            pa=kid(p,'at'); px,py=float(pa[1]),float(pa[2]); pr=float(pa[3]) if len(pa)>3 else 0
            ax=x+px*math.cos(r)+py*math.sin(r); ay=y-px*math.sin(r)+py*math.cos(r)
            sz=kid(p,'size'); w,h=float(sz[1]),float(sz[2])
            if round(pr)%180==90: w,h=h,w
            n=kid(p,'net'); dr=kid(p,'drill')
            B['pads'].append(dict(ref=ref,num=p[1],type=p[2],x=ax,y=ay,w=w,h=h,net=(n[-1] if n else ''),layers=kid(p,'layers')[1:],drill=dr[1:] if dr else None))
    for s in kids(t,'segment'):
        B['segs'].append(dict(x1=float(kid(s,'start')[1]),y1=float(kid(s,'start')[2]),x2=float(kid(s,'end')[1]),y2=float(kid(s,'end')[2]),w=float(kid(s,'width')[1]),layer=kid(s,'layer')[1],net=kid(s,'net')[-1]))
    for v in kids(t,'via'):
        B['vias'].append(dict(x=float(kid(v,'at')[1]),y=float(kid(v,'at')[2]),size=float(kid(v,'size')[1]),drill=float(kid(v,'drill')[1]),net=kid(v,'net')[-1]))
    return B
