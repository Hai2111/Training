import pcbnew,sys,itertools,math
mm=pcbnew.ToMM
def run(path,verbose=False):
    b=pcbnew.LoadBoard(path)
    segs=[(t,(mm(t.GetStart().x),mm(t.GetStart().y)),(mm(t.GetEnd().x),mm(t.GetEnd().y))) for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
    def inter(p1,p2,p3,p4):
        def o(a,b_,c): return (b_[0]-a[0])*(c[1]-a[1])-(b_[1]-a[1])*(c[0]-a[0])
        return o(p3,p4,p1)*o(p3,p4,p2)<0 and o(p1,p2,p3)*o(p1,p2,p4)<0
    hits=[]
    for f in b.GetFootprints():
        ref=f.GetReference()
        if ref=='J1': continue
        ps=[(p,(mm(p.GetPosition().x),mm(p.GetPosition().y))) for p in f.Pads()]
        for (pa,a),(pc,c) in itertools.combinations(ps,2):
            if math.dist(a,c)>3.2: continue
            if pa.GetNetname()==pc.GetNetname(): continue
            for t,s,e in segs:
                if t.GetNetname() in (pa.GetNetname(),pc.GetNetname()): continue
                if not(pa.IsOnLayer(t.GetLayer()) and pc.IsOnLayer(t.GetLayer())): continue
                if inter(a,c,s,e): hits.append((ref,pa.GetNumber(),pc.GetNumber(),t.GetNetname(),t.GetLayerName()))
    return sorted(set(hits))
for p in sys.argv[1:]:
    h=run(p); print(p.split('/')[-1],len(h))
    for x in h: print('  ',x)
