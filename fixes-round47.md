# Round 47 — 26.6 pitch family ("G5 AND NOT bold" + 26.602 rule), POM third document, +2 vs +1 headings — measurement-only, NO engine change

**Date:** 2026-12-06. **Engine:** r61 (commit `de92185`), unchanged.
**Report:** `fixes-round47.md`. **Scripts (committed):**
`fixes-round47/scripts/` (`r47a_g5.py`, `r47b_26602.py`,
`r47c_content.py`, `r47docx.py`, `r47d_headings.py`, `r47e_bold.py`,
`r47g_pairs.py`, `r47j_parse.py`, `r47l_pom.py`, `r47k_phase.py`,
`tm_extract.py`, `tm_match2.py`, `r46e_build.py` + `.out` audit
files; working copies in `~/workspace/r47-scratch/`, decision data
in `~/workspace/r47-scratch/pom/`).
**Reference md5s verified unchanged at round end:** SM docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, SM Word PDF
`bc2d013b38c5b3504a7010d0cf948103`, e-marketing docx
`50d2bb09274900857530c5032d95f87f`, e-marketing PDF
`fad9e569e2c6e31bde09d4330a9b6d09`, POM v5 docx
`e7a5bbfab16f69f42f85b5c1a672509b`, POM v5 PDF
`9b034af0628c487c194aad30f37c6ee0`. **VM: not booted by this round
and no guest work was attempted** (probe34/probe40 remain
blocked — see §6); the Win7 VM is currently UP under the separate
probe34/probe40 coordinator (approved 2026-12-06 ~09:30), so no
release build was started while it runs. Fonts verified present
before measuring (Simplified Arabic 2 faces, Carlito, Times New
Roman).

## Verdict up front

**Measurement-only. No engine change, no re-render, r61 SSIM stands**
(mean 0.9821 @150 dpi / 0.9829 @300 dpi, 100 pp, 0 pages regressed).
Three findings:

1. **Step 1 — "G5 AND NOT bold" is a CLEAN cross-document refinement of
   v3.1 (v3.1b):** on doc2 it fixes both bold G5 false positives
   (blk96/97 k1, p19) and breaks nothing (515→517/546); on SM it changes
   nothing (806/813, G5 never fires on a bold line there). Combined G5
   record: non-bold 50 firings, 50 ceilings (49× +1, 1× +2); bold 2
   firings, 0 ceilings. It does NOT meet the ship gate (fixes neither
   blk174 k1 nor blk192 k1), and it cannot ship alone: v3.1's per-line
   layer is not in the engine, and the full v3.1 package still regresses
   blk174/blk192. Banked as v3.1b for whenever a per-line package ships.
2. **Step 1 — no 26.602 rule exists on the current feature set.** The 21
   doc2 misses (6 ceilings, 10 drops, 5 double-drops) overlap the 16
   floors completely on vp/vmod/φ/dec/k/la/dvp. Two structural signals
   (all 6 ceilings are k==1; all 15 drops/double-drops are last lines)
   are real but insufficient (k==1 also holds 9 floors + 5 drops; last
   lines also hold 5 floors). Forcing the DROP bands open for 26.602
   (bold desc_mod 0.047 sits just below the 0.05 edge) makes it WORSE
   (14/37 vs 16/37 all-zero). The error paragraphs ARE distinguished
   from G5-TP paragraphs at the docx level — bold + numbered (bullet
   "-" on 20, decimal on 3) + space_after 160 — but numbering has no
   vertical-layout mechanism and bold alone already explains the G5
   split.
3. **Step 3 — no +2/+1 separator exists.** 16 +2 vs 115 +1 bold
   first-line headings, both documents: no single feature, no pair
   (22,366 pairs tested, 0 clean; closest FP=28), no inter-chunk gap
   separates them. The +2 phenomenon is still unexplained and its
   mechanism is outside the current feature set.

