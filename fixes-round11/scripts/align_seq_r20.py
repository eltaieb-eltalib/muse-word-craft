#!/usr/bin/env python3
"""Sequence-based content alignment (replaces the bag-of-words DP).

For each Word page i, candidate WordCraft pages j are near the diagonal
(j - i in 0..12, since WordCraft runs ahead by 0..9 pages). Score of a
candidate block = difflib SequenceMatcher ratio between the Word page's
normalised word sequence and the block's concatenated word sequence
(order-sensitive, so a spill page scores highest with the page whose
content fills most of it). A monotonic DP partitions the WordCraft
pages into 100 contiguous blocks (1-3 pages each), one per Word page,
maximising total ratio. Writes alignment.json (the mapping used by
compute_metrics.py). The WordCraft page count is read from the input,
not assumed: r7 had 101, r8 aims for 100."""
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

def main():
    wp = load_pages(BASE / 'word-layout.txt')
    cp = load_pages(BASE / 'wordcraft-r20-layout.txt')
    wn = [norm_words(p) for p in wp]
    cn = [norm_words(p) for p in cp]
    n, m = len(wn), len(cn)
    assert n == 100 and m >= 100, (n, m)

    # block score cache: (i, j0, j1) -> ratio
    cache = {}
    def block_ratio(i, j0, j1):
        key = (i, j0, j1)
        if key not in cache:
            merged = []
            for j in range(j0, j1):
                merged += cn[j]
            cache[key] = SequenceMatcher(a=wn[i], b=merged, autojunk=False).ratio()
        return cache[key]

    NEG = -1e18
    dp = [[NEG] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for i in range(1, n + 1):
        # WC page index j (1-based count) must satisfy drift bounds:
        # j-1 (0-based last index) in [i-1, i-1+12]
        for j in range(1, m + 1):
            for k in range(1, 4):
                if j - k < 0 or dp[i - 1][j - k] == NEG:
                    continue
                # prune: block end j must be within drift window of i
                if not (i - 1 <= j - 1 <= i - 1 + 12):
                    continue
                s = dp[i - 1][j - k] + block_ratio(i - 1, j - k, j)
                if s > dp[i][j]:
                    dp[i][j] = s
                    back[i][j] = k
    assert dp[n][m] > NEG, 'DP failed'
    mapping = []
    i, j = n, m
    while i > 0:
        k = back[i][j]
        assert k
        mapping.append(list(range(j - k, j)))
        j -= k
        i -= 1
    mapping.reverse()
    print(f'mean block ratio: {dp[n][m]/n:.3f}')
    multi = [(i + 1, [b + 1 for b in blk]) for i, blk in enumerate(mapping) if len(blk) > 1]
    print('multi-page blocks:', multi)
    # single-page best-ratio for each Word page (diagnostic)
    print('per-page best single WC match (ratio):')
    for i in range(n):
        best = max(range(max(0, i - 1), min(m, i + 13)),
                   key=lambda jj: block_ratio(i, jj, jj + 1))
        print(f'  Word {i+1:3d} best WC {best+1:3d} ratio={block_ratio(i, best, best+1):.3f} '
              f'(mapped {[b+1 for b in mapping[i]]})')
    (BASE / 'alignment.json').write_text(
        json.dumps({'method': 'monotonic DP, SequenceMatcher ratio on normalised '
                              'word sequences, block size 1-3, drift window 0..12',
                    'mapping': {str(i + 1): [b + 1 for b in blk]
                                for i, blk in enumerate(mapping)},
                    'mean_block_ratio': round(dp[n][m] / n, 4)},
                   ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote alignment.json')

if __name__ == '__main__':
    main()
