#!/usr/bin/env python3
"""Round 10 analysis: per-line dx/dy for Word vs WordCraft pages 56 and 23.

Reads pdftotext -bbox XML (word-bbox.xml / wordcraft-bbox.xml), matches the
word sequences of a page pair with difflib, then groups matched words into
line bands by Word yMin and reports median dx/dy per band plus first/last
words, so a horizontal drift or a vertical shift can be located precisely.
"""
import sys
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher
from statistics import median

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round10/'


def load_words(path):
    tree = ET.parse(path)
    pages = []
    for page in tree.getroot().iter('{http://www.w3.org/1999/xhtml}page'):
        words = []
        for w in page.iter('{http://www.w3.org/1999/xhtml}word'):
            words.append({
                'x': float(w.get('xMin')), 'y': float(w.get('yMin')),
                'x2': float(w.get('xMax')), 'y2': float(w.get('yMax')),
                't': (w.text or '').strip(),
            })
        pages.append(words)
    return pages


def match(page_w, page_c):
    sw = [w['t'] for w in page_w]
    sc = [w['t'] for w in page_c]
    sm = SequenceMatcher(a=sw, b=sc, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                a, b = page_w[i1 + k], page_c[j1 + k]
                out.append((a, b, b['x'] - a['x'], b['y'] - a['y']))
    return out


def bands(matched):
    # group by Word y (line), tolerance 6 pt
    rows = sorted(matched, key=lambda m: (m[0]['y'], m[0]['x']))
    groups = []
    for m in rows:
        if groups and abs(m[0]['y'] - groups[-1][0][0]['y']) <= 6:
            groups[-1].append(m)
        else:
            groups.append([m])
    return groups


def report(page_no):
    wp = load_words(BASE + 'word-bbox.xml')
    cp = load_words(BASE + 'wordcraft-bbox.xml')
    matched = match(wp[page_no - 1], cp[page_no - 1])
    print(f'=== Word p{page_no}: {len(wp[page_no-1])} words, WC {len(cp[page_no-1])}, matched {len(matched)} ===')
    for g in bands(matched):
        ys = [m[0]['y'] for m in g]
        dxs = [m[2] for m in g]
        dys = [m[3] for m in g]
        first = g[0][0]['t']
        last = g[-1][0]['t']
        # word x extents in Word (rightmost = start of RTL line) and WC
        wx_min = min(m[0]['x'] for m in g); wx_max = max(m[0]['x2'] for m in g)
        cx_min = min(m[1]['x'] for m in g); cx_max = max(m[1]['x2'] for m in g)
        print(f'  y={median(ys):7.1f} n={len(g):2d} dx_med={median(dxs):7.1f} dx_min={min(dxs):7.1f} dx_max={max(dxs):7.1f} '
              f'dy_med={median(dys):6.1f} | word_x {wx_min:6.1f}..{wx_max:6.1f} wc_x {cx_min:6.1f}..{cx_max:6.1f} | '
              f'{first} ... {last}')


for p in [int(a) for a in sys.argv[1:]]:
    report(p)
