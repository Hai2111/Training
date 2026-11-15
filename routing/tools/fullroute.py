# usage: python fullroute.py <in.kicad_pcb> <workdir> <jar> [--nokeep] [--nets all]
# Runs under KiCad python. Removes ALL tracks, exports DSN, injects pad-gap keepouts, Freerouting, imports SES.
import pcbnew,sys,os,subprocess,itertools,math,re,shutil
from pcbnew import VECTOR2I
inp,wd,jar=sys.argv[1],sys.argv[2],sys.argv[3]; keep='--nokeep' not in sys.argv
passes=[a for a in sys.argv if a.startswith('--passes=')]; passes=int(passes[0].split('=')[1]) if passes else 20
os.makedirs(wd,exist_ok=True)
src=os.path.dirname(os.path.abspath(inp))
pcb=os.path.join(wd,'stm8_rgb_usb_c_v2.kicad_pcb')
if '--phase2' not in sys.argv:
    b=pcbnew.LoadBoard(inp)
    for t in list(b.GetTracks()): b.Remove(t)
    b.Save(pcb)
    sys.exit(subprocess.call([sys.executable,__file__]+sys.argv[1:]+['--phase2']))
b=pcbnew.LoadBoard(pcb)
dsn=os.path.join(wd,'r.dsn'); ses=os.path.join(wd,'r.ses')
assert pcbnew.ExportSpecctraDSN(b,dsn)
MM=1e6
rects=[]
ONLY=[a.split('=')[1].split(',') for a in sys.argv if a.startswith('--only=')]
ONLY=ONLY[0] if ONLY else None
if keep:
    for f in b.GetFootprints():
        if f.GetReference()=='J1': continue
        if ONLY and f.GetReference() not in ONLY: continue
        ps=list(f.Pads())
        for pa,pc in itertools.combinations(ps,2):
            if pa.GetNetname()==pc.GetNetname(): continue
            ba,bc=pa.GetBoundingBox(),pc.GetBoundingBox()
            for l in (pcbnew.F_Cu,pcbnew.B_Cu):
                if not(pa.IsOnLayer(l) and pc.IsOnLayer(l)): continue
                # horizontal neighbours
                ox0=max(ba.GetTop(),bc.GetTop()); ox1=min(ba.GetBottom(),bc.GetBottom())
                oy0=max(ba.GetLeft(),bc.GetLeft()); oy1=min(ba.GetRight(),bc.GetRight())
                if ox1>ox0+0.1*MM:   # overlap in y -> gap in x
                    x0=min(ba.GetRight(),bc.GetRight()); x1=max(ba.GetLeft(),bc.GetLeft())
                    if x1>x0 and (x1-x0)<2.5*MM: rects.append((l,x0,ox0,x1,ox1))
                if oy1>oy0+0.1*MM:   # overlap in x -> gap in y
                    y0=min(ba.GetBottom(),bc.GetBottom()); y1=max(ba.GetTop(),bc.GetTop())
                    if y1>y0 and (y1-y0)<2.5*MM: rects.append((l,oy0,y0,oy1,y1))
    txt=open(dsn,encoding='utf-8').read()
    ko=''
    seen=set()
    for l,x0,y0,x1,y1 in rects:
        key=(l,x0,y0,x1,y1)
        if key in seen: continue
        seen.add(key)
        e=0.0 # exact gap
        X0,X1=x0/1000.0,x1/1000.0; Y0,Y1=-y0/1000.0,-y1/1000.0
        name='F.Cu' if l==pcbnew.F_Cu else 'B.Cu'
        ko+=f'    (keepout "" (polygon {name} 0  {X0:.1f} {Y0:.1f}  {X1:.1f} {Y0:.1f}  {X1:.1f} {Y1:.1f}  {X0:.1f} {Y1:.1f}  {X0:.1f} {Y0:.1f}))\n'
    txt=txt.replace('    (via "Via[0-1]',ko+'    (via "Via[0-1]',1)
    if '--noplane' in sys.argv: txt=re.sub(r'    \(plane /GND[^\n]*\n','',txt)
    open(dsn,'w',encoding='utf-8').write(txt)
print('keepouts',len(rects))
log=os.path.join(wd,'fr.log')
r=subprocess.run(['java','-jar',jar,'-de',dsn,'-do',ses,'--router.autorouter.max_passes='+str(passes),'--gui.enabled=false'],capture_output=True,text=True)
open(log,'w').write(r.stdout+r.stderr)
m=[l for l in (r.stdout+r.stderr).splitlines() if 'Auto-routing stage completed' in l or 'Optimization stage completed' in l]
print('\n'.join(x[-260:] for x in m))
assert os.path.isfile(ses)
b=pcbnew.LoadBoard(pcb)
assert pcbnew.ImportSpecctraSES(b,ses)
n=0
for t in b.GetTracks():
    if t.GetClass()!='PCB_VIA' and t.GetWidth()<200000: t.SetWidth(200000); n+=1
print('widened',n)
b.Save(os.path.join(wd,'routed.kicad_pcb'))
for f in ('stm8_rgb_usb_c_v2.kicad_pro','stm8_rgb_usb_c_v2.kicad_sch','sym-lib-table','stm8_local.kicad_sym'):
    shutil.copy(os.path.join('D:/codex/template/stm8_rgb_usb_c_v2',f),wd)
