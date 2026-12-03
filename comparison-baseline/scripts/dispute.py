#!/usr/bin/env python3
"""Adjudicate shared (boundary-straddling) WordCraft pages.

For each disputed WC page, count how many of its normalised words match
(as contiguous SequenceMatcher blocks) the preceding Word page vs the
following Word page. The page belongs to the side contributing the bulk
of its words. WC p2 is the cover-year spill ("م2026", 1 word) and WC p8
the abstract tail (12 words) — both judged on content identity, not bulk.
Prints a verdict table; the caller applies the verdicts to alignment.json.
"""
import json, re
from difflib import SequenceMatcher
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DIACR = re.compile(r'[\u064B-\u0652\u0670\u0640\u200C\u200D]')
ALEF = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ؤ': 'و', 'ئ': 'ي',
                      'ة': 'ه', 'ى': 'ي'})
PUNCT = re.compile(r'[^\w\s\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')

def norm_words(text):
    text = DIACR.sub('', text).translate(ALEF)
    text = PUNCT.sub(' ', text)
    return [w for w in text.split() if w]

def load_pages(path):
    txt = Path(path).read_text(encoding='utf-8', errors='replace')
    parts = txt.split('\f')
    while parts and not parts[-1].strip():
        parts.pop()
    return parts

def matched(a, b):
    sm = SequenceMatcher(a=a, b=b, autojunk=False)
    return sum(m.size for m in sm.get_matching_blocks())

def main():
    wp = load_pages(BASE / 'word-layout.txt')
    cp = load_pages(BASE / 'wordcraft-layout.txt')
    wn = [norm_words(p) for p in wp]
    cn = [norm_words(p) for p in cp]
    # (wc_page_1based, word_page_before, word_page_after)
    disputed = [(2, 1, 2), (8, 6, 7), (15, 12, 13), (20, 17, 18), (24, 21, 22),
                (34, 30, 31), (43, 38, 39), (52, 46, 47), (62, 55, 56),
                (71, 63, 64), (78, 69, 70)]
    mapping = json.loads((BASE / 'alignment.json').read_text())['mapping']
    print(f"{'WC':>4} {'nwords':>6} | {'match WordA':>11} {'match WordB':>11} | bulk winner | DP block")
    for wc, wa, wb in disputed:
        cw = cn[wc - 1]
        ma, mb = matched(cw, wn[wa - 1]), matched(cw, wn[wb - 1])
        win = wa if ma >= mb else wb
        dp_block = [k for k, v in mapping.items() if wc in v]
        print(f"{wc:4d} {len(cw):6d} | Word {wa:3d}: {ma:4d}   Word {wb:3d}: {mb:4d} | "
              f"Word {win} | DP assigns to Word {dp_block}")

if __name__ == '__main__':
    main()
