#!/usr/bin/env python3
"""Round 19 — analyze the synthetic cap-factor probe PDF (Word 2013 or the
host wordcraft-cli render) against the probe spec.

Structure of the probe document (see build_word_probe.py): a sequence of
blocks; each block = a label paragraph ("C01", "L0001", "M0001") + one content
paragraph. Calibration blocks: a word repeated 12x, Right-aligned (natural
spacing) -> word_arg from adjacent bbox x0 differences. Main blocks
(with-trailing): exactly 2 lines; line 1 has N+2 boxes if W fits, N+1 if it
breaks; line 2 has 1 box (T alone) if W fits, 2 boxes (W+T) if it breaks.
No-trailing blocks: 1 line (fits) or 2 lines (breaks).

Usage: analyze_word_probe.py <bbox.html> <spec.json> [out-prefix]
Writes <out-prefix>-results.json and prints a summary table.
"""
import json, re, statistics, sys
from collections import defaultdict
from xml.etree import ElementTree as ET

NS = '{http://www.w3.org/1999/xhtml}'
ALEF = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ؤ': 'و', 'ئ': 'ي', 'ة': 'ه', 'ى': 'ي'})
DIACR = re.compile(r'[\u064B-\u0652\u0670\u0640\u200C\u200D]')

def norm(s):
    return DIACR.sub('', s).translate(ALEF)

def rev_word(w):
    return norm(w)[::-1]

def merge_fragments(boxes):
    """Merge adjacent boxes of one split word. Word's PDF sometimes writes a
    word as two glyph runs (e.g. «من» as «ن» + «م»); pdftotext then emits two
    <word> elements whose gap is ~0.1 pt, while real inter-word gaps are
    >= 3.8 pt (justified) or 5.08 pt (natural). Merge on gap < 1.0 pt so box
    counts are word counts. Input/output: list of (x0, x1, text) sorted by
    x0 ascending; merged text is in visual (left-to-right) order."""
    out = []
    for b in sorted(boxes):
        if out and b[0] - out[-1][1] < 1.0:
            px0, px1, ptxt = out[-1]
            out[-1] = (px0, b[1], ptxt + b[2])
        else:
            out.append(b)
    return out

def load_lines(bbox_path):
    """Return list of lines in document order: each is a dict(page, y0, words)
    where words = list of (x0, x1, text) sorted by x0 descending (RTL visual)."""
    t = ET.parse(bbox_path)
    lines = []
    for pi, page in enumerate(t.iter(NS + 'page')):
        by_y = defaultdict(list)
        for w in page.iter(NS + 'word'):
            by_y[round(float(w.get('yMin')), 1)].append(
                (float(w.get('xMin')), float(w.get('xMax')), w.text or ''))
        # cluster y values within 2 pt (same visual line)
        ys = sorted(by_y)
        clusters = []
        for y in ys:
            if clusters and y - clusters[-1][-1] <= 2.0:
                clusters[-1].append(y)
            else:
                clusters.append([y])
        for cl in clusters:
            ws = []
            for y in cl:
                ws.extend(by_y[y])
            ws = merge_fragments(ws)
            ws.sort(key=lambda b: -b[0])
            lines.append({'page': pi, 'y0': sum(cl) / len(cl), 'words': ws})
    return lines

def line_text(line):
    return ' '.join(w[2] for w in line['words'])

