#!/usr/bin/env python3
"""Round 50: keepNext / spacing-before / next-para for 2.x vs 2.x.1 in docx."""
import zipfile, re
from xml.etree import ElementTree as ET
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
z = zipfile.ZipFile('/home/hatch/workspace/win7/transfer/pom-v5.docx')
root = ET.fromstring(z.read('word/document.xml'))
paras = root.findall('.//w:p', NS)
def info(p):
    pPr = p.find('w:pPr', NS)
    d = {'keepNext': False, 'keepLines': False, 'sb': None, 'sa': None, 'style': None}
    if pPr is not None:
        d['keepNext'] = pPr.find('w:keepNext', NS) is not None
        d['keepLines'] = pPr.find('w:keepLines', NS) is not None
        sp = pPr.find('w:spacing', NS)
        if sp is not None:
            d['sb'] = sp.get(W+'before'); d['sa'] = sp.get(W+'after')
        ps = pPr.find('w:pStyle', NS)
        if ps is not None: d['style'] = ps.get(W+'val')
    return d
for i, p in enumerate(paras):
    t = ''.join(p.itertext()).strip()
    if re.match(r'^[123]\.\d+(\.\d+)? ', t):
        nxt = info(paras[i+1]) if i+1 < len(paras) else {}
        print(f"{t[:45]!r:50} keepNext={info(p)['keepNext']} keepLines={info(p)['keepLines']} "
              f"sb={info(p)['sb']} sa={info(p)['sa']} style={info(p)['style']} | next: {''.join(paras[i+1].itertext())[:30]!r} sa={nxt.get('sa')} sb={nxt.get('sb')}")
