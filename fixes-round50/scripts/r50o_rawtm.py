#!/usr/bin/env python3
"""Round 50 step 1 (Tm re-classification): the bbox-based matcher (r50k)
measures ink tops, which do not track the baseline for Arabic text.
Re-classify every cell from RAW Word Tm baselines (ground truth):
nearest raw Tm to wc_first (tol 0.15); diff = Word_Tm - wc_first.
FLOOR if |diff|<=0.02, DROP if diff in [-0.15,-0.09], CEIL if [0.09,0.15],
else OTHER (raw diff recorded). Compares with the bbox classification."""
import json, importlib.util
spec = importlib.util.spec_from_file_location('tmex', '/home/hatch/workspace/r34-scratch/tm_extract.py')
tmex = importlib.util.module_from_spec(spec); spec.loader.exec_module(tmex)

def raw_tm(pdf):
    data, objs = tmex.parse_pdf(pdf)
    pages = tmex.find_pages(data, objs)
    out = {}
    for i, pnum in enumerate(pages):
        body = objs[pnum]
        h = tmex.mediabox_height(body)
        ys = []
        for stream in tmex.content_streams(data, objs, body):
            for tm in tmex.TM.finditer(stream):
                a, b, c, d, e, f = (float(x) for x in tm.groups())
                if abs(a - 1) < 0.01 and abs(b) < 0.01 and abs(c) < 0.01 and abs(abs(d) - 1) < 0.01:
                    ys.append(round(f if d < 0 else h - f, 3))
        ys.sort()
        ded = []
        for y in ys:
            if not ded or y - ded[-1] >= 0.05:
                ded.append(y)
        out[i + 1] = ded
    return out

PAIRS = {
    'thesis': ('/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf',
               '/home/hatch/workspace/r50-scratch/sm-r50-dump.pdf'),
    'p34': ('/home/hatch/workspace/r34-scratch/probe34-word.pdf',
            '/home/hatch/workspace/r50-scratch/probe34-wc-r50.pdf'),
    'p33': ('/home/hatch/workspace/r33-scratch/probe33-word.pdf',
            '/home/hatch/workspace/r50-scratch/probe33-wc-r50.pdf'),
    'p30': ('/home/hatch/workspace/r30-scratch/probe30b-word.pdf',
            '/home/hatch/workspace/r50-scratch/probe30b-wc-r50.pdf'),
    'p30a': ('/home/hatch/workspace/r30-scratch/probe30-word.pdf',
             '/home/hatch/workspace/r50-scratch/probe30-wc-r50.pdf'),
}
# probe30b word pdf lives in r30-scratch too
PAIRS['p30b'] = ('/home/hatch/workspace/r30-scratch/probe30b-word.pdf',
                 '/home/hatch/workspace/r50-scratch/probe30b-wc-r50.pdf')

D = json.load(open('/home/hatch/workspace/r50-scratch/cells-r62.json'))
cache = {}
def get_tm(key):
    if key not in cache:
        w, c = PAIRS[key]
        cache[key] = (raw_tm(w), raw_tm(c))
    return cache[key]

def classify(diff):
    if abs(diff) <= 0.02:
        return 'FLOOR'
    if -0.15 <= diff <= -0.09:
        return 'DROP'
    if 0.09 <= diff <= 0.15:
        return 'CEIL'
    return 'OTHER'

n_agree = n_dis = 0
dis_rows = []
for group in ('thesis', 'probes'):
    for r in D[group]:
        key = r['src']
        wt, ct = get_tm(key)
        page = r['page']
        wlines = wt.get(page, [])
        clines = ct.get(page, [])
        # sanity: nearest WC Tm to wc_first
        wc_tm = min(clines, key=lambda y: abs(y - r['wc_first'])) if clines else None
        r['wc_tm_diff'] = round(wc_tm - r['wc_first'], 3) if wc_tm is not None else None
        cand = [y for y in wlines if abs(y - r['wc_first']) <= 0.15]
        if not cand:
            r['tm_dec'] = 'UNMATCHED'
            r['tm_diff'] = None
            continue
        wtm = min(cand, key=lambda y: abs(y - r['wc_first']))
        r['tm_diff'] = round(wtm - r['wc_first'], 3)
        r['tm_dec'] = classify(r['tm_diff'])
        if r['word_dec'] != 'UNMATCHED':
            if r['tm_dec'] == r['word_dec']:
                n_agree += 1
            else:
                n_dis += 1
                dis_rows.append((r, r['word_dec'], r['tm_dec']))
print(f'bbox vs Tm classification: agree {n_agree}, disagree {n_dis}')
print(f'WC Tm sanity: |wc_tm - wc_first| max = {max(abs(r["wc_tm_diff"]) for r in D["thesis"] + D["probes"] if r["wc_tm_diff"] is not None):.3f}')
for r, old, new in dis_rows:
    print(f"  DIS {r['src']} p{r['page']} tbl{r['table']} r{r['rowseq']} c{r['col']} {r['first_text']!r:20} "
          f"vmod={r['vmod']:.3f} tm_diff={r['tm_diff']:+.3f} bbox={old} tm={new}")

# new confusion matrices under Tm classification
from collections import Counter
for group in ('thesis', 'probes'):
    rows = [r for r in D[group] if r.get('tm_dec') not in (None, 'UNMATCHED')]
    print(f"\n== {group} (Tm): {len(rows)} cells, dec={dict(Counter(r['tm_dec'] for r in rows))}")
    print(f"  probe-rule errors: {sum(1 for r in rows if r['probe_pred'] != r['tm_dec'])}")
    print(f"  engine-rule errors: {sum(1 for r in rows if r['eng_pred'] != r['tm_dec'])}")
    print(f"  OTHER cells: {sum(1 for r in rows if r['tm_dec'] == 'OTHER')}")
    for r in rows:
        if r['tm_dec'] == 'OTHER':
            print(f"    OTHER {r['src']} p{r['page']} tbl{r['table']} r{r['rowseq']} c{r['col']} "
                  f"vmod={r['vmod']:.3f} tm_diff={r['tm_diff']:+.3f} first={r['first_text']!r}")
json.dump(D, open('/home/hatch/workspace/r50-scratch/cells-r62-tm.json', 'w'), ensure_ascii=False, indent=1)
print('\nwrote cells-r62-tm.json')
