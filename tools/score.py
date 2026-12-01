#!/usr/bin/env python3
"""Chấm một board KiCad theo một topology của dataset.

    python tools/score.py --topo T31 --pcb path/board.kicad_pcb [--drc drc.json] [--out report.json]

Đọc thẳng S-expression .kicad_pcb (không cần KiCad). DRC thật phải chạy bằng
kicad-cli rồi truyền vào --drc; không có --drc thì DRC_NATIVE = NOT_RUN.
Báo cáo gồm danh sách lỗi có ref/net/toạ độ + gợi ý sửa để agent tự sửa vòng sau.
"""
import argparse, json, math, os, re, sys, itertools, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIM = {"sat_dist_mm": 2.5, "edge_mm": 1.0, "min_width_mm": 0.2}

def blocks(text, head):
    """Trả về các khối '(head ...)' cấp cao nhất trong text."""
    out, i = [], 0
    key = "(" + head
    while True:
        i = text.find(key, i)
        if i < 0: return out
        if text[i + len(key)] not in " \n\r\t": i += 1; continue
        d = 0
        for j in range(i, len(text)):
            c = text[j]
            if c == "(": d += 1
            elif c == ")":
                d -= 1
                if d == 0: out.append(text[i:j + 1]); i = j + 1; break

def num(s): return float(s)

def parse_pcb(path):
    t = open(path, encoding="utf-8").read()
    fps = {}
    for fb in blocks(t, "footprint"):
        ref = re.search(r'\(property "Reference" "([^"]+)"', fb) or re.search(r'\(fp_text reference "([^"]+)"', fb)
        ref = ref.group(1)
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', fb)
        x, y, r = num(at[1]), num(at[2]), num(at[3] or 0)
        a = math.radians(r)
        def tr(px, py): return (x + px * math.cos(a) + py * math.sin(a), y - px * math.sin(a) + py * math.cos(a))
        pads = []
        for pb in blocks(fb, "pad"):
            m = re.match(r'\(pad "([^"]*)"', pb); pa = re.search(r'\(at ([-\d.]+) ([-\d.]+)', pb)
            sz = re.search(r'\(size ([-\d.]+) ([-\d.]+)\)', pb); nt = re.search(r'\(net (?:\d+ )?"([^"]*)"\)', pb)
            pads.append({"num": m.group(1), "xy": tr(num(pa[1]), num(pa[2])), "r": max(num(sz[1]), num(sz[2])) / 2 if sz else 0.3,
                         "net": nt.group(1) if nt else ""})
        cy = [tr(num(u), num(v)) for lb in re.findall(r'\(fp_(?:line|rect|poly)[\s\S]*?\)\s*\)', fb) if "CrtYd" in lb
              for u, v in re.findall(r'\((?:start|end|xy) ([-\d.]+) ([-\d.]+)\)', lb)]
        if not cy: cy = [p["xy"] for p in pads] or [(x, y)]
        xs, ys = [c[0] for c in cy], [c[1] for c in cy]
        fps[ref] = {"xy": (x, y), "rot": r, "pads": pads, "bb": (min(xs), min(ys), max(xs), max(ys))}
    segs = [{"a": (num(m[0]), num(m[1])), "b": (num(m[2]), num(m[3])), "w": num(m[4]), "layer": m[5], "net": m[6]}
            for m in re.findall(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([-\d.]+)\)\s*\(layer "([^"]+)"\)\s*\(net (?:\d+ )?"?([^")]*)"?\)', t)]
    vias = []
    for vb in blocks(t, "via"):
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', vb); nt = re.search(r'\(net (?:\d+ )?"?([^")]*)"?\)', vb)
        vias.append({"xy": (num(at[1]), num(at[2])), "net": nt.group(1) if nt else ""})
    edge = [(num(u), num(v)) for gb in blocks(t, "gr_line") + blocks(t, "gr_rect") if "Edge.Cuts" in gb
            for u, v in re.findall(r'\((?:start|end) ([-\d.]+) ([-\d.]+)\)', gb)]
    ebb = (min(e[0] for e in edge), min(e[1] for e in edge), max(e[0] for e in edge), max(e[1] for e in edge)) if edge else None
    return fps, segs, vias, ebb

