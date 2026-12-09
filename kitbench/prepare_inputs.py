r"""Inputs of the kit benchmark, one folder per topology, from the reference designs of this repository.

  "<kicad>\bin\python.exe" -I -B -X utf8 kitbench\prepare_inputs.py --kit <checkout of pcb-agent-kit>
  options: --refdesigns DIR (default refdesigns)  --dataset DIR (default dataset)  --inputs DIR (default kitbench\inputs)

bench.py runs it by itself when a board is missing. For every topology Txx it writes into kitbench\inputs\Txx
  reference.kicad_pcb/.kicad_pro/.kicad_dru   the reference design as it is in the repository (a copy; not committed)
  bare.kicad_pcb/.kicad_pro/.kicad_dru        the same board without tracks and vias, zones not filled:
                                              the hand placement, and the board the kit starts from (not committed)
  logic.json                                  the design logic for the kit, written from dataset/topologies.json
  facts.json                                  what the hand-routed reference uses (vias, track length), the size
                                              of the board, and what was checked while writing logic.json
The reference designs themselves are only read.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

import pcbnew

BENCH = Path(__file__).resolve().parent
REPO = BENCH.parent
EDGE = {"N": "top", "S": "bottom", "E": "right", "W": "left"}
OUTWARD = {"left": (-1, 0), "right": (1, 0), "top": (0, -1), "bottom": (0, 1)}
# [weight, wanted distance in mm] of a companion part, by what it is: the values of the kit's own examples
PULL = {"bulk": (6, 4.0), "C": (10, 2.0), "D": (11, 3.0), "R": (5, 4.0), "LED": (4, 3.0)}
DEFAULT_PULL = (5, 4.0)
to_mm = pcbnew.ToMM


def lists_in(text, depth_wanted=2):
    """(start, end) of every list at the given depth of an S-expression (2: direct children of the outermost list)."""
    depth, start, quoted, i = 0, None, False, 0
    while i < len(text):
        c = text[i]
        if quoted:
            if c == "\\":
                i += 1
            elif c == '"':
                quoted = False
        elif c == '"':
            quoted = True
        elif c == "(":
            depth += 1
            if depth == depth_wanted:
                start = i
        elif c == ")":
            if depth == depth_wanted:
                yield start, i + 1
            depth -= 1
        i += 1


def without_fill(zone):
    """A zone without its filled polygons: the fill belongs to the routing that is being removed."""
    pieces, last = [], 0
    for start, end in lists_in(zone):
        if re.match(r"\(\s*(filled_polygon|fill_segments)\b", zone[start:end]):
            pieces.append(zone[last:start].rstrip(" \t"))
            last = end
    pieces.append(zone[last:])
    return re.sub(r"\n[ \t]*\n", "\n", "".join(pieces))


def strip_routing(text):
    """The board without tracks and vias, zones kept but not filled. Works on the file text."""
    pieces, last, removed = [], 0, 0
    for start, end in lists_in(text):
        item = text[start:end]
        kind = re.match(r"\(\s*([a-z_]+)", item)[1]
        if kind in ("segment", "arc", "via"):
            pieces.append(text[last:start].rstrip(" \t"))
            last = end
            removed += 1
        elif kind == "zone":
            pieces.append(text[last:start])
            pieces.append(without_fill(item))
            last = end
    pieces.append(text[last:])
    return re.sub(r"\n[ \t]*\n", "\n", "".join(pieces)), removed


def routed_facts(board):
    """What the hand-routed reference uses."""
    vias, ground_vias, length, back, widths = 0, 0, 0.0, 0.0, {}
    for track in board.GetTracks():
        net = str(track.GetNetname())
        if track.GetClass() == "PCB_VIA":
            if net == "GND":
                ground_vias += 1
            else:
                vias += 1
            continue
        mm = to_mm(track.GetLength())
        if net == "GND":
            continue
        length += mm
        back += mm if track.GetLayer() == pcbnew.B_Cu else 0.0
        width = round(to_mm(track.GetWidth()), 3)
        widths[width] = round(widths.get(width, 0.0) + mm, 1)
    return {"vias": vias, "groundVias": ground_vias, "trackMm": round(length, 1), "trackOnBackMm": round(back, 1),
            "mmByWidth": dict(sorted(widths.items()))}


def antenna_blocks(kit, board):
    """Modules with a keep-clear zone of their own (an antenna end): the side they stand on in the reference,
    where along it, and how far they hang over the edge. These are mechanical facts of the board, like its outline."""
    sys.path.insert(0, str(kit))
    import geometry as geo
    model = geo.Board(board)
    found = {}
    for ref in model.oversized:
        if len(model.shapes[ref][0]["pads"]) <= 4:
            continue
        turn, x, y = model.home[ref]
        sides = [side for side in OUTWARD if model.turn_towards(ref, side) == turn]
        if len(sides) != 1 or turn not in model.shapes[ref]:
            found[ref] = {"note": f"rotation {turn} matches sides {sides}: left to the kit's default"}
            continue
        side = sides[0]
        box = model.shapes[ref][turn]["yard"]
        x0, y0, x1, y1 = geo.grow(model.area, -model.margin)
        if side in ("top", "bottom"):
            low, high, here = x0 - box[0], x1 - box[2], x
        else:
            low, high, here = y0 - box[1], y1 - box[3], y
        along = 0.5 if high - low < 1e-6 else min(1.0, max(0.0, (here - low) / (high - low)))
        over = {"left": model.area[0] - (x + box[0]), "right": (x + box[2]) - model.area[2],
                "top": model.area[1] - (y + box[1]), "bottom": (y + box[3]) - model.area[3]}[side]
        block = {"fixed": "antenna", "side": side, "along": round(along, 3)}
        if over > 0.05:
            block["overhang_mm"] = round(over, 2)
        found[ref] = block
    return found


def write_logic(topology, components, antennas, pads_of):
    """The grouping of the dataset as design logic for the kit. Returns (logic, problems)."""
    parts = {part["ref"]: part for part in topology["parts"]}
    problems = []

    def hub_of(ref):
        seen = set()
        while "target" in parts[ref] and ref not in seen:
            seen.add(ref)
            ref = parts[ref]["target"].split(".", 1)[0]
        return ref

    blocks = {}
    for ref, part in parts.items():
        if "target" in part:
            continue
        block = {"name": ref, "hub": ref, "members": []}
        if ref in antennas and "fixed" in antennas[ref]:
            block.update(antennas[ref])
            block["why"] = "module position on the edge taken from the reference board (mechanical)"
        elif part.get("edge") in EDGE:
            block["edge"] = [EDGE[part["edge"]]]
        blocks[ref] = block
    for ref, part in parts.items():
        if "target" not in part:
            continue
        target, pin = part["target"].split(".", 1)
        if target not in parts:
            problems.append(f"{ref}: target {part['target']} names a part that is not in the topology")
            continue
        pads = components[parts[target]["part"]]["pins"].get(pin) or [pin]
        pad = next((p for p in pads if p in pads_of.get(target, ())), pads[0])
        if pad not in pads_of.get(target, ()):
            problems.append(f"{ref}: target pad {target}.{pad} is not on the board")
        kind = "bulk" if part.get("role") == "bulk" else components[part["part"]]["cls"]
        weight, wanted = PULL.get(kind, DEFAULT_PULL)
        blocks[hub_of(ref)]["members"].append([ref, f"{target}.{pad}", weight, wanted])
    missing = sorted(set(parts) - set(pads_of))
    if missing:
        problems.append(f"parts of the topology that are not on the board: {', '.join(missing)}")
    logic = {"design": f"{topology['id']} {topology['name']}: grouping taken from the dataset", "blocks": list(blocks.values()),
             "links": [], "questions": [], "assumptions": ["grouping from dataset/topologies.json"],
             "schematic_confirmed": True, "own_questions_only": True}
    return logic, problems


def write_json(path, value):
    """JSON with Unix line ends on every machine: these files are committed."""
    with open(path, "w", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=1) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kit", required=True, help="checkout of pcb-agent-kit (its pipeline\\geometry.py reads the antenna modules)")
    parser.add_argument("--refdesigns", default=str(REPO / "refdesigns"))
    parser.add_argument("--dataset", default=str(REPO / "dataset"))
    parser.add_argument("--inputs", default=str(BENCH / "inputs"))
    args = parser.parse_args()
    designs, dataset, target = Path(args.refdesigns), Path(args.dataset), Path(args.inputs)
    kit = Path(args.kit) / "pipeline"
    topologies = json.loads((dataset / "topologies.json").read_text(encoding="utf-8"))["topologies"]
    components = json.loads((dataset / "components.json").read_text(encoding="utf-8"))["components"]
    listing = []
    for topology in topologies:
        name = topology["id"]
        folders = sorted(designs.glob(name + "_*"))
        if len(folders) != 1 or not (folders[0] / "board.kicad_pcb").is_file():
            print(f"{name}: no reference design found")
            continue
        source, folder = folders[0], target / name
        folder.mkdir(parents=True, exist_ok=True)
        for suffix in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
            if (source / ("board" + suffix)).is_file():
                shutil.copy2(source / ("board" + suffix), folder / ("reference" + suffix))
                if suffix != ".kicad_pcb":
                    shutil.copy2(source / ("board" + suffix), folder / ("bare" + suffix))
        text, removed = strip_routing((folder / "reference.kicad_pcb").read_text(encoding="utf-8"))
        (folder / "bare.kicad_pcb").write_text(text, encoding="utf-8", newline="\n")

        routed = pcbnew.LoadBoard(str(folder / "reference.kicad_pcb"))
        try:
            origin = source.resolve().relative_to(REPO).as_posix()
        except ValueError:
            origin = str(source)
        facts = {"id": name, "name": topology["name"], "source": origin, "removed": removed, "reference": routed_facts(routed)}
        bare = pcbnew.LoadBoard(str(folder / "bare.kicad_pcb"))
        left = len(list(bare.GetTracks()))
        box = bare.GetBoardEdgesBoundingBox()
        pads_of = {str(f.GetReference()): {str(p.GetNumber()) for p in f.Pads()} for f in bare.GetFootprints()}
        nets = {}
        for footprint in bare.GetFootprints():
            for pad in footprint.Pads():
                if str(pad.GetNetname()):
                    nets.setdefault(str(pad.GetNetname()), []).append(f"{footprint.GetReference()}.{pad.GetNumber()}")
        antennas = antenna_blocks(kit, bare)
        logic, problems = write_logic(topology, components, antennas, pads_of)
        if left:
            problems.append(f"{left} tracks or vias are still on the bare board")
        write_json(folder / "logic.json", logic)
        facts.update({"boardMm": [round(to_mm(box.GetWidth()), 2), round(to_mm(box.GetHeight()), 2)],
                      "footprints": len(pads_of), "parts": len(topology["parts"]),
                      "netsToRoute": sum(1 for net, pads in nets.items() if net != "GND" and len(pads) > 1),
                      "connections": sum(len(pads) - 1 for net, pads in nets.items() if net != "GND" and len(pads) > 1),
                      "groundPads": len(nets.get("GND", [])), "zones": len(list(bare.Zones())),
                      "blocks": len(logic["blocks"]), "antennas": antennas, "problems": problems})
        write_json(folder / "facts.json", facts)
        listing.append(facts)
        print(f"{name}: {facts['boardMm'][0]}x{facts['boardMm'][1]} mm, {facts['footprints']} parts, "
              f"{facts['connections']} connections, reference {facts['reference']['vias']} vias "
              f"{facts['reference']['trackOnBackMm']} mm on the back, antennas {antennas or 'none'}, "
              f"problems {problems or 'none'}", flush=True)
    write_json(target / "inputs.json", listing)
    print(f"{len(listing)} topologies prepared in {target}")


if __name__ == "__main__":
    main()