[Step 2 — POM third document — §5: phase model CONFIRMED on the third
document (312/313 chunk first lines, 863/864 body baselines, SAME
(83.5, 167.5)); the doc2-only keepNext rule is REFUTED (4 candidates,
TP=0 FP=4 — all floors); v3.1b FAILS on POM (relative 258/615 = 42.0%,
worse than the no-decision baseline 386/615 = 62.8%) because POM's
per-line n' is driven by the pitch mismatch (WC 18.513 vs Word's
effective 18.48) and the phase jumps, not by vmod/vp/phi — and because
r61's LTR anchors sit a median +0.315 pt low (bold anchors ~exact).
The anchor, not the per-line decision, is the POM bottleneck.]

## 0. Corrections to earlier rounds' numbers (measured this round)

Two corrections to numbers carried forward from Rounds 44/46:

1. **SM has TWO chunks at pitch 26.602, not seven.** The task brief's
   "7 lines at 26.602: 2 are +2 headings, 4 ceilings, 1 floor" does not
   match the data: SM's 26.6 family is 7 CHUNKS total (5 at 26.523 + 2
   at 26.602); the 2 at 26.602 are both single-line +2 headings
   (p1 blk4 `بحث بعنوان:`, p1 blk10 `د. السماني أحمد`); SM has ZERO
   non-first 26.602 lines, so any non-first-line 26.602 rule is
   trivially safe on SM's 26.602 — the real regression surface is SM's
   15 non-first 26.523 lines (n: +1:8, 0:6, +2:1, all non-bold).
2. **The "projected totals" 1061/1088 (SM) and 852/883 (doc2) overstate
   any shippable engine's total.** Doc2's "r61 first lines 337/337" is
   a tautology: in the per-line table `dec` and `n(k=0)` are computed
   from the same `word_first`, so they are equal by construction. The
   honest first-line figure is r61's Tm-exactness (|dy0| ≤ 0.005):
   SM **114/275** (reproduced exactly from `features45.json` — matches
   Round 40), doc2 **105/337 = 31.2%**. Honest v3.1b totals with the
   CURRENT r61 first lines: SM 114 + 806 = **920/1088 (84.6%)**, doc2
   105 + 517 = **622/883 (70.5%)**. The 97.5% SM figure assumes r41b
   first lines (255/275) from a package that was reverted for SSIM
   regressions. First lines — not non-first lines — are the bottleneck:
   r61 gets 41.5% (SM) / 31.2% (doc2) of first baselines Tm-exact.
   (Chunk-level stricter view — chunks fully exact, first line + all
   later lines: SM 682/1088 = 62.7%, doc2 366/883 = 41.5%.)

## 1. Step 1(a) — "G5 AND NOT bold" on both documents

G5 = `pitch_mod <= 0.0421 & vp > 0.095` (v3.1 `ceil_rule` first branch).
Non-first lines only (v3.1 never applies to k==0).

### G5 confusion matrices

| document | G5 fires | bold: TP / FP | non-bold: TP / FP |
|---|---|---|---|
| SM (813 non-first) | 20 | 0 / 0 (never fires on bold) | **19 / 1** (the 1 FP is blk39 k1, true n=+2 — still a ceiling, under-predicted by one step) |
| doc2 (546 non-first) | 32 | **0 / 2** (blk96 k1, blk97 k1, both n=0) | **30 / 0** |

Combined: G5 on non-bold lines fires 50 times and every firing is a
ceiling (49× n=+1, 1× n=+2). G5 on bold lines fires twice and neither
is a ceiling. The split is clean on both documents independently.

### Full v3.1 re-score with the bold exclusion (v3.1b)

| document | v3.1 | v3.1b (G5 AND NOT bold) | newly fixed | newly broken |
|---|---|---|---|---|
| SM | 806/813 = 99.14%, 7 errors, 2 regr vs r61 | **806/813 = 99.14%, 7 errors, 2 regr** | 0 | 0 |
| doc2 | 515/546 = 94.32%, 31 errors, 3 regr vs r61 | **517/546 = 94.69%, 29 errors, 2 regr** | 2 (blk96 k1, blk97 k1 — both were v3.1 regressions vs r61) | 0 |

