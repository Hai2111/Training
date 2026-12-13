#!/usr/bin/env python3
"""Tải lại các thiết kế tham chiếu bên ngoài đúng commit đã ghim và đo lại (cần git và mạng).

    python -m refkit.fetch_refs [--dir ext] [--check]

Đọc evidence/external/sources.json. Với mỗi nguồn: lấy đúng commit, chỉ checkout file .kicad_pcb
đã ghi, kiểm SHA256, chạy refkit/measure_ref.py, refkit/geometry.py, refkit/diffpair.py, refkit/ground.py, refkit/flow.py (pin_cuts), refkit/room.py và refkit/stitch.py. --check so kết quả
đo với các file *.measure.json, geometry.json, pairs.json, ground.json, flow.json, room.json và stitch.json đã commit. CAD của bên ngoài KHÔNG được chép vào repo này: chỉ lưu số đo,
URL, commit và giấy phép.

    python -m refkit.fetch_refs --kicad-cli "C:\\Program Files\\KiCad\\10.0\\bin\\kicad-cli.exe"

ghi thêm vào pairs.json con số DRC của chính KiCad cho từng cặp vi sai (xem refkit/diffpair.py). Không có --kicad-cli thì
số của KiCad đã lưu được giữ nguyên, và --check vẫn kiểm rằng phép đo Python khớp với chúng.
"""
import argparse
import json
import os
import subprocess
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import board as model
from refkit import diffpair, flow, geometry, ground, measure_ref, room, stitch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVIDENCE = os.path.join(ROOT, "evidence", "external")


def git(folder, *arguments):
    subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, text=True)


def fetch(source, base):
    folder = os.path.join(base, source["repo"].rsplit("github.com/", 1)[1].replace("/", "__"))
    if not os.path.isdir(os.path.join(folder, ".git")):
        os.makedirs(folder, exist_ok=True)
        git(folder, "init", "--quiet")
        git(folder, "remote", "add", "origin", source["repo"])
    git(folder, "fetch", "--quiet", "--depth", "1", "--filter=blob:none", "origin", source["commit"])
    git(folder, "sparse-checkout", "set", "--no-cone", "/" + source["pcb"])
    git(folder, "checkout", "--quiet", "FETCH_HEAD")
    return os.path.join(folder, *source["pcb"].split("/"))


def geometry_evidence(fetched):
    """fetched: [(nguồn trong sources.json, đường dẫn file .kicad_pcb), ...] -> nội dung evidence/external/geometry.json."""
    boards = {}
    for source, pcb in fetched:
        board = model.Board(pcb)
        found = geometry.audit(board)
        name = source["repo"].rsplit("github.com/", 1)[1].replace("/", "__")
        boards[name] = {"repo": source["repo"], "commit": source["commit"], "pcb": source["pcb"], "pcb_sha256": source["pcb_sha256"],
                        "segments": sum(1 for segment in board.segments if segment["kind"] == "segment"), "vias": len(board.vias), "pads": len(board.pads()),
                        "summary": geometry.summary(found), "pad_entry": geometry.entry_stats(board, found), "under_body": geometry.belly_stats(board, found),
                        "off_angle": found["off_angle"]}
    segments = sum(item["segments"] for item in boards.values())
    entries = {name: sum(item["pad_entry"][name] for item in boards.values()) for name in ("crossings", "diagonal", "off_axis", "grazes")}
    entries["clean_pct"] = round(100.0 * (entries["crossings"] - entries["diagonal"] - entries["off_axis"]) / entries["crossings"], 1) if entries["crossings"] else None
    bellies = {name: sum(item["under_body"][name] for item in boards.values())
               for name in ("two_pad_parts", "two_pad_crossed", "parts_crossed", "foreign_tracks", "foreign_vias", "own_tracks", "bridge", "fanout", "via")}
    bellies["two_pad_crossed_pct"] = round(100.0 * bellies["two_pad_crossed"] / bellies["two_pad_parts"], 1) if bellies["two_pad_parts"] else None
    bellies["boards_with_two_pad_crossed"] = sum(1 for item in boards.values() if item["under_body"]["two_pad_crossed"])
    return {"_note": ("Kiểm hình học từng net (python -m refkit.geometry <board.kicad_pcb>) trên các board tham chiếu ngoài của sources.json, đúng commit và SHA256 ghi ở đó. "
                      "'segments' chỉ đếm đoạn thẳng (cung tròn không xét góc). Dùng để quyết định phép kiểm nào đủ căn cứ để trừ điểm: chỉ off_angle và acute_bend "
                      "(acute_bend đã nằm trong R_CORNER). Các mục còn lại có ở phần lớn board thật nên refkit/score.py chỉ ghi vào metrics.geometry. "
                      "'pad_entry' của mỗi board: 'crossings' là số chỗ trục track cắt mép pad chữ nhật cùng net, 'clean_pct' là phần trăm chỗ cắt vuông góc và đúng trục pad; "
                      "'grazes' đếm riêng (đồng của track lấn vào pad mà trục track không vào pad). Mọi board ngoài đều có lỗi này, nên pad_entry là chuẩn riêng của "
                      "thiết kế tham chiếu trong repo (bắt buộc bằng 0), không phải căn cứ để trừ điểm board được chấm. "
                      "'under_body' của mỗi board: 'two_pad_parts' là số linh kiện có đúng hai pad dán, 'two_pad_crossed' là bao nhiêu trong số đó có track khác net "
                      "đi giữa hai pad; 'bridge', 'fanout', 'via' là đồng của chính linh kiện nằm dưới thân nó (mục under_own). Một phần board thật có track đi giữa "
                      "hai pad của điện trở, tụ; vì vậy under_body cũng là chuẩn riêng của thiết kế tham chiếu, không phải căn cứ để trừ điểm."),
            "tool": "refkit/geometry.py",
            "thresholds": {"off_angle_deg": geometry.ANGLE_TOLERANCE_DEG, "sliver_mm": geometry.SLIVER_MM, "centre_mm": geometry.CENTRE_MM,
                           "entry_skew_deg": geometry.ENTRY_SKEW_DEG, "long_edge_mm": geometry.LONG_EDGE_MM, "edge_margin_mm": geometry.EDGE_MARGIN_MM,
                           "graze_mm": geometry.GRAZE_MM, "via_pad_gap_mm": geometry.VIA_PAD_GAP_MM},
            "total": {"boards": len(boards), "segments": segments,
                      "findings": {name: sum(item["summary"][name] for item in boards.values()) for name in geometry.CHECKS},
                      "boards_with_any": {name: sum(1 for item in boards.values() if item["summary"][name]) for name in geometry.CHECKS},
                      "pad_entry": entries, "under_body": bellies},
            "boards": boards}


