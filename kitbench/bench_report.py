r"""REPORT.md and summary.json of a run of the kit benchmark, from its results.jsonl.

  python -I -B -X utf8 kitbench\bench_report.py <run dir> [--copy-to FILE] [--final] [--check]

It only reads the run; it can be run at any time, also while the run goes on. The report is made from the files
of the run alone (results.jsonl, state.json, status.json), so the same files always give the same report.
--check writes nothing: it fails when REPORT.md or summary.json in the folder are not what the results give.
"""
import argparse
import datetime
import json
import statistics
import sys
from pathlib import Path

BENCH = Path(__file__).resolve().parent
INPUTS = BENCH / "inputs"
FIRST = 6                    # the seeds the kit tries by default
VARIANTS = {"h": "logic viết tay", "r": "nút bấm, còi không ép sát cạnh"}      # what the letter after a topology means
ORDERS = 6                   # orders of the nets the judge tries


def read_lines(path):
    entries = []
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                entries.append(json.loads(line))
            except ValueError:
                pass
    return entries


def seed_faults(entry):
    """Why a placement of the kit does not count: [] when it does."""
    kit, judge = entry["kit"], entry["judge"]
    faults = []
    if kit["unplaced"]:
        faults.append("chưa đặt hết")
    if kit["overlaps"]:
        faults.append("chồng courtyard")
    if kit["offBoard"]:
        faults.append("ngoài board")
    if judge["open"]:
        faults.append("còn nối hở")
    if judge["errors"]:
        faults.append("DRC lỗi")
    if judge["unconnected"] and not judge["open"]:
        faults.append("GND hở")
    return faults


def judge_key(entry):
    judge = entry["judge"]
    return (bool(seed_faults(entry)), judge["open"], judge["vias"], judge["backMm"], judge["trackMm"], entry.get("seed", 0))


def reference_ok(entry):
    judge = entry["judge"]
    return not (judge["open"] or judge["errors"] or judge["unconnected"])