The 2 fixed lines: p19 blk96 k1 (n=+0, pitch 26.523, vp 0.1470, bold)
and p19 blk97 k1 (n=+0, pitch 26.523, vp 0.1139, bold). The remaining
v3.1b regressions vs r61 on doc2 are blk117 k1 (p21) and blk137 k1
(p23) — both missed ceilings (true n=+1, v3.1b=0) where r61's chunk
decision happened to be right.

### Mechanism

The pitch itself encodes bold at this size: bold SA16 single-spaced
lines have pitch **26.602** (descent 7.727, desc_mod 0.047) vs regular
SA16 **26.523** (descent 7.648, desc_mod 0.088) — identical ascent
(18.875). The 0.079 pt difference is entirely in the descent. G5's
vp threshold was fitted on regular text; on the two bold 26.523 lines
it fires at vp 0.147/0.114 where Word floors. A bold-adjusted
threshold (`vp > 0.095 + delta`, delta 0.06/0.08/0.10) scores
IDENTICALLY to the exclusion on both documents (517/546, 806/813) —
there is no bold ceiling above any of those thresholds to distinguish
the two forms, so the simpler exclusion is the honest statement and the
adjusted threshold adds an untestable parameter. A direct vmod-shift
test does NOT support a "bold baseline sits lower" story in these
cells (SM 39.785 φ=0.02: bold vmod mean +0.0085 over non-bold, n=2;
doc2 26.523 φ=0.05: +0.026, n=3) — the empirical split is clean but
the micro-mechanism (why Word floors these two bold lines) is not
resolved beyond the pitch/descent signature.

### Why this does not ship this round

v3.1b is a refinement OF the v3.1 per-line model, and that model is not
in the engine: r61 predicts one decision per chunk (`dec`), and G5 is
a correction applied on top of it for non-first lines. Implementing
"G5 AND NOT bold" requires the per-line decision layer (per-line
shifts), which is exactly the r41b/V41f package that regressed p78/p95
in SSIM and was reverted. The standing ship gate for this line of work
(fix blk174 k1 AND blk192 k1 with 0 regressions on the thesis) is also
not met: v3.1b fixes neither (both are G5-silent missed ceilings).
Banked as v3.1b; it removes 2 of v3.1's 3 doc2 regressions vs r61
(blk96 fixed; blk117 k1 and blk137 k1 remain) and
is the version to use whenever a per-line package is next attempted.

## 2. Step 1(b) — a 26.602 rule fitted on doc2: no rule exists

Doc2's 37 non-first 26.602 lines (all bold, all in the "previous
studies" summary paragraphs, pp20–24): n = {+1: 6, 0: 16, −1: 10,
−2: 5}. v3.1 predicts 0 for all 37 (G5 never fires: pitch_mod 0.082;
DROP bands fail: desc_mod 0.0466 < 0.05) — 16/37 right by default,
21 errors.

Feature ranges by n (complete overlap — no threshold separates):

| n | vp range | vmod range | dec | k | dvp range |
|---|---|---|---|---|---|
| +1 (6) | 0.109–0.174 | 0.059–0.117 | 0:4, 1:2 | all k==1 | −0.038..+0.082 |
| 0 (16) | 0.028–0.162 | 0.000–0.112 | 0:12, 1:4 | k 1:9, 2:7 | −0.077..+0.082 |
| −1 (10) | 0.064–0.175 | 0.014–0.105 | 1:7, 0:3 | k 1:5, 2:3, 3:2 | −0.077..+0.125 |
| −2 (5) | 0.033–0.097 | 0.013–0.032 | 0:4, 1:1 | k 3:4, 2:1 | −0.077..+0.005 |

Candidate gates scored on the 37 lines (best is the all-zero baseline
16/37): `vp>0.17 → +1` 17/37; `vp>0.15 → +1` 17/37;
`vp<0.10 → −1 else vp>0.17 → +1` 15/37; `dec==+1 → +1` 14/37;
`k==1 → dec` 15/37. None beats the baseline by more than 1 line, and
every one of them breaks floors.

Two structural signals are real but insufficient:

* **All 6 ceilings are k==1** (6/6). But k==1 also holds 9 floors and
  5 drops — `k==1 → +1` would fix 6 and break 14.
