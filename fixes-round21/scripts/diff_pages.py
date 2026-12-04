"""Diff Word vs WordCraft layout text for given pages; also per-word drift from bbox XML."""
import sys, difflib, re
import xml.etree.ElementTree as ET

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round12/'

def pages(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    return txt.split('\x0c')

def norm(line):
    # collapse multiple spaces, strip
    return re.sub(r'\s+', ' ', line).strip()

def diff_page(p):
    w = pages(BASE + 'word-layout.txt')[p-1].splitlines()
    c = pages(BASE + 'wordcraft-layout.txt')[p-1].splitlines()
    print(f'===== PAGE {p}: Word {len(w)} lines, WC {len(c)} lines =====')
    sm = difflib.SequenceMatcher(None, [norm(x) for x in w], [norm(x) for x in c], autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        print(f'--- {tag} Word[{i1}:{i2}] WC[{j1}:{j2}] ---')
        for x in w[i1:i2]:
            print(f'  W: {x.rstrip()!r}')
        for x in c[j1:j2]:
            print(f'  C: {x.rstrip()!r}')

def bbox_words(path):
    """Return list of (text, x0, y0, x1, y1, page) from pdftotext -bbox XML."""
    NS = '{http://www.w3.org/1999/xhtml}'
    tree = ET.parse(path)
    out = []
    for pn, page in enumerate(tree.getroot().iter(NS + 'page'), 1):
        for word in page.iter(NS + 'word'):
            out.append((word.text or '', float(word.get('xMin')), float(word.get('yMin')),
                        float(word.get('xMax')), float(word.get('yMax')), pn))
    return out

def drift_page(p):
    w = [x for x in bbox_words(BASE + 'word-bbox.xml') if x[5] == p]
    c = [x for x in bbox_words(BASE + 'wordcraft-bbox.xml') if x[5] == p]
    print(f'===== PAGE {p} bbox: Word {len(w)} words, WC {len(c)} words =====')
    # match by order + text similarity is fragile (RTL garbling); match by y-band then x proximity
    # simple: for each Word word, find WC word with closest y0 (within 3pt) and closest x0
    import math
    used = set()
    rows = []
    for i, (t, x0, y0, x1, y1, _) in enumerate(w):
        best, bestd = None, 1e9
        for j, (t2, a0, b0, a1, b1, _) in enumerate(c):
            if j in used:
                continue
            dy = b0 - y0
            if abs(dy) > 4:
                continue
            d = abs(a0 - x0) + abs(dy) * 3
            if d < bestd:
                bestd, best = d, j
        if best is not None:
            used.add(best)
            t2, a0, b0, a1, b1, _ = c[best]
            rows.append((t, t2, a0 - x0, b0 - y0, y0))
    print(f'  matched {len(rows)}/{len(w)}')
    # print outliers: |dx|>3 or |dy|>3
    outs = [r for r in rows if abs(r[2]) > 3 or abs(r[3]) > 3]
    print(f'  outliers |dx|>3 or |dy|>3: {len(outs)}')
    for t, t2, dx, dy, y0 in sorted(outs, key=lambda r: r[4])[:40]:
        print(f'  y={y0:6.1f} dx={dx:6.1f} dy={dy:5.1f} W={t!r} C={t2!r}')
    # y-band summary: count of matched words per y band with mean dy
    from collections import defaultdict
    bands = defaultdict(list)
    for t, t2, dx, dy, y0 in rows:
        bands[round(y0 / 20) * 20].append((dx, dy))
    print('  y-band mean dx/dy (band: n, mean dx, mean dy):')
    for b in sorted(bands):
        xs = bands[b]
        print(f'    y~{b}: n={len(xs)} dx={sum(x[0] for x in xs)/len(xs):6.2f} dy={sum(x[1] for x in xs)/len(xs):5.2f}')

if __name__ == '__main__':
    for p in [int(x) for x in sys.argv[1:]]:
        diff_page(p)
        print()
        drift_page(p)
        print()
