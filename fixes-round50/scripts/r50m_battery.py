# NOTE (Round 50, Tm re-classification r50o_rawtm.py): the bbox-based
# DROP/FLOOR/CEIL classification in this script is VOID — it measures ink
# tops, which do not track the baseline for Arabic text (222/359 cells
# disagree with raw Tm). Kept as the record of how the void result was
# produced; the dump parsing + docx feature extraction remain valid and
# are consumed by r50o_rawtm.py. Do NOT use its word_dec for decisions.
#!/usr/bin/env python3
"""Round 50 step 1 (battery): confusion matrices per candidate separator.
Data: ~/workspace/r50-scratch/cells-r62.json (thesis 304 + probes 66).
Gated rule under test: probe vAlign rule where separator says PROBE,
engine r62 rule elsewhere. A separator ships only if the gated rule is
0-error on BOTH sets."""
import json
from collections import Counter, defaultdict

D = json.load(open('/home/hatch/workspace/r50-scratch/cells-r62.json'))
TH = [r for r in D['thesis'] if r['word_dec'] != 'UNMATCHED']
PR = [r for r in D['probes'] if r['word_dec'] != 'UNMATCHED']
print(f'thesis matched {len(TH)}/304; probes matched {len(PR)}/66')

def errs(rows, pred_fn):
    return sum(1 for r in rows if pred_fn(r) != r['word_dec'])

def gated(sep_fn):
    """sep_fn(r) True -> use probe rule; False -> engine rule."""
    def p(r):
        return r['probe_pred'] if sep_fn(r) else r['eng_pred']
    return errs(TH, p), errs(PR, p)

print('\n=== baselines ===')
print(f'  probe rule everywhere: thesis {errs(TH, lambda r: r["probe_pred"])}  probes {errs(PR, lambda r: r["probe_pred"])}')
print(f'  engine rule everywhere: thesis {errs(TH, lambda r: r["eng_pred"])}  probes {errs(PR, lambda r: r["eng_pred"])}')

print('\n=== (a) line count: PROBE iff n_lines >= k ===')
for k in (2, 3, 4):
    te, pe = gated(lambda r, k=k: r['n_lines'] >= k)
    print(f'  n_lines >= {k}: thesis {te}  probes {pe}')

print('\n=== (b) align_dy (engine centering offset): PROBE iff align_dy <= t ===')
for t in (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 10.0):
    te, pe = gated(lambda r, t=t: r['align_dy'] <= t)
    print(f'  align_dy <= {t}: thesis {te}  probes {pe}')
print('  thesis align_dy distribution (matched):',
      sorted(set(round(r['align_dy'], 2) for r in TH))[:20], '... max', max(r['align_dy'] for r in TH))
print('  probe align_dy: all', set(r['align_dy'] for r in PR))
print('  thesis align_dy by word_dec (center cells where probe/eng disagree):')
dis = [r for r in TH if r['probe_pred'] != r['eng_pred']]
for dec in ('DROP', 'FLOOR', 'CEIL'):
    sub = [r for r in dis if r['word_dec'] == dec]
    if sub:
        print(f'    Word {dec}: n={len(sub)} align_dy min={min(r["align_dy"] for r in sub):.2f} '
              f'median={sorted(r["align_dy"] for r in sub)[len(sub)//2]:.2f} max={max(r["align_dy"] for r in sub):.2f}')

print('\n=== (b2) dy_calc: PROBE iff dy_calc <= t ===')
for t in (0.5, 1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 10.0):
    te, pe = gated(lambda r, t=t: r['dy_calc'] <= t)
    print(f'  dy_calc <= {t}: thesis {te}  probes {pe}')

print('\n=== other features: PROBE iff feature in thesis-rare range ===')
def scan(name, key, thresholds, direction='le'):
    for t in thresholds:
        fn = (lambda r, t=t: r[key] <= t) if direction == 'le' else (lambda r, t=t: r[key] >= t)
        te, pe = gated(fn)
        print(f'  {name} {"<=" if direction=="le" else ">="} {t}: thesis {te}  probes {pe}')

print('--- row_h (PROBE iff row_h <= t: probe rows are short) ---')
scan('row_h', 'row_h', [24.0, 26.0, 30.0, 40.0, 45.0, 50.0, 66.0])
print('--- content_h (cell_end - cell_top) ---')
scan('content_h', 'content_h', [22.0, 25.0, 30.0, 42.0, 45.0, 60.0])
print('--- pitch_mod ---')
scan('pitch_mod', 'pitch_mod', [0.06, 0.09, 0.10])
print('--- first_cls: PROBE iff first char is Arabic (thesis number cells are digits) ---')
te, pe = gated(lambda r: r['first_cls'] == 'arabic')
print(f'  first_cls==arabic: thesis {te}  probes {pe}')
print('  thesis first_cls:', dict(Counter(r['first_cls'] for r in TH)))
print('  probe first_cls:', dict(Counter(r['first_cls'] for r in PR)))
print('  thesis word_dec by first_cls:')
for fc in sorted(set(r['first_cls'] for r in TH)):
    sub = [r for r in TH if r['first_cls'] == fc]
    print(f'    {fc}: n={len(sub)} probe_err={sum(1 for r in sub if r["probe_pred"]!=r["word_dec"])} '
          f'eng_err={sum(1 for r in sub if r["eng_pred"]!=r["word_dec"])}')
print('--- n_paras ---')
for t in (1, 2):
    te, pe = gated(lambda r, t=t: r['n_paras'] <= t)
    print(f'  n_paras <= {t}: thesis {te}  probes {pe}')
print('  thesis n_paras:', dict(Counter(r['n_paras'] for r in TH)), ' probes:', dict(Counter(r['n_paras'] for r in PR)))
print('--- sb/sa (thesis all 1.0/1.0; probes?) ---')
print('  probe sb:', dict(Counter(r['sb'] for r in PR)), ' sa:', dict(Counter(r['sa'] for r in PR)))
print('  thesis sb:', dict(Counter(r['sb'] for r in TH)), ' sa:', dict(Counter(r['sa'] for r in TH)))
print('--- col: PROBE iff col == 0 (item column)? ---')
te, pe = gated(lambda r: r['col'] == 0)
print(f'  col==0: thesis {te}  probes {pe}')
print('--- table: thesis tables 231-255 vs probes ---')
print('  thesis tables:', sorted(set(r['table'] for r in TH)))
