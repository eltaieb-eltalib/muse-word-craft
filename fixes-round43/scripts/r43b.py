#!/usr/bin/env python3
"""Round 43 part B — audit the part-A hits and hunt the mechanism.

1. Fix the (e) RTL-direction bug (line-level direction, not first-word).
2. Effective-n audit: how many cohort members actually carry each 0-error feature.
3. Drift/step distributions by dec over ALL multi-line chunks (is the signal
   specific to blk191/272 or a general dec-correlated pattern?).
4. Per-line Word pitch vs ink extents (bbox): is Word's per-line pitch
   content-driven? step_k vs ink ascent/descent of lines k, k+1.
5. Identify the 1-error chunks behind blk272's near-separators.
6. Cumulative drift plots for p1/p77/p78 + the +2 rule test over all 275.
7. resid audit (grid exactness) + woff0 = dec restatement check.
"""
import json, math, re
from collections import Counter, defaultdict

EX = json.load(open('/home/hatch/workspace/r43-scratch/features43.json'))
TM = json.load(open('/home/hatch/workspace/r34-scratch/tm_table.json'))
TMK = {(int(r['page']), int(r['block'])): r for r in TM if 'block' in r}
BY = {r['block']: r for r in EX}
GRID64 = 0.11999999731779099

def r1(r):
    return r['bold_ex'] and r['vmod_ex'] > 0.0325 and (r['phi_ex'] > 0.035 or r['la_ex'] <= 1)

def drop_fires_solved(r):
    return (r['pitch_mod32'] > 0.06 and 0.01 < r['asc_mod32'] < 0.08
            and 0.05 < r['desc_mod32'] < 0.10 and r['vmod_ex'] < 0.06)

