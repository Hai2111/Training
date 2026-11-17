#!/usr/bin/env python3
"""V9: from original main PCB -> placement -> P1 body gate -> P2 -> P3.
Never use V6/V8 candidate as a base. Always write real DSN/SES evidence.
"""
import hashlib,json,math,os,re,shutil,subprocess,sys,traceback
from pathlib import Path
import pcbnew as p

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
SOURCE=ROOT/"stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb"
V6=ROOT/"reviews/candidates/v6_500mA/stm8_rgb_usb_c_v2.kicad_pcb"
sys.path.insert(0,str(ROOT/"tools"))
from drc_body_keepout import inspect as check_body, fab_body

JAR=Path(os.getenv("FREEROUTING_JAR","/tmp/freerouting-2.5.0.jar"))
P1=["/USB_DP","/USB_DM","/CC1","/CC2","/V3","/VCAP"]
P2=["/+5V","/LED_R","/LED_G","/LED_B","/GATE_R","/GATE_G","/GATE_B"]
P3=["/UART_TX","/UART_RX","/SWIM","/NRST","/PWM_R","/PWM_G","/PWM_B"]
CLASSES=[("V9_P1",P1,200),("V9_P2_PWR",["/+5V"],300),
 ("V9_P2_LED",["/LED_R","/LED_G","/LED_B"],300),
 ("V9_P2_GATE",["/GATE_R","/GATE_G","/GATE_B"],200),
 ("V9_P3",P3,200),("V9_GND",["/GND"],200)]
IGNORED={"P1":"V9_P2_PWR,V9_P2_LED,V9_P2_GATE,V9_P3,V9_GND,V9_NC",
         "P2":"V9_P3,V9_GND,V9_NC","P3":"V9_GND,V9_NC"}
POSES=[
 {"R3":(15.5,13.5,0),"R5":(4.7,24.5,0),"R6":(11.3,21.5,180),
  "R8":(5.0,27.,-90),"R9":(5.45,22.,-90),"Q3":(8.,22.5,-90),"C1":(4.5,19.2,180)},
 {"R3":(15.5,13.5,0),"R5":(4.7,24.5,0),"R6":(11.8,21.5,180),
  "R8":(4.3,27.,-90),"R9":(5.45,22.,-90),"Q3":(8.,22.5,-90),"C1":(4.5,19.2,180),
  "R2":(16.5,10.75,-90),"C2":(15.5,16.,0),"U2":(10.,15.,0)},
 {"R3":(15.5,13.5,0),"R5":(4.7,24.5,0),"R6":(11.8,21.5,180),
  "R8":(4.3,27.,-90),"R9":(5.45,22.,-90),"Q3":(8.,22.5,-90),"C1":(4.5,19.2,180),
  "R2":(16.5,10.75,-90),"C2":(15.5,16.,0),"U2":(10.,15.,0),"C4":(15.5,19.6,180),"R4":(24.,22.75,0)}
]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def mm(n):return p.ToMM(n)
def pos(board):
    return {f.GetReference():(round(mm(f.GetPosition().x),4),round(mm(f.GetPosition().y),4),round(f.GetOrientationDegrees(),3)) for f in board.GetFootprints()}
