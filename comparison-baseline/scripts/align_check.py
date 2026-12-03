#!/usr/bin/env python3
"""Anchor-based alignment check: phrase search (first/last 12 words of each
Word page) against every WordCraft page, using difflib longest contiguous
match on normalised word sequences. Independent of the DP bag-of-words
alignment in compute_metrics.py — used to adjudicate disputed boundaries."""
import re, sys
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

def phrase_hit(phrase, page_words):
    """Longest contiguous match of phrase inside page_words, as fraction of phrase."""
    if not phrase or not page_words:
        return 0.0, 0
    sm = SequenceMatcher(a=phrase, b=page_words, autojunk=False)
    m = sm.find_longest_match(0, len(phrase), 0, len(page_words))
    return m.size / len(phrase), m.size

def main():
    wp = load_pages(BASE / 'word-layout.txt')
    cp = load_pages(BASE / 'wordcraft-layout.txt')
    wn = [norm_words(p) for p in wp]
    cn = [norm_words(p) for p in cp]
    # strip trailing footer token (bare numeral/roman) from Word pages for last-phrase
    def body_words(words):
        w = list(words)
        if w and re.fullmatch(r'(i|ii|iii|iv|v|vi|vii|viii|ix|x|\d+)', w[-1]):
            w = w[:-1]
        return w
    wn_body = [body_words(w) for w in wn]
    cn_body = [body_words(w) for w in cn]

    print(f"{'Word':>4} | {'first-phrase best WC':>22} | {'last-phrase best WC':>21}")
    starts, ends = {}, {}
    for i, w in enumerate(wn_body, 1):
        first = w[:12]
        last = w[-12:]
        fb = max(range(len(cn_body)), key=lambda j: phrase_hit(first, cn_body[j])[0])
        lb = max(range(len(cn_body)), key=lambda j: phrase_hit(last, cn_body[j])[0])
        fs, fsz = phrase_hit(first, cn_body[fb])
        ls, lsz = phrase_hit(last, cn_body[lb])
        starts[i] = (fb + 1, fs)
        ends[i] = (lb + 1, ls)
        print(f"{i:4d} | WC {fb+1:3d} ({fs:.2f}, {fsz:2d}/12)      | WC {lb+1:3d} ({ls:.2f}, {lsz:2d}/12)")

    # implied blocks: start = first-phrase page, end = last-phrase page
    print('\nImplied blocks (first-phrase page .. last-phrase page):')
    for i in range(1, len(wn) + 1):
        print(f"Word {i:3d} -> WC {starts[i][0]}..{ends[i][0]}")

    # where is the Indonesian study?
    for label, pages in [('WORD', wn), ('WC', cn)]:
        for i, w in enumerate(pages, 1):
            if 'Setiawan' in ' '.join(w) or 'اندونيسيه' in w:
                print(f'{label} p{i}: Indonesian study present')

if __name__ == '__main__':
    main()
