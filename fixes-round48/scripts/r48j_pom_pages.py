#!/usr/bin/env python3
"""Round 48 step 1 (continued): look at POM pages chunk-by-chunk.
Print, for selected pages, each matched chunk in order with dy0, bold,
pitch, n_lines, v — to see WHERE the +0.33 offset appears on a page.
Uses pom2_features.json (313 matched chunks).
"""
import json
from collections import defaultdict

FE = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
pages = defaultdict(list)
for r in FE:
    pages[r['page']].append(r)
for p in pages:
    pages[p].sort(key=lambda r: (r['block'], r['chunk_idx']))

for p in (5, 8, 12, 20, 33):
    rs = pages.get(p, [])
    print(f'--- physical page {p}: {len(rs)} chunks ---')
    for r in rs:
        print(f"  blk{r['block']:>3} k{r['chunk_idx']} bold={str(r['bold_ex']):5} "
              f"pitch={r['pitch_ex']:6.3f} n={r['n_lines_chunk']} la={r.get('lines_above'):>2} "
              f"v={r['v_ex']:7.2f} dy0={r['dys'][0]:+.3f} dec={r['dec']:+d} "
              f"phi={r['phi_ex']:.2f} sb={r.get('sb',0):.1f} sa={r.get('sa',0):.1f} "
              f"kn={r.get('keepNext')} text={r.get('text','')[:32]!r}")
    print()
# summary: dy0 of 1st chunk on page vs 2nd vs later, split by bold of 1st chunk
print('=== dy0 by chunk-order-on-page ===')
for idx in (0, 1, 2, 3):
    sub = [pages[p][idx] for p in pages if len(pages[p]) > idx]
    ds = sorted(r['dys'][0] for r in sub)
    print(f'  chunk #{idx+1} on page: n={len(sub)} dy0 median {ds[len(ds)//2]:+.3f} '
          f'mean {sum(ds)/len(ds):+.3f} range {ds[0]:+.3f}..{ds[-1]:+.3f} '
          f'bold={sum(1 for r in sub if r["bold_ex"])}')
# 1st chunk bold vs regular
firsts = [pages[p][0] for p in pages if pages[p]]
for b in (True, False):
    sub = [r for r in firsts if r['bold_ex'] == b]
    if sub:
        ds = sorted(r['dys'][0] for r in sub)
        print(f'  1st chunk bold={b}: n={len(sub)} dy0 median {ds[len(ds)//2]:+.3f}')
# 2nd chunk dy0 vs 1st chunk pitch/n_lines
print('=== 2nd chunk dy0 vs 1st chunk ===')
for p in sorted(pages):
    rs = pages[p]
    if len(rs) >= 2:
        a, b = rs[0], rs[1]
        print(f'  p{p}: 1st bold={a["bold_ex"]} pitch={a["pitch_ex"]:.2f} n={a["n_lines_chunk"]} '
              f'dy0={a["dys"][0]:+.3f} -> 2nd bold={b["bold_ex"]} pitch={b["pitch_ex"]:.2f} '
              f'dy0={b["dys"][0]:+.3f} (delta {b["dys"][0]-a["dys"][0]:+.3f})')