# ---------------------------------------------------------------- (e) fix
def parse_bbox(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    pages = re.split(r'<page ', txt)[1:]
    out = {}
    for i, pg in enumerate(pages, start=1):
        words = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', pg)
        out[i] = [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in words]
    return out
WB = parse_bbox('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/comparison-baseline/word-bbox.xml')
AR = set(range(0x0600, 0x0700)) | set(range(0xFB50, 0xFE00)) | set(range(0xFE70, 0xFF00))
def cls(ch):
    o = ord(ch)
    if o in AR: return 'arabic'
    if ch.isdigit() or o in range(0x0660, 0x066A) or o in range(0x06F0, 0x06FA): return 'digit'
    if ch.isalpha(): return 'latin'
    return 'other'

def line_words(r, k=0):
    """bbox words on the chunk's line k (Word side)."""
    t = TMK[(r['page'], r['block'])]
    dys = r['dys']
    if k >= len(dys): return []
    base_k = float(t['v']) + float(t['shift']) + k * float(t['pitch']) - dys[k]
    pred_ink = base_k - r['asc_ex']
    near = [w for w in WB[r['page']] if abs(w[1] - pred_ink) < 2.5]
    near.sort(key=lambda w: -w[0])
    return near, base_k

def line_content(r, k=0):
    ws, base_k = line_words(r, k)
    if not ws: return None
    # line direction: RTL if most words contain Arabic letters
    n_ar = sum(1 for w in ws if any(ord(c) in AR for c in w[4]))
    rtl = n_ar >= len(ws) / 2
    if rtl:
        first_w, last_w = ws[0][4], ws[-1][4]
        first_ch = first_w[::-1][0] if first_w else ''
        last_ch = last_w[::-1][-1] if last_w else ''
    else:
        first_w, last_w = ws[-1][4], ws[0][4]
        first_ch = first_w[0] if first_w else ''
        last_ch = last_w[-1] if last_w else ''
    ink_top = min(w[1] for w in ws); ink_bot = max(w[3] for w in ws)
    return dict(nwords=len(ws), rtl=rtl, first_w=first_w, last_w=last_w,
                first_ch=first_ch, last_ch=last_ch,
                first_cls=cls(first_ch) if first_ch else None,
                last_cls=cls(last_ch) if last_ch else None,
                has_digit=any(any(c.isdigit() for c in w[4]) for w in ws),
                starts_bullet=(first_ch == '•'),
                ink_asc=base_k - ink_top, ink_desc=ink_bot - base_k,
                ink_h=ink_bot - ink_top, base_k=base_k)

# fix (e) for line 1 of every chunk
for r in EX:
    c = line_content(r, 0)
    if c:
        r['line1_nwords'] = c['nwords']; r['line1_first_cls'] = c['first_cls']
        r['line1_last_cls'] = c['last_cls']; r['line1_first_word'] = c['first_w']
        r['line1_last_word'] = c['last_w']; r['line1_has_digit'] = c['has_digit']
        r['line1_starts_bullet'] = c['starts_bullet']
        r['line1_first_ch'] = c['first_ch']; r['line1_last_ch'] = c['last_ch']
        r['line1_ink_asc'] = c['ink_asc']; r['line1_ink_desc'] = c['ink_desc']
        r['line1_ink_h'] = c['ink_h']
json.dump(EX, open('/home/hatch/workspace/r43-scratch/features43.json', 'w'),
          ensure_ascii=False, indent=1)

print('=== (e) FIXED: first-line content ===')
for name, rs in [('TP', [r for r in EX if r1(r) and r['dec'] == 1]),
                 ('FP5', [r for r in EX if r1(r) and r['dec'] == 0]),
                 ('GB-true', [r for r in EX if abs(r['pitch_ex']-20.970) < 0.01 and drop_fires_solved(r) and r['dec'] == -1]),
                 ('GB-false', [r for r in EX if abs(r['pitch_ex']-20.970) < 0.01 and drop_fires_solved(r) and r['dec'] != -1]),
                 ('+2', [r for r in EX if r['dec'] == 2]),
                 ('+1', [r for r in EX if r['dec'] == 1]),
                 ('0', [r for r in EX if r['dec'] == 0])]:
    print(f'{name:9s} first_cls={Counter(r["line1_first_cls"] for r in rs)} '
          f'last_cls={Counter(r["line1_last_cls"] for r in rs)} '
          f'bullet={sum(1 for r in rs if r["line1_starts_bullet"])} '
          f'has_digit={sum(1 for r in rs if r["line1_has_digit"])}')
print('blk191:', repr(BY[191]['line1_first_word']), '->', repr(BY[191]['line1_last_word']),
      'first_ch', repr(BY[191]['line1_first_ch']), 'last_ch', repr(BY[191]['line1_last_ch']))
print('blk272:', repr(BY[272]['line1_first_word']), '->', repr(BY[272]['line1_last_word']),
      'first_ch', repr(BY[272]['line1_first_ch']), 'last_ch', repr(BY[272]['line1_last_ch']),
      'first_cls', BY[272]['line1_first_cls'], 'last_cls', BY[272]['line1_last_cls'])
print('blk260:', repr(BY[260]['line1_first_word']), '->', repr(BY[260]['line1_last_word']),
      'first_cls', BY[260]['line1_first_cls'])

# ---------------------------------------------------------------- 2. effective-n audit
TP = [r for r in EX if r1(r) and r['dec'] == 1]
FP5 = [r for r in EX if r1(r) and r['dec'] == 0]
GB = [r for r in EX if abs(r['pitch_ex'] - 20.970) < 0.01 and drop_fires_solved(r)]
GBT = [r for r in GB if r['dec'] == -1]; GBF = [r for r in GB if r['dec'] != -1]
print('\n=== effective-n audit for the part-A 0-error features ===')
for k in ['drift', 'slope', 'step12', 'step23', 'dy2', 'later_mean_minus_dy0', 'cum_dy']:
    n_tp = sum(1 for r in TP if r[k] is not None)
    n_fp = sum(1 for r in FP5 if r[k] is not None)
    tp_vals = sorted(r[k] for r in TP if r[k] is not None)
    print(f'{k:24s} TP with value: {n_tp}/51 (range {tp_vals[0]:+.3f}..{tp_vals[-1]:+.3f}); '
          f'FP5 with value: {n_fp}/5; blk191={BY[191][k]}')
for k in ['step12', 'drift', 'later_mean_minus_dy0', 'cum_intra']:
    n_t = sum(1 for r in GBT if r[k] is not None)
    n_f = sum(1 for r in GBF if r[k] is not None)
    print(f'{k:24s} GB-true with value: {n_t}/16; GB-false: {n_f}/16; blk272={BY[272][k]}')

# ---------------------------------------------------------------- 3. drift by dec, all multi-line chunks
print('\n=== drift / step12 distributions by dec (ALL multi-line chunks) ===')
for dec in (1, 0, -1, 2):
    sub = [r for r in EX if r['dec'] == dec and r['drift'] is not None]
    dr = sorted(r['drift'] for r in sub)
    s12 = sorted(r['step12'] for r in sub if r['step12'] is not None)
    if not dr:
        print(f'dec={dec:+d} multi-line n=0'); continue
    print(f'dec={dec:+d} multi-line n={len(sub)} drift: min {dr[0]:+.3f} q25 {dr[len(dr)//4]:+.3f} '
          f'med {dr[len(dr)//2]:+.3f} q75 {dr[3*len(dr)//4]:+.3f} max {dr[-1]:+.3f} '
          f'| neg-drift {sum(1 for v in dr if v < -0.01)}/{len(dr)} | step12<=-0.03: '
          f'{sum(1 for v in s12 if v <= -0.03)}/{len(s12)}')
print('multi-line chunks by (pitch class, dec):')
for p, name in ((30.592, 'bold30.6'), (20.970, '20.97'), (26.602, '26.6'), (33.252, '33.25')):
    sub = [r for r in EX if abs(r['pitch_ex'] - p) < 0.01 and r['drift'] is not None]
    print(f'  pitch {name}: n={len(sub)} dec={Counter(r["dec"] for r in sub)} '
          f'drift med {sorted(r["drift"] for r in sub)[len(sub)//2] if sub else 0:+.3f}')

# ---------------------------------------------------------------- 4. Word pitch vs ink extents
print('\n=== per-line Word pitch vs ink extents (all multi-line chunks) ===')
pairs = []  # (step_k, ink_desc_k, ink_asc_{k+1}, ink_h_k, ink_h_{k+1}, pitch, blk, k)
for r in EX:
    dys = r['dys']
    if len(dys) < 2: continue
    contents = [line_content(r, k) for k in range(len(dys))]
    if any(c is None for c in contents): continue
    for k in range(len(dys) - 1):
        step = dys[k+1] - dys[k]
        pairs.append((step, contents[k]['ink_desc'], contents[k+1]['ink_asc'],
                      contents[k]['ink_h'], contents[k+1]['ink_h'],
                      r['pitch_ex'], r['block'], k,
                      contents[k]['ink_asc'] + contents[k+1]['ink_desc']))
print(f'line pairs with ink data: {len(pairs)}')
import statistics
def corr(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x-mx)**2 for x in xs) * sum((y-my)**2 for y in ys))
    return num/den if den else float('nan')
