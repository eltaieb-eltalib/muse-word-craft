#!/usr/bin/env python3
"""Round 49 step 2g: dump raw XML of exemplar POM paras to find the
direct-formatting difference behind the dy0 groups:
  - regular body (dy0~0.30)
  - Heading1 regular '4.x' (dy0~0.07)
  - bold sub-heading '2.x.1' (dy0~0.20)
  - bold 16pt heading (dy0~0.04)
  - questionnaire option sa=2 (dy0~0.41)
  - TOC bold in-table (dy0~0.00)
Find each para by text match in document.xml and print its pPr + first runs.
"""
import zipfile, re
from xml.etree import ElementTree as ET

DOCX = '/home/hatch/workspace/pom-analysis/Knowledge and Attitudes of Nurses Regarding Postoperative Pain Management at Omdurman Teaching Hospital, Sudan, 2026.docx'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

z = zipfile.ZipFile(DOCX)
root = ET.fromstring(z.read('word/document.xml'))

def para_text(p):
    return ''.join(t.text or '' for t in p.iter(f'{W}t'))

targets = {
    'BODY reg': 'This study aimed to assess the knowledge and attitudes',
    'HEADING1 reg 4.x': '4.1 Characteristics of the Study Sample',
    'SUBHEAD bold 2.x.1': '2.1.1 Distinguishing Pain, Nociception,',
    'HEADING bold 16pt': 'CHAPTER TWO',
    'OPTION sa=2': 'Diploma in Nursing',
    'TOC bold': 'Chapter One',
}
all_paras = list(root.iter(f'{W}p'))
print(f'total paras in document.xml (incl. tables): {len(all_paras)}')
for label, frag in targets.items():
    hits = [p for p in all_paras if frag in para_text(p)]
    print(f'\n######## {label}: {len(hits)} hit(s) for {frag!r} ########')
    for p in hits[:2]:
        print(f'--- text: {para_text(p)[:80]!r}')
        pPr = p.find(f'{W}pPr')
        if pPr is not None:
            print(ET.tostring(pPr, encoding='unicode')[:1200])
        else:
            print('  (no pPr)')
        runs = p.findall(f'{W}r')[:3]
        for i, r in enumerate(runs):
            print(f'  run{i}: text={para_text(r)[:40]!r}')
            rPr = r.find(f'{W}rPr')
            if rPr is not None:
                print('    ' + ET.tostring(rPr, encoding='unicode')[:600])
