# Round 68 — line-2 drops re-derived from exact r68 inputs: conjunction REFUTED on the error target; p12 CEIL re-check negative — ENGINE STAYS r68 (measurement-only)

Engine r68 → r68. No engine change, no fix shipped, no release build run
(debug build only, for the temporary anchor dump, reverted before commit).
Two re-derivations from the CURRENT r68 engine with exact 6-decimal
anchor-dump inputs, both negative:

1. **The 6 dropped line-2s (pp87–89): still exactly 6, but the banked
   conjunction (n_lines==3 AND vp<0.055) is REFUTED as a fix.** Scored on
   the ERROR target (engine step minus Word step), doc2 has ZERO lines where
   the engine sits one step above Word — and the conjunction fires on 4
   doc2 lines where the engine is ALREADY one step BELOW Word (it
   over-drops them). Implementing it would push those 4 lines from −1 to
   −2. The 19 "relative drops" on doc2 are not line-2 errors at all: they
   are Word CEILing line 1 (+1) and returning to the floor, with both
   engines advancing identically thereafter (Word line pitch 30.48 =
   engine's, exact Tm residuals 0.0). The new-separator hunt found no
   clean separator either: every feature that keeps TP=6 on SM fires on
   doc2 (1–4 lines, 0 of them error+1), and every feature that fires on
   zero doc2 lines catches only 3/6 drops.
2. **p12 CEIL re-check: negative.** The 5 TOC CEIL rows reproduce exactly
   from the fresh dump (tbl25 r16/r20/r21/r37/r41); no NEW feature
   separates them from the 57 non-CEIL TOC rows — section-start TP 4 /
   FP 14, page-number value-set TP 5 / FP 1 (tbl25 r38 shares pgnum 80
   with CEIL r37 and floors — even pure value-fitting fails), prev-row
   CEIL TP 1 / FP 3, line count constant, row height TP 1 / FP 4.
   blk35's own p12 features are likewise inseparable. Do NOT implement a
   fitted CEIL branch.

## 1. (a) jc=both probe readout — SKIPPED: no Word run has been done

No `probe64both-word.pdf` exists anywhere in the workspace (workspace-wide
`find -iname "*probe64both*"` returns only `probe64both.docx`,
`probe64both-wc.pdf`, `probe64both-wc-predictions.json` in
`~/workspace/r64-scratch/`). The readout confirms it cleanly:

```
$ python3 r64b_readout.py
Word PDF not found: /home/hatch/workspace/r64-scratch/probe64both-word.pdf
No Word run has been done yet — the probe needs a separate coordinator with
the user's fresh plain-words confirmation.
exit=2
```

So part (a) is skipped, exactly as the task specifies: the probe is still
awaiting its Word run. No matrix verdict (M1–M8) can be read, no per-space
stretch measured. The probe artefacts are unchanged from Round 64.

## 2. (b)(i) Line-2 drops re-derived from the CURRENT r68 engine

### 2a. Fresh anchor dumps (temporary, env-gated, reverted)

The Round 62 dump instrumentation was re-applied to the current
`table_flow.rs` `place()` closure ONLY (the r62 copy lacks the r64/r65/r66/
r67 changes, so it was not copied whole — the dump block was edited in;
`git diff` against the r62 copy confirms only the dump lines differ from
the current file plus the known r64–r67 rules). Debug build
(`cargo build -p wordcraft-cli`, 1m 40s), renders with
`WORDCRAFT_ANCHOR_DUMP=1`, dump code reverted with `git checkout` before
any analysis (`git status --short crates/` clean afterwards):

| document | dump lines | render | md5 |
|---|---|---|---|
| SM | 1096 | 100 pp | `8a88b64936fab55df1294d2c7207666b` — byte-identical to the r68 release render |
| doc2 | 996 | 105 pp | `5d03d5086fc90c20c0cb377ca5b1c8e0` — byte-identical to the r68 release render |
| POM | 571 | 48 pp | `1b424195e359937d6a17963c147b478b` — byte-identical to the r68 release render |

Validation of the SM dump: `diff` against `sm-dump62.log` shows **0
ANCHOR-CELL differences** (only the `wrote …` trailer line differs) — the
r68 engine's SM cell features are EXACTLY the r62 ones. The doc2 dump
differs from the R51 log on all lines, as expected: the R51 dump is the
stale Noto dump (different pitch/asc values), the r68 dump carries real
Simplified Arabic values. POM: 571 lines = R58's 571 cells.

The SM cell table rebuilt from the r68 dump (`r68a_build.py`,
`sm-cells68.json`, 548 cells) vs R58's `all-cells-r62.json` (488 cells):
**0 field diffs on all 488 shared keys** in every field the line-2
analysis uses (v, pitch, shift, wc_first, vmod, tm_diff, tm_dec — tm_dec
counts identical: FLOOR 226, CEIL 5, OTHER 248, UNMATCHED 9). The 60
extra cells are the LTR col-0 TOC page-number cells the old RTL-gated
table missed (tbl25 rows 2–41, tbl27 rows 2–14, tbl29 rows 2–7, all
1-line, so they do not enter the k=1 population). The only other diffs
are 129 `lines[][2]` per-line asc values: the R50 dump emitted the first
line's asc flat for every line (12.976562), the r58/r62/r68 dump emits
each line's own `baseline − top` (line 2: 13.006470) — a dump-version
difference in a field the analysis never reads (`r58a` uses only
`lines[k][0]`, the top offset, which is identical). One `la` diff
(tbl25 r23 c1: 22 vs 21) because the new table counts the 60 LTR cells
in "lines above" — irrelevant to the drop population.

### 2b. The 6 drops are still exactly 6 (r68a re-run of r58a)

`r68a_line2drop.py` (r58a with WC = the new dump render and cells =
`sm-cells68.json`): 149 non-first cell lines, 0 missing Tm; WC Tm
residual vs `wc_first + k·21.00` max 0.030 (1/279 > 0.02); origin
sensitivity 0 lines; phase-step distribution {0: 121, 1: 22, −1: 6}.

- **k=1 DROPS, phase-scale n=−1: 6; r62-relative dy_step=+0.12: 6;
  agreement 6.** All 3-line col-1 item-text cells in tbl234 r2/r3 (p87),
  tbl237 r2/r3 (p88), tbl240 r2/r3 (p89); dy2 = −0.120 exactly; r2 cells
  vp 0.0387 / vmod02 0.019 / la 2, r3 cells vp 0.0490 / vmod02 0.029 /
  la 5; pitch 20.970, valign center, bands True. No other k=1 drops.
- v3.1: TP 6 / FP 109 on k=1 (116 on all 149 non-first); non-tab variant
  TP 6 / FP 12; full-rule exact 11/149 — identical to R58.
- Per-line layer projection: MOVE 138/149, fix 6, **132 new regressions**
  (p86 26/0/26, p87–89 37/2/35 each, p93 1/0/1) — identical to R58.

**Correction to R58's report text:** the conjunction's "FP 1" lives on a
**k=2 line**, not a k=1 line — tbl231 r3 c1 k=2 (vp 0.0490 < 0.055,
n=0, floors). On k=1 lines the conjunction is TP 6 / FP 0 on SM
(verified in both `cell_lines58.json` and `cell_lines68.json`). On ALL
non-first lines of 3-line cells it is TP 6 / FP 1. The distinction
matters for implementation: a rule scoped to line 2 only is 0-FP on SM;
a per-line rule is not.

### 2c. The ERROR target — what "drop" means, and why doc2 reframes it

R58/R59 scored the conjunction on the RELATIVE target (n₁ = n₀ − 1).
That target conflates two different things: a line-2 error (line 1
matches, line 2 is one step low) and a line-1 CEIL (line 1 is one step
high, line 2 returns to the floor). The decision-relevant target is the
ERROR target: eng − n on each line, where eng/n are the engine's and
Word's phase-scale steps. A DROP rule moves a line down 0.12, so it may
fire only where eng − n = +1 (engine one step above Word); firing where
eng − n ≤ 0 makes that line worse.

SM on the error target (k=1, 130 lines): **+1: exactly the 6 drops;
−1: 6** (tbl25 r23 c1, an engine over-drop with eng=−1 vs n=0, and
tbl231 r5 c2–c6, missed CEILs with eng=0 vs n=1); 0: 118. On k=2:
**+1: 3** — the r2 cells' line 3 (Word n=0, eng=1); r3 cells' line 3 is
exact (Word n=1, eng=1). So the 6 drops split into two sub-patterns:
r2 cells drop line 2 AND stay low on line 3 (engine +0.12 on both), r3
cells drop line 2 and recover on line 3 (engine exact there). A
"shift-only-line-2" fix would leave the r2 line-3 error; a "shift
lines 2+" fix would break the r3 line 3. The drop has no single clean
mechanism even within the 6.

### 2d. doc2 re-enumeration with exact r68 inputs — the conjunction is REFUTED

`r68b_doc2.py` (r59b with the fresh dump + r68 render + rebuilt
WC→Word page map by text overlap; Likert pages map consistently,
WC p82→Word p84, p85→87, p86→88, p88→90, p91→93, matching the known
−2 front-matter offset) and `r68c_steps.py` (per-line phase steps +
engine errors for doc2 and POM):

- doc2 3-line center k=1 lines: **13** (was 12 in R59 — the fresh SA
  dump finds one more; pitch 30.502 throughout).
- On the RELATIVE target: conjunction TP 4 / FP 0 / **FN 2**. The 4 TPs
  (tbl318 r2/r6, tbl321 r2, tbl324 r2, all vp 0.0205) drop; the 2 FNs
  (tbl315 r3 vp 0.0584, r4 vp 0.0742) drop ABOVE the 0.055 gate.
  Dropped vp spans 0.0205–0.0742, floored vp starts at 0.1120 — so on
  doc2 alone any threshold in (0.0742, 0.1120) separates, while on the
  thesis the separation needs a threshold in (0.0490, 0.0593). The
  intersection is EMPTY: **no single vp threshold separates both
  documents.**
- On the ERROR target: doc2 k=1 errors are **{0: 20, −1: 45, −2: 10} —
  ZERO lines with error +1.** There is nothing for a DROP rule to fix
  on doc2. The 4 conjunction-firing cells have **err −1** (Word n=0,
  eng=−1 — the engine ALREADY drops line 2 below the floor while Word
  floors it); the 2 FN cells have err 0. **Conjunction vs the error
  target on doc2: TP 0 / FP 4 on k=1 (FP 8 on all non-first lines).**
  Implementing it would push those 4 lines from −1 to −2.
- **Why: the 19 doc2 "relative drops" are first-line CEILs.** On the
  doc2 Likert cells Word's line 1 is at n₀=+1 (CEILed) and line 2
  returns to the floor (n₁=0); the engine floors line 1 (eng₀=0) and
  follows. Both engines then advance by the SAME pitch: tbl318 r2 c1
  verified by hand — Word 172.58 → 203.06 = 30.48, engine 172.46 →
  202.94 = 30.48, WC Tm residuals exactly 0.0 on all three check cells.
  The engine's line-2 error on doc2 is the MISSED line-1 CEIL
  propagating, not a line-2 drop. (The dump-vs-carve cross-check
  "2330/2330 mismatches" is the stale-Noto carve file, expected, not a
  problem.)
- **The 2-line minimal-pair control FAILS on doc2.** R59's "the
  n_lines==3 clause is load-bearing" rested on one control cell
  (tbl324 r3 c5, vp 0.0372, FLOOR) from the stale Noto dump. With exact
  r68 inputs, 2-line center cells DO drop relatively on doc2: 3/5 at
  vp 0.0315 (tbl318 r6 c5, tbl321 r2 c5, tbl324 r2 c5 — all
  'أوافق بشدة', n₀=1 → n₁=0) vs 2/5 flooring at vp 0.0425 (tbl315 r2
  c5, tbl321 r6 c5, n₀=0 → n₁=0). The n_lines==3 clause is not the
  separator on doc2 — and on the error target those 2-line "drops" are
  again line-1 CEILs (err −1 or 0), not fixable drops.
- POM on the error target: k=1 errors {+2: 41, 0: 8, +1: 7} — but the
  phase scale is INVALID for POM's LTR cells (R58/R60: median Word−WC
  −0.217, the LTR anchor offset misread through the grid), so these are
  not drops; POM has 0 center 3-line cells and contributes nothing to
  the conjunction question, as in R59.