def _spread(values):
    values = sorted(values)
    within = lambda limit: round(100.0 * sum(1 for value in values if value <= limit + 1e-9) / len(values), 1) if values else None
    return {"n": len(values), "p50": ground.quantile(values, 0.5), "p90": ground.quantile(values, 0.9), "max": values[-1] if values else None,
            "within_1mm_pct": within(1.0), "within_2mm_pct": within(2.0), "within_4mm_pct": within(4.0)}


WIDE_TRACK_MM = 0.4                                       # "track rộng" khi so khe đồng đổ với bề rộng track: bằng power_width_mm.good của limits.json


def _pour_share(items):
    """Các đoạn track có đồng đổ bên cạnh: bao nhiêu đoạn / mm có khe tới đồng đổ không nhỏ hơn bề rộng của chính track đó."""
    kept = [item for item in items if item["gap_mm"] >= item["w"] - 0.005]
    ratios = sorted(round(item["gap_mm"] / item["w"], 2) for item in items)
    return {"segments": len(items), "mm": round(sum(item["mm"] for item in items), 1), "gap_at_least_width_segments": len(kept),
            "gap_at_least_width_mm": round(sum(item["mm"] for item in kept), 1), "gap_over_width_p50": ground.quantile(ratios, 0.5),
            "gap_over_width_min": ratios[0] if ratios else None}


def pour_evidence(board, nets):
    """Khe giữa đồng đổ và track khác net, và độ phủ của đồng đổ lên via GND, trên một board ngoài (refkit.ground: pour_gaps, via_cover)."""
    beside = [item for item in ground.pour_gaps(board) if item["gap_mm"] is not None]
    by_width = {}
    for item in beside:
        by_width.setdefault(f"{item['w']:g}", []).append(item["gap_mm"])
    cover = ground.via_cover(board, nets)
    slack = ground.via_cover_limit()
    return {"tracks_beside_pour": len(beside),
            "gap_by_width": {width: {"segments": len(gaps), "min_gap_mm": min(gaps), "p50_gap_mm": ground.quantile(sorted(gaps), 0.5)}
                             for width, gaps in sorted(by_width.items(), key=lambda pair: float(pair[0]))},
            "wide": _pour_share([item for item in beside if item["w"] >= WIDE_TRACK_MM - 1e-9]),
            "power": _pour_share([item for item in beside if measure_ref.net_class(item["net"]) == "power"]),
            "ground_vias": {"via_layers": len(cover), "fully_covered": sum(1 for item in cover if item["edge_mm"] >= item["size"] / 2 - 1e-9),
                            "bare_beyond_slack": sum(1 for item in cover if item["edge_mm"] < item["size"] / 2 - slack - 1e-9),
                            "centre_outside_pour": sum(1 for item in cover if item["edge_mm"] < 0)}}


