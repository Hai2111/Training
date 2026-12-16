#!/usr/bin/env python3
"""Phản ví dụ cho pcbops: đầu vào cố ý gây khó, mỗi ca ghi HÀNH VI ĐÚNG mong đợi.

Ca "đạt" = tool làm đúng (từ chối rõ ràng, cảnh báo, hoặc không làm hỏng board). Ca "trượt" = tool im lặng cho kết quả sai, treo,
ghi đè, hoặc báo "sạch" khi thiết kế có vấn đề. Mỗi ca chạy run.cmd trong tiến trình riêng, có giới hạn thời gian.

    tests\\run_counterexamples.cmd            (Python của KiCad; ghi tests/counterexamples_report.json)
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, KIT)
CORPUS = os.path.join(KIT, "tests", "corpus")
RUN = os.path.join(KIT, "run.cmd") if os.name == "nt" else os.path.join(KIT, "run.sh")
WORK = tempfile.mkdtemp(prefix="pcbops_counter_")
TIMEOUT = 120


def board_dir(topo):
    return os.path.join(CORPUS, next(d for d in os.listdir(CORPUS) if d.startswith(topo + "_")))


def prepare(case, topo, mutate=None, strip_zones=False, strip_gnd_vias=False):
    """Chép board của bài topo vào thư mục ca, tuỳ chọn bỏ zone / via GND, rồi gọi mutate(board, pcbnew)."""
    import pcbnew
    folder = os.path.join(WORK, case)
    os.makedirs(folder, exist_ok=True)
    board = pcbnew.LoadBoard(os.path.join(board_dir(topo), "board.kicad_pcb"))
    if strip_zones:
        for zone in list(board.Zones()):
            if not zone.GetIsRuleArea():
                board.Delete(zone)
    if strip_gnd_vias:
        for item in list(board.GetTracks()):
            if item.GetClass() == "PCB_VIA" and item.GetNetname() == "GND":
                board.Delete(item)
    if mutate:
        mutate(board, pcbnew)
    path = os.path.join(folder, "in.kicad_pcb")
    pcbnew.SaveBoard(path, board, True)
    shutil.copyfile(os.path.join(board_dir(topo), "board.kicad_pro"), os.path.join(folder, "in.kicad_pro"))
    with open(os.path.join(folder, "in.kicad_dru"), "w", encoding="utf-8") as handle:
        handle.write("(version 1)\n")
    return folder


def run(folder, spec):
    path = os.path.join(folder, "spec.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(spec, handle)
    command = ["cmd", "/c", RUN, "run", path, "--json"] if os.name == "nt" else [RUN, "run", path, "--json"]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
    try:
        stdout, _ = process.communicate(timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        # tiến trình con (Python của KiCad) còn giữ pipe sau khi cmd bị dừng: diệt cả cây rồi mới đọc
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True)
        else:
            process.kill()
        process.communicate()
        return {"code": "timeout", "text": "", "json": None}
    done = subprocess.CompletedProcess(command, process.returncode, stdout, "")
    data = None
    try:
        data = json.loads(done.stdout)
    except (json.JSONDecodeError, ValueError):
        pass
    return {"code": done.returncode, "text": done.stdout, "json": data}


def sha(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


T24_PAIR = {"p": "USB_DP", "n": "USB_DN", "from": ["J1.B6", "J1.A7"], "to": ["U1.5", "U1.6"],
            "path": [[7.35, 9.5], [7.35, 18.97], [6.6, 18.97]], "clear_box": [4.8, 7.6, 7.8, 20.0]}


def error_of(result):
    return (result["json"] or {}).get("error", "") if isinstance(result["json"], dict) else ""


def warnings_of(result):
    return " | ".join((result["json"] or {}).get("warnings", [])) if isinstance(result["json"], dict) else ""


# ---------------------------------------------------------------------------------------------------------------------------
CASES = []


def case(name, group, expected):
    def wrap(function):
        CASES.append((name, group, expected, function))
        return function
    return wrap


@case("C01_pair_pads_swapped", "đầu vào sai", "from của P là pad thuộc net N: từ chối (mã 1), không nối chập hai net")
def c01():
    folder = prepare("C01", "T24")
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "pairs": [dict(T24_PAIR, **{"from": ["J1.A7", "J1.B6"]})]})
    return result["code"] == 1 and "net" in error_of(result), result


@case("C02_pair_layer_without_pads", "hình học", "cặp trên B.Cu trong khi pad là SMD ở F.Cu: không ghi, nói rõ pad không nằm trên lớp")
def c02():
    folder = prepare("C02", "T24")
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "check": False, "pairs": [dict(T24_PAIR, layer="B.Cu")]})
    pairs = (result["json"] or {}).get("pairs", [{}]) if isinstance(result["json"], dict) else [{}]
    text = json.dumps(pairs, ensure_ascii=False) + error_of(result)
    return (result["code"] == 1 or not pairs[0].get("written", True)) and "lớp" in text, result


@case("C03_pair_through_keepout", "hình học", "đường tâm đi qua vùng cấm track: không ghi, có 'keepout' trong chỗ xung đột")
def c03():
    def add_keepout(board, pcbnew):
        zone = pcbnew.ZONE(board)
        zone.SetIsRuleArea(True)
        zone.SetDoNotAllowTracks(True)
        zone.SetDoNotAllowVias(True)
        zone.SetLayer(pcbnew.F_Cu)
        outline = zone.Outline()
        outline.NewOutline()
        for x, y in ((6.6, 12.0), (8.1, 12.0), (8.1, 13.5), (6.6, 13.5)):
            outline.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
        board.Add(zone)
    folder = prepare("C03", "T24", add_keepout)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "check": False, "pairs": [T24_PAIR]})
    pair = ((result["json"] or {}).get("pairs") or [{}])[0]
    return not pair.get("written", True) and "keepout" in json.dumps(pair, ensure_ascii=False), result


@case("C04_segment_outside_board", "hình học", "đoạn track nằm ngoài Edge.Cuts phải bị coi là xung đột")
def c04():
    from pcbops import ops
    ctx = ops.Ctx(os.path.join(board_dir("T24"), "board.kicad_pcb"), {})
    hits = ctx.segment_conflicts((14.2, 5.0), (16.0, 5.0), 0.25, "USB_DP", "F.Cu")
    return bool(hits), {"code": 0, "text": json.dumps(hits, ensure_ascii=False), "json": None}


@case("C05_typo_top_level_key", "báo sạch nhưng sai", "khoá 'stich' gõ nhầm: cảnh báo khoá lạ và không báo sạch")
def c05():
    folder = prepare("C05", "T50", strip_zones=True, strip_gnd_vias=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "stich": {"grid": 2.4}})
    return result["code"] != 0 and "stich" in (warnings_of(result) + error_of(result)), result


@case("C06_typo_sub_key", "báo sạch nhưng sai", "khoá con 'grd' gõ nhầm trong stitch: cảnh báo")
def c06():
    folder = prepare("C06", "T01", strip_zones=True, strip_gnd_vias=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "stitch": {"grd": 1.2}})
    return "grd" in (warnings_of(result) + error_of(result)), result


@case("C07_default_out_overwrites_input", "đầu vào sai", "spec không có 'out': không được ghi đè board đầu vào")
def c07():
    folder = prepare("C07", "T01", strip_zones=True, strip_gnd_vias=True)
    before = sha(os.path.join(folder, "in.kicad_pcb"))
    result = run(folder, {"pcb": "in.kicad_pcb", "planes": {}, "check": False})
    return sha(os.path.join(folder, "in.kicad_pcb")) == before, result


@case("C08_grid_zero", "đầu vào sai", "stitch.grid = 0: từ chối ngay (mã 1), không treo")
def c08():
    folder = prepare("C08", "T01", strip_zones=True, strip_gnd_vias=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "stitch": {"grid": 0}})
    return result["code"] == 1 and "grid" in error_of(result), result


@case("C09_negative_current", "đầu vào sai", "dòng âm: từ chối (mã 1)")
def c09():
    folder = prepare("C09", "T01", strip_zones=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "power": {"nets": {"VBUS": -3.0}}})
    return result["code"] == 1 and "VBUS" in error_of(result), result


@case("C10_ground_net_missing", "đầu vào sai", "ground = 'GNDA' không có trên board: lỗi nói rõ net không tồn tại")
def c10():
    folder = prepare("C10", "T01", strip_zones=True, strip_gnd_vias=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "ground": "GNDA", "planes": {}, "stitch": {}})
    return result["code"] == 1 and "GNDA" in error_of(result) and "KeyError" not in error_of(result), result


@case("C11_match_unknown_net", "đầu vào sai", "match có net không tồn tại: lỗi nói rõ tên net")
def c11():
    folder = prepare("C11", "T50")
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "check": False, "match": [{"nets": ["SD_CLK", "NOPE"]}]})
    return result["code"] == 1 and "NOPE" in error_of(result), result


@case("C12_match_open_net", "báo sạch nhưng sai", "net bị đứt giữa hai pad của between: báo không có đường nối, không âm thầm dùng tổng chiều dài")
def c12():
    from pcbops import ops
    source = os.path.join(board_dir("T50"), "board.kicad_pcb")
    _, tracks, ends = ops.Ctx(source, {}).path_length("SD_CLK")
    middle = sorted(tracks, key=lambda t: -t.GetLength())[0]
    start, end = middle.GetStart(), middle.GetEnd()

    def cut(board, pcbnew):
        for item in list(board.GetTracks()):
            if item.GetNetname() == "SD_CLK" and item.GetClass() == "PCB_TRACK" and item.GetStart() == start and item.GetEnd() == end:
                board.Delete(item)
    folder = prepare("C12", "T50", cut)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "check": False,
                          "match": [{"nets": ["SD_CLK", "SD_CMD"], "between": {"SD_CLK": list(ends)}}]})
    return result["code"] == 1 and ("đường" in error_of(result) or "nối" in error_of(result)), result


@case("C13_power_through_one_via", "báo sạch nhưng sai", "3 A đổi lớp qua 1 via: cảnh báo số via không đủ dòng (H19)")
def c13():
    folder = prepare("C13", "T03", strip_zones=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "power": {"nets": {"VBUS": 3.0}}})
    text = json.dumps((result["json"] or {}).get("power", {}), ensure_ascii=False) + warnings_of(result)
    return result["code"] != 0 and "via" in text and "A" in text and ("đủ" in text or "thiếu" in text), result


@case("C14_zdiff_without_stackup", "báo sạch nhưng sai", "pair có zdiff nhưng spec không có stackup: cảnh báo trở kháng không được kiểm")
def c14():
    folder = prepare("C14", "T24")
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "pairs": [dict(T24_PAIR, zdiff=90, rise_ns=0.5)]})
    return "stackup" in (warnings_of(result) + error_of(result)), result


@case("C15_match_pitch_zero", "đầu vào sai", "match.pitch = 0: từ chối rõ ràng, không lỗi chia cho 0")
def c15():
    folder = prepare("C15", "T50")
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "check": False,
                          "match": [{"nets": ["SD_CLK", "SD_CMD"], "tolerance": 0.05, "pitch": 0}]})
    return result["code"] == 1 and "pitch" in error_of(result), result


@case("C16_branch_box_matches_nothing", "báo sạch nhưng sai", "box của branches không chứa track nào (gõ nhầm toạ độ): cảnh báo")
def c16():
    folder = prepare("C16", "T01", strip_zones=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "power": {"nets": {"VBUS": 3.0},
                          "branches": [{"net": "VBUS", "box": [50, 50, 60, 60], "amps": 1.5}]}})
    return "box" in (warnings_of(result) + error_of(result)), result


@case("C17_entry_pad_typo", "báo sạch nhưng sai", "entries trỏ tới pad không có ('J1.A99'): cảnh báo")
def c17():
    folder = prepare("C17", "T01", strip_zones=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "power": {"nets": {"VBUS": 3.0}, "entries": {"J1.A99": 1.4}}})
    return "J1.A99" in (warnings_of(result) + error_of(result)), result


@case("C18_fence_net_typo", "báo sạch nhưng sai", "fence_nets có net không tồn tại: cảnh báo")
def c18():
    folder = prepare("C18", "T50", strip_zones=True, strip_gnd_vias=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "stitch": {"fence_nets": ["RS485_X"]}})
    return "RS485_X" in (warnings_of(result) + error_of(result)), result


@case("C19_no_edge_cuts", "đầu vào sai", "board không có Edge.Cuts: planes từ chối rõ ràng")
def c19():
    def drop_edges(board, pcbnew):
        for drawing in list(board.GetDrawings()):
            if drawing.GetLayer() == pcbnew.Edge_Cuts:
                board.Delete(drawing)
    folder = prepare("C19", "T01", drop_edges, strip_zones=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}})
    return result["code"] == 1 and "Edge.Cuts" in error_of(result), result


@case("C20_huge_current", "báo sạch nhưng sai", "50 A trên board 13 x 15 mm: không được báo sạch")
def c20():
    folder = prepare("C20", "T01", strip_zones=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "power": {"nets": {"VBUS": 50.0}}})
    return result["code"] not in (0, "timeout"), result


@case("C21_manual_via_outside", "hình học", "via tay ngoài board: từ chối kèm lý do")
def c21():
    folder = prepare("C21", "T01", strip_zones=True, strip_gnd_vias=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "stitch": {"manual": [[-5, -5]]}})
    rejected = (((result["json"] or {}).get("stitch") or {}).get("manual") or {}).get("rejected", [])
    return bool(rejected) and "ngoài board" in rejected[0]["reason"], result


@case("C22_pair_path_not_45", "đầu vào sai", "đường tâm có đoạn lệch 45°: không ghi, báo lỗi đường tâm, track cũ được hoàn lại")
def c22():
    folder = prepare("C22", "T24")
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "pairs": [dict(T24_PAIR, path=[[7.35, 9.5], [7.0, 18.97]])]})
    pair = ((result["json"] or {}).get("pairs") or [{}])[0]
    unconnected = (((result["json"] or {}).get("check") or {}).get("drc") or {}).get("unconnected", -1)
    return not pair.get("ok", True) and pair.get("restored", 0) > 0 and unconnected == 0, result


def drc_errors(result):
    return (((result["json"] or {}).get("check") or {}).get("drc") or {}).get("errors", -1) if isinstance(result["json"], dict) else -1


def drc_items(folder, pcb_name, needle):
    """Số lỗi DRC (severity error) có mục chứa `needle` trong báo cáo <pcb>.drc.json (chạy check nếu chưa có)."""
    report = os.path.join(folder, os.path.splitext(pcb_name)[0] + ".drc.json")
    if not os.path.exists(report):
        subprocess.run(["cmd", "/c", RUN, "check", "--pcb", os.path.join(folder, pcb_name)] if os.name == "nt"
                       else [RUN, "check", "--pcb", os.path.join(folder, pcb_name)], capture_output=True, timeout=TIMEOUT)
    with open(report, encoding="utf-8") as handle:
        data = json.load(handle)
    return sum(1 for v in data.get("violations", []) if v["severity"] == "error" and any(needle in i["description"] for i in v.get("items", [])))


def add_rule_area(board, pcbnew, rect, tracks=True, vias=True, layer=None):
    zone = pcbnew.ZONE(board)
    zone.SetIsRuleArea(True)
    zone.SetDoNotAllowTracks(tracks)
    zone.SetDoNotAllowVias(vias)
    zone.SetLayer(layer if layer is not None else pcbnew.F_Cu)
    if layer is None:
        zone.SetLayerSet(pcbnew.LSET.AllCuMask())
    outline = zone.Outline()
    outline.NewOutline()
    x1, y1, x2, y2 = rect
    for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
        outline.Append(pcbnew.FromMM(x), pcbnew.FromMM(y))
    board.Add(zone)


@case("C23_pair_tails_would_cross", "hình học", "đường tâm vòng xuống dưới pad đích làm đuôi P/N có thể cắt nhau: không bao giờ ghi ra chập (DRC 0 lỗi)")
def c23():
    folder = prepare("C23", "T24")
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "pairs": [dict(T24_PAIR, path=[[7.35, 9.5], [7.35, 20.6], [6.4, 20.6]])]})
    return result["code"] in (0, 2) and drc_errors(result) == 0, result


@case("C24_meander_beside_keepout", "hình học", "vùng cấm track ngay cạnh đoạn dài duy nhất: meander không được lấn vào (không thêm lỗi DRC nào dính track USB)")
def c24():
    folder = prepare("C24", "T24", lambda board, pcbnew: add_rule_area(board, pcbnew, (5.8, 10.0, 6.95, 17.0), vias=False, layer=pcbnew.F_Cu))
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "match": [{"nets": ["USB_DP", "USB_DN"], "tolerance": 0.05,
                          "between": {"USB_DP": ["J1.B6", "U1.5"], "USB_DN": ["J1.A7", "U1.6"]}}]})
    before = drc_items(folder, "in.kicad_pcb", "Track [USB_")
    after = drc_items(os.path.join(folder, "out"), "b.kicad_pcb", "Track [USB_")
    return result["code"] in (0, 2) and after <= before, result


@case("C25_board_level_via_keepout", "hình học", "vùng cấm via cấp board rộng giữa board: stitch không đặt via GND nào trong đó")
def c25():
    folder = prepare("C25", "T50", lambda board, pcbnew: add_rule_area(board, pcbnew, (10, 10, 26, 30), tracks=False), strip_zones=True, strip_gnd_vias=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "stitch": {}})
    return result["code"] in (0, 2) and drc_items(os.path.join(folder, "out"), "b.kicad_pcb", "Via [GND]") == 0, result


@case("C26_entry_longer_than_track", "đầu vào sai", "entries 50 mm (dài hơn cả track): không lỗi, không DRC lỗi")
def c26():
    folder = prepare("C26", "T01", strip_zones=True)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "power": {"nets": {"VBUS": 3.0}, "entries": {"J1.A9": 50}}})
    return result["code"] in (0, 2) and drc_errors(result) == 0, result


@case("C27_unicode_space_path", "môi trường", "thư mục có dấu tiếng Việt và dấu cách: chạy bình thường, có file kết quả")
def c27():
    folder = prepare("C27", "T01", strip_zones=True, strip_gnd_vias=True)
    target = os.path.join(WORK, "Tài liệu có dấu cách")
    shutil.copytree(folder, target)
    result = run(target, {"pcb": "in.kicad_pcb", "out": "kết quả/bản mới.kicad_pcb", "planes": {}, "stitch": {}})
    produced = os.path.exists(os.path.join(target, "kết quả", "bản mới.kicad_pcb"))
    return result["code"] in (0, 2) and produced and drc_errors(result) == 0, result


@case("C28_overwrite_opt_in", "đầu vào sai", "overwrite: true với out trùng pcb: được phép, file đầu vào được ghi lại")
def c28():
    folder = prepare("C28", "T01", strip_zones=True, strip_gnd_vias=True)
    before = sha(os.path.join(folder, "in.kicad_pcb"))
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "in.kicad_pcb", "overwrite": True, "planes": {}, "check": False})
    return result["code"] in (0, 2) and sha(os.path.join(folder, "in.kicad_pcb")) != before, result


@case("C29_repeatable", "môi trường", "chạy cùng spec hai lần: cùng số via, cùng pour, cùng kết quả kiểm")
def c29():
    folder = prepare("C29", "T01", strip_zones=True, strip_gnd_vias=True)
    spec = {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "planes": {}, "power": {"nets": {"VBUS": 3.0}}, "stitch": {}}
    first = run(folder, spec)
    second = run(folder, spec)

    def digest(result):
        data = result["json"] or {}
        return json.dumps([data.get("stitch", {}).get("added"), [n.get("w") for n in data.get("power", {}).get("nets", [])],
                           (data.get("check") or {}).get("drc", {}).get("errors"), len((data.get("check") or {}).get("pours_pinched", []))])
    return digest(first) == digest(second) and first["code"] == second["code"], second


def corpus_info(topo):
    index = json.load(open(os.path.join(CORPUS, "corpus.json"), encoding="utf-8"))
    return next(info for info in index.values() if info["topology"] == topo)


def smps_of(result):
    return (result["json"] or {}).get("smps", []) if isinstance(result["json"], dict) else []


@case("C30_smps_hot_loop_not_closed", "nguồn xung", "bỏ đồng đổ GND lớp trên của buck T53: vòng nóng không còn khép trên một lớp -> smps báo CHƯA ĐẠT (mã 2)")
def c30():
    def drop_top_ground(board, pcbnew):
        for zone in list(board.Zones()):
            if zone.GetNetname() == "GND" and zone.GetLayer() == pcbnew.F_Cu and not zone.GetIsRuleArea():
                board.Delete(zone)
    folder = prepare("C30", "T53", drop_top_ground)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "smps": corpus_info("T53")["smps"]})
    items = smps_of(result)
    return result["code"] == 2 and items and not items[0]["ok"] and not items[0]["hot_loop"]["closed_on_layer"], result


@case("C31_smps_fb_under_sw", "nguồn xung", "track FB lớp dưới chạy ngay dưới nút SW của buck T56: smps báo net yên chồng SW (mã 2)")
def c31():
    def fb_under_sw(board, pcbnew):
        net = board.GetNetsByName()["FB"]
        sw = [pad for pad in board.FindFootprintByReference("U1").Pads() if pad.GetNetname() == "SW"][0]
        x, y = pcbnew.ToMM(sw.GetPosition().x), pcbnew.ToMM(sw.GetPosition().y)
        track = pcbnew.PCB_TRACK(board)
        track.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y - 2.2)))
        track.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y + 0.2)))
        track.SetWidth(pcbnew.FromMM(0.25))
        track.SetLayer(pcbnew.B_Cu)
        track.SetNet(net)
        board.Add(track)
    folder = prepare("C31", "T56", fb_under_sw)
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb", "smps": corpus_info("T56")["smps"]})
    items = smps_of(result)
    flagged = items and any(net.get("overlaps_sw_other_layer") for net in items[0]["quiet"]["nets"])
    return result["code"] == 2 and items and not items[0]["ok"] and flagged, result


@case("C32_lga_pad_gap_rule", "bước nhỏ", "board LGA-12 (T58) với .kicad_dru trống: pcbops tự thêm luật khe pad của footprint, DRC 0 lỗi")
def c32():
    folder = prepare("C32", "T58")
    result = run(folder, {"pcb": "in.kicad_pcb", "out": "out/b.kicad_pcb"})
    dru = open(os.path.join(folder, "out", "b.kicad_dru"), encoding="utf-8").read() if os.path.exists(os.path.join(folder, "out", "b.kicad_dru")) else ""
    return result["code"] in (0, 2) and drc_errors(result) == 0 and "PAD_GAP_U1" in dru, result


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    only = set(sys.argv[1:])
    rows = []
    for name, group, expected, function in CASES:
        if only and name.split("_")[0] not in only and name not in only:
            continue
        try:
            passed, result = function()
        except Exception as error:                      # ca tự nó lỗi: tính là trượt, ghi lại
            passed, result = False, {"code": "harness", "text": f"{type(error).__name__}: {error}", "json": None}
        observed = error_of(result) or warnings_of(result) or (result["text"] or "")[-300:]
        rows.append({"case": name, "group": group, "expected": expected, "pass": bool(passed), "exit": result["code"],
                     "observed": observed.strip()[:400]})
        print(f"{'ĐẠT ' if passed else 'TRƯỢT'} {name} (mã {result['code']}): {expected}", flush=True)
        if not passed:
            print(f"      thực tế: {observed.strip()[:300]}", flush=True)
    with open(os.path.join(KIT, "tests", "counterexamples_report.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=1)
    failed = [r for r in rows if not r["pass"]]
    print(f"\n{len(rows) - len(failed)}/{len(rows)} phản ví dụ được xử lý đúng; thư mục: {WORK}", flush=True)
    sys.stdout.flush()
    os._exit(1 if failed else 0)


if __name__ == "__main__":
    main()
