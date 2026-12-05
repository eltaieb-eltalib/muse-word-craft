# Fixes round 24: cstheme glyphs through the theme face + the theme line gap — p1 and p24 FIXED

**Round 24 (2026-12-05). Engine r39. Two root causes, both measured, both in the
8 paragraphs that carry their own `w:cstheme`. p1 0.9473 → 0.9848, p24 0.9578 →
0.9943, 0 regressions. Mean SSIM 0.9748 → 0.9756; min 0.9473 → 0.9475 (p91 is
now the worst page). Page count stays 100 pp.**

Reference (unchanged): docx `~/workspace/sm-purchase-analysis/thesis-final-v3.docx`
(282,659 B, md5 `99c2d9b97ebc6b7bc10b082fdbb3badb`); Word 2013 PDF
`thesis-final-v3-gridfix.pdf` (100 pp, md5 `bc2d013b38c5b3504a7010d0cf948103`).
Renders: `fixes-round24/sm-thesis-wordcraft-r39.pdf` (100 pp); metrics
`fixes-round24/metrics.json` / `metrics.csv` (script
`fixes-round24/scripts/compute_metrics.py`, Word renders in `fixes-round22/word/`,
alignment identity 1:1 reused from round 23 — both 100 pp, per-page word-match
rates confirm it: p1 0.929, p24 0.939).

## Ground truth established this round

- **Real Times New Roman obtained and installed (host prerequisite, NOT in the
  repo).** Extracted read-only from the Win7 guest disk without booting the VM:
  `qemu-img convert -l office-spss-ready -O raw win7-disk.qcow2 win7.raw`
  (60 GiB sparse) → partition 2 starts at exactly 101 MiB (sector 206848) →
  `ntfscat part2.raw /Windows/Fonts/times*.ttf` (ntfs-3g mount failed: no FUSE /
  `/dev/fuse` in this VM; loop/nbd modules also absent). Files: `times.ttf`
  834,240 B md5 `01d51f020433ac2343dc03c097aac735`; `timesbd.ttf` 840,736 B md5
  `a0ca394c46c62f25631b7151bbdc2d88`; `timesi.ttf` 661,244 B md5
  `4e08287934414b094529e48aceba0c4b`; `timesbi.ttf` 619,972 B md5
  `325b7ab333620d3debaceea720b2ed27`. Genuine Microsoft TNR: upm 2048, hhea
  1825/−443/gap 87, **492 Arabic glyphs, U+FDF2 present**, GSUB `liga` lookup,
  GPOS present. (The ReactOS `times.ttf` in
  `~/workspace/kush1.1/ReactOS-0.4.16/media/fonts/` is Liberation Serif renamed
  — NO Arabic coverage — and is NOT usable.) Installed to
  `/usr/share/fonts/truetype/times-new-roman/` + backups
  `~/workspace/fonts/Times-New-Roman*.ttf`; documented in `SETUP.md` as a host
  prerequisite (same treatment as simpbdo, Round 22). The 60 GiB raw images
  (`win7.raw`, `part2.raw`) were deleted after extraction (freed ~16 GB).
  A host VM replacement mid-round had wiped `/usr/share/fonts` (Simplified
  Arabic + Carlito gone) and `ntfs-3g`/`7z`; apt sources were reset (cogentco
  mirror back) — fixed per AGENTS.md (rm the sources file, rewrite azure-only,
  `apt-get update`, install `ntfs-3g`). `/tmp` is a 512 MB tmpfs wiped on
  restart — scratch lives in `~/workspace/r24-scratch/` (fontmap.py, band91.py,
  probe24.docx, build logs).
- **New tool:** `~/workspace/r24-scratch/fontmap.py` — parses a PDF's raw
  objects, resolves `/Resources /Font`, reads each font's `/ToUnicode` CMap,
  scans the content stream for Tf/Tm/TJ/Tj ops, prints `(font, size, x, y,
  text)` per run. Word PDFs use bottom-origin y; WordCraft (Krilla) PDFs use
  top-origin y.
