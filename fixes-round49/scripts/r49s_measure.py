#!/usr/bin/env python3
"""Round 49 re-measurement (Phase-11 style, r62 -> r63 with the vAlign cell rule).
1. Render the SM thesis with the NEW release binary -> r49 PDF (page count must stay 100).
2. pdftoppm -gray at 150 and 300 dpi; per-page SSIM vs the Word renders
   (r41-scratch/measure/word/ at 150 dpi; r42-scratch/dpi300/word/ at 300 dpi).
3. Compare per-page SSIM against the r62 baseline
   (r48-scratch/ssim150-r48.json at 150 dpi; r48-scratch/ssim300-r48.json at 300 dpi).
   Ship rule: any page regressing > 0.002 at 150 dpi => REVERT.
4. Also re-render the three Round-49 probes with the new binary and record the
   new WC predictions (the Word runs will test r63, not r62).
"""
import json, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

R49 = Path('/home/hatch/workspace/r49-scratch')
REPO = Path('/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic')
CLI = REPO / 'target/release/wordcraft-cli'
SM_DOCX = Path('/home/hatch/workspace/win7/transfer/thesis-v3.docx')
WORD150 = Path('/home/hatch/workspace/r41-scratch/measure/word')
WORD300 = Path('/home/hatch/workspace/r42-scratch/dpi300/word')
R62_150 = {r['page']: r['ssim'] for r in json.load(open('/home/hatch/workspace/r48-scratch/ssim150-r48.json'))['rows']}
R62_300 = {r['page']: r['ssim'] for r in json.load(open('/home/hatch/workspace/r48-scratch/ssim300-r48.json'))['rows']}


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
    run(['pdftoppm', '-gray', '-r', str(dpi), '-png', str(R49 / 'sm-r49.pdf'), str(out_dir / 'p')])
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
    run([str(CLI), 'convert', str(SM_DOCX), str(R49 / 'sm-r49.pdf')])
    n = pages(R49 / 'sm-r49.pdf')
    print(f'r49 PDF pages: {n} (must be 100)')
    assert n == 100, f'page count changed: {n}'
    # 2+3. SSIM at 150 and 300 dpi
    for dpi, word_dir, base in ((150, WORD150, R62_150), (300, WORD300, R62_300)):
        rows = measure(dpi, word_dir, R49 / f'dpi{dpi}' / 'r49')
        deltas = [(r['page'], round(r['ssim'] - base[r['page']], 4)) for r in rows]
        new_mean = sum(r['ssim'] for r in rows) / len(rows)
        old_mean = sum(base.values()) / len(base)
        regr = [(p, d) for p, d in deltas if d < -0.002]
        impr = [(p, d) for p, d in deltas if d > 0.002]
        print(f'{dpi} dpi: mean {old_mean:.4f} -> {new_mean:.4f} (delta {new_mean - old_mean:+.4f}); '
              f'min {min(r["ssim"] for r in rows):.4f} (was {min(base.values()):.4f})')
        print(f'  regressions >0.002: {len(regr)} {regr}')
        print(f'  improvements >0.002: {len(impr)} {impr}')
        print(f'  worst pages now: {sorted((r["ssim"], r["page"]) for r in rows)[:6]}')
        (R49 / f'ssim{dpi}-r49.json').write_text(json.dumps(
            {'rows': rows, 'deltas': [{'page': p, 'delta': d} for p, d in deltas],
             'mean': round(new_mean, 4), 'old_mean': round(old_mean, 4),
             'regressions': regr, 'improvements': impr}, indent=1))
        print(f'  wrote {R49}/ssim{dpi}-r49.json')
    # 4. re-render the Round-49 probes with the new binary
    for probe in ('probe34c', 'probe34n', 'probe34d'):
        run([str(CLI), 'convert', str(R49 / f'{probe}.docx'), str(R49 / f'{probe}-r63.pdf')])
        out = subprocess.run(['python3', '/home/hatch/workspace/r34-scratch/tm_extract.py',
                              str(R49 / f'{probe}-r63.pdf')],
                             capture_output=True, text=True, check=True).stdout
        tm = json.loads(out)
        print(f'{probe}-r63 Tm:')
        for pg in sorted(tm, key=int):
            print(f'  p{pg}: {tm[pg]}')
        (R49 / f'{probe}-r63-tm.json').write_text(json.dumps(tm, indent=1))


if __name__ == '__main__':
    main()
