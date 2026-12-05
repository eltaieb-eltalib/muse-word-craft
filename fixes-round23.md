# Round 23 — Basmala ligature + p6 "Abstract" face (r38)

## Status
- **DONE (r38).** Two engine fixes implemented, tested, built, rendered, measured,
  and committed locally. Page count 100 pp, **0 pages regressed >0.002**.
- p91 and the vertical drift are root-caused as far as measurement allows but have
  NO engine fix in this round (see below).

## Fix 1 — Basmala: the Allah ligature (p1) — ROOT CAUSE FOUND AND FIXED

### The contradiction that pointed at it
Body words containing the same reh+hah pair match Word within ±0.1 pt
(«مرحلة» 28.85 vs 28.79, «المرحلة» 35.32 vs 35.41, «التواصل» 27.62 vs 27.54),
so the Basmala difference was NOT a global kern error. The Basmala run is the
only one on p1 whose shaping differs from Word's.

### What Word does (ground truth, from its PDF content stream)
Word draws the Basmala in **Times New Roman 24 pt** (font F3, CIDFont obj 12,
FontFile2 obj 2449), NOT Simplified Arabic. Its TJ for «الله» is a single code
0BCC → U+0627 U+0644 U+0644 U+0647, i.e. the **Allah ligature U+FDF2** as ONE
glyph, advance 19.03 pt. «الرحيم» 48.41 pt, «الرحمن» 56.47 pt, «الله» 19.03 pt,
«بسم» 26.78 pt (pdftotext -bbox, p1).

### What WordCraft did (r37)
WordCraft drew the Basmala in Simplified Arabic 24 pt with «الله» as FOUR
separate glyphs [hehfinal, lammedial, lamisolated, arabicalef] + space = 23.91 pt
(+4.88 vs Word), and «الرحيم»/«الرحمن» 4.7 pt NARROW (43.66/51.77 vs 48.41/56.47)
because harfrust applied the reh+hah GPOS kern (−400 units = −4.69 pt) that
Word's TNR shaping does not apply.

### Root cause (measured, not hypothesised)
A temporary `[R23]` eprintln probe in `builder.rs` (added for this round, removed
before commit) showed the real shaping call for the Basmala's «الله» segment:

```
shape_text="الله" face=Simplified Arabic size=24 complex=true rtl=true
features=[liga=0, clig=0, hlig=0, dlig=0]
shaped=[(167, 0, 424, 0), (389, 2, 424, 0), (390, 4, 424, 0), (396, 6, 768, 0)]
```

The features are `[liga=0, clig=0, hlig=0, dlig=0]` — the ligature features are
explicitly OFF. They come from the thesis's **Normal style, which sets
`w14:ligatures="none"`** (verified in `word/styles.xml`: Normal = "none",
headings/Title = "standardContextual", docDefaults = "standardContextual").
The Basmala run (paragraph p0, Normal style) inherits "none", so
`ligature_features("none")` returns all four features OFF, and harfrust does not
apply the `liga` lookup — which is where Simplified Arabic stores the Allah
ligature (`lamisolated + lammedial + hehfinal → allahisolated`, GSUB lookup 8)
and the rayaleflam ligature.

A shaper-level probe (`crates/fonts/tests/tmp_allah_probe.rs`, temporary, deleted)
proved harfrust DOES form the ligature when `liga` is on: «الله» → 2 glyphs
[gid 167 (alef), gid 314 (`allahisolated`)] in every tested context (alone, with
context, full Basmala, with explicit `liga=1`, with empty features). So the
ligature was lost **upstream of the shaper — in the feature slice the builder
passes** — not in harfrust, the layout builder's cluster handling, the PDF
writer, or krilla subsetting.

### Why Word forms it anyway
Word's Arabic shaper treats the Allah ligature as **required Arabic shaping**,
not as the optional standard ligature: `w14:ligatures="none"` does not turn it
off (the lam-alef ligature is already treated the same way — `rlig` is never
turned off, see the comment on `ligature_features`). The `liga` lookup in
Simplified Arabic holds only the Allah and rayaleflam ligatures, so keeping
`liga` on for Arabic text matches Word for every ligature this font has.

