#!/usr/bin/env python3
"""Round 11: p21/p22 footnote-threshold measurement.

For pages 21/22/23 in Word and WordCraft r16 bbox XML, group words into
lines, classify body (16pt) vs footnote (10pt) by bbox height, and report
line counts, y positions, and the gap between the last body line and the
first footnote line — the numbers behind the notes_limit threshold.
"""
import sys
import xml.etree.ElementTree as ET
from statistics import median

NS = '{http://www.w3.org/1999/xhtml}'


def load_words(path):
    tree = ET.parse(path)
    pages = []
    for page in tree.getroot().iter(NS + 'page'):
        words = []
        for w in page.iter(NS + 'word'):
            words.append({
                'x': float(w.get('xMin')), 'y': float(w.get('yMin')),
                'x2': float(w.get('xMax')), 'y2': float(w.get('yMax')),
                't': (w.text or '').strip(),
            })
        pages.append(words)
    return pages


def lines_of(words):
    """Group words into lines by yMin (tolerance 3pt), return list of dicts."""
    rows = sorted(words, key=lambda w: (w['y'], w['x']))
    groups = []
    for w in rows:
        if groups and abs(w['y'] - groups[-1][0]['y']) <= 3.0:
            groups[-1].append(w)
        else:
            groups.append([w])
    out = []
    for g in groups:
        ys = [w['y'] for w in g]
        ye = [w['y2'] for w in g]
        hs = [w['y2'] - w['y'] for w in g]
        out.append({
            'y': median(ys), 'y2': median(ye), 'h': median(hs),
            'text': ' '.join(w['t'] for w in sorted(g, key=lambda w: -w['x'])),
            'n': len(g),
        })
    return out


def report(label, pages, pno):
    words = pages[pno - 1]
    lines = lines_of(words)
    body = [l for l in lines if l['h'] > 11.0]
    foot = [l for l in lines if l['h'] <= 11.0]
    print(f"--- {label} page {pno}: {len(body)} body lines, {len(foot)} footnote lines ---")
    for l in body:
        print(f"  body y={l['y']:7.2f} y2={l['y2']:7.2f} h={l['h']:5.2f} :: {l['text'][:60]}")
    for l in foot:
        print(f"  foot y={l['y']:7.2f} y2={l['y2']:7.2f} h={l['h']:5.2f} :: {l['text'][:80]}")
    if body and foot:
        gap = foot[0]['y'] - body[-1]['y2']
        print(f"  gap last-body-bottom -> first-foot-top: {gap:.2f} pt")
        print(f"  last body bottom: {body[-1]['y2']:.2f}; first foot top: {foot[0]['y']:.2f}")
    print()


if __name__ == '__main__':
    base = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round10/'
    word = load_words(base + 'word-bbox.xml')
    wc = load_words(base + 'wordcraft-bbox.xml')
    for pno in (21, 22, 23):
        report('Word     ', word, pno)
        report('WordCraft', wc, pno)
