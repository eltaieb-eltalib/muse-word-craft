#!/usr/bin/env python3
"""Round 21 — host calibration for the thesis-line words missing from the
round-19/20 word_arg table, at 16 pt Simplified Arabic.

Words: the 20 words on the two replication lines (para 275 L7, para 282 L11)
whose host word_arg is not yet measured. Method identical to rounds 19/20:
each word repeated 12x, Right-aligned, rendered with wordcraft-cli;
word_arg = median of adjacent bbox x0 differences.
Labels (C01..) group each word's content lines, so a word that wraps to
two lines cannot misalign the measurement (the round-20 analyser's logic).
"""
import json, re, statistics, subprocess, sys
sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round20/scripts')
from probe_docx import new_doc, add_para
from analyze_word_probe import load_lines, line_text
from docx.enum.text import WD_ALIGN_PARAGRAPH

def label(doc, text):
    add_para(doc, text, WD_ALIGN_PARAGRAPH.LEFT, latin=True)

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round21/'
WORDS = ['أكثر', 'أو', 'إعلان', 'استنارة.', 'البدائل', 'الحاجة', 'بالجوع،',
         'تساعد', 'خارجية', 'داخلية', 'ساهم', 'قرارات', 'قيمة', 'كالشعور',
         'معلومات', 'معين.', 'مقارنة', 'منبهات', 'واتخاذ', 'وقد']

def main():
    doc = new_doc()
    for i, w in enumerate(WORDS):
        lab = f'C{i+1:02d}'
        label(doc, lab)
        add_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.RIGHT)
    docx = BASE + 'cal21.docx'
    doc.save(docx)
    pdf = BASE + 'cal21.pdf'
    r = subprocess.run(['/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/target/release/wordcraft-cli',
                        'convert', docx, pdf], capture_output=True, text=True)
    print('render rc=', r.returncode, r.stderr[-300:] if r.stderr else '')
    assert r.returncode == 0, 'wordcraft-cli failed'
    bbox = BASE + 'cal21-bbox.html'
    subprocess.run(['pdftotext', '-bbox', pdf, bbox], check=True)
    lines = load_lines(bbox)
    labels = {}
    for i, ln in enumerate(lines):
        txt = line_text(ln).strip()
        if re.fullmatch(r'[CLM]\d+', txt):
            labels[txt] = i
    print(f'lines={len(lines)} labels={len(labels)}')
    wa = {}
    for i, w in enumerate(WORDS):
        lab = f'C{i+1:02d}'
        li = labels.get(lab)
        assert li is not None, f'label {lab} missing'
        j = li + 1
        content = []
        while j < len(lines):
            if re.fullmatch(r'[CLM]\d+', line_text(lines[j]).strip()):
                break
            content.append(lines[j])
            j += 1
        diffs = []
        for c in content:
            xs = [b[0] for b in c['words']]
            diffs += [xs[k] - xs[k + 1] for k in range(len(xs) - 1)]
        wa[w] = statistics.median(diffs) if diffs else None
        nwords = sum(len(c['words']) for c in content)
        print(f'{w:>10} n_lines={len(content)} n_words={nwords:2d} n_diffs={len(diffs):2d} word_arg={wa[w]}')
    with open(BASE + 'wa21.json', 'w', encoding='utf-8') as fh:
        json.dump(wa, fh, ensure_ascii=False, indent=1)
    print('saved', BASE + 'wa21.json')

main()