* **All 15 drops/double-drops are LAST lines** (15/15, k==nlines−1).
  But last lines also hold 5 floors — `last line → −1` would fix 10,
  break 5 floors, and leave all 5 double-drops off by one step.

Within-chunk drift: the dys of a 4-line summary chunk run e.g. blk107
[0.00, −0.04, +0.04, +0.24] — Word's effective pitch shrinks along the
paragraph (26.642, 26.522, 26.402), i.e. the last line sits ~0.24 pt
higher than WC's grid predicts. The same +0.19..+0.24 last-line dy
repeats in blk110/127/144/147. Whether this is a real Word behaviour
(last-line-of-paragraph baseline shift) or an alignment artefact of
the global content alignment (these short last lines recur across the
five near-identical study summaries on pp20–24) cannot be decided from
this data — the alignment's dy-cleaning (|dy|>1.0 removed) does not
rule out a within-0.24 false match, and the pattern is systematic
enough to be either. A Word probe (blocked) would decide it.

### Forced-DROP test (desc_mod edge): REFUTED

Bold 26.602 lines have desc_mod 0.0466, just below the DROP bands'
0.05 edge. Forcing `bands()=True` for pitch 26.602 (so the generic
drop branch `vp < 0.095 → −1` applies) scores **14/37 — WORSE than
the 16/37 all-zero baseline** (fixes 6, breaks 8 floors into false
drops, 15 non-zero lines still wrong). The band edge is not the
explanation; do not lower it.

## 3. Step 1(c) — content effect: the error paragraphs ARE different, but not causally

Docx-level comparison (20 multi-line 26.602 summary chunks + blk96/97/98
vs 3 doc2 + 2 SM G5-TP 26.523 chunks):

| property | E: doc2 26.6 errors (23) | T: G5-TP chunks (5) |
|---|---|---|
| pstyle / style | None (23/23) | None (5/5) |
| jc | both (23/23) | both (5/5) |
| space_after | **160 (8 pt, 23/23)** | None (5/5) |
| line / lineRule | 240 / auto (23/23) | 240 / auto (5/5) |
| keepNext / keepLines / widowControl | False (23/23) | False (5/5) |
| indent / outlineLvl | none (23/23) | none (5/5) |
| **numbering (numPr)** | **numId set (23/23): bullet "−" (abstract 0) on 20, decimal "%1." (abstract 3) on 3; ilvl 0** | **None (5/5)** |
| first run bold / size / font | bold, 16 pt, Simplified Arabic (23/23) | not bold, 16 pt, Simplified Arabic (5/5) |
| first texts | `مشكلة الدراسة:` / `هدف الدراسة:` / `منهج الدراسة:` / `أهم النتائج:` / `الفرضية …:` | body sentences (`يشهد العالم…`, `وقد أفرز…`) |

So the error paragraphs differ from G5-TP paragraphs in THREE ways at
once: bold, numbered (list items), and space_after=160. Bold is the
only one with a vertical-layout mechanism (font metrics → pitch 26.602
vs 26.523, descent 7.727 vs 7.648). Numbering has no plausible
vertical mechanism — the bullet/number is drawn at the line start and
affects horizontal layout, not the baseline grid — and space_after
applies after the paragraph's last line, not to its first baseline.
Numbering and space_after are properties of the "previous studies"
apparatus (the single-line `مشكلة الدراسة:` headings carry numId 7 too,
5/13 of them), i.e. they mark the CONTENT, not the layout decision.
Verdict: it is a pitch/bold-family effect with a content correlate, not
a content-caused effect; no rule ships off numbering or space_after.

## 4. Step 3 — first-line +2 headings vs +1 headings: no separator

Combined set: **16 +2** (SM 6, doc2 10) vs **115 +1 bold** first-line
chunks (SM 55, doc2 60), all single-line bold SA16 headings unless
noted. Compared: style name, outline level, space_before/after,
keepNext/keepLines/widowControl, line spacing, font size/bold, font,
numbering, indents, justification, pitch, vmod, φ, lines_above,
at_top, previous-chunk dec/type/table, next-paragraph props,
first-word/text length, and the inter-chunk gap.

