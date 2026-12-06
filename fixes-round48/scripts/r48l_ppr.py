#!/usr/bin/env python3
"""Dump pPr for selected POM v5 body blocks to find what marks headings
vs body (keepNext? outlineLvl? numPr? spacing? ind?)."""
import zipfile
from lxml import etree

NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
z = zipfile.ZipFile('/home/hatch/workspace/win7/transfer/pom-v5.docx')
doc = etree.fromstring(z.read('word/document.xml'))
body = doc.find('w:body', NS)
kids = list(body)
want = {62, 65, 66, 104, 105, 106, 226, 227, 228, 229, 238, 239, 262, 263, 281}
for i, k in enumerate(kids):
    if i not in want:
        continue
    tag = etree.QName(k).localname
    txt = ''.join(k.itertext())[:44] if tag == 'p' else ''
    print(f'--- block {i} {tag} {txt!r}')
    if tag != 'p':
        continue
    ppr = k.find('w:pPr', NS)
    if ppr is None:
        print('    NO pPr')
        continue
    for ch in ppr:
        print('    ', etree.tostring(ch, encoding='unicode')[:300])
    # first run props
    runs = k.findall('w:r', NS)
    if runs:
        rpr = runs[0].find('w:rPr', NS)
        print('    first-run rPr:', etree.tostring(rpr, encoding='unicode')[:300] if rpr is not None else 'none')
