#!/usr/bin/env python3
"""V9R: repair four bad nets on copied, fully connected V6; never touch main/V8.
A native KiCad DRC and body checker must approve the result.
This is an independent alternative trial, NOT the prior V9 fresh autoroute.
"""
import hashlib,json,os,re,shutil,subprocess,sys,traceback
from pathlib import Path
import pcbnew as pcbnew
from collections import defaultdict
P=pcbnew
ROOT=Path(__file__).resolve().parents[3]
V6=ROOT/"reviews/candidates/v6_500mA"
OUT=ROOT/"reviews/candidates/v9_codex/v9r_repair"
JAR=Path(os.getenv("FREEROUTING_JAR","/tmp/freerouting-2.5.0.jar"))
sys.path.insert(0,str(ROOT/"tools"))
from drc_body_keepout import inspect as body_check, fab_body
REROUTE={"/+5V","/UART_TX","/UART_RX","/PWM_G","/USB_DP","/CC2","/GATE_B"}
HARD=["/USB_DP","/USB_DM","/CC1","/CC2","/V3","/VCAP"]
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def call(cmd,log,timeout=480):
    with open(log,"w") as f:
        f.write("$ "+" ".join(map(str,cmd))+"\n");f.flush()
        try:return subprocess.run(list(map(str,cmd)),stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
        except Exception as e:f.write("RUNTIME_EXCEPTION "+repr(e));return -1
def blocks(t,tag):
    pat=re.compile(r'\('+tag+r'(?=\s|\))');off=0
    while m:=pat.search(t,off):
        i=m.start();d=0;q=False;e=False
        for j in range(i,len(t)):
            c=t[j]
            if q:
                if e:e=False
                elif c=="\\":e=True
                elif c=='"':q=False
            elif c=='"':q=True
            elif c=='(':d+=1
            elif c==')':
                d-=1
                if d==0:yield i,j+1,t[i:j+1];off=j+1;break
        else:raise ValueError(tag+" unbalanced")
def strip_four_net_copper(source):
    t=Path(source).read_text()
    selected=[]
    for tag in ("segment","via"):
        for a,b,blk in blocks(t,tag):
            nm=re.search(r'\(net "([^"]+)"\)',blk)
            if nm and nm[1] in REROUTE:selected.append((a,b))
    for a,b in sorted(selected,reverse=True):t=t[:a]+t[b:]
    return t,len(selected)
def keepouts(board,dsn):
    s=dsn.read_text()
    raw=[];counts=defaultdict(int)
    for fp in board.GetFootprints():
        ref=fp.GetReference()
        if not (ref.startswith(("R","C","L","D")) or ref in ("U1","U2") or ref.startswith("Q")):continue
        body=fab_body(fp,P)
        if not body:continue
        x0,y0,x1,y1=body
        dx,dy=x1-x0,y1-y0
        if ref.startswith(("R","C","L","D")):
            # 0603 F.Fab overlaps its OWN solder pads. Block the interior
            # passage rather than legal pad copper/escape.
            tx,ty=(0.44,0.025) if dx>=dy else (0.025,0.44)
        elif ref.startswith("Q"):
            tx,ty=0.34,0.34
        else:
            tx,ty=0.25,0.25
        if dx<=2*tx+0.1 or dy<=2*ty+0.1:continue
        for ly in ("F.Cu","B.Cu"):
            if ref.startswith("U") and ly=="B.Cu":continue
            # Both-layer keepout core, with native checker still enforcing
            # entire F.Fab physical body outside lawful own-pad entry.
            raw.append('(keepout "V9R_BODY_'+ref+'_'+ly.replace(".","_")+
               '" (rect '+ly+' '+str(int((x0+tx)*1000))+' '+str(-int((y0+ty)*1000))+
               ' '+str(int((x1-tx)*1000))+' '+str(-int((y1-ty)*1000))+'))')
            counts[ly]+=1
    # The root (structure ...) block closes just before (placement ...).
    st=next((q for q in blocks(s,"structure")),None)
    if st is None:raise RuntimeError("DSN missing structure")
    a,b,blk=st
    ss=blk[:-1]+"\n  "+"\n  ".join(raw)+"\n)"
    dsn.write_text(s[:a]+ss+s[b:])
    return dict(counts)
def stats(board):
    res=defaultdict(lambda:{"front_mm":0,"back_mm":0,"via_count":0,"min_width_mm":99})
    for tr in board.GetTracks():
        n=tr.GetNetname()
        if isinstance(tr,P.PCB_VIA):res[n]["via_count"]+=1
        else:
            ly="front_mm" if tr.GetLayer()==P.F_Cu else "back_mm"
            res[n][ly]+=P.ToMM(tr.GetLength())
            res[n]["min_width_mm"]=min(res[n]["min_width_mm"],P.ToMM(tr.GetWidth()))
    return {k:{w:(round(v,3) if isinstance(v,float) else v) for w,v in d.items()} for k,d in res.items()}
def cli_status(name,board):
    drc=OUT/(name+"_drc.json")
    cmd=["kicad-cli","pcb","drc",str(board),"--format","json","--refill-zones",
         "--schematic-parity","--all-track-errors","--severity-all","-o",str(drc)]
    exitcode=call(cmd,OUT/(name+"_drc_exec.log"),180)
    result={"exitcode":exitcode,"file_exists":drc.exists()}
    if drc.exists():
        j=json.loads(drc.read_text())
        for k in ("violations","unconnected_items","schematic_parity"):
            result[k]=len(j.get(k,[]))
        result["errors_by_type"]={}
        for v in j.get("violations",[]):
            t=v.get("type","unknown")
            result["errors_by_type"][t]=result["errors_by_type"].get(t,0)+1
    return result
def one(name,source):
    target=OUT/name;target.mkdir(parents=True,exist_ok=True)
    boardfile=target/"stm8_rgb_usb_c_v2.kicad_pcb"
    code,n=strip_four_net_copper(source)
    boardfile.write_text(code)
    for src in V6.glob("*"):
        if src.is_file() and src.suffix in (".kicad_pro",".kicad_sch",".kicad_sym") or src.name in ("sym-lib-table","fp-lib-table"):
            shutil.copy2(src,target/src.name)
    report={"source_v6_sha":sha(source),"source_pcb_unchanged":True,
            "nets_behind_repair":sorted(REROUTE), "experimental_stage":"DIAGNOSTIC_SEVEN_NET_REPAIR_NOT_STRICT_PHASE_RELEASE","removed_copper_blocks":n,
            "actual_kicad_version":P.GetBuildVersion(),
            "input_sha":sha(boardfile),"status":"ROUTER_NOT_STARTED"}
    before=P.LoadBoard(str(Path(source).resolve()))
    board=P.LoadBoard(str(boardfile.resolve()))
    report["baseline_stats"]=stats(before)
    pre=body_check(boardfile,{("J1","/USB_DM")})
    report["pre_p1_body"]=pre["violations_count"]
    report["pre_p1_body_violations"]=pre.get("violations",[])
    (target/"pre_P1_body_details.json").write_text(json.dumps(pre,indent=2))
    if report["pre_p1_body"]!=0:
        report["status"]="PREVIOUS_P1_AND_PROTECTED_NETS_FAILED"
        return report
    # USB_DM, CC1, V3, VCAP remain preserved as initial P1; USB_DP/CC2 are explicitly rerouted because their connector-shell escapes were unsafe.
    for net in ("/USB_DM","/CC1","/V3","/VCAP"):
        if net not in stats(board):
            report["status"]="MISSING_P1_NET_"+net;return report
    dsn=target/"repair.dsn"
    if not P.ExportSpecctraDSN(board,str(dsn.resolve())):
        raise RuntimeError("DSN export failed")
    report["keepouts"]=keepouts(board,dsn)
    ses=target/"repair.ses"
    rc=call(["java","-jar",str(JAR),"-de",str(dsn),"-do",str(ses),
              "--gui.enabled=false",
              "--router.fanout.enabled=false",
              "--router.autorouter.max_passes=45",
              "--router.neck_width_um=200",
              "--router.optimizer.improvement_threshold=0.7"],
            target/"freerouting.log",750)
    report["router_exit"]=rc
    report["ses_bytes"]=ses.stat().st_size if ses.exists() else 0
    if rc!=0 or report["ses_bytes"]<100:
        report["status"]="NO_ROUTER_OUTPUT";return report
    if not P.ImportSpecctraSES(board,str(ses.resolve())):
        report["status"]="SES_IMPORT_FAILED";return report
    # Explicitly reject undersized copper: KiCad board minimum is 0.20 mm.
    # Do not silently change the DRC minimum or disable width violations.
    widened=[]
    for track in board.GetTracks():
        if isinstance(track,P.PCB_VIA):continue
        if P.ToMM(track.GetWidth())<0.1999:
            widened.append({"net":track.GetNetname(),"old_mm":round(P.ToMM(track.GetWidth()),4)})
            track.SetWidth(P.FromMM(0.2))
    report["widened_tracks"]=widened
    final=target/"stm8_rgb_usb_c_v2.kicad_pcb"
    P.SaveBoard(str(final.resolve()),board)
    # Reload saved board for independent pcbnew read.
    board=P.LoadBoard(str(final.resolve()))
    report["output_sha256"]=sha(final)
    report["net_metrics"]=stats(board)
    report["native_drc"]=cli_status("routed",final)
    report["body_check"]=body_check(final,{("J1","/USB_DM")})["violations_count"]
    # Both conditions are hard; compare length only after passing them.
    drc=report["native_drc"]
    report["status"]="CANDIDATE_REVIEW" if (drc.get("violations",1)==0 and
          drc.get("unconnected_items",1)==0 and
          drc.get("schematic_parity",1)==0 and report["body_check"]==0) else "REJECT_DRC_OR_BODY"
    return report
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    source=V6/"stm8_rgb_usb_c_v2.kicad_pcb"
    src_sha=sha(source)
    master={"status":"BLOCKED","variants":{},"original_main_mutated":False,"v8_used":False}
    try:
        for name in ("R01_full_2layer_keepout",):
            report=one(name,source)
            master["variants"][name]=report
            print(name,report["status"],report.get("native_drc"),flush=True)
        master["status"]="CANDIDATE_REVIEW" if any(x["status"]=="CANDIDATE_REVIEW" for x in master["variants"].values()) else "REJECT_ALL_VARIANTS"
    except Exception as e:
        master["error"]=repr(e);master["traceback"]=traceback.format_exc()
        print(master["traceback"],flush=True)
    finally:
        master["V6_source_unchanged"]=sha(source)==src_sha
        (OUT/"results.json").write_text(json.dumps(master,indent=2,ensure_ascii=False))
        (OUT/"independent_check.txt").write_text(
            "V9R ANCHORED REPAIR EVIDENCE\n"+
            "SOURCE V6 SHA256: "+src_sha+"\n"+
            "SOURCE UNCHANGED: "+str(master["V6_source_unchanged"])+"\n"+
            "RESULT: "+master["status"]+"\n"+
            "V8 comparison-only, not used as base.\n"+
            "NOTE: This repair trial is not the fresh-placement V9 workflow.\n")
    return 0 if master["status"]=="CANDIDATE_REVIEW" else 2
if __name__=="__main__":sys.exit(main())
