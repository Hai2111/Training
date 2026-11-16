#!/usr/bin/env python3
"""Whole-board placement/routing regression evaluator for STM8 Training.

Rejects one-net improvements that damage higher-criticality paired USB/power
nets. Scoring is project-specific experimental evidence, not SI/EMC
certification or a substitute for native KiCad DRC/ERC. Never edits a board.
"""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path

from audit_pcb import SEG, analyze


def copper_segments(board):
    groups = defaultdict(list)
    text = Path(board).read_text(encoding="utf-8-sig")
    for m in SEG.finditer(text):
        x, y, xx, yy, width, layer, net = m.groups()
        x, y, xx, yy = map(float, (x, y, xx, yy))
        length = math.hypot(xx - x, yy - y)
        if length > 1e-9:
            groups[net].append((x, y, xx, yy, layer, length))
    return groups


def point_segment_distance(x, y, seg):
    a, b, c, d = seg[:4]
    v = (c-a, d-b)
    den = v[0]**2 + v[1]**2
    if den == 0:
        return math.hypot(x-a, y-b)
    t = max(0, min(1, ((x-a)*v[0]+(y-b)*v[1])/den))
    return math.hypot(x-a-t*v[0], y-b-t*v[1])


def parallel_fraction(primary, secondary, near_mm=1.5, cosine_min=0.9, sample_mm=0.5):
    """Fraction of primary trace-length with a close, approximately parallel,
    same-layer segment on secondary net. Includes fanout in denominator;
    heuristic only, compare to same-board baseline rather than absolute pass.
    """
    total = matched = 0
    for s in primary:
        x, y, xx, yy, layer, length = s
        count = max(1, math.ceil(length / sample_mm))
        ux, uy = (xx-x)/length, (yy-y)/length
        for k in range(count):
            t = (k+0.5)/count
            px, py = x + t*(xx-x), y + t*(yy-y)
            weight = length/count
            total += weight
            for other in secondary:
                if other[4] != layer:
                    continue
                ax, ay, bx, by, _, olen = other
                cos = abs(ux*(bx-ax)/olen + uy*(by-ay)/olen)
                if cos >= cosine_min and point_segment_distance(px,py,other) <= near_mm:
                    matched += weight
                    break
    return round(matched/total, 4) if total else None


def pairing_metrics(board, names, near, cosine):
    segments = copper_segments(board)
    p, m = names
    a = parallel_fraction(segments[p], segments[m], near, cosine)
    b = parallel_fraction(segments[m], segments[p], near, cosine)
    return {"plus_parallel_fraction": a, "minus_parallel_fraction": b,
            "mutual_parallel_fraction": round(min(a,b),4) if a is not None and b is not None else None,
            "probe_near_mm": near, "note": "Geometric proximity heuristic; NOT USB specification"}


def errors_by_type(report):
    data = json.loads(Path(report).read_text(encoding="utf-8"))
    if not isinstance(data.get("violations"), list):
        raise ValueError("Native DRC JSON must have a violations list")
    errs = Counter(x.get("type","UNKNOWN") for x in data["violations"]
                   if x.get("severity") == "error")
    return {"types": dict(errs), "total_errors": sum(errs.values()),
            "total_findings": len(data["violations"]),
            "unconnected": len(data.get("unconnected_items", [])),
            "schematic_parity": len(data.get("schematic_parity", []))}


