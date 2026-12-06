#!/usr/bin/env python3
"""Round 48 re-measurement (Phase-11 style, r61 -> r62 with the break fix).
1. Render the SM thesis with the NEW release binary -> r48 PDF (page count must stay 100).
2. pdftoppm -gray at 150 and 300 dpi; per-page SSIM vs the Word renders
   (r41-scratch/measure/word/ at 150 dpi; r42-scratch/dpi300/word/ at 300 dpi).
3. Compare per-page SSIM against the r61 baseline
   (r41-scratch/measure-reverted/metrics.json at 150 dpi;
    fixes-round42/ssim300.json render=r61 at 300 dpi).
   Ship rule: any page regressing > 0.002 at 150 dpi => REVERT.
4. Also re-render probe34.docx and check the C10 first baseline (must be 81.48).
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

R48 = Path('/home/hatch/workspace/r48-scratch')
REPO = Path('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic')
CLI = REPO / 'target/release/wordcraft-cli'
SM_DOCX = Path('/home/hatch/workspace/win7/transfer/thesis-v3.docx')
WORD_PDF = Path('/home/hatch/workspace/sm-purchase-analysis/thesis-final-v3-gridfix.pdf')
WORD150 = Path('/home/hatch/workspace/r41-scratch/measure/word')
WORD300 = Path('/home/hatch/workspace/r42-scratch/dpi300/word')
R61_150 = json.load(open('/home/hatch/workspace/r41-scratch/measure-reverted/metrics.json'))
R61_300 = {r['page']: r['ssim300'] for r in json.load(open(REPO / 'fixes-round42/ssim300.json'))
           if r['render'] == 'r61'}


def run(cmd, **kw):
    print('+', ' '.join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, check=True, **kw)


def pages(pdf):
    out = subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True, check=True).stdout
    return int([l for l in out.splitlines() if l.startswith('Pages:')][0].split(':')[1])


def ssim(a, b):
    from skimage.metrics import structural_similarity
    return float(structural_similarity(a, b, data_range=255))


def load_gray(p):
    return np.asarray(Image.open(p).convert('L'), dtype=np.float64)


def measure(dpi, word_dir, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    run(['pdftoppm', '-gray', '-r', str(dpi), '-png', str(R48 / 'sm-r48.pdf'), str(out_dir / 'p')])
    rows = []
    for pg in range(1, 101):
        wa = load_gray(word_dir / f'p-{pg:03d}.png')
        wb = load_gray(out_dir / f'p-{pg:03d}.png')
        assert wa.shape == wb.shape, (pg, wa.shape, wb.shape)
        d = np.abs(wa - wb)
        rows.append({'page': pg, 'ssim': round(ssim(wa, wb), 4),
                     'pixdiff': round(float(d.mean()), 3)})
    return rows


def main():
    # 1. render SM thesis with the new binary
    run([str(CLI), 'convert', str(SM_DOCX), str(R48 / 'sm-r48.pdf')])
    n = pages(R48 / 'sm-r48.pdf')
    print(f'r48 PDF pages: {n} (must be 100)')
    assert n == 100, f'page count changed: {n}'
    # probe34 re-render for the C10 check
    run([str(CLI), 'convert', '/home/hatch/workspace/r34-scratch/probe34.docx',
         str(R48 / 'probe34-r48.pdf')])
    out = subprocess.run(['python3', '/home/hatch/workspace/r34-scratch/tm_extract.py',
                          str(R48 / 'probe34-r48.pdf')],
                         capture_output=True, text=True, check=True).stdout
    tm = json.loads(out)
    print('probe34-r48 p33 (C10-100) Tm baselines:', tm.get('33'))
    print('  Word C10 first baseline is 81.48; WC r61 was 82.22 (0.74 low).')
    # 2+3. SSIM at 150 and 300 dpi
    for dpi, word_dir, base, key in ((150, WORD150, R61_150, 'ssim_same_num'),
                                     (300, WORD300, R61_300, None)):
        rows = measure(dpi, word_dir, R48 / f'dpi{dpi}' / 'r48')
        if key:
            old = {r['word_page']: r[key] for r in base}
        else:
            old = base
        deltas = [(r['page'], round(r['ssim'] - old[r['page']], 4)) for r in rows]
        new_mean = sum(r['ssim'] for r in rows) / len(rows)
        old_mean = sum(old.values()) / len(old)
        regr = [(p, d) for p, d in deltas if d < -0.002]
        impr = [(p, d) for p, d in deltas if d > 0.002]
        print(f'{dpi} dpi: mean {old_mean:.4f} -> {new_mean:.4f} (delta {new_mean - old_mean:+.4f}); '
              f'min {min(r["ssim"] for r in rows):.4f} (was {min(old.values()):.4f})')
        print(f'  regressions >0.002: {len(regr)} {regr}')
        print(f'  improvements >0.002: {len(impr)} {impr}')
        print(f'  worst pages now: {sorted((r["ssim"], r["page"]) for r in rows)[:6]}')
        (R48 / f'ssim{dpi}-r48.json').write_text(json.dumps(
            {'rows': rows, 'deltas': [{'page': p, 'delta': d} for p, d in deltas],
             'mean': round(new_mean, 4), 'old_mean': round(old_mean, 4),
             'regressions': regr, 'improvements': impr}, indent=1))
        print(f'  wrote {R48}/ssim{dpi}-r48.json')


if __name__ == '__main__':
    main()
