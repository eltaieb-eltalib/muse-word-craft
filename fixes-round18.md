# Fixes round 18: greedy-breaker fit-test numbers at para 275 L6 / para 236 L8 — both candidates refuted, no fix

**Date:** 2026-12-04. **Status: negative result — engine unchanged.** Report files:
`fixes-round18/fit-log.txt` (7822 `FITLOG` lines), `sm-thesis-wordcraft-r32.pdf`
(100 pp, byte-identical to r31), `wordcraft-bbox.xml`, `word-bbox.xml`,
`metrics.json` / `metrics.csv` / `alignment.json` (copied from round 17 — identical
by construction, see below), `scripts/analyze_fit_log.py` (the analysis) plus the
copied measurement scripts (`align_seq.py`, `compute_metrics.py`, `diff_pages.py`,
`pdf_lines.py`).

## Task

Round 17 left hypothesis (b) — a fit-test difference of a fraction of a point —
with two candidates: (i) a **kern-affected word width** (the word «وتأتي», or the
word at para 236 L8, measures wider/narrower in WordCraft than in Word because
of a kerning or shaping difference); (ii) a **sub-point fit-test difference**
(para 275's «وتأتي» overrun 11.2 pt vs room ~11.36 pt is a 0.16 pt margin).
This round instruments the greedy breaker to log the engine's exact fit-test
numbers at those two lines and compare them against a kept line with a similar
overrun. No total-fit DP breaker (rounds 11, 13, 16 reverted it three times).

## The probe (temporary — removed before committing)

`crates/layout/src/para/lines.rs` (plus a signature change at the three
`break_lines` call sites in `paragraph.rs:798`, `para.rs:393` and `:538`):
env-gated (`WC_FIT_LOG=1`) `eprintln!` `FITLOG` lines. `Breaker` gained
`fit_log` / `fit_text` / `fit_para` fields (a static `AtomicUsize` counter);
`Scan` gained `line_no` (0-based, paragraph-relative); a `log_fit()` helper
recomputes the fit-test values from the scan (no `#[allow]` — AGENTS.md §13;
the first version used `#[allow(clippy::too_many_arguments)]` and was
restructured instead). Events logged: `PARA` (para index, first 80 chars,
shrink_spaces, compat, indents), `LINE` (para, line, c0/c1, left/right, line
text), `FIT` (para, line, cluster j, kind, cluster text, x, advance,
auto_space_after, kern, word_from, space_w, shrink, right_edge, lhs, rhs,
margin, word_arg, overrun, fits, would_wrap) — only for shrink-assisted fits
(`lhs > right_edge + 0.01 && lhs <= rhs`) and non-fitting text clusters.
`cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout
--all-targets -- -D warnings` clean. Layout suite with the probe:
**919 passed, 3 failed** — the same 3 pre-existing hyphenation/proofing
failures (missing craft-i18n data).

Re-adding the probe: restore the diff described above (the `FITLOG` format is
documented in the `log_fit()` doc comment that was removed with it), rebuild,
run with `WC_FIT_LOG=1`.

## Build and render

- Build started ~20:03, **interrupted by a service restart (~20:11)** that
  killed cargo mid-link — almost certainly a host VM replacement (it also
  wiped the fonts, see below). Restarted with cargo's incremental resume,
  **finished 13m 52s at ~20:25**; new binary `target/release/wordcraft-cli`
  (78,786,240 B).
- **First r32 render was INVALID (109 pp):** the VM replacement during the
  build had wiped `/usr/share/fonts` again (both directories gone). Fonts
  reinstalled from `~/workspace/fonts/` + `fc-cache`, verified (Simplified
  Arabic md5 `dd1e2ecd17620c6c80cdc79f20aa1bde`, Carlito 4 faces).
- **Re-render r32: 100 pp, byte-identical to r31** (md5
  `9b8aeb87abbca1fc647a5b18a3895d7d` for both) — the probe changes no layout.
  Fit log: **1184 PARA, 2967 LINE, 3671 FIT events** in `fit-log.txt`.
- Reference md5s verified unchanged after the render: docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
  `bc2d013b38c5b3504a7010d0cf948103`.

## Measured fit-test numbers

Fit-test formula (from the code): `lhs = x + advance − auto_space_after −
kern`; `rhs = right_edge + shrink + 0.01`; `shrink =
min(0.25 × space_w, 0.355 × word_arg)` when `shrink_spaces`; `word_arg` is the
word with its preceding space (`space_room` argument). `margin = rhs − lhs`.

### Para 275 L6 — Word breaks early before «وتأتي» (log para 1160)

`PARA 1160`: shrink_spaces=true, compat=15, indent_l=0.00, indent_r=0.00;
25 greedy lines. L6 clusters 518..605, left=0.0000, right=468.0000, 14 words,
last 4 = [«إعلان», «لمنتج», «معين.», «وتأتي»].

| cluster | text | x | advance | asa | kern | word_from | space_w | shrink | lhs | rhs | margin | word_arg | overrun |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j=602 | «ت» | 465.8438 | 3.9062 | 0 | +0.0000 | 447.4062 | 66.0156 | 7.9320 | 469.7500 | 475.9420 | **+6.1920** | 22.3438 | 1.7500 |
| j=603 | «ي» | 469.7500 | 9.4141 | 0 | +0.0000 | 447.4062 | 66.0156 | 11.2740 | 479.1641 | 479.2840 | **+0.1200** | 31.7578 | 11.1641 |
| j=605 | «ب» (next word) | — | — | — | — | — | — | — | — | — | **−16.9490** | — | wrap |

- **Word cap binds: 0.355×word = 11.2740 < 0.25×S = 16.5039.**
- Word L6: n=13, first=«الحاجة», last=«معين.», overrun=−29.0, r=+0.476.
  WC L6: n=14, last=«وتأتي», overrun=11.2, r=−0.676.

### Para 236 L8 — Word breaks early before «معها،» (log para 1122)

16 greedy lines. L8 clusters 668..760, 13 words, last 4 = [«آراء», «العملاء»,
«والتفاعل», «معها،»].

| cluster | text | x | advance | asa | kern | word_from | space_w | shrink | lhs | rhs | margin | word_arg | overrun |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| j=756 | «ه» | — | — | 0 | +0.0000 | — | — | — | — | — | **+5.6835** | 23.9922 | — |
| j=757 | «ا» | — | — | 0 | +0.0000 | — | — | — | — | — | **+3.3151** | 27.6641 | — |
| j=758 | «،» | 474.5156 | 5.1016 | 0 | +0.0000 | 446.8516 | 60.9375 | 11.6318 | 479.6172 | 479.6418 | **+0.0246** | 32.7656 | 11.6172 |
| j=760 | «و» (next word) | — | — | — | — | — | — | — | — | — | **−18.6115** | — | wrap |

- **Word cap binds: 0.355×word = 11.6318 < 0.25×S = 15.2344.**
- Word L8: n=12, first=«اإلعالنات،», last=«والتفاعل», overrun=−21.5,
  r=+0.384. WC L8: n=13, last=«معها،», overrun=11.6, r=−0.762.

### Candidate (i) in its kern form: REFUTED

**kern = +0.0000 exactly on EVERY decisive cluster** (all FIT events on both
lines, and all kept-line comparison events). There is no kern at all in the
fit test for these words — nothing to correct.

### Candidate (ii) as a universal sub-point difference: REFUTED

Kept-line comparison (157 kept shrink lines, engine overrun in [5, 20] pt).
Closest to overrun 11.2: para 254 L0 «ي» overrun=11.1719 margin=+4.0725;
para 280 L9 «م» overrun=11.1641 margin=+1.5483; para 157 L1 «س»
overrun=10.7109 margin=+0.2292. Kept margin range **+0.0034..+10.6897 pt**.
Tightest kept lines: para 290 L10 «ك» margin=**+0.0034**, para 236 L14 «ش»
margin=**+0.0048**, para 238 L5 «ش» +0.0736, para 286 L1 «ط» +0.1647 —
**ALL bind the word cap** (0.355×word < 0.25×S in every case). Spot-check:
para 290 L10 (Word n=14, last «يثير», overrun −17.4), para 236 L14 (n=13,
last «أحجامها», −23.7) and para 275 L3 (n=13, last «بين», −16.3) are
genuinely kept — same word count, same last word, same overrun in Word and
WC.

**The tightest kept margins (+0.0034, +0.0048) are SMALLER than the early
lines' margins (+0.1200, +0.0246).** No universal threshold or constant
separates kept from early: any universal change flipping +0.0246 would also
flip +0.0034. The same argument kills the neighbouring variants:

- **Space-advance difference:** para 275 would need δ_s > 0.0095 pt/space
  (13 spaces, net −12.645δ_s against a +0.12 margin), but kept para 290 L10
  has MORE spaces (14) and a +0.0034 margin, needing δ_s < 0.00025.
  Contradiction.
- **Paragraph-level shift:** para 236 L8 would need a ≥0.025 pt shift, but
  L14 in the SAME paragraph was kept with margin +0.0048, needing <0.005.
  A paragraph-level shift cannot differ between lines of one paragraph.
- **Right-edge / column width:** same refutation — the kept lines sit in the
  same column.

### Candidate (i) as a word-width difference: REFUTED to PDF-ink precision

The first design (word start positions x0(w13)−x0(w1)) was
**justification-contaminated and discarded** (13 vs 14 words spread over the
same column — para 275 gave a spurious −30.37). Replaced with per-word **ink
widths** (x1−x0, justification-independent). Results: per-word ink diffs
**±0.11 pt** across the common words (para 275: 13 words; para 236: 12
words); dx0 drift grows steadily leftward (−0.40 → −30.78 para 275;
−0.17 → −31.67 para 236) — pure justification difference, not a width
difference. Ink-width sums: para 236 Word 390.68 vs WC 390.99 (diff −0.31);
para 275 Word 378.06 vs WC 386.47 (diff −8.41 — **entirely the «لمنتج»
fragment, see below**).

Early words' ink: **«وتأتي» Word 26.56 vs WC 26.68 (diff −0.12, Word
NARROWER — wrong direction for (i))**; **«معها،» Word 27.61 vs WC 27.69
(diff −0.08, also narrower)**. To flip the fit, Word would need the words
WIDER by ≥0.19 pt (para 275: 0.645×δ > 0.12) and ≥0.04 pt (para 236) — the
ink evidence points the other way. Caveat: ink ≠ advance, and the ink noise
floor (±0.11) is comparable to the para-236 effect (0.04) — so for para 236
the width hypothesis is not fully excluded by ink alone; for para 275 it is
(needs +0.19, measured −0.12, a 0.31 pt discrepancy).

