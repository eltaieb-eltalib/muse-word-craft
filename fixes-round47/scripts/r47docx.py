#!/usr/bin/env python3
"""Round 47 shared docx paragraph-props extractor.

Extends r46e_build.para_props with: ind (left/right/firstLine/hanging),
numPr (numId/ilvl), outlineLvl, first-run szCs + rFonts (ascii/cs),
first-run color, and the FOLLOWING paragraph's props. Resolves style
inheritance for spacing/jc/ind/outlineLvl the same way r46e_build does.
"""
import zipfile
from xml.etree import ElementTree as ET

WURI = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

def local(tag):
    return tag.split('}')[1]

def load_docx(path):
    z = zipfile.ZipFile(path)
    zdoc = ET.fromstring(z.read('word/document.xml'))
    sroot = ET.fromstring(z.read('word/styles.xml'))
    styles = {}
    for st in sroot.findall('w:style', NS):
        sid = st.get(WURI + 'styleId')
        d = {'basedOn': None, 'name': None}
        nm = st.find('w:name', NS)
        if nm is not None:
            d['name'] = nm.get(WURI + 'val')
        based = st.find('w:basedOn', NS)
        if based is not None:
            d['basedOn'] = based.get(WURI + 'val')
        pPr = st.find('w:pPr', NS)
        if pPr is not None:
            j = pPr.find('w:jc', NS)
            d['jc'] = j.get(WURI + 'val') if j is not None else None
            s = pPr.find('w:spacing', NS)
            if s is not None:
                d['before'] = int(s.get(WURI + 'before')) if s.get(WURI + 'before') is not None else None
                d['after'] = int(s.get(WURI + 'after')) if s.get(WURI + 'after') is not None else None
                d['line'] = int(s.get(WURI + 'line')) if s.get(WURI + 'line') is not None else None
                d['lineRule'] = s.get(WURI + 'lineRule')
            else:
                d['before'] = d['after'] = d['line'] = d['lineRule'] = None
            ind = pPr.find('w:ind', NS)
            if ind is not None:
                d['ind_left'] = int(ind.get(WURI + 'left')) if ind.get(WURI + 'left') is not None else None
                d['ind_right'] = int(ind.get(WURI + 'right')) if ind.get(WURI + 'right') is not None else None
                d['ind_first'] = int(ind.get(WURI + 'firstLine')) if ind.get(WURI + 'firstLine') is not None else None
                d['ind_hang'] = int(ind.get(WURI + 'hanging')) if ind.get(WURI + 'hanging') is not None else None
            else:
                d['ind_left'] = d['ind_right'] = d['ind_first'] = d['ind_hang'] = None
            ol = pPr.find('w:outlineLvl', NS)
            d['outlineLvl'] = int(ol.get(WURI + 'val')) if ol is not None else None
            d['keepNext'] = pPr.find('w:keepNext', NS) is not None
            d['keepLines'] = pPr.find('w:keepLines', NS) is not None
            d['widowControl'] = pPr.find('w:widowControl', NS) is not None
        styles[sid] = d

    def style_lookup(sid, key):
        seen = set(); cur = sid
        while cur and cur not in seen:
            seen.add(cur)
            st = styles.get(cur)
            if not st:
                return None
            if st.get(key) is not None:
                return st[key]
            cur = st.get('basedOn')
        return None

    def on(x):
        if x is None:
            return None
        v = x.get(WURI + 'val')
        return v not in ('0', 'false', 'off')

    def para_props(el):
        pPr = el.find('w:pPr', NS)
        ps = None; jc = None; before = after = line = lineRule = None
        keepNext = keepLines = widow = False
        ind_left = ind_right = ind_first = ind_hang = None
        outlineLvl = None; numId = ilvl = None
        if pPr is not None:
            j = pPr.find('w:jc', NS)
            if j is not None:
                jc = j.get(WURI + 'val')
            s = pPr.find('w:spacing', NS)
            if s is not None:
                if s.get(WURI + 'before') is not None: before = int(s.get(WURI + 'before'))
                if s.get(WURI + 'after') is not None: after = int(s.get(WURI + 'after'))
                if s.get(WURI + 'line') is not None: line = int(s.get(WURI + 'line'))
                if s.get(WURI + 'lineRule') is not None: lineRule = s.get(WURI + 'lineRule')
            psx = pPr.find('w:pStyle', NS)
            if psx is not None:
                ps = psx.get(WURI + 'val')
            keepNext = pPr.find('w:keepNext', NS) is not None
            keepLines = pPr.find('w:keepLines', NS) is not None
            widow = pPr.find('w:widowControl', NS) is not None
            ind = pPr.find('w:ind', NS)
            if ind is not None:
                if ind.get(WURI + 'left') is not None: ind_left = int(ind.get(WURI + 'left'))
                if ind.get(WURI + 'right') is not None: ind_right = int(ind.get(WURI + 'right'))
                if ind.get(WURI + 'firstLine') is not None: ind_first = int(ind.get(WURI + 'firstLine'))
                if ind.get(WURI + 'hanging') is not None: ind_hang = int(ind.get(WURI + 'hanging'))
            ol = pPr.find('w:outlineLvl', NS)
            if ol is not None:
                outlineLvl = int(ol.get(WURI + 'val'))
            np = pPr.find('w:numPr', NS)
            if np is not None:
                ni = np.find('w:numId', NS)
                il = np.find('w:ilvl', NS)
                numId = int(ni.get(WURI + 'val')) if ni is not None else None
                ilvl = int(il.get(WURI + 'val')) if il is not None else None
        if jc is None and ps: jc = style_lookup(ps, 'jc')
        if before is None and ps: before = style_lookup(ps, 'before')
        if after is None and ps: after = style_lookup(ps, 'after')
        if line is None and ps: line = style_lookup(ps, 'line')
        if lineRule is None and ps: lineRule = style_lookup(ps, 'lineRule')
        if ind_left is None and ps: ind_left = style_lookup(ps, 'ind_left')
        if ind_right is None and ps: ind_right = style_lookup(ps, 'ind_right')
        if ind_first is None and ps: ind_first = style_lookup(ps, 'ind_first')
        if ind_hang is None and ps: ind_hang = style_lookup(ps, 'ind_hang')
        if outlineLvl is None and ps: outlineLvl = style_lookup(ps, 'outlineLvl')
        style_name = styles.get(ps, {}).get('name') if ps else None
        first_bold = first_italic = None; first_sz = first_szCs = None
        first_font = first_fontCs = None; first_color = None; first_text = ''
        for r in el.iter(WURI + 'r'):
            t = r.find('w:t', NS)
            if t is None or not (t.text or ''):
                continue
            rPr = r.find('w:rPr', NS)
            if rPr is not None:
                b = rPr.find('w:b', NS); bcs = rPr.find('w:bCs', NS)
                first_bold = on(b) if on(b) is not None else on(bcs)
                i = rPr.find('w:i', NS); ics = rPr.find('w:iCs', NS)
                first_italic = on(i) if on(i) is not None else on(ics)
                sz = rPr.find('w:sz', NS)
                if sz is not None and sz.get(WURI + 'val'): first_sz = int(sz.get(WURI + 'val'))
                szcs = rPr.find('w:szCs', NS)
                if szcs is not None and szcs.get(WURI + 'val'): first_szCs = int(szcs.get(WURI + 'val'))
                rf = rPr.find('w:rFonts', NS)
                if rf is not None:
                    first_font = rf.get(WURI + 'ascii') or rf.get(WURI + 'hAnsi')
                    first_fontCs = rf.get(WURI + 'cs')
                col = rPr.find('w:color', NS)
                if col is not None:
                    first_color = col.get(WURI + 'val')
            first_text = t.text or ''
            break
        full = ''.join(t.text or '' for t in el.iter(WURI + 't'))
        return {'pstyle': ps, 'style_name': style_name, 'jc': jc,
                'before': before, 'after': after, 'line': line, 'lineRule': lineRule,
                'keepNext': keepNext, 'keepLines': keepLines, 'widowControl': widow,
                'ind_left': ind_left, 'ind_right': ind_right,
                'ind_first': ind_first, 'ind_hang': ind_hang,
                'outlineLvl': outlineLvl, 'numId': numId, 'ilvl': ilvl,
                'first_bold': first_bold, 'first_italic': first_italic,
                'first_sz': first_sz, 'first_szCs': first_szCs,
                'first_font': first_font, 'first_fontCs': first_fontCs,
                'first_color': first_color, 'first_text': first_text,
                'full_text': full}

    body = zdoc.find('w:body', NS)
    els = list(body)
    props = {}
    for i, el in enumerate(els):
        if local(el.tag) != 'p':
            continue
        props[i] = para_props(el)
    return els, props
