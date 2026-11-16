#!/usr/bin/env python3
"""Regression examples proving that improving UART cannot hide USB pair damage."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate_candidate import evaluate, parallel_fraction, pairing_metrics
from audit_pcb import analyze

POLICY=Path(__file__).with_name("net_priority_policy.json")


def board_text(usb_dm_length=10, uart_rx_length=10, usb_dm_y=0.8):
    return ('''(kicad_pcb (version 20260206)
      (segment (start 0 0) (end 10 0) (width 0.2) (layer "F.Cu") (net "/USB_DP"))
      (segment (start 0 ''' + str(usb_dm_y) + ''') (end ''' + str(usb_dm_length) + " " + str(usb_dm_y) + ''') (width 0.2) (layer "F.Cu") (net "/USB_DM"))
      (segment (start 0 4) (end '''+str(uart_rx_length)+''' 4) (width 0.2) (layer "F.Cu") (net "/UART_RX"))
    )''')


class RoutingPriorityGateTests(unittest.TestCase):
    def report(self, dm=10, rx=10, y=0.8, candidate_drc=None):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            orig=d/"baseline.kicad_pcb"
            cand=d/"candidate.kicad_pcb"
            before=d/"baseline_drc.json"
            after=d/"candidate_drc.json"
            orig.write_text(board_text(),encoding="utf-8")
            cand.write_text(board_text(dm,rx,y),encoding="utf-8")
            before.write_text(json.dumps({"violations":[],"unconnected_items":[],"schematic_parity":[]}))
            after.write_text(json.dumps(candidate_drc or {"violations":[],"unconnected_items":[],"schematic_parity":[]}))
            return evaluate(orig,cand,POLICY,before,after)

    def test_uart_better_usb_worse_is_rejected(self):
        a=self.report(dm=22,rx=7)
        self.assertEqual(a["evaluation"],"REJECTED_AS_LAYOUT_OPTIMIZATION")
        self.assertIn("USB_FS_PAIR",a["tier_P1_regression_groups"])
        self.assertTrue(any(x.get("kind")=="usb_pair_imbalance_regression"
                            for g in a["groups"] if g["id"]=="USB_FS_PAIR"
                            for x in g["regressions"]))
        self.assertIn("REJECTED",a["evaluation"])

    def test_parallel_corridor_uses_geometry(self):
        a=self.report(dm=10,rx=9,y=8.0)
        group=next(g for g in a["groups"] if g["id"]=="USB_FS_PAIR")
        pair=next(c for c in group["checks"] if c.get("kind")=="usb_pair_geometry")
        self.assertGreater(pair["adjacency_before"]["mutual_parallel_fraction"],0.9)
        self.assertLess(pair["adjacency_after"]["mutual_parallel_fraction"],0.2)
        self.assertIn("USB_FS_PAIR",a["tier_P1_regression_groups"])

    def test_new_hard_drc_rejected_even_without_usb_regression(self):
        a=self.report(candidate_drc={
            "violations":[{"type":"track_width","severity":"error"}],
            "unconnected_items":[],"schematic_parity":[]})
        self.assertTrue(any(e["kind"]=="new_native_drc_errors" for e in a["hard_regressions"]))

    def test_exact_board_baseline_no_p1_usb_regression(self):
        a=self.report()
        pair=next(g for g in a["groups"] if g["id"]=="USB_FS_PAIR")
        self.assertEqual(pair["regressions"],[])
        self.assertAlmostEqual(pair["checks"][-1]["length_imbalance_before_mm"],0)


if __name__=="__main__":
    unittest.main()
