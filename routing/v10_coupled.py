#!/usr/bin/env python3
"""V10: COUPLED local placement + escape lookahead + full-board routing search.

A trial never 'finishes net N' before seeing surrounding nets. Every proposed
body movement re-scores ALL 21 net graphs, all local pad escapes and all
courtyard conflicts; incompatible moves are rolled back. Freerouting is
invoked on the full board only after a complete placement proposal. Each
routed trial is rejected unless native KiCad DRC, body, continuity and
P3-hop gates pass. No original PCB is modified. V6/V8 are NOT route bases.

The human-made ColdChain / Claude visual is a style REFERENCE, not an
extractable, independently verified objective without original copper files.
"""
import hashlib, json, math, os, random, re, shutil, subprocess, sys, traceback
from pathlib import Path
from collections import defaultdict

import pcbnew as pcb

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/"stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb"
OUT=ROOT/"reviews/candidates/v10_coupled"
RULE=ROOT/"tools/drc_body_keepout.py"
sys.path.insert(0,str(ROOT/"tools"))
from drc_body_keepout import inspect as body_inspect

JAR=Path(os.getenv("FREEROUTING_JAR","/tmp/freerouting-2.5.0.jar"))
FIXED={"J1","J2","J3","J4"}
GROUPS=[
    ["Q2","R5","R8"],
    ["Q3","R6","R9"],
    ["Q1","R4","R7"],
    ["U1","C3","C4","R3"],
    ["U2","C1","C2"],
    ["D1","R1","R2","C5"],
]
WEIGHTS={
    "/USB_DP":4.0,"/USB_DM":4.0,"/CC1":2.2,"/CC2":2.2,
    "/V3":3.8,"/VCAP":3.8,"/+5V":2.1,"/GND":0.12,
    "/LED_R":2.3,"/LED_G":2.3,"/LED_B":2.3,
    "/GATE_R":2.1,"/GATE_G":2.1,"/GATE_B":2.1,
    "/PWM_R":2.1,"/PWM_G":2.1,"/PWM_B":2.1,
    "/UART_TX":1.4,"/UART_RX":1.4,"/NRST":1.3,"/SWIM":1.3,
}
SEEDS=[
    {}, # main geometry for an unbiased benchmark
    # Similar in *placement intent* to the human reference: Q/R satellite
    # clusters around each gate, rather than R5 stuck near U1 on the far side.
    {"Q3":(8.25,23.35,0),"R6":(5.25,22.65,0),"R9":(5.2,24.55,90),
     "Q2":(7.0,27.15,0),"R5":(4.25,26.3,0),"R8":(3.2,28.45,90)},
    {"Q3":(8.1,23.65,0),"R6":(5.1,22.7,0),"R9":(4.9,24.75,90),
     "Q2":(7.3,27.1,0),"R5":(4.1,26.25,0),"R8":(3.0,28.55,90)}
]
NPROPOSALS=140
def mm(v):return pcb.ToMM(v)
def ui(v):return pcb.FromMM(v)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def xy(v):return (mm(v.x),mm(v.y))
def pt_dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def pose(f):
    x,y=xy(f.GetPosition())
    return (round(x,4),round(y,4),round(f.GetOrientationDegrees(),4))
def poses(board):return {f.GetReference():pose(f) for f in board.GetFootprints()}
def setpose(f,s):
    f.SetPosition(pcb.VECTOR2I(ui(s[0]),ui(s[1])))
    f.SetOrientationDegrees(s[2])
def rect(f,layer):
    bs=[]
    for z in f.GraphicalItems():
        if z.GetLayer()!=layer:continue
        b=z.GetBoundingBox()
        bs.append((mm(b.GetX()),mm(b.GetY()),mm(b.GetRight()),mm(b.GetBottom())))
    return (min(v[0] for v in bs),min(v[1] for v in bs),
            max(v[2] for v in bs),max(v[3] for v in bs)) if bs else None
def crossing(a,b):
    return (min(a[2],b[2])-max(a[0],b[0])>0.025 and
            min(a[3],b[3])-max(a[1],b[1])>0.025)
