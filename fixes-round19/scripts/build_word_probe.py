#!/usr/bin/env python3
"""Round 19 — build the synthetic cap-factor probe for Word 2013.

Measures the shrink cap C(w) for Arabic words of controlled width: for each
test word W, a justified line of filler words + W, with the column width swept
in 1-twip (0.05 pt) steps via per-paragraph right indent. Word either fits W
on line 1 (overrun <= cap) or breaks before it. The transition indent gives
the cap. A trailing word T makes every probe paragraph exactly 2 lines, so
line 1 is always a full justified line (no last-line question). A separate
no-trailing section for «وتأتي» cross-checks whether Word shrinks a last line.

Host-measured word_arg (word + preceding space) at 16 pt Simplified Arabic,
from the wordcraft-cli render + bbox (fixes-round19/host-width-probe.pdf).
SPACE = 650/2048*16 = 5.078125 pt. COLUMN = 468 pt (Letter, 1" margins).
"""
import json, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from probe_docx import new_doc, add_para
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SPACE = 5.078125
COLUMN = 468.0
STEP = 0.05          # 1 twip
NSTEPS = 48          # sweep range 2.35 pt

# word -> word_arg (host-measured, 16 pt Simplified Arabic)
WA = {
 "من": 19.797, "في": 18.773, "ما": 15.055, "لا": 13.781, "إن": 16.805,
 "أن": 16.805, "هذا": 20.992, "التي": 25.023, "الذي": 27.312,
 "العمل": 32.414, "البحث": 35.500, "الناس": 32.422, "الوقت": 33.180,
 "وتأتي": 31.758, "معها،": 32.766, "المستقبل": 46.617, "التسويق": 43.094,
 "التواصل": 45.133, "القرار": 30.953, "كرؤية": 33.406, "لمنتج": 30.922,
 "الاجتماعية": 57.773, "المستهلكين": 58.648, "والإعلانات": 58.680,
 "الإعلانات": 54.109, "والمنتجات": 53.953, "المستهلك": 49.641,
 "للمنتج": 34.234,
}
TEST_WORDS = ["ما", "هذا", "التي", "وتأتي", "معها،", "البحث", "المستقبل", "الاجتماعية"]
FILLERS = ["العمل", "الناس", "هذا", "من"]   # preferred order (thesis-like first)
TRAIL = "من"

def design(word):
    """Pick (filler, N, tuning) so the sweep covers the predicted cap.
    Line 1 (W fits) = filler*N + tuning + W; X = natural - COLUMN at indent 0.
    Returns dict with X, filler, N, tuning, C_pred, spaces_cap."""
    warg = WA[word]
    c_pred = 0.355 * warg
    target_x = c_pred - 1.175   # sweep [X, X+2.35] covers C with 0.3 margin
    best = None
    for filler in FILLERS:
        f = WA[filler]
        for n in range(6, 31):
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
    add_para(doc, text, WD_ALIGN_PARAGRAPH.LEFT, latin=True)

def main():
    doc = new_doc()
    spec = {"space": SPACE, "column": COLUMN, "step_pt": STEP, "nsteps": NSTEPS,
            "blocks": []}
    # ---- calibration: each test word + each filler, repeated 12x, Right-aligned
    cal_words = list(dict.fromkeys(TEST_WORDS + FILLERS + [TRAIL]))
    for i, w in enumerate(cal_words):
        label(doc, f"C{i+1:02d}")
        add_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.RIGHT)
        spec["blocks"].append({"kind": "cal", "label": f"C{i+1:02d}", "word": w,
                               "word_arg_host": WA[w], "reps": 12})
    # ---- main section: with-trailing probes
    idx = 0
    for word in TEST_WORDS:
        d = design(word)
        for k in range(NSTEPS):
            idx += 1
            lab = f"L{idx:04d}"
            label(doc, lab)
            text = ' '.join([d["filler"]] * d["n_filler"] + [d["tuning"], word, TRAIL])
            p = add_para(doc, text, WD_ALIGN_PARAGRAPH.JUSTIFY)
            set_indent_twips(p, k)   # indent k twips = k*0.05 pt; overrun = X + k*0.05
            spec["blocks"].append({"kind": "main", "label": lab, "word": word,
                "design": d, "step": k, "indent_twips": k,
                "overrun": d["x"] + k * STEP})
    # ---- no-trailing cross-check for «وتأتي»
    d = design("وتأتي")
    for k in range(40):
        idx += 1
        lab = f"M{idx:04d}"
        label(doc, lab)
        text = ' '.join([d["filler"]] * d["n_filler"] + [d["tuning"], "وتأتي"])
        p = add_para(doc, text, WD_ALIGN_PARAGRAPH.JUSTIFY)
        set_indent_twips(p, k)
        spec["blocks"].append({"kind": "notrail", "label": lab, "word": "وتأتي",
            "design": d, "step": k, "indent_twips": k,
            "overrun": d["x"] + k * STEP})
    out = sys.argv[1] if len(sys.argv) > 1 else 'word-probe.docx'
    doc.save(out)
    with open(out.replace('.docx', '-spec.json'), 'w', encoding='utf-8') as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1)
    print('saved', out)
    for word in TEST_WORDS:
        d = design(word)
        print(f"{word:>12} warg={d['word_arg']:6.3f} Cpred={d['c_pred']:6.3f} "
              f"filler={d['filler']}x{d['n_filler']} tuning={d['tuning']} "
              f"X={d['x']:7.3f} sweep=[{d['x']:.2f},{d['x']+(NSTEPS-1)*STEP:.2f}] "
              f"spaces_cap={d['spaces_cap']:.2f}")
    print(f"blocks={len(spec['blocks'])}")

main()
