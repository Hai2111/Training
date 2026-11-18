import re, math, uuid, numpy as np, cv2
from scipy import ndimage
import kit
from kit import F,B
def norm(a):
    a=((a+180)%360)-180
    return 180 if a==-180 else a
def fnum(v): return ('%.6f'%v).rstrip('0').rstrip('.') if '.' in '%.6f'%v else str(v)
def blocks(txt,head):
    out=[]; i=0
    while True:
        i=txt.find(head,i)
        if i<0: break
        d=0; j=i+1
        while True:
            c=txt[j]
            if c=='"':
                j=txt.index('"',j+1)
            elif c=='(': d+=1
            elif c==')':
                d-=1
                if d==0: break
            j+=1
        out.append((i,j+2)); i=j
    return out
def area(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2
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
def make_fill(b,S=100):
    n=30*S+1; cu=np.zeros((n,n),np.uint8); px=lambda v:int(round(v*S))
    cv2.rectangle(cu,(px(0.3005),px(0.3005)),(px(29.6995),px(29.6995)),1,-1)
    cut=np.zeros((n,n),np.uint8); cl=0.25+0.02
    for p in b.pads():
        if not p['drill']: continue
        dr=p['drill']
        if dr[0]=='oval':
            dw,dh=float(dr[1]),float(dr[2])
            if round(p['la']+b.fp[p['ref']]['pos'][2])%180==90: dw,dh=dh,dw
        else: dw=dh=float(dr[0])
        if p['net']=='/GND' and p['type']=='thru_hole': continue
        r=min(dw,dh)/2
        cv2.line(cut,(px(p['ax']-(dw/2-r)),px(p['ay']-(dh/2-r))),(px(p['ax']+(dw/2-r)),px(p['ay']+(dh/2-r))),1,2*px(r+cl))
        if p['type']=='thru_hole':
            cv2.rectangle(cut,(px(p['ax']-p['aw']/2-cl),px(p['ay']-p['ah']/2-cl)),(px(p['ax']+p['aw']/2+cl),px(p['ay']+p['ah']/2+cl)),1,-1)
    for g in b.segs:
        if g['layer']==B and g['net']!='/GND':
            cv2.line(cut,(px(g['a'][0]),px(g['a'][1])),(px(g['b'][0]),px(g['b'][1])),1,2*px(g['w']/2+cl))
    for v in b.vias:
        if v['net']!='/GND': cv2.circle(cut,(px(v['c'][0]),px(v['c'][1])),px(0.3+cl),1,-1)
    cu[cut==1]=0
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*px(0.1)+1,2*px(0.1)+1)); cu=cv2.morphologyEx(cu,cv2.MORPH_OPEN,k)
    lab,nl=ndimage.label(cu); keep=set(); anchors=[]
    for v in b.vias:
        if v['net']=='/GND': anchors.append(('via',v['c']))
    for p in b.pads():
        if p['net']=='/GND' and p['type']=='thru_hole': anchors.append((p['name'],(p['ax'],p['ay'])))
    comp={}
    for nm,c in anchors:
        # sample a ring just outside the hole/pad centre
        l=0
        for dx,dy in ((0.28,0),(-0.28,0),(0,0.28),(0,-0.28),(0.7,0),(-0.7,0),(0,1.0),(0,-1.0)):
            l=lab[px(c[1]+dy),px(c[0]+dx)]
            if l: break
        comp[(nm,c)]=l
    main=max(set(comp.values()),key=lambda l:list(comp.values()).count(l))
    lost=[k for k,l in comp.items() if l!=main]
    cu=(lab==main).astype(np.uint8)
    cs,hier=cv2.findContours(cu,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    polys=[]
    for i,c in enumerate(cs):
        if hier[0][i][3]!=-1: continue
        conv=lambda c:[(round(q[0][0]/S,4),round(q[0][1]/S,4)) for q in cv2.approxPolyDP(c,0.6,True)]
        outer=conv(c); holes=[]; j=hier[0][i][2]
        while j!=-1:
            hpts=conv(cs[j])
            if len(hpts)>=3: holes.append(hpts)
            j=hier[0][j][0]
        polys.append(fracture(outer,holes))
    return polys,lost,cu
def write(b,path):
    txt=b.txt
    # 1) footprints
    fb=blocks(txt,'\t(footprint '); out=[]; last=0
    for i,j in fb:
        blk=txt[i:j]; ref=re.search(r'\(property "Reference" "([^"]+)"',blk)[1]
        ox,oy,orot=b.fp[ref]['orig']; x,y,rot=b.fp[ref]['pos']; d=rot-orot
        cnt=[0]
        def rep(m):
            cnt[0]+=1
            if cnt[0]==1:
                return '(at %s %s%s)'%(fnum(x),fnum(y),'' if norm(rot)==0 else ' '+fnum(norm(rot)))
            a=float(m[3]) if m[3] else 0.0
            if d==0: return m[0]
            na=norm(a+d)
            return '(at %s %s%s)'%(m[1],m[2],'' if na==0 else ' '+fnum(na))
        blk=re.sub(r'\(at ([\d.\-]+) ([\d.\-]+)(?: ([\d.\-]+))?\)',rep,blk)
        out.append(txt[last:i]); out.append(blk); last=j
    out.append(txt[last:]); txt=''.join(out)
    # 2) drop old tracks/vias
    for head in ('\t(segment\n','\t(via\n'):
        bl=blocks(txt,head)
        for i,j in reversed(bl): txt=txt[:i]+txt[j:]
    new=''
    for g in b.segs:
        new+='\t(segment\n\t\t(start %s %s)\n\t\t(end %s %s)\n\t\t(width %s)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'%(fnum(g['a'][0]),fnum(g['a'][1]),fnum(g['b'][0]),fnum(g['b'][1]),fnum(g['w']),'F.Cu' if g['layer']==F else 'B.Cu',g['net'],uuid.uuid4())
    for v in b.vias:
        new+='\t(via\n\t\t(at %s %s)\n\t\t(size 0.6)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)\n'%(fnum(v['c'][0]),fnum(v['c'][1]),v['net'],uuid.uuid4())
    z=txt.index('\t(zone\n'); txt=txt[:z]+new+txt[z:]
    # 3) fill
    polys,lost,cu=make_fill(b)
    fp=blocks(txt,'\t\t(filled_polygon\n'); assert len(fp)==1
    body=''
    for pts in polys:
        body+='\t\t(filled_polygon\n\t\t\t(layer "B.Cu")\n\t\t\t(pts\n'+'\n'.join('\t\t\t\t'+' '.join('(xy %s %s)'%(fnum(a),fnum(c)) for a,c in pts[k:k+5]) for k in range(0,len(pts),5))+'\n\t\t\t)\n\t\t)\n'
    txt=txt[:fp[0][0]]+body+txt[fp[0][1]:]
    open(path,'w').write(txt); return lost,len(polys)
