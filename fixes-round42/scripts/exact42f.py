#!/usr/bin/env python3
"""Round 42 part 5b — +2 gap test: is the +0.24 in Word's inter-chunk gaps?

Word gap-before(X) = WordFirst(X) - WordLast(prev body chunk, same page).
WC gap-before(X)   = features39 'gap' (v - prev chunk's last WC baseline).
If Word's gap-before is +0.24 larger than WC's for a +2 chunk AND Word's
gap-after is -0.24 smaller, the +0.24 is a local spacing effect of that
paragraph in Word (extra space above it, compensated below it) — not a
grid decision. If gaps match, the +2 is a pure grid-decision difference.
"""
import json

tm = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
feats = json.load(open('/home/hatch/workspace/r42-scratch/exact42.json'))
F = {(r['page'], r['block']): r for r in feats}
# body chunks in document order per page, with Word first/last baselines
body = [r for r in tm if r['kind'] == 'body' and r.get('tm_dys') is not None]
body.sort(key=lambda r: (int(r['page']), int(r['block'])))
W = {}
for r in body:
    pg, blk = int(r['page']), int(r['block'])
    dys = [d for d in r['tm_dys'] if d is not None]
    if not dys:
        continue
    n = int(r['l1']) - int(r['l0']) + 1
    b0 = float(r['v']) + float(r['shift'])
    p = float(r['pitch'])
    # Word first/last baselines from the matched dys
    wf = b0 - r['tm_dy']
    wl = b0 + (n - 1) * p - r['tm_dy_last']
    W[(pg, blk)] = dict(wf=wf, wl=wl, n=n, b0=b0)

# order index for prev/next on the same page
keys = sorted(W.keys())
prev_of, next_of = {}, {}
for i, k in enumerate(keys):
    if i and keys[i - 1][0] == k[0]:
        prev_of[k] = keys[i - 1]
    if i + 1 < len(keys) and keys[i + 1][0] == k[0]:
        next_of[k] = keys[i + 1]

print('chunk: Word gap-before vs WC gap-before (features39 gap), and gap-after')
print('(gaps in pt; Word gap uses exact Tm baselines)')
for blk in (4, 10, 182, 184, 186, 193):
    r = F[[k for k in F if k[1] == blk][0]]
    k = (r['page'], blk)
    w = W[k]
    out = f'blk{blk} p{r["page"]} dec=+2: '
    if k in prev_of:
        pk = prev_of[k]
        wg_before = w['wf'] - W[pk]['wl']
        out += f'gap-before Word={wg_before:.3f} WC={r["gap"]:.3f} diff={wg_before - r["gap"]:+.3f} | '
    if k in next_of:
        nk = next_of[k]
        wg_after = W[nk]['wf'] - w['wl']
        wc_after = F[nk]['gap']
        out += f'gap-after Word={wg_after:.3f} WC={wc_after:.3f} diff={wg_after - wc_after:+.3f}'
    print(out)

print('\nSame-page +1 siblings (control): gap-before diffs (Word - WC)')
for blk in (180, 181, 188, 190, 192, 183, 187, 194):
    ks = [k for k in F if k[1] == blk]
    if not ks:
        continue
    r = F[ks[0]]
    k = (r['page'], blk)
    if k not in W or k not in prev_of:
        print(f'  blk{blk}: (no Word gap data)')
        continue
    wg_before = W[k]['wf'] - W[prev_of[k]]['wl']
    print(f"  blk{blk} p{r['page']} dec={r['dec']:+d}: "
          f'Word={wg_before:.3f} WC={r["gap"]:.3f} diff={wg_before - r["gap"]:+.3f}')

print('\nDistribution of (Word gap-before - WC gap-before) over all same-page chunks:')
diffs = []
for k in keys:
    if k in prev_of and k in F:
        wg = W[k]['wf'] - W[prev_of[k]]['wl']
        diffs.append((k, wg - F[k]['gap']))
import collections
print('  n=%d  mean=%.4f  median=%.4f  min=%.3f max=%.3f' % (
    len(diffs), sum(d for _, d in diffs) / len(diffs),
    sorted(d for _, d in diffs)[len(diffs) // 2],
    min(d for _, d in diffs), max(d for _, d in diffs)))
big = [(k, round(d, 3)) for k, d in diffs if abs(d) > 0.05]
print(f'  |diff| > 0.05: {len(big)} chunks:', big[:20])