### 2e. New-separator hunt (r68d_sep.py) — no clean separator

Feature table for the 19 SM 3-line col-1 k=1 lines (full table in
`r68d_sep.out`): drops at rows 2/3 of tbl234/237/240 (vp 0.0387/0.0490,
vp₂ 0.1288/0.1391), floors at rows 3–6 of tbl231 (vp 0.0789–0.1097) and
rows 4–6 of tbl234/237/240 (vp 0.0593–0.0798, vp₂ 0.1494–0.1699).

| candidate rule | SM k=1 (130), error+1 target | doc2 k=1 (82) fires | POM k=1 fires |
|---|---|---|---|
| conj (3-line, vp<0.055) | TP 6 FP 0 FN 0 | **4** (all err −1) | 2 |
| conj + first-two-data-rows | TP 6 FP 0 FN 0 | **3** (all err −1) | 0 |
| conj + not-last-row | TP 6 FP 0 FN 0 | **4** | 2 |
| vp₂ ∈ [0.12, 0.145) + 3-line | TP 6 FP 0 FN 0 | **1** (tbl318 r5, err −2) | 1 |
| vp₂ ∈ [0.12, 0.145) (any n_lines) | TP 6 FP 0 FN 0 | **1** | 4 |
| conj + row even | TP 3 FP 0 FN 3 | 4 | 1 |
| conj + row odd | TP 3 FP 0 FN 3 | 0 | 1 |
| conj + prev row dropped (err+1) | TP 3 FP 0 FN 3 | 0 | 0* |
| conj + prev row is header (row==2) | TP 3 FP 0 FN 3 | 3 | 0 |
| conj + sib0 floors (n₀==0) | TP 0 FP 0 FN 6 | 0* | 0* |
| conj + sib0 ceils (n₀==1) | TP 0 FP 0 FN 6 | 0* | 0* |