steps = [p[0] for p in pairs]
for idx, name in ((1, 'ink_desc_k'), (2, 'ink_asc_k+1'), (3, 'ink_h_k'),
                  (4, 'ink_h_k+1'), (8, 'ink_asc_k + ink_desc_k+1')):
    print(f'  corr(step, {name}) = {corr(steps, [p[idx] for p in pairs]):+.3f}')
# step vs (ink_desc_k + ink_asc_k+1): Word pitch_k = desc_k + asc_{k+1} (+gap)?
# If Word pitch = ink_desc_k + ink_asc_{k+1} + C, then step = pitch - P
#   = (pitch - C) - (ink_desc_k + ink_asc_{k+1}); expect corr(step, sum) = -1.
s = [p[1]+p[2] for p in pairs]
print(f'  corr(step, ink_desc_k + ink_asc_k+1) = {corr(steps, s):+.3f}')
print(f'  step range: {min(steps):+.3f}..{max(steps):+.3f}; mean {statistics.mean(steps):+.4f}')
# Word pitch values directly
wp = [(p[5] - p[0], p[6], p[7]) for p in pairs]
print(f'  Word per-line pitch range: {min(w for w,_,_ in wp):.3f}..{max(w for w,_,_ in wp):.3f}')
print(f'  engine pitch values present: {sorted(set(round(p[5],3) for p in pairs))}')
# blk191 / blk272 line pairs
for b in (191, 192, 272, 260):
    r = BY[b]
    cs = [line_content(r, k) for k in range(len(r['dys']))]
    print(f'  blk{b}: pitch={r["pitch_ex"]:.3f} dys={r["dys"]}')
    for k, c in enumerate(cs):
        print(f'    line{k}: nwords={c["nwords"]} ink_asc={c["ink_asc"]:.2f} ink_desc={c["ink_desc"]:.2f} '
              f'ink_h={c["ink_h"]:.2f} first={c["first_w"]!r} last={c["last_w"]!r}')
    for k in range(len(r['dys'])-1):
        print(f'    Word pitch line{k}->{k+1}: {r["pitch_ex"] - (r["dys"][k+1]-r["dys"][k]):.3f}')

