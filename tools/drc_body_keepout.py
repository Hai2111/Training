#!/usr/bin/env python3
"""Hard same-layer body/pad-corridor audit for V9 KiCad 10 candidates.

Returns 0 only when no violations are detected. Unlike KiCad DRC, this
rejects under-body routing that can be copper-clearance legal. Conservative
axis-aligned F.Fab body bounding boxes minus lawful own-pad entry;
a connector shell requiring real 3D geometry remains NOT VERIFIED.
"""
import argparse
import json
import math
from pathlib import Path
import sys

def as_mm(v,p):
    return p.ToMM(v)

def box_mm(b,p):
    return [as_mm(b.GetX(),p),as_mm(b.GetY(),p),
            as_mm(b.GetRight(),p),as_mm(b.GetBottom(),p)]

def fab_body(fp,p):
    boxes=[]
    for item in fp.GraphicalItems():
        if item.GetLayer() == p.F_Fab and not isinstance(item,p.PCB_TEXT):
            boxes.append(box_mm(item.GetBoundingBox(),p))
    if not boxes:
        return None
    # KiCad F.Fab geometry represents an approximate device envelope,
    # rather than pad/clearance boundaries.
    return [min(b[0] for b in boxes),min(b[1] for b in boxes),
            max(b[2] for b in boxes),max(b[3] for b in boxes)]

def contains_line_rect(a,b,rect,shrink=0.025):
    # Liang-Barsky line-vs-box; handles diagonal segments and corner touch.
    x0,y0,x1,y1 = rect
    x0+=shrink; y0+=shrink; x1-=shrink; y1-=shrink
    if x0>=x1 or y0>=y1:
        return False
    dx=b[0]-a[0]; dy=b[1]-a[1]
    t0,t1=0.,1.
    for P,Q in ((-dx,a[0]-x0),(dx,x1-a[0]),(-dy,a[1]-y0),(dy,y1-a[1])):
        if abs(P)<1e-12:
            if Q<0:return False
        else:
            r=Q/P
            if P<0:t0=max(t0,r)
            else:t1=min(t1,r)
            if t0>t1:return False
    return t1-t0>1e-6

def line_rect_interval(a,b,rect,shrink=0):
    """Normalized interval of line segment overlapping rectangle or None."""
    x0,y0,x1,y1=rect
    x0+=shrink;y0+=shrink;x1-=shrink;y1-=shrink
    if x0>=x1 or y0>=y1:return None
    dx=b[0]-a[0];dy=b[1]-a[1]
    t0,t1=0.,1.
    for P,Q in ((-dx,a[0]-x0),(dx,x1-a[0]),(-dy,a[1]-y0),(dy,y1-a[1])):
        if abs(P)<1e-12:
            if Q<0:return None
        else:
            z=Q/P
            if P<0:t0=max(t0,z)
            else:t1=min(t1,z)
            if t0>t1:return None
    return (t0,t1) if t1-t0>1e-8 else None

def foreign_body_run_mm(seg,body,pads,ref):
    """Track copper inside F.Fab NOT covered by its own pad copper.

    The F.Fab rectangle overlaps SMT pad metal. A track legally reaching its
    own pad is not 'passing under component body'. Pad overlap is permitted,
    but using the remaining interior as a through-corridor is forbidden.
    """
    a,b=seg["a"],seg["b"]
    interval=line_rect_interval(a,b,body,0.018)
    if interval is None:return 0.
    remaining=[interval]
    for pad in pads:
        if pad["ref"]!=ref or pad["net"]!=seg["net"]:continue
        overlap=line_rect_interval(a,b,pad["box"],-.018)
        if not overlap:continue
        new=[]
        for lo,hi in remaining:
            x,y=overlap
            if x>=hi or y<=lo:new.append((lo,hi));continue
            if x>lo:new.append((lo,min(x,hi)))
            if y<hi:new.append((max(y,lo),hi))
        remaining=new
    return sum(hi-lo for lo,hi in remaining)*math.dist(a,b)

def dist2(x,y):
    return (x[0]-y[0])**2+(x[1]-y[1])**2

def line_intersects_midpoint_corridor(a,b,p1,p2):
    # A trace of a foreign net must not pass through a two-pad component's
    # solder body gap; the corridor is strictly between the pad copper boxes.
    x1,y1,x2,y2=p1;u1,v1,u2,v2=p2
    cx=(x1+x2+u1+u2)/4
    cy=(y1+y2+v1+v2)/4
    dx=b[0]-a[0];dy=b[1]-a[1]
    if dx*dx+dy*dy<1e-10:return False
    t=max(0,min(1,((cx-a[0])*dx+(cy-a[1])*dy)/(dx*dx+dy*dy)))
    nearest=(a[0]+dx*t,a[1]+dy*t)
    d=math.hypot(nearest[0]-cx,nearest[1]-cy)
    # midpoint-in-gap ONLY; pad-center distance is too permissive.
    return d < 0.105 and 0.01<t<0.99

