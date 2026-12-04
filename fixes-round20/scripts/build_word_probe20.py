#!/usr/bin/env python3
"""Round 20 — build the synthetic cap-dependence probe for Word 2013.

Question: what does Word 2013's per-word shrink cap depend on? Round 19
measured caps 0.3439-0.3493 across 8 Arabic words; the only outlier («التي»,
0.3493) also had by far the fewest spaces on its line (14 vs 20-22), and the
p61 thesis line («التسويق», 13 spaces) needs >= 0.3504. A 1/n fit
(cap = 0.3356 + 0.1925/n) fits all 8 round-19 words to < 1 sweep step and
predicts p61 exactly (0.3504) — but n is confounded with the filler word
(«التي» used الناس, whose host-Word advance diff is the largest) and with
the line's total host-Word advance gap (delta_line). This probe varies ONE
candidate at a time:

  - space count n, same word, low-delta filler (البحث/من): «وتأتي» n=13,20,22
    and «التسويق» n=13,20,23 — if the cap rises at low n with a low-delta
    filler, n (not delta) drives it.
  - filler/delta at low n: «وتأتي» n=14 with الناس (delta_line ~0.55, the
    «التي» design) vs n=13 with البحث (delta_line ~0.10) — if both measure
    high, n drives it; if only الناس measures high, delta/filler drives it.
  - the p61 word: «التسويق» at n=13 (its thesis space count).
  - the round-19 outlier at high n: «التي» n=22 with من — if it drops to
    ~0.344, the outlier was n (or filler), not the word.
  - extreme delta at high n: «وتأتي» n=29 with ما (delta_line ~1.5) — if
    delta drives the cap this measures very high (~0.39); if n drives it,
    it measures low (~0.342).

Design: same as round 19 (justified paragraph, filler x N + tuning + W +
trailing «من», column swept in 1-twip steps via per-paragraph right indent),
but with an explicit (word, filler, N) per combination and a 64-step sweep
(3.15 pt) centred on 0.35 * word_arg, so the sweep covers caps 0.30-0.40.
Calibration blocks (12 reps, Right-aligned) for every word used, so
delta_line can be computed exactly for each probe line.

Host-measured word_arg (word + preceding space) at 16 pt Simplified Arabic.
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
NSTEPS = 64          # sweep range 3.15 pt
CENTER_F = 0.35      # sweep centred on 0.35 * word_arg

# word -> word_arg (host-measured, 16 pt Simplified Arabic). Round-19 table
# plus 40 new words measured in this round (host-probe20) to fill the
# tuning gaps (28-31, 36-43 pt).
WA = {
 "من": 19.797, "في": 18.773, "ما": 15.055, "لا": 13.781, "إن": 16.805,
 "أن": 16.805, "هذا": 20.992, "التي": 25.023, "الذي": 27.312,
 "العمل": 32.414, "البحث": 35.500, "الناس": 32.422, "الوقت": 33.180,
 "وتأتي": 31.758, "معها،": 32.766, "المستقبل": 46.617, "التسويق": 43.094,
 "التواصل": 45.133, "القرار": 30.953, "كرؤية": 33.406, "لمنتج": 30.922,
 "الاجتماعية": 57.773, "المستهلكين": 58.648, "والإعلانات": 58.680,
 "الإعلانات": 54.109, "والمنتجات": 53.953, "المستهلك": 49.641,
 "للمنتج": 34.234,
 "المنتج": 34.234, "المدرسة": 43.023, "الجامعة": 42.461, "الكتاب": 37.000,
 "البيت": 30.930, "المدينة": 37.219, "الدولة": 32.195, "الشركة": 37.625,
 "السوق": 35.281, "المتجر": 38.211, "الفندق": 34.516, "المطعم": 39.023,
 "النهر": 29.734, "البحر": 31.906, "الجبل": 32.188, "الشمس": 39.641,
 "القمر": 30.031, "الليل": 27.023, "النهار": 33.406, "الصباح": 41.828,
 "المساء": 36.773, "اليوم": 26.797, "الشهر": 34.320, "السنة": 30.102,
 "الزمن": 31.547, "اللغة": 27.320, "الأدب": 33.906, "الشعر": 34.320,
 "القصة": 35.445, "الهاتف": 38.203, "السيارة": 36.203, "القطار": 36.703,
 "المنتجات": 49.383, "الإنتاج": 37.586, "التطوير": 42.422,
 "التعليم": 34.539, "الخدمات": 46.969, "الإدارة": 34.234,
 "المبيعات": 47.211, "العملاء": 40.523,
}
TRAIL = "من"

# (test word, filler, N fillers) -> line 1 has N+2 words, N+1 spaces
COMBOS = [
    ("وتأتي", "البحث", 12),   # n=13, low delta -- the key n-test
    ("وتأتي", "الناس", 13),    # n=14, high delta -- filler/delta test
    ("وتأتي", "من", 21),       # n=22 -- round-19 replicate (control)
    ("وتأتي", "ما", 28),       # n=29, extreme delta -- delta discriminator
    ("التسويق", "البحث", 12),  # n=13 -- the p61 test
    ("التسويق", "هذا", 19),    # n=20
    ("التسويق", "في", 22),     # n=23
    ("التي", "هذا", 21),       # n=22 -- outlier control
]

def design(word, filler, n):
    """Pick the tuning word so the 64-step sweep covers the predicted cap.
    Line 1 (W fits) = filler*N + tuning + W; X = natural - COLUMN at indent 0.
    Returns dict with X, tuning, spaces_cap."""
    warg = WA[word]
    c_pred = CENTER_F * warg
    target_x = c_pred - (NSTEPS - 1) * STEP / 2   # centre sweep on c_pred
    best = None
    for tuning, targ in WA.items():
        if tuning in (word, filler, TRAIL):
            continue
        x = n * WA[filler] + targ + warg - SPACE - COLUMN
        spaces = (n + 1) * SPACE
        if 0.25 * spaces < c_pred + 1.0:
            continue   # word cap must bind, not the spaces cap
        if not (c_pred - 2.8 <= x <= c_pred - 0.2):
            continue
        score = abs(x - target_x)
        if best is None or score < best[0]:
            best = (score, tuning, x)
    assert best, f"no design for {word} filler={filler} N={n}"
    score, tuning, x = best
    return {"word": word, "word_arg": warg, "c_pred": c_pred, "filler": filler,
            "filler_arg": WA[filler], "n_filler": n, "tuning": tuning,
            "tuning_arg": WA[tuning], "x": x,
            "spaces_cap": 0.25 * (n + 1) * SPACE, "n_words_line1": n + 2,
            "n_spaces": n + 1}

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
    # design all combos first (so we know which tuning words to calibrate)
    designs = [design(w, f, n) for (w, f, n) in COMBOS]
    cal_words = list(dict.fromkeys(
        [d["word"] for d in designs] + [d["filler"] for d in designs] +
        [d["tuning"] for d in designs] + [TRAIL]))
    doc = new_doc()
    spec = {"space": SPACE, "column": COLUMN, "step_pt": STEP, "nsteps": NSTEPS,
            "blocks": []}
    # ---- calibration: each word used, repeated 12x, Right-aligned
    for i, w in enumerate(cal_words):
        lab = f"C{i+1:02d}"
        label(doc, lab)
        add_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.RIGHT)
        spec["blocks"].append({"kind": "cal", "label": lab, "word": w,
                               "word_arg_host": WA[w], "reps": 12})
    # ---- main section: with-trailing probes
    idx = 0
    for d in designs:
        word = d["word"]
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
    out = sys.argv[1] if len(sys.argv) > 1 else 'word-probe20.docx'
    doc.save(out)
    with open(out.replace('.docx', '-spec.json'), 'w', encoding='utf-8') as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1)
    print('saved', out)
    for d in designs:
        print(f"{d['word']:>12} filler={d['filler']:>6}x{d['n_filler']:<3} nsp={d['n_spaces']:<3} "
              f"tuning={d['tuning']:>10} X={d['x']:7.3f} sweep=[{d['x']:.2f},{d['x']+(NSTEPS-1)*STEP:.2f}] "
              f"spaces_cap={d['spaces_cap']:.2f} c_pred={d['c_pred']:.2f}")
    print(f"blocks={len(spec['blocks'])} cal_words={cal_words}")

main()