# ---------------------------------------------------------------- 5. blk272 1-error identification
print('\n=== blk272 near-separators: which chunk is the 1 error? ===')
for k, t in [('step12', -0.03), ('later_mean_minus_dy0', -0.01), ('drift', -0.03), ('cum_intra', -0.12)]:
    bad_t = [r['block'] for r in GBT if r[k] is not None and r[k] > t]
    bad_f = [r['block'] for r in GBF if r[k] is not None and r[k] <= t]
    print(f'{k} <= {t}: true ABOVE (missed): {bad_t}; false BELOW (false alarms): {bad_f}')
    print(f'   GB-true {k}: {sorted((r["block"], round(r[k],3)) for r in GBT if r[k] is not None)}')
    print(f'   GB-false {k}: {sorted((r["block"], round(r[k],3)) for r in GBF if r[k] is not None)}')

# ---------------------------------------------------------------- 6. cumulative drift plots p1/p77/p78 + +2 rule test
print('\n=== cumulative drift along p1, p77, p78 (body lines in order) ===')
WT = json.load(open('/home/hatch/workspace/r34-scratch/word-tm.json'))
for pg in (1, 77, 78):
    lines = []
    for r in sorted([x for x in EX if x['page'] == pg], key=lambda x: x['block']):
        for k, dy in enumerate(r['dys']):
            lines.append((r['block'], k, dy, r['dec'] if k == 0 else None))
    print(f'--- page {pg}: {len(lines)} body lines ---')
    cum = 0.0
    prev_dy = None; prev_blk = None
    for blk, k, dy, dec in lines:
        if prev_dy is not None and blk == prev_blk:
            cum += dy - prev_dy
        mark = ''
        if k == 0:
            mark = f'  <-- blk{blk} dec={dec:+d} dy0={dy:+.3f} cum_intra={cum:+.3f}'
        print(f'  blk{blk} line{k} dy={dy:+.3f}{mark}')
        prev_dy, prev_blk = dy, blk

print('\n=== +2 rule test over all 275 chunks ===')
print('Hypothesis: a chunk ceilings twice when accumulated drift since page top /')
print('since last jump / cum_intra crosses a threshold. Report +2 values vs +1/0 ranges.')
for k in ['cum_dy', 'cum_intra', 'drift_since_jump', 'dy0', 'woff0']:
    for name, rs in [('+2', [r for r in EX if r['dec'] == 2]),
                     ('+1', [r for r in EX if r['dec'] == 1]),
                     ('0', [r for r in EX if r['dec'] == 0])]:
        vs = sorted(r[k] for r in rs if r[k] is not None)
        print(f'  {k:18s} {name:3s} n={len(vs):3d} min {vs[0]:+.3f} med {vs[len(vs)//2]:+.3f} max {vs[-1]:+.3f}')
    print()
# rank of each +2 within its page on cum_dy / cum_intra
print('rank of +2 chunks on cum_dy within their page (1 = most negative):')
for r in [x for x in EX if x['dec'] == 2]:
    same = sorted([x for x in EX if x['page'] == r['page'] and x['cum_dy'] is not None],
                  key=lambda x: x['cum_dy'])
    rank = [x['block'] for x in same].index(r['block']) + 1
    print(f'  blk{r["block"]} p{r["page"]} cum_dy={r["cum_dy"]:+.3f} rank {rank}/{len(same)} '
          f'cum_intra={r["cum_intra"]:+.3f} drift_since_jump={r["drift_since_jump"]:+.3f} dy0={r["dy0"]:+.3f}')

# ---------------------------------------------------------------- 7. resid audit
print('\n=== resid audit: Word_first - floor_phase(v) - dec*0.12 ===')
res = [r['resid'] for r in EX if r['resid'] is not None]
print(f'n={len(res)} min {min(res):+.5f} max {max(res):+.5f} mean {statistics.mean(res):+.5f}')
print('resid by dec:')
for dec in (1, 0, -1, 2):
    vs = [r['resid'] for r in EX if r['dec'] == dec and r['resid'] is not None]
    print(f'  dec={dec:+d} n={len(vs)} min {min(vs):+.5f} max {max(vs):+.5f} '
          f'|resid|>0.01: {sum(1 for v in vs if abs(v) > 0.01)}')
print('largest |resid| chunks:', sorted(((abs(r["resid"]), r["block"], r["page"], r["dec"], round(r["resid"],4)) for r in EX if r["resid"] is not None), reverse=True)[:8])
print('\nwoff0 = Word_first - v (restates dec: true DROP ~ -vmod-0.12, floor ~ -vmod, ceiling ~ -vmod+0.12, +2 ~ -vmod+0.24):')
for dec in (1, 0, -1, 2):
    vs = sorted(r['woff0'] for r in EX if r['dec'] == dec and r['woff0'] is not None)
    print(f'  dec={dec:+d} woff0 range {vs[0]:+.3f}..{vs[-1]:+.3f}')

