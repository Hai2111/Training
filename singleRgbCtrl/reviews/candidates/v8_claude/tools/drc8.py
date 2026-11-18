import sys, math
sys.path.insert(0,'/home/claude/v7'); sys.path.insert(0,'/home/claude/v8')
import drc as d7, kit
from layout_audit import parse_sexpr, kids, kid
def check(path,verbose=True):
    V,U,D=d7.check(path,verbose=False)
    items,holes=d7.load(path)
    # re-load placement from the written file through kit model
    b=kit.Board.__new__(kit.Board); kit.SRC_BAK=kit.SRC; kit.SRC=path; b.__init__(); kit.SRC=kit.SRC_BAK
    X=[]
    ko=[]
    for ref,f in b.fp.items(): pass
    kos=b.keepouts(); refs=[]
    # recover owning component of each keep-out (same order as Board.keepouts)
    for ref,f in b.fp.items():
        if ref[0] in 'RCD' or ref[0]=='Q' or ref=='J1': refs.append(ref)
        elif ref[0]=='J': refs+= [ref]*(len([p for p in f['pads'] if p['type']!='np_thru_hole'])-1)
    assert len(refs)==len(kos)
    for ((x0,y0,x1,y1),inf),ref in zip(kos,refs):
        own={p['net'] for p in b.fp[ref]['pads']}
        for a in items:
            if a['kind']=='seg' and a['layer']=='F.Cu':
                d=d7.sdist(a['sh'],('rr',x0,y0,x1,y1,0.0))
                lim=-a['sh'][3]+1e-3 if (a['net'] in own or not inf) else -1e-3   # own net: centre line must stay out
                if d<lim: X.append((ref,a['name'],a['net']))
    C=b.place_check()
    if verbose:
        print(path); print(' clearance/hole/edge violations:',len(V))
        for v in V: print('  ',v)
        print(' unconnected:',U); print(' dangling:',D)
        print(' traces under R/C/D/Q bodies, between connector pins, under USB shell:',len(X))
        for x in X: print('  ',x)
        print(' courtyard overlaps:',C)
    return V,U,D,X,C
if __name__=='__main__': check(sys.argv[1])
