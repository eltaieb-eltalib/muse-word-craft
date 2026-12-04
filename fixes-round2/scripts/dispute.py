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
    # Automatic detection: for each WC page, bulk-match it against the nearby
    # Word pages (diagonal +-2); flag pages whose best bulk match is a
    # different Word page than the DP block assigns them to.
    mapping = json.loads((BASE / 'alignment.json').read_text())['mapping']
    dp_of_wc = {}
    for k, v in mapping.items():
        for wc in v:
            dp_of_wc[wc] = int(k)
    disputed = []
    for wc in range(1, len(cn) + 1):
        cw = cn[wc - 1]
        cands = range(max(1, dp_of_wc[wc] - 2), min(len(wn), dp_of_wc[wc] + 2) + 1)
        best_wa, best_ma = None, -1
        for wa in cands:
            ma = matched(cw, wn[wa - 1])
            if ma > best_ma:
                best_wa, best_ma = wa, ma
        if best_wa != dp_of_wc[wc]:
            disputed.append((wc, dp_of_wc[wc], best_wa))
    print(f"flagged {len(disputed)} WC pages whose best bulk match differs from the DP block")
    print(f"{'WC':>4} {'nwords':>6} | {'DP Word':>7} {'best Word':>9} | match DP | match best")
if __name__ == '__main__':
    main()
