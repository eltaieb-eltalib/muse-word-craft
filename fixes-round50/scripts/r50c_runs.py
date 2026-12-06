#!/usr/bin/env python3
"""Round 50 step 2a: full run structure of 2.x.1 paras vs 2.x paras;
scan host fonts for hhea asc ratios ~0.9194 (1883/2048) and ~0.9043 (1852/2048)."""
import zipfile, glob
from xml.etree import ElementTree as ET
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z = zipfile.ZipFile('/home/hatch/workspace/win7/transfer/pom-v5.docx')
root = ET.fromstring(z.read('word/document.xml'))
paras = root.findall('.//w:p', NS)

def run_dump(p):
    out = []
    for r in p.findall('w:r', NS):
        rpr = r.find('w:rPr', NS)
        d = {}
        if rpr is not None:
            for tag in ('rFonts','b','bCs','i','iCs','sz','szCs','color','u'):
                el = rpr.find('w:'+tag, NS)
                if el is not None:
                    d[tag] = dict(el.attrib) if tag in ('rFonts','sz','szCs','color','u') else True
        t = ''.join(r.itertext())
        out.append((d, t))
    return out

for target in ('2.1.1 Distinguishing', '2.4.1 Assessment', '2.1 Concept of Pain', '2.4 Assessment and Management', '1.1 Background'):
    for p in paras:
        t = ''.join(p.itertext())
        if t.startswith(target):
            print(f'--- {target!r} (full text {t[:70]!r})')
            for d, rt in run_dump(p):
                print(f'    run {d} text={rt[:45]!r}')
            break
    else:
        print(f'--- {target!r} NOT FOUND')

print('\n=== host font hhea asc/upm scan (target ratios 0.9194, 0.9043) ===')
from fontTools.ttLib import TTFont
for f in sorted(glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) + glob.glob('/usr/share/fonts/**/*.otf', recursive=True)):
    try:
        ft = TTFont(f, fontNumber=0)
        ratio = ft['hhea'].ascent / ft['head'].unitsPerEm
        if abs(ratio - 0.9194) < 0.01 or abs(ratio - 0.9043) < 0.01:
            print(f'  {f}: asc={ft["hhea"].ascent} upm={ft["head"].unitsPerEm} ratio={ratio:.4f} gap={ft["hhea"].lineGap}')
    except Exception as e:
        pass
print('scan done')
