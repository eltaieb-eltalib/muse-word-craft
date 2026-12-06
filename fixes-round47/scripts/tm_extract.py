#!/usr/bin/env python3
"""Extract exact text baselines (Tm y, top-based) per page from a PDF.

Minimal PDF reader: parses the object list, walks the page tree from the
Catalog, decompresses content streams (FlateDecode), and collects Tm
operators with an identity text matrix. Groups them into lines (0.5 pt
cluster) and prints one sorted baseline list per page.

Usage: tm_extract.py <pdf> [first_page last_page] -> JSON on stdout:
  {page: [baseline, ...]} (top-based points, 2 decimals)
"""
import re, sys, zlib, json

def parse_pdf(path):
    data = open(path, 'rb').read()
    objs = {}
    for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj\b', data):
        num = int(m.group(1))
        start = m.end()
        end = data.find(b'endobj', start)
        objs[num] = data[start:end]
    return data, objs

def ref_target(objs, num):
    return objs.get(num, b'')

def find_pages(data, objs):
    # catalog
    cat = None
    for num, body in objs.items():
        if b'/Type' in body and b'/Catalog' in body:
            cat = body
            break
    m = re.search(rb'/Pages\s+(\d+)\s+\d+\s+R', cat)
    pages_root = int(m.group(1))
    order = []
    def walk(num):
        body = objs[num]
        if re.search(rb'/Type\s*/Page(?![a-zA-Z])', body):
            order.append(num)
            return
        for kid in re.findall(rb'(\d+)\s+\d+\s+R', body.split(b'/Kids')[1].split(b']')[0]):
            walk(int(kid))
    walk(pages_root)
    return order

def mediabox_height(body):
    m = re.search(rb'/MediaBox\s*\[\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\]', body)
    if m:
        return float(m.group(4)) - float(m.group(2))
    return 792.0

def content_streams(data, objs, page_body):
    m = re.search(rb'/Contents\s+(\d+)\s+\d+\s+R', page_body)
    refs = []
    if m:
        refs = [int(m.group(1))]
    else:
        m2 = re.search(rb'/Contents\s*\[([^\]]+)\]', page_body)
        if m2:
            refs = [int(x) for x in re.findall(rb'(\d+)\s+\d+\s+R', m2.group(1))]
    out = []
    for r in refs:
        body = objs.get(r, b'')
        sm = re.search(rb'stream\r?\n', body)
        if not sm:
            continue
        start = sm.end()
        end = body.find(b'endstream', start)
        raw = body[start:end]
        if b'FlateDecode' in body:
            try:
                raw = zlib.decompress(raw)
            except Exception:
                continue
        out.append(raw)
    return out

TM = re.compile(rb'([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+Tm')

def main():
    path = sys.argv[1]
    lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    hi = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
    data, objs = parse_pdf(path)
    pages = find_pages(data, objs)
    result = {}
    for i, pnum in enumerate(pages):
        pg = i + 1
        if pg < lo or pg > hi:
            continue
        body = objs[pnum]
        h = mediabox_height(body)
        ys = []
        for stream in content_streams(data, objs, body):
            for tm in TM.finditer(stream):
                a, b, c, d, e, f = (float(x) for x in tm.groups())
                if abs(a - 1) < 0.01 and abs(b) < 0.01 and abs(c) < 0.01 and abs(abs(d) - 1) < 0.01:
                    # d=+1: PDF bottom-based -> top = h - f (Word).
                    # d=-1: Krilla emits '1 0 0 -1 0 H cm' first, so Tm y is
                    # already top-based.
                    ys.append(round(f if d < 0 else h - f, 3))
        # cluster into lines (0.5 pt)
        ys.sort()
        lines = []
        for y in ys:
            if lines and y - lines[-1][-1] < 0.5:
                lines[-1].append(y)
            else:
                lines.append([y])
        baselines = [round(sum(g) / len(g), 2) for g in lines]
        result[pg] = baselines
    json.dump(result, sys.stdout, indent=1)

if __name__ == '__main__':
    main()