#### The «لمنتج» / «ج» anomaly (para 275 L6, Word's PDF)

Word's bbox row for L6 (page 56, y=151.47) has 13 fragments; the 12th is
«تنمل» («لمنت», 17.43 pt) where WC has «لمنتج» (25.84 pt) — the «ج» is not a
separate fragment on the row (full-row listing verified, no standalone «ج»).
Word's full-PDF text: «لمنتج» appears **66 times intact** vs «لمنت» (not
followed by ج) 43 times; «كرؤية» appears **0 times** in Word's PDF vs
«كرثية» once, while WC has «كرؤية» once — Word's text layer has mapping
quirks that do NOT affect widths («كرؤية»→«كرثية»: 35.21 vs 35.23 pt,
identical). **Conclusion: the «ج» is an extraction/grouping artifact, not a
rendering difference** — if Word truly rendered «لمنتج» 8.41 pt narrower,
its line would be narrower and it would fit the 14th word more easily,
contradicting the observed early break; the glyph must be present in the
render. (No fitz/pdfminer/mutool/qpdf/gs available to dump the raw content
stream; pdftohtml -xml groups whole lines, not words.)

### What a word-dependent cap factor would have to look like (bounds, no rule found)

If ONLY the cap factor differed, Word's factor would have to satisfy:
f(31.76) < 0.3516 («وتأتي»), f(32.77) < 0.3546 («معها،»), while kept lines
need f(26.50) ≥ 0.3553 (para 290 L10) and f(25.36) ≥ 0.3552 (para 236 L14),
and the pinned shrink test gives f(15.52) = 0.3550. So the factor would have
to be word-dependent, decreasing with word width. No natural rule fits:
a fixed word cap is refuted (para 280 L9 needs X ≥ 11.154 while para 275
needs X < 11.154 — a knife-edge); a fixed subtraction is refuted (c > 0.11
vs c ≤ −0.007); rounding the word width down/up is refuted (para 290 L10
breaks under floor, para 275 keeps under round-to-nearest). This is a
**bound, not a finding** — it is what round 19 must test, not a fix.

