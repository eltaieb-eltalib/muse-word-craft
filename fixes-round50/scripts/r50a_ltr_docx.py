#!/usr/bin/env python3
"""Round 50 step 2a/2b: '2.x.1' rows + option rows in the POM docx.
- For the 7 '2.x.1' rows (bold, sa=8pt in features): find matching paras in
  pom-v5.docx by text; dump style, numPr, ind, jc, spacing, outlineLvl,
  first-run rFonts/bold/size. Compare with '2.x' headings (dy0~0.05-0.08).
- For the 64 option rows (sa=2.0, ind 454, sect 13): first char (U+25CB vs
  U+2610), first-run rFonts, pStyle, numPr.
"""
import json, re, zipfile
from xml.etree import ElementTree as ET

NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))

def dy0(r): return (r.get('dys') or [0.0])[0]

z = zipfile.ZipFile('/home/hatch/workspace/win7/transfer/pom-v5.docx')
root = ET.fromstring(z.read('word/document.xml'))
styles = ET.fromstring(z.read('word/styles.xml'))
# style defaults: rPr of a style by id
style_rpr = {}
for s in styles.findall('w:style', NS):
    sid = s.get(W+'styleId')
    rpr = s.find('w:rPr', NS)
    style_rpr[sid] = rpr

paras = root.findall('.//w:p', NS)
print(f'docx paras: {len(paras)}')

def pinfo(p):
    pPr = p.find('w:pPr', NS)
    d = {'style': None, 'numPr': None, 'ind': None, 'jc': None, 'spacing': None,
         'outline': None, 'keepNext': None, 'text': ''.join(p.itertext())}
    if pPr is not None:
        for tag, key in (('pStyle','style'), ('numPr','numPr'), ('ind','ind'),
                         ('jc','jc'), ('spacing','spacing'), ('outlineLvl','outline'),
                         ('keepNext','keepNext')):
            el = pPr.find('w:'+tag, NS)
            if el is not None:
                if tag == 'pStyle': d[key] = el.get(W+'val')
                elif tag == 'numPr':
                    il = el.find('w:ilvl', NS); nid = el.find('w:numId', NS)
                    d[key] = (nid.get(W+'val') if nid is not None else None,
                              il.get(W+'val') if il is not None else None)
                elif tag == 'keepNext': d[key] = True
                else: d[key] = dict(el.attrib)
    # first run props
    r = p.find('w:r', NS)
    if r is not None:
        rpr = r.find('w:rPr', NS)
        rf = {}
        if rpr is not None:
            f = rpr.find('w:rFonts', NS)
            if f is not None: rf = dict(f.attrib)
            rf['b'] = rpr.find('w:b', NS) is not None
            rf['bCs'] = rpr.find('w:bCs', NS) is not None
            sz = rpr.find('w:sz', NS)
            rf['sz'] = sz.get(W+'val') if sz is not None else None
        d['first_run'] = rf
    return d

# index paras by normalized text prefix
by_text = {}
for p in paras:
    t = ''.join(p.itertext()).strip()
    by_text.setdefault(t[:40], []).append(pinfo(p))

print('\n=== 2.x.1 rows (bold sa=8.0) ===')
sub = [r for r in POM if r.get('bold_ex') and r.get('sa') == 8.0]
print(f'n={len(sub)}')
for r in sub:
    t = (r.get('text') or '').strip()
    print(f"  p{r['page']} blk{r['block']} dy0={dy0(r):+.3f} text={t[:50]!r}")
    for pi in by_text.get(t[:40], []):
        print(f"      docx: style={pi['style']} numPr={pi['numPr']} ind={pi['ind']} jc={pi['jc']} "
              f"spacing={pi['spacing']} outline={pi['outline']} keepNext={pi['keepNext']} first_run={pi.get('first_run')}")

print('\n=== 2.x headings for comparison (bold, sa!=8, Heading1?) ===')
heads = [r for r in POM if r.get('pstyle') == 'Heading1']
print(f'Heading1 n={len(heads)}')
for r in heads[:12]:
    t = (r.get('text') or '').strip()
    print(f"  p{r['page']} blk{r['block']} dy0={dy0(r):+.3f} sa={r.get('sa')} text={t[:50]!r}")
    for pi in by_text.get(t[:40], []):
        print(f"      docx: style={pi['style']} numPr={pi['numPr']} ind={pi['ind']} jc={pi['jc']} "
              f"spacing={pi['spacing']} outline={pi['outline']} keepNext={pi['keepNext']} first_run={pi.get('first_run')}")

print('\n=== option rows (sa=2.0, non-bold) ===')
opt = [r for r in POM if r.get('sa') == 2.0 and not r.get('bold_ex')]
print(f'n={len(opt)}')
from collections import Counter
firstchars = Counter()
for r in opt:
    t = (r.get('text') or '').strip()
    if t: firstchars[t[0]] += 1
print('  first chars in features text:', {f'U+{ord(c):04X} {c!r}': n for c, n in firstchars.items()})
# docx side: find paras whose text starts with circle/box
circ = box = 0
circ_fonts = Counter(); box_fonts = Counter()
for p in paras:
    t = ''.join(p.itertext()).strip()
    if not t: continue
    if t[0] in ('\u25cb', '\u2610'):
        pi = pinfo(p)
        fr = pi.get('first_run', {})
        key = (fr.get(W+'ascii'), fr.get(W+'hAnsi'), fr.get(W+'cs'))
        if t[0] == '\u25cb':
            circ += 1; circ_fonts[key] += 1
        else:
            box += 1; box_fonts[key] += 1
print(f'  docx paras starting with U+25CB: {circ}, fonts(ascii,hAnsi,cs): {dict(circ_fonts)}')
print(f'  docx paras starting with U+2610: {box}, fonts: {dict(box_fonts)}')
# sample option para full info
shown = 0
for p in paras:
    t = ''.join(p.itertext()).strip()
    if t and t[0] in ('\u25cb', '\u2610') and shown < 3:
        pi = pinfo(p)
        print(f"  sample {t[0]}: style={pi['style']} numPr={pi['numPr']} ind={pi['ind']} jc={pi['jc']} "
              f"spacing={pi['spacing']} keepNext={pi['keepNext']} first_run={pi.get('first_run')} text={t[:45]!r}")
        shown += 1
# numbering.xml: what do the numIds used by 2.x.1 / options resolve to?
try:
    num = ET.fromstring(z.read('word/numbering.xml'))
    print('\nnumbering.xml present; numIds:', [n.get(W+'numId') for n in num.findall('w:num', NS)][:10])
except KeyError:
    print('\nno numbering.xml')