### The fix (`crates/layout/src/para/builder.rs`)
`shaping_features()` (extracted from the inline feature computation in
`shape_around`, so it is unit-testable): for a complex-script segment, `liga`
is forced ON even when the run's `w14:ligatures` turns it off. `clig`/`hlig`/
`dlig` still follow the setting, and Latin runs are untouched (a Latin run with
ligatures="none" still gets `liga=0`, so Latin fi/ffi ligatures stay disabled
where the document asks for it).

### Test (§29)
New test `arabic_segment_keeps_liga_on_when_ligatures_are_none` in
`crates/layout/src/para/builder.rs` (mod tests): asserts `liga=1` for a complex
segment with ligatures="none" (and `clig`/`hlig`/`dlig` still 0), `liga=0` for a
Latin segment with "none", `liga=1` for "standardContextual" in both scripts,
and all-`kern_off` when no ligature setting is present. It fails without the
fix by construction (`ligature_features("none")` returns all four features OFF).
Verified passing: `cargo test -p wordcraft-layout --lib
para::builder::tests::arabic_segment_keeps_liga_on_when_ligatures_are_none` → ok.

### Measured effect (r38)
The Basmala's «الله» now draws as the single U+FDF2 ligature: 19.76 pt (was
23.91, Word 19.03) — confirmed by pdftotext -bbox. «الرحيم»/«الرحمن» are
unchanged (43.66/51.77 vs Word 48.41/56.47, still −4.7 pt) because the kern
difference remains: WC applies the reh+hah GPOS kern (−4.69 pt) while Word
(shaping through TNR) does not. p1 SSIM moved only +0.0002 (0.9471 → 0.9473) —
the ligature correction is real but small against the remaining kern gap. p2
(the Ayah's «الله») improved +0.0044.

## Fix 2 — p6 "Abstract" heading face (p6) — ROOT CAUSE FOUND AND FIXED

### Measurement
Word p6 = the English Abstract (269 words both PDFs). Bbox pairing: median
|width diff| 0.04 pt, median dy 0.13 pt. The ONLY outlier is the heading word:
Word «Abstract» 36.34 pt vs WC 40.16 pt (+3.82, WC wider). All other words
≤0.37 pt. At 11 pt, Simplified Arabic Regular "Abstract" = 36.31 pt and Bold =
40.16 pt — so **Word draws the heading in Regular, WC drew it in Bold**.

### Docx source (para 22)
`<w:r><w:rPr><w:rFonts w:ascii="Simplified Arabic" w:hAnsi="Simplified Arabic"
w:cs="Simplified Arabic"/><w:b/><w:sz w:val="36"/><w:rtl/></w:rPr><w:t>Abstract
</w:t></w:r>` — `<w:b/>` with NO `<w:bCs/>`, sz 36 (18 pt), no szCs. WC drew it
in SimplifiedArabic-Bold at Tf 11.0.

### Root cause
Two rules collided. Round 22's `w:bCs` rule (`resolve.rs`) is correct for this
run: it is RTL with `<w:b/>` and no `<w:bCs/>`, so `bold_cs` = None and the cs
face is Simplified Arabic **Regular**. But `segment_keys` (`builder.rs`) then
moved the Latin characters to the run's Latin face because the face IDs differ
(Regular id ≠ Bold id): the old arm fired whenever `primary_cs.id() !=
latin.id()`. The Latin face is Simplified Arabic **Bold** (Latin `<w:b/>` is on),
so "Abstract" was drawn Bold — undoing the Round 22 rule for Latin text inside
an RTL run whose ascii and cs fonts are the same family.

### The fix (`crates/layout/src/para/builder.rs`, `segment_keys`)
The arm now fires only when the cs font's **family** differs from the Latin
font's family (`!f.family.eq_ignore_ascii_case(&latin.family)`), not when the
face IDs differ. A different weight of the same family is not a different face
for this purpose. The Round 14 case is unchanged: p91's digit runs have cs font
Arial vs Latin face Simplified Arabic (families differ), so they still move to
the Latin face.

### Measured effect (r38)
"Abstract" now draws in Simplified Arabic Regular: 36.31 pt (was 40.16, Word
36.34) — confirmed by pdftotext -bbox. p6 SSIM 0.9799 → 0.9804 (+0.0005). The
same face rule also improved p17 (+0.0139), p81 (+0.0123) and p91 (+0.0110) —
Latin/digit characters in RTL runs whose ascii and cs fonts share a family now
stay in the cs face instead of moving to a different-weight Latin face.

## p91 (0.9365, worst page) — NO FIX THIS ROUND

Refutations from earlier in this round still stand:
- **Stroke width REFUTED:** per-word ink fractions identical (Word 0.092 vs WC
  0.092); skeleton stroke widths 6.51 vs 6.49 px at 300 dpi over 227 matched
  words. The Round-22 lead ("Table 12 data band ink 9.7 vs Word 10.1") was not
  reproduced by per-word ink measurement.
- **Latin widths REFUTED:** "Pearson" 36.98 vs 40.38 was a pdftotext fragmentation
  artifact; paren-corrected widths match (Pearson 36.98 vs ~36.87, Correlation
  48.59 vs ~48.42, One-Sample 58.71 vs ~58.05, T-Test 30.60 vs ~31.09).
- **Baselines:** WC sits +0.1 to +0.3 pt BELOW Word's, nearly constant per block,
  NOT cumulative; line pitch matches (21.0 pt both). Body lines gain from a
  −0.24 pt upward shift, table lines want 0 shift. No single vertical shift
  fixes the page.
- The body text is 11 pt szCs (not 16 pt): docx body runs carry sz=32 but no
  szCs, so szCs inherits 11 pt from Normal.

The two fixes in this round do not target p91 (no "الله" on p91; the family fix
does not change p91's faces, since its Latin runs have a different cs family).
p91 remains the worst page; its root cause is still open. Next lead: the
+0.1–0.3 pt baseline offset on body lines vs 0 on table lines — a per-block
baseline/line-height rule, not a global shift.

## Vertical drift (p1, p24) — NO FIX THIS ROUND

Re-measured Tm baselines (ground truth): p1 WC is −0.8 to −1.0 pt ABOVE Word's
for the first ~10 lines, growing to −2.5 pt by the supervisor lines and −3.0 pt
by the year line; the drift accumulates in small steps at paragraph boundaries
(gap before «إعداد الطالبة» −0.8 pt, before «إشراف:» −0.7 pt), not one jump.
All cover paragraphs are single spacing (`w:line="240" w:lineRule="auto"`) with
NO space_before/after, so the drift is a line-height/baseline rule, not
paragraph spacing. p24 (divider): first line +0.6, then −1.2, −2.1, −2.3, −2.3,
−2.3. Only p1 and p24 exceed 0.3 median dy across all 100 pages (r37
metrics.json: mean dy 0.115, median 0.07).

The mechanism is not pinned to a single rule (the cover's line heights mix TNR
theme-face lines and Simplified Arabic lines, and the per-line gaps do not match
a single lineGap on/off choice), so no drift fix was attempted — a wrong global
change would regress the 100 pp pagination. This is the main remaining item
for Round 24.

## Build / render
- Fonts verified before render: Simplified Arabic Regular + Bold and Carlito
  (4 faces) present in `/usr/share/fonts`.
- Release build: `CARGO_NET_GIT_FETCH_WITH_CLI=true cargo build -p
  wordcraft-cli --release` — finished 16m 21s, binary 2026-12-05 02:35.
- Render: `wordcraft-cli convert thesis-final-v3.docx
  fixes-round23/sm-thesis-wordcraft-r38.pdf` — **100 pp**.
- Reference md5s verified unchanged after the render: docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
  `bc2d013b38c5b3504a7010d0cf948103`.
- Tests: layout suite 921 passed / 3 failed (the 3 pre-existing hyphenation
  failures, same as r37; +1 new test), doc suite 357 passed / 0 failed.
  `cargo fmt` clean; clippy shows only pre-existing workspace warnings.

## Results (r38 vs r37)

| Page | r37 SSIM | r38 SSIM | Δ |
|------|----------|----------|---|
| p1 (Basmala) | 0.9471 | 0.9473 | +0.0002 |
| p6 (Abstract) | 0.9799 | 0.9804 | +0.0005 |
| p91 (worst) | 0.9365 | 0.9475 | **+0.0110** |
| p17 | — | — | +0.0139 |
| p81 | — | — | +0.0123 |
| p2 (Ayah) | — | — | +0.0044 |
| p22 | 0.9562 | 0.9595 | +0.0033 |
| mean (100 pp) | 0.9741 | **0.9748** | +0.0007 |
| median | 0.9722 | 0.9722 | 0.0000 |
| min | 0.9365 | **0.9473** | +0.0108 |
| pages ≥0.90 | 100/100 | 100/100 | — |
| pages ≥0.95 | 98 | 98 | — |
| pages ≥0.97 | 67 | **69** | +2 |
| pixdiff mean | 1.991 | 1.943 | −0.048 |

- **Improved >0.002: 9 pages** [17 (+0.0139), 81 (+0.0123), 91 (+0.0110),
  20 (+0.0048), 2 (+0.0044), 85 (+0.0034), 22 (+0.0033), 82 (+0.0033),
  23 (+0.0027)]. **Regressed >0.002: 0 pages.**
- Worst 5 now: p1 (0.9473), p91 (0.9475), p19 (0.9540), p21 (0.9566),
  p24 (0.9578). p91 is no longer the worst page.
- **Basmala widths (r38, pdftotext -bbox p1):** «الله» 19.76 pt (r37 23.91,
  Word 19.03) — the ligature now forms (alef 4.97 + `allahisolated` 14.79 =
  19.76); «الرحمن» 51.77 (Word 56.47, still −4.70), «الرحيم» 43.66 (Word 48.41,
  still −4.75), «بسم» 26.71 (Word 26.78). The ligature fix is confirmed; the
  remaining −4.7 pt on «الرحمن»/«الرحيم» is the separate kern issue (Word shapes
  the cstheme run through TNR, which has no reh+hah GPOS kern).
- **"Abstract" (r38, pdftotext -bbox p6):** 36.31 pt (r37 40.16, Word 36.34) —
  now Regular, matching Word within 0.03 pt. The family fix is confirmed.
- **p91 improvement is NOT the Latin terms:** (Pearson 40.4, Correlation 51.9,
  One-Sample 61.6, T-Test 34.6) are identical in r37 and r38. The r37→r38 pixel
  diff on p91 concentrates in bands y 433–444 pt (mean|d| 20.70) and y 615–625 pt
  (18.69) — table/body lines where the family fix changed the drawing face.
  p2's +0.0044 is the Ayah's «الله» ligature (the other «الله» occurrence).

## Remaining
- **Basmala kern:** after the ligature fix, «الرحيم»/«الرحمن» are still expected
  ~4.7 pt narrow, because WC shapes the cstheme run with Simplified Arabic
  (applying its reh+hah GPOS kern) while Word shapes it through the theme face
  Times New Roman. Word draws the Basmala, «إعداد الطالبة», and «إشراف:» lines
  in TNR glyphs (verified from Tm/font ops), not only TNR line height. The
  candidate fix — shape a run's own `w:cstheme` through the theme face for
  glyphs as well as line height — is untested and needs a probe (it would change
  every cstheme run's glyphs, so it must be measured on a probe document first).
- **p91** root cause still open (see above).
- **Vertical drift** (p1 to −3.0 pt, p24) still open (see above).
- **Round-trip (Phase 15)** still unproven.
- The `w14:ligatures` "none" behaviour for the rayaleflam ligature was not
  separately verified (only 2 "ريال" occurrences in the thesis, in tables); the
  fix keeps `liga` on for all Arabic `liga` ligatures, which matches Word for
  the Allah ligature and is the only `liga` ligature measured.

## Scratch (not committed, §35)
`fixes-round23/build.log`, `build-debug.log`, `probe-kern.docx/pdf`,
`probe-cover.docx`, `*.ttf` font extracts, `stream91.py`, `baseline91.py`,
`stroke91.py`, `diff91.py`, `line91.py`, `drift91.py`, `shift91*.py`,
`compute_metrics.py` (copy), `glyphs.py`/`tm.py` (copies), `word/` and
`wordcraft/` symlinks, `word-full.xml`, `wc-full.xml`, `debug-stderr.txt`.
The temporary `[R23]` eprintln probe and `crates/fonts/tests/tmp_allah_probe.rs`
were removed before commit.
