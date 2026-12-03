#!/usr/bin/env python3
"""Phase 11 visuals.

* Viewer images: 110 dpi JPEGs (resized from the 150 dpi PNG renders)
  in viewer/word/ and viewer/wordcraft/.
* Side-by-side JPEGs for 5 sample pages in side-by-side/:
  cover (Word 1 / WC 1), TOC (7 / 9), body (30 / 33), table (87 / 96),
  footnote (27 / 30).
* Overlay + difference heatmap JPEGs for every content-aligned pair
  (Word page vs its primary WC page) in overlay/ and heatmap/:
  overlay: black background, Word ink in RED, WordCraft ink in GREEN,
  ink present in both in YELLOW. Heatmap: |pixel difference| on the
  'inferno' colormap (matplotlib), 0 = black, large = yellow/white.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
SCALE = 110 / 150

SAMPLES = {  # word_page: (wc_primary, label)
    1: (1, 'cover'),
    7: (9, 'toc'),
    30: (33, 'body'),
    87: (96, 'table'),
    27: (30, 'footnote'),
}

def load_gray_150(path):
    return np.asarray(Image.open(path).convert('L'))

def to_110(arr):
    img = Image.fromarray(arr.astype(np.uint8))
    w, h = img.size
    return img.resize((round(w * SCALE), round(h * SCALE)), Image.LANCZOS)

def main():
    metrics = json.loads((BASE / 'metrics.json').read_text())
    # 1. viewer JPEGs
    for src_dir, dst_dir in [('word', 'viewer/word'), ('wordcraft', 'viewer/wordcraft')]:
        out = BASE / dst_dir
        out.mkdir(parents=True, exist_ok=True)
        for png in sorted((BASE / src_dir).glob('p-*.png')):
            jpg = out / (png.stem + '.jpg')
            if not jpg.exists():
                to_110(load_gray_150(png)).save(jpg, 'JPEG', quality=78)
        print(f'{dst_dir}: {len(list(out.glob("*.jpg")))} JPEGs')
    # 2. side-by-side samples (110 dpi)
    sbs = BASE / 'side-by-side'
    sbs.mkdir(exist_ok=True)
    for wp, (wc, label) in SAMPLES.items():
        a = to_110(load_gray_150(BASE / f'word/p-{wp:03d}.png'))
        b = to_110(load_gray_150(BASE / f'wordcraft/p-{wc:03d}.png'))
        canvas = Image.new('L', (a.width + b.width + 12, max(a.height, b.height)), 255)
        canvas.paste(a, (0, 0))
        canvas.paste(b, (a.width + 12, 0))
        canvas.save(sbs / f'word{wp:03d}-vs-wc{wc:03d}-{label}.jpg', 'JPEG', quality=82)
        print(f'side-by-side: Word {wp} vs WC {wc} ({label})')
    # 3. overlay + heatmap for every aligned pair (110 dpi)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ov_dir, hm_dir = BASE / 'overlay', BASE / 'heatmap'
    ov_dir.mkdir(exist_ok=True)
    hm_dir.mkdir(exist_ok=True)
    for r in metrics:
        wp, wc = r['word_page'], r['wc_primary']
        a = load_gray_150(BASE / f'word/p-{wp:03d}.png').astype(np.float64)
        b = load_gray_150(BASE / f'wordcraft/p-{wc:03d}.png').astype(np.float64)
        ink_a = 255.0 - a
        ink_b = 255.0 - b
        ov = np.zeros((*a.shape, 3), dtype=np.uint8)
        ov[..., 0] = ink_a.astype(np.uint8)   # Word ink -> red
        ov[..., 1] = ink_b.astype(np.uint8)   # WordCraft ink -> green
        to_110(ov).save(ov_dir / f'word{wp:03d}-vs-wc{wc:03d}.jpg', 'JPEG', quality=72)
        diff = np.abs(a - b)
        fig = plt.figure(figsize=(diff.shape[1] / 110, diff.shape[0] / 110), dpi=110)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.axis('off')
        ax.imshow(diff, cmap='inferno', vmin=0, vmax=255)
        fig.savefig(hm_dir / f'word{wp:03d}-vs-wc{wc:03d}.jpg', dpi=110)
        plt.close(fig)
    print(f'overlay: {len(list(ov_dir.glob("*.jpg")))}  heatmap: {len(list(hm_dir.glob("*.jpg")))}')

if __name__ == '__main__':
    main()
