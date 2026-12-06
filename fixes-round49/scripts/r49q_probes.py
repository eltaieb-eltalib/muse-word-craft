#!/usr/bin/env python3
"""Round 49 step 4: build probe34c + number-cell pitch probe + LTR option
separator (probe34d). Host-side ONLY — these docx files are NOT run in Word
here; a later round runs them in the Win7 VM and reads the Word baselines.

(a) probe34c — single-spaced bold SA16, 7 lines (closes the 26.602
    last-line drift question). probe34-A tested 115%/150% only, never
    single-spaced; doc2's drift class is single-spaced bold SA16
    (pitch 26.602, +0.069/line, last-line elevation). 2 classes
    (bold / regular control) x 4 anchor values (temhid space_after
    0/2/4/6 twips) = 8 pages. Each probe para has EXACTLY 7 lines,
    forced with <w:br/> so the line count is exact and every line's
    text is short enough to fit without wrapping. Bold runs set BOTH
    w:b and w:bCs, like the thesis. line=240 (1.0x), size 16.
    Caveat recorded, not tested: doc2's drift paras may also be in a
    LIST context; this probe tests spacing x bold only.
(b) probe34n — number-cell pitch probe. One table per page, header row
    + 6 data rows, 2 cols. Each data row's col-1 cell is a 2-line
    Calibri 11 number para ('12' + break + '%40.0') with the row's
    (before, after) in pt. P1: vAlign=center (probe33 geometry);
    P2: vAlign=top (separates pitch from centering — probe33b found
    top-aligned number first baselines sit AT floor, centered ones at
    floor-2.76). Candidates for Word's 18.00 pt pitch:
      A: (Calibri asc 10.474 + SA desc 5.258) x 1.15 = 18.09
         -> pitch CONSTANT 18.00 across all (before, after) rows.
      B: line height + before + after = 15.442 + b + a
         -> pitch TRACKS before+after (17.79 at (1.0,1.35)).
    Rows: (0,0), (1.0,1.35), (1.0,0), (0,1.35), (2.0,2.7), (0.5,0.5).
(c) probe34d — LTR option-branch separator (POM). TNR 14pt 1.15x LTR
    body paras, page-top, one variant per page:
      d1: 'o'-first line (U+25CB WHITE CIRCLE), no indent, sa=0
      d2: indented (ind left=454), sa=2.0pt (40 twips), NO circle
      d3: plain control (no indent, sa=0, no circle)
      d4: full POM-option geometry (circle + indent + sa=2.0)
    POM measured Word_asc 1852 for options vs 1867 regular body
    (dy0 ~0.05 vs ~0.30); the font attribution is UNPROVEN (TNR
    contains U+25CB; Arial lacks U+2610 yet those rows sit in the
    same cluster). Whichever of d1/d2 reproduces the low dy0
    identifies the mechanism: glyph vs indent/spacing.
"""
import json
from docx import Document
from docx.shared import Pt, Twips
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = '/home/hatch/workspace/r49-scratch'
LATIN = "The quick brown fox jumps over the lazy dog. 1234567890. "


def set_para(p, line=276, before=0, after=0, jc='both', ind_left=None, bidi=True):
    pPr = p._p.get_or_add_pPr()
    sp = OxmlElement('w:spacing')
    sp.set(qn('w:after'), str(after))
    sp.set(qn('w:before'), str(before))
    sp.set(qn('w:line'), str(line))
    sp.set(qn('w:lineRule'), 'auto')
    pPr.append(sp)
    j = OxmlElement('w:jc')
    j.set(qn('w:val'), jc)
    pPr.append(j)
    if ind_left is not None:
        ind = OxmlElement('w:ind')
        ind.set(qn('w:left'), str(ind_left))
        pPr.append(ind)
    if bidi:
        pPr.append(OxmlElement('w:bidi'))


def add_run(p, text, size, bold=False, cs_font='Simplified Arabic', latin=False):
    r = p.add_run(text)
    rPr = r._r.get_or_add_rPr()
    rf = OxmlElement('w:rFonts')
    rf.set(qn('w:cs'), cs_font)
    rf.set(qn('w:ascii'), cs_font if latin else 'Calibri')
    rf.set(qn('w:hAnsi'), cs_font if latin else 'Calibri')
    rPr.append(rf)
    for tag in ('w:szCs', 'w:sz'):
        sz = OxmlElement(tag)
        sz.set(qn('w:val'), str(size * 2))
        rPr.append(sz)
    if bold:
        rPr.append(OxmlElement('w:b'))
        rPr.append(OxmlElement('w:bCs'))
    if not latin:
        rPr.append(OxmlElement('w:rtl'))
    return r


def add_break_run(p):
    r = p.add_run()
    r._r.append(OxmlElement('w:br'))


