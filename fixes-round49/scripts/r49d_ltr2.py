#!/usr/bin/env python3
"""Round 49 step 2b: LTR mechanism hunt — previous-para spacing, 'other'
first class, and docx-level features (line spacing, indents, outlineLvl,
caps/smallCaps/color, section) via text-matching feature rows to docx paras.
"""
import json, zipfile, re, statistics
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET

POM = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
DOCX = '/home/hatch/workspace/pom-analysis/Knowledge and Attitudes of Nurses Regarding Postoperative Pain Management at Omdurman Teaching Hospital, Sudan, 2026.docx'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'

def dy0(r):
    return (r.get('dys') or [0.0])[0]

def med(v):
    return statistics.median(v) if v else float('nan')

def summ(title, keyfn, rows=POM):
    groups = defaultdict(list)
    for r in rows:
        groups[keyfn(r)].append(dy0(r))
    print(f'--- {title} ---')
    for k in sorted(groups, key=str):
        v = groups[k]
        print(f'  {str(k):>26}: n={len(v):3d} median dy0={med(v):+.3f} mean={sum(v)/len(v):+.3f} range {min(v):+.3f}..{max(v):+.3f}')

print('=== A. previous-paragraph spacing (physically relevant for first baseline) ===')
summ('prev_sa', lambda r: r.get('prev_sa'))
summ('prev_sb', lambda r: r.get('prev_sb'))
summ('(prev_sa, bold)', lambda r: (r.get('prev_sa'), r.get('bold_ex')))
summ('next_sa', lambda r: r.get('next_sa'))

print('=== B. first_class=other: what are these lines? ===')
oth = [r for r in POM if r.get('first_class') == 'other']
print(f'  n={len(oth)}; first_sz={dict(Counter(r.get("first_sz") for r in oth))} '
      f'bold={dict(Counter(r.get("bold_ex") for r in oth))} sa={dict(Counter(r.get("sa") for r in oth))} '
      f'jc={dict(Counter(r.get("jc") for r in oth))} centered={dict(Counter(r.get("centered") for r in oth))}')
for r in oth[:25]:
    print(f'    p{r["page"]} blk{r["block"]} dy0={dy0(r):+.3f} sz={r.get("first_sz")} bold={r.get("bold_ex")} '
          f'sa={r.get("sa")} jc={r.get("jc")} text={r.get("text","")[:60]!r}')
dig = [r for r in POM if r.get('first_class') == 'digit']
print(f'  digit n={len(dig)} median dy0={med([dy0(r) for r in dig]):+.3f}; '
      f'bold={dict(Counter(r.get("bold_ex") for r in dig))} sa={dict(Counter(r.get("sa") for r in dig))}')

print('=== C. centered rows: titles vs body ===')
cen = [r for r in POM if r.get('centered')]
print(f'  centered n={len(cen)} median dy0={med([dy0(r) for r in cen]):+.3f}')
summ('centered x bold', lambda r: (r.get('centered'), r.get('bold_ex')))
summ('centered x first_sz', lambda r: (r.get('centered'), r.get('first_sz')))

# ---- docx parse ----
z = zipfile.ZipFile(DOCX)
root = ET.fromstring(z.read('word/document.xml'))
styles = ET.fromstring(z.read('word/styles.xml'))
style_by_id = {}
for s in styles.findall(f'{W}style'):
    sid = s.get(f'{W}styleId')
    nm = s.find(f'{W}name')
    style_by_id[sid] = nm.get(f'{W}val') if nm is not None else sid

def para_text(p):
    return ''.join(t.text or '' for t in p.iter(f'{W}t'))

def get_spacing(pPr):
    sp = pPr.find(f'{W}spacing') if pPr is not None else None
    if sp is None:
        return {}
    out = {}
    for a in ('before', 'after', 'line', 'lineRule', 'beforeAutospacing', 'afterAutospacing'):
        v = sp.get(f'{W}{a}')
        if v is not None:
            out[a] = v
    return out

def get_ind(pPr):
    ind = pPr.find(f'{W}ind') if pPr is not None else None
    if ind is None:
        return {}
    return {a: ind.get(f'{W}{a}') for a in ('firstLine', 'left', 'right', 'hanging') if ind.get(f'{W}{a}') is not None}

