#!/usr/bin/env python3
"""Recompute text-position stats with UNIQUE-word matching.

The first attempt (difflib SequenceMatcher over the full word sequence)
paired repeated function words (في، من، إلى...) at wrong positions, giving
meaningless median |dx| ~63pt. This version only uses words that occur
exactly once on each of the two pages, so every pair is unambiguous, and
reports median/mean |dx|, |dy| in points plus the match count. Updates
metrics.json / metrics.csv in place (columns median_dx_pt, median_dy_pt,
mean_dx_pt, mean_dy_pt, bbox_matched, bbox_match_rate).
"""
import csv, json
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np

BASE = Path(__file__).resolve().parent.parent
NS = {'x': 'http://www.w3.org/1999/xhtml'}

def load_bbox(path):
    root = ET.parse(path).getroot()
    pages = []
    for pg in root.findall('.//x:page', NS):
        words = []
        for w in pg.findall('x:word', NS):
            words.append((w.text or '', float(w.get('xMin')), float(w.get('yMin')),
                          float(w.get('xMax')), float(w.get('yMax'))))
        pages.append(words)
    return pages

def unique_pos(words):
    counts = Counter(w[0] for w in words)
    return {w[0]: (w[1], w[2]) for w in words if counts[w[0]] == 1 and w[0].strip()}

def main():
    align = json.loads((BASE / 'alignment.json').read_text())
    mapping = {int(k): v for k, v in align['mapping'].items()}
    word_bbox = load_bbox(BASE / 'word-bbox.xml')
    wc_bbox = load_bbox(BASE / 'wordcraft-bbox.xml')
    rows = json.loads((BASE / 'metrics.json').read_text())
    all_dx, all_dy = [], []
    for r in rows:
        i = r['word_page']
        best_j = r['wc_primary']
        a = unique_pos(word_bbox[i - 1])
        b = unique_pos(wc_bbox[best_j - 1])
        common = set(a) & set(b)
        dxs = [abs(a[w][0] - b[w][0]) for w in common]
        dys = [abs(a[w][1] - b[w][1]) for w in common]
        all_dx += dxs
        all_dy += dys
        if dxs:
            r['bbox_matched'] = len(dxs)
            r['bbox_match_rate'] = round(len(dxs) / max(len(a), 1), 3)
            r['median_dx_pt'] = round(float(np.median(dxs)), 2)
            r['median_dy_pt'] = round(float(np.median(dys)), 2)
            r['mean_dx_pt'] = round(float(np.mean(dxs)), 2)
            r['mean_dy_pt'] = round(float(np.mean(dys)), 2)
        else:
            r['bbox_matched'] = 0
            r['bbox_match_rate'] = 0.0
            r['median_dx_pt'] = r['median_dy_pt'] = None
            r['mean_dx_pt'] = r['mean_dy_pt'] = None
        print(f"Word {i:3d} vs WC {best_j:3d}: unique-matched={len(dxs):3d} "
              f"med|dx|={r['median_dx_pt']} med|dy|={r['median_dy_pt']}")
    (BASE / 'metrics.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1),
                                       encoding='utf-8')
    with open(BASE / 'metrics.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            r2 = dict(r)
            r2['wc_pages'] = ';'.join(map(str, r['wc_pages']))
            w.writerow(r2)
    print(f"\nOVERALL unique-word position stats (n={len(all_dx)} matched words):")
    print(f"  median |dx| = {np.median(all_dx):.2f} pt, mean |dx| = {np.mean(all_dx):.2f} pt")
    print(f"  median |dy| = {np.median(all_dy):.2f} pt, mean |dy| = {np.mean(all_dy):.2f} pt")
    print(f"  |dx|<=2pt: {(np.array(all_dx) <= 2).mean()*100:.1f}%   "
          f"|dy|<=2pt: {(np.array(all_dy) <= 2).mean()*100:.1f}%")

if __name__ == '__main__':
    main()