\* POM/doc2 firing counts for the prev-row and sib0 rules were computed
with those features as None (not computed for doc2/POM) — but the doc2
zeros are still true: doc2 has no err+1 line at all, so no previous row
can satisfy "prev row dropped", and the SM TP is 0 or 3 regardless, so
these rules are rejected on SM incompleteness alone. POM counts are
firing counts only (phase invalid there).

What the hunt found, per feature:

- **Row parity (A):** drops split 3 even (r2) / 3 odd (r3) — useless.
- **Row position (B):** drops ARE the first two data rows (r2, r3),
  but so are the tbl231 r2/r3 floors; adding it to the conjunction
  keeps SM 6/0 yet still fires on 3 doc2 lines (tbl318/321/324 r2, all
  err −1). Not clean.
- **Preceding row's step (C):** "prev row dropped" catches only the r3
  drops (3/6) — the r2 drops follow the header row, which has no k=1
  line. A propagation rule with no seed. TP 3 / FN 3.
- **Col-0 sibling (D):** NEW data — sib0_n0 = −1 for rows 2, 3 AND 4
  of tbl234/237/240 (the row-number digit cell's first line sits one
  step below the phase floor there), 0 for rows 5–6 and all of tbl231.
  It does NOT separate: r4 shares −1 with the drops and floors. It is
  a phase proxy (the digit cell's first baseline tracks the row's
  phase position as rows advance 65.41 pt ≈ +0.01 phase/row), not a
  mechanism. Combined with vp<0.055 it is identical to the conjunction
  on SM.
