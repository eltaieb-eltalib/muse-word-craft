#!/usr/bin/env python3
"""Round 10: does Word 2013 shrink spaces to fit a word (WC's space_room rule)?

For each Word line on a page, take the words on that line (Word bbox),
look up each word's width from the WC bbox (WC shaping is verified correct;
Word's bbox has cmap artifacts, e.g. 'لمنت' for 'لمنتج'), and compute:

  natural_total = sum(word widths) + n_gaps * 5.08   (Simplified Arabic space, 16pt)
  overrun = natural_total + next_word_width + 5.08 - 468   (next word = first word of next line)
  room    = min((n_gaps+1)*5.08*0.25, next_word_width*0.355)  (WC's space_room)

If overrun <= room, WC's rule says the next word FITS on the line (by shrinking
spaces) — but Word broke the line there. Counting those cases across the
document tells us whether Word 2013 shrinks to fit at all.
"""
import sys
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher
from statistics import median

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


def width_table(wc_page):
    """word text -> median width across the page (WC shaping is correct)."""
    d = {}
    for w in wc_page:
        d.setdefault(w[4], []).append(w[2] - w[0])
    return {k: median(v) for k, v in d.items()}


def analyse(page_no):
    wp = load(BASE + 'word-bbox.xml')
    cp = load(BASE + 'wordcraft-bbox.xml')
    wlines = lines(wp[page_no - 1])
    clines = lines(cp[page_no - 1])
    wt = width_table(cp[page_no - 1])
    # also fall back to the whole-document table for words not on this page
    print(f'=== Word p{page_no}: {len(wlines)} lines ===')
    n_fit_by_wc_rule = 0
    n_total = 0
    for li, gl in enumerate(wlines):
        if li + 1 >= len(wlines):
            break
        nxt = wlines[li + 1]
        # words in RTL order
        words = sorted(gl, key=lambda w: -w[0])
        widths = []
        missing = []
        for w in words:
            if w[4] in wt:
                widths.append(wt[w[4]])
            else:
                missing.append(w[4])
        if missing:
            print(f'  line y={gl[0][1]:.1f}: missing widths for {missing} — skip')
            continue
        n_gaps = len(words) - 1
        natural = sum(widths) + n_gaps * SPACE
        # next word = first word (rightmost) of next line
        nw = sorted(nxt, key=lambda w: -w[0])[0]
        nw_w = wt.get(nw[4])
        if nw_w is None:
            continue
        overrun = natural + nw_w + SPACE - LINE_W
        room = min((n_gaps + 1) * SPACE * 0.25, nw_w * 0.355)
        n_total += 1
        fits_wc = overrun <= room
        if fits_wc:
            n_fit_by_wc_rule += 1
        print(f'  line y={gl[0][1]:6.1f} n={len(words):2d} natural={natural:6.1f} '
              f'next={nw[4]!r}({nw_w:.1f}) overrun={overrun:+6.1f} room={room:5.1f} '
              f'{"WC-RULE-WOULD-FIT" if fits_wc else "no-fit"}')
    print(f'  -> {n_fit_by_wc_rule}/{n_total} Word line breaks where WC rule would fit the next word')


for p in [int(a) for a in sys.argv[1:]]:
    analyse(p)
