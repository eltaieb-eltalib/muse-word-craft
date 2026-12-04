#!/usr/bin/env python3
"""Round 10: does Word 2013 ever pack a line past its natural width?

For each Word line, compute natural_total = sum(word widths) + n_gaps*5.08,
using word widths looked up from the WC bbox by POSITION (robust to the
Word PDF's cmap extraction artifacts, e.g. 'لمنت' for 'لمنتج'). If Word never
shrinks spaces to fit a word, every Word line has natural_total <= 468.

Also reports, for each Word line boundary, the overrun of the next word and
WC's space_room, to see how often WC's rule would have fitted it.
"""
import sys
import xml.etree.ElementTree as ET

NS = '{http://www.w3.org/1999/xhtml}'
BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round10/'
SPACE = 5.08
LINE_W = 468.0


def load(p):
    t = ET.parse(p)
    out = []
    for pg in t.getroot().iter(NS + 'page'):
        out.append([(float(w.get('xMin')), float(w.get('yMin')),
                     float(w.get('xMax')), float(w.get('yMax')),
                     (w.text or '').strip()) for w in pg.iter(NS + 'word')])
    return out


def lines(page):
    rows = sorted(page, key=lambda w: (w[1], -w[0]))
    groups = []
    for w in rows:
        if groups and abs(w[1] - groups[-1][0][1]) <= 6:
            groups[-1].append(w)
        else:
            groups.append([w])
    return groups


def width_by_position(wc_page, wx, wy):
    """WC word width for the WC word nearest (wx, wy); y weighted heavily."""
    best = None
    for w in wc_page:
        d = abs(w[1] - wy) * 4.0 + abs(w[0] - wx)
        if best is None or d < best[0]:
            best = (d, w[2] - w[0], w[4])
    return best[1], best[2]


def analyse(page_no):
    wp = load(BASE + 'word-bbox.xml')
    cp = load(BASE + 'wordcraft-bbox.xml')
    wlines = lines(wp[page_no - 1])
    wc_page = cp[page_no - 1]
    print(f'=== Word p{page_no} ===')
    n_shrunk = 0
    n_lines = 0
    for li, gl in enumerate(wlines):
        words = sorted(gl, key=lambda w: -w[0])
        if len(words) < 3:
            continue
        widths = []
        for w in words:
            wd, _ = width_by_position(wc_page, w[0], w[1])
            widths.append(wd)
        n_gaps = len(words) - 1
        natural = sum(widths) + n_gaps * SPACE
        n_lines += 1
        flag = ''
        if natural > LINE_W + 0.5:
            n_shrunk += 1
            flag = '  <-- PAST NATURAL WIDTH (Word shrunk?)'
        # next-word overrun / room
        extra = ''
        if li + 1 < len(wlines):
            nxt = sorted(wlines[li + 1], key=lambda w: -w[0])
            if nxt:
                nw = nxt[0]
                nw_w, _ = width_by_position(wc_page, nw[0], nw[1])
                overrun = natural + nw_w + SPACE - LINE_W
                room = min((n_gaps + 1) * SPACE * 0.25, (nw_w + SPACE) * 0.355)
                if overrun <= room:
                    extra = f'  [WC-rule would fit next word: overrun {overrun:+.1f} <= room {room:.1f}]'
        print(f'  line y={gl[0][1]:6.1f} n={len(words):2d} natural={natural:6.1f} over={natural - LINE_W:+6.1f}{flag}{extra}')
    print(f'  -> {n_shrunk}/{n_lines} Word lines past natural width')


for p in [int(a) for a in sys.argv[1:]]:
    analyse(p)