# ---------------------------------------------------------------- 8. per-line Word offset from phase floor
print('\n=== per-line Word offset from phase floor (Word_k - floor(v+k*pitch)) ===')
print('If Word drops the WHOLE chunk, offset_k stays ~ -0.12 for all k;')
print('if Word drops only line 1, offset_1,2 return to ~0.')
def floor_phase(v):
    ORIGIN, PERIOD = 83.5, 167.5
    SIZES = [0.03, 0.02, 0.03]
    jump, m = 0.0, 1
    while (v - ORIGIN) - jump > m * PERIOD:
        jump += SIZES[(m - 1) % 3]
        m += 1
    phi = round((0.02 + jump) * 100.0) / 100.0
    k = math.floor((v - phi) / GRID64 + 1e-9)
    return k * GRID64 + phi
for name, rs in [('GB-true (dec=-1)', GBT), ('GB-false (dec=0)', [r for r in GBF if r['dec']==0]),
                 ('dec=0 all', [r for r in EX if r['dec']==0]),
                 ('dec=+1 all', [r for r in EX if r['dec']==1])]:
    print(f'--- {name} ---')
    for k in range(4):
        offs = []
        for r in rs:
            if len(r['dys']) > k:
                t = TMK[(r['page'], r['block'])]
                word_k = float(t['v']) + float(t['shift']) + k*float(t['pitch']) - r['dys'][k]
                offs.append(word_k - floor_phase(r['v_ex'] + k*r['pitch_ex']))
        if offs:
            offs.sort()
            print(f'  line{k}: n={len(offs)} min {offs[0]:+.3f} med {offs[len(offs)//2]:+.3f} max {offs[-1]:+.3f}')
print('\nblk272 per-line floor offsets:')
r = BY[272]
for k in range(len(r['dys'])):
    t = TMK[(r['page'], r['block'])]
    word_k = float(t['v']) + float(t['shift']) + k*float(t['pitch']) - r['dys'][k]
    print(f'  line{k}: Word={word_k:.3f} floor={floor_phase(r["v_ex"]+k*r["pitch_ex"]):.3f} off={word_k-floor_phase(r["v_ex"]+k*r["pitch_ex"]):+.3f} (r61 shift={t["shift"]})')
print('blk260 per-line floor offsets:')
r = BY[260]
for k in range(len(r['dys'])):
    t = TMK[(r['page'], r['block'])]
    word_k = float(t['v']) + float(t['shift']) + k*float(t['pitch']) - r['dys'][k]
    print(f'  line{k}: Word={word_k:.3f} floor={floor_phase(r["v_ex"]+k*r["pitch_ex"]):.3f} off={word_k-floor_phase(r["v_ex"]+k*r["pitch_ex"]):+.3f} (r61 shift={t["shift"]})')
print('blk191 per-line floor offsets:')
r = BY[191]
for k in range(len(r['dys'])):
    t = TMK[(r['page'], r['block'])]
    word_k = float(t['v']) + float(t['shift']) + k*float(t['pitch']) - r['dys'][k]
    print(f'  line{k}: Word={word_k:.3f} floor={floor_phase(r["v_ex"]+k*r["pitch_ex"]):.3f} off={word_k-floor_phase(r["v_ex"]+k*r["pitch_ex"]):+.3f} (r61 shift={t["shift"]})')

# step12 by (dec, pitch class) to separate font-metric effect from drop effect
print('\n=== step12 by (dec, pitch class) ===')
for p, name in ((20.970, '20.97 regular'), (30.592, '30.59 bold'), (26.602, '26.60'), (33.252, '33.25')):
    for dec in (1, 0, -1):
        sub = [r for r in EX if abs(r['pitch_ex']-p) < 0.01 and r['dec'] == dec and r['step12'] is not None]
        if not sub: continue
        s = sorted(r['step12'] for r in sub)
        print(f'  pitch {name} dec={dec:+d} n={len(sub)} step12 med {s[len(s)//2]:+.3f} '
              f'min {s[0]:+.3f} max {s[-1]:+.3f} | <=-0.03: {sum(1 for v in s if v<=-0.03)}/{len(s)}')