Single-feature result: NO feature separates. Every +2 value also occurs
among +1 bold headings. The closest singles still leave ≥44 FPs
(`pitch != 39.902`, `line != 360`: TP=16 FP=44). Value-set notes:
+2s are all single-line (nlines=1), all bold SA16 (sz 32), all
unnumbered (numId None), all keepLines=False, widowControl=False, all
indents None — but +1 bolds share all of those (98/115 single-line,
94/115 unnumbered, etc.). Pitch: +2s are 30.592 (13) and 26.602 (3);
+1 bolds include 30.592 (11) and 26.602 (16). vmod ranges overlap
completely (+2: 0.005–0.110; +1: 0.001–0.119). keepNext: +2 {True: 3,
False: 13} vs +1 {True, False} both present. All 16 +2s are NOT at
page top (la ≥ 1) — but 104/115 +1s are also not at top.

Pair search: **22,366 pairs tested, 0 clean pairs.** Closest TP=16
pairs still have FP=28 (`line != 360 AND num == None`,
`num == None AND pitch != 39.902`).

Inter-chunk gap (v minus previous chunk's last rendered baseline):
+2 gaps SM 38.61–97.26, doc2 29.60–40.59; +1 gaps SM 27.06–58.00, doc2
29.60–227.48 — complete overlap (the recurring 40.59 gap is just
pitch 30.592 + 10 pt paragraph spacing).

Characterisation (not a predictor): the +2s' dy0 (WC rendered first
baseline minus Word's) is −0.15..−0.32 on SM (6/6) and −0.17..−0.32 on
doc2 (10/10) — Word puts these headings' first baselines 0.15–0.32 pt
below WC's. But +1 bold headings also reach dy0 ≤ −0.15 (SM 16/55,
doc2 22/60), so magnitude does not separate either.

**Verdict: the +2 first-line phenomenon is still unexplained.** Its
mechanism is outside the current feature set (docx pPr/style/spacing,
layout pitch/vmod/φ/la/at_top, prev/next context, gap). This confirms
Round 42's "pPr literally identical to +1 siblings" on a second
document with 10 more cases. The +2s reproduce systematically (16
cases, same bold-heading signature on both documents) and are NOT an
SM artefact — but nothing measured predicts them.

## 5. Step 2 — POM third document

POM thesis v5 (TNR 14 body, 48 pp, Letter). WC renders it at 48 pp,
md5 `1b424195e359937d6a17963c147b478b` — byte-identical across the
pre- and post-restart renders, and unchanged by the anchor-dump
instrumentation (the dump only adds stderr lines). Word PDF: 1414 Tm
baselines; WC PDF: 1251.

### 5.1 Pipeline: two instrument bugs found and fixed

The first matching attempt (101/479 chunks, wild dec −6..+7) was
INVALID decision data. Two real bugs, both in the measurement
instrument, not the engine:

1. **The anchor dump's `page` is the LOGICAL page number
   (`pb.number`), not the physical PDF page.** POM's sections restart
   numbering (upperRoman front matter; decimal restarts at 1, 4, 12,
   15, 27, 32 for the chapters/conclusion/appendices), so the logical
   number collides across physical pages: dump p1 held the Dedication
   (physical p2) AND the Chapter-1 body (physical p8); dump p32 held
   43 chunks. Per-page Tm matching therefore paired the wrong pages.
   SM and doc2 never exposed this (their logical and physical
   numbering coincide closely enough). Fix: dump the physical page.
   During `emit`, `pb.pages.len()` already equals the physical page
   (pages are pushed before their content flows), so the correct
   in-code form is `pb.pages.len()` with NO +1 — my first attempt
   (`len()+1`) was wrong by exactly one page everywhere, verified by
   text matching (259/275 text-matched chunks sit exactly one page
   below their dump page, 0 at offset 0; the 16 others are repeated
   phrases whose first occurrence is elsewhere). The parser
   (`r47j_parse.py`) subtracts 1, documented there.
