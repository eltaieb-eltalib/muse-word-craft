# NOTE (Round 50, Tm re-classification r50o_rawtm.py): the bbox-based
# DROP/FLOOR/CEIL classification in this script is VOID — it measures ink
# tops, which do not track the baseline for Arabic text (222/359 cells
# disagree with raw Tm). Kept as the record of how the void result was
# produced; the dump parsing + docx feature extraction remain valid and
# are consumed by r50o_rawtm.py. Do NOT use its word_dec for decisions.
#!/usr/bin/env python3
"""Round 50 step 1 (tree search): what single- or two-feature split predicts
Word's DROP/FLOOR/CEIL on center cells across thesis+probes with 0 errors?
Features: vmod, pitch_mod, asc_mod, desc_mod, n_lines, align_dy, row_h,
content_h, col, rowseq, table, page, first_cls, sb, sa.
Search: all (feature, threshold) single splits for DROP-vs-rest and
CEIL-vs-rest, then two-feature AND/OR combos of the best singles."""
import json, itertools
from collections import Counter

D = json.load(open('/home/hatch/workspace/r50-scratch/cells-r62.json'))
ALL = [r for r in D['thesis'] + D['probes'] if r['word_dec'] != 'UNMATCHED']
TH = [r for r in D['thesis'] if r['word_dec'] != 'UNMATCHED']
PR = [r for r in D['probes'] if r['word_dec'] != 'UNMATCHED']
CEN = [r for r in ALL if r['valign_decl'] == 'center']
print(f'center cells: {len(CEN)} (thesis {sum(1 for r in CEN if r["src"]=="thesis")}, probes {sum(1 for r in CEN if r["src"]!="thesis")})')
print('Word dec on center cells:', dict(Counter(r['word_dec'] for r in CEN)))
print('pitch values on center cells:', dict(Counter(round(r['pitch'],3) for r in CEN)))
print('asc_mod on center cells:', sorted(set(round(r['asc_mod'],3) for r in CEN))[:10])
print('desc_mod on center cells:', sorted(set(round(r['desc_mod'],3) for r in CEN if r['desc_mod'] is not None))[:10])

NUM = ['vmod', 'pitch_mod', 'asc_mod', 'n_lines', 'align_dy', 'row_h', 'content_h', 'col', 'rowseq', 'table', 'page', 'sb', 'sa']
def vals(r, k):
    v = r.get(k)
    return v if isinstance(v, (int, float)) else None

print('\n=== single-feature threshold search: predict DROP (vs FLOOR/CEIL) on center cells ===')
best = []
for k in NUM:
    xs = sorted(set(vals(r, k) for r in CEN if vals(r, k) is not None))
    for t in xs:
        for op in ('<', '>='):
            pred = lambda r, k=k, t=t, op=op: (vals(r, k) < t) if op == '<' else (vals(r, k) >= t)
            err_th = sum(1 for r in TH if r['valign_decl'] == 'center' and (pred(r) != (r['word_dec'] == 'DROP')))
            err_pr = sum(1 for r in PR if r['valign_decl'] == 'center' and (pred(r) != (r['word_dec'] == 'DROP')))
            best.append((err_th + err_pr, err_th, err_pr, f'{k} {op} {t} -> DROP'))
best.sort()
for b in best[:8]:
    print('  total=%d thesis=%d probes=%d : %s' % b)

print('\n=== single-feature: predict CEIL (vs rest) on center cells ===')
best = []
for k in NUM:
    xs = sorted(set(vals(r, k) for r in CEN if vals(r, k) is not None))
    for t in xs:
        for op in ('<', '>='):
            pred = lambda r, k=k, t=t, op=op: (vals(r, k) < t) if op == '<' else (vals(r, k) >= t)
            err_th = sum(1 for r in TH if r['valign_decl'] == 'center' and (pred(r) != (r['word_dec'] == 'CEIL')))
            err_pr = sum(1 for r in PR if r['valign_decl'] == 'center' and (pred(r) != (r['word_dec'] == 'CEIL')))
            best.append((err_th + err_pr, err_th, err_pr, f'{k} {op} {t} -> CEIL'))
best.sort()
for b in best[:8]:
    print('  total=%d thesis=%d probes=%d : %s' % b)

print('\n=== vmod histogram: Word dec by vmod bin (center cells, thesis vs probes) ===')
for lo in (0.0, 0.02, 0.04, 0.06, 0.08, 0.09, 0.10, 0.11):
    hi = lo + 0.02
    for name, rows in (('thesis', TH), ('probes', PR)):
        sub = [r for r in rows if r['valign_decl'] == 'center' and lo <= r['vmod'] < hi]
        if sub:
            print(f'  vmod [{lo:.2f},{hi:.2f}) {name}: n={len(sub)} {dict(Counter(r["word_dec"] for r in sub))}')