def ground_evidence(fetched):
    """fetched -> nội dung evidence/external/ground.json: pad GND dán của từng board ngoài nối đất bằng gì, và cách via/chân xuyên lỗ GND gần nhất bao xa."""
    boards = {}
    for source, pcb in fetched:
        board = model.Board(pcb)
        nets = ground.ground_nets(board)
        found = ground.survey(board, nets)
        pads = found["pads"]
        on_pour = [pad for pad in pads if pad["zone"]]
        pour_only = [pad for pad in on_pour if not pad["traced"]]
        name = source["repo"].rsplit("github.com/", 1)[1].replace("/", "__")
        zones = sorted({(tuple(sorted(zone["layers"])), zone["connect"], zone["clearance"]) for zone in board.zones if zone["net"] in nets and not zone["keepout"]},
                       key=lambda item: (item[0], item[1], item[2] or 0.0))
        boards[name] = {"repo": source["repo"], "commit": source["commit"], "pcb": source["pcb"], "pcb_sha256": source["pcb_sha256"], "nets": nets,
                        "zones": [{"layers": list(layers), "pad_connection": mode, "clearance_mm": gap} for layers, mode, gap in zones],
                        "track_segments": found["track_segments"], "track_mm": found["track_mm"], "vias": found["vias"],
                        "smd_ground_pads": len(pads), "on_pour": len(on_pour), "on_pour_with_track": len(on_pour) - len(pour_only), "pour_only": len(pour_only),
                        "off_pour": len(pads) - len(on_pour),
                        "tie_mm_all": sorted(pad["tie_mm"] for pad in pads if pad["tie_mm"] is not None),
                        "tie_mm_pour_only": sorted(pad["tie_mm"] for pad in pour_only if pad["tie_mm"] is not None),
                        "pour_only_detour": sum(1 for pad in pour_only if pad["how"] == "zone, vòng"),
                        "untied": sum(1 for pad in pads if pad["tie_mm"] is None), "pour_gap": pour_evidence(board, nets)}
    total = {key: sum(item[key] for item in boards.values()) for key in ("smd_ground_pads", "on_pour", "on_pour_with_track", "pour_only", "off_pour", "untied", "track_segments", "vias")}
    total["boards"] = len(boards)
    total["boards_with_ground_tracks"] = sum(1 for item in boards.values() if item["track_segments"])
    total["on_pour_with_track_pct"] = round(100.0 * total["on_pour_with_track"] / total["on_pour"], 1) if total["on_pour"] else None
    total["pour_only_pct_of_all"] = round(100.0 * total["pour_only"] / total["smd_ground_pads"], 1) if total["smd_ground_pads"] else None
    total["tie_mm_all"] = _spread([value for item in boards.values() for value in item["tie_mm_all"]])
    total["tie_mm_pour_only"] = _spread([value for item in boards.values() for value in item["tie_mm_pour_only"]])
    clearances, modes = {}, {}
    for item in boards.values():
        for zone in item["zones"]:
            key = "mặc định của board" if zone["clearance_mm"] is None else f"{zone['clearance_mm']:g}"
            clearances[key] = clearances.get(key, 0) + 1
            modes[zone["pad_connection"]] = modes.get(zone["pad_connection"], 0) + 1
    total["zone_clearance_mm"] = dict(sorted(clearances.items()))
    total["zone_pad_connection"] = dict(sorted(modes.items()))
    pour = {"wide_track_mm": WIDE_TRACK_MM, "boards_with_tracks_beside_pour": sum(1 for item in boards.values() if item["pour_gap"]["tracks_beside_pour"])}
    for group in ("wide", "power"):
        rows = [item["pour_gap"][group] for item in boards.values() if item["pour_gap"][group]["segments"]]
        length, kept = sum(row["mm"] for row in rows), sum(row["gap_at_least_width_mm"] for row in rows)
        pour[group] = {"boards": len(rows), "segments": sum(row["segments"] for row in rows), "mm": round(length, 1),
                       "gap_at_least_width_segments": sum(row["gap_at_least_width_segments"] for row in rows), "gap_at_least_width_mm": round(kept, 1),
                       "gap_at_least_width_pct_of_mm": round(100.0 * kept / length, 1) if length else None,
                       "boards_where_all_segments_comply": sum(1 for row in rows if row["gap_at_least_width_segments"] == row["segments"])}
    vias = [item["pour_gap"]["ground_vias"] for item in boards.values()]
    pour["ground_vias"] = {key: sum(row[key] for row in vias) for key in ("via_layers", "fully_covered", "bare_beyond_slack", "centre_outside_pour")}
    pour["ground_vias"]["boards"] = sum(1 for row in vias if row["via_layers"])
    total["pour_gap"] = pour
    note = ("Pad GND dán trên các board tham chiếu ngoài của sources.json nối đất thế nào (python -m refkit.ground <board.kicad_pcb> --pads). "
            "'on_pour': pad nằm trên vùng đổ đồng GND đã fill của chính lớp đó; 'on_pour_with_track': trong số đó, pad còn có track GND chạm vào; "
            "'pour_only': pad chỉ nối bằng vùng đổ đồng (kiểu 'via cạnh pad + zone'); 'off_pour': lớp của pad không có đồng đổ GND tại đó, pad buộc phải đi dây. "
            "'tie_mm_*': khoảng cách đồng-đồng (mm) từ mép pad tới via GND hoặc chân xuyên lỗ GND gần nhất: trên cùng đảo đồng và nhìn thẳng tới được nếu có, "
            "không thì via gần nhất trên cùng đảo ('pour_only_detour' đếm các pad như vậy), pad ngoài vùng đổ đồng thì đo dọc theo track. "
            "'zones': mỗi kiểu zone GND của board (lớp, cách nối pad: yes = nối đặc, thermal = nan nhiệt, thru_hole_only..., khe hở zone). "
            "'pour_gap': khe đồng-đồng từ mép từng đoạn track tới đồng đổ KHÁC NET trên cùng lớp, đo trên filled_polygon thật (python -m refkit.ground <board> --pour); "
            "chỉ tính đoạn có đồng đổ trong tầm 1.5 mm. 'gap_by_width': khe nhỏ nhất và trung vị theo từng bề rộng track; 'wide' = track rộng từ wide_track_mm trở lên, "
            "'power' = track của net nguồn theo tên (refkit/measure_ref.py: net_class); 'gap_at_least_width_*' = phần có khe >= bề rộng của chính track đó. "
            "'ground_vias': từng via GND trên từng lớp có vùng đổ GND: đồng đổ phủ kín vành via hay hở quá ground_house.via_uncovered_max_mm. "
            "Kết luận: board thật để một khe hở zone cho mọi bề rộng track, nên 'khe đồng đổ = bề rộng track' cũng là chuẩn riêng của refdesigns/, không trừ điểm. "
            "Kết luận dùng trong repo: phần lớn pad GND của board thật vẫn có track, nên 'không track GND' là chuẩn riêng của refdesigns/ (refkit/limits.json: ground_house) "
            "chứ không phải căn cứ trừ điểm; ngưỡng R_GND_TIE (ground_tie_mm) lấy từ phân bố tie_mm_all.")
    return {"_note": note, "tool": "refkit/ground.py", "total": total, "boards": boards}