def first_run_rpr(p):
    for r in p.findall(f'{W}r'):
        rpr = r.find(f'{W}rPr')
        if rpr is None:
            continue
        out = {}
        for tag in ('b', 'i', 'caps', 'smallCaps', 'strike', 'vanish'):
            el = rpr.find(f'{W}{tag}')
            if el is not None:
                out[tag] = el.get(f'{W}val', 'on')
        sz = rpr.find(f'{W}sz')
        if sz is not None:
            out['sz'] = sz.get(f'{W}val')
        col = rpr.find(f'{W}color')
        if col is not None:
            out['color'] = col.get(f'{W}val')
        rf = rpr.find(f'{W}rFonts')
        if rf is not None:
            out['ascii'] = rf.get(f'{W}ascii')
            out['cs'] = rf.get(f'{W}cs')
        return out
    return {}

# walk body in order: top-level paras and tables (cells' paras), record section index
paras = []  # (order, text, pstyle, outlineLvl, jc, spacing, ind, rpr, section)
section = 0
def walk_paras(el, in_table=False):
    global section
    for child in el:
        if child.tag == f'{W}p':
            pPr = child.find(f'{W}pPr')
            ps, ol, jc = None, None, None
            if pPr is not None:
                st = pPr.find(f'{W}pStyle')
                if st is not None:
                    ps = style_by_id.get(st.get(f'{W}val'), st.get(f'{W}val'))
                o = pPr.find(f'{W}outlineLvl')
                if o is not None:
                    ol = o.get(f'{W}val')
                j = pPr.find(f'{W}jc')
                if j is not None:
                    jc = j.get(f'{W}val')
                sect = pPr.find(f'{W}sectPr')
                if sect is not None:
                    pass  # section ends AFTER this para
            txt = para_text(child)
            num = None
            if pPr is not None:
                np = pPr.find(f'{W}numPr')
                if np is not None:
                    il = np.find(f'{W}ilvl')
                    num = il.get(f'{W}val') if il is not None else 'num'
            paras.append({'text': txt, 'pstyle': ps, 'outlineLvl': ol, 'jc': jc,
                          'spacing': get_spacing(pPr), 'ind': get_ind(pPr),
                          'rpr': first_run_rpr(child), 'section': section,
                          'in_table': in_table, 'numPr': num,
                          'vAlign': getattr(walk_paras, 'cur_vAlign', None)})
            if pPr is not None and pPr.find(f'{W}sectPr') is not None:
                section += 1
        elif child.tag == f'{W}tbl':
            for tc in child.iter(f'{W}tc'):
                tcPr = tc.find(f'{W}tcPr')
                va = None
                if tcPr is not None:
                    v = tcPr.find(f'{W}vAlign')
                    if v is not None:
                        va = v.get(f'{W}val')
                prev = getattr(walk_paras, 'cur_vAlign', None)
                walk_paras.cur_vAlign = va
                walk_paras(tc, in_table=True)
                walk_paras.cur_vAlign = prev
        elif child.tag == f'{W}sectPr':
            section += 1
        else:
            # container (body, sdtContent, etc.): recurse
            walk_paras(child, in_table=in_table)

walk_paras(root)
print(f'\n=== D. docx: {len(paras)} paras (incl. table cells), {section+1} sections ===')
print('  section para counts:', dict(Counter(p['section'] for p in paras)))
print('  pstyle dist:', dict(Counter(p['pstyle'] for p in paras)))
print('  outlineLvl dist:', dict(Counter(p['outlineLvl'] for p in paras)))
print('  spacing line values:', dict(Counter(p['spacing'].get('line') for p in paras)))
print('  spacing lineRule values:', dict(Counter(p['spacing'].get('lineRule') for p in paras)))
print('  spacing after values:', dict(Counter(p['spacing'].get('after') for p in paras)))
print('  spacing before values:', dict(Counter(p['spacing'].get('before') for p in paras)))
print('  ind firstLine values:', dict(Counter(p['ind'].get('firstLine') for p in paras)))
print('  ind left values:', dict(Counter(p['ind'].get('left') for p in paras)))
print('  rpr caps:', dict(Counter(p['rpr'].get('caps') for p in paras)))
print('  rpr smallCaps:', dict(Counter(p['rpr'].get('smallCaps') for p in paras)))
print('  rpr color:', dict(Counter(p['rpr'].get('color') for p in paras)))
print('  rpr ascii font:', dict(Counter(p['rpr'].get('ascii') for p in paras)))
print('  rpr sz:', dict(Counter(p['rpr'].get('sz') for p in paras)))

