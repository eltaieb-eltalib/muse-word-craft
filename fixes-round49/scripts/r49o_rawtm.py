#!/usr/bin/env python3
"""Round 49 step 3b: raw (ungrouped) Tm y values per page of probe33-word.pdf
and probe33-wc.pdf, to check whether a 0.5pt cluster merges two distinct
cell first lines (e.g. P3 row1 item 129.02 vs number 129.34 -> mean 129.18)."""
import sys
sys.path.insert(0, '/home/hatch/workspace/r34-scratch')
import importlib.util
spec = importlib.util.spec_from_file_location('tmex', '/home/hatch/workspace/r34-scratch/tm_extract.py')
tmex = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tmex)

for path in ('/home/hatch/workspace/r33-scratch/probe33-word.pdf',
             '/home/hatch/workspace/r33-scratch/probe33-wc.pdf'):
    print(f'### {path.split("/")[-1]}')
    data, objs = tmex.parse_pdf(path)
    pages = tmex.find_pages(data, objs)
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
        print(f'  p{i+1} raw ({len(ys)}): {ys}')
