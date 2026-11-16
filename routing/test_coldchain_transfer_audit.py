#!/usr/bin/env python3
"""ColdChain transfer audit regression tests; no native DRC simulated."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from coldchain_transfer_audit import (blocks, place_pad, point_segment,
                                      footprints, pad_dist, inspect)

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "stm8_rgb_usb_c_v2/stm8_rgb_usb_c_v2.kicad_pcb"
PACK = ROOT / "reference/coldchain/COLDCHAIN_TO_TRAINING_RULES.json"


class ColdchainTransferTest(unittest.TestCase):
    def test_balanced_sexprs_keep_parenthesis_inside_strings(self):
        src = '(pad "1" smd rect (property "Description" "foo (bar)"))(pad "2" smd rect)'
        result = list(blocks(src, "pad"))
        self.assertEqual(len(result), 2)
        self.assertIn("foo (bar)", result[0])

    def test_rotate_pad_around_reference(self):
        x, y = place_pad([10, 20, 90], [1, 0])
        self.assertAlmostEqual(x, 10)
        self.assertAlmostEqual(y, 19)
        self.assertEqual(place_pad([10, 20, 0], [1, 0]), [11, 20])

    def test_point_segment_projection(self):
        d, t = point_segment([5, 0.1], [0, 0], [10, 0])
        self.assertAlmostEqual(d, 0.1)
        self.assertAlmostEqual(t, 0.5)

    def test_baseline_is_real_routed_board_and_all_nets_covered(self):
        r = inspect(BOARD, PACK)
        self.assertEqual(r["footprint_count"], 24)
        self.assertEqual(r["segment_count"], 237)
        self.assertEqual(r["via_count"], 18)
        self.assertEqual(r["all_routed_net_count"], 21)
        self.assertEqual(r["net_coverage"]["missing_from_routed"], [])
        self.assertEqual(r["net_coverage"]["unexpected_routed"], [])
        self.assertFalse(r["gnd_zone_filled_checked"])
        self.assertFalse(r["owner_input_mutated"])
        self.assertEqual(r["rule_disposition"], "STATIC_EVIDENCE_ONLY_NO_PASS")
        self.assertEqual(r["under_min_segments"], 32)

    def test_local_gate_tradeoff_and_connector_pad_identity(self):
        text = BOARD.read_text(encoding="utf-8")
        fps = footprints(text)
        self.assertIn("J2", fps)
        pad4 = next(p for p in fps["J2"]["pads"] if p["number"] == "4")
        self.assertEqual(pad4["net"], "/LED_B")
        q2 = pad_dist(fps, "R5", "Q2", "/GATE_G")
        q3 = pad_dist(fps, "R6", "Q3", "/GATE_B")
        self.assertGreater(q2, 10)
        self.assertGreater(q3, 5)

    def test_passive_corridor_advisory_does_not_claim_drc_short(self):
        report = inspect(BOARD, PACK)
        crossing = {(x["ref"], x["net"]) for x in report["passive_corridor_advisories"]}
        self.assertTrue({("R3", "/UART_TX"),
                         ("R4", "/LED_B"),
                         ("C5", "/CC2")}.issubset(crossing))
        self.assertTrue(all(x["status"]=="ADVISORY_NOT_DRC"
                            for x in report["passive_corridor_advisories"]))

    def test_all_reference_rules_are_proposals_not_approved(self):
        pack = json.loads(PACK.read_text(encoding="utf-8"))
        self.assertEqual(len(pack["rules"]), 18)
        self.assertEqual(len({n for ns in pack["net_domains"].values() for n in ns}), 21)
        self.assertTrue(all(r["status"] == "PROPOSED_NOT_VALIDATED"
                            for r in pack["rules"]))


if __name__ == "__main__":
    unittest.main()