def ranks(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    result, i = [0.0] * len(values), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            result[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return result


def spearman(xs, ys):
    """Rank correlation; None when one of the two does not vary or there are too few points."""
    if len(xs) < 8 or len(set(xs)) < 2 or len(set(ys)) < 2:
        return None
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    top = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    bottom = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return round(top / bottom, 2) if bottom else None


def best_by_order(tries):
    """Per order of the nets, the fewest vias of a try that laid everything (None when no try of it did)."""
    found = {}
    for order, _, left_open, vias, _ in tries:
        if left_open == 0:
            found[order] = vias if order not in found or found[order] is None else min(found[order], vias)
        else:
            found.setdefault(order, None)
    return found


def show(value, digits=None):
    if value is None:
        return "–"
    if digits is not None and isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def mean(values):
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 2) if values else None


def build(run_dir, final):
    state = json.loads((run_dir / "state.json").read_text(encoding="utf-8")) if (run_dir / "state.json").is_file() else {}
    status = json.loads((run_dir / "status.json").read_text(encoding="utf-8")) if (run_dir / "status.json").is_file() else {}
    facts = {item["id"]: item for item in json.loads((INPUTS / "inputs.json").read_text(encoding="utf-8"))}
    references, setups, seeds, failed = {}, {}, {}, []
    for entry in read_lines(run_dir / "results.jsonl"):
        if not entry.get("ok"):
            failed.append(entry)
        elif entry["kind"] == "reference":
            references[entry["case"]] = entry
        elif entry["kind"] == "setup":
            setups[entry["case"]] = entry
        elif entry["kind"] == "seed":
            seeds.setdefault(entry["case"], {})[entry["seed"]] = entry

    cases = sorted(set(setups) | set(seeds) | set(references), key=lambda name: (name[:3], name))
    rows, noise = [], {1: [], 2: [], 4: []}
    for case in cases:
        topology = case[:3]
        fact = facts.get(topology, {})
        reference = references.get(topology)
        mine = seeds.get(case, {})
        entries = [mine[number] for number in sorted(mine)]
        good = [entry for entry in entries if not seed_faults(entry)]
        first = [entry for entry in entries if entry["seed"] < FIRST]
        chosen = min(first, key=lambda entry: (entry["kit"]["score"], entry["seed"])) if first else None
        judged = min(first, key=judge_key) if first else None
        best = min(entries, key=judge_key) if entries else None
        kit_best = min(entries, key=lambda entry: (entry["kit"]["score"], entry["seed"])) if entries else None
        why = {}
        for entry in entries:
            for fault in seed_faults(entry):
                why[fault] = why.get(fault, 0) + 1
        open_nets = {}
        for entry in entries:
            for net in entry["judge"]["openNets"]:
                open_nets[net] = open_nets.get(net, 0) + 1
        lost = {}
        for entry in entries:
            for check, amount in ((entry.get("refkit") or {}).get("placementLost") or {}).items():
                lost[check] = lost.get(check, 0.0) + amount
        reached = None                     # the first seed from which the best so far is no worse than the hand placement
        if reference and reference_ok(reference):
            for entry in entries:
                if not seed_faults(entry) and entry["judge"]["vias"] <= reference["judge"]["vias"]:
                    reached = entry["seed"]
                    break
        sound = good + ([reference] if reference and case == topology and reference_ok(reference) else [])
        for entry in sound:                # only placements that stand: on the others the via count means nothing
            by_order = best_by_order(entry["judge"]["tries"])
            if len(by_order) < ORDERS:     # stopped early: nothing to gain from more orders
                continue
            names = list(by_order)
            full = [by_order[name] for name in names if by_order[name] is not None]
            if not full:
                continue
            for count in noise:
                part = [by_order[name] for name in names[:count] if by_order[name] is not None]
                noise[count].append((min(part) - min(full)) if part else None)

        def brief(entry):
            if entry is None:
                return None
            return {"seed": entry.get("seed"), "ok": not seed_faults(entry), "faults": seed_faults(entry),
                    "vias": entry["judge"]["vias"], "backMm": entry["judge"]["backMm"], "trackMm": entry["judge"]["trackMm"],
                    "open": entry["judge"]["open"], "kitScore": entry["kit"]["score"],
                    "placement": (entry.get("refkit") or {}).get("placement")}

        rows.append({
            "case": case, "topology": topology, "variant": case != topology, "parts": fact.get("footprints"),
            "connections": fact.get("connections"), "handRouted": fact.get("reference"),
            "reference": None if reference is None else {
                "ok": reference_ok(reference), "vias": reference["judge"]["vias"], "backMm": reference["judge"]["backMm"],
                "trackMm": reference["judge"]["trackMm"], "open": reference["judge"]["open"],
                "errors": reference["judge"]["errors"], "unconnected": reference["judge"]["unconnected"],
                "placement": (reference.get("refkit") or {}).get("placement")},
            "seeds": len(entries), "valid": len(good), "why": why, "openNets": open_nets,
            "chosen": brief(chosen), "judged": brief(judged), "best": brief(best), "kitBest": brief(kit_best),
            "medianVias": statistics.median([entry["judge"]["vias"] for entry in good]) if good else None,
            "spreadVias": [min(entry["judge"]["vias"] for entry in good), max(entry["judge"]["vias"] for entry in good)] if good else None,
            "medianPlacement": statistics.median([entry["refkit"]["placement"] for entry in entries if entry.get("refkit")])
            if any(entry.get("refkit") for entry in entries) else None,
            "rhoScore": spearman([entry["kit"]["score"] for entry in good], [entry["judge"]["vias"] for entry in good]),
            "rhoCrossings": spearman([entry["kit"]["crossings"] for entry in good], [entry["judge"]["vias"] for entry in good]),
            "rhoRefkit": spearman([entry["refkit"]["placement"] for entry in good if entry.get("refkit")],
                                  [entry["judge"]["vias"] for entry in good if entry.get("refkit")]),
            "reachedAtSeed": reached, "placementLost": {check: round(amount / max(1, len(entries)), 1) for check, amount in lost.items()},
            "setup": case in setups,
            "seconds": mean([sum(entry["seconds"].values()) for entry in entries])})
    final = bool(final) or str(status.get("phase", "")).startswith("ended")        # the run itself says when it has ended
    summary = {"state": state, "status": status, "final": final, "written": status.get("now") or state.get("startedText"),
               "rows": rows, "failed": failed[-200:], "failedCount": len(failed),
               "noise": {str(count): {"placements": len([v for v in values if v is not None]),
                                      "worseShare": round(sum(1 for v in values if v) / max(1, len([v for v in values if v is not None])), 3),
                                      "meanExtraVias": mean(values)} for count, values in noise.items()}}
    return summary


def verdict(row, pick):
    reference = row["reference"]
    if pick is None:
        return "chưa có"
    if not pick["ok"]:
        return "không hợp lệ"
    if reference is None or not reference["ok"]:
        return "–"
    gap = pick["vias"] - reference["vias"]
    return "bằng tay" if gap == 0 else (f"hơn tay {-gap}" if gap < 0 else f"kém tay {gap}")


def cell(pick):
    if pick is None:
        return "–"
    if not pick["ok"]:
        return f"✗ ({', '.join(pick['faults'])})"
    return f"{pick['vias']} · {pick['backMm']:.1f}"


def markdown(summary):
    state, status, rows = summary["state"], summary["status"], summary["rows"]
    base = [row for row in rows if not row["variant"]]
    done_seeds = sum(row["seeds"] for row in rows)
    valid_seeds = sum(row["valid"] for row in rows)
    try:
        clock = "%Y-%m-%d %H:%M:%S"
        elapsed = (datetime.datetime.strptime(summary["written"], clock)
                   - datetime.datetime.strptime(state["startedText"], clock)).total_seconds() / 3600
    except (KeyError, TypeError, ValueError):
        elapsed = 0.0
    lines = ["# Kit xếp linh kiện, trọng tài đi dây chấm từng placement", ""]
    phase = status.get("phase", "?")
    lines += [f"Số liệu tới {summary['written']} · bắt đầu {state.get('startedText', '?')} · hết giờ {state.get('deadlineText', '?')} · "
              f"{'ĐÃ KẾT THÚC' if summary['final'] else 'đang chạy'} (giai đoạn: {phase}; đã chạy {elapsed:.1f} h)", ""]
    if state.get("kit") or state.get("repository"):
        lines += [f"Đo với: {state.get('kit', '?')} · {state.get('repository', '?')}", ""]
    lines += ["## Cách đọc", "",
              "- **Trọng tài** (`pipeline/trial_route.py` của pcb-agent-kit) là một bộ tìm đường ngắn nhất đơn giản, giống hệt nhau cho mọi placement: lưới 0.1 mm, hai lớp, "
              "GND không đi dây (một via cạnh mỗi pad GND dán, còn lại là zone). Kết quả đi dây lần lượt phụ thuộc thứ tự net, nên nó thử 6 thứ tự, "
              "mỗi thứ tự tối đa 4 lượt (net bị kẹt hoặc phải dùng via được đi trước ở lượt sau) và lấy lần tốt nhất; rồi KiCad đổ đồng và chạy DRC. "
              "Nó là thước đo, không phải bản đi dây để dùng.",
              "- **Tay** = placement của thiết kế tham chiếu (đặt tay), bỏ hết dây rồi cho trọng tài đi lại. "
              "**Kit chọn** = seed có điểm kit thấp nhất trong 6 seed đầu (cách kit chọn khi không có `--judge`). "
              "**Trọng tài chọn** = cũng 6 seed đó nhưng chọn theo trọng tài (cách kit chọn với `--judge`). "
              "**Tốt nhất** = chọn theo trọng tài trên mọi seed đã chạy.",
              "- Mỗi ô ghi `via · mm đi ở B.Cu`. Via ở đây là via tín hiệu/nguồn, không tính via GND cạnh pad. "
              "Cột «Tay đặt, tay đi dây» là bản tham chiếu đã đi dây tay trong repo; mọi cột khác do cùng một trọng tài đi.",
              "- Bài có chữ sau số là cùng board với logic khác: `h` = logic viết tay (`inputs/T50h_logic.json`); "
              "`r` = tự thêm khi 6 seed đầu của bài gốc đều hỏng, bỏ gợi ý «sát cạnh» của dataset cho nút bấm và còi.",
              "- **Hợp lệ** = đặt đủ linh kiện, không chồng courtyard, không ra ngoài board, trọng tài nối hết, DRC KiCad 0 lỗi, không còn chỗ hở.", ""]

    comparable = [row for row in base if row["reference"] and row["reference"]["ok"] and row["chosen"] and row["judged"] and row["best"]
                  and row["chosen"]["ok"] and row["judged"]["ok"] and row["best"]["ok"]]
    with_seeds = [row for row in base if row["seeds"]]
    lines += ["## Tóm tắt", ""]
    lines.append(f"- Đã chấm **{done_seeds}** placement của kit trên {len([r for r in rows if r['seeds']])} bài "
                 f"(mỗi bài {min((r['seeds'] for r in rows if r['setup']), default=0)}–{max((r['seeds'] for r in rows), default=0)} seed) "
                 f"và {len([r for r in base if r['reference']])} placement tay. Hợp lệ: {valid_seeds}/{done_seeds} "
                 f"({100 * valid_seeds / max(1, done_seeds):.0f} %). Lỗi công cụ: {summary['failedCount']}.")
    if comparable:
        total = {name: sum(row[name]["vias"] for row in comparable) for name in ("reference", "chosen", "judged", "best")}
        back = {name: sum(row[name]["backMm"] for row in comparable) for name in ("reference", "chosen", "judged", "best")}
        lines.append(f"- Tổng via trên {len(comparable)} bài so sánh được (cả bốn cột đều hợp lệ): tay **{total['reference']}** · "
                     f"kit chọn **{total['chosen']}** · trọng tài chọn trong 6 seed **{total['judged']}** · tốt nhất mọi seed **{total['best']}**. "
                     f"Tổng mm ở B.Cu: {back['reference']:.0f} · {back['chosen']:.0f} · {back['judged']:.0f} · {back['best']:.0f}.")
    if with_seeds:
        def no_worse(name):
            return sum(1 for row in with_seeds if row[name] and row[name]["ok"] and row["reference"] and row["reference"]["ok"]
                       and row[name]["vias"] <= row["reference"]["vias"])
        lines.append(f"- Số bài kit không kém placement tay (via ≤ tay): kit chọn {no_worse('chosen')}/{len(with_seeds)} · "
                     f"trọng tài chọn trong 6 seed {no_worse('judged')}/{len(with_seeds)} · tốt nhất mọi seed {no_worse('best')}/{len(with_seeds)}.")
        broken = [row["case"] for row in with_seeds if row["chosen"] and not row["chosen"]["ok"]]
        lines.append(f"- Bài mà seed kit tự chọn không hợp lệ: {len(broken)}" + (f" ({', '.join(broken)})" if broken else "") + ".")
    rho = [row["rhoScore"] for row in base if row["rhoScore"] is not None]
    rho_cross = [row["rhoCrossings"] for row in base if row["rhoCrossings"] is not None]
    rho_refkit = [row["rhoRefkit"] for row in base if row["rhoRefkit"] is not None]
    if rho:
        lines.append(f"- Điểm của kit có báo trước số via không (tương quan hạng Spearman giữa điểm kit và via của trọng tài, trên các seed hợp lệ; "
                     f"1 = báo đúng, 0 = không liên quan): trung bình **{sum(rho) / len(rho):.2f}** trên {len(rho)} bài có số via thay đổi theo seed "
                     f"(số bài ρ ≥ 0.5: {sum(1 for v in rho if v >= 0.5)}; ρ ≤ 0.1: {sum(1 for v in rho if v <= 0.1)}). "
                     f"Riêng số giao cắt ratsnest của kit: {show(mean(rho_cross))}; điểm bố trí refkit: {show(mean(rho_refkit))} (âm là đúng chiều).")
    noise = summary["noise"]
    if noise["1"]["placements"]:
        lines.append(f"- Độ nhiễu của chính trọng tài (trên {noise['1']['placements']} placement hợp lệ phải thử đủ 6 thứ tự net): nếu chỉ thử 1 thứ tự thì "
                     f"{100 * noise['1']['worseShare']:.0f} % số placement bị tính thừa via (trung bình thừa {show(noise['1']['meanExtraVias'])}); "
                     f"2 thứ tự: {100 * noise['2']['worseShare']:.0f} % (thừa {show(noise['2']['meanExtraVias'])}); "
                     f"4 thứ tự: {100 * noise['4']['worseShare']:.0f} % (thừa {show(noise['4']['meanExtraVias'])}). "
                     "Chênh nhau 1–2 via giữa hai placement vì vậy chưa nói được gì chắc.")
    lines.append("")

    lines += ["## Via theo từng bài", "",
              "| Bài | LK | Nối | Tay đặt, tay đi dây | Tay đặt, trọng tài đi | Kit chọn | Trọng tài chọn /6 | Tốt nhất (seed) | Trung vị · min–max | Hợp lệ | Tốt nhất so với tay |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        hand = row["handRouted"] or {}
        reference = row["reference"]
        ref_cell = "–" if reference is None else (f"{reference['vias']} · {reference['backMm']:.1f}" if reference["ok"] else
                                                  f"✗ (hở {reference['open']}, lỗi {reference['errors']}, GND hở {reference['unconnected']})")
        best = row["best"]
        best_cell = "–" if best is None else f"{cell(best)} (#{best['seed']})"
        spread = "–" if row["medianVias"] is None else f"{row['medianVias']:g} · {row['spreadVias'][0]}–{row['spreadVias'][1]}"
        label = f" ({VARIANTS.get(row['case'][3:], 'biến thể')})" if row["variant"] else ""
        lines.append(f"| {row['case']}{label} | {show(row['parts'])} | {show(row['connections'])} | "
                     f"{show(hand.get('vias'))} · {show(hand.get('trackOnBackMm'))} | {ref_cell} | {cell(row['chosen'])} | {cell(row['judged'])} | "
                     f"{best_cell} | {spread} | {row['valid']}/{row['seeds']} | {verdict(row, best)} |")
    lines.append("")

    lines += ["## Bố trí theo refkit, và điểm kit có đoán được via không", "",
              "Điểm bố trí refkit 0–100 (vệ tinh sát chân đích, connector sát cạnh, giao cắt, mật độ). ρ: tương quan hạng với số via của trọng tài.", "",
              "| Bài | refkit bố trí: tay | kit chọn | tốt nhất | trung vị | ρ điểm kit | ρ giao cắt | ρ refkit | Seed đầu tiên đạt mức tay | Trừ điểm bố trí nhiều nhất (trung bình/seed) | s/seed |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for row in rows:
        reference = row["reference"] or {}
        lost = sorted(row["placementLost"].items(), key=lambda item: -item[1])[:2]
        lines.append(f"| {row['case']} | {show(reference.get('placement'))} | {show((row['chosen'] or {}).get('placement'))} | "
                     f"{show((row['best'] or {}).get('placement'))} | {show(row['medianPlacement'])} | {show(row['rhoScore'])} | "
                     f"{show(row['rhoCrossings'])} | {show(row['rhoRefkit'])} | {show(row['reachedAtSeed'])} | "
                     f"{', '.join(f'{check} {amount}' for check, amount in lost if amount) or '–'} | {show(row['seconds'], 0)} |")
    lines.append("")

    hard = []
    for row in rows:
        reference, best = row["reference"], row["best"]
        if not row["seeds"]:
            continue
        if best is None or not best["ok"]:
            hard.append((row, "không seed nào hợp lệ"))
        elif reference and reference["ok"] and best["vias"] - reference["vias"] >= 2:
            hard.append((row, f"seed tốt nhất vẫn kém placement tay {best['vias'] - reference['vias']} via"))
        elif row["valid"] < 0.5 * row["seeds"]:
            hard.append((row, f"chỉ {row['valid']}/{row['seeds']} seed hợp lệ"))
    lines += ["## Bài tool chưa tự làm tốt (cần quyết định tay hoặc sửa tool)", ""]
    if hard:
        lines += ["| Bài | Vì sao | Seed hỏng vì | Net hay bị hở |", "|---|---|---|---|"]
        for row, reason in hard:
            why = ", ".join(f"{name} {count}" for name, count in sorted(row["why"].items(), key=lambda item: -item[1])) or "–"
            nets = ", ".join(f"{name} {count}" for name, count in sorted(row["openNets"].items(), key=lambda item: -item[1])[:4]) or "–"
            lines.append(f"| {row['case']} | {reason} | {why} | {nets} |")
    else:
        lines.append("Chưa có bài nào rơi vào nhóm này.")
    lines.append("")

    not_set = [row["case"] for row in rows if not row["setup"]]
    lines += ["## Sự cố công cụ", ""]
    if summary["failedCount"] or not_set:
        by_stage = {}
        for entry in summary["failed"]:
            by_stage[entry.get("stage", "?")] = by_stage.get(entry.get("stage", "?"), 0) + 1
        lines.append(f"- {summary['failedCount']} lần hỏng, theo bước: " + (", ".join(f"{stage} {count}" for stage, count in sorted(by_stage.items())) or "–"))
        if not_set:
            lines.append(f"- Chưa chạy được pipeline của kit: {', '.join(not_set)}")
        for entry in summary["failed"][-12:]:
            name = f"{entry['case']} {entry['kind']}" + (f" {entry['seed']}" if "seed" in entry else "")
            lines.append(f"- {entry.get('at', '')} {name} [{entry.get('stage')}]: `{str(entry.get('error', ''))[:220]}`")
    else:
        lines.append("Không có.")
    lines.append("")

    lines += ["## Tệp trong thư mục này", "",
              "- `results.jsonl`: từng kết quả, mỗi dòng một placement (trường: xem `kitbench/README.md`)",
              "- `summary.json`: số liệu của báo cáo này, theo từng bài",
              "- `best/`: placement tốt nhất của từng bài (chỉ có trong thư mục kết quả đã lưu, tạo bằng `keep_results.py`)",
              "- trong một lần chạy đang dở còn có `progress.log`, `status.json`, `cases/<bài>/judge/seed<n>/` (board đã đặt và "
              "đã đi dây thử của 6 seed đầu và 5 seed tốt nhất), `reference/<bài>/`; dừng sớm bằng một tệp rỗng tên `STOP`", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir")
    parser.add_argument("--copy-to")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    run_dir = Path(args.run_dir).resolve()
    summary = build(run_dir, args.final)
    text = markdown(summary) + "\n"
    numbers = json.dumps(summary, ensure_ascii=False, indent=1) + "\n"
    if args.check:
        stale = [name for name, wanted in (("REPORT.md", text), ("summary.json", numbers))
                 if not (run_dir / name).is_file()
                 or (run_dir / name).read_text(encoding="utf-8").replace("\r\n", "\n") != wanted]
        if stale:
            sys.exit(f"{run_dir}: {', '.join(stale)} not what results.jsonl gives; run bench_report.py without --check")
        print(f"{run_dir.name}: REPORT.md and summary.json are what results.jsonl gives ({len(summary['rows'])} cases)")
        return
    for target, content in [(run_dir / "REPORT.md", text), (run_dir / "summary.json", numbers)] + \
            ([(Path(args.copy_to), text)] if args.copy_to else []):
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(target.name + ".tmp")
            with open(temporary, "w", encoding="utf-8", newline="\n") as stream:
                stream.write(content)
            temporary.replace(target)
        except OSError as error:           # a copy held open by another program: the next rewrite gets it
            print(f"could not write {target}: {error}", file=sys.stderr)
    print(f"report written: {len(summary['rows'])} cases")


if __name__ == "__main__":
    main()