- **Table pitch family (E):** constant (20.970 on all SM Likert cells;
  30.502 on doc2) — no separation within SM.
- **Last row vs mid-table (F):** drops are mid-table (r2, r3 of 6-row
  tables), but so are the r4/r5 floors; the last-row cells (r6) floor.
  Not a separator alone; with the conjunction it is identical to the
  conjunction on SM and still fires on 4 doc2 lines.
- **Line-3 vp, vp₂ (G, look-ahead inside the cell):** the vp₂ band
  [0.12, 0.145) is TP 6 / FP 0 on SM k=1 — but the margin is 0.0044
  (nearest floor vp₂ 0.1494, tbl234 r4), it has no mechanism (why would
  line 3's phase position decide line 2's drop?), and it fires on doc2
  tbl318 r5 c1 (vp₂ 0.1340, err −2 — the engine is already TWO steps
  below Word there). REFUTED, same class as the R57 carve-out.
- **Row height vs neighbours (H):** all Likert rows are 65.41 pt
  (65.91 for last rows) — constant, no separation.

**Decision table verdict: NO candidate is clean on all three
documents.** The conjunction is refuted on the error target (doc2: 4
FPs, all regressions); the vp₂ band is refuted (doc2: 1 FP, err −2);
everything else either misses drops (TP ≤ 3) or fires on doc2. **STOP —
do NOT implement any line-2 drop rule this round.** The conjunction
stays banked, now with its doc2 refutation recorded: its 4 doc2 "TPs"
on the relative target are cells the engine already over-drops.

