#!/usr/bin/env python3
"""Round 49 step 2c: hhea/OS/2 metrics of the TNR/SA/Carlito faces.
Hypothesis: dy0 (Word first baseline - WC first baseline, LTR) equals
half the font's hhea lineGap at the run size, if Word distributes the
line gap half above / half below the ascent while WC puts it all below
(or vice versa). Bold vs regular would then separate iff their lineGaps differ.
"""
from fontTools.ttLib import TTFont
import glob

for p in (sorted(glob.glob('/usr/share/fonts/truetype/times-new-roman/*.ttf')) +
          sorted(glob.glob('/usr/share/fonts/truetype/simplified-arabic/*.ttf')) +
          sorted(glob.glob('/usr/share/fonts/truetype/carlito/*.ttf'))):
    f = TTFont(p)
    h = f['hhea']
    o = f['OS/2']
    upm = f['head'].unitsPerEm
    name = p.split('/')[-1]
    print(f"{name:35} upm={upm} hhea asc={h.ascent} desc={h.descent} gap={h.lineGap} | "
          f"typo asc={o.sTypoAscender} desc={o.sTypoDescender} gap={o.sTypoLineGap} "
          f"win asc={o.usWinAscent} desc={o.usWinDescent}")
    for sz in (11, 12, 14, 16):
        print(f"    gap/2 @ {sz}pt = {h.lineGap / upm * sz:.3f} pt; "
              f"typo-gap/2 @ {sz} = {o.sTypoLineGap / upm * sz:.3f} pt; "
              f"hhea line height @ {sz} = {(h.ascent - h.descent + h.lineGap) / upm * sz:.3f} pt; "
              f"typo line height @ {sz} = {(o.sTypoAscender - o.sTypoDescender + o.sTypoLineGap) / upm * sz:.3f} pt")
