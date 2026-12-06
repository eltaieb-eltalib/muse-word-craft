#!/usr/bin/env python3
"""Round 48 step 2c: cell ROLE discriminator on probe34-B (Word-measured).

Role definition (from the docx):
  header = row 0 of the table (tblLook firstRow=1; NO w:tblHeader on the row;
          cells have NO w:vAlign -> default top)
  item   = rows 1..3, col 0 (cells carry w:vAlign=center)
  number = rows 1..3, col 1 (vAlign=center; 2-line Calibri - see 2d, UNMATCHED)

Rule under test:
  header: DROP iff vmod < T_h (T_h in (0.037, 0.067]); else FLOOR.
  item:   NEVER drop; CEIL iff vmod > T_c (T_c in (0.067, 0.097]); else FLOOR.
Engine r61 cell rule (for comparison): DROP iff pitch_mod > 0.06 AND vmod < 0.044.

Also: SM thesis Table 7/11/12 structure (tblHeader? vAlign?) from the docx.
"""
import json, zipfile
from xml.etree import ElementTree as ET

RO = json.load(open('/home/hatch/workspace/r35-scratch/probe34-readout.json'))
B = RO['B']


def floor02(v):
    return 0.02 + 0.12 * int((v - 0.02) // 0.12)


def engine_cell_drop(pitch, vmod):
    return (pitch % 0.12) > 0.06 and vmod < 0.044


def role_rule(role, vmod, pitch):
    if role == 'header':
        return 'DROP' if vmod < 0.05 else 'FLOOR'
    if role == 'item':
        return 'CEIL' if vmod > 0.08 else 'FLOOR'
    return '?'


# Word class from the readout: FLOOR / DROP / OTHER(=CEIL) / UNMATCHED
def word_class(c):
    return {'FLOOR': 'FLOOR', 'DROP': 'DROP', 'OTHER': 'CEIL'}.get(c['class'], c['class'])

n_role_err = n_eng_err = 0
print('probe34-B non-number cells (30): role rule vs engine r61 vs Word')
print(f"{'page':>4} {'role':<6} {'vmod':>6} {'pitch':>6} {'Word':<5} {'role-rule':<9} {'engine':<6} {'roleOK':<6} {'engOK'}")
for row in B:
    for c in row['cells']:
        if c['col_name'] == 'number':
            continue
        w = word_class(c)
        rr = role_rule(c['col_name'], c['vmod'], c['pitch'])
        eng = 'DROP' if engine_cell_drop(c['pitch'], c['vmod']) else 'FLOOR'
        # engine has no CEIL branch: it predicts FLOOR where Word ceils
        rok = (rr == w)
        eok = (eng == w)
        n_role_err += 0 if rok else 1
        n_eng_err += 0 if eok else 1
        print(f"{row['page']:>4} {c['col_name']:<6} {c['vmod']:>6.3f} {c['pitch']:>6.3f} {w:<5} {rr:<9} {eng:<6} {str(rok):<6} {eok}")
print(f'role-rule errors: {n_role_err}/30 ; engine r61 errors: {n_eng_err}/30')
print('role-rule DROP edge (header): drops at 0.017,0.037 ; floors from 0.067 -> T_h in (0.037,0.067]')
print('role-rule CEIL edge (item):   ceils at 0.097,0.117 ; floors up to 0.067 -> T_c in (0.067,0.097]')
print('confound: in probe34-B row-0 == vAlign-top and rows 1-3 == vAlign-center;')
print('  vAlign vs row-index NOT separated (probe33 variant (b) was designed for this).')

# ---- SM thesis tables: header/item vAlign + tblHeader ----
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
z = zipfile.ZipFile('/home/hatch/workspace/win7/transfer/pom-v5.docx')
# NOTE: SM thesis docx path - find it
import glob, hashlib
print('\nSM docx: (checking md5 99c2d9b97ebc6b7bc10b082fdbb3badb)')
for p in glob.glob('/home/hatch/workspace/**/*.docx', recursive=True):
    h = hashlib.md5(open(p, 'rb').read()).hexdigest()
    if h == '99c2d9b97ebc6b7bc10b082fdbb3badb':
        print('  found:', p)
        z = zipfile.ZipFile(p)
        break
else:
    print('  SM docx not found by md5 in workspace glob; skipping thesis-table check')
    raise SystemExit
xml = z.read('word/document.xml').decode('utf-8')
root = ET.fromstring(xml)
tbls = root.findall('.//w:tbl', NS)
print(f'SM docx tables: {len(tbls)}')
for ti, t in enumerate(tbls):
    rows = t.findall('w:tr', NS)
    # first row: tblHeader? vAlign of its cells? first data row vAlign?
    def row_info(r):
        trPr = r.find('w:trPr', NS)
        th = trPr.find('w:tblHeader', NS) if trPr is not None else None
        vas = []
        for c in r.findall('w:tc', NS):
            tcPr = c.find('w:tcPr', NS)
            va = None
            if tcPr is not None:
                v = tcPr.find('w:vAlign', NS)
                if v is not None:
                    va = v.get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val')
            vas.append(va)
        return ('tblHeader' if th is not None else '-'), vas
    h0, va0 = row_info(rows[0]) if rows else ('-', [])
    h1, va1 = row_info(rows[1]) if len(rows) > 1 else ('-', [])
    # first cell text of row 0 (table title cue)
    txt0 = ''.join(rows[0].itertext())[:40].replace('\n', ' ') if rows else ''
    print(f'  tbl {ti}: rows={len(rows)} row0 header={h0} vAlign={va0} row1 header={h1} vAlign={va1} | {txt0!r}')
