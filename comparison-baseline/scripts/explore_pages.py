#!/usr/bin/env python3
"""Explore per-page text: first/last lines + word counts, to find section boundaries."""
import re, sys

def pages(path):
    txt = open(path, encoding='utf-8', errors='replace').read()
    parts = txt.split('\f')
    return [p for p in parts]

for path in sys.argv[1:]:
    print('=' * 80)
    print(path)
    for i, p in enumerate(pages(path), 1):
        lines = [ln.strip() for ln in p.splitlines() if ln.strip()]
        words = p.split()
        first = lines[0][:70] if lines else '(empty)'
        last = lines[-1][:70] if lines else ''
        print(f"{i:3d} | w={len(words):4d} | FIRST: {first} | LAST: {last}")