- **Word draws cstheme runs in Times New Roman glyphs** (verified from font ops
  in Word's PDF): p1 Basmala **TNR 24 pt**; «إعداد الطالبة» and «إشراف:» **TNR
  Bold 15.96 pt**; year «2026م» **TNR Bold 14.04 pt**; p24 divider «الفصل
  الثاني» / «الجانب النظري للبحث» **TNR Bold 36 pt**, «ويشمل التال:» TNR Bold
  15.96 pt. Counter-example proving the rule is run-level: «د. السماني أحمد»
  (para 10, runs carry NO `w:cstheme`) draws in **Simplified Arabic Bold**.
- **Only 8 of 314 paragraphs carry an own `w:cstheme="majorBidi"`:** document.xml
  paras **0, 7, 9, 10 (pPr only — runs lack it), 11, 222, 223, 224**. Their runs
  carry BOTH `w:cstheme="majorBidi"` AND `w:cs="Simplified Arabic"` (plus
  `asciiTheme/hAnsiTheme="majorBidi"`) — Word lets the theme attribute win over
  the named cs font for glyphs. Theme: `word/theme/theme1.xml` — majorFont Arab
  = **Times New Roman**, minorFont Arab = Arial; majorFont latin = Aptos Display.
  Normal style: cs=Arial, sz/szCs 22 (11 pt), `w14:ligatures="none"`. docDefaults:
  `cstheme="minorBidi"` (inherited by all runs — only a run's OWN cstheme counts,
  per Round 11).
- **Word p1/p24 ground-truth widths (pdftotext -bbox / fontmap):** Basmala «بسم»
  26.78, «الله» 19.03, «الرحمن» 56.47, «الرحيم» 48.41; «إعداد» 26.57, «الطالبة»
  33.93, «إشراف:» 41.10; «الفصل الثاني» line 146.0 pt, «الجانب النظري للبحث»
  247.3, «ويشمل التال:» 67.1; year «2026م» 33.11.
- **Word p1 baselines (top-origin):** 94.2, 133.1, 176.4, 219.6, 258.4, 318.4,
  378.2, 438.2, 493.8, 533.6, 570.2, 602.5, 635.1, 667.5, 698.1, 714.3 (16 body
  lines; header 46.3, footer 753.0 Calibri 11.04). **WC r38 p1 baselines:** 93.4,
  132.2, 175.4, 218.7, 257.2, 317.4, 377.3, 437.1, 492.8, 532.6, 568.4, 600.8,
  632.7, 665.0, 711.3 (15 lines — WC was missing Word's 698.1 spaces-only line:
  Word's para 11 wraps to two lines, WC kept one).
- **Font metrics (fontTools, measured):** Simplified Arabic simpo upm 2048, hhea
  asc 2416 / desc −979 / gap 0 → 1.6577 em; simpbdo desc −989. Liberation Serif
  = TNR metrics: asc 1825 / desc −443 / gap 87 → no-gap 1.1074 em, with-gap
  1.1499 em (36 pt: no-gap 39.87, with-gap 41.40; 24 pt: no-gap 26.58, with-gap
  27.60).

## Root cause 1 — p1 Basmala kern: cstheme runs shape in the wrong font

WC shaped the cstheme run with Simplified Arabic (applying its reh+hah GPOS
kern, −400 units = −4.69 pt) while Word shapes it through the theme face Times
New Roman (no such kern). **Shaper-level probe (PROVEN before the engine
change):** temporary test `crates/fonts/tests/tmp_tnr_probe.rs` (deleted before
commit) shaped the words with harfrust via `wordcraft_fonts::shape_run` with
features `[liga=1, clig=0, hlig=0, dlig=0]`, kern on, RTL — the exact feature
slice the builder passes a complex segment with `ligatures="none"`. **Real TNR
matches Word to ≤0.15 pt on all 11 words:** «بسم» 26.71 vs 26.78 (−0.07);
«الله» **19.03 vs 19.03 (0.00), single glyph gid 3020 = the Allah ligature
U+FDF2 forms in TNR**; «الرحمن» 56.46 vs 56.47 (−0.01) — the −4.7 pt kern gap
VANISHES in TNR; «الرحيم» 48.35 vs 48.41 (−0.06); «إعداد» 26.56 vs 26.57;
«الطالبة» 34.08 vs 33.93 (+0.15); «إشراف:» 41.05 vs 41.10; «الفصل الثاني»
145.93 vs 146.00; «الجانب النظري للبحث» 247.18 vs 247.30; «ويشمل التال:»
67.02 vs 67.10; «2026م» 33.04 vs 33.11. Simplified Arabic confirms current
behaviour: «الرحمن» 51.77 (−4.70), «الرحيم» 43.66 (−4.75), «الله» 19.76
(+0.73), «الفصل الثاني» 148.36 (+2.36). `word::resolve("Times New Roman", …)`
now returns the real TNR face (family "Times New Roman", `covers('ر')=true`)
with no code change — the host install is sufficient for resolution.

**Engine fix (`crates/layout/src/para/builder.rs`, `segment_keys`):** a run
carrying its own `w:cstheme` draws its complex-script text — and the digits,
punctuation and spaces inside it — in the theme face, not the named cs font.
`theme_line_face` (already computed, `None` unless the run carries its own
cstheme, so the fix is scoped to the 8 cstheme paragraphs and changes nothing
elsewhere) is passed into `SegmentInput` as `theme_glyph_face`; a new arm in
the face-selection match fires for a complex segment when the character is a
complex-script character or not alphabetic (digits, punctuation, spaces) and
the theme face covers it. Latin letters keep the Round 14 rule (the run's
Latin font). Coverage-gated: if TNR were absent, Liberation Serif does not
cover Arabic, so the arm would not fire (safe fallback).

**Arm order matters (found by the probe, not by the thesis):** the theme arm
sits BEFORE the Round 14 Latin arm. The probe showed the year «2026م» digits
drawing in TNR **Regular** (the Latin face's weight — the run has `w:bCs` but
no `w:b`) while Word draws them in TNR **Bold**; the colon of «إشراف:» likewise.
With the theme arm first, digits/punctuation take the theme face in its cs
weight. §29 test `a_run_with_its_own_cstheme_draws_complex_text_in_the_theme_font`
covers both the arm and the order (bold-cs variant: digits must be the bold
theme face, not the Regular Latin face); verified it FAILS with the arm disabled.

**Probe (small docx, before the full render):** `~/workspace/r24-scratch/probe24.docx`
(5 paragraphs: Basmala cstheme 24 pt, same text cs-only, year cstheme bold 14 pt,
"Abstract 2026" cstheme, control cs-only). r39b render: para 1 in **TNR 24 pt**,
baseline 94.4 (Word 94.22; r38 93.39); para 2 in SA (control unchanged); para 3
digits **and** م in **TNR Bold 14 pt** (Word: both Bold); para 4 "Abstract 2026"
in TNR Regular (the run's Latin face — see open questions); para 5 in SA.

## Root cause 2 — vertical drift: the theme line includes the hhea line gap

**Hypothesis H-gap:** Word for Windows INCLUDES the theme font's hhea line gap
in a cstheme line's ascent/line-height (gap sits above the ascent:
`hhea_line` = (ascender+gap, |descender|)); WordCraft's `line_metrics_no_gap`
(used only for the theme line face) omitted it.

**Evidence (4 independent pitch measurements, all matching the gap to ≤0.12 pt
except the first line):** pitch INTO cstheme lines exceeds WC by the TNR gap —
p1 para 7: −0.8 (gap 16 pt = 0.68), para 9: −0.7 (0.68); p24 L2: −1.8 (gap 36 pt
× 1.15 line multiple = 1.76), L3: −0.9 (0.78). First-line baseline: Word 94.22
vs WC 93.39, gap 24 pt = 1.02 (residual 0.19 — the Basmala line also carries a
floating picture, so the first-line residual is not clean). Pitches OUT of
cstheme lines match (gap does not affect descent) — consistent with the code
model: `baseline_offset(Multiple(m)) = asc × min(m,1.0)` (baseline at top+asc;
extra leading goes below), line height `text_natural + (m−1)×run_leading`, so
growing asc by the gap shifts the line's own baseline down by the gap and the
next line's top by the gap, while pitch-out is unchanged (height and asc grow
together and cancel). p1 drift (WC − Word), paired by line: −0.8 (Basmala),
~−0.9 to −1.2 for lines 1–10, −1.8 at para 7, −2.4/−2.5 at para 9, −3.0 at the
year line. Steps happen exactly at cstheme paragraphs; non-cstheme pitches
match within ~0.1–0.3. p24 pitches (Word vs WC): L1→L2 57.6 vs 55.8, L2→L3 38.9
vs 38.0, L3→L4 35.2 vs 35.0, L4→L5 40.6 vs 40.6.

**Why Round 11's no-gap claim is suspect:** the 26.58 pt Basmala figure was
derived from a pitch measurement, which can only see the descent (identical
with or without the gap) — the claim is circular, not an independent measurement
of the ascent. The new absolute-baseline and pitch-into measurements are the
first that can see the gap.

**Engine fix (`crates/layout/src/para/builder.rs`, `style()`):** the `Some(lf)`
branch now uses `line_metrics(&lf)` (gap included) instead of
`line_metrics_no_gap(&lf)`. This changes BOTH the explicit-cstheme path and the
Round 11 fallback path (both are "the line is measured in the theme font").
**The fallback path did NOT regress:** p21 SSIM is unchanged (0.9566 → 0.9566)
and its footnote last line is byte-identical in position (top=82.7, same x in
r38 and r39; Word 82.6) — the footnote's Latin lines take no theme line face,
so the gap change never reaches them. No split of the paths was needed.
**Cleanup (`crates/fonts/src/word.rs`):** `line_metrics_no_gap`,
`hhea_line_no_gap` and the `include_gap=false` arm of `borrowed_line_gap`
removed; `line_metrics` is now the single metric (cache key simplified). The
word.rs test `a_theme_fonts_line_leaves_the_gap_out` was UPDATED (not deleted,
§31) to `a_theme_fonts_line_includes_the_gap`, asserting the new measured
behaviour (27.60 pt Basmala line) with the Round 24 evidence in its doc comment.

## Results — r39 (100 pp)

| page | r38 | r39 | Δ | note |
|---|---|---|---|---|
| p1 | 0.9473 | **0.9848** | +0.0375 | was worst page; Basmala widths now ≤0.07 pt off; baselines within ±0.2 pt on all 16 lines (was −0.8…−3.0); median \|dy\| 0.94 → 0.09; para-11 wrap FIXED (16 body baselines now, was 15 — TNR spaces are wider than SA spaces, so para 11 wraps to two lines exactly like Word: 698.2/714.3 vs Word 698.1/714.3) |
| p24 | 0.9578 | **0.9943** | +0.0365 | divider baselines: «الفصل الثاني» 295.5 vs Word 295.6, «الجانب النظري» 353.1 vs 353.2; median \|dy\| 2.35 → 0.20; colon of «ويشمل التال:» now TNR Bold |
| p91 | 0.9475 | 0.9475 | 0.0000 | unchanged — now the worst page; root cause still open (see below) |
| p19/p21/p22/p87 | — | unchanged | 0.0000 | |

**Overall: SSIM mean 0.9748 → 0.9756, median 0.9722 → 0.9724, min 0.9473 →
0.9475; median |dx| 0.13 pt, |dy| 0.07 pt (unchanged); pages ≥ 0.90: 100/100,
≥ 0.95: 98 → 99, ≥ 0.97: 69 → 71. Improved >0.0005: 2 pages (1, 24).
Regressed >0.0005: 0. Regressed >0.002: 0.** The fix is exactly scoped: only
the two pages containing own-cstheme paragraphs changed.

**Basmala widths, r39 thesis render (pdftotext -bbox p1) vs Word:** «الرحيم»
48.35 vs 48.41 (−0.06), «الرحمن» 56.46 vs 56.47 (−0.01), «الله» 19.03 vs 19.03
(0.00), «بسم» 26.71 vs 26.78 (−0.07). The −4.7 pt kern gap is gone.

## Tests

- `wordcraft-fonts`: 148 passed, 0 failed (incl. updated
  `a_theme_fonts_line_includes_the_gap`).
- `wordcraft-layout`: 922 passed, 3 failed — **the same 3 fail on the pristine
  tree (verified with `git stash`)**: `auto_hyphenation_breaks_long_words`,
  `fragmented_hidden_text_lays_out_like_the_visible_text`,
  `hyphenation_and_proofing_follow_each_runs_language` (hyphenation/proofing
  resource issue on this host, pre-existing, unrelated to this change).
- New §29 test `a_run_with_its_own_cstheme_draws_complex_text_in_the_theme_font`
  (incl. the bold-cs arm-order variant): passes with the fix, FAILS with the
  theme arm disabled (verified by temporarily disabling it).
- `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-fonts -p
  wordcraft-layout --all-targets -- -D warnings` clean (only pre-existing
  workspace manifest warnings).

## What remains

- **p91 (0.9475, now the worst page):** root cause still open. Per-line dy is a
  near-constant +0.1 to +0.2 pt (WC below Word) from the second line on, NOT
  accumulating; body line pitch is 21.0 pt in both; table rules match except
  ±0.5 pt offsets that are likely 150 dpi rasterisation quantisation (1 px =
  0.48 pt). Stroke width REFUTED (per-word ink identical 0.092 vs 0.092),
  Latin widths REFUTED. Diffuse ±0.1–0.2 pt offsets, no single rule found;
  body lines gain from a −0.24 pt upward shift but table lines want 0 shift.
  Word's p91 text layer garbles digits/Latin (ToUnicode scrambled — verified
  with fontmap using Word's own CMaps: "0.623"→"2..50", "Pearson
  Correlation"→"Sns7apl ap77nnsAapl"; Arabic decodes fine) — **the pixels are
  the ground truth; the text layer is not**. Band analysis script:
  `~/workspace/r24-scratch/band91.py`.
- **p19 (0.9540), p21 (0.9566), p22 (0.9595), p87 (0.9598):** unchanged this
  round; root causes not yet measured.
- **Open question (no thesis evidence):** Latin *letters* in a run carrying its
  own `w:cstheme` — the probe renders "Abstract 2026" wholly in the run's Latin
  face (TNR Regular here); whether Word instead uses the theme's major Latin
  font (Aptos Display) for them is untested. No Latin letters occur in any
  cstheme run in this thesis, so it cannot move the benchmark.
- **Round-trip (Phase 15)** unproven. The rayaleflam ligature under
  `ligatures="none"` not separately verified.
- The 2026-12-04 daily Command Center log-confirmation remains outstanding
  (held under the no-report order).