2. **Word emits Tm baselines for EMPTY paragraphs.** Divider pages
   carry 18 empty-paragraph baselines each (y = 84.7, 103.2, …,
   399.5, ~18.5 pt apart); the cover 7; questionnaire pages 4–5.
   WC lays these paragraphs out (they appear in the dump) but emits
   no Tm for them (no text), so nearest-matching could pair a WC
   line with an empty-paragraph baseline. Fix: a visibility filter
   via `pdftotext -bbox` on the Word PDF — keep a Word baseline only
   if it falls inside a word's ink box: 1414 → 1261 kept, 153
   dropped.

After both fixes: **313/479 chunks matched with exact dy, 0
line-count mismatches** (tm_match2 audit). The 166 unmatched chunks
are all empty-text paragraphs (no Tm baseline exists for them) — no
decision data is lost. Decision data: 313 chunks, 928 lines, max
|resid| from exact 0.12 multiples 0.0199 (2 non-grid lines:
p5 blk27 k0, p33 blk284 k3 — both ~0.02 off-grid, negligible).

**Coverage gap (honest): 569 paragraphs inside the 19 tables are NOT
covered** — no ANCHOR-CELL dump exists (same limitation as doc2).
The POM decision data covers body paragraphs only (468 body-level
paragraphs; 479 dump chunks = 468 + 11 continuation pieces). The
results chapters' tables (4.1–4.13) are unmeasured.

### 5.2 (a) Phase model: CONFIRMED on the third document

| test | POM | SM | doc2 |
|---|---|---|---|
| chunk first lines (phase(word_first) vs grid_phase(v)) | **312/313 = 99.68%** | 269/269 | 336/337 |
| matched-body Word baselines | **863/864 = 99.88%** | 1041/1041 | 846/846 |
| pure phase test (grid_phase(word_first)) | **312/313 = 99.68%** | — | — |
| 2D (origin, T) scan, Word body baselines | **(83.5, 167.5) joint-top: 1257/1264 = 99.45%** | — | 1332/1394 = 95.55% |

The SAME (83.5, 167.5) fits POM — no different pair is needed. The
single miss in every test is the same line: p5 blk27
`Table of Contents:` at Word y = 82.8, just below the origin 83.5
(word phase 0.0 vs predicted 0.02 — a boundary case at the very top
of the page). Phase histogram from Word's own baselines:
{0.00: 7, 0.02: 439, 0.05: 412, 0.07: 316, 0.10: 90} — the same four
phases as SM/doc2.

### 5.3 (b) keepNext ceilings: the doc2-only rule is REFUTED

Candidates `bold & keepNext & la=0 & k==1` on POM: **4** — the first
question of each appendix page (Q4 p45, Q9 p46, Q13 p47, Q18 p48),
all bold 18.513, vp 0.0237, dec +0. **TP = 0, FP = 4: all four are
FLOORS (n′ = −1), not ceilings.** The doc2 observation (TP=3 FP=0)
does not generalise; it was a doc2 artefact (or a rule needing more
conditions than the signature carries). Broader inventory:
`bold & keepNext & k==1` (any la): 19 lines, n′ {0: 10, −1: 5,
+1: 4} — no clean rule there either. POM has 110/313 chunks with
keepNext=True (the questionnaire items), keepLines 0, widowControl 0.

### 5.4 (c) v3.1b per-line exactness on POM: FAILS

Dec distribution (chunks): {−2: 119, 0: 84, −3: 71, −1: 22, +1: 14,
−4: 3}. Per-line n: {−2: 576, −3: 130, 0: 106, −1: 95, +1: 18,
−4: 3}. Most lines sit 2–3 grid steps above WC's floor — that is
the anchor offset (§5.5), not a decision. Absolute v3.1b (which
predicts n ∈ {−1, 0, +1}) scores **20/615 = 3.3%** — meaningless as
a decision test. The honest test is RELATIVE: n′ = n − dec (the
line's step relative to its own chunk's first line; v3.1 predicts the
delta from the chunk's first line):

| test (non-first, 615 lines) | POM | SM | doc2 |
|---|---|---|---|
| v3.1b absolute | 20/615 = 3.3% | 806/813 | 517/546 |
| **v3.1b relative (n′)** | **258/615 = 42.0%** | — | — |
| no-decision baseline (predict 0 for every line) | **386/615 = 62.8%** | — | — |

v3.1b is WORSE than doing nothing on POM. n′ distribution:
{0: 386, −1: 76, +1: 153}. Two failure modes, both systematic:

* **G5 fires false ceilings** on high-vp TNR lines (vp 0.11–0.16,
  e.g. blk58/59/60/61 k1–k4, true n′ = 0). On SM/doc2, vp > 0.095
  marks a ceiling; on POM's TNR 14 it marks nothing.
* **43 missed relative ceilings** (true n′ = +1, v3.1b = 0), mostly
  k1 with vp 0.05–0.09 — BELOW G5's 0.095 threshold (e.g. blk22/24/26
  k1/k5/k8, blk124/130 k1/k5/k8).

