#!/usr/bin/env python3
"""Round 12 — per-line shrink stats for Word vs WC r22, pages 55-57,
from BBOX only (positions/widths are reliable; text is garbled in Word's
bbox). Para 275's lines on p55 are the last 4 body lines; on p56 the
first 15 body lines are para 275 (it ends on p57).
"""
import xml.etree.ElementTree as ET

NS = '{http://www.w3.org/1999/xhtml}'
R11 = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round11/'
SPACE = 5.078
LINE_W = 468.0


def load(p):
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


def stats(words):
    widths = [w[1] - w[0] for w in words]
    n = len(words)
    s = sum(widths)
    nsp = n - 1
    natural = s + nsp * SPACE
    overrun = natural - LINE_W
    gap = (LINE_W - s) / nsp if nsp else 0.0
    last_w = widths[-1]
    return (n, overrun, gap, last_w,
            overrun / (last_w + SPACE) if overrun > 0 else 0.0,
            overrun / (nsp * SPACE) if overrun > 0 else 0.0)


def main():
    for label, path in [('WORD', R11 + 'word-bbox.xml'),
                        ('WC r22', R11 + 'wordcraft-r22-bbox.xml')]:
        pages = load(path)
        print(f'===== {label} =====')
        for pn in (55, 56, 57):
            print(f'-- p{pn} --')
            for gl in bbox_lines(pages[pn - 1]):
                xs0 = min(f[0] for f in gl)
                xs1 = max(f[2] for f in gl)
                if gl[0][1] >= 640 or xs1 - xs0 < 400:
                    continue
                w = merge_words(gl)
                n, ov, gap, lw, wr, sr = stats(w)
                print(f'  y={gl[0][1]:6.1f} n={n:2d} overrun={ov:+6.1f} '
                      f'gap={gap:.2f} last_w={lw:5.1f} word_ratio={wr:.3f} '
                      f'spaces_ratio={sr:.3f}')


if __name__ == '__main__':
    main()