### Open observation (not a finding)

Word's rightmost-word ink ends 0.35–0.49 pt short of the margin (539.51 /
539.65 vs 540.00) while WC's ends exactly at 540.00. This is most likely a
poppler/font-subset ink-box artifact (different embedded subsets), not
reliable evidence of an advance difference — the ink WIDTHS agree. Not
chased further in this round; a synthetic probe (round 19) can test it
directly.

## Verdict

**Both candidates as framed are refuted.** Kern is exactly 0.0000; word
widths agree to ±0.11 pt in ink (early words measure narrower in Word, the
wrong direction); no universal margin/constant separates kept from early.
The two early lines remain unexplained by any local rule measurable from the
engine log + PDF data. **No fix was implemented — do not guess one.** The
temporary probe was removed (`git checkout` of the three files); the engine
is unchanged from round 17 (r31). Checks after removal: `cargo fmt --all
--check` clean, `cargo clippy -p wordcraft-layout --all-targets -- -D
warnings` clean, `cargo test -p wordcraft-layout --lib` **919 passed / 3
failed** (same 3 pre-existing hyphenation/proofing failures).

## Metrics (r32 = r31, byte-identical render)

| | r31 (round 17) | r32 (this round) |
|---|---|---|
| Pages | 100 | 100 |
| SSIM mean | 0.9691 | 0.9691 |
| SSIM median | 0.9708 | 0.9708 |
| SSIM min | 0.8432 (p56) | 0.8432 (p56) |
| Pages ≥0.90 | 99 | 99 |
| Median \|dx\| / \|dy\| | 0.13 / 0.09 pt | 0.13 / 0.09 pt |
| Regressions | — | 0 (identical render) |

