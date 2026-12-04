#!/usr/bin/env python3
"""Round 21 — build the synthetic probe for Word 2013: two sections.

Section A — n=13 word ladder (uniform filler «البحث», COLUMN=468):
  8 test words spanning word_arg 15-47 pt, 48 steps each, sweep centred on
  0.351 * word_arg. Pins f(13) precisely: each word brackets the cap to a
  0.05-pt interval, and the intersection over 8 words (plus round 20's two
  n=13 points) pins the common cap factor C to ~+-0.0002. Tests whether
  cap_pt is proportional to word_arg at fixed n (a common C) or whether a
  second factor (the word itself) shifts it.

Section B — thesis-line replications (COLUMN=470, separate section with
  right margin 70 pt so the sweep brackets the transition):
  the exact 13-word lines of para 275 L7 (p56) and para 282 L11 (p61) plus
  their test words («وتأتي», «التسويق») plus trailing «من». Measures the cap
  for the exact thesis line compositions at n=13. If the two caps differ
  (one < 0.35122, the other >= 0.35038), the line composition is the second
  factor; if both measure ~0.3515-0.3520, composition is not the factor.

Design: same as rounds 19/20 (justified paragraph, right indent in 1-twip
steps). Replication X cross-checks the fit log exactly (p56 X468=11.1643
vs fit-log 11.1641; p61 X468=15.1087 vs 15.1094).
Calibration blocks (12 reps, Right-aligned) for every word used as a test
word, filler, tuning word or trail, so the analyser measures Word-side
word_args. «قرارات» (the only splitter in the 88-word table) appears only
as a filler word inside the p61 replication line, never as a test/filler/
tuning word, so it cannot corrupt a verdict (its split only makes sig_l1
'unclear' for p61 blocks; sig_l2 and sig_tx stay reliable).

Host word_args (16 pt Simplified Arabic). SPACE = 650/2048*16 = 5.078125.
COLUMN ladder = 468 pt (Letter, 1" margins); COLUMN repl = 470 pt.
"""
import json, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
sys.path.insert(0, '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round20/scripts')
from probe_docx import new_doc, add_para
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round21/'
SPACE = 5.078125
COLUMN = 468.0
COLUMN_REPL = 470.0
STEP = 0.05
NSTEPS = 48
CENTER_F = 0.351
TRAIL = 'من'
FILLER = 'البحث'

WA = json.load(open(BASE + 'wa_all.json'))
# tuning pool: every WA word except the only splitter
SPLITTERS = set(json.load(open(BASE + 'splitters.json'))['splitters'])

LADDER_WORDS = ['ما', 'هذا', 'التي', 'السنة', 'وتأتي', 'العمل', 'التسويق']
# «المستقبل» dropped: at n=13 its word cap (0.351*46.617=16.36) sits 0.14 pt
# below the spaces cap (0.25*13*5.078=16.50), so the spaces cap would
# contaminate its transition; it was already measured cleanly at n=20 (r19).
# (line words, test word) for the two thesis lines
P56 = (['الحاجة', 'من', 'منبهات', 'داخلية', 'كالشعور', 'بالجوع،', 'أو', 'منبهات',
        'خارجية', 'كرؤية', 'إعلان', 'لمنتج', 'معين.'], 'وتأتي')
P61 = (['معلومات', 'قيمة', 'تساعد', 'المستهلكين', 'في', 'مقارنة', 'البدائل',
        'واتخاذ', 'قرارات', 'أكثر', 'استنارة.', 'وقد', 'ساهم'], 'التسويق')

def set_indent_twips(para, twips):
    pPr = para._p.get_or_add_pPr()
    ind = pPr.find(qn('w:ind'))
    if ind is None:
        ind = OxmlElement('w:ind')
        pPr.append(ind)
    ind.set(qn('w:right'), str(int(twips)))

def label(doc, text):
    add_para(doc, text, WD_ALIGN_PARAGRAPH.LEFT, latin=True)

def design_ladder(word):
    """Pick the tuning word so the 48-step sweep is centred on 0.351*word_arg.
    Line 1 = filler*12 + tuning + word; X = natural - COLUMN at indent 0."""
    warg = WA[word]
    c_pred = CENTER_F * warg
    target_x = c_pred - (NSTEPS - 1) * STEP / 2
    best = None
    for tuning, targ in WA.items():
        if tuning in (word, FILLER, TRAIL) or tuning in SPLITTERS:
            continue
        x = 12 * WA[FILLER] + targ + warg - SPACE - COLUMN
        spaces = 13 * SPACE
        if 0.25 * spaces < c_pred + 1.0:
            continue
        if not (c_pred - 2.3 <= x <= c_pred - 0.05):
            continue
        score = abs(x - target_x)
        if best is None or score < best[0]:
            best = (score, tuning, x)
    assert best, f'no ladder design for {word}'
    score, tuning, x = best
    return {'word': word, 'word_arg': warg, 'c_pred': c_pred, 'filler': FILLER,
            'filler_arg': WA[FILLER], 'n_filler': 12, 'tuning': tuning,
            'tuning_arg': WA[tuning], 'x': x,
            'spaces_cap': 0.25 * 13 * SPACE, 'n_words_line1': 14, 'n_spaces': 13}