def main():
    bbox_path, spec_path = sys.argv[1], sys.argv[2]
    out_prefix = sys.argv[3] if len(sys.argv) > 3 else 'probe'
    latin = '--latin' in sys.argv[4:]
    spec = json.load(open(spec_path, encoding='utf-8'))
    lines = load_lines(bbox_path)
    results = {'blocks': [], 'calibration': {}, 'transitions': {}}
    # find label lines: a line whose text is exactly a label (Latin)
    labels = {}
    for i, ln in enumerate(lines):
        txt = line_text(ln).strip()
        if re.fullmatch(r'[CLM]\d+', txt):
            labels[txt] = i
    print(f"lines={len(lines)} labels_found={len(labels)} blocks={len(spec['blocks'])}")
    missing = [b['label'] for b in spec['blocks'] if b['label'] not in labels]
    if missing:
        print(f"WARNING missing labels: {missing[:10]} (n={len(missing)})")
    for b in spec['blocks']:
        li = labels.get(b['label'])
        if li is None:
            results['blocks'].append({**b, 'status': 'label-missing'})
            continue
        # content lines: from li+1 until the next label line
        j = li + 1
        content = []
        while j < len(lines):
            if re.fullmatch(r'[CLM]\d+', line_text(lines[j]).strip()):
                break
            content.append(lines[j])
            j += 1
        rec = {**b, 'n_lines': len(content),
               'line_counts': [len(c['words']) for c in content],
               'line_texts': [line_text(c) for c in content]}
        if b['kind'] == 'cal':
            # word_arg from adjacent x0 diffs on the first line with >=2 words
            diffs = []
            for c in content:
                xs = [w[0] for w in c['words']]
                diffs += [xs[k] - xs[k + 1] for k in range(len(xs) - 1)]
            rec['word_arg_measured'] = statistics.median(diffs) if diffs else None
            rec['n_diffs'] = len(diffs)
            if rec['word_arg_measured'] is not None:
                results['calibration'][b['word']] = rec['word_arg_measured']
        elif b['kind'] == 'main':
            d = b['design']
            n1 = d['n_words_line1']
            l1n = rec['line_counts'][0] if rec['line_counts'] else 0
            l2n = rec['line_counts'][1] if len(rec['line_counts']) > 1 else 0
            # primary signal: line 2 box count (1 -> fits, 2 -> breaks)
            # cross-check: line 1 box count (n1 -> fits, n1-1 -> breaks)
            # text signal: W (reversed) present on line 2 -> breaks
            # text signal: search for the word's stem (leading definite article
            # stripped — the lam-alef ligature extracts in the opposite order,
            # so the full reversed word never matches for «ال»-initial words).
            stem = b['word'][2:] if b['word'].startswith('ال') else b['word']
            l2txt = rec['line_texts'][1] if len(rec['line_texts']) > 1 else ''
            trail = 'nn' if latin else 'من'
            if b['word'] == d['filler'] or b['word'] == trail:
                # text signal is meaningless when the test word is also the
                # filler or the trailing word (it is on line 2 either way).
                sig_tx = 'unclear'
            elif latin:
                # Latin: the word appears as-is (no reversal, no ligature).
                sig_tx = 'breaks' if stem in l2txt else 'fits'
            elif len(stem) >= 3:
                # fold the lam-alef ligature: in the extracted (visual) text a
                # logical «ال» appears as «لا», so strip both forms on both sides
                # before the substring search.
                fold = lambda t: t.replace('لا', '').replace('ال', '')
                sig_tx = 'breaks' if fold(rev_word(stem)) in fold(norm(l2txt)) else 'fits'
            else:
                sig_tx = 'unclear'
            sig_l2 = 'fits' if l2n == 1 else ('breaks' if l2n == 2 else 'unclear')
            sig_l1 = 'fits' if l1n == n1 else ('breaks' if l1n == n1 - 1 else 'unclear')
            votes = [s for s in (sig_l2, sig_l1, sig_tx) if s != 'unclear']
            verdict = max(set(votes), key=votes.count) if votes else 'unclear'
            agree = len(set(votes)) <= 1
            rec.update({'verdict': verdict, 'agree': agree,
                        'sig': {'line2': sig_l2, 'line1': sig_l1, 'text': sig_tx}})
        elif b['kind'] == 'notrail':
            d = b['design']
            n1 = d['n_words_line1']
            l1n = rec['line_counts'][0] if rec['line_counts'] else 0
            sig_l1 = 'fits' if (len(content) == 1 and l1n == n1) else (
                'breaks' if (len(content) == 2 and l1n == n1 - 1) else 'unclear')
            rec.update({'verdict': sig_l1, 'agree': sig_l1 != 'unclear'})
        results['blocks'].append(rec)
    # transitions per test word (main blocks)
    for word in sorted({b['word'] for b in spec['blocks'] if b['kind'] == 'main'}):
        rows = [(b['overrun'], b['verdict']) for b in results['blocks']
                if b.get('kind') == 'main' and b['word'] == word and b.get('verdict') in ('fits', 'breaks')]
        fits = sorted(o for o, v in rows if v == 'fits')
        brks = sorted(o for o, v in rows if v == 'breaks')
        if fits and brks:
            lo, hi = max(fits), min(brks)
            cap = (lo + hi) / 2
            warg = results['calibration'].get(word)
            results['transitions'][word] = {
                'max_fit_overrun': lo, 'min_break_overrun': hi, 'cap': cap,
                'gap': hi - lo, 'n_fit': len(fits), 'n_break': len(brks),
                'word_arg_word': warg, 'f': (cap / warg) if warg else None,
                'clean': lo < hi and all(o < hi for o in fits) and all(o > lo for o in brks)}
    with open(f'{out_prefix}-results.json', 'w', encoding='utf-8') as fh:
        json.dump(results, fh, ensure_ascii=False, indent=1)
    print("\n== calibration (Word-side word_arg vs host) ==")
    for w, v in results['calibration'].items():
        host = next((b['word_arg_host'] for b in spec['blocks'] if b['kind'] == 'cal' and b['word'] == w), None)
        print(f"  {w:>12} word={v:.3f} host={host} diff={v - host:+.3f}" if host else f"  {w} word={v}")
    print("\n== transitions (main) ==")
    for word, tr in results['transitions'].items():
        print(f"  {word:>12} cap={tr['cap']:.3f} (fit<={tr['max_fit_overrun']:.2f} break>={tr['min_break_overrun']:.2f} gap={tr['gap']:.2f}) "
              f"f={tr['f']:.4f}" if tr['f'] else f"  {word} cap={tr['cap']:.3f} f=?",
              f"clean={tr['clean']} n={tr['n_fit']}+{tr['n_break']}")
    n_flag = sum(1 for b in results['blocks'] if b.get('kind') in ('main', 'notrail') and not b.get('agree', True))
    print(f"\nflagged (signals disagree): {n_flag} blocks")
    for b in results['blocks']:
        if b.get('kind') in ('main', 'notrail') and not b.get('agree', True):
            print(f"  {b['label']} {b['kind']} {b['word']} overrun={b.get('overrun')} "
                  f"lines={b['line_counts']} sig={b.get('sig', b.get('verdict'))}")

if __name__ == '__main__':
    main()
