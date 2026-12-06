#!/usr/bin/env python3
"""Round 42 step 1 — 300-dpi SSIM arbiter test.

Same Phase-11 method as compute_metrics.py (scikit-image 0.26.0
structural_similarity, 11x11 Gaussian window, K1=0.01, K2=0.03,
data_range=255; pixdiff mean |a-b| + % pixels |a-b| > 30), but on
300-dpi grayscale renders (2550x3300) instead of 150-dpi.
Alignment is 1:1 on all 100 pages for r61/r41b/r63 (verified in rounds
40-41), so same-number pairs are the aligned pairs.
Renders: r42-scratch/dpi300/{word,r61,r41b,r63}/p-*.png (pdftoppm -gray -r 300).
Writes results incrementally to ssim300.json (one row per page per render).
"""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path('/home/hatch/workspace/r42-scratch/dpi300')
OUT = Path('/home/hatch/workspace/r42-scratch/ssim300.json')
RENDERS = ['r61', 'r41b', 'r63']


def load_gray(path):
    return np.asarray(Image.open(path).convert('L'), dtype=np.float64)


def one(job):
    render, page = job
    wa = load_gray(BASE / 'word' / f'p-{page:03d}.png')
    wb = load_gray(BASE / render / f'p-{page:03d}.png')
    assert wa.shape == wb.shape, (wa.shape, wb.shape)
    from skimage.metrics import structural_similarity
    ss = float(structural_similarity(wa, wb, data_range=255))
    d = np.abs(wa - wb)
    return {'render': render, 'page': page, 'ssim300': round(ss, 4),
            'pixdiff300': round(float(d.mean()), 3),
            'pct_gt30_300': round(float((d > 30).mean() * 100.0), 2)}


def main():
    done = {}
    if OUT.exists():
        for r in json.loads(OUT.read_text()):
            done[(r['render'], r['page'])] = r
    jobs = [(ren, p) for ren in RENDERS for p in range(1, 101)
            if (ren, p) not in done]
    print(f'{len(done)} rows already done, {len(jobs)} to go', flush=True)
    t0 = time.time()
    rows = list(done.values())
    if jobs:
        with Pool(2) as pool:
            for i, r in enumerate(pool.imap_unordered(one, jobs, chunksize=4)):
                rows.append(r)
                if (i + 1) % 20 == 0:
                    rows_sorted = sorted(rows, key=lambda x: (x['render'], x['page']))
                    OUT.write_text(json.dumps(rows_sorted, indent=1))
                    print(f'{i + 1}/{len(jobs)} ({time.time() - t0:.0f}s) '
                          f'last: {r["render"]} p{r["page"]} SSIM={r["ssim300"]:.4f}',
                          flush=True)
    rows = sorted(rows, key=lambda x: (x['render'], x['page']))
    OUT.write_text(json.dumps(rows, indent=1))
    print(f'done in {time.time() - t0:.0f}s; wrote {OUT} ({len(rows)} rows)', flush=True)


if __name__ == '__main__':
    main()