def design_repl(line_words, test):
    """Replication design: line 1 = the 13 thesis words + test word.
    X computed at COLUMN_REPL (470); the fit-log cross-check is at 468."""
    warg = WA[test]
    c_pred = CENTER_F * warg
    s = sum(WA[w] for w in line_words) + warg
    x470 = s - SPACE - COLUMN_REPL
    x468 = s - SPACE - COLUMN
    return {'word': test, 'word_arg': warg, 'c_pred': c_pred,
            'filler': line_words[0], 'filler_arg': WA[line_words[0]],
            'n_filler': len(line_words), 'tuning': None, 'tuning_arg': None,
            'x': x470, 'x468': x468, 'line_words': line_words,
            'spaces_cap': 0.25 * 13 * SPACE, 'n_words_line1': 14, 'n_spaces': 13}

def main():
    designs = [design_ladder(w) for w in LADDER_WORDS]
    repls = [('p56', design_repl(*P56)), ('p61', design_repl(*P61))]
    cal_words = list(dict.fromkeys(
        [d['word'] for d in designs] + [FILLER] +
        [d['tuning'] for d in designs] + [TRAIL]))
    doc = new_doc()
    spec = {'space': SPACE, 'column': COLUMN, 'column_repl': COLUMN_REPL,
            'step_pt': STEP, 'nsteps': NSTEPS, 'blocks': []}
    # ---- calibration ----
    for i, w in enumerate(cal_words):
        lab = f'C{i+1:02d}'
        label(doc, lab)
        add_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.RIGHT)
        spec['blocks'].append({'kind': 'cal', 'label': lab, 'word': w,
                               'word_arg_host': WA[w], 'reps': 12})
    # ---- Section A: ladder ----
    idx = 0
    for d in designs:
        word = d['word']
        for k in range(NSTEPS):
            idx += 1
            lab = f'L{idx:04d}'
            label(doc, lab)
            text = ' '.join([FILLER] * 12 + [d['tuning'], word, TRAIL])
            p = add_para(doc, text, WD_ALIGN_PARAGRAPH.JUSTIFY)
            set_indent_twips(p, k)
            spec['blocks'].append({'kind': 'main', 'label': lab, 'word': word,
                'section': 'ladder', 'design': d, 'step': k, 'indent_twips': k,
                'overrun': d['x'] + k * STEP})
    # ---- Section B: replications (new section, COLUMN=470) ----
    sec = doc.add_section()
    sec.page_width = Pt(612)
    sec.page_height = Pt(792)
    sec.left_margin = Pt(72)
    sec.right_margin = Pt(72 - (COLUMN_REPL - COLUMN))  # 70 pt -> column 470
    sec.top_margin = Pt(72)
    sec.bottom_margin = Pt(72)
    ridx = 0
    for name, d in repls:
        word = d['word']
        for k in range(NSTEPS):
            ridx += 1
            lab = f'M{ridx:04d}'
            label(doc, lab)
            text = ' '.join(d['line_words'] + [word, TRAIL])
            p = add_para(doc, text, WD_ALIGN_PARAGRAPH.JUSTIFY)
            set_indent_twips(p, k)
            spec['blocks'].append({'kind': 'main', 'label': lab, 'word': word,
                'section': 'repl-' + name, 'design': d, 'step': k,
                'indent_twips': k, 'overrun': d['x'] + k * STEP})
    out = BASE + 'word-probe21.docx'
    doc.save(out)
    with open(BASE + 'word-probe21-spec.json', 'w', encoding='utf-8') as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1)
    print('saved', out)
    for d in designs:
        print(f"ladder {d['word']:>10} tuning={d['tuning']:>10} X={d['x']:7.3f} "
              f"sweep=[{d['x']:.2f},{d['x']+(NSTEPS-1)*STEP:.2f}] c_pred={d['c_pred']:.2f}")
    for name, d in repls:
        print(f"repl {name} test={d['word']:>10} X470={d['x']:7.3f} X468={d['x468']:.4f} "
              f"sweep=[{d['x']:.2f},{d['x']+(NSTEPS-1)*STEP:.2f}] c_pred={d['c_pred']:.2f}")
    print(f"blocks={len(spec['blocks'])} cal_words={cal_words}")

main()
