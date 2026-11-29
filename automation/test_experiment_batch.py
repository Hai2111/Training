import tempfile
from pathlib import Path
import unittest

import experiment_batch as batch

class ExperimentBatchTests(unittest.TestCase):
    def test_rejects_duplicate_or_missing_causal_experiments(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            allowed = root / "isolated"
            allowed.mkdir()
            items = []
            for index in range(20):
                start = allowed / f"s{index}.kicad_pcb"
                final = allowed / f"f{index}.kicad_pcb"
                start.write_text(f"start {index}")
                final.write_text(f"final {index}")
                items.append({"id": str(index), "start_board": str(start.relative_to(root)),
                              "board": str(final.relative_to(root)), "hypothesis": "power loop",
                              "predicted_effect": "local return", "placement_rationale": "move cap",
                              "observed_effect": "measured change", "tradeoff": "USB corridor"})
            result = {"candidate": items[0]["board"], "experiments": items}
            self.assertEqual(len(batch.validate_manifest(result, root, allowed, "baseline", lambda p: p.read_text())), 20)
            items[1]["id"] = items[0]["id"]
            with self.assertRaises(ValueError):
                batch.validate_manifest(result, root, allowed, "baseline", lambda p: p.read_text())

    def test_geometry_requires_distinct_starts_and_finals(self):
        def geometry(x, name):
            return {"sha256_normalized_lf": name, "footprints": [{"reference": "U1",
                "position": {"x_mm": x, "y_mm": 1}, "rotation_deg": 0}]}
        records = [(str(i), geometry(i+1, f"s{i}"), geometry(i+1.5, f"f{i}")) for i in range(20)]
        batch.validate_geometry(records, geometry(0, "baseline"))
        records[1] = ("1", geometry(1, "duplicate"), geometry(2.5, "f1"))
        with self.assertRaises(ValueError):
            batch.validate_geometry(records, geometry(0, "baseline"))