Durable lessons added: (1) score DROP rules on the ERROR target
(eng − n), never on the relative target (n₁ = n₀ − 1) — on doc2 the
relative target is entirely first-line CEILs. (2) R59's "n_lines==3 is
load-bearing" was a stale-dump artifact: with exact SA inputs, doc2
2-line cells drop relatively too. (3) A drop rule must also state what
happens to the FOLLOWING line: the 6 SM drops split into r2 cells
(drop persists to line 3, err +1 there too) and r3 cells (drop recovers
on line 3, err 0) — no single shift scope fixes both.

## 3. p12 CEIL re-check — negative (r68e_p12.py)

Step 1 yielded nothing shippable, so step 2 ran. The TOC population
rebuilt from the fresh dump (`toc_rows68.json`, 62 rows: tbl25 41,
tbl27 14, tbl29 7; Word Tm at 0.30 tolerance, R57's recovery):

- **The 5 CEIL rows reproduce exactly: tbl25 r16, r20, r21, r37, r41**
  (dec₀ = dec₁ = +1 on both cols; vmod_ph 0.078–0.109; pgnum 6, 13, 13,
  80, 83; all 1-line, row_h 25.47 except r41 25.97 as the last row).
  Non-CEIL rows: 57. (The task brief's "66 non-CEIL TOC rows" does not
  match the measured population — 62 rows total, 57 non-CEIL; the count
  is recorded as measured, not as briefed.)
- dec₁ distribution over all 62 rows: {0: 52, −1: 5, +1: 5}; dec₀
  identical; 0 unmatched at 0.30 tolerance.

NEW features tested (task 2(i)):

| feature / rule | TP | FP | FN |
|---|---|---|---|
| section-start (text begins الفصل/المبحث/المقدمة/النتائج/الخاتمة/…) | 4 | 14 | 1 |
| page-number value-set {6, 13, 80, 83} (fitted) | 5 | **1** | 0 |
| preceding row CEILs | 1 | 3 | 4 |
| multi-line cell (n_lines > 1) | 0 | 1 | 5 |
| row_h differs from prev row | 1 | 4 | 4 |
| tbl25 AND vmod ≥ 0.05 (R57 rule, full 62-row population) | 5 | 16 | 0 |
| tbl25 AND vmod ≥ 0.05 AND section-start | 4 | 5 | 1 |

- **Page-number value:** CEIL pgnums [6, 13, 13, 80, 83]; non-CEIL
  range (1, 82) overlaps fully. Even the fitted value-set FAILS:
  tbl25 r38 shares pgnum 80 with CEIL r37 and floors (dec 0). The
  value is not the separator — r37 ('النتائج', pgnum 80) ceils and r38
  (pgnum 80) does not.
- **Section boundary:** 4/5 CEIL rows are section starts, but 14
  non-CEIL rows are too (r7, r8, r9, r22, r23, r24, r31–r36, r38, r39).
  r16 ('6-1 منهجية البحث', a numbered sub-item) ceils without being a
  section start. Not a separator.
- **Preceding row's dec:** only r21 follows a CEIL row (r20); the
  other 4 follow floors. The 3 FPs are the successors of CEIL rows
  (r17, r22, r38). Not a separator.
- **Line count:** 61/62 rows are 1-line (one 2-line row, r23, row_h
  46.44). Constant — no separation.
- **Row height vs neighbours:** CEIL rows are all 25.47 (r41 25.97 as
  the last row, +0.5 — shared with non-CEIL last rows tbl27 r14 and
  tbl29 r7, also +0.5). No separation.

blk35 itself ("1-1 تمهيد:", p12, bold 39.902, vmod 0.0373, 1 line,
lines_above 1) against the other p12 first lines (blk34 dec 0, blk36
dec 0, blk37/38/39 dec +1): prev-block dec==+1 → TP 2 / FP 1 (blk36)
FN 2; n_lines==1 → TP 1 / FP 1 (blk34) FN 3; lines_above==1 → TP 1
(blk35 only) / FP 0 / FN 3 — and globally lines_above==1 has dec
{0: 15, 1: 5, −1: 2}, so it is not a separator either; not-centered →
TP 4 / FP 1 (blk36) FN 0 on p12, but globally most flooring first
lines are also not centered. Nothing separates blk35.

**Banked curiosity (NOT shipped):** (lines_above==1 AND bold AND pitch
39.902) fires on exactly 4 first lines, all dec=+1 — blk35 (p12),
blk52 (p15), blk76 (p18), blk108 (p25). But bold+39.902 overall is
67 first lines at dec {0: 32, 1: 35} (no separation), la==0
bold+39.902 includes a dec=+1 (blk107, p25), and the triple catches
only 1 of p12's 4 CEIL paragraphs. A 3-feature conjunction fitted to
n=4 with no mechanism — same class as the R54 30.592 lead and the R57
carve-out. Recorded, not adopted.

**Step 2 verdict: negative result. Do NOT implement a fitted CEIL
branch.** R57's conclusion stands, now re-verified on exact r68 inputs
with five additional features tested.

## 4. Implementation — none (measurement-only)

No engine file was changed. The only code touched was the temporary
anchor dump (added, measured, fully reverted — `git checkout` — before
any analysis; the final tree contains no dump code). No §29 test (no
fix), no `cargo fmt`/`clippy`/`test` run needed for an unmodified tree
(the debug build compiled cleanly with the dump in place). No release
build run — nothing ships, so no release binary was produced; the
on-disk release binary remains the true r68 binary (md5
`a42bdec44c1e0a1a90f9dad537e2a7d8`, verified unchanged).

**SSIM: unchanged by construction.** No engine change, and the debug
renders are byte-identical to the r68 release renders (SM
`8a88b649…`, doc2 `5d03d508…`, POM `1b424195…`), so no SSIM
re-measurement was run — same practice as Rounds 59–61. Overall SSIM
stands at **0.9822 @150 dpi / 0.9829 @300 dpi**, mean; min 0.9632
(p91); SM 100 pp; 0 pages regressed; 0 new drift. Target pages
unchanged: p91 0.9632, p87 0.9735, p88 0.9740, p89 0.9756, p12 0.9723,
p78 0.9848, p95 0.9809 (@150 dpi).

## 5. Doc2 re-measurement (unchanged from r68)

Verified via the debug render, byte-identical to the r68 release
render: **105 pp** (Word 107), md5
`5d03d5086fc90c20c0cb377ca5b1c8e0`, Simplified Arabic + Bold embedded,
no Noto. Pagination accounting unchanged from R67 (CLOSED EXACTLY,
−2 = front matter −2: tbl42 spill +1, tbl44 second page +1; pre-Likert
0; Likert 0 — all 4 Likert tables match Word's shape exactly; post-
Likert 0). POM unchanged: 48 pp, md5 `1b424195…`.

## 6. Root causes per page (unchanged — renders byte-identical)

- p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font
  residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no
  layout fix).