def cross(p, q, r, s):
    def o(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if {p, q} & {r, s}: return False
    return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0

def mst(pts):
    if len(pts) < 2: return []
    inn, out, e = [pts[0]], pts[1:], []
    while out:
        a, b = min(((a, b) for a in inn for b in out), key=lambda ab: math.dist(*ab))
        e.append((a, b)); inn.append(b); out.remove(b)
    return e

def score(topo, comps, fps, segs, vias, ebb, drc=None, min_w=LIM["min_width_mm"]):
    V = []   # violations
    M = {}
    def viol(code, sev, msg, fix, **kw): V.append({"check": code, "severity": sev, "msg": msg, "fix": fix, **kw})
    parts = {p["ref"]: p for p in topo["parts"]}
    missing = [r for r in parts if r not in fps]
    for r in missing: viol("REF_MISSING", "HARD", f"{r} không có trên PCB", "đặt đúng refdes theo topology", ref=r)
    extra = [r for r in fps if r not in parts]
    for r in extra: viol("REF_EXTRA", "HARD", f"{r} không thuộc topology", "xoá hoặc đổi refdes", ref=r)

    def pad_of(node):
        r, _, pin = node.partition(".")
        if r not in fps: return []
        nums = comps[parts[r]["part"]]["pins"][pin]
        return [p for p in fps[r]["pads"] if p["num"] in nums]

    # netlist parity (theo topology)
    for n in topo["nets"]:
        pcb_nets = {p["net"].lstrip("/") for nd in n["nodes"] for p in pad_of(nd)}
        if len(pcb_nets) > 1:
            viol("NET_PARITY", "HARD", f"net {n['name']} bị tách thành {sorted(pcb_nets)} trên PCB", "đồng bộ netlist từ schematic", net=n["name"])

    # P_OVERLAP
    refs = [r for r in fps if r in parts]; ov = 0
    for a, b in itertools.combinations(refs, 2):
        A, B = fps[a]["bb"], fps[b]["bb"]
        if A[0] < B[2] and B[0] < A[2] and A[1] < B[3] and B[1] < A[3]:
            ov += 1; viol("P_OVERLAP", "HARD", f"courtyard {a} chồng {b}", f"dịch {b} ra khỏi vùng {tuple(round(v,2) for v in A)}", ref=b, xy=fps[b]["xy"])
    M["overlaps"] = ov

    # P_EDGE
    if ebb:
        for r, p in parts.items():
            if "edge" not in p or r not in fps: continue
            bb = fps[r]["bb"]; e = p["edge"]
            d = {"N": bb[1] - ebb[1], "S": ebb[3] - bb[3], "W": bb[0] - ebb[0], "E": ebb[2] - bb[2]}[e]
            if d > LIM["edge_mm"]:
                viol("P_EDGE", "SOFT", f"{r} cách cạnh {e} {d:.2f} mm", f"đưa {r} sát cạnh {e}, miệng connector hướng ra ngoài", ref=r, xy=fps[r]["xy"], value=round(d, 2))

    # P_SAT_DIST + P_SAT_ANGLE
    sd = []
    for r, p in parts.items():
        if "target" not in p or r not in fps: continue
        tp = pad_of(p["target"])
        if not tp: continue
        tnet = tp[0]["net"]; tc = tp[0]["xy"]
        own = [q for q in fps[r]["pads"] if q["net"] == tnet]
        other = [q for q in fps[r]["pads"] if q["net"] != tnet]
        if not own: continue
        d = min(math.dist(q["xy"], t["xy"]) for q in own for t in tp); sd.append(d)
        if d > LIM["sat_dist_mm"]:
            viol("P_SAT_DIST", "SOFT", f"{r} cách pad đích {p['target']} {d:.2f} mm", f"dời {r} sát pad {p['target']} tại {tuple(round(v,2) for v in tc)}",
                 ref=r, target=p["target"], xy=fps[r]["xy"], value=round(d, 2))
        if other and min(math.dist(q["xy"], tc) for q in other) < min(math.dist(q["xy"], tc) for q in own):
            viol("P_SAT_ANGLE", "SOFT", f"{r} quay pad sai phía so với {p['target']}", f"xoay {r} 180° để pad cùng net hướng về pad đích (|góc|<90°)", ref=r, target=p["target"])
    M["sat_dist_mean_mm"] = round(sum(sd) / len(sd), 2) if sd else None

    # P_CROSS + P_HPWL (ratsnest theo topology)
    edges, hp = [], 0.0
    for n in topo["nets"]:
        pts = list({tuple(round(v, 3) for v in p["xy"]) for nd in n["nodes"] for p in pad_of(nd)})
        if len(pts) < 2: continue
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]; hp += (max(xs) - min(xs)) + (max(ys) - min(ys))
        if n["class"] != "gnd": edges += [(n["name"], a, b) for a, b in mst(pts)]
    cr = sum(1 for (n1, a, b), (n2, c, d) in itertools.combinations(edges, 2) if n1 != n2 and cross(a, b, c, d))
    M["ratsnest_crossings"] = cr; M["hpwl_mm"] = round(hp, 1)

    # R_WIDTH, R_VIA
    thin = [s for s in segs if s["w"] < min_w - 1e-6]
    for s in thin[:50]:
        viol("R_WIDTH", "HARD", f"track {s['net']} rộng {s['w']} mm < {min_w}", "đi lại đoạn này đúng độ rộng netclass", net=s["net"], xy=s["a"])
    M["tracks"] = len(segs); M["vias"] = len(vias); M["thin_tracks"] = len(thin)
    M["track_len_mm"] = round(sum(math.dist(s["a"], s["b"]) for s in segs), 1)
    vc = collections.Counter(v["net"] for v in vias); M["vias_by_net"] = dict(vc)

    # R_UNROUTED: nối pad bằng track/via (đầu mút trùng hoặc nằm trong pad)
    unrouted = None
    if segs:
        unrouted = 0
        for n in topo["nets"]:
            pads = [p for nd in n["nodes"] for p in pad_of(nd)]
            if len(pads) < 2: continue
            net = pads[0]["net"]
            nodes = [("p", i) for i in range(len(pads))]
            par = {}
            def f(x):
                par.setdefault(x, x)
                while par[x] != x: par[x] = par[par[x]]; x = par[x]
                return x
            def u(a, b): par[f(a)] = f(b)
            ss = [s for s in segs if s["net"] == net]; vv = [v for v in vias if v["net"] == net]
            pts = [("s", i, k) for i, s in enumerate(ss) for k in ("a", "b")]
            for i, s in enumerate(ss): u(("s", i, "a"), ("s", i, "b"))
            def xy(node):
                if node[0] == "p": return pads[node[1]]["xy"], pads[node[1]]["r"]
                if node[0] == "v": return vv[node[1]]["xy"], 0.3
                return ss[node[1]][node[2]], ss[node[1]]["w"] / 2
            allnodes = nodes + pts + [("v", i) for i in range(len(vv))]
            for a, b in itertools.combinations(allnodes, 2):
                (pa, ra), (pb, rb) = xy(a), xy(b)
                if math.dist(pa, pb) <= max(ra, rb) + 0.01: u(a, b)
            groups = len({f(nd) for nd in nodes})
            if groups > 1:
                unrouted += 1
                viol("R_UNROUTED", "HARD" if n["class"] != "gnd" else "SOFT", f"net {n['name']} còn {groups} cụm chưa nối bằng đồng",
                     "route nốt; GND có thể nối qua zone (kiểm bằng DRC native)", net=n["name"])
    M["unrouted_nets"] = unrouted

    # DRC native
    if drc:
        sev = collections.Counter(v.get("severity", "?") for v in drc.get("violations", []))
        M["drc"] = dict(sev); M["drc_unconnected"] = len(drc.get("unconnected_items", []))
        M["drc_parity"] = len(drc.get("schematic_parity", []))
        for v in drc.get("violations", [])[:50]:
            if v.get("severity") == "error":
                it = v.get("items", [{}])[0]; pos = it.get("pos", {})
                viol("DRC_NATIVE", "HARD", v.get("description", v.get("type")), "sửa theo vị trí DRC báo", xy=(pos.get("x"), pos.get("y")))
    else:
        M["drc"] = "NOT_RUN"

    hard = [v for v in V if v["severity"] == "HARD"]
    # điểm: 100 trừ dần; HARD -> placement/route không được tính PASS
    s = 100.0
    s -= 5 * len([v for v in V if v["check"] in ("P_SAT_DIST", "P_SAT_ANGLE")])
    s -= 3 * len([v for v in V if v["check"] == "P_EDGE"])
    s -= 2 * cr
    s = max(0.0, s)
    status = "FAIL" if hard else ("PASS" if drc is not None and segs else "PLACEMENT_ONLY")
    return {"topology": topo["id"], "status": status, "score": round(s, 1), "metrics": M,
            "violations": V, "hard_count": len(hard), "limits": LIM}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topo", required=True); ap.add_argument("--pcb", required=True)
    ap.add_argument("--drc"); ap.add_argument("--out"); ap.add_argument("--min-width", type=float, default=LIM["min_width_mm"])
    a = ap.parse_args()
    comps = json.load(open(os.path.join(ROOT, "dataset/components.json")))["components"]
    topo = next((t for t in json.load(open(os.path.join(ROOT, "dataset/topologies.json")))["topologies"] if t["id"] == a.topo), None)
    if topo is None: sys.exit(f"không có topology {a.topo}")
    fps, segs, vias, ebb = parse_pcb(a.pcb)
    drc = json.load(open(a.drc)) if a.drc else None
    rep = score(topo, comps, fps, segs, vias, ebb, drc, a.min_width)
    js = json.dumps(rep, indent=1, ensure_ascii=False)
    if a.out: open(a.out, "w", encoding="utf-8").write(js)
    print(f"{rep['topology']} {rep['status']} score={rep['score']} hard={rep['hard_count']} " + json.dumps({k: v for k, v in rep['metrics'].items() if k != 'vias_by_net'}, ensure_ascii=False))
    for v in rep["violations"][:15]: print(f"  [{v['severity']}] {v['check']}: {v['msg']} -> {v['fix']}")
    sys.exit(1 if rep["hard_count"] else 0)

if __name__ == "__main__": main()
