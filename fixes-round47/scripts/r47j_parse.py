#!/usr/bin/env python3
"""Round 47 step 2 — POM anchor-log parser (no bbox matching).

Parses WORDCRAFT_ANCHOR_DUMP output (anchor3.log) into anchor_table3.json
in the anchor_analysis2 format (body rows only; dy/anchor_err/drift None —
the Tm pipeline supplies dys). Dedupe by (page, block, l0), keeping the
LAST line (multi-pass render), exactly like anchor_analysis2.parse_dump.
"""
import re, json, sys

ANCHOR_RE = re.compile(
    r'^ANCHOR page=(\d+) block=(\d+) l0=(\d+) l1=(\d+) v=([\d.\-]+) shift=([\d.\-]+) '
    r'pitch=([\d.\-]+) asc=([\d.\-]+) desc=([\d.\-]+) sb=([\d.\-]+) sa=([\d.\-]+) '
    r'keep_next=(\w+) keep_lines=(\w+) at_top=(\w+) notes=(\d+) carry=(\d+) '
    r'prev_kind=(\w+) prev=(None|Some\(.*?\)) anchor_y=([\d.\-]+) y=([\d.\-]+) '
    r'lead=([\d.\-]+) text="((?:[^"\\]|\\.)*)" lines=\[(.*)\]$')
ANCHOR_KEYS = ['page', 'block', 'l0', 'l1', 'v', 'shift', 'pitch', 'asc', 'desc',
               'sb', 'sa', 'keep_next', 'keep_lines', 'at_top', 'notes', 'carry',
               'prev_kind', 'prev', 'anchor_y', 'y', 'lead', 'text', 'lines']
RUST_ESC = re.compile(r'\\u\{([0-9a-fA-F]+)\}|\\(.)')

def rust_unescape(s):
    def rep(m):
        if m.group(1):
            return chr(int(m.group(1), 16))
        c = m.group(2)
        return {'n': '\n', 't': '\t', 'r': '\r', '"': '"', '\\': '\\'}.get(c, c)
    return RUST_ESC.sub(rep, s)

log_path, out_path = sys.argv[1], sys.argv[2]
body, dups, unmatched = [], 0, 0
for line in open(log_path, encoding='utf-8', errors='replace'):
    line = line.rstrip('\n')
    m = ANCHOR_RE.match(line)
    if not m:
        if line.startswith('ANCHOR'):
            unmatched += 1
            print('UNPARSED:', line[:160])
        continue
    d = dict(zip(ANCHOR_KEYS, m.groups()))
    d['text'] = rust_unescape(d['text'])
    # PHYSICAL-PAGE CORRECTION (round 47, POM): the dump's `page` is
    # pb.pages.len()+1, but during emit pb.pages.len() already equals the
    # physical page (pages are pushed before their content flows), so the
    # dump page is physical+1 uniformly (verified: 259/275 text-matched
    # chunks sit exactly one page below their dump page, 0 at offset 0).
    # The in-code form should be pb.pages.len() (no +1) if re-added.
    d['page'] = str(int(d['page']) - 1)
    key = (int(d['page']), int(d['block']), int(d['l0']))
    if key in {(int(b['page']), int(b['block']), int(b['l0'])) for b in body}:
        dups += 1
    body = [b for b in body if (int(b['page']), int(b['block']), int(b['l0'])) != key]
    body.append({**d, 'kind': 'body', 'dy': None, 'anchor_err': None,
                 'drift': None, 'match': None})
print(f'parsed {len(body)} body chunks, {dups} duplicate lines, {unmatched} unparsed ANCHOR lines')
print(f"pages: {min(int(b['page']) for b in body)}..{max(int(b['page']) for b in body)}")
json.dump(body, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