PAIR_KEYS = ("nets", "kicad_recognises", "len_mm", "mismatch_mm", "total_mm", "tight_mm", "tight_pct", "gap_mm", "uncoupled_mm", "arcs")


def flow_evidence(fetched, measured):
    """fetched, measured (kết quả measure_ref của từng board, cùng thứ tự) -> nội dung evidence/external/flow.json: với từng tụ decoupling mà measure_ref đã ghép
    với một chân nguồn IC, pad tụ có chặn mọi đường đồng từ chân đó tới phần còn lại của net không (refkit/flow.py: pin_cuts)."""
    boards = {}
    states = ("in_line", "bypassed", "pour", "cap_on_pour", "missing")
    for (source, pcb), result in zip(fetched, measured):
        pairs = [(item["part"], item["net"], item["target"]) for item in result["satellites"] if item.get("role") == "decoupling"]
        rows = flow.pin_cuts(model.Board(pcb), pairs)
        name = source["repo"].rsplit("github.com/", 1)[1].replace("/", "__")
        boards[name] = {"repo": source["repo"], "commit": source["commit"], "pcb": source["pcb"], "pcb_sha256": source["pcb_sha256"],
                        "pairs": len(rows), **{state: sum(1 for row in rows if row["state"] == state) for state in states}, "rows": rows}
    total = {state: sum(item[state] for item in boards.values()) for state in states}
    routed = total["in_line"] + total["bypassed"]
    stubs = sorted(row["stub_mm"] for item in boards.values() for row in item["rows"] if row["state"] == "bypassed")
    total.update({"boards": len(boards), "boards_with_pairs": sum(1 for item in boards.values() if item["pairs"]), "pairs": sum(item["pairs"] for item in boards.values()),
                  "routed_by_track": routed, "in_line_pct": round(100.0 * total["in_line"] / routed, 1) if routed else None,
                  "bypassed_on_path": sum(1 for value in stubs if value <= 0.05), "bypassed_stub_mm": _spread([value for value in stubs if value > 0.05])})
    return {"_note": ("Thứ tự dòng nguồn trên board bên ngoài, đo bằng refkit/flow.py (pin_cuts), không cần biết ai là nguồn: với từng tụ decoupling mà refkit/measure_ref.py "
                      "ghép với một chân nguồn IC, bỏ pad tụ khỏi đồng (track + via, không tính vùng đổ) của net rồi xem chân IC còn nối với linh kiện nào khác không. "
                      "in_line: không còn (mọi dòng tới chân đều qua pad tụ). bypassed: còn (stub_mm = pad tụ cách đường ngắn nhất chân IC -> linh kiện khác; 0 = pad nằm trên đường đó "
                      "nhưng còn một đường song song). pour: chân IC chỉ nối với phần còn lại qua vùng đổ đồng / mặt nguồn. cap_on_pour: tụ nối qua vùng đổ. "
                      "Dùng để biết quy ước 'nguồn cấp -> pad tụ -> pad tải' của bộ thiết kế tham chiếu chặt hơn thông lệ bao nhiêu; KHÔNG dùng để đặt ngưỡng chấm điểm."),
            "total": total, "boards": boards}


