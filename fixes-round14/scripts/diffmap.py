"""Localize pixel differences between Word and WC renders of a page."""
import sys
import numpy as np
from PIL import Image

BASE = '/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round14/'

def analyze(p):
    w = np.asarray(Image.open(f'{BASE}word/p-{p:03d}.png').convert('L'), dtype=np.int16)
    c = np.asarray(Image.open(f'{BASE}wordcraft/p-{p:03d}.png').convert('L'), dtype=np.int16)
    assert w.shape == c.shape, (w.shape, c.shape)
    d = np.abs(w - c)
    mask = d > 30
    H, W = mask.shape
    print(f'===== PAGE {p}: {mask.sum()} diff px ({100*mask.mean():.2f}% of page), mean|d|={d.mean():.2f} =====')
    # y-bands of 50 px (150 dpi -> 50px = 24 pt)
    print('  y-band (px range, pt range): diff px')
    for y0 in range(0, H, 100):
        n = mask[y0:y0+100].sum()
        if n > 200:
            print(f'    y {y0:4d}-{y0+100:4d} px ({y0/150*72:5.1f}-{(y0+100)/150*72:5.1f} pt): {n:6d}')
    # x-thirds
    print('  x-thirds: left/mid/right diff px:')
    print(f'    {mask[:, :W//3].sum():6d} / {mask[:, W//3:2*W//3].sum():6d} / {mask[:, 2*W//3:].sum():6d}')
    # save red-overlay diff image (downscaled 2x for size)
    overlay = np.zeros((H, W, 3), dtype=np.uint8)
    overlay[..., 0] = 255
    overlay[..., 1] = 255 - mask.astype(np.uint8) * 255
    overlay[..., 2] = 255 - mask.astype(np.uint8) * 255
    # blend with word gray for context
    base = np.asarray(Image.open(f'{BASE}word/p-{p:03d}.png').convert('L'))
    out = np.stack([base, base, base], axis=-1)
    out[mask] = [255, 0, 0]
    Image.fromarray(out).resize((W // 2, H // 2)).save(f'/home/hatch/workspace/WordCraft-Word-Fidelity-Arabic/fixes-round14/p{p:03d}-diff.png')
    print(f'  saved fixes-round14/p{p:03d}-diff.png')

if __name__ == '__main__':
    for p in [int(x) for x in sys.argv[1:]]:
        analyze(p)
