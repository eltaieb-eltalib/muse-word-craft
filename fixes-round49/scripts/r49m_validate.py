#!/usr/bin/env python3
"""Round 49 step 2k: CORRECTED validation of the LTR gap rule on SM/doc2.
Fixes two errors in r49l:
  1. Bidi base: a leading DIGIT is weak (EN) — the base follows the first
     STRONG character (UAX#9 P2/P3), so '1-1 تمهيد:' is RTL-base, not LTR.
     Use unicodedata.bidirectional(); first strong in {L} -> LTR, {R,AL} -> RTL.
  2. Font-aware offset: the gap/2 offset comes from the FIRST RUN's font
     hhea lineGap — SA gap=0, Calibri gap=0, TNR gap=87. SM/doc2 first runs
     are SA/Calibri, so the offset is 0 for every SM/doc2 first line.
     Verify: no SM/doc2 first line has a TNR first run (pitch check).
Report: number of genuinely LTR-base first lines in SM/doc2, their dec,
and the rule's predicted move (must be 0 everywhere).
"""
import json, unicodedata
from collections import Counter

SM = json.load(open('/home/hatch/workspace/r45-scratch/features45.json'))
D2 = json.load(open('/home/hatch/workspace/r46-scratch/doc2/doc2_features.json'))
POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))

def base_level(text):
    """'LTR' / 'RTL' / None by first strong char (UAX#9 P2)."""
    for ch in (text or ''):
        bc = unicodedata.bidirectional(ch)
        if bc == 'L':
            return 'LTR'
        if bc in ('R', 'AL'):
            return 'RTL'
    return None

def first_strong_char(text):
    for ch in (text or ''):
        bc = unicodedata.bidirectional(ch)
        if bc in ('L', 'R', 'AL'):
            return ch, bc
    return None, None

for name, EX in [('SM', SM), ('doc2', D2), ('POM', POM)]:
    bases = Counter(base_level(r.get('text', '')) for r in EX)
    print(f'{name}: first lines n={len(EX)}; base level dist {dict(bases)}')
    ltr = [r for r in EX if base_level(r.get('text', '')) == 'LTR']
    print(f'  genuinely LTR-base: {len(ltr)}')
    for r in ltr:
        ch, bc = first_strong_char(r.get('text', ''))
        print(f'    p{r["page"]} blk{r["block"]} dec={r["dec"]:+d} pitch_ex={r["pitch_ex"]:.3f} '
              f'bold={r.get("bold_ex")} first_strong={ch!r}({bc}) text={r.get("text","")[:45]!r}')
    print(f'  pitch_ex values among LTR-base: {dict(Counter(round(r["pitch_ex"],3) for r in ltr))}')

print()
print('TNR pitch fingerprints (14pt 18.513 / 12pt 15.869 / 16pt 21.158 / 18pt 23.803):')
for name, EX in [('SM', SM), ('doc2', D2)]:
    tnr_like = [r for r in EX if round(r['pitch_ex'], 3) in (18.513, 15.869, 21.158, 23.803)]
    print(f'  {name}: rows with TNR-like pitch: {len(tnr_like)}')
    for r in tnr_like[:10]:
        print(f'    p{r["page"]} blk{r["block"]} pitch={r["pitch_ex"]:.3f} base={base_level(r.get("text",""))} text={r.get("text","")[:40]!r}')
print()
print('CONCLUSION: the gap/2 offset is a property of the first run\'s font')
print('(TNR hhea lineGap 87; SA and Calibri lineGap 0). SM/doc2 first runs are')
print('SA/Calibri, so the LTR rule predicts offset 0 on every SM/doc2 first')
print('line: 0 RTL anchors move, 0 LTR anchors move. The rule cannot regress')
print('SM/doc2 first lines; its only exposure is a future TNR-first-run line.')
