#!/usr/bin/env python3
"""Round 50 step 2a continued: what separates '2.x.1' (Word_asc 1883) from
'2.x' headings and from bold-other? Plus effective-font resolution for
option paras (styles.xml Normal + docDefaults + theme)."""
import json, re, zipfile
from xml.etree import ElementTree as ET
from collections import Counter, defaultdict

NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
def dy0(r): return (r.get('dys') or [0.0])[0]

z = zipfile.ZipFile('/home/hatch/workspace/win7/transfer/pom-v5.docx')
styles = ET.fromstring(z.read('word/styles.xml'))
print('=== styles.xml: Normal + Heading1 + docDefaults ===')
for s in styles.findall('w:style', NS):
    sid = s.get(W+'styleId')
    if sid in ('Normal', 'Heading1', 'Title'):
        print(f'--- style {sid} type={s.get(W+"type")}')
        print('   ', ET.tostring(s, encoding='unicode')[:600])
dd = styles.find('w:docDefaults', NS)
print('--- docDefaults:', ET.tostring(dd, encoding='unicode')[:500] if dd is not None else None)
try:
    theme = ET.fromstring(z.read('word/theme/theme1.xml'))
    print('--- theme major/minor latin:')
    for el in theme.iter():
        if el.tag.endswith('}latin'):
            print('   ', el.get('typeface'), el.attrib)
except KeyError:
    print('no theme')

print('\n=== bold POM rows by (sa, text-prefix class) ===')
def cls(t):
    t = (t or '').strip()
    if re.match(r'^\d+\.\d+\.\d+', t): return 'x.y.z'
    if re.match(r'^\d+\.\d+', t): return 'x.y'
    if re.match(r'^\d+\.', t): return 'x.'
    return 'other'
rows = [r for r in POM if r.get('bold_ex')]
print(f'bold n={len(rows)}')
g = defaultdict(list)
for r in rows: g[(cls(r.get('text')), r.get('sa'))].append(dy0(r))
for k in sorted(g):
    v = g[k]
    print(f'  {k}: n={len(v)} dy0 median={sorted(v)[len(v)//2]:+.3f} range {min(v):+.3f}..{max(v):+.3f}')

print('\n=== all x.y rows (2.x headings) ===')
for r in POM:
    t = (r.get('text') or '').strip()
    if re.match(r'^\d+\.\d+ ', t) and not re.match(r'^\d+\.\d+\.\d+', t):
        print(f"  p{r['page']} blk{r['block']} bold={r.get('bold_ex')} sa={r.get('sa')} dy0={dy0(r):+.3f} "
              f"size={r.get('size_ex')} text={t[:45]!r}")

print('\n=== 2.x.1: at_top / lines_above / prev_dec / next? ===')
for r in [x for x in POM if x.get('bold_ex') and x.get('sa') == 8.0]:
    print(f"  p{r['page']} blk{r['block']} at_top={r.get('at_top')} la={r.get('lines_above')} "
          f"prev_dec={r.get('prev_dec')} nlines={r.get('n_lines_chunk')} single={r.get('single_line_para')} "
          f"prev_type={r.get('prev_type')} prev_pstyle={r.get('prev_pstyle')} phi={r.get('phi_ex')} vmod={r.get('vmod_ex'):.3f}")
print('=== 2.x (x.y) same fields ===')
for r in POM:
    t = (r.get('text') or '').strip()
    if re.match(r'^\d+\.\d+ ', t) and not re.match(r'^\d+\.\d+\.\d+', t):
        print(f"  p{r['page']} blk{r['block']} at_top={r.get('at_top')} la={r.get('lines_above')} "
              f"prev_dec={r.get('prev_dec')} nlines={r.get('n_lines_chunk')} single={r.get('single_line_para')} "
              f"prev_type={r.get('prev_type')} prev_pstyle={r.get('prev_pstyle')} phi={r.get('phi_ex')} vmod={r.get('vmod_ex'):.3f}")

print('\n=== Word_asc candidates: 1883 vs font hhea asc ===')
print('  TNR asc 1825 + gap 87 = 1912 (WC); +gap/2 = 1868.5; 1883-1825 = 58 = 2/3*87')
print('  Arial asc 1854; 1883-1854 = 29; Calibri asc 1950? Cambria asc 1987? (check if present on host)')
