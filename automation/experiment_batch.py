"""Evidence gate for a diverse, non-random placement experiment batch."""
from pathlib import Path

MIN_EXPERIMENTS = 20
REQUIRED_TEXT = ("hypothesis", "predicted_effect", "placement_rationale", "observed_effect", "tradeoff")

def placement_signature(geometry):
    return tuple(sorted((footprint["reference"],
                         round(footprint["position"]["x_mm"] * 2) / 2,
                         round(footprint["position"]["y_mm"] * 2) / 2,
                         round(footprint["rotation_deg"] / 45) * 45)
                        for footprint in geometry["footprints"]))

def validate_manifest(result, root, allowed, baseline_hash, sha):
    experiments = result.get("experiments")
    if not isinstance(experiments, list) or len(experiments) < MIN_EXPERIMENTS:
        raise ValueError("At least 20 documented placement experiments are required")
    ids, starts, boards = set(), set(), set()
    selected = result.get("candidate")
    for item in experiments:
        if not isinstance(item, dict) or not all(str(item.get(k, "")).strip() for k in REQUIRED_TEXT):
            raise ValueError("Experiment lacks causal hypothesis, prediction, observation or tradeoff")
        eid = item.get("id")
        if not isinstance(eid, str) or not eid or eid in ids:
            raise ValueError("Experiment ID missing or duplicated")
        ids.add(eid)
        pair = []
        for key in ("start_board", "board"):
            raw = item.get(key)
            if not isinstance(raw, str):
                raise ValueError("Experiment board path missing")
            path = (Path(root) / raw).resolve()
            if not path.is_relative_to(allowed) or path.suffix != ".kicad_pcb" or not path.is_file():
                raise ValueError("Experiment PCB outside isolated candidate directory")
            if sha(path) == baseline_hash:
                raise ValueError("Experiment PCB is an unchanged baseline")
            pair.append(path)
        if pair[0] == pair[1]:
            raise ValueError("Start placement and final board must be separately preserved")
        starts.add(pair[0])
        boards.add(pair[1])
    if len(starts) != len(experiments) or len(boards) != len(experiments):
        raise ValueError("Experiment PCB files must be distinct")
    if not isinstance(selected, str) or (Path(root) / selected).resolve() not in boards:
        raise ValueError("Selected candidate is not in the experiment batch")
    return experiments

def validate_geometry(records, baseline_geometry):
    baseline = placement_signature(baseline_geometry)
    starts, finals = set(), set()
    for eid, start, final in records:
        s, f = placement_signature(start), placement_signature(final)
        if s == baseline or f == baseline:
            raise ValueError(f"{eid}: baseline placement reused")
        if s in starts or f in finals:
            raise ValueError(f"{eid}: duplicate placement topology")
        if s == f and start["sha256_normalized_lf"] == final["sha256_normalized_lf"]:
            raise ValueError(f"{eid}: no action after start placement")
        starts.add(s)
        finals.add(f)
    if len(starts) < MIN_EXPERIMENTS:
        raise ValueError("Fewer than 20 distinct placement starts")
