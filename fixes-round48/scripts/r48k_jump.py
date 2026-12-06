#!/usr/bin/env python3
"""Round 48 step 1 (continued): the heading/body jump.
For every adjacent chunk pair on the same POM page compute
  jump = dy0_cur - dys_prev[-1]
and regress it against prev/cur features. Hypothesis: headings anchor at
dy~0.0-0.1, body at +0.22-0.33; the jump is a property of the TRANSITION
(prev class -> cur class), not of accumulated drift.
"""
import json, math, re
from collections import Counter, defaultdict

FE = json.load(open('/home/hatch/workspace/r47-scratch/pom/pom2_features.json'))
pages = defaultdict(list)
for r in FE:
    pages[r['page']].append(r)
for p in pages:
    pages[p].sort(key=lambda r: (r['block'], r['chunk_idx']))


def is_heading_text(t):
    t = (t or '').strip()
    return bool(re.match(r'^(\d+(\.\d+)*\s|Table \d|CHAPTER|Chapter|Figure \d)', t))


pairs = []
for p, rs in pages.items():
    for a, b in zip(rs, rs[1:]):
        jump = b['dys'][0] - a['dys'][-1]
        pairs.append(dict(page=p, prev=a, cur=b, jump=jump))
print(f'adjacent pairs: {len(pairs)}')
print(f'jump median {sorted(x["jump"] for x in pairs)[len(pairs)//2]:+.3f} '
      f'mean {sum(x["jump"] for x in pairs)/len(pairs):+.3f} '
      f'range {min(x["jump"] for x in pairs):+.3f}..{max(x["jump"] for x in pairs):+.3f}')

# cross-tab jump by (prev heading?, cur heading?) using text heuristic
for ph in (True, False):
    for ch in (True, False):
        sub = [x for x in pairs if is_heading_text(x['prev'].get('text')) == ph
               and is_heading_text(x['cur'].get('text')) == ch]
        if sub:
            js = sorted(x['jump'] for x in sub)
            print(f'  prev_head={ph!s:5} cur_head={ch!s:5}: n={len(sub):3d} '
                  f'jump median {js[len(js)//2]:+.3f} mean {sum(js)/len(js):+.3f} '
                  f'range {js[0]:+.3f}..{js[-1]:+.3f}')
print()
# cross-tab by (prev bold, cur bold)
for pb in (True, False):
    for cb in (True, False):
        sub = [x for x in pairs if x['prev']['bold_ex'] == pb and x['cur']['bold_ex'] == cb]
        if sub:
            js = sorted(x['jump'] for x in sub)
            print(f'  prev_bold={pb!s:5} cur_bold={cb!s:5}: n={len(sub):3d} '
                  f'jump median {js[len(js)//2]:+.3f} mean {sum(js)/len(js):+.3f}')
print()
# jump vs prev_sa / cur_sb
print('jump by prev sa / cur sb:')
for feat, key in (('prev sa', lambda x: x['prev'].get('sa', 0.0)),
                  ('cur sb', lambda x: x['cur'].get('sb', 0.0)),
                  ('prev n_lines', lambda x: x['prev']['n_lines_chunk']),
                  ('cur n_lines', lambda x: x['cur']['n_lines_chunk'])):
    vals = Counter(key(x) for x in pairs)
    for v in sorted(vals):
        sub = [x['jump'] for x in pairs if key(x) == v]
        print(f'  {feat}={v}: n={len(sub)} jump median {sorted(sub)[len(sub)//2]:+.3f}')
print()
# jump vs pstyle of cur
print('jump by cur pstyle:', Counter(x['cur'].get('pstyle') for x in pairs))
for ps in sorted(set(str(x['cur'].get('pstyle')) for x in pairs)):
    sub = [x['jump'] for x in pairs if str(x['cur'].get('pstyle')) == ps]
    print(f'  cur pstyle={ps}: n={len(sub)} jump median {sorted(sub)[len(sub)//2]:+.3f} '
          f'mean {sum(sub)/len(sub):+.3f}')
print()
# the big jumps: list |jump|>0.15 with texts
print('pairs with |jump| > 0.15:')
for x in pairs:
    if abs(x['jump']) > 0.15:
        print(f"  p{x['page']}: prev={x['prev'].get('text','')[:26]!r} (bold={x['prev']['bold_ex']}, "
              f"n={x['prev']['n_lines_chunk']}, sa={x['prev'].get('sa',0)}) -> "
              f"cur={x['cur'].get('text','')[:26]!r} (bold={x['cur']['bold_ex']}, "
              f"n={x['cur']['n_lines_chunk']}, sb={x['cur'].get('sb',0)}) jump={x['jump']:+.3f}")