def inspect(board_path, exempt=None):
    try:import pcbnew as p
    except ImportError as e:raise RuntimeError("Matching KiCad pcbnew required") from e
    board=p.LoadBoard(str(Path(board_path).resolve()))
    if board is None:raise RuntimeError("KiCad refused board")
    exempt=exempt or set()
    regions=[]
    pads=[]
    for fp in board.GetFootprints():
        ref=fp.GetReference()
        name=str(fp.GetFPID().GetLibItemName())
        body=fab_body(fp,p)
        typ = ("PASSIVE" if ref[:1] in "RCLD" else
               "SOT23" if ref.startswith("Q") and "SOT-23" in name.upper() else
               "USB_SHELL" if ref=="J1" else None)
        if typ and body:
            regions.append(dict(ref=ref,typ=typ,bbox=body,side=p.F_Cu))
        for pad in fp.Pads():
            pads.append(dict(ref=ref,num=str(pad.GetNumber()),net=pad.GetNetname(),
                             layer=p.F_Cu if pad.IsOnLayer(p.F_Cu) else p.B_Cu,
                             box=box_mm(pad.GetBoundingBox(),p)))
    segments=[]
    for item in board.GetTracks():
        if isinstance(item,p.PCB_VIA):
            continue
        s=item.GetStart();e=item.GetEnd()
        segments.append(dict(a=(as_mm(s.x,p),as_mm(s.y,p)),
                             b=(as_mm(e.x,p),as_mm(e.y,p)),layer=item.GetLayer(),
                             net=item.GetNetname(),w=as_mm(item.GetWidth(),p)))
    violations=[]
    unique=set()
    def record(category,fp,seg,why):
        key=(category,fp,seg["net"],tuple(round(v,3) for v in (*seg["a"],*seg["b"])))
        if key not in unique:
            unique.add(key)
            violations.append(dict(rule=category,ref=fp,net=seg["net"],
                 layer=board.GetLayerName(seg["layer"]),from_mm=seg["a"],to_mm=seg["b"],
                 width_mm=seg["w"],reason=why))
    for region in regions:
        ref,typ,b=region["ref"],region["typ"],region["bbox"]
        for seg in segments:
            if seg["layer"]!=p.F_Cu:continue
            if (ref,seg["net"]) in exempt:continue
            if typ=="USB_SHELL":
                # A bounding rectangle over the full connector would forbid
                # legitimate breakouts. Use a narrow perimeter metal-shell
                # outline, NOT the entire J1 plastic and pad field.
                # This is an intentionally limited shell check.
                x0,y0,x1,y1=b
                w=0.12
                edges=[[x0,y0,x0+w,y1],[x1-w,y0,x1,y1],
                       [x0,y0,x1,y0+w],[x0,y1-w,x1,y1]]
                collide=any(contains_line_rect(seg["a"],seg["b"],edge,0.025) for edge in edges)
                # Pin-to-rear breakout next to this connector pad is not a
                # foreign-net run across the shell. The box perimeter is a
                # conservative F.Fab proxy, not actual sheet-metal polygons.
                if collide:
                    for pin in pads:
                        if pin["ref"]!="J1" or pin["net"]!=seg["net"]:continue
                        bb=pin["box"];center=((bb[0]+bb[2])/2,(bb[1]+bb[3])/2)
                        if min(dist2(center,seg["a"]),dist2(center,seg["b"]))<1.8**2:
                            collide=False;break
            else:
                uncovered_mm=foreign_body_run_mm(seg,b,pads,ref)
                collide=uncovered_mm>0.12
            if collide:record("BODY_"+typ,ref,seg,"track travels through component body beyond allowable copper-to-own-pad entry")
    for fp in board.GetFootprints():
        ref=fp.GetReference()
        ps=[x for x in pads if x["ref"]==ref and x["layer"]==p.F_Cu]
        for j in range(len(ps)):
            for k in range(j+1,len(ps)):
                x,y=ps[j],ps[k]
                ca=((x["box"][0]+x["box"][2])/2,(x["box"][1]+x["box"][3])/2)
                cb=((y["box"][0]+y["box"][2])/2,(y["box"][1]+y["box"][3])/2)
                if dist2(ca,cb)>1.8**2:continue
                for seg in segments:
                    if seg["layer"]!=p.F_Cu or seg["net"] in (x["net"],y["net"]) or (ref,seg["net"]) in exempt:continue
                    if line_intersects_midpoint_corridor(seg["a"],seg["b"],x["box"],y["box"]):
                        record("BETWEEN_ADJACENT_PADS",ref,seg,
                               "foreign net crosses midpoint of adjacent pads "+x["num"]+"/"+y["num"])
    return {
        "board":str(board_path),"violations_count":len(violations),
        "violations":violations,"footprint_region_count":len(regions),
        "tracks_inspected":len(segments),
        "exemptions":[list(x) for x in sorted(exempt)],
        "scope":"Same-layer copper tracks intersecting F.Fab body boxes, J1 shell perimeter, and foreign traces through 2-pad midpoint; NOT a full 3D/manufacturing proof",
        "pass":not violations
    }

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("board")
    ap.add_argument("--exempt",action="append",default=[],help="e.g. J1,/USB_DM")
    ap.add_argument("--json-out",type=Path)
    a=ap.parse_args()
    exemptions=set()
    for e in a.exempt:
        if "," not in e:ap.error("--exempt expects REF,NET")
        ref,net=e.split(",",1);exemptions.add((ref,net))
    result=inspect(a.board,exemptions)
    txt=json.dumps(result,indent=2,ensure_ascii=False)
    if a.json_out:
        a.json_out.parent.mkdir(parents=True,exist_ok=True)
        a.json_out.write_text(txt+"\n",encoding="utf-8")
    print(txt)
    sys.exit(0 if result["pass"] else 1)

if __name__=="__main__":
    main()
