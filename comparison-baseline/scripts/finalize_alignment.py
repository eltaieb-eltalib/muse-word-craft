#!/usr/bin/env python3
"""Apply the two evidence-based overrides to the sequence-DP mapping
(see scripts/dispute.py output) and write the final alignment.json.

Override 1: WC p2 ("م2026", the cover year line; Word p1 ends with the same
year, extracted as "0202م") moves from Word 2's block to Word 1's block.
  Word 1 -> [1, 2], Word 2 -> [3]
Override 2: WC p78 bulk-matches Word 70 (87 words) over Word 69 (67 words);
  moves from Word 69's block to Word 70's block.
  Word 69 -> [77], Word 70 -> [78, 79]
All other DP blocks stand (bulk test agreed with the DP on the other 9
disputed pages). Contiguity is re-checked after applying the overrides.
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

def main():
    data = json.loads((BASE / 'alignment.json').read_text())
    mapping = {int(k): v for k, v in data['mapping'].items()}
    assert mapping[1] == [1] and mapping[2] == [2, 3], mapping[1:3]
    assert mapping[69] == [77, 78] and mapping[70] == [79], (mapping[69], mapping[70])
    mapping[1] = [1, 2]
    mapping[2] = [3]
    mapping[69] = [77]
    mapping[70] = [78, 79]
    # contiguity + coverage check
    flat = [p for i in sorted(mapping) for p in mapping[i]]
    assert flat == list(range(1, 110)), 'mapping is not a contiguous partition of 1..109'
    assert len(mapping) == 100
    data['mapping'] = {str(k): v for k, v in mapping.items()}
    data['overrides'] = [
        {'wc_page': 2, 'from_word_page': 2, 'to_word_page': 1,
         'reason': 'WC p2 is only the cover year line "م2026"; Word p1 ends with the same year'},
        {'wc_page': 78, 'from_word_page': 69, 'to_word_page': 70,
         'reason': 'bulk word match: 87 words match Word 70 vs 67 match Word 69 (dispute.py)'},
    ]
    data['method'] += ('; two overrides applied (see overrides), adjudicated by '
                       'bulk contiguous-word match / content identity in dispute.py')
    (BASE / 'alignment.json').write_text(
        json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    print('final mapping written; multi-page blocks:',
          {k: v for k, v in mapping.items() if len(v) > 1})

if __name__ == '__main__':
    main()
