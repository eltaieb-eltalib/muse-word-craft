#!/usr/bin/env python3
"""Extract real Word settings from the SM purchase thesis docx (Phase 5, diagnosis only).

Reads the docx from its fixed path, unzips into /tmp (never modifies the
original), and dumps settings/styles/sections/footnotes/tables/numbering as
JSON + a human-readable summary. Run: python3 tools/extract-thesis-settings.py
Output: /tmp/thesis-settings.json and stdout summary.
"""
import json, zipfile, sys
from pathlib import Path
from lxml import etree

DOCX = Path.home() / "workspace/sm-purchase-analysis/تأثير التسويق عبر وسائل التواصل الاجتماعي على قرارات الشراء لدى المستهلكين.docx"
OUT = Path("/tmp/thesis-settings.json")

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}

def q(tag): return "{%s}%s" % (W, tag)

def el_text(el):
    return etree.tostring(el, encoding="unicode") if el is not None else None

def rpr_dict(rpr):
    """Run properties -> dict of the values that matter."""
    if rpr is None: return {}
    d = {}
    rf = rpr.find(q("rFonts"))
    if rf is not None:
        d["rFonts"] = {k: rf.get("{%s}%s" % (W, k)) for k in
                       ("ascii", "hAnsi", "eastAsia", "cs") if rf.get("{%s}%s" % (W, k))}
    for tag, key in (("sz", "sz"), ("szCs", "szCs"), ("kern", "kern"),
                     ("spacing", "spacing"), ("position", "position"),
                     ("color", "color"), ("lang", "lang")):
        e = rpr.find(q(tag))
        if e is not None:
            d[key] = dict(e.attrib)
    for tag in ("b", "bCs", "i", "iCs", "caps", "smallCaps", "strike",
                "u", "rtl", "cs", "vanish", "specVanish"):
        e = rpr.find(q(tag))
        if e is not None:
            d[tag] = e.get("{%s}val" % W, "true")
    return d

def ppr_dict(ppr):
    if ppr is None: return {}
    d = {}
    for tag in ("jc", "bidi", "widowControl", "keepNext", "keepLines",
                "pageBreakBefore", "suppressLineNumbers", "contextualSpacing"):
        e = ppr.find(q(tag))
        if e is not None:
            d[tag] = e.get("{%s}val" % W, "true")
    sp = ppr.find(q("spacing"))
    if sp is not None:
        d["spacing"] = {k.split("}")[-1]: v for k, v in sp.attrib.items()}
    ind = ppr.find(q("ind"))
    if ind is not None:
        d["ind"] = {k.split("}")[-1]: v for k, v in ind.attrib.items()}
    tabs = ppr.find(q("tabs"))
    if tabs is not None:
        d["tabs"] = [{k.split("}")[-1]: v for k, v in t.attrib.items()}
                     for t in tabs.findall(q("tab"))]
    num = ppr.find(q("numPr"))
    if num is not None:
        d["numPr"] = {c.tag.split("}")[-1]: c.get("{%s}val" % W)
                      for c in num.iterchildren()}
    pstyle = ppr.find(q("pStyle"))
    if pstyle is not None:
        d["pStyle"] = pstyle.get("{%s}val" % W)
    return d

def sect_dict(sect):
    d = {}
    pg = sect.find(q("pgSz"))
    if pg is not None:
        d["pgSz"] = {k.split("}")[-1]: v for k, v in pg.attrib.items()}
    mar = sect.find(q("pgMar"))
    if mar is not None:
        d["pgMar"] = {k.split("}")[-1]: v for k, v in mar.attrib.items()}
    for tag in ("cols", "docGrid", "titlePg", "rtlGutter", "mirrorMargins"):
        e = sect.find(q(tag))
        if e is not None:
            d[tag] = {k.split("}")[-1]: v for k, v in e.attrib.items()} or True
    pnt = sect.find(q("pgNumType"))
    if pnt is not None:
        d["pgNumType"] = {k.split("}")[-1]: v for k, v in pnt.attrib.items()}
    t = sect.find(q("type"))
    if t is not None:
        d["type"] = t.get("{%s}val" % W)
    for tag in ("headerReference", "footerReference"):
        for e in sect.findall(q(tag)):
            d.setdefault(tag, []).append(
                {k.split("}")[-1]: v for k, v in e.attrib.items()})
    for tag in ("footnotePr", "endnotePr"):
        e = sect.find(q(tag))
        if e is not None:
            d[tag] = {}
            for c in e.iterchildren():
                d[tag][c.tag.split("}")[-1]] = (
                    {k.split("}")[-1]: v for k, v in c.attrib.items()} or True)
    ln = sect.find(q("lnNumType"))
    if ln is not None:
        d["lnNumType"] = {k.split("}")[-1]: v for k, v in ln.attrib.items()}
    return d

