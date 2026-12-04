#!/usr/bin/env python3
"""Round 21 — split check: render every word in the combined WA table
(12 reps, Right-aligned, labelled) on the host and report which ones do NOT
merge to exactly 12 boxes (splitters like «قرارات», whose qaf detaches with
a >1 pt gap and corrupts the adjacent-diff word_arg and the analyser's box
counts). Also verifies the fragment-method word_arg against the WA table.
"""
import json, re, statistics, subprocess, sys
sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round20/scripts')
from probe_docx import new_doc, add_para
from analyze_word_probe import load_lines, line_text
from docx.enum.text import WD_ALIGN_PARAGRAPH
from collections import defaultdict

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round21/'

def label(doc, text):
    add_para(doc, text, WD_ALIGN_PARAGRAPH.LEFT, latin=True)

def main():
    wa = json.load(open(BASE + 'wa_all.json'))
    words = sorted(wa)
    doc = new_doc()
    for i, w in enumerate(words):
        label(doc, f'C{i+1:03d}')
        add_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.RIGHT)
    docx = BASE + 'splitcheck.docx'
    doc.save(docx)
    pdf = BASE + 'splitcheck.pdf'
    r = subprocess.run(['/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/target/release/wordcraft-cli',
                        'convert', docx, pdf], capture_output=True, text=True)
    print('render rc=', r.returncode)
    assert r.returncode == 0
    bbox = BASE + 'splitcheck-bbox.html'
    subprocess.run(['pdftotext', '-bbox', pdf, bbox], check=True)
    lines = load_lines(bbox)
    labels = {}
    for i, ln in enumerate(lines):
        txt = line_text(ln).strip()
        if re.fullmatch(r'[CLM]\d+', txt):
            labels[txt] = i
    splitters = []
    mismatches = []
    for i, w in enumerate(words):
        li = labels.get(f'C{i+1:03d}')
        j = li + 1
        content = []
        while j < len(lines) and not re.fullmatch(r'[CLM]\d+', line_text(lines[j]).strip()):
            content.append(lines[j]); j += 1
        nwords = sum(len(c['words']) for c in content)
        by_text = defaultdict(list)
        for c in content:
            for b in c['words']:
                by_text[b[2]].append(b[0])
        cands = []
        for txt, xs in by_text.items():
            xs = sorted(xs, reverse=True)
            if len(xs) >= 6:
                d = [xs[k] - xs[k + 1] for k in range(len(xs) - 1)]
                cands.append(statistics.median(d))
        frag = statistics.median(cands) if cands else None
        flag = ''
        if nwords != 12:
            splitters.append((w, nwords))
            flag = ' SPLITTER'
        if frag is not None and abs(frag - wa[w]) > 0.05:
            mismatches.append((w, wa[w], frag))
            flag += ' MISMATCH'
        if flag:
            print(f'{w:>12} n_words={nwords:2d} frag_wa={frag} table_wa={wa[w]}{flag}')
    print(f'splitters ({len(splitters)}): {splitters}')
    print(f'mismatches ({len(mismatches)}): {mismatches}')
    json.dump({'splitters': [w for w, _ in splitters]},
              open(BASE + 'splitters.json', 'w', encoding='utf-8'), ensure_ascii=False)

main()
