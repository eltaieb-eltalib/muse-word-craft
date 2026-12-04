#!/usr/bin/env python3
"""Round 19 — Latin cap-factor probe for Word 2013 (disambiguation).

The Arabic probe measured Word 2013's cap at ~0.344, but the upstream value
(Word for Mac, Latin) is 0.355. Two confounds: product (Mac vs Win) and script
(Arabic vs Latin). This probe measures the cap for LATIN words in Word 2013:
if it is ~0.344 the difference is the product; if ~0.355 it is the script.

Same design as the Arabic probe (build_word_probe.py): justified line of
filler + tuning + test word W + trailing word, column swept in 1-twip steps
via right indent. c_pred is centred between the two hypotheses (0.3495) so
the sweep covers both. Calibri 12 pt (Carlito on the host); SPACE = 2.713 pt
(Calibri/Carlito space at 12 pt); COLUMN = 468 pt (Letter, 1" margins).
"""
import json, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from probe_docx import new_doc_latin, add_latin_para
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SPACE = 2.713
COLUMN = 468.0
STEP = 0.05
NSTEPS = 48
C_MID = 0.3495   # midpoint of the 0.344 (Word 2013 Arabic) and 0.355 (Word for Mac Latin) hypotheses

WA = {
 "a": 8.461, "nn": 15.322, "the": 19.008, "line": 20.496, "and": 21.070,
 "text": 21.920, "with": 24.369, "nnnn": 27.932, "word": 28.107,
 "shrink": 32.408, "spaces": 35.197, "justified": 41.895, "different": 45.223,
 "between": 45.832, "paragraph": 52.887, "nnnnnnnn": 53.150,
 "measurement": 71.051, "nnnnnnnnnnnn": 78.369, "nnnnnnnnnnnnnnnn": 103.588,
}
TEST_WORDS = ["nn", "text", "nnnn", "word", "spaces", "justified"]
FILLERS = ["a", "nn", "the", "and"]
TRAIL = "nn"

def design(word):
    warg = WA[word]
    c_pred = C_MID * warg
    target_x = c_pred - 1.175
    best = None
    for filler in FILLERS:
        f = WA[filler]
        for n in range(6, 46):
            for tuning, targ in WA.items():
                if tuning in (word, filler, TRAIL):
                    continue
                x = n * f + targ + warg - SPACE - COLUMN
                spaces = (n + 1) * SPACE
                if 0.25 * spaces < c_pred + 2.0:
                    continue
                if not (c_pred - 2.05 <= x <= c_pred - 0.30):
                    continue
                score = abs(x - target_x)
                if best is None or score < best[0]:
                    best = (score, filler, n, tuning, x)
    assert best, f"no design for {word}"
    score, filler, n, tuning, x = best
    return {"word": word, "word_arg": warg, "c_pred": c_pred, "filler": filler,
            "filler_arg": WA[filler], "n_filler": n, "tuning": tuning,
            "tuning_arg": WA[tuning], "x": x,
            "spaces_cap": 0.25 * (n + 1) * SPACE, "n_words_line1": n + 2}

def set_indent_twips(para, twips):
    pPr = para._p.get_or_add_pPr()
    ind = pPr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        pPr.append(ind)
    ind.set(qn('w:right'), str(int(twips)))

def label(doc, text):
    add_latin_para(doc, text, WD_ALIGN_PARAGRAPH.LEFT, 10)

def main():
    doc = new_doc_latin(12)
    spec = {"space": SPACE, "column": COLUMN, "step_pt": STEP, "nsteps": NSTEPS,
            "c_mid": C_MID, "blocks": []}
    cal_words = list(dict.fromkeys(TEST_WORDS + FILLERS + [TRAIL]))
    for i, w in enumerate(cal_words):
        label(doc, f"C{i+1:02d}")
        add_latin_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.LEFT, 12)
        spec["blocks"].append({"kind": "cal", "label": f"C{i+1:02d}", "word": w,
                               "word_arg_host": WA[w], "reps": 12})
    idx = 0
    for word in TEST_WORDS:
        d = design(word)
        for k in range(NSTEPS):
            idx += 1
            lab = f"L{idx:04d}"
            label(doc, lab)
            text = ' '.join([d["filler"]] * d["n_filler"] + [d["tuning"], word, TRAIL])
            p = add_latin_para(doc, text, WD_ALIGN_PARAGRAPH.JUSTIFY, 12)
            set_indent_twips(p, k)
            spec["blocks"].append({"kind": "main", "label": lab, "word": word,
                "design": d, "step": k, "indent_twips": k,
                "overrun": d["x"] + k * STEP})
    d = design("word")
    for k in range(40):
        idx += 1
        lab = f"M{idx:04d}"
        label(doc, lab)
        text = ' '.join([d["filler"]] * d["n_filler"] + [d["tuning"], "word"])
        p = add_latin_para(doc, text, WD_ALIGN_PARAGRAPH.JUSTIFY, 12)
        set_indent_twips(p, k)
        spec["blocks"].append({"kind": "notrail", "label": lab, "word": "word",
            "design": d, "step": k, "indent_twips": k,
            "overrun": d["x"] + k * STEP})
    out = sys.argv[1] if len(sys.argv) > 1 else 'latin-probe.docx'
    doc.save(out)
    with open(out.replace('.docx', '-spec.json'), 'w', encoding='utf-8') as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1)
    print('saved', out)
    for word in TEST_WORDS:
        d = design(word)
        print(f"{word:>12} warg={d['word_arg']:6.3f} Cmid={d['c_pred']:6.3f} "
              f"filler={d['filler']}x{d['n_filler']} tuning={d['tuning']} "
              f"X={d['x']:7.3f} sweep=[{d['x']:.2f},{d['x']+(NSTEPS-1)*STEP:.2f}] "
              f"spaces_cap={d['spaces_cap']:.2f}")
    print(f"blocks={len(spec['blocks'])}")

main()