def execute(args,log,timeout=650):
    with Path(log).open("w",encoding="utf-8") as f:
        f.write("$ "+" ".join(map(str,args))+"\n");f.flush()
        try:return subprocess.run(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
        except Exception as e:f.write("RUNTIME_ERROR "+repr(e));return -1
def scope(s,tag,start=0):
    m=re.search(r'\('+re.escape(tag)+r'(?=\s|\))',s[start:])
    if not m:raise ValueError("no scope: "+tag)
    a=start+m.start();d=0;quote=False;esc=False
    for k in range(a,len(s)):
        c=s[k]
        if quote:
            if esc:esc=False
            elif c=="\\":esc=True
            elif c=='"':quote=False
        elif c=='"':quote=True
        elif c=='(':d+=1
        elif c==')':
            d-=1
            if d==0:return (a,k+1)
    raise ValueError("unbalanced "+tag)
def make_dsn(board,dir,stage):
    path=dir/(stage+".dsn")
    if not p.ExportSpecctraDSN(board,str(path.resolve())):raise RuntimeError("Cannot export DSN")
    s=path.read_text()
    x,y=scope(s,"network");sn=s[x:y]
    cls=[];where=0
    while True:
        try:a,b=scope(sn,"class",where)
        except ValueError:break
        cls.append((a,b));where=b
    if not cls:raise RuntimeError("DSN network classes absent")
    extras=[]
    for a,b in cls:
        old=sn[a:b]
        if old.startswith("(class kicad_default"):
            extras=re.findall(r'"unconnected-\([^)]+\)"',old)
    if len(set(sum((nets for _,nets,_ in CLASSES),[])))!=21:
        raise RuntimeError("Must classify all 21 nets")
    allowed=set(P1+["/GND"])
    if stage in ("P2","P3"):allowed.update(P2)
    if stage=="P3":allowed.update(P3)
    # Freerouting fanout is allowed to ignore an -inc class filter.
    # Therefore remove NOT-YET-ELIGIBLE network definitions entirely
    # from THIS STAGE's DSN, preserving the unmodified KiCad source.
    sn=sn[:cls[0][0]]+sn[cls[-1][1]:]
    net_ranges=[];where=0
    while True:
        try:a,b=scope(sn,"net",where)
        except ValueError:break
        head=sn[a:b]
        m=re.match(r'\(net\s+(?:"([^"]+)"|([^\s()]+))',head)
        if not m:raise RuntimeError("Unknown DSN network entry")
        if (m.group(1) or m.group(2)) not in allowed:net_ranges.append((a,b))
        where=b
    for a,b in reversed(net_ranges):sn=sn[:a]+sn[b:]
    newclasses=[]
    for name,nets,width in CLASSES:
        members=[n for n in nets if n in allowed]
        if members:
            newclasses.append("(class "+name+" "+" ".join(members)+" (circuit (use_via \"Via[0-1]_600:300_um\")) (rule (width "+str(width)+") (clearance 200)))")
    sn=sn[:-1]+"\n    "+"\n    ".join(newclasses)+"\n  )"
    s=s[:x]+sn+s[y:]
    # Physical routing obstacles, not just a scoring penalty after autorouting.
    keepouts=[]
    for fp in board.GetFootprints():
        ref=fp.GetReference()
        if not (ref[:1] in "RCLD" or ref in ("U1","U2") or (ref.startswith("Q") and "SOT-23" in str(fp.GetFPID().GetLibItemName()).upper())):continue
        b=fab_body(fp,p)
        if not b:continue
        x0,y0,x1,y1=b;gap=0.06
        if x1-x0<0.2 or y1-y0<0.2:continue
        keepouts.append('(keepout "V9_'+ref+'" (rect F.Cu '+str(round((x0+gap)*1000))+' '+str(-round((y0+gap)*1000))+' '+str(round((x1-gap)*1000))+' '+str(-round((y1-gap)*1000))+'))')
    a,b=scope(s,"structure")
    sn=s[a:b];sn=sn[:-1]+"\n  "+"\n  ".join(keepouts)+"\n)"
    s=s[:a]+sn+s[b:]
    path.write_text(s)
    return path,len(keepouts)
def stage(board,folder,phase,row):
    dsn,n=make_dsn(board,folder,phase)
    ses=folder/(phase+".ses")
    cfg=["java","-jar",JAR,"-de",dsn,"-do",ses,
         "--router.autorouter.ignore_net_classes=V9_GND","--gui.enabled=false",
         "--router.layers.routable=true,true",
         "--router.fanout.enabled=false",
         "--router.autorouter.priority_net_classes="+("V9_P1" if phase=="P1" else "V9_P1,V9_P2_PWR,V9_P2_LED,V9_P2_GATE"),
         "--router.autorouter.max_passes=25","--router.neck_width_um=200"]
    rc=execute(cfg,folder/(phase+"_router.log"))
    row.setdefault("router",{})[phase]={"exit":rc,"dsn_sha":sha(dsn),"ses_bytes":ses.stat().st_size if ses.exists() else 0,"physical_keepouts":n}
    if rc!=0 or not ses.exists() or ses.stat().st_size<100:
        raise RuntimeError(phase+" router failed, see logfile")
    if not p.ImportSpecctraSES(board,str(ses.resolve())):
        raise RuntimeError(phase+" SES import failed")
    dst=folder/(phase+".kicad_pcb");p.SaveBoard(str(dst),board)
    row["router"][phase]["output_sha"]=sha(dst)
    present={t.GetNetname() for t in board.GetTracks()}
    if phase=="P1" and (present.intersection(P2+P3)):
        raise RuntimeError("P2/P3 copper before P1 checker")
    return dst
def footprint_boxes(board):
    result=[]
    for f in board.GetFootprints():
        rects=[]
        for o in f.GraphicalItems():
            if o.GetLayer()==p.F_CrtYd:
                b=o.GetBoundingBox();rects.append([mm(b.GetX()),mm(b.GetY()),mm(b.GetRight()),mm(b.GetBottom())])
        if rects:result.append([f.GetReference(),[min(v[0] for v in rects),min(v[1] for v in rects),max(v[2] for v in rects),max(v[3] for v in rects)]])
    return result
def placement_errors(board,old):
    errs=[];new=pos(board)
    for ref in ("J1","J2","J3","J4"):
        if new[ref]!=old[ref]:errs.append("MOVED_LOCKED_"+ref)
    rects=footprint_boxes(board)
    for j in range(len(rects)):
        a,box=rects[j]
        if a!="J1" and (box[0]<-0.01 or box[1]<-0.01 or box[2]>30.01 or box[3]>30.01):
            errs.append("COURTYARD_OUTSIDE_"+a)
        for k in range(j+1,len(rects)):
            b,other=rects[k]
            if min(box[2],other[2])-max(box[0],other[0])>0.006 and min(box[3],other[3])-max(box[1],other[1])>0.006:
                errs.append("COURTYARD_COLLISION_"+a+"_"+b)
    return errs
def prepare(folder,adjust,baseline_pose):
    folder.mkdir(parents=True)
    for src in SOURCE.parent.glob("*"):
        if src.is_file() and src.suffix in (".kicad_pcb",".kicad_pro",".kicad_sch",".kicad_sym") or src.name in ("sym-lib-table","fp-lib-table"):
            shutil.copy2(src,folder/src.name)
    # KiCad10.0.8 SWIG may return invalid SwigPyObject after board.Remove.
    # Strip top-level copper S-expressions from a COPY, then load fresh.
    target=folder/SOURCE.name
    raw=target.read_text(encoding="utf-8")
    starts=[x.start()+2 for x in re.finditer(r"\n\t\((?:segment|via)\s",raw)]
    for off in reversed(starts):
        tag=re.match(r"\((segment|via)",raw[off:]).group(1)
        begin,end=scope(raw,tag,off)
        if begin!=off:raise RuntimeError("copper strip parser scope mismatch")
        raw=raw[:begin]+raw[end:]
    target.write_text(raw,encoding="utf-8")
    board=p.LoadBoard(str(target.resolve()))
    # Placement is frozen and its SHA recorded BEFORE ANY routing.
    old=pos(board)
    for fp in board.GetFootprints():
        ref=fp.GetReference();x,y,a=adjust.get(ref,old[ref])
        fp.SetPosition(p.VECTOR2I(p.FromMM(x),p.FromMM(y)))
        fp.SetOrientationDegrees(a)
    errors=placement_errors(board,baseline_pose)
    f=folder/"placement_only.kicad_pcb";p.SaveBoard(str(f),board)
    return board,{"moved":{key:[old[key],val] for key,val in pos(board).items() if old[key]!=val},"errors":errors,"placement_sha":sha(f)}
def metrics(board):
    o={}
    for x in board.GetTracks():
        n=x.GetNetname();d=o.setdefault(n,{"length_mm":0.,"vias":0,"front_mm":0.,"back_mm":0.,"back_segments":[]})
        if isinstance(x,p.PCB_VIA):d["vias"]+=1
        else:
            L=mm(x.GetLength());d["length_mm"]+=L
            if x.GetLayer()==p.F_Cu:d["front_mm"]+=L
            if x.GetLayer()==p.B_Cu:
                d["back_mm"]+=L
                a=x.GetStart();b=x.GetEnd()
                d["back_segments"].append(((a.x,a.y),(b.x,b.y),L))
    for d in o.values():
        segs=d.pop("back_segments");seen=set();hops=[]
        for j in range(len(segs)):
            if j in seen:continue
            visited={j};stack=[j];length=0
            while stack:
                k=stack.pop();a,b,L=segs[k];length+=L
                for l,(aa,bb,LL) in enumerate(segs):
                    if l not in visited and (aa in (a,b) or bb in (a,b)):
                        visited.add(l);stack.append(l)
            seen|=visited;hops.append(round(length,3))
        d["back_hops_mm"]=hops
        for k in ("length_mm","front_mm","back_mm"):d[k]=round(d[k],3)
    return o
def native(pcb,folder):
    result={}
    for typ,cmd in (
       ("drc",["kicad-cli","pcb","drc",pcb,"--format","json","--refill-zones","--schematic-parity","--all-track-errors","--severity-all","-o",folder/"drc.json"]),
       ("erc",["kicad-cli","sch","erc",folder/"stm8_rgb_usb_c_v2.kicad_sch","--format","json","-o",folder/"erc.json"])):
        rc=execute(cmd,folder/(typ+"_cli.log"),180)
        path=folder/(typ+".json");result[typ]={"exit":rc,"file":path.exists()}
        if path.exists():
            try:
                j=json.loads(path.read_text())
                result[typ]["list_counts"]={k:len(v) for k,v in j.items() if isinstance(v,list)}
            except Exception as e:result[typ]["parse_error"]=repr(e)
    return result
def review(r,base,final):
    v6=metrics(p.LoadBoard(str(V6))) if V6.exists() else {}
    out=["# V9 Codex candidate — independent review","",
      "Source main SHA256: "+r["source_sha"],"Rulebook pin: "+r["rulebook"],
      "Status: "+r["status"],"Placement iterations: "+str(len(r["rounds"])),
      "KiCad version: "+r["kicad"],"V8 not used as base; V6 is comparison only.",
      "500 mA total USB limit is NOT actual measured LED channel load. D1 MPN unresolved.",
      "No original PCB was changed.","",
      "## Placement and P1 gating","",
      "| Iteration | Moved footprints | Courtyard errors | P1 body conflicts | State |",
      "|---|---:|---:|---:|---|"]
    for z in r["rounds"]:
        out.append("| "+str(z["round"])+" | "+str(len(z.get("moved",{})))+" | "+str(len(z.get("errors",[])))+" | "+str(z.get("p1_body_count","not run"))+" | "+z.get("status","?")+" |")
    out+=["","## Routed length on all nets (mm): main vs V6 vs V9","",
          "| Net | main | V6 | V9 | V9 B.Cu hops |","|---|---:|---:|---:|---|"]
    for n in sorted(set(base)|set(v6)|set(final)):
        out.append("| "+n+" | "+str(base.get(n,{}).get("length_mm","-"))+" | "+str(v6.get(n,{}).get("length_mm","-"))+" | "+str(final.get(n,{}).get("length_mm","-"))+" | "+str(final.get(n,{}).get("back_hops_mm","-"))+" |")
    out+=["","## Final validation", "","SEE results.json and independent_check.txt.",
          "Unmeasured LED current, D1 MPN, local Windows owner source revision and KiCad 10.0.4 exact version remain unresolved.",
          "No promotion to main or LayoutRule without owner approval."]
    (HERE/"REVIEW.md").write_text("\n".join(out)+"\n",encoding="utf-8")
def main():
    intent=json.loads((HERE/"layout_intent.json").read_text())
    original=sha(SOURCE);baseline=p.LoadBoard(str(SOURCE))
    before=pos(baseline);base_metrics=metrics(baseline)
    r={"source_sha":original,"source_commit":intent["origin"]["source_commit"],
       "rulebook":intent["origin"]["rulebook_pinned_commit"],
       "kicad":str(p.GetBuildVersion()),"status":"RUNNING","rounds":[]}
    work=HERE/"runs"
    if work.exists():shutil.rmtree(work)
    work.mkdir()
    good=None;final={}
    try:
        if not JAR.exists():raise RuntimeError("Pinned Freerouting JAR not found")
        for idx,placement in enumerate(POSES,1):
            folder=work/("round_"+str(idx))
            board,row=prepare(folder,placement,before)
            row["round"]=idx;r["rounds"].append(row)
            if row["errors"]:row["status"]="REJECT_COURTYARD";continue
            try:intermediate=stage(board,folder,"P1",row)
            except Exception as e:row["status"]="BLOCKED_P1_ROUTE";row["message"]=str(e);continue
            gate=check_body(intermediate,{("J1","/USB_DM")})
            (folder/"P1_body.json").write_text(json.dumps(gate,indent=2),encoding="utf-8")
            row["p1_body_count"]=gate["violations_count"]
            if gate["violations_count"]:
                row["status"]="REJECT_P1_BODY";continue
            row["status"]="P1_PASS";good=(folder,board,row);break
        if not good:
            r["status"]="BLOCKED_P1_BODY"
            raise RuntimeError("3 placement trials, none passed P1 body keepout")
        folder,board,row=good
        b2=stage(board,folder,"P2",row)
        board=p.LoadBoard(str(b2.resolve()))
        b3=stage(board,folder,"P3",row)
        # Keep matching project/schematic/lib alongside the final board.
        for extra in ("stm8_rgb_usb_c_v2.kicad_pro","stm8_rgb_usb_c_v2.kicad_sch",
                      "sym-lib-table","stm8_local.kicad_sym","fp-lib-table"):
            src=SOURCE.parent/extra
            if src.is_file():shutil.copy2(src,HERE/extra)
        dst=HERE/"stm8_rgb_usb_c_v2.kicad_pcb"
        shutil.copy2(b3,dst)
        r["candidate_sha"]=sha(dst)
        finalboard=p.LoadBoard(str(dst))
        check=check_body(dst,{("J1","/USB_DM")})
        (HERE/"body_final.json").write_text(json.dumps(check,indent=2),encoding="utf-8")
        final=metrics(finalboard)
        hopfail={n:final.get(n,{}).get("back_hops_mm",[]) for n in P3 if len(final.get(n,{}).get("back_hops_mm",[]))>1 or any(x>5 for x in final.get(n,{}).get("back_hops_mm",[]))}
        r["final_check"]={"body_count":check["violations_count"],"P3_back_hop_fail":hopfail,
                          "native":native(dst,HERE),"routed_nets":sorted(final),
                          "net_count":len(final)}
        r["status"]="CANDIDATE_REVIEW_REQUIRED"
        if check["violations_count"] or hopfail or len(final)<21:
            r["status"]="REJECT_FINAL_GEOMETRY"
        else:
            # Native KiCad JSON must be inspected before any DRC PASS claim.
            r["status"]="NATIVE_DRC_REVIEW_REQUIRED"
    except Exception as e:
        r.setdefault("errors",[]).append(str(e))
        r["traceback"]=traceback.format_exc()
        if r["status"]=="RUNNING":r["status"]="BLOCKED"
    finally:
        r["source_unchanged"]=sha(SOURCE)==original
        (HERE/"results.json").write_text(json.dumps(r,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
        (HERE/"independent_check.txt").write_text(
            "V9 CODEX INDEPENDENT CHECK\n"+
            "SOURCE SHA256: "+original+"\n"+
            "SOURCE UNCHANGED: "+str(r["source_unchanged"])+"\n"+
            "FINAL STATUS: "+r["status"]+"\n"+
            "P1 iteration status: "+json.dumps([{"round":x["round"],"status":x.get("status"),"body_count":x.get("p1_body_count")} for x in r["rounds"]])+"\n"+
            "FINAL: "+json.dumps(r.get("final_check",{}))+"\n",
            encoding="utf-8")
        review(r,base_metrics,final)
        print(json.dumps({"status":r["status"],"sha":r.get("candidate_sha"),"rounds":len(r["rounds"])},indent=2))
    return 0 if r["status"]=="NATIVE_DRC_REVIEW_REQUIRED" else 2
if __name__=="__main__":sys.exit(main())
