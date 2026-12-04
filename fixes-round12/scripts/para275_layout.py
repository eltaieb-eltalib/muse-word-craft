#!/usr/bin/env python3
"""Round 12 — para 275 break comparison via LAYOUT text (reliable line
breaks) + BBOX (widths). Word vs WordCraft r22, pages 55-57.

Layout text gives the true line breaks; bbox lines (grouped by y, in the
same top-to-bottom order) give the word widths. Footnote and page-number
lines are skipped by y (>640) / by matching the layout line count.
"""
import sys
import xml.etree.ElementTree as ET

NS = '{http://www.w3.org/1999/xhtml}'
R11 = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round11/'
SPACE = 5.078
LINE_W = 468.0


def load_bbox(p):
    t = ET.parse(p)
    out = []
    for pg in t.getroot().iter(NS + 'page'):
        out.append([(float(w.get('xMin')), float(w.get('yMin')),
                     float(w.get('xMax')), float(w.get('yMax')),
                     (w.text or '').strip()) for w in pg.iter(NS + 'word')])
    return out


def bbox_lines(page):
    rows = sorted(page, key=lambda w: (w[1], -w[0]))
    g = []
    for w in rows:
        if g and abs(w[1] - g[-1][0][1]) <= 6:
            g[-1].append(w)
        else:
            g.append([w])
    return g


def merge_words(frags):
    words = []
    for f in sorted(frags, key=lambda w: -w[0]):
        x0, x1, t = f[0], f[2], f[4]
        if words and words[-1][0] - x1 < 1.0:
            px0, px1, pt = words[-1]
            words[-1] = (x0, px1, pt + t)
        else:
            words.append((x0, x1, t))
    return words


def layout_lines(path, page_no):
    t = open(path, encoding='utf-8', errors='replace').read()
    pages = t.split('\x0c')
    return [l for l in pages[page_no - 1].splitlines() if l.strip()]


def line_stats(words):
    widths = [w[1] - w[0] for w in words]
    n = len(words)
    s = sum(widths)
    nsp = n - 1
    natural = s + nsp * SPACE
    overrun = natural - LINE_W
    gap = (LINE_W - s) / nsp if nsp else 0.0
    last_w = widths[-1]
    return {'n': n, 'overrun': overrun, 'gap': gap, 'last_w': last_w,
            'word_ratio': overrun / (last_w + SPACE) if overrun > 0 else 0.0,
            'spaces_ratio': overrun / (nsp * SPACE) if overrun > 0 else 0.0}


def page_report(label, bbox_path, layout_path, pages, para_start):
    """para_start: {page_no: index of first para-275 layout line}."""
    print(f'===== {label} =====')
    bp = load_bbox(bbox_path)
    for pn in pages:
        lay = layout_lines(layout_path, pn)
        bl = bbox_lines(bp[pn - 1])
        # body bbox lines: y < 640, span > 400
        body = []
        for gl in bl:
            xs0 = min(f[0] for f in gl)
            xs1 = max(f[2] for f in gl)
            if gl[0][1] < 640 and xs1 - xs0 > 400:
                body.append(gl)
        print(f'-- p{pn}: layout lines={len(lay)} body bbox lines={len(body)}')
        # Match in order: layout lines include heading/footnote/page-no lines
        # that bbox body lines exclude. Align by assuming the body lines are
        # a subsequence; print both side by side with indices.
        for i, l in enumerate(lay):
            mark = ''
            print(f'  L{i:2d}: {l[:95]}')
        print(f'  [bbox body lines y: {[round(g[0][1],1) for g in body]}]')


def main():
    # Print layout lines for Word p55-57 and WC r22 p55-57 to locate para 275.
    for label, bp, lp in [('WORD', R11 + 'word-bbox.xml', R11 + 'word-layout.txt'),
                          ('WC r22', R11 + 'wordcraft-r22-bbox.xml',
                           R11 + 'wordcraft-r22-layout.txt')]:
        page_report(label, bp, lp, [55, 56, 57], {})


if __name__ == '__main__':
    main()