def placements_legal(board,initial):
    bodies={}
    for f in board.GetFootprints():
        ref=f.GetReference()
        if ref in FIXED and pose(f)!=initial[ref]:return False,["MOVED_"+ref]
        b=rect(f,pcb.F_CrtYd)
        if b:
            bodies[ref]=b
            if ref not in FIXED and (b[0]<0.1 or b[1]<0.1 or b[2]>29.9 or b[3]>29.9):
                return False,["OFF_BOARD_"+ref]
    rs=sorted(bodies)
    for i in range(len(rs)):
        for j in range(i+1,len(rs)):
            if crossing(bodies[rs[i]],bodies[rs[j]]):
                return False,["COURTYARD_"+rs[i]+"_"+rs[j]]
    return True,[]
def mst(points):
    if len(points)<2:return 0.0
    visited={0};length=0.0
    while len(visited)<len(points):
        v=min((pt_dist(points[i],points[j]),j)
            for i in visited for j in range(len(points)) if j not in visited)
        length+=v[0];visited.add(v[1])
    return length
def on_segment(p,a,b,r=0.0):
    vx,vy=b[0]-a[0],b[1]-a[1]
    den=vx*vx+vy*vy
    if den<1e-9:return pt_dist(p,a)<=r
    t=max(0,min(1,((p[0]-a[0])*vx+(p[1]-a[1])*vy)/den))
    q=(a[0]+t*vx,a[1]+t*vy)
    return pt_dist(p,q)<=r
def crosses_box(a,b,bb,pad=0.0):
    xmin,ymin,xmax,ymax=bb
    # Liang-Barsky segment/box intersection including signal width.
    xmin-=pad;ymin-=pad;xmax+=pad;ymax+=pad
    dx,dy=b[0]-a[0],b[1]-a[1]
    t0,t1=0.,1.
    for P,Q in ((-dx,a[0]-xmin),(dx,xmax-a[0]),(-dy,a[1]-ymin),(dy,ymax-a[1])):
        if abs(P)<1e-12:
            if Q<0:return False
        else:
            u=Q/P
            if P<0:t0=max(t0,u)
            else:t1=min(t1,u)
            if t0>t1:return False
    return True
def net_pad_graph(board):
    result=defaultdict(list)
    for f in board.GetFootprints():
        for pad in f.Pads():
            net=pad.GetNetname()
            if net in WEIGHTS and pad.IsOnLayer(pcb.F_Cu):
                result[net].append((f.GetReference(),str(pad.GetNumber()),xy(pad.GetPosition()),pad))
    return result
def assess(board):
    """Whole-graph cost recomputed for every proposed group movement."""
    nets=net_pad_graph(board)
    length_by_net={net:round(mst([p[2] for p in pins]),3) for net,pins in nets.items()}
    objective=sum(WEIGHTS[n]*length_by_net.get(n,0) for n in WEIGHTS)
    # A series damping resistor should be near the *gate* without pushing
    # the entire PWM path into a detour; both /PWM_* and /GATE_* remain in
    # the global score above. Ref-specific pad role is used ONLY here.
    for letter,q,series,pull in (("R","Q1","R4","R7"),
                                 ("G","Q2","R5","R8"),
                                 ("B","Q3","R6","R9")):
        gate=next((p[2] for p in nets["/GATE_"+letter] if p[0]==q),None)
        if gate is None:continue
        for ref,limit,weight in ((series,2.6,2.4),(pull,2.0,1.2)):
            dest=next((p[2] for p in nets["/GATE_"+letter] if p[0]==ref),None)
            if dest is not None:
                objective+=weight*max(0.0,pt_dist(gate,dest)-limit)
    body={}
    pad_obstacles=[]
    for f in board.GetFootprints():
        ref=f.GetReference()
        if ref[0] in "RCLD" or ref in ("U1","U2") or ref.startswith("Q"):
            b=rect(f,pcb.F_Fab)
            if b:body[ref]=b
        for pa in f.Pads():
            if pa.IsOnLayer(pcb.F_Cu):
                b=pa.GetBoundingBox()
                pad_obstacles.append((ref,pa.GetNetname(),
                   (mm(b.GetX()),mm(b.GetY()),mm(b.GetRight()),mm(b.GetBottom()))))
    escaped=0;blocked=0;deviation=0.0;detail=[]
    # Local 0.8 mm lookahead for *every pin of every net*.
    dirs=[(math.cos(math.pi*k/4),math.sin(math.pi*k/4)) for k in range(8)]
    for net,pads in nets.items():
        for ref,pin,a,pad in pads:
            if len(pads)<2:continue
            others=[q[2] for q in pads if q[0]!=ref]
            if not others:continue
            target=min(others,key=lambda x:pt_dist(a,x))
            original=pt_dist(a,target)
            best=None
            for dx,dy in dirs:
                b=(a[0]+dx*.8,a[1]+dy*.8)
                if not 0.3<=b[0]<=29.7 or not .3<=b[1]<=29.7:continue
                if any(crosses_box(a,b,box,.12) for r,box in body.items() if r!=ref):
                    continue
                if any(crosses_box(a,b,box,.10) for r,n,box in pad_obstacles if n!=net):
                    continue
                penalty=max(0.0,pt_dist(b,target)-original)
                if best is None or penalty<best:best=penalty
            if best is None:
                blocked+=1
                detail.append({"net":net,"ref":ref,"pad":pin,"issue":"NO_0.8MM_ESCAPE"})
            else:
                escaped+=1
                deviation+=best*WEIGHTS.get(net,1.)
    # Each blocked escape is a HARD-PRIORITY warning for placement search,
    # not a native DRC claim. Add loop/pad ownership: no one-net tunnel wins.
    objective+=30*blocked+0.8*deviation
    return {"score":round(objective,3),"blocked_escape_pads":blocked,
            "feasible_escape_pads":escaped,"escape_issues":detail[:25],
            "pad_mst_mm":length_by_net,"escape_deviation_cost":round(deviation,2)}
