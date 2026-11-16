#!/usr/bin/env python3
"""Ten independent placement/routing experiments; source preserved, no release."""
import argparse, hashlib, json, shutil, subprocess, sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"routing"))
from audit_pcb import analyze
from evaluate_candidate import evaluate

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def command(a,log,timeout=180):
    log.parent.mkdir(parents=True,exist_ok=True)
    try:
        p=subprocess.run(list(map(str,a)),cwd=ROOT,capture_output=True,text=True,
                         errors="replace",timeout=timeout)
        log.write_text(" ".join(map(str,a))+"\nEXIT "+str(p.returncode)+
                       "\n"+p.stdout+"\n"+p.stderr,encoding="utf8")
        return p.returncode
    except Exception as e:
        log.write_text(str(e),encoding="utf8")
        return 124

def drc(cli,board,out,log):
    rc=command([cli,"pcb","drc",board,"--format","json","--refill-zones",
               "--schematic-parity","--severity-all","--all-track-errors",
               "--output",out],log,80)
    if not out.is_file():return {"status":"NOT_RUN","exit":rc}
    try:
        o=json.loads(out.read_text(encoding="utf8"))
        errors=[v for v in o.get("violations",[]) if v.get("severity")=="error"]
        counts={}
        for x in errors:
            k=x.get("type","OTHER")
            counts[k]=counts.get(k,0)+1
        return {"status":"RECORDED","exit":rc,"errors":len(errors),
                "error_types":counts,
                "unconnected":len(o.get("unconnected_items",[])),
                "schematic_parity":len(o.get("schematic_parity",[]))}
    except Exception as e:return {"status":"INVALID_JSON","error":str(e)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--owner",type=Path,required=True)
    ap.add_argument("--jar",type=Path,required=True)
    ap.add_argument("--outdir",type=Path,default=Path("experiments/ten_candidates/results"))
    ap.add_argument("--passes",type=int,default=4)
    ap.add_argument("--python",default="/usr/bin/python3")
    ap.add_argument("--cli",default="kicad-cli")
    args=ap.parse_args()
    import pcbnew
    specs=json.loads((HERE/"variants.json").read_text(encoding="utf8"))
    owner=args.owner.resolve()
    owner_sha=sha(owner)
    if owner_sha!=specs["owner_sha256"]:
        raise SystemExit("SOURCE_SHA_MISMATCH "+owner_sha)
    out=args.outdir.resolve()
    out.mkdir(parents=True,exist_ok=True)
    base=analyze(owner)
    base_drc=out/"baseline_drc.json"
    base_check=drc(args.cli,owner,base_drc,out/"baseline_drc.log")
    results=[]
    for v in specs["candidates"]:
        name=v["id"]
        d=out/name
        d.mkdir(exist_ok=False)
        src=d/"source"
        src.mkdir()
        result={"id":name,"name":v["name"],"hypothesis":v["hypothesis"],
                "moves":v["move"],"nets":v["nets"],"groups":v["groups"],
                "status":"NOT_RUN"}
        try:
            for item in (owner.name,owner.with_suffix(".kicad_pro").name,
                         owner.with_suffix(".kicad_sch").name,
                         "sym-lib-table","stm8_local.kicad_sym","fp-lib-table"):
                f=owner.parent/item
                if f.is_file():shutil.copy2(f,src/item)
            boardfile=src/owner.name
            board=pcbnew.LoadBoard(str(boardfile))
            refs={fp.GetReference():fp for fp in board.GetFootprints()}
            placements={}
            for ref,loc in v["move"].items():
                if ref not in refs:raise RuntimeError("Footprint missing: "+ref)
                fp=refs[ref];p=fp.GetPosition()
                placements[ref]={"before":[pcbnew.ToMM(p.x),pcbnew.ToMM(p.y)],
                                 "after":loc}
                fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(loc[0]),
                                               pcbnew.FromMM(loc[1])))
            pcbnew.SaveBoard(str(boardfile),board)
            del board,refs
            result["placements"]=placements
            result["placement_drc"]=drc(args.cli,boardfile,d/"placement_drc.json",
                                        d/"placement_drc.log")
            cmd=[args.python,ROOT/"routing"/"route_controller.py","--board",boardfile,
                 "--outdir",d/"route_runs","--execute","--pcb-python",args.python,
                 "--jar",args.jar,"--kicad-cli",args.cli,"--passes",args.passes]
            for net in v["nets"]:cmd.extend(["--net",net])
            result["router_exit"]=command(cmd,d/"router.log",180)
            runs=list((d/"route_runs").glob("*/run.json"))
            if len(runs)!=1:raise RuntimeError("router run missing")
            runfile=runs[0]
            manifest=json.loads(runfile.read_text(encoding="utf8"))
            result["router_status"]=manifest.get("status")
            result["router_error"]=manifest.get("error")
            result["source_copy_unchanged"]=manifest.get("source_unchanged")
            cand=runfile.parent/"candidate"/owner.name
            if not cand.is_file():raise RuntimeError("no routed candidate")
            result["candidate_path"]=str(cand)
            result["candidate_sha256"]=sha(cand)
            after=analyze(cand)
            delta={}
            for net in sorted(set(base["nets"])|set(after["nets"])):
                b,a=base["nets"].get(net),after["nets"].get(net)
                delta[net]={"length_before_mm":b["length_mm"],
                            "length_after_mm":a["length_mm"],
                            "delta_mm":round(a["length_mm"]-b["length_mm"],3),
                            "vias_before":b["vias"],"vias_after":a["vias"],
                            "min_width_after_mm":a["min_width_mm"]} if a and b else {"missing":True}
            result["net_delta"]=delta
            native=d/"candidate_native_drc.json"
            result["candidate_drc"]=drc(args.cli,cand,native,d/"candidate_drc.log")
            if native.exists() and base_drc.exists():
                score=evaluate(owner,cand,ROOT/"routing"/"net_priority_policy.json",
                               base_drc,native)
                result["policy"]=score["evaluation"]
                result["release_status"]=score["release_status"]
                result["P1_regression_groups"]=score["tier_P1_regression_groups"]
                result["hard_regressions"]=score["hard_regressions"]
                result["other_regression_groups"]=score["other_regression_groups"]
                (d/"all_net_score.json").write_text(json.dumps(score,indent=2),encoding="utf8")
            valid=(result.get("policy")=="PROVISIONAL_REVIEW_REQUIRED" and
                   result["candidate_drc"].get("errors",1)==0 and
                   result["candidate_drc"].get("unconnected",1)==0 and
                   result["candidate_drc"].get("schematic_parity",1)==0 and
                   result["router_exit"]==0)
            result["status"]="PROVISIONAL_UNCERTIFIED" if valid else "REJECTED_OR_NEEDS_REPAIR"
        except Exception as e:
            result["status"]="FAILED_WITH_EVIDENCE"
            result["error"]=str(e)
        result["input_sha256_unchanged"]=sha(owner)==owner_sha
        (d/"summary.json").write_text(json.dumps(result,indent=2),encoding="utf8")
        results.append(result)
        print("CANDIDATE_RESULT "+json.dumps({"id":name,"status":result["status"],
                "drc":result.get("candidate_drc",{}).get("errors"),
                "router":result.get("router_status"),
                "P1":result.get("P1_regression_groups",[]),
                "error":result.get("error")},ensure_ascii=False),flush=True)
    data={"kind":"10_KICAD_PLACEMENT_ROUTING_TRIALS","owner_sha256":owner_sha,
          "source_unchanged":sha(owner)==owner_sha,"baseline_drc":base_check,
          "count":len(results),"results":results,
          "note":"This is an engineering trial with 10 variants, not 10 approved boards."}
    (out/"TEN_VARIANTS_RESULTS.json").write_text(json.dumps(data,indent=2),encoding="utf8")
    lines=["# Training 10-candidate engineering demo","Source owner SHA256: "+owner_sha,
           "All boards are experimental and MUST NOT be manufactured without review.","",
           "| ID | Design variant | KiCad DRC errors | P1 regressions | Status |",
           "|---|---|---:|---|---|"]
    for e in results:
        lines.append("| "+e["id"]+" | "+e["name"]+" | "+
            str(e.get("candidate_drc",{}).get("errors","NOT_RUN"))+" | "+
            ",".join(e.get("P1_regression_groups",[]))+" | "+e["status"]+" |")
    (out/"TEN_VARIANTS_REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    print("RUN_COMPLETE "+json.dumps({"count":len(results),
           "source_unchanged":data["source_unchanged"]}),flush=True)
    return 0 if len(results)==10 and data["source_unchanged"] else 2

if __name__=="__main__":raise SystemExit(main())