def room_evidence(fetched):
    """fetched -> nội dung evidence/external/room.json: chỗ trống quanh track của từng board, đo bằng refkit/room.py với thông số room_house của limits.json.
    Cặp vi sai: theo hậu tố tên net như KiCad, cộng các cặp khai trong sources.json mục 'pairs' (RS-485 A/B)."""
    limits = room.house()
    boards = {}
    for source, pcb in fetched:
        board = model.Board(pcb)
        pairs = room.pairs_by_name(board)
        for first, second in source.get("pairs") or []:
            pairs[first], pairs[second] = second, first
        found = room.survey(board, pairs, limits)
        name = source["repo"].rsplit("github.com/", 1)[1].replace("/", "__")
        boards[name] = {"repo": source["repo"], "commit": source["commit"], "pcb": source["pcb"], "pcb_sha256": source["pcb_sha256"],
                        **room.summary(found), "pair": room.pair_share(found)}
    judged = sum(item["judged_mm"] for item in boards.values())
    squeezed = sum(item["squeezed_mm"] for item in boards.values())
    coupled = sum(item["pair"]["coupled_mm"] for item in boards.values())
    near = sum(item["pair"]["near_mm"] for item in boards.values())
    pair_squeezed = sum(item["pair"]["squeezed_mm"] for item in boards.values())
    shares = sorted(item["squeezed_pct"] for item in boards.values() if item["squeezed_pct"] is not None)
    near_judged = sum(item["near_judged_mm"] for item in boards.values())
    crowded = sum(item["near_mm"] for item in boards.values())
    near_shares = sorted(round(100.0 * item["near_mm"] / item["near_judged_mm"], 1) for item in boards.values() if item["near_judged_mm"])
    for item in boards.values():
        item["near_pct"] = round(100.0 * item["near_mm"] / item["near_judged_mm"], 1) if item["near_judged_mm"] else None
    total = {"boards": len(boards), "judged_mm": round(judged, 1), "squeezed_mm": round(squeezed, 1), "squeezed_pct": round(100.0 * squeezed / judged, 1) if judged else None,
             "squeezed_pct_min": shares[0] if shares else None, "squeezed_pct_max": shares[-1] if shares else None,
             "boards_under_5_pct": sum(1 for value in shares if value < 5.0), "runs": sum(item["runs"] for item in boards.values()),
             "pair_runs": sum(item["pair_runs"] for item in boards.values()), "boards_with_coupled_pairs": sum(1 for item in boards.values() if item["pair"]["coupled_mm"]),
             "pair_coupled_mm": round(coupled, 1), "pair_near_mm": round(near, 1), "pair_near_pct": round(100.0 * near / coupled, 1) if coupled else None,
             "pair_squeezed_mm": round(pair_squeezed, 1), "pair_squeezed_pct": round(100.0 * pair_squeezed / coupled, 1) if coupled else None,
             "near_judged_mm": round(near_judged, 1), "near_mm": round(crowded, 1), "near_pct": round(100.0 * crowded / near_judged, 1) if near_judged else None,
             "near_pct_min": near_shares[0] if near_shares else None, "near_pct_max": near_shares[-1] if near_shares else None,
             "near_runs": sum(item["near_runs"] for item in boards.values()), "boards_without_near_runs": sum(1 for item in boards.values() if not item["near_runs"])}
    return {"_note": ("Chỗ trống quanh track trên board bên ngoài, đo bằng refkit/room.py (survey) với đúng thông số room_house của refkit/limits.json: dọc từng track, ngoài vùng thoát "
                      "escape_mm quanh pad cùng net, một mẫu 'bị ép' khi đồng khác net (pad, track, via cùng lớp, mép board) ở một bên cách dưới gap_mm trong khi track không đứng giữa "
                      "hành lang (lệch quá centre_tolerance_mm); đoạn ngắn hơn min_run_mm không tính. 'pair': riêng phần hai net của một cặp vi sai đang đi cặp, bao nhiêu mm track "
                      "có đồng khác net cách phía ngoài của cặp dưới gap_mm (near) và bao nhiêu trong đó bị dồn về một phía (squeezed). "
                      "Trong vùng thoát (near_judged_mm: track cách pad cùng net dưới escape_mm, không tính phần nằm trong pad đó): một mẫu 'bị chèn' khi đồng không thuộc linh kiện "
                      "track đang rời (pad của linh kiện khác, track của net không có pad trên linh kiện đó, via cách pad cùng net của nó quá pad_via_mm, mép board) đứng cách dưới gap_mm "
                      "ở bất kỳ bên nào; 'near_mm', 'near_runs' là tổng các đoạn như vậy dài từ min_run_mm. "
                      "Dùng để biết quy ước 'còn chỗ thì giãn ra' của bộ thiết kế tham chiếu chặt hơn thông lệ bao nhiêu; KHÔNG dùng để đặt ngưỡng chấm điểm."),
            "tool": "refkit/room.py", "limits": {key: value for key, value in limits.items() if key != "evidence"}, "total": total, "boards": boards}


