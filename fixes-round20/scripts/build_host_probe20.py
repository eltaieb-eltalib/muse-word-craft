#!/usr/bin/env python3
"""Round 20 — host width probe: word_arg for candidate tuning words at 16 pt
Simplified Arabic, via wordcraft-cli render + bbox. Fills the tuning-word
gaps in the round-19 WA table (28-31, 36-43, 50-54 pt) that block the
round-20 probe designs."""
import json, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from probe_docx import new_doc, add_para
from docx.enum.text import WD_ALIGN_PARAGRAPH

WORDS = ["المنتج", "المدرسة", "الجامعة", "الكتاب", "البيت", "المدينة",
         "الدولة", "الشركة", "السوق", "المتجر", "الفندق", "المطعم",
         "النهر", "البحر", "الجبل", "الشمس", "القمر", "الليل",
         "النهار", "الصباح", "المساء", "اليوم", "الشهر", "السنة",
         "الزمن", "اللغة", "الأدب", "الشعر", "القصة", "الهاتف",
         "السيارة", "القطار", "المنتجات", "الإنتاج", "التطوير",
         "التعليم", "الخدمات", "الإدارة", "المبيعات", "العملاء"]
doc = new_doc()
spec = {"space": 5.078125, "column": 468.0, "step_pt": 0.05, "nsteps": 64,
        "blocks": []}
for i, w in enumerate(WORDS):
    lab = f"C{i+1:02d}"
    add_para(doc, lab, WD_ALIGN_PARAGRAPH.LEFT, latin=True)
    add_para(doc, ' '.join([w] * 12), WD_ALIGN_PARAGRAPH.RIGHT)
    spec["blocks"].append({"kind": "cal", "label": lab, "word": w,
                           "word_arg_host": None, "reps": 12})
out = sys.argv[1] if len(sys.argv) > 1 else 'host-probe20.docx'
doc.save(out)
with open(out.replace('.docx', '-spec.json'), 'w', encoding='utf-8') as fh:
    json.dump(spec, fh, ensure_ascii=False, indent=1)
print('saved', out, 'words=', len(WORDS))