def main():
    z = zipfile.ZipFile(DOCX)
    names = z.namelist()
    result = {"parts": names, "docx_bytes": DOCX.stat().st_size}

    def parse(part):
        return etree.fromstring(z.read(part)) if part in names else None

    # ---- settings.xml ----
    st = parse("word/settings.xml")
    s = {}
    if st is not None:
        for tag in ("zoom", "defaultTabStop", "characterSpacingControl",
                    "doNotExpandShiftReturn", "compat", "rsid", "themeFontLang",
                    "bidi", "rtlGutter", "mirrorMargins", "footnotePr",
                    "endnotePr", "proofState", "updateFields", "clrSchemeMapping",
                    "shapeDefaults", "displayBackgroundShape", "evenAndOddHeaders",
                    "autoHyphenation", "hyphenationZone", "consecutiveHyphenLimit",
                    "doNotHyphenateCaps", "docVars", "w:compatSetting"):
            els = st.findall(q(tag))
            if els:
                s[tag] = [{k.split("}")[-1]: v for k, v in e.attrib.items()}
                          or True for e in els]
        compat = st.find(q("compat"))
        if compat is not None:
            s["compatSettings"] = [{c.tag.split("}")[-1]:
                {k.split("}")[-1]: v for k, v in c.attrib.items()}
                for c in compat.iterchildren()}]
    result["settings"] = s

    # ---- fontTable.xml ----
    ft = parse("word/fontTable.xml")
    fonts = {}
    if ft is not None:
        for f in ft.findall(q("font")):
            name = f.get("{%s}name" % W)
            d = {}
            for c in f.iterchildren():
                d[c.tag.split("}")[-1]] = (c.get("{%s}val" % W) or
                                           (c.text or "").strip() or True)
            fonts[name] = d
    result["fontTable"] = fonts

    # ---- styles.xml ----
    sty = parse("word/styles.xml")
    styles = {"docDefaults": {}, "styles": {}}
    if sty is not None:
        dd = sty.find(q("docDefaults"))
        if dd is not None:
            for part in ("rPrDefault", "pPrDefault"):
                e = dd.find(q(part))
                if e is not None:
                    rp = e.find(q("rPr")); pp = e.find(q("pPr"))
                    styles["docDefaults"][part] = {}
                    if rp is not None: styles["docDefaults"][part]["rPr"] = rpr_dict(rp)
                    if pp is not None: styles["docDefaults"][part]["pPr"] = ppr_dict(pp)
        for stl in sty.findall(q("style")):
            sid = stl.get("{%s}styleId" % W)
            d = {"type": stl.get("{%s}type" % W),
                 "default": stl.get("{%s}default" % W),
                 "customStyle": stl.get("{%s}customStyle" % W)}
            name = stl.find(q("name"))
            if name is not None: d["name"] = name.get("{%s}val" % W)
            based = stl.find(q("basedOn"))
            if based is not None: d["basedOn"] = based.get("{%s}val" % W)
            link = stl.find(q("link"))
            if link is not None: d["link"] = link.get("{%s}val" % W)
            rp = stl.find(q("rPr"))
            if rp is not None: d["rPr"] = rpr_dict(rp)
            pp = stl.find(q("pPr"))
            if pp is not None: d["pPr"] = ppr_dict(pp)
            tbl = stl.find(q("tblPr"))
            if tbl is not None:
                d["tblPr"] = {}
                for c in tbl.iterchildren():
                    d["tblPr"][c.tag.split("}")[-1]] = (
                        {k.split("}")[-1]: v for k, v in c.attrib.items()} or True)
            tc = stl.find(q("tcPr"))
            if tc is not None:
                d["tcPr"] = {}
                for c in tc.iterchildren():
                    d["tcPr"][c.tag.split("}")[-1]] = (
                        {k.split("}")[-1]: v for k, v in c.attrib.items()} or True)
            styles["styles"][sid] = d
    result["styles"] = styles

    # ---- document.xml: sections, paragraph style usage, tables ----
    doc = parse("word/document.xml")
    body = doc.find(q("body"))
    sections = []
    paras = 0
    tbls = []
    pstyle_counts = {}
    direct_ppr_samples = []
    if body is not None:
        for child in body.iterchildren():
            tag = child.tag.split("}")[-1]
            if tag == "p":
                paras += 1
                pp = child.find(q("pPr"))
                if pp is not None:
                    ps = pp.find(q("pStyle"))
                    if ps is not None:
                        v = ps.get("{%s}val" % W)
                        pstyle_counts[v] = pstyle_counts.get(v, 0) + 1
                    sect = pp.find(q("sectPr"))
                    if sect is not None:
                        sections.append(sect_dict(sect))
            elif tag == "tbl":
                tbls.append(child)
    # final section (body-level sectPr)
    final_sect = body.find(q("sectPr")) if body is not None else None
    if final_sect is not None:
        sections.append(sect_dict(final_sect))
    result["document"] = {
        "paragraphs": paras,
        "tables": len(tbls),
        "pStyleCounts": pstyle_counts,
        "sections": sections,
    }
    # table details: first table of each distinct grid + index tables
    def tbl_info(t):
        d = {}
        tp = t.find(q("tblPr"))
        if tp is not None:
            for c in tp.iterchildren():
                d[c.tag.split("}")[-1]] = (
                    {k.split("}")[-1]: v for k, v in c.attrib.items()} or True)
        grid = t.find(q("tblGrid"))
        if grid is not None:
            d["grid"] = [gc.get("{%s}w" % W) for gc in grid.findall(q("gridCol"))]
        rows = t.findall(q("tr"))
        d["rows"] = len(rows)
        if rows:
            first = rows[0]
            d["firstRowCells"] = []
            for tc in first.findall(q("tc")):
                tcp = tc.find(q("tcPr"))
                cell = {}
                if tcp is not None:
                    for c in tcp.iterchildren():
                        cell[c.tag.split("}")[-1]] = (
                            {k.split("}")[-1]: v for k, v in c.attrib.items()} or True)
                d["firstRowCells"].append(cell)
            # header row?
            trp = first.find(q("trPr"))
            if trp is not None:
                d["firstRowTrPr"] = {c.tag.split("}")[-1]:
                    {k.split("}")[-1]: v for k, v in c.attrib.items()} or True
                    for c in trp.iterchildren()}
        return d
    result["tablesDetail"] = [tbl_info(t) for t in tbls]

    # ---- numbering.xml ----
    num = parse("word/numbering.xml")
    numbering = {"abstractNum": {}, "num": {}}
    if num is not None:
        for an in num.findall(q("abstractNum")):
            aid = an.get("{%s}abstractNumId" % W)
            lvls = {}
            for lvl in an.findall(q("lvl")):
                il = lvl.get("{%s}ilvl" % W)
                d = {}
                for c in lvl.iterchildren():
                    d[c.tag.split("}")[-1]] = (
                        {k.split("}")[-1]: v for k, v in c.attrib.items()} or
                        (c.text or "").strip() or True)
                lvls[il] = d
            numbering["abstractNum"][aid] = lvls
        for n in num.findall(q("num")):
            nid = n.get("{%s}numId" % W)
            numbering["num"][nid] = {
                c.tag.split("}")[-1]:
                {k.split("}")[-1]: v for k, v in c.attrib.items()} or True
                for c in n.iterchildren()}
    result["numbering"] = numbering

    # ---- footnotes.xml / endnotes.xml ----
    for part, key in (("word/footnotes.xml", "footnotes"),
                      ("word/endnotes.xml", "endnotes")):
        fn = parse(part)
        if fn is None:
            result[key] = None; continue
        notes = {}
        for f in fn.findall(q("footnote")) + fn.findall(q("endnote")):
            nid = f.get("{%s}id" % W)
            typ = f.get("{%s}type" % W, "normal")
            paras_n = []
            for p in f.findall(q("p")):
                pp = p.find(q("pPr"))
                text = "".join(t.text or "" for t in p.iter(q("{%s}t" % W)))
                paras_n.append({"pPr": ppr_dict(pp) if pp is not None else {},
                                "text": text[:80]})
            notes[nid] = {"type": typ, "paras": paras_n}
        result[key] = notes

    # ---- headers / footers: text + per-para pPr of first para ----
    hf = {}
    for rel in z.namelist():
        if rel.startswith("word/header") or rel.startswith("word/footer"):
            root = etree.fromstring(z.read(rel))
            paras_h = []
            for p in root.findall(q("p")):
                pp = p.find(q("pPr"))
                text = "".join(t.text or "" for t in p.iter(q("{%s}t" % W)))
                rpr = None
                r = p.find(q("r"))
                if r is not None:
                    rpr = rpr_dict(r.find(q("rPr")))
                paras_h.append({"pPr": ppr_dict(pp) if pp is not None else {},
                                "runRPr": rpr, "text": text[:120]})
            # tables in header/footer?
            tbl_count = len(root.findall(q("tbl")))
            hf[rel] = {"paras": paras_h, "tables": tbl_count}
    result["headersFooters"] = hf

    # ---- theme1.xml: major/minor fonts ----
    th = parse("word/theme/theme1.xml")
    if th is not None:
        theme = {}
        for tag in ("majorFont", "minorFont"):
            e = th.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}%s" % tag)
            if e is not None:
                theme[tag] = {}
                for child in e.iter():
                    if child.tag.endswith("}latin") or child.tag.endswith("}cs") or child.tag.endswith("}ea"):
                        theme[tag][child.tag.split("}")[-1]] = child.get("typeface")
        result["theme"] = theme
    else:
        result["theme"] = None

    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size, "bytes")

    # ---- human summary ----
    print("\n== SETTINGS ==")
    print(json.dumps(result["settings"], ensure_ascii=False, indent=1))
    print("\n== FONTTABLE ==")
    print(json.dumps(result["fontTable"], ensure_ascii=False, indent=1))
    print("\n== DOCDEFAULTS ==")
    print(json.dumps(result["styles"]["docDefaults"], ensure_ascii=False, indent=1))
    print("\n== KEY STYLES ==")
    for sid in ("Normal", "Title", "Heading1", "Heading2", "Heading3",
                "FootnoteText", "FootnoteReference", "Header", "Footer",
                "TableGrid", "TableNormal", "TOC1", "TOC2", "TOC3",
                "Caption", "Quote", "IntenseQuote", "ListParagraph"):
        if sid in result["styles"]["styles"]:
            print(sid, json.dumps(result["styles"]["styles"][sid], ensure_ascii=False))
    print("\n== ALL STYLE IDS ==", sorted(result["styles"]["styles"].keys()))
    print("\n== SECTIONS (%d) ==" % len(result["document"]["sections"]))
    for i, s in enumerate(result["document"]["sections"]):
        print(i, json.dumps(s, ensure_ascii=False))
    print("\n== PSTYLE COUNTS ==", result["document"]["pStyleCounts"])
    print("\n== NUMBERING ==")
    print(json.dumps(result["numbering"], ensure_ascii=False, indent=1)[:4000])
    print("\n== FOOTNOTES ==")
    print(json.dumps(result["footnotes"], ensure_ascii=False, indent=1)[:3000])
    print("\n== TABLES (first 3 + distinct grids) ==")
    seen = set()
    for i, t in enumerate(result["tablesDetail"]):
        key = tuple(t.get("grid", []))
        if key not in seen or i < 3:
            seen.add(key)
            print(i, json.dumps(t, ensure_ascii=False)[:1200])
    print("\n== HEADERS/FOOTERS ==")
    for k, v in result["headersFooters"].items():
        print(k, json.dumps(v, ensure_ascii=False)[:600])
    print("\n== THEME ==", json.dumps(result["theme"], ensure_ascii=False))

if __name__ == "__main__":
    main()