p56 0.8432, p28 0.9212, p57 0.9230 — **unchanged**. p56 remains the ONLY page
below 0.90. `metrics.json` / `metrics.csv` / `alignment.json` in
`fixes-round18/` are copies of round 17's (the render is byte-identical, so
the numbers carry over by construction; no re-measurement was needed).
`build.log` / `build2.log` are scratch and NOT committed (AGENTS.md §35).

## What remains / next step (round 19)

1. **Synthetic cap-factor experiment in Word 2013:** measure the shrink cap
   as a function of word width directly — the bounds are f(31.76) < 0.3516,
   f(32.77) < 0.3546, f(26.50) ≥ 0.3553, f(25.36) ≥ 0.3552, f(15.52) =
   0.3550. A probe document with justified lines whose last word has a
   controlled width (vary the word, hold the spaces) can pin the factor
   curve, if one exists.
2. **A breaker lookahead / local rule not yet characterised:** Word may
   consider more than the current word when deciding (e.g. the next word,
   or the line's remaining length) — the two early lines share nothing in
   the fit-test numbers, so the signal, if any, is outside them.
3. **A direct advance measurement of «وتأتي» / «معها،» in Word** (synthetic
   probe document, positions measured in Word's PDF) — ink cannot resolve
   sub-0.1 pt differences, and para 236's needed effect (0.04 pt) sits
   below the ink noise floor.