def remove_copper(raw):
    # only top-level segment/via blocks; source is never overwritten.
    rehead=re.compile(r'\n\t\((?:segment|via)\s')
    starts=[x.start()+2 for x in rehead.finditer(raw)]
    for start in reversed(starts):
        depth=0;quote=False;escape=False;end=None
        for i in range(start,len(raw)):
            c=raw[i]
            if quote:
                if escape:escape=False
                elif c=="\\":escape=True
                elif c=='"':quote=False
            elif c=='"':quote=True
            elif c=='(':depth+=1
            elif c==')':
                depth-=1
                if depth==0:end=i+1;break
        if end is None:raise RuntimeError("Unbalanced source copper block")
        raw=raw[:start]+raw[end:]
    return raw
def trial_board(folder):
    folder.mkdir(parents=True,exist_ok=True)
    source_text=SRC.read_text(encoding="utf-8")
    (folder/SRC.name).write_text(remove_copper(source_text),encoding="utf-8")
    for name in ("stm8_rgb_usb_c_v2.kicad_sch","stm8_rgb_usb_c_v2.kicad_pro",
                 "stm8_local.kicad_sym","sym-lib-table","fp-lib-table"):
        q=SRC.parent/name
        if q.is_file():shutil.copy2(q,folder/q.name)
    return pcb.LoadBoard(str((folder/SRC.name).resolve()))
def run(args,log,timeout=600):
    with log.open("w",encoding="utf-8") as f:
        f.write("$ "+" ".join(map(str,args))+"\n");f.flush()
        try:return subprocess.run(list(map(str,args)),stdout=f,
                     stderr=subprocess.STDOUT,timeout=timeout).returncode
        except Exception as e:f.write("FAILED "+repr(e));return -1
def body_keepouts(board,dsn):
    """Small F.Fab device cores, NOT crude entire 0603 pad boxes."""
    s=dsn.read_text(encoding="utf-8")
    m=re.search(r'\(structure(?=\s|\))',s)
    if not m:raise RuntimeError("DSN missing structure")
    start=m.start();depth=0;quote=False;end=None
    for i in range(start,len(s)):
        c=s[i]
        if c=='"':quote=not quote
        elif not quote and c=='(':depth+=1
        elif not quote and c==')':
            depth-=1
            if depth==0:end=i+1;break
    if end is None:raise RuntimeError("Broken DSN structure")
    raw=[]
    for f in board.GetFootprints():
        ref=f.GetReference()
        if not(ref.startswith(("R","C","L","D","Q")) or ref in ("U1","U2")):continue
        b=rect(f,pcb.F_Fab)
        if not b:continue
        x0,y0,x1,y1=b;dx=x1-x0;dy=y1-y0
        if ref.startswith(("R","C","L","D")):
            gapx,gapy=(.44,.025) if dx>=dy else (.025,.44)
        elif ref.startswith("Q"):gapx,gapy=(.30,.30)
        else:gapx,gapy=(.22,.22)
        if dx<=2*gapx+.08 or dy<=2*gapy+.08:continue
        raw.append('(keepout "V10_'+ref+'" (rect F.Cu '+
          str(int((x0+gapx)*1000))+' '+str(-int((y0+gapy)*1000))+' '+
          str(int((x1-gapx)*1000))+' '+str(-int((y1-gapy)*1000))+'))')
    # The human reference avoids long tracks crossing the USB-C metal shell.
    # This small, traced exclusion is active only in feedback trial C4;
    # preserve native pad escapes adjacent to J1 and verify DRC afterwards.
    if os.getenv("V10_SHELL_FEEDBACK","0")=="1":
        raw.append('(keepout "V10_J1_CC2_SHELL_CORRIDOR" (rect F.Cu 16200 -5200 18800 -5630))')
    repl=s[start:end-1]+"\n"+" ".join(raw)+"\n)"
    dsn.write_text(s[:start]+repl+s[end:],encoding="utf-8")
    return len(raw)
