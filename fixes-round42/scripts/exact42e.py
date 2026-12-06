#!/usr/bin/env python3
"""Round 42 part 5 — the six dec=+2 headings with exact inputs."""
import json
from collections import Counter

rows = json.load(open('/home/hatch/workspace/r42-scratch/exact42.json'))
by_blk = {r['block']: r for r in rows}

PLUS2 = [r for r in rows if r['dec'] == 2]
print(f'dec=+2 chunks: {len(PLUS2)}')
for r in PLUS2:
    print(f"  blk{r['block']:3d} p{r['page']:3d} pitch={r['pitch_ex']:.3f} "
          f"v={r['v_ex']:.6f} vmod={r['vmod_ex']:.6f} phi={r['phi_ex']:.2f} "
          f"top={r['top_mod64']:.6f} desc={r['desc_mod64']:.6f} "
          f"la={r['la_ex']} lines_above={r['lines_above']} "
          f"sb={r['sb']} sa={r['sa']} line_tw={r['line_tw']} keepNext={r['keepNext']} "
          f"is_heading={r['is_heading']} jc={r['jc']} text={r['text'][:30]!r}")

# Comparison sets: same-pitch bold chunks that ceiling (+1) or floor (0)
print('\n=== same-pitch siblings (pitch 26.602 / 30.592, bold) ===')
for p in (26.602, 30.592):
    sib = [r for r in rows if abs(r['pitch_ex'] - p) < 0.01 and r['bold_ex']]
    print(f'pitch {p}: n={len(sib)} dec={Counter(r["dec"] for r in sib)}')
    for r in sorted(sib, key=lambda x: x['block']):
        print(f"  blk{r['block']:3d} p{r['page']:3d} dec={r['dec']:+d} "
              f"vmod={r['vmod_ex']:.6f} top={r['top_mod64']:.6f} "
              f"desc={r['desc_mod64']:.6f} phi={r['phi_ex']:.2f} la={r['la_ex']} "
              f"sb={r['sb']} sa={r['sa']} line_tw={r['line_tw']} keepNext={r['keepNext']} "
              f"gap={r['gap'] if r['gap'] is None else round(r['gap'],3)} "
              f"prev_dec={r['prev_dec']} nlines={r['para_lines_all']} "
              f"text={r['text'][:26]!r}")

print('\n=== single-feature separation: +2 (6) vs +1 ceilings (64) vs 0 floors ===')
CEIL = [r for r in rows if r['dec'] == 1]
FLR = [r for r in rows if r['dec'] == 0]
for k in ['vmod_ex', 'phi_ex', 'v_ex', 'pitch_mod64', 'asc_mod64', 'desc_mod64',
          'top_mod64', 'la_ex', 'lines_above', 'size_ex', 'sb', 'sa',
          'chunk_idx', 'n_lines_chunk', 'para_lines_all', 'gap', 'prev_vmod',
          'para_n_runs']:
    def rng(rs):
        vs = sorted(r[k] for r in rs if r[k] is not None)
        return (vs[0], vs[-1], len(vs)) if vs else None
    print(f'  {k:16s} +2 {rng(PLUS2)}  +1 {rng(CEIL)}  0 {rng(FLR)}')

print('\n=== +0.24 hypothesis: what spacing component could add exactly 0.24? ===')
print('All six +2s: sb=0 sa=0 line_tw = 240/None (see above); all single-line, first chunk.')
print('Check: do the +2s share a docx paragraph property their +1 siblings lack?')
for r in PLUS2:
    print(f"  blk{r['block']}: pstyle={r['pstyle']} jc={r['jc']} "
          f"first_sz={r['first_sz']} first_class={r['first_class']} "
          f"first_italic={r['first_italic']} para_bold_any={r['para_bold_any']} "
          f"para_n_runs={r['para_n_runs']} widow={r['widowControl']} "
          f"at_top={r['at_top']} prev_type={r['prev_type']} next_type={r['next_type']} "
          f"prev_sb={r['prev_sb']} prev_sa={r['prev_sa']} next_sb={r['next_sb']} next_sa={r['next_sa']}")
print('\nSame-page +1 siblings of the p77/p78 +2s (spacing comparison):')
for r in sorted([x for x in rows if x['page'] in (77, 78) and x['dec'] == 1],
                key=lambda x: x['block']):
    print(f"  blk{r['block']:3d} p{r['page']} dec=+1 pitch={r['pitch_ex']:.3f} "
          f"sb={r['sb']} sa={r['sa']} line_tw={r['line_tw']} keepNext={r['keepNext']} "
          f"vmod={r['vmod_ex']:.6f} text={r['text'][:26]!r}")
