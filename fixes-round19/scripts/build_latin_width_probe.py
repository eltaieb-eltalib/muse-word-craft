#!/usr/bin/env python3
"""Round 19 — host width probe: word_arg for candidate Latin words at 12 pt
Calibri (Carlito on the host), via wordcraft-cli render + bbox."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from probe_docx import new_doc_latin, add_latin_para
from docx.enum.text import WD_ALIGN_PARAGRAPH

WORDS = ["a", "nn", "nnnn", "nnnnnnnn", "nnnnnnnnnnnn", "nnnnnnnnnnnnnnnn",
         "the", "and", "with", "word", "text", "line", "spaces", "shrink",
         "justified", "paragraph", "measurement", "different", "between"]
doc = new_doc_latin(12)
for w in WORDS:
    add_latin_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.LEFT, 12)
out = sys.argv[1] if len(sys.argv) > 1 else 'latin-width-probe.docx'
doc.save(out)
print('saved', out)
