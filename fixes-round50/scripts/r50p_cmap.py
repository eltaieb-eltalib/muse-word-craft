#!/usr/bin/env python3
"""Round 50 step 2b: font cmap facts for the LTR option attribution.
Checks the ACTUAL font files (~/workspace/fonts/) with fontTools:
does TNR / Arial contain U+25CB (white circle) and U+2610 (ballot box)?
Run: python3 r50p_cmap.py  (output also saved as r50p_cmap.out)"""
from fontTools.ttLib import TTFont
import glob
for p in sorted(glob.glob('/home/hatch/workspace/fonts/Times-New-Roman*.ttf')) + \
         sorted(glob.glob('/home/hatch/workspace/fonts/Arial*.ttf')):
    f = TTFont(p)
    cmap = f.getBestCmap()
    print(p.split('/')[-1], '| U+25CB:', 0x25CB in cmap, '| U+2610:', 0x2610 in cmap,
          '| U+25CF:', 0x25CF in cmap, '| U+2713:', 0x2713 in cmap,
          '| asc/desc/gap/upm:', f['hhea'].ascent, f['hhea'].descent,
          f['hhea'].lineGap, f['head'].unitsPerEm)