# section boundaries: first para text of each section
print('  section starts:')
seen = set()
for i, p in enumerate(paras):
    if p['section'] not in seen:
        seen.add(p['section'])
        print(f'    section {p["section"]}: para #{i} text={p["text"][:70]!r} pstyle={p["pstyle"]}')

# match feature rows to docx paras by normalized text prefix
def norm(s):
    return re.sub(r'\s+', ' ', (s or '').strip())

matched = 0
unmatched = []
feat_by_para = {}
used = set()
for r in POM:
    t = norm(r.get('text', ''))
    if not t:
        unmatched.append((r, 'empty text'))
        continue
    # find unused para whose normalized text starts with t (or t starts with para text for short paras)
    hit = None
    for i, p in enumerate(paras):
        if i in used:
            continue
        pt = norm(p['text'])
        if pt.startswith(t[:40]) and len(t) >= 10:
            hit = i
            break
        if t.startswith(pt) and len(pt) >= 10:
            hit = i
            break
    if hit is None:
        unmatched.append((r, 'no para match'))
    else:
        used.add(hit)
        feat_by_para[hit] = r
        matched += 1
print(f'\n=== E. matched {matched}/{len(POM)} feature rows to docx paras; unmatched {len(unmatched)} ===')
for r, why in unmatched[:15]:
    print(f'    unmatched p{r["page"]} blk{r["block"]} ({why}): {r.get("text","")[:50]!r}')

# dy0 by docx features on matched rows
rows = [(paras[i], r) for i, r in feat_by_para.items()]
def dsumm(title, keyfn):
    groups = defaultdict(list)
    for p, r in rows:
        groups[keyfn(p, r)].append(dy0(r))
    print(f'--- dy0 by docx {title} (n={len(rows)}) ---')
    for k in sorted(groups, key=str):
        v = groups[k]
        print(f'  {str(k):>30}: n={len(v):3d} median dy0={med(v):+.3f} mean={sum(v)/len(v):+.3f} range {min(v):+.3f}..{max(v):+.3f}')

dsumm('section', lambda p, r: p['section'])
dsumm('pstyle', lambda p, r: p['pstyle'])
dsumm('outlineLvl', lambda p, r: p['outlineLvl'])
dsumm('spacing line', lambda p, r: p['spacing'].get('line'))
dsumm('spacing lineRule', lambda p, r: p['spacing'].get('lineRule'))
dsumm('spacing after', lambda p, r: p['spacing'].get('after'))
dsumm('spacing before', lambda p, r: p['spacing'].get('before'))
dsumm('ind firstLine', lambda p, r: p['ind'].get('firstLine'))
dsumm('ind left', lambda p, r: p['ind'].get('left'))
dsumm('rpr caps', lambda p, r: p['rpr'].get('caps'))
dsumm('rpr smallCaps', lambda p, r: p['rpr'].get('smallCaps'))
dsumm('rpr color', lambda p, r: p['rpr'].get('color'))
dsumm('rpr sz', lambda p, r: p['rpr'].get('sz'))
dsumm('rpr ascii', lambda p, r: p['rpr'].get('ascii'))
dsumm('in_table', lambda p, r: p['in_table'])
dsumm('(section, bold)', lambda p, r: (p['section'], r.get('bold_ex')))
dsumm('(spacing line, bold)', lambda p, r: (p['spacing'].get('line'), r.get('bold_ex')))


import json as _json
dump = {}
for i, r in feat_by_para.items():
    p = paras[i]
    dump[f"{r['page']}:{r['block']}"] = {
        'para_idx': i, 'section': p['section'], 'in_table': p['in_table'],
        'vAlign': p.get('vAlign'), 'numPr': p.get('numPr'),
        'pstyle': p['pstyle'], 'spacing_after': p['spacing'].get('after'),
        'ind_left': p['ind'].get('left'), 'ind_firstLine': p['ind'].get('firstLine'),
        'rpr_sz': p['rpr'].get('sz'), 'jc_docx': p['jc']}
_json.dump(dump, open('/home/hatch/workspace/r49-scratch/r49d_match.json', 'w'), indent=1)
print(f"dumped r49d_match.json: {len(dump)} rows")