def evaluate(baseline, candidate, policy_path, drc_before, drc_after):
    policy = json.loads(Path(policy_path).read_text(encoding="utf-8"))
    if policy.get("status") != "TRIAL_ACCEPTANCE_POLICY_NOT_PRODUCT_CERTIFICATION":
        raise ValueError("Not an approved, appropriately scoped experimental policy")
    bb, cc = analyze(Path(baseline)), analyze(Path(candidate))
    db, dc = errors_by_type(drc_before), errors_by_type(drc_after)
    warnings = []
    hard_regressions = []
    for typ in set(db["types"]) | set(dc["types"]):
        if dc["types"].get(typ, 0) > db["types"].get(typ, 0):
            hard_regressions.append({"kind":"new_native_drc_errors", "type":typ,
                "before":db["types"].get(typ,0), "after":dc["types"].get(typ,0)})
    if dc["unconnected"] > db["unconnected"]:
        hard_regressions.append({"kind":"new_unconnected_items",
            "before":db["unconnected"],"after":dc["unconnected"]})
    if dc["schematic_parity"] > db["schematic_parity"]:
        hard_regressions.append({"kind":"new_schematic_parity_items"})
    groups = []
    classified = set()
    for grp in policy["groups"]:
        errors, checks = [], []
        classified.update(grp["nets"])
        constraints = grp.get("constraints", {})
        for n in grp["nets"]:
            before = bb["nets"].get(n)
            after = cc["nets"].get(n)
            if not before or not after:
                errors.append({"net":n,"reason":"missing_tracked_net"})
                continue
            inc = round(after["length_mm"]-before["length_mm"],3)
            changes={"net":n,"baseline_length_mm":before["length_mm"],
                     "candidate_length_mm":after["length_mm"],"growth_mm":inc,
                     "baseline_vias":before["vias"],"candidate_vias":after["vias"],
                     "baseline_min_width_mm":before["min_width_mm"],
                     "candidate_min_width_mm":after["min_width_mm"]}
            checks.append(changes)
            growth_fraction = constraints.get("max_per_net_length_increase_fraction")
            absolute = constraints.get("max_per_net_length_increase_absolute_mm")
            lims = [before["length_mm"]*growth_fraction] if growth_fraction is not None else []
            if absolute is not None: lims.append(absolute)
            if lims and inc > min(lims)+1e-6:
                errors.append({"net":n,"reason":"excessive_route_growth",
                               "growth_mm":inc,"allowed_experimental_mm":round(min(lims),3)})
            if constraints.get("max_new_width_reduction_mm") is not None:
                bw, aw = before["min_width_mm"],after["min_width_mm"]
                if bw is not None and aw is not None and aw+1e-7 < bw-constraints["max_new_width_reduction_mm"]:
                    errors.append({"net":n,"reason":"narrower_than_baseline",
                                   "baseline_mm":bw,"candidate_mm":aw})
        if grp["id"] == "USB_FS_PAIR":
            plus, minus = grp["nets"]
            old = bb["nets"].get(plus), bb["nets"].get(minus)
            new = cc["nets"].get(plus), cc["nets"].get(minus)
            if all(old+new):
                old_delta=abs(old[0]["length_mm"]-old[1]["length_mm"])
                new_delta=abs(new[0]["length_mm"]-new[1]["length_mm"])
                change=round(new_delta-old_delta,3)
                near=constraints.get("proximity_mm_for_geometry_probe",1.5)
                cos=constraints.get("minimum_orientation_cosine",0.9)
                geom_before=pairing_metrics(baseline,(plus,minus),near,cos)
                geom_after=pairing_metrics(candidate,(plus,minus),near,cos)
                checks.append({"kind":"usb_pair_geometry",
                               "length_imbalance_before_mm":round(old_delta,3),
                               "length_imbalance_after_mm":round(new_delta,3),
                               "length_imbalance_growth_mm":change,
                               "adjacency_before":geom_before,
                               "adjacency_after":geom_after})
                if change > constraints["max_pair_imbalance_increase_mm"]+1e-6:
                    errors.append({"kind":"usb_pair_imbalance_regression",
                                   "growth_mm":change,
                                   "limit_is_regression_policy_not_USB_spec_mm":constraints["max_pair_imbalance_increase_mm"]})
                fraction_before=geom_before["mutual_parallel_fraction"]
                fraction_after=geom_after["mutual_parallel_fraction"]
                if fraction_before is not None and fraction_after is not None:
                    if fraction_before-fraction_after > constraints["max_parallel_fraction_drop"]+1e-6:
                        errors.append({"kind":"usb_pair_adjacent_geometry_regression",
                                       "before":fraction_before,"after":fraction_after})
        groups.append({"id":grp["id"],"priority":grp["priority"],
                       "role":grp["role"],"status":"REGRESSION" if errors else "NO_POLICY_REGRESSION_DETECTED",
                       "regressions":errors,"checks":checks,
                       "evidence_note":grp.get("conditions")})
    tracked=set(bb["nets"])|set(cc["nets"])
    unknown=sorted(tracked-classified)
    if unknown:
        warnings.append({"kind":"unclassified_nets","nets":unknown})
    high=[g["id"] for g in groups if g["priority"]=="P1" and g["regressions"]]
    lower=[g["id"] for g in groups if g["priority"]!="P1" and g["regressions"]]
    rejected=bool(hard_regressions or high or lower or unknown)
    return {
      "evaluation":"REJECTED_AS_LAYOUT_OPTIMIZATION" if rejected else "PROVISIONAL_REVIEW_REQUIRED",
      "release_status":"NOT_READY_FOR_FAB" if dc["total_errors"] or dc["unconnected"] or dc["schematic_parity"] or rejected else "NEEDS_ELECTRICAL_AND_DFM_SIGNOFF",
      "source_sha256":bb["sha256_raw"],"candidate_sha256":cc["sha256_raw"],
      "drc_baseline":db,"drc_candidate":dc,
      "hard_regressions":hard_regressions,
      "tier_P1_regression_groups":high,"other_regression_groups":lower,
      "unclassified_nets":unknown,"groups":groups,"notes":warnings+[
         "Experimental per-board thresholds are comparative optimization guards, never USB 2.0/IPC physical specs.",
         "No impedance or GND polygon continuity computed; ERC and BOM/current budget require separate signoff.",
         "A bad candidate is rejected; the search should continue from a preserved best baseline."
      ]}


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--baseline",type=Path,required=True)
    p.add_argument("--candidate",type=Path,required=True)
    p.add_argument("--baseline-drc",type=Path,required=True)
    p.add_argument("--candidate-drc",type=Path,required=True)
    p.add_argument("--policy",type=Path,default=Path(__file__).with_name("net_priority_policy.json"))
    p.add_argument("--out",type=Path)
    args=p.parse_args()
    report=evaluate(args.baseline,args.candidate,args.policy,args.baseline_drc,args.candidate_drc)
    result=json.dumps(report,indent=2,ensure_ascii=False)+"\n"
    if args.out:
        args.out.parent.mkdir(exist_ok=True,parents=True)
        args.out.write_text(result,encoding="utf-8")
    else:
        print(result)
    print("EVALUATION:",report["evaluation"],"P1:",report["tier_P1_regression_groups"],
          "hard:",len(report["hard_regressions"]))
    # Nonzero for rejected trial; CI must explicitly preserve artifacts.
    raise SystemExit(1 if report["evaluation"].startswith("REJECTED") else 0)


if __name__ == "__main__":
    main()