Cause: on POM the per-line n′ is driven by the **pitch mismatch**
(WC 18.513 vs Word's effective 18.48, i.e. +0.033/line drift) and the
phase jumps, not by vmod/vp/φ. Within a long chunk the dys run e.g.
blk121 [0.249, 0.283, 0.286, 0.199, 0.233, 0.266, 0.42] — rising
0.033/line, then dropping at a phase jump, then rising again. n′
oscillates 0/+1 with the phase cycle; it is a deterministic function
of (dy0, k, phase), and the v3.1 features are the wrong variables
for this document. r61 per-chunk (predict dec for every line):
699/928 = 75.3% (SM 57.8%) — inflated by the anchor offset, since
dec = −2/−3 matches most lines' n.

### 5.5 (d)+(e) First lines and the anchor: the POM bottleneck

* r61 first-line Tm-exactness (|dy0| ≤ 0.005): **4/313 = 1.3%**
  (SM 114/275 = 41.5%; doc2 105/337 = 31.2%). Honest v3.1b total
  with r61 first lines: 24/928 = 2.6% — dominated by anchor error.
* Anchor populations: exact (|dy0| ≤ 0.06) **59** chunks; offset
  **254**. Offset dy0: median **+0.315**, range 0.061–0.504 (WC's
  first baseline sits below Word's).
* **The offset is a bold/regular split.** dy0 median by group:
  regular 18.513 → **+0.330** (n=202); bold 18.513 → **+0.064**
  (n=76); bold 21.158 → **+0.037** (n=21); bold 23.803 → +0.036
  (n=1); regular 15.869 → +0.225 (n=13). Cross-tab: bold chunks
  anchor exactly 56/98 (57%); non-bold only 3/215 (1.4%). No split
  on at_top (exact 8/59 at top vs offset 27/254), space_before
  (3 vs 5), keepNext, lines_above==0, is_continuation, or
  first-chunk-on-page (15/59 vs 32/254).
* **The offset is in y, not in the line metrics.** The dump's asc
  and desc are IDENTICAL for bold and regular at the same pitch
  (18.513: asc 13.070, desc 3.028 for both) — so v = y + asc
  differs only through y, the accumulated vertical position.
  Consistent mechanism: WC's LTR pitch is the natural font pitch
  (18.513), Word's effective pitch is 18.48 (phase-grid-snapped);
  the 0.033/line difference accumulates within and across
  paragraphs and is bounded by the phase jumps at ~0.30 — matching
  the observed offset median 0.315 and range 0.06–0.50. Bold
  headings (1–2 lines) accumulate ~0.03–0.06 and anchor ~exact;
  regular body paragraphs accumulate up to ~0.5.
* dec = +1 chunks (14): all bold headings/captions — chapter
  dividers (Chapter One/Two/Three/Four, Conclusion, Appendices),
  section headings (2.7, 3.5, 3.11, 4.6), table captions (4.2,
  4.10, 4.13), and one questionnaire item (Q3). Word places these
  one grid step above WC's anchor — the same bold-first-line family
  as SM's +0.12 bold offset (Round 34), here a full step for
  headings only. 14/313 — noted, not a ship candidate.
* **+2 first-line chunks on POM: 0.** The +2 phenomenon does not
  reproduce on this Latin document.

### 5.6 What POM changes and what it does not

POM changes the priority, not the SM/doc2 conclusions. The phase
model is now confirmed on three documents with the same (83.5,
167.5) — it is a property of Word's layout, not of the thesis. The
keepNext-ceiling rule is dead as stated. v3.1 does not transfer to
TNR 14 — but that is expected once the anchor is understood: v3.1
was fitted on documents whose anchors are phase-snapped (SM/doc2,
RTL `baseline_shift`), while POM's LTR anchors carry a 0.06–0.50
accumulated offset that no per-line rule can correct. The next
engine work, if any, belongs at the ANCHOR: whether WC's LTR pitch
should be Word's effective pitch (18.48 for TNR 14 single-spaced)
or whether LTR first baselines should snap to the phase grid the
way RTL ones already do — validated against SM/doc2 (RTL anchors
must not move) and the SSIM ship rule. Nothing in §1/§3 changes:
"G5 AND NOT bold" stays banked as v3.1b, no 26.602 rule, no +2
separator.

## 6. Ship decision, blockers, what remains

**Ship decision: nothing ships.** Measurement-only round, no engine
change (r61 stands: SSIM mean 0.9821 @150 / 0.9829 @300, 100 pp,
0 pages regressed). The three candidate rules from this round are
all closed: v3.1b banked (not shippable alone — needs the per-line
layer and the blk174/blk192 gate), the 26.602 rule refuted (no
separator; forced-DROP worse than baseline), the keepNext-ceiling
rule refuted on the third document, the +2 separator non-existent.
The anchor-dump instrument was fixed twice this round (physical
page; empty-paragraph filter) and REVERTED before commit
(`git diff` empty — verified; see below).

**Blockers / out of scope this round:**

* probe34/probe40 Word runs: approved by the user 2026-12-06
  ~09:30 («انا موافق») and running under a separate coordinator in
  the Win7 VM — NOT touched here (host-side only; this round booted
  nothing and attempted no guest script, download, or driver
  invocation; the VM is up under that coordinator's work). The
  probe34 (26.6 last-line drift: real Word behaviour vs alignment
  artefact) and probe40 (keepNext ceilings) questions therefore
  remain open until that work reports.
* Save round-trip (Phase 15) still unproven.
* Table-cell lines unmeasured on ALL THREE documents (POM alone:
  569 cell paragraphs) — needs an ANCHOR-CELL dump; the body-only
  dump is the standing limitation.

**What remains (next steps, in priority order):**

1. **LTR anchor work (new, from POM §5.5).** Close the +0.315
   median LTR anchor offset: test whether snapping LTR first
   baselines to the phase grid (the RTL `baseline_shift` mechanism
   applied to LTR) or correcting WC's TNR 14 pitch to Word's
   effective 18.48 removes the offset without moving SM/doc2's
   (already-snapped) RTL anchors and without SSIM regressions.
   This is the single largest remaining error source on POM
   (254/313 chunks) and the reason v3.1 cannot transfer there.
2. **The 4 missed SM ceilings** (blk5 k2 p1, blk174 k1 p71,
   blk192 k1 p78, blk279 k1 p95) — still inseparable on every
   feature set tried; doc2's blk117/137 k1 likewise. Any per-line
   package must fix blk174 AND blk192 with 0 regressions (standing
   ship gate for this line of work).
3. **26.602 last-line drift** (doc2 blk107/110/127/144/147:
   last-line dy +0.19..+0.24) — needs the probe34 Word run to
   decide real behaviour vs alignment artefact.
4. **+2 first-line headings** — 16 cases, no separator on any
   feature set; mechanism outside the current features. Needs a
   new idea, not more pairs.
5. **Command Center 2026-12-04 daily log-confirmation** — still
   outstanding, held per the no-report-between-rounds order; send
   it when 100% is reached or the user asks.

**Round hygiene (verified at commit):** engine files unchanged
(flow.rs reverted, `git diff` empty); reference md5s unchanged
(SM docx/PDF, doc2 docx/PDF, POM docx/PDF — see header); no
scratch files committed (§35 — scripts staged under
`fixes-round47/scripts/` per the Round 46 convention); no push to
GitHub (parent handles pushes); this round booted nothing and
attempted no guest work (the VM is up under the separate
probe34/probe40 coordinator).