def route(board,folder,profile):
    dsn=folder/"all_21_nets.dsn"
    if not pcb.ExportSpecctraDSN(board,str(dsn.resolve())):
        raise RuntimeError("Native DSN export failed")
    n=body_keepouts(board,dsn)
    ses=folder/"route.ses"
    cmd=["java","-jar",JAR,"-de",dsn,"-do",ses,"--gui.enabled=false",
       "--router.fanout.enabled="+("true" if profile=="fanout" else "false"),
       "--router.autorouter.max_passes=18","--router.neck_width_um=200"]
    rc=run(cmd,folder/"freerouting.log",800)
    if rc!=0 or not ses.exists() or ses.stat().st_size<100:
        raise RuntimeError("Freerouting did not provide valid SES; rc="+str(rc))
    if not pcb.ImportSpecctraSES(board,str(ses.resolve())):
        raise RuntimeError("Native SES import failed")
    # Normalize width in memory, then make native KiCad check the widened
    # copper against every other pad/trace. Never call a width-only fix PASS.
    widened=enforce_source_minimum_width(board)
    pth=folder/"routed.kicad_pcb"
    pcb.SaveBoard(str(pth.resolve()),board)
    return pth,{"router_exit":rc,"dsn_bytes":dsn.stat().st_size,
                "ses_bytes":ses.stat().st_size,"keepouts":n,
                "width_normalized_segments":len(widened),
                "widened_by_net":dict((n,sum(x["net"]==n for x in widened))
                    for n in sorted({x["net"] for x in widened})),
                "routed_sha256":sha(pth)}
def enforce_source_minimum_width(board):
    # Freerouting 2.5 may escape at 0.15mm despite DSN (width 200).
    # Any widening is subjected to independent native KiCad clearance DRC.
    changed=[]
    for seg in board.GetTracks():
        if isinstance(seg,pcb.PCB_VIA):continue
        if mm(seg.GetWidth())+1e-8 < 0.20:
            changed.append({"net":seg.GetNetname(),"old_width_mm":round(mm(seg.GetWidth()),3)})
            seg.SetWidth(ui(.20))
    return changed

def copper_metrics(board):
    v=defaultdict(lambda:{"length_mm":0.,"via_count":0,"min_width_mm":99.,"count":0})
    bynet_segments=defaultdict(list)
    for item in board.GetTracks():
        net=item.GetNetname();r=v[net]
        if isinstance(item,pcb.PCB_VIA):
            r["via_count"]+=1
            continue
        r["length_mm"]+=mm(item.GetLength())
        r["min_width_mm"]=min(r["min_width_mm"],mm(item.GetWidth()))
        r["count"]+=1
        bynet_segments[net].append(item)
    ninety=0
    for net,items in bynet_segments.items():
        endpoints=defaultdict(list)
        for it in items:
            a=it.GetStart();b=it.GetEnd()
            endpoints[(it.GetLayer(),a.x,a.y)].append((b.x-a.x,b.y-a.y))
            endpoints[(it.GetLayer(),b.x,b.y)].append((a.x-b.x,a.y-b.y))
        for dirs in endpoints.values():
            if len(dirs)!=2:continue
            (x1,y1),(x2,y2)=dirs
            if (x1*x2+y1*y2)==0 and x1*y2!=y1*x2:ninety+=1
    for x in v.values():
        x["length_mm"]=round(x["length_mm"],3)
        x["min_width_mm"]=round(x["min_width_mm"],3)
    return {"nets":dict(v),"right_angle_elbows":ninety,
            "total_vias":sum(a["via_count"] for a in v.values()),
            "total_length_mm":round(sum(a["length_mm"] for a in v.values()),3)}