def stitch_evidence(fetched):
    """fetched -> nội dung evidence/external/stitch.json: via GND trên từng board, đo bằng refkit/stitch.py với thông số stitch_house của limits.json.
    Net cần hàng chắn: net nguồn theo tên và cặp vi sai theo hậu tố tên net (stitch.fence_nets), cộng các cặp khai trong sources.json mục 'pairs' (RS-485 A/B)."""
    limits = stitch.house()
    boards = {}
    for source, pcb in fetched:
        board = model.Board(pcb)
        names = stitch.fence_nets(board, None, tuple(limits["fence_classes"]))
        for pair in source.get("pairs") or []:
            names.update(pair)
        found = stitch.survey(board, names, limits)
        brief = stitch.summary(found)
        kinds = brief.pop("vias_by_kind")                    # trên board ngoài chỉ tách được "đứng cạnh một pad GND dán" với "không cạnh pad nào": ý đồ của người vẽ thì không biết
        brief["vias_beside_pad"], brief["vias_elsewhere"] = kinds["pad"], kinds["fence"] + kinds["stitch"]
        left, top, right, bottom = board.outline or (0.0, 0.0, 0.0, 0.0)
        area = (right - left) * (bottom - top) / 100.0
        name = source["repo"].rsplit("github.com/", 1)[1].replace("/", "__")
        boards[name] = {"repo": source["repo"], "commit": source["commit"], "pcb": source["pcb"], "pcb_sha256": source["pcb_sha256"], "area_cm2": round(area, 2),
                        **brief, "vias_per_cm2": round(brief["vias"] / area, 2) if area else None,
                        "bare_pct": round(100.0 * brief["bare_mm2"] / brief["able_mm2"], 1) if brief["able_mm2"] else None,
                        "fence_kept_pct": round(100.0 * brief["fence_kept_mm"] / brief["fence_sides_mm"], 1) if brief["fence_sides_mm"] else None,
                        "fence_nets_named": sorted(names)}
    items = list(boards.values())

    def span(key):
        values = sorted(item[key] for item in items if item[key] is not None)
        return {"min": values[0], "median": values[len(values) // 2] if len(values) % 2 else round((values[len(values) // 2 - 1] + values[len(values) // 2]) / 2, 2),
                "max": values[-1]} if values else None

    by_vias = {}
    for item in items:
        for count, pads in item["pads_by_vias"].items():
            label = count if int(count) <= limits["pad_vias_max"] else f"{limits['pad_vias_max'] + 1}+"
            by_vias[label] = by_vias.get(label, 0) + pads
    area = sum(item["area_cm2"] for item in items)
    sides, kept = sum(item["fence_sides_mm"] for item in items), sum(item["fence_kept_mm"] for item in items)
    able, bare = sum(item["able_mm2"] for item in items), sum(item["bare_mm2"] for item in items)
    total = {"boards": len(items), "area_cm2": round(area, 1), "vias": sum(item["vias"] for item in items), "through": sum(item["through"] for item in items),
             "ties": sum(item["ties"] for item in items), "vias_beside_pad": sum(item["vias_beside_pad"] for item in items), "vias_elsewhere": sum(item["vias_elsewhere"] for item in items),
             "vias_per_cm2_all": round(sum(item["vias"] for item in items) / area, 2) if area else None,
             "vias_per_cm2": span("vias_per_cm2"), "ties_per_cm2": span("per_cm2"),
             "pads": sum(item["pads"] for item in items), "pads_by_vias": dict(sorted(by_vias.items())), "pads_over": sum(item["pads_over"] for item in items),
             "boards_with_pads_over": sum(1 for item in items if item["pads_over"]),
             "close_pairs": sum(item["close_pairs"] for item in items), "boards_with_close_pairs": sum(1 for item in items if item["close_pairs"]),
             "whole_beyond_pct": span("whole_beyond_pct"), "whole_max_mm": span("whole_max_mm"),
             "fence_sides_mm": round(sides, 1), "fence_kept_mm": round(kept, 1), "fence_kept_pct": round(100.0 * kept / sides, 1) if sides else None, "fence_kept_pct_boards": span("fence_kept_pct"),
             "fence_able_mm": round(sum(item["fence_able_mm"] for item in items), 1), "fence_open_mm": round(sum(item["fence_open_mm"] for item in items), 1),
             "fence_open_runs": sum(item["fence_open_runs"] for item in items),
             "boards_with_able": sum(1 for item in items if item["able_mm2"]), "able_mm2": round(able, 1), "bare_mm2": round(bare, 1), "bare_pct": round(100.0 * bare / able, 1) if able else None}
    return {"_note": ("Via GND trên board bên ngoài, đo bằng refkit/stitch.py (survey) với đúng thông số stitch_house của refkit/limits.json. 'vias': via trên net GND; 'through': chân xuyên lỗ GND; "
                      "'ties' = cả hai (mọi chỗ nối hai lớp đất); 'per_cm2' là ties trên diện tích hình chữ nhật bao board. 'vias_beside_pad': via GND đứng trong ground_house.tie_max_mm quanh mép một pad GND dán; "
                      "'vias_elsewhere': via GND không đứng cạnh pad GND dán nào (via khâu, via chắn, via tản nhiệt, via đổi lớp của một track GND: file board không ghi ý đồ). 'pads_by_vias': mỗi pad GND dán có mấy via GND trong "
                      "ground_house.tie_max_mm quanh mép pad ('3' / '3+' là từ ba trở lên). 'close_pairs': cặp via GND cách nhau dưới spacing_mm mà không cùng đứng cạnh một pad. "
                      "'whole_*': từ mọi điểm của hình chữ nhật bao board tới chỗ nối đất gần nhất, không xét chỗ đó có đặt được via hay không; 'whole_beyond_pct' là phần diện tích "
                      "xa hơn reach_mm. 'fence_*': dọc hai bên mọi track của net nguồn (theo tên) và cặp vi sai, bao nhiêu mm có một chỗ nối đất cùng bên trong fence_reach_mm (kept), "
                      "bao nhiêu mm đặt được một via chắn theo phép tính khe hở của nhánh này (able) và trong đó bao nhiêu mm không có (open). 'able_mm2', 'bare_mm2': chỗ đặt được via khâu "
                      "theo phép tính của nhánh này và phần trong đó xa mọi chỗ nối đất hơn reach_mm; phép tính đòi zone GND ở CẢ hai lớp ngoài, nên bằng 0 trên board 4 lớp có mặt đất ở "
                      "lớp trong hoặc board không đổ đồng ('boards_with_able' là số board đo được). "
                      "Dùng để biết quy ước via khâu của bộ thiết kế tham chiếu dày hơn thông lệ bao nhiêu; KHÔNG dùng để đặt ngưỡng chấm điểm."),
            "tool": "refkit/stitch.py", "limits": {key: value for key, value in limits.items() if key != "evidence"}, "total": total, "boards": boards}


def pair_evidence(fetched, saved=None, cli=None):
    """fetched -> nội dung evidence/external/pairs.json: mọi cặp vi sai của từng board, đo bằng refkit/diffpair.py.

    Trả về (nội dung, danh sách chỗ phép đo Python khác con số DRC của KiCad ghi kèm).
    """
    boards, wrong = {}, []
    for source, pcb in fetched:
        name = source["repo"].rsplit("github.com/", 1)[1].replace("/", "__")
        made = diffpair.record(pcb, source.get("pairs", []), kicad=bool(cli), cli=cli)
        if not made["pairs"]:
            continue
        before = ((saved or {}).get("boards", {}).get(name) or {})
        kept = {tuple(item["nets"]): item.get("kicad") for item in before.get("pairs", [])} if before.get("pcb_sha256") == made["pcb_sha256"] else {}
        pairs, segments = [], model.Board(pcb).segments
        for item in made["pairs"]:
            said = item.get("kicad") or kept.get(tuple(item["nets"]))
            wide = {}
            for section in item["sections"]:
                if section["gap_mm"] > item["tight_gap_max_mm"] + diffpair.DRC_EPSILON_NM / 1e6:
                    key = f"{section['gap_mm']:.2f}"
                    wide[key] = wide.get(key, 0.0) + section["len_mm"]
            tracks = [segment for segment in segments if segment["net"] in item["nets"]]
            entry = {**{key: item[key] for key in PAIR_KEYS}, "width_mm": sorted({segment["w"] for segment in tracks}),
                     "layers": sorted({segment["layer"] for segment in tracks}), "parallel_but_wide_mm": {gap: round(length, 2) for gap, length in sorted(wide.items(), key=lambda pair: float(pair[0])) if round(length, 2)}}
            if said:
                entry["kicad"] = said
                wrong += [f"{name} {'/'.join(item['nets'])}: {text}" for text in diffpair.disagreements({**item, "kicad": said})]
            pairs.append(entry)
        boards[name] = {"repo": source["repo"], "commit": source["commit"], "pcb": source["pcb"], "pcb_sha256": source["pcb_sha256"], "pairs": pairs}
        version = made.get("kicad_cli_version") or before.get("kicad_cli_version")
        if version and any("kicad" in item for item in pairs):
            boards[name]["kicad_cli_version"] = version
    note = ("Cặp vi sai trên các board tham chiếu ngoài của sources.json (python -m refkit.diffpair <board.kicad_pcb> [--pair P N] [--kicad]). "
            "'tight_mm' là chiều dài hai net chạy song song với khe đồng-đồng <= tight_gap_max_mm theo phép đo của DRC KiCad, viết lại bằng Python thuần; "
            "'total_mm' = max(dài P, dài N); 'parallel_but_wide_mm' = {khe: chiều dài} của các đoạn song song xa hơn ngưỡng đó. "
            "'kicad' (nếu có) là con số chính KiCad in ra khi chạy `kicad-cli pcb drc` với luật dò khe 0..tight_gap_max_mm trên cùng file: "
            "uncoupled_mm của hai phía phải bằng nhau. Cặp có kicad_recognises = false mang tên net KiCad không coi là cặp vi sai "
            "(RS-485 A/B), khai trong sources.json mục 'pairs'; KiCad không đo được chúng.")
    return {"_note": note, "tool": "refkit/diffpair.py", "tight_gap_max_mm": diffpair.TIGHT_GAP_MM, "boards": boards}, wrong


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", default=os.path.join(ROOT, "ext"), help="thư mục tạm chứa các repo tải về (không commit)")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--kicad-cli", help="đo thêm cặp vi sai bằng DRC của KiCad và ghi vào pairs.json")
    args = parser.parse_args()
    with open(os.path.join(EVIDENCE, "sources.json"), encoding="utf-8") as handle:
        sources = json.load(handle)["sources"]
    failed, fetched, measured = [], [], []
    for source in sources:
        pcb = fetch(source, args.dir)
        fetched.append((source, pcb))
        result = measure_ref.measure(pcb, links=[tuple(item.split(":")) for item in source["links"]])
        measured.append(result)
        target = os.path.join(EVIDENCE, source["measure"])
        same_file = result["sha256"] == source["pcb_sha256"]
        if args.check:
            with open(target, encoding="utf-8") as handle:
                same_numbers = json.load(handle) == json.loads(json.dumps(result))
        else:
            same_numbers = True
            with open(target, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
        print(f"{'ok  ' if same_file and same_numbers else 'KHÁC'} {source['repo']} @ {source['commit'][:12]}  sha256 {'khớp' if same_file else 'KHÔNG khớp'}")
        if not (same_file and same_numbers):
            failed.append(source["repo"])
    shapes = geometry_evidence(fetched)
    target = os.path.join(EVIDENCE, "geometry.json")
    if args.check:
        with open(target, encoding="utf-8") as handle:
            same_shapes = json.load(handle) == json.loads(json.dumps(shapes))
    else:
        same_shapes = True
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(shapes, indent=1, ensure_ascii=False) + "\n")
    print(f"{'ok  ' if same_shapes else 'KHÁC'} geometry.json: {shapes['total']['segments']} đoạn trên {shapes['total']['boards']} board, {shapes['total']['findings']}")
    if not same_shapes:
        failed.append("geometry.json")
    target = os.path.join(EVIDENCE, "pairs.json")
    saved = None
    if os.path.exists(target):
        with open(target, encoding="utf-8") as handle:
            saved = json.load(handle)
    pairs, wrong = pair_evidence(fetched, saved, None if args.check else args.kicad_cli)
    same_pairs = True
    if args.check:
        same_pairs = saved == json.loads(json.dumps(pairs))
    else:
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(pairs, indent=1, ensure_ascii=False) + "\n")
    count = sum(len(item["pairs"]) for item in pairs["boards"].values())
    asked = sum(1 for item in pairs["boards"].values() for pair in item["pairs"] if "kicad" in pair)
    print(f"{'ok  ' if same_pairs and not wrong else 'KHÁC'} pairs.json: {count} cặp trên {len(pairs['boards'])} board; {asked} cặp có số đo của DRC KiCad, {len(wrong)} chỗ không khớp")
    for text in wrong:
        print("     " + text)
    if not same_pairs or wrong:
        failed.append("pairs.json")
    tied = ground_evidence(fetched)
    target = os.path.join(EVIDENCE, "ground.json")
    if args.check:
        with open(target, encoding="utf-8") as handle:
            same_ground = json.load(handle) == json.loads(json.dumps(tied))
    else:
        same_ground = True
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(tied, indent=1, ensure_ascii=False) + "\n")
    total = tied["total"]
    print(f"{'ok  ' if same_ground else 'KHÁC'} ground.json: {total['smd_ground_pads']} pad GND dán trên {total['boards']} board; {total['on_pour']} nằm trên vùng đổ đồng, "
          f"{total['on_pour_with_track']} trong số đó vẫn có track; {total['pour_only']} pad chỉ nối bằng vùng đổ đồng")
    if not same_ground:
        failed.append("ground.json")
    ordered = flow_evidence(fetched, measured)
    target = os.path.join(EVIDENCE, "flow.json")
    if args.check:
        with open(target, encoding="utf-8") as handle:
            same_flow = json.load(handle) == json.loads(json.dumps(ordered))
    else:
        same_flow = True
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(ordered, indent=1, ensure_ascii=False) + "\n")
    total = ordered["total"]
    print(f"{'ok  ' if same_flow else 'KHÁC'} flow.json: {total['pairs']} cặp tụ decoupling - chân nguồn IC trên {total['boards_with_pairs']} board; {total['routed_by_track']} cặp đi bằng track: "
          f"{total['in_line']} cặp pad tụ chặn mọi đường tới chân ({total['in_line_pct']} %), {total['bypassed']} cặp có đường không qua pad tụ; {total['pour'] + total['cap_on_pour']} cặp cấp qua vùng đổ đồng")
    if not same_flow:
        failed.append("flow.json")
    spare = room_evidence(fetched)
    target = os.path.join(EVIDENCE, "room.json")
    if args.check:
        with open(target, encoding="utf-8") as handle:
            same_room = json.load(handle) == json.loads(json.dumps(spare))
    else:
        same_room = True
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(spare, indent=1, ensure_ascii=False) + "\n")
    total = spare["total"]
    print(f"{'ok  ' if same_room else 'KHÁC'} room.json: {total['squeezed_mm']} / {total['judged_mm']} mm track bị ép ({total['squeezed_pct']} %; từng board {total['squeezed_pct_min']}-{total['squeezed_pct_max']} %) "
          f"trên {total['boards']} board; cặp vi sai đang đi cặp: {total['pair_near_mm']} / {total['pair_coupled_mm']} mm có đồng khác net trong tầm ({total['pair_near_pct']} %); "
          f"trong vùng thoát: {total['near_mm']} / {total['near_judged_mm']} mm bị chèn ({total['near_pct']} %; từng board {total['near_pct_min']}-{total['near_pct_max']} %), {total['near_runs']} đoạn")
    if not same_room:
        failed.append("room.json")
    sewn = stitch_evidence(fetched)
    target = os.path.join(EVIDENCE, "stitch.json")
    if args.check:
        with open(target, encoding="utf-8") as handle:
            same_stitch = json.load(handle) == json.loads(json.dumps(sewn))
    else:
        same_stitch = True
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(sewn, indent=1, ensure_ascii=False) + "\n")
    total = sewn["total"]
    print(f"{'ok  ' if same_stitch else 'KHÁC'} stitch.json: {total['vias']} via GND ({total['vias_beside_pad']} cạnh pad GND dán, {total['vias_elsewhere']} không cạnh pad nào) + {total['through']} chân xuyên lỗ GND trên {total['boards']} board "
          f"({total['vias_per_cm2']['min']}-{total['vias_per_cm2']['max']} via/cm², giữa {total['vias_per_cm2']['median']}); pad GND dán theo số via cạnh nó: {total['pads_by_vias']}; "
          f"{total['close_pairs']} cặp via GND dồn cụm trên {total['boards_with_close_pairs']} board; phần board xa mọi chỗ nối đất hơn {sewn['limits']['reach_mm']} mm: "
          f"{total['whole_beyond_pct']['min']}-{total['whole_beyond_pct']['max']} % (giữa {total['whole_beyond_pct']['median']} %); dọc track nguồn và cặp vi sai: "
          f"{total['fence_kept_mm']} / {total['fence_sides_mm']} mm có chỗ nối đất cùng bên trong {sewn['limits']['fence_reach_mm']} mm ({total['fence_kept_pct']} %)")
    if not same_stitch:
        failed.append("stitch.json")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
