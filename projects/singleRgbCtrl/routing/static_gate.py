#!/usr/bin/env python3
"""Static KiCad PCB regression gate. NOT a replacement for KiCad native DRC."""
import argparse
import json
from pathlib import Path
import sys
from audit_pcb import analyze


def check(board):
    report = analyze(board)
    project = board.with_suffix('.kicad_pro')
    settings = json.loads(project.read_text(encoding='utf-8'))
    minimum = float(settings['board']['design_settings']['rules']['min_track_width'])
    violations = {w: count for w, count in report['segment_width_histogram'].items()
                  if float(w) + 1e-9 < minimum}
    result = {
        'board': str(board), 'project': str(project),
        'board_sha256': report['sha256_raw'], 'min_track_width_mm': minimum,
        'track_count': report['segment_count'], 'zone_nets': report['zone_nets'],
        'underwidth_histogram': violations,
        'static_gate_pass': not violations and '/GND' in report['zone_nets'],
        'warning': 'STATIC ONLY. KiCad DRC, connectivity, return path and current budget NOT checked.'
    }
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument('board', type=Path)
    p.add_argument('--json-out', type=Path)
    a = p.parse_args()
    result = check(a.board)
    print(json.dumps(result, indent=2))
    if a.json_out:
        a.json_out.parent.mkdir(parents=True, exist_ok=True)
        a.json_out.write_text(json.dumps(result, indent=2), encoding='utf-8')
    if not result['static_gate_pass']:
        sys.exit('STATIC GATE FAIL: underwidth tracks or missing intended /GND zone')


if __name__ == '__main__':
    main()