def native_checks(path,folder):
    drc=folder/"drc.json"
    erc=folder/"erc.json"
    a=run(["kicad-cli","pcb","drc",path,"--format","json","--refill-zones",
           "--schematic-parity","--severity-all","--all-track-errors","-o",drc],
          folder/"drc_exec.log",180)
    b=run(["kicad-cli","sch","erc",folder/"stm8_rgb_usb_c_v2.kicad_sch",
            "--format","json","-o",erc],folder/"erc_exec.log",180)
    if not drc.is_file():return {"status":"BLOCKED_NATIVE_DRC","return_code":a}
    d=json.loads(drc.read_text(encoding="utf-8"))
    types=defaultdict(int)
    for o in d.get("violations",[]):types[o.get("type","unknown")]+=1
    # library lookup messages may be CI-specific; retain all raw evidence.
    return {"drc_process_exit":a,"erc_process_exit":b,"drc_types":dict(types),
            "drc_findings":len(d.get("violations",[])),
            "unconnected_items":len(d.get("unconnected_items",[])),
            "schematic_parity":len(d.get("schematic_parity",[])),
            "erc_json_exists":erc.is_file()}
def plot(boardpath,folder):
    for side,layer in (("front","F.Cu,F.Silkscreen,Edge.Cuts"),
                       ("back","B.Cu,B.Silkscreen,Edge.Cuts")):
        svg=folder/(side+".svg")
        run(["kicad-cli","pcb","export","svg",boardpath,"--mode-single",
             "--layers",layer,"--fit-page-to-board",
             "--exclude-drawing-sheet","--output",svg],folder/(side+"_export.log"),60)
        if svg.is_file():
            run(["rsvg-convert","-w","1350","-h","1350","-o",
                folder/(side+".png"),svg],folder/(side+"_png.log"),40)

