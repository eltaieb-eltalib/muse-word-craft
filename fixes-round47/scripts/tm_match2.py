#!/usr/bin/env python3
"""Exact Tm-based per-line dy for every body/cell chunk in anchor_table.json.

Word baselines come from word-tm.json (exact Tm, one per line). WC rendered
baselines come from the anchor dump (v+shift+k*pitch) -- exact layout values.
Matching: nearest Word baseline within 0.8 pt of each WC rendered baseline.
Recomputes dy (per line), anchor_err, drift exactly (no ink-top noise).

Outputs: tm_table.json (per chunk: dys list, dy_first, dy_last, anchor_err,
drift, n_lines, n_matched) and a comparison summary vs the yMin table.
"""
import json, math

W = json.load(open('word-tm.json'))          # {page: [baselines]}
rows = json.load(open('anchor_table.json'))

def nearest(word_lines, y, tol=0.8):
    best, bd = None, 1e9
    for w in word_lines:
        d = abs(w - y)
        if d < bd:
            bd, best = d, w
    return best if bd <= tol else None

out = []
for r in rows:
    page = str(r['page'])
    wl = W.get(page, [])
    if r['kind'] == 'body':
        b0 = float(r['v']) + float(r['shift'])
        p = float(r['pitch'])
        # l1 is EXCLUSIVE (anchor `lines` has l1-l0 comma-separated entries);
        # the old `+ 1` invented one phantom WC line per chunk (only blk83
        # p18 ever matched a real Word baseline in that slot).
        n = int(r['l1']) - int(r['l0'])
        dys = []
        for k in range(n):
            y = b0 + k * p
            w = nearest(wl, y)
            dys.append(None if w is None else round(y - w, 3))
    else:
        # cell chunks: lines list is [top/height/baseline...] relative to
        # chunk top; baseline absolute = anchor_y + baseline? The dump's
        # lines are relative offsets; reconstruct from 'lines' field if
        # present, else skip.
        dys = None
    r2 = dict(r)
    if dys is not None:
        got = [d for d in dys if d is not None]
        r2['tm_dys'] = dys
        r2['tm_dy'] = got[0] if got else None
        r2['tm_dy_last'] = got[-1] if got else None
        r2['tm_anchor_err'] = (got[0] - float(r['shift']) - 0.06) if got else None
        r2['tm_drift'] = (got[-1] - got[0]) if len(got) >= 2 else 0.0
        r2['tm_nmatched'] = len(got)
    out.append(r2)

json.dump(out, open('tm_table.json', 'w'), ensure_ascii=False, indent=1)

# summary comparison
body = [r for r in out if r['kind'] == 'body' and r.get('tm_dy') is not None]
# line-count audit (Round 45): matched tm lines per decision chunk must
# equal the anchor `lines` entry count (one comma-separated entry per WC line)
aud_mism = []
for r in out:
    if r['kind'] != 'body' or r.get('tm_dy') is None:
        continue
    n_anchor = len([s for s in str(r['lines']).split(',') if s.strip()])
    n_tm = sum(1 for d in (r.get('tm_dys') or []) if d is not None)
    if n_anchor != n_tm:
        aud_mism.append((r['page'], r['block'], n_anchor, n_tm))
print(f'line-count audit (decision chunks): {len(aud_mism)} mismatches '
      f'of {len(body)}: {aud_mism if aud_mism else "OK"}')
print(f'body chunks with exact dy: {len(body)}/{sum(1 for r in out if r["kind"]=="body")}')
errs = [abs(r['tm_anchor_err']) for r in body]
errs.sort()
n = len(errs)
print(f'exact anchor_err |.| : median {errs[n//2]:.3f} p90 {errs[int(n*0.9)]:.3f} max {errs[-1]:.3f}')
print(f'  >0.05: {sum(1 for e in errs if e>0.05)}  >0.10: {sum(1 for e in errs if e>0.10)}  >0.15: {sum(1 for e in errs if e>0.15)}')
ym = [r for r in body if r.get('anchor_err') is not None]
diffs = [r['tm_anchor_err'] - r['anchor_err'] for r in ym]
if diffs:
    print(f'exact-vs-yMin anchor_err diff: median {sorted(diffs)[len(diffs)//2]:.3f}, '
          f'max|.| {max(abs(d) for d in diffs):.3f}, n|diff|>=0.05: {sum(1 for d in diffs if abs(d)>=0.05)}')
else:
    print('exact-vs-yMin anchor_err diff: no yMin data (direct dump parse)')
dr = [r for r in body if r.get('tm_drift') is not None and r['tm_nmatched'] >= 2]
big = [r for r in dr if abs(r['tm_drift']) >= 0.06]
print(f'exact drift |.|>=0.06: {len(big)}/{len(dr)} (yMin said 24)')
for r in sorted(big, key=lambda x: -abs(x['tm_drift']))[:15]:
    print(f"  p{r['page']} blk={r['block']} pitch={r['pitch']} tm_drift={r['tm_drift']:.2f} "
          f"yMin_drift={r['drift']} dys={r['tm_dys']} | {str(r.get('text',''))[:40]}")
# clean first chunks exact
print('clean first chunks (l0=0, at_top, sb=0) exact anchor_err:')
for r in body:
    if int(r['l0']) == 0 and r.get('at_top') and float(r['sb']) == 0:
        ym = r['anchor_err']
        print(f"  p{r['page']} blk={r['block']} pitch={r['pitch']} exact_err={r['tm_anchor_err']:.3f} "
              f"yMin_err={'None' if ym is None else round(ym,3)}")