- p87 (0.9735) / p88 (0.9740) / p89 (0.9756) — the 6 dropped line-2s;
  the conjunction that would fix them is now REFUTED on the error
  target (doc2: 4 regressions), and no new separator exists. Residual
  is center-cell placement at vmod ~0.09–0.12 + number pitch.
- p12 (0.9723) — dec=+1 CEILs; blk35 unreachable, and the re-check
  with five new features finds no separator for the 5 TOC CEIL rows
  either.
- p78 (0.9848) — blk191 inseparable R1 FP.
- p95 (0.9809) — blk272 lost true DROP.

## 7. What remains / next step

- doc2: WC **105 pp vs Word 107 pp** — the whole remaining gap is
  still the front matter (tbl42 spill +1, tbl44 second page +1), both
  needing the jc=both wrap mechanism. The probe
  (`probe64both.docx`, md5 `d55863dc…`) **still awaits its Word run**
  via a separate coordinator with the user's fresh plain-words
  confirmation — no matrix verdict M1–M8, no per-space stretch.
- The line-2 drop question is now CLOSED as a fixable item on current
  evidence: the 6 SM drops have no clean separator, and the mechanism
  is split (r2 cells keep the drop on line 3, r3 cells recover). Any
  future attempt must start from the ERROR target and explain the
  r2/r3 split, not from the relative-drop target.
