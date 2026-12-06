# NOTE (Round 50, Tm re-classification r50o_rawtm.py): the bbox-based
# DROP/FLOOR/CEIL classification in this script is VOID — it measures ink
# tops, which do not track the baseline for Arabic text (222/359 cells
# disagree with raw Tm). Kept as the record of how the void result was
# produced; the dump parsing + docx feature extraction remain valid and
# are consumed by r50o_rawtm.py. Do NOT use its word_dec for decisions.
#!/usr/bin/env python3
"""Round 50 step 1 (FINAL): cell separator hunt on the r62 ANCHOR-CELL dump.
Thesis pp86-91 (304 cells) + probe34-B (30 non-number) + probe33/33b (16)
+ probe30/30b (20) — all Word decisions via position matching + Tm snap.
Tests (a) line count, (b) align_dy / dy_calc threshold scan, then every
other feature. A separator ships only if the gated rule is 0-error on BOTH
thesis AND all 66 probe cells."""
import json, sys
from collections import Counter, defaultdict
sys.path.insert(0, '/home/hatch/workspace/r50-scratch')
from r50k_cellmatch2 import match_cells

S50 = '/home/hatch/workspace/r50-scratch/'
REPO = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/'

def add_extra(rows, docx_path):
    """Attach docx para spacing/jc + first-char class to matched rows."""
    from r50g_cells import docx_tables
    dt, _ = docx_tables(docx_path)
    for r in rows:
        d = dt.get((r['table'], r['rowseq'] - 1, r['col']), {})
        r['sb'] = d.get('sb'); r['sa'] = d.get('sa'); r['jc'] = d.get('jc')
        r['tr_h'] = d.get('tr_h')
        t = (r.get('first_text') or '').strip()
        r['first_cls'] = ('digit' if t[:1].isdigit() else
                          'arabic' if t[:1] and '\u0600' <= t[:1] <= '\u06FF' else
                          'paren' if t[:1] == '(' else 'other' if t else 'empty')
        r['content_h'] = round(r['cell_end'] - r['cell_top'], 3) if r.get('cell_end', -1) >= 0 else None
    return rows

print('--- thesis pp86-91 (r62 dump) ---')
th = match_cells(S50 + 'sm-dump.log',
                 '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.docx',
                 S50 + 'sm-r50-bbox.xml',
                 REPO + 'comparison-baseline/word-bbox.xml',
                 '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf',
                 set(range(86, 92)))
th = add_extra(th, '/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.docx')
print('--- probe34-B (pp25-30; non-number cells only) ---')
p34 = match_cells(S50 + 'probe34-dump.log', '/home/hatch/workspace/r34-scratch/probe34.docx',
                  S50 + 'probe34-wc-bbox.xml', S50 + 'probe34-word-bbox.xml',
                  '/home/hatch/workspace/r34-scratch/probe34-word.pdf', set(range(25, 31)))
p34 = add_extra(p34, '/home/hatch/workspace/r34-scratch/probe34.docx')
print('--- probe33 (4 pp) ---')
p33 = match_cells(S50 + 'probe33-dump.log', '/home/hatch/workspace/r33-scratch/probe33.docx',
                  S50 + 'probe33-wc-bbox.xml', S50 + 'probe33-word-bbox.xml',
                  '/home/hatch/workspace/r33-scratch/probe33-word.pdf', set(range(1, 5)))
p33 = add_extra(p33, '/home/hatch/workspace/r33-scratch/probe33.docx')
print('--- probe30 (Section B, 4 single-cell tables) ---')
p30a = match_cells(S50 + 'probe30-dump.log', '/home/hatch/workspace/r30-scratch/probe30.docx',
                  S50 + 'probe30-wc-bbox.xml', S50 + 'probe30-word-bbox.xml',
                  '/home/hatch/workspace/r30-scratch/probe30-word.pdf', set(range(25, 29)))
p30a = add_extra(p30a, '/home/hatch/workspace/r30-scratch/probe30.docx')
print('--- probe30b (14 pp) ---')
p30 = match_cells(S50 + 'probe30b-dump.log', '/home/hatch/workspace/r30-scratch/probe30b.docx',
                  S50 + 'probe30b-wc-bbox.xml', S50 + 'probe30b-word-bbox.xml',
                  '/home/hatch/workspace/r30-scratch/probe30b-word.pdf', set(range(1, 15)))
p30 = add_extra(p30, '/home/hatch/workspace/r30-scratch/probe30b.docx')

# probe non-number cells: probe34-B col_name number excluded; probe33 number col excluded;
# probe30b: all cells are single-cell tables (item-like); keep all.
def is_number(r, src):
    # Round-49 66-cell set: p34 non-number (30), p33 header-col0 + items (16),
    # p30b all (16) + p30 all (4). Header col-1 cells ('al-adad') excluded from
    # the p33 16 to match Round 49's count; kept in the full 70-cell set.
    if src == 'p34':
        return r['col'] == 1 and r['rowseq'] > 1  # col 1, rows 1-3 are number cells
    if src == 'p33':
        return r['col'] == 1  # number col + its header cell
    return False

probes = ([{**r, 'src': 'p34'} for r in p34 if not is_number(r, 'p34')] +
          [{**r, 'src': 'p33'} for r in p33 if not is_number(r, 'p33')] +
          [{**r, 'src': 'p30'} for r in p30] +
          [{**r, 'src': 'p30a'} for r in p30a])
probes_full = probes + [{**r, 'src': 'p33'} for r in p33 if is_number(r, 'p33')]
thesis = [{**r, 'src': 'thesis'} for r in th]
json.dump({'thesis': thesis, 'probes': probes, 'probes_full': probes_full},
          open(S50 + 'cells-r62.json', 'w'), ensure_ascii=False, indent=1)
print(f"probe sets: 66-cell set = {len(probes)} (p34 30 + p33 16 + p30b 16 + p30 4); full = {len(probes_full)}")

for name, rows in (('thesis', thesis), ('probes', probes)):
    m = [r for r in rows if r['word_dec'] != 'UNMATCHED']
    print(f'\n== {name}: {len(rows)} cells, Word-matched {len(m)} ==')
    print('  word_dec:', dict(Counter(r['word_dec'] for r in rows)))
    print('  valign_decl:', dict(Counter(r['valign_decl'] for r in rows)))
    print('  probe-rule errors:', sum(1 for r in m if r['probe_pred'] != r['word_dec']),
          ' engine-rule errors:', sum(1 for r in m if r['eng_pred'] != r['word_dec']))
    print('  n_lines:', dict(Counter(r['n_lines'] for r in rows)))

# cross-check probe34-B against the established readout
RO = json.load(open('/home/hatch/workspace/r35-scratch/probe34-readout.json'))
ro_cells = {}
for row in RO['B']:
    for c in row['cells']:
        if c['col_name'] == 'number':
            continue
        ro_cells[(row['page'], c['rowseq'], c['col'])] = c['class']
agree = disagree = 0
for r in probes:
    if r['src'] != 'p34':
        continue
    key = (r['page'], r['rowseq'], r['col'])
    if key in ro_cells and r['word_dec'] != 'UNMATCHED':
        # old readout has no CEIL label: OTHER == CEIL there
        if {'OTHER': 'CEIL'}.get(ro_cells[key], ro_cells[key]) == r['word_dec']:
            agree += 1
        else:
            disagree += 1
            print(f"  p34 readout mismatch p{r['page']} row{r['rowseq']} col{r['col']}: readout={ro_cells[key]} mine={r['word_dec']}")
print(f'\nprobe34-B cross-check vs probe34-readout.json: agree={agree} disagree={disagree}')
