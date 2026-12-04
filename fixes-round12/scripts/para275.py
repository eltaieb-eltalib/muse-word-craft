#!/usr/bin/env python3
"""Round 12 — para 275 (w:p 275, 2110 chars) break comparison: Word vs
WordCraft r22, line by line, with per-line shrink ratios.

Finds para 275's words in the Word and WC bbox word streams (normalised
matching, as in compute_metrics.py), then reports each of its lines:
break positions, overrun, rendered gap, word/spaces ratios.
"""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from statistics import median

NS = '{http://www.w3.org/1999/xhtml}'
R11 = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round11/'
SPACE = 5.078
LINE_W = 468.0


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.replace('\u0640', '')
    s = re.sub(r'[أإآٱ]', 'ا', s)
    s = s.replace('ة', 'ه').replace('ى', 'ي')
    s = re.sub(r'[^\w]', '', s)
    return s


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
    g = []
    for w in rows:
        if g and abs(w[1] - g[-1][0][1]) <= 6:
            g[-1].append(w)
        else:
            g.append([w])
    return g


def merge_words(frags):
    words = []
    for f in frags:
        x0, x1, t = f[0], f[2], f[4]
        if words and words[-1][0] - x1 < 1.0:
            px0, px1, pt = words[-1]
            words[-1] = (x0, px1, pt + t)
        else:
            words.append((x0, x1, t))
    return words


def para_words():
    z = zipfile.ZipFile('/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3.docx')
    from lxml import etree
    x = etree.fromstring(z.read('word/document.xml'))
    W = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    paras = x.findall('.//w:p', W)
    t = ''.join(e.text or '' for e in paras[275].findall('.//w:t', W))
    return t.split()


def line_stats(words):
    widths = [w[1] - w[0] for w in words]
    n = len(words)
    s = sum(widths)
    nsp = n - 1
    natural = s + nsp * SPACE
    overrun = natural - LINE_W
    gap = (LINE_W - s) / nsp if nsp else 0.0
    last_w = widths[-1]
    return {
        'n': n, 'overrun': overrun, 'gap': gap, 'last_w': last_w,
        'word_ratio': overrun / (last_w + SPACE) if overrun > 0 else 0.0,
        'spaces_ratio': overrun / (nsp * SPACE) if overrun > 0 else 0.0,
        'first': words[0][2], 'last': words[-1][2],
    }


def find_para_lines(pages, pw):
    """Return list of (page_no, y, line_stats, word_indices_in_para)."""
    # Build the full normalised word stream with positions.
    stream = []  # (page, y, word_text_norm, word_text, x0, x1)
    for pi, page in enumerate(pages, start=1):
        for gl in group_lines(page):
            frags = sorted(gl, key=lambda w: -w[0])
            for w in merge_words(frags):
                stream.append((pi, gl[0][1], norm(w[2]), w[2], w[0], w[1]))
    # Find the para's word sequence as a contiguous subsequence (normalised).
    pn = [norm(w) for w in pw]
    sn = [s[2] for s in stream]
    # longest prefix match starting at the para's first word
    start = None
    for i in range(len(sn)):
        if sn[i] == pn[0]:
            # try match
            ok = True
            for k in range(min(len(pn), len(sn) - i)):
                if sn[i + k] != pn[k]:
                    ok = False
                    break
            if ok:
                start = i
                break
    if start is None:
        print('  para 275 NOT FOUND in stream')
        return []
    # Walk the stream from start, assigning para words to lines.
    out = []
    idx = start
    k = 0
    while k < len(pn) and idx < len(stream):
        pi, y = stream[idx][0], stream[idx][1]
        line_words = []
        while idx < len(stream) and stream[idx][0] == pi and abs(stream[idx][1] - y) <= 6:
            if k < len(pn) and stream[idx][2] == pn[k]:
                line_words.append((stream[idx][4], stream[idx][5], stream[idx][3]))
                k += 1
                idx += 1
            elif k < len(pn):
                # fragment mismatch: skip a stream word that is not the next para word
                # (e.g. a page number or a word from another para on the same line)
                idx += 1
                break
            else:
                idx += 1
                break
        if line_words:
            out.append((pi, y, line_stats(line_words), k - len(line_words), k - 1))
        else:
            idx += 1
    return out


def main():
    pw = para_words()
    print(f'para 275: {len(pw)} words, first={pw[0]!r} last={pw[-1]!r}')
    for label, path in [('WORD', R11 + 'word-bbox.xml'),
                        ('WC r22', R11 + 'wordcraft-r22-bbox.xml')]:
        print(f'=== {label} ===')
        pages = load(path)
        lines = find_para_lines(pages, pw)
        for pi, y, st, k0, k1 in lines:
            print(f'  p{pi:3d} y={y:6.1f} words[{k0:3d}..{k1:3d}] n={st["n"]:2d} '
                  f'overrun={st["overrun"]:+6.1f} gap={st["gap"]:.2f} '
                  f'word_ratio={st["word_ratio"]:.3f} spaces_ratio={st["spaces_ratio"]:.3f} '
                  f'| {st["first"][:14]} ... {st["last"][:14]}')


if __name__ == '__main__':
    main()
