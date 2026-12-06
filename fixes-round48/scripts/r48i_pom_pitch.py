#!/usr/bin/env python3
"""Round 48 step 1 (continued): settle POM's pitch + first-line offset.
  Q1: Word's within-chunk step distribution (pitch - delta(dys)) — is Word's
      TNR14 pitch 18.48 (quantized), 18.513 (natural), or alternating?
  Q2: dy0 vs PREVIOUS chunk's length on the page (drift-reset hypothesis:
      Word snaps each para's first baseline to the grid; WC's v inherits the
      previous para's within-para drift, so dy0 ~ 0.033 * prev_n_lines).
  Q3: dy0 vs own sb/sa/keepNext/prev type.
Uses tm_table3.json (tm_dys per chunk) + pom2_features.json.
"""
import json, math
from collections import Counter, defaultdict

TM = json.load(open('/home/hatch/workspace/r47-scratch/pom/tm_table3.json'))
FE = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
FEBY = {(r['page'], r['block']): r for r in FE}

# --- Q1: Word within-chunk steps ---
steps = []
for t in TM:
    dys = [d for d in (t.get('tm_dys') or []) if d is not None]
    p = float(t['pitch'])
    for k in range(len(dys) - 1):
        steps.append(round(p - (dys[k + 1] - dys[k]), 3))
print(f'Q1 Word within-chunk steps: n={len(steps)}')
print('   step value counts (top 12):', Counter(steps).most_common(12))
print(f'   mean {sum(steps)/len(steps):.4f} median {sorted(steps)[len(steps)//2]:.3f}')
# steps by chunk length (long chunks only, to see the pattern)
long_steps = []
for t in TM:
    dys = [d for d in (t.get('tm_dys') or []) if d is not None]
    if len(dys) >= 6 and abs(float(t['pitch']) - 18.513) < 0.01:
        p = float(t['pitch'])
        long_steps.append([round(p - (dys[k + 1] - dys[k]), 2) for k in range(len(dys) - 1)])
print('   example long-chunk Word step sequences (pitch 18.513):')
for s in long_steps[:8]:
    print('    ', s)

# --- Q2: dy0 vs previous chunk on the same page ---
print()
print('Q2 dy0 vs previous chunk (same page, in block order):')
pages = defaultdict(list)
for t in TM:
    if (t.get('tm_dys') or [None])[0] is not None:
        pages[int(t['page'])].append(t)
for p in pages:
    pages[p].sort(key=lambda t: int(t['block']))
rows = []
for p, ts in pages.items():
    for i, t in enumerate(ts):
        dy0 = t['tm_dys'][0]
        prev = ts[i - 1] if i > 0 else None
        prev_n = (int(prev['l1']) - int(prev['l0'])) if prev else 0
        prev_pitch = float(prev['pitch']) if prev else 0.0
        fe = FEBY.get((int(t['page']), int(t['block'])), {})
        rows.append(dict(page=p, block=int(t['block']), dy0=dy0, prev_n=prev_n,
                         prev_pitch=prev_pitch, bold=fe.get('bold_ex'),
                         pitch=float(t['pitch']), n_lines=int(t['l1']) - int(t['l0'])))
# regression dy0 ~ prev_n (regular 18.513 only, prev is body)
sub = [r for r in rows if not r['bold'] and abs(r['pitch'] - 18.513) < 0.01]
xs = [r['prev_n'] for r in sub]; ys = [r['dy0'] for r in sub]
n = len(sub); mx, my = sum(xs) / n, sum(ys) / n
sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys)); sxx = sum((a - mx) ** 2 for a in xs)
print(f'   regular 18.513 chunks n={n}: dy0 ~ prev_n slope {sxy/sxx:.4f}, '
      f'corr {sxy / math.sqrt(sxx * sum((b-my)**2 for b in ys)):.3f}')
for lo, hi in [(0, 0), (1, 1), (2, 3), (4, 6), (7, 10), (11, 30)]:
    s2 = [r['dy0'] for r in sub if lo <= r['prev_n'] <= hi]
    if s2:
        s2s = sorted(s2)
        print(f'   prev_n {lo}-{hi}: n={len(s2)} dy0 median {s2s[len(s2s)//2]:.3f} '
              f'mean {sum(s2)/len(s2):.3f} range {s2s[0]:.3f}..{s2s[-1]:.3f}')
# same for bold
subb = [r for r in rows if r['bold']]
print(f'   bold chunks n={len(subb)}: dy0 median {sorted(r["dy0"] for r in subb)[len(subb)//2]:.3f}')
# prev_n==0 (first chunk on page): dy0?
s0 = [r['dy0'] for r in rows if r['prev_n'] == 0]
print(f'   first chunk on page (prev_n==0): n={len(s0)} dy0 median {sorted(s0)[len(s0)//2]:.3f} '
      f'range {min(s0):.3f}..{max(s0):.3f}')
# check: is dy0 ~ 0.033*prev_n + 0.06? residual after that model
resid = [r['dy0'] - 0.033 * r['prev_n'] for r in sub]
print(f'   residual dy0 - 0.033*prev_n (regular): median {sorted(resid)[len(resid)//2]:.3f} '
      f'mean {sum(resid)/len(resid):.3f} stdev {(sum((x-sum(resid)/len(resid))**2 for x in resid)/len(resid))**0.5:.3f}')

# --- Q3: dy0 vs own spacing/keepNext (regular 18.513) ---
print()
print('Q3 dy0 vs own features (regular 18.513, prev_n>=1):')
for feat in ('keepNext',):
    for val in (True, False):
        s2 = [r['dy0'] for r in sub if FEBY.get((r['page'], r['block']), {}).get(feat) == val]
        if s2:
            print(f'   {feat}={val}: n={len(s2)} median {sorted(s2)[len(s2)//2]:.3f}')
# sb/sa from features
for r in sub[:0]:
    pass
sas = [(FEBY.get((r['page'], r['block']), {}).get('sa', 0.0), r['dy0']) for r in sub]
print('   sa values:', Counter(a for a, _ in sas))
for sa in sorted(set(a for a, _ in sas)):
    s2 = [d for a, d in sas if a == sa]
    print(f'   sa={sa}: n={len(s2)} dy0 median {sorted(s2)[len(s2)//2]:.3f}')
