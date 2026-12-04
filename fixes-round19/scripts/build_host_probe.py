#!/usr/bin/env python3
"""Round 19 — host width probe: word_arg for candidate Arabic words at 16 pt
Simplified Arabic, via wordcraft-cli render + bbox."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from probe_docx import new_doc, add_para
from docx.enum.text import WD_ALIGN_PARAGRAPH

WORDS = ["من", "في", "ما", "لا", "إن", "أن", "هذا", "التي", "الذي", "العمل",
         "البحث", "الناس", "الوقت", "وتأتي", "معها،", "المستقبل", "التسويق",
         "التواصل", "القرار", "كرؤية", "لمنتج", "الاجتماعية", "المستهلكين",
         "والإعلانات", "الإعلانات", "والمنتجات", "المستهلك", "للمنتج"]
doc = new_doc()
for w in WORDS:
    add_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.RIGHT)
out = sys.argv[1] if len(sys.argv) > 1 else 'host-width-probe.docx'
doc.save(out)
print('saved', out)
