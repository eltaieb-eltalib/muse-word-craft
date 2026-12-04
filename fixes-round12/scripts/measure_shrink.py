#!/usr/bin/env python3
"""Round 12 — measure Word 2013's actual shrink behaviour from the Word
reference PDF (thesis-final-v3-gridfix.pdf, via pdftotext -bbox).

Fragment-safe method (round 10's naive word-count arithmetic overcounts
spaces because pdftotext fragments Arabic words): within a line, merge
fragments whose gap is < 1.0 pt into one word; inter-word gaps are the
remaining gaps (>= ~3.5 pt). Then:

  natural = sum(word widths) + n_spaces * 5.078   (Simplified Arabic space, 16 pt)
  overrun = natural - 468                          (body line width)
  rendered_gap = (468 - sum(word widths)) / n_spaces   (justified line)
  word_ratio  = overrun / (last word width + 5.078)
  spaces_ratio = overrun / (n_spaces * 5.078)

Also re-verifies round 10's p13 23.2 pt figure and extracts para 275's
(W:p 275, 2110 chars) break pattern in Word vs WordCraft r22.
"""
import sys
import xml.etree.ElementTree as ET
from statistics import median

NS = '{http://www.w3.org/1999/xhtml}'
BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/'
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


def group_lines(page):
    rows = sorted(page, key=lambda w: (w[1], -w[0]))
    groups = []
    for w in rows:
        if groups and abs(w[1] - groups[-1][0][1]) <= 6:
            groups[-1].append(w)
        else:
            groups.append([w])
    return groups


def merge_words(frags):
    """frags in RTL visual order (xMin descending). Merge fragments with
    gap < 1.0 pt into one word. Returns list of (xMin, xMax, text)."""
    words = []
    for f in frags:
        x0, x1, t = f[0], f[2], f[4]
        if words and words[-1][0] - x1 < 1.0:
            # same word: extend leftwards
            px0, px1, pt = words[-1]
            words[-1] = (x0, px1, pt + t)
        else:
            words.append((x0, x1, t))
    return words


def analyse_line(words):
    """words in RTL visual order. Returns dict or None if not a full line."""
    if len(words) < 2:
        return None
    widths = [w[1] - w[0] for w in words]
    n_spaces = len(words) - 1
    s = sum(widths)
    natural = s + n_spaces * SPACE
    overrun = natural - LINE_W
    rendered_gap = (LINE_W - s) / n_spaces if n_spaces else 0.0
    last_w = widths[-1]  # leftmost = last in RTL visual order
    return {
        'n': len(words), 'sum_w': s, 'natural': natural, 'overrun': overrun,
        'gap': rendered_gap, 'last_w': last_w,
        'last_ws': last_w + SPACE,
        'word_ratio': overrun / (last_w + SPACE) if overrun > 0 else 0.0,
        'spaces_ratio': overrun / (n_spaces * SPACE) if overrun > 0 else 0.0,
        'first': words[0][2], 'last': words[-1][2],
    }


def is_body_line(frags, words):
    if len(words) < 5:
        return False
    xs0 = min(f[0] for f in frags)
    xs1 = max(f[2] for f in frags)
    if xs1 - xs0 < 440 or xs0 > 80 or xs1 < 530:
        return False
    hs = [f[3] - f[1] for f in frags]
    mh = median(hs)
    # pdftotext bbox height is the font's ascent+descent: Simplified Arabic
    # 16 pt -> 26.5 pt; 11 pt table text -> 18.2 pt; 10 pt footnotes -> 16.6 pt.
    return 24.0 <= mh <= 28.0


def main():
    wp = load(R11 + 'word-bbox.xml')
    stats = []
    p13_line = None
    for pi, page in enumerate(wp, start=1):
        for gl in group_lines(page):
            frags = sorted(gl, key=lambda w: -w[0])
            words = merge_words(frags)
            if not is_body_line(gl, words):
                continue
            a = analyse_line(words)
            if a is None:
                continue
            a['page'] = pi
            a['y'] = gl[0][1]
            stats.append(a)
            if pi == 13 and abs(gl[0][1] - 298.3) < 8:
                p13_line = a
    print(f'justified body lines: {len(stats)}')
    shrunk = [s for s in stats if s['overrun'] > 0.5]
    print(f'lines with overrun > 0.5 pt (shrunk): {len(shrunk)} / {len(stats)} '
          f'({100.0 * len(shrunk) / max(1, len(stats)):.0f}%)')
    if shrunk:
        print(f'overrun: max {max(s["overrun"] for s in shrunk):.1f} pt, '
              f'median {median(s["overrun"] for s in shrunk):.1f}')
        print(f'rendered gap: min {min(s["gap"] for s in shrunk):.2f} pt, '
              f'median {median(s["gap"] for s in shrunk):.2f}')
        print(f'word_ratio (overrun/last word+space): max '
              f'{max(s["word_ratio"] for s in shrunk):.3f}, '
              f'median {median(s["word_ratio"] for s in shrunk):.3f}')
        print(f'spaces_ratio (overrun/spaces): max '
              f'{max(s["spaces_ratio"] for s in shrunk):.3f}, '
              f'median {median(s["spaces_ratio"] for s in shrunk):.3f}')
        # top overruns
        print('--- top 10 overruns (Word accepted) ---')
        for s in sorted(shrunk, key=lambda s: -s['overrun'])[:10]:
            print(f'  p{s["page"]:3d} y={s["y"]:6.1f} n={s["n"]:2d} overrun={s["overrun"]:6.1f} '
                  f'gap={s["gap"]:.2f} word_ratio={s["word_ratio"]:.3f} '
                  f'spaces_ratio={s["spaces_ratio"]:.3f} last={s["last"]!r}({s["last_w"]:.1f}) '
                  f'| {s["first"][:12]}...{s["last"][:12]}')
        print('--- top 10 word_ratios (Word accepted) ---')
        for s in sorted(shrunk, key=lambda s: -s['word_ratio'])[:10]:
            print(f'  p{s["page"]:3d} y={s["y"]:6.1f} n={s["n"]:2d} overrun={s["overrun"]:6.1f} '
                  f'gap={s["gap"]:.2f} word_ratio={s["word_ratio"]:.3f} '
                  f'spaces_ratio={s["spaces_ratio"]:.3f} last={s["last"]!r}({s["last_w"]:.1f})')
    if p13_line:
        print('--- p13 y~298.3 re-verification ---')
        print(f'  n={p13_line["n"]} sum_w={p13_line["sum_w"]:.1f} '
              f'natural={p13_line["natural"]:.1f} overrun={p13_line["overrun"]:.1f} '
              f'gap={p13_line["gap"]:.2f} last={p13_line["last"]!r}({p13_line["last_w"]:.1f}) '
              f'word_ratio={p13_line["word_ratio"]:.3f} '
              f'spaces_ratio={p13_line["spaces_ratio"]:.3f}')
    else:
        print('--- p13 y~298.3 NOT FOUND as a body line ---')
        # dump all p13 lines for inspection
        for gl in group_lines(wp[12]):
            frags = sorted(gl, key=lambda w: -w[0])
            words = merge_words(frags)
            print(f'  p13 y={gl[0][1]:6.1f} frags={len(gl)} words={len(words)} '
                  f'span={max(f[2] for f in gl) - min(f[0] for f in gl):6.1f} '
                  f'first={words[0][2][:14] if words else ""!r}')


if __name__ == '__main__':
    main()
