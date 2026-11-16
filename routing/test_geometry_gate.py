#!/usr/bin/env python3
"""Synthetic source-format unit tests. Not a KiCad native DRC test."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from geometry_gate import analyze


def seg(x1, y1, x2, y2, w=0.2, net="/GND"):
    return (f'(segment (start {x1} {y1}) (end {x2} {y2}) '
            f'(width {w}) (layer "F.Cu") (net "{net}")\n')


class GeometryGateTest(unittest.TestCase):
    def audit(self, content):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "test.kicad_pcb"
            p.write_text(content, encoding="utf-8")
            return analyze(p)

    def test_single_ninety_degree_elbow(self):
        result = self.audit(seg(0, 0, 1, 0) + seg(1, 0, 1, 1))
        self.assertEqual(result["right_angle_elbow_count"], 1)
        self.assertEqual(result["underwidth_count"], 0)

    def test_forty_five_degree_has_no_elbow(self):
        result = self.audit(seg(0, 0, 1, 0) + seg(1, 0, 2, 1))
        self.assertEqual(result["right_angle_elbow_count"], 0)

    def test_different_nets_not_connected(self):
        result = self.audit(seg(0, 0, 1, 0) + seg(1, 0, 1, 1, net="/+5V"))
        self.assertEqual(result["right_angle_elbow_count"], 0)

    def test_underwidth(self):
        result = self.audit(seg(0, 0, 1, 0, w=0.15))
        self.assertEqual(result["underwidth_count"], 1)

    def test_t_junction_review_only(self):
        result = self.audit(seg(0, 0, 1, 0) + seg(1, 0, 2, 0) + seg(1, 0, 1, 1))
        self.assertEqual(result["right_angle_elbow_count"], 0)
        self.assertEqual(len(result["perpendicular_complex_junctions_review"]), 1)


if __name__ == "__main__":
    unittest.main()
