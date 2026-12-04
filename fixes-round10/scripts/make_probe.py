#!/usr/bin/env python3
"""Round 10 probe: WC's natural space advance + shrink-to-fit decision.

Builds a minimal docx (Letter, 1in margins) with two 16pt Simplified Arabic
RTL paragraphs:
  P1: jc=right (not justified) — gaps in the render ARE the natural space.
  P2: jc=both (justified) — the exact words of Word p56 line 3 + 'وتأتي' +
      following words, so the first line's break decision reproduces the
      thesis case: Word breaks before 'وتأتي', WC (r15) fits it.
"""
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()
sec = doc.sections[0]
sec.page_width = Inches(8.5)
sec.page_height = Inches(11)
for m in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
    setattr(sec, m, Inches(1))

def rtl_para(text, jc):
    p = doc.add_paragraph()
    p.alignment = jc
    pPr = p._p.get_or_add_pPr()
    bidi = OxmlElement('w:bidi'); bidi.set(qn('w:val'), '1'); pPr.append(bidi)
    spacing = OxmlElement('w:spacing')
    spacing.set(qn('w:line'), '240'); spacing.set(qn('w:lineRule'), 'auto')
    pPr.append(spacing)
    r = p.add_run(text)
    rPr = r._r.get_or_add_rPr()
    for tag, val in (('w:rFonts', None),):
        pass
    rf = OxmlElement('w:rFonts')
    rf.set(qn('w:ascii'), 'Simplified Arabic')
    rf.set(qn('w:hAnsi'), 'Simplified Arabic')
    rf.set(qn('w:cs'), 'Simplified Arabic')
    rPr.append(rf)
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '32'); rPr.append(sz)
    szCs = OxmlElement('w:szCs'); szCs.set(qn('w:val'), '32'); rPr.append(szCs)
    rtl = OxmlElement('w:rtl'); rtl.set(qn('w:val'), '1'); rPr.append(rtl)
    return p

# P1: not justified — measure the natural space
rtl_para('الحاجة من منبهات داخلية كالشعور بالجوع', WD_ALIGN_PARAGRAPH.RIGHT)
# P2: justified — Word p56 line 3 words + وتأتي + continuation
rtl_para('الحاجة من منبهات داخلية كالشعور بالجوع أو منبهات خارجية كرؤية إعلان لمنتج معين وتأتي بعدها مرحلة البحث عن المعلومات حيث يبدأ المستهلك بالبحث عن معلومات حول المنتجات والخدمات التي يمكن أن تلبي حاجته',
         WD_ALIGN_PARAGRAPH.JUSTIFY)

doc.save('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round10/probe-space.docx')
print('saved probe-space.docx')