- The p12 CEIL question is likewise closed on current evidence: five
  new features tested, none separates; the only 0-FP pattern found is
  a 4-point fit with no mechanism (banked).
- Banked, unchanged: R59 refined LTR candidate (684/869 = 78.7%),
  [0.037,0.038] carve-out, R54 30.592 lead, R59 V2b, the rejected
  chain-fit formulation for `defer_kept`, and now: the line-2-drop
  conjunction (REFUTED on the error target — do not re-try as a DROP
  rule), the vp₂ band [0.12, 0.145) (REFUTED by doc2 tbl318 r5), and
  the (lines_above==1 AND bold AND pitch 39.902) triple (n=4 fit, no
  mechanism).

## 8. Host incident

A host replacement wiped pip packages at round start (PyMuPDF and
scikit-image both missing — `import fitz` / `import skimage` failed).
Reinstalled with pip (`--break-system-packages`): PyMuPDF +
scikit-image 0.26.0, import verified. Fonts survived this round (SA 2,
Carlito 4, TNR 4, Arial 4 at start and end — verified; no reinstall
needed). No measurement used a contaminated render: the first check of
the round was the font list, and all renders were verified byte-
identical to the r68 release renders before any number was taken from
them. VM never touched (`pgrep` empty at start and end; VM confirmed
down). Reference md5s unchanged at round end (SM docx 99c2d9b9…, SM
Word PDF bc2d013b…, doc2 docx 50d2bb09…, doc2 Word PDF fad9e569…, POM
docx e7a5bbfa…, POM Word PDF 9b034af0…).

## Scratch

`~/workspace/r68-scratch/` (NOT committed, per §35): dumps
`sm/doc2/pom-dump68.log`, dump renders `sm/doc2/pom-r68-dump.pdf`,
build+compare `r68a_build.py` (+ `r68a_build.out`, `sm-cells68.json`),
line-2 re-run `r68a_line2drop.py` (+ `r68a_line2drop.out`,
`cell_lines68.json`), doc2 conjunction `r68b_doc2.py` (+ `r68b_doc2.out`,
`doc2_lines68.json`, `doc2_pagemap68.json`), per-line steps
`r68c_steps.py` (+ `r68c_steps.out`, `doc2_lines68.json`,
`pom_lines68.json`, `pom_pagemap68.json`), separator hunt
`r68d_sep.py` (+ `r68d_sep.out`, `sm_k1_features68.json`), p12 CEIL
re-check `r68e_p12.py` (+ `r68e_p12.out`, `toc_rows68.json`).
