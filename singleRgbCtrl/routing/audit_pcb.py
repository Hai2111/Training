#!/usr/bin/env python3
"""Static source-file metrics for KiCad 10 text format; NOT native KiCad DRC."""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
import re

SEG = re.compile(r'\(segment\s+\(start\s+([-\d.]+)\s+([-\d.]+)\)\s+\(end\s+([-\d.]+)\s+([-\d.]+)\)\s+\(width\s+([-\d.]+)\)\s+\(layer\s+"([^"]+)"\)\s+\(net\s+"([^"]+)"\)', re.MULTILINE)
VIA = re.compile(r'\(via\s+\(at\s+([-\d.]+)\s+([-\d.]+)\)\s+\(size\s+([-\d.]+)\)\s+\(drill\s+([-\d.]+)\)\s+\(layers\s+"([^"]+)"\s+"([^"]+)"\)\s+\(net\s+"([^"]+)"\)', re.MULTILINE)


def analyze(path):
    b = path.read_bytes()
    s = b.decode('utf-8').replace('\r\n', '\n')
    metrics = collections.defaultdict(lambda: {'segments': 0, 'length_mm': 0.0, 'vias': 0, 'min_width_mm': None})
    widths = collections.Counter()
    for m in SEG.finditer(s):
        x1, y1, x2, y2, w, layer, net = m.groups()
        obj = metrics[net]
        obj['segments'] += 1
        obj['length_mm'] += math.hypot(float(x1)-float(x2), float(y1)-float(y2))
        w = float(w)
        widths[str(w)] += 1
        obj['min_width_mm'] = min(obj['min_width_mm'] or w, w)
    for m in VIA.finditer(s):
        metrics[m.group(7)]['vias'] += 1
    results = {net: {**vals, 'length_mm': round(vals['length_mm'], 3)}
               for net, vals in sorted(metrics.items())}
    return {'path': str(path), 'sha256_raw': hashlib.sha256(b).hexdigest(),
            'sha256_normalized_lf': hashlib.sha256(s.encode()).hexdigest(),
            'bytes_raw': len(b), 'bytes_lf': len(s.encode()),
            'footprints': len(re.findall(r'\(footprint\s+"', s)),
            'segment_count': sum(x['segments'] for x in results.values()),
            'via_count': sum(x['vias'] for x in results.values()),
            'zone_count': len(re.findall(r'\(zone\s+\(net\s+', s)),
            'zone_nets': re.findall(r'\(zone\s+\(net\s+"([^"]+)"\)', s),
            'segment_width_histogram': dict(widths), 'nets': results,
            'native_drc_run': False}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('board', type=Path)
    p.add_argument('--json-out', type=Path)
    a = p.parse_args()
    result = analyze(a.board)
    print(json.dumps({k: v for k, v in result.items() if k != 'nets'}, indent=2))
    if a.json_out:
        a.json_out.parent.mkdir(parents=True, exist_ok=True)
        a.json_out.write_text(json.dumps(result, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