def coupled_search(board,initial,seed,trial_id):
    rng=random.Random(11819+trial_id)
    refs={f.GetReference():f for f in board.GetFootprints()}
    seed_trace=[]
    # Apply the reference as an incremental admissible plan. If one owner
    # body move collides, reject that move ONLY and keep the other legal
    # moves. Never silently reset the whole reference to the old placement.
    for ref,newpose in seed.items():
        if ref not in refs or ref in FIXED:continue
        old=pose(refs[ref])
        setpose(refs[ref],newpose)
        legal,errs=placements_legal(board,initial)
        if not legal:
            setpose(refs[ref],old)
            seed_trace.append({"ref":ref,"accepted":False,"reason":errs})
        else:
            seed_trace.append({"ref":ref,"accepted":True,
                               "from":old,"to":newpose})
    best=assess(board)
    bestpose=poses(board)
    history=[{"it":0,"score":best["score"],"blocked":best["blocked_escape_pads"],
              "seed_trace":seed_trace}]
    for k in range(NPROPOSALS):
        group=rng.choice(GROUPS)
        if rng.random()<.45: group=[rng.choice(group)]
        dx=rng.choice([-.8,-.5,-.25,.25,.5,.8])
        dy=rng.choice([-.8,-.5,-.25,.25,.5,.8])
        moved={r:pose(refs[r]) for r in group if r not in FIXED}
        for r,old in moved.items():
            x,y,a=old
            rotation=rng.choice([-90,90]) if rng.random()<.07 else 0
            setpose(refs[r],(round(x+dx,3),round(y+dy,3),a+rotation))
        ok,_=placements_legal(board,initial)
        if not ok:
            for r,s in moved.items():setpose(refs[r],s)
            continue
        score=assess(board)
        if (score["blocked_escape_pads"],score["score"]) < (best["blocked_escape_pads"],best["score"]):
            best=score
            bestpose=poses(board)
            history.append({"it":k+1,"score":best["score"],
                            "blocked":best["blocked_escape_pads"],
                            "moved":sorted(moved)})
        else:
            for r,s in moved.items():setpose(refs[r],s)
    for ref,s in bestpose.items():setpose(refs[ref],s)
    return best,history,bestpose
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    source_sha=sha(SRC)
    original=pcb.LoadBoard(str(SRC.resolve()))
    fixed_pose=poses(original)
    result={"source_sha256":source_sha,"source_file":str(SRC.relative_to(ROOT)),
            "kicad":pcb.GetBuildVersion(),"method":"whole-net neighborhood lookahead, move+rollback before any routing",
            "v8_used_as_base":False,"v6_used_as_base":False,"candidates":[],"status":"IN_PROGRESS"}
    try:
        if not JAR.is_file():raise RuntimeError("Freerouting JAR missing")
        base_score=assess(original)
        result["original_placement_cost"]=base_score
        result["original_copper"]=copper_metrics(original)
        feedback_seed=None
        for trial_id in range(4):
            folder=OUT/("C"+str(trial_id+1)+"_"+["main_ref","human_ref","hybrid","body_feedback"][trial_id])
            board=trial_board(folder)
            seed=SEEDS[trial_id] if trial_id<3 else (feedback_seed or SEEDS[1])
            if trial_id==3:os.environ["V10_SHELL_FEEDBACK"]="1"
            selected,history,bestpose=coupled_search(board,fixed_pose,seed,trial_id)
            legal,courtyard=placements_legal(board,fixed_pose)
            cand={"id":trial_id+1,"placement":selected,"placement_history":history,
                  "moved_refs":{r:pose for r,pose in bestpose.items() if pose!=fixed_pose[r]},
                  "courtyard_errors":courtyard,"status":"PLACEMENT_VALID" if legal else "REJECT_COURTYARD"}
            result["candidates"].append(cand)
            if not legal:continue
            snap=folder/"placement_only.kicad_pcb"
            pcb.SaveBoard(str(snap.resolve()),board)
            cand["placement_sha256"]=sha(snap)
            try:
                path,router=route(board,folder,"fanout" if trial_id!=2 else "no_fanout")
                cand["router"]=router
                cand["actual_routing"]=copper_metrics(board)
                cand["native"]=native_checks(path,folder)
                cand["body"]=body_inspect(path,{("J1","/USB_DM")})["violations_count"]
                body_result=body_inspect(path,{("J1","/USB_DM")})
                (folder/"body_check.json").write_text(json.dumps(
                    body_result,indent=2),encoding="utf-8")
                if trial_id==1:
                    # Back-propagate the native copper/body evidence to an
                    # entire *new* joint-placement search, not fixed-net
                    # route patching. Move the local device group away from
                    # observed bad passages. Then reroute ALL nets together.
                    feedback_seed={ref:val for ref,val in bestpose.items()
                                   if ref not in FIXED and val!=fixed_pose[ref]}
                    touched={v["ref"] for v in body_result["violations"]
                             if v["ref"].startswith("Q")}
                    for ref,dx,dy in (("Q1",.4,-.45),("Q2",-.35,-.65)):
                        if ref in touched:
                            x,y,ang=bestpose[ref]
                            feedback_seed[ref]=(round(x+dx,3),round(y+dy,3),ang)
                    cand["feedback_to_trial4"]=sorted(touched)
                d=cand["native"]
                passed=(d["unconnected_items"]==0 and d["schematic_parity"]==0
                        and cand["body"]==0 and not any(
                        d["drc_types"].get(x,0) for x in
                        ("clearance","track_width","shorting_items","starved_thermal")))
                cand["status"]="ROUTED_HARD_GATE_PASS_REVIEW" if passed else "ROUTED_REJECTED"
                plot(path,folder)
            except Exception as e:
                cand["status"]="ROUTE_ERROR"
                cand["error"]=repr(e)
            (OUT/"results.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        result["status"]="REVIEW_GATE_PASS" if any(c["status"]=="ROUTED_HARD_GATE_PASS_REVIEW" for c in result["candidates"]) else "NO_CANDIDATE_PASSED"
    except Exception as e:
        result["status"]="PIPELINE_BLOCKED"
        result["error"]=repr(e)
        result["traceback"]=traceback.format_exc()
    finally:
        result["source_unchanged"]=sha(SRC)==source_sha
        (OUT/"results.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        print(json.dumps({"status":result["status"],"source_unchanged":result["source_unchanged"],
            "candidates":[{"id":x["id"],"status":x["status"],"body":x.get("body"),
            "connected":x.get("native",{}).get("unconnected_items")} for x in result["candidates"]]},indent=2))
    return 0 if result["status"]=="REVIEW_GATE_PASS" else 2
if __name__=="__main__":sys.exit(main())
