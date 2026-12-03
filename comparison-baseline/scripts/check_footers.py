#!/usr/bin/env python3
"""Check DP mapping against printed footer numbers (last line of each page)."""
import json, re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

def load_pages(path):
    txt = Path(path).read_text(encoding='utf-8', errors='replace')
    parts = txt.split('\f')
    while parts and not parts[-1].strip():
        parts.pop()
    return parts

ROMAN = {'i','ii','iii','iv','v','vi','vii','viii','ix','x','xi'}
ARABIC_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')

def footer(page_text):
    lines = [ln.strip() for ln in page_text.splitlines() if ln.strip()]
    if not lines:
        return None
    last = lines[-1]
    # footer is a bare numeral token, possibly with bidi marks
    tok = re.sub(r'[^\w]', '', last.translate(ARABIC_DIGITS))
    tok = tok.strip('٠١٢٣٤٥٦٧٨٩')
    clean = last.replace('\u200e','').replace('\u200f','').strip()
    # take last token
    toks = clean.split()
    if not toks:
        return None
    t = toks[-1].translate(ARABIC_DIGITS)
    t = re.sub(r'[^0-9ivxIVX]', '', t)
    if t.lower() in ROMAN or t.isdigit():
        return t.lower()
    return None

def first_words(page_text, n=6):
    lines = [ln.strip() for ln in page_text.splitlines() if ln.strip()]
    words = ' '.join(lines).split()
    return ' '.join(words[:n])

wp = load_pages(BASE / 'word-layout.txt')
cp = load_pages(BASE / 'wordcraft-layout.txt')
mapping = json.loads((BASE / 'alignment.json').read_text())['mapping'] if (BASE / 'alignment.json').exists() else None

print(f"{'Word':>4} {'footer':>7} | {'WC block':>12} {'WC footers':>14} | WC first-words")
for i, p in enumerate(wp, 1):
    f = footer(p)
    if mapping:
        blk = mapping[str(i)]
        cfs = [footer(cp[j-1]) for j in blk]
        firsts = ' // '.join(first_words(cp[j-1], 4) for j in blk)
    else:
        blk, cfs, firsts = [], [], ''
    flag = ''
    if f and cfs and f not in cfs and not (f.isdigit() and any(c and c.isdigit() for c in cfs)):
        flag = '  <-- FOOTER MISMATCH'
    print(f"{i:4d} {str(f):>7} | {str(blk):>12} {str(cfs):>14} | {firsts[:90]}{flag}")