def page_break(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    br = OxmlElement('w:br')
    br.set(qn('w:type'), 'page')
    run._r.append(br)


def one_line(doc, text, line=276, size=11, after=0, jc='both'):
    p = doc.add_paragraph()
    set_para(p, line, before=0, after=after, jc=jc)
    add_run(p, text, size)
    return p


def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Twips(12240)
    sec.page_height = Twips(15840)
    sec.top_margin = Twips(1440)
    sec.bottom_margin = Twips(1440)
    sec.left_margin = Twips(1440)
    sec.right_margin = Twips(1440)
    sec.header_distance = Twips(720)
    sec.footer_distance = Twips(720)
    return doc


# ================= (a) probe34c =================
LINES = ['اختبار', 'التسويق عبر وسائل التواصل', 'يؤثر في قرارات الشراء',
         'لدى المستهلكين في العصر الرقمي', 'ويغير أنماط الاستهلاك',
         'بشكل مستمر ومتواصل', 'في الأسواق المحلية والعالمية']
doc = new_doc()
pages = []
for bold in (True, False):
    for after in (0, 2, 4, 6):
        one_line(doc, 'تمهيد', after=after)
        p = doc.add_paragraph()
        set_para(p, line=240, before=0, after=0, jc='both')
        for i, txt in enumerate(LINES):
            if i:
                add_break_run(p)
            add_run(p, txt, 16, bold=bold)
        pages.append(f"{'bold' if bold else 'reg'} after={after}")
        page_break(doc)
doc.save(f'{OUT}/probe34c.docx')
json.dump(pages, open(f'{OUT}/probe34c-pages.json', 'w'))
print(f'probe34c.docx: {len(pages)} pages')
for i, pg in enumerate(pages, 1):
    print(f'  p{i}: {pg}')

# ================= (b) probe34n =================
ROWS = [(0, 0), (1.0, 1.35), (1.0, 0), (0, 1.35), (2.0, 2.7), (0.5, 0.5)]


def set_v(cell, val):
    tcPr = cell._tc.get_or_add_tcPr()
    v = OxmlElement('w:vAlign')
    v.set(qn('w:val'), val)
    tcPr.append(v)


def num_para(p, before_pt, after_pt):
    set_para(p, line=276, before=int(before_pt * 20), after=int(after_pt * 20), jc='center')
    r = p.add_run('12')
    rPr = r._r.get_or_add_rPr()
    rf = OxmlElement('w:rFonts')
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rf.set(qn(a), 'Calibri')
    rPr.append(rf)
    for tag in ('w:szCs', 'w:sz'):
        sz = OxmlElement(tag)
        sz.set(qn('w:val'), '22')
        rPr.append(sz)
    add_break_run(p)
    r2 = p.add_run('%40.0')
    rPr2 = r2._r.get_or_add_rPr()
    rf2 = OxmlElement('w:rFonts')
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rf2.set(qn(a), 'Calibri')
    rPr2.append(rf2)
    for tag in ('w:szCs', 'w:sz'):
        sz = OxmlElement(tag)
        sz.set(qn('w:val'), '22')
        rPr2.append(sz)


def build_num_table(doc, valign):
    anchor = doc.add_paragraph()
    set_para(anchor, line=276, after=0, jc='both')
    add_run(anchor, 'تمهيد', 11)
    t = doc.add_table(rows=7, cols=2)
    t.style = 'Table Grid'
    for col, txt in enumerate(('قبل / بعد', 'العدد')):
        hp = t.cell(0, col).paragraphs[0]
        set_para(hp, line=276, jc='center')
        add_run(hp, txt, 11)
    for i, (b, a) in enumerate(ROWS):
        set_v(t.cell(i + 1, 0), valign)
        set_v(t.cell(i + 1, 1), valign)
        lp = t.cell(i + 1, 0).paragraphs[0]
        set_para(lp, line=276, before=0, after=0, jc='center')
        add_run(lp, f'قبل {b} بعد {a}', 11)
        num_para(t.cell(i + 1, 1).paragraphs[0], b, a)


doc = new_doc()
build_num_table(doc, 'center')
page_break(doc)
build_num_table(doc, 'top')
doc.save(f'{OUT}/probe34n.docx')
print('probe34n.docx: 2 pages (P1 vAlign=center, P2 vAlign=top), rows (before,after) pt:')
for r in ROWS:
    print(f'  {r} -> cand A pitch 18.00 ; cand B pitch {15.442 + r[0] + r[1]:.3f}')

# ================= (c) probe34d =================
doc = new_doc()
pages = []
VARIANTS = [
    ('d1 circle-only', '\u25cb ', None, 0),
    ('d2 indent+sa-only', '', 454, 40),
    ('d3 plain control', '', None, 0),
    ('d4 full option geom', '\u25cb ', 454, 40),
]
for label, lead, ind, sa in VARIANTS:
    one_line(doc, 'temhid', after=0)
    p = doc.add_paragraph()
    set_para(p, line=276, before=0, after=sa, jc='both', ind_left=ind, bidi=False)
    r = p.add_run(lead + 'The patient feels pain after surgery. ')
    rPr = r._r.get_or_add_rPr()
    rf = OxmlElement('w:rFonts')
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rf.set(qn(a), 'Times New Roman')
    rPr.append(rf)
    for tag in ('w:szCs', 'w:sz'):
        sz = OxmlElement(tag)
        sz.set(qn('w:val'), '28')
        rPr.append(sz)
    add_break_run(p)
    r2 = p.add_run(LATIN * 4)
    rPr2 = r2._r.get_or_add_rPr()
    rf2 = OxmlElement('w:rFonts')
    for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
        rf2.set(qn(a), 'Times New Roman')
    rPr2.append(rf2)
    for tag in ('w:szCs', 'w:sz'):
        sz = OxmlElement(tag)
        sz.set(qn('w:val'), '28')
        rPr2.append(sz)
    pages.append(label)
    page_break(doc)
doc.save(f'{OUT}/probe34d.docx')
json.dump(pages, open(f'{OUT}/probe34d-pages.json', 'w'))
print(f'probe34d.docx: {len(pages)} pages')
for i, pg in enumerate(pages, 1):
    print(f'  p{i}: {pg}')
print('WC prediction for all probe34d variants: same natural first baseline')
print('(engine has no per-type offset); Word dy0 decides: ~+0.30 = regular,')
print('~+0.05 = option-cluster. d1 low -> glyph; d2 low -> indent/spacing.')
