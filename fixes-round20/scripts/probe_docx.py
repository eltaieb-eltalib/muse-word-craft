#!/usr/bin/env python3
"""Round 19 — shared probe-docx builder. The thesis body is 16 pt Simplified
Arabic with BOTH w:sz and w:szCs (Word/WordCraft take the complex-script size
for Arabic runs; sz alone renders at the 11 pt default)."""
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SIZE_PT = 16

def set_compat15(doc):
    settings = doc.settings.element
    compat = OxmlElement('w:compat')
    cs = OxmlElement('w:compatSetting')
    cs.set(qn('w:uri'), 'http://schemas.microsoft.com/office/word')
    cs.set(qn('w:name'), 'compatibilityMode')
    cs.set(qn('w:val'), '15')
    compat.append(cs)
    settings.append(compat)

def _szcs(rPr, size=SIZE_PT):
    for tag in ('w:sz', 'w:szCs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rPr.append(el)
        el.set(qn('w:val'), str(int(size * 2)))

def style_run(run, size=SIZE_PT):
    run.font.name = 'Simplified Arabic'
    run.font.size = Pt(size)
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rFonts.set(qn(a), 'Simplified Arabic')
    _szcs(rPr, size)
    rPr.append(OxmlElement('w:rtl'))

def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin = Inches(1)
    sec.right_margin = Inches(1)
    sec.top_margin = Inches(1)
    sec.bottom_margin = Inches(1)
    set_compat15(doc)
    st = doc.styles['Normal']
    st.font.name = 'Simplified Arabic'
    st.font.size = Pt(SIZE_PT)
    rPr = st.element.get_or_add_rPr()
    _szcs(rPr, SIZE_PT)
    return doc

def add_para(doc, text, align, size=SIZE_PT, right_indent_pt=None, latin=False):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    if right_indent_pt is not None:
        p.paragraph_format.right_indent = Pt(right_indent_pt)
    pPr = p._p.get_or_add_pPr()
    if not latin:
        bidi = OxmlElement('w:bidi')
        bidi.set(qn('w:val'), '1')
        pPr.append(bidi)
    r = p.add_run(text)
    if latin:
        r.font.name = 'Calibri'
        r.font.size = Pt(10)
    else:
        style_run(r, size)
    return p


def new_doc_latin(size=12):
    """LTR Calibri document (Latin cap probe). No bidi, no szCs — Latin takes
    its size from w:sz alone."""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11)
    sec.left_margin = Inches(1)
    sec.right_margin = Inches(1)
    sec.top_margin = Inches(1)
    sec.bottom_margin = Inches(1)
    set_compat15(doc)
    st = doc.styles['Normal']
    st.font.name = 'Calibri'
    st.font.size = Pt(size)
    return doc

def add_latin_para(doc, text, align, size=12, right_indent_pt=None):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    if right_indent_pt is not None:
        p.paragraph_format.right_indent = Pt(right_indent_pt)
    r = p.add_run(text)
    r.font.name = 'Calibri'
    r.font.size = Pt(size)
    return p
