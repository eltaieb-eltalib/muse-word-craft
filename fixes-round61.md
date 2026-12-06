# Round 61: doc2 row-pitch drift (Noto substitution — stale R51 dump); Word PDF digit scrambling maps per (document, font); R59 V2b re-score on deduped POM cells — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no fix shipped, no
release build run.** The step-4 gate (implement ONLY if step 1 yields a
clean row-pitch mechanism — a single pitch correction explaining the drift
on all affected tables with 0 new decision-level regressions) is NOT met,
because step 1's mechanism is not an engine defect at all: the ~0.80
pt/line Word-vs-WC row-pitch drift is a **stale-dump artifact** — the R51
doc2 dump/render was built while Simplified Arabic was absent from the
host, so the engine substituted **Noto Naskh Arabic** (upm 1000, hhea
1069/−634) for every Arabic run in doc2, and Noto's line height
(1.703 em) exceeds SA's (1.658 em) by exactly the observed deficit.
With real SA metrics the Word pitch is predicted to mean +0.022 pt
(max 0.168) on 74 pairs — there is no pitch correction to implement.
A genuine engine bug WAS found during the mechanism hunt (the `szCs`
fallback: 381 doc2 Arabic runs render at 11 pt in WC vs 16 pt in
Word), but it is a size-resolution bug, not a pitch correction, and it
is banked with its exact site and fix sketch for Round 62 rather than
implemented here, because its validation needs the regenerated SA dump
first. Step 2 completes the digit-mapping verification (three
consistent per-(document, font) substitutions, all lossy, no universal
decoder). Step 3 changes no R59 conclusion.

## 1. doc2 row-pitch drift (`r61a_pitch.py` v6 → `r61a_v6.out`; `r61a2_mech.py` → `r61a2.out`; `r61a3_sa.py` → `r61a3.out`)

### 1.1 Enumeration: the drift is on ALL measured tables, and it is NOT bold-specific

v6 of the matcher (106/141 rows located, up from 101 in v5): the
`norm_ar` lam fix (delete lam AFTER hamza-alef too — `'أل'→'أ'`,
`'إل'→'إ'`, `'آل'→'آ'` — the Word PDF extraction reorders the
lam-alef ligature, so `'الأول'` extracts as `'األول'`) located
tbl42 r3/r4/r9/r14 (all containing `'الأول'`); `WRAP_HEADERS`
rows (42,1), (44,1) are now also excluded from the pass-2 `strong`
set (their −51.79 drift poisoned pass-2 predictions). Still
unlocated (35): the digit-heavy correlation/hypothesis tables
tbl330/334/338/342/345 (digit scrambling blocks token matching),
tbl46 figures index (all 7 rows), tbl307 r2/r3/r6, tbl300 r1,
tbl312 r1, the Likert header rows (r1) and summary rows (r7), and
tbl42 r17/r18/r21, tbl44 r8/r16/r17/r18.

Clean pitch pairs (same-page adjacent rows): **74** (70 k=0 + 4 k=1)
across 14 tables — tbl42, 44, 275, 280, 285, 290, 295, 300, 307,
312, 315, 318, 321, 324. Per-table mean Word−WC pitch diff
(k=0 rows): tbl275 −0.800 (range −0.925..−0.685, 4 pairs), tbl280 /
285 / 290 / 295 / 300 −0.797 each, tbl307 −0.805 (1 pair), tbl312
−0.828 (4 pairs), tbl42 −0.731 (8 pairs, single spacing),
tbl44 r2–r6 −0.628..−0.748, Likert k=0 rows −0.829..−0.843 per
line (tbl315 r2 −3.341/4 lines, r4 −2.516/3; tbl318 r2/r3/r4,
tbl321 r2/r3/r4, tbl324 r2/r3/r4 all −2.486..−3.371). **Bold vs
regular is identical**: tbl275 bold-involved pairs −0.805 vs
regular −0.795; the SA-prediction residuals (§1.3) have the same
distribution for bold and regular rows. The drift is a
document-wide effect on every table family (TOC, index, frequency,
Likert, correlation by WC pitch), not a bold-row effect — which
already rules out the "bold SA16 line-height" candidate (bold and
regular SA share hhea asc 2416; Noto bold == Noto regular
exactly, 1069/−634).

Excluded from the clean pairs (wrap or cross-page, not pitch):
tbl42 r14 (+25.892 — the table splits across pages between r14
and r15 in Word), tbl44 r10–r13 (+7.059, +33.559, +33.709,
+7.039 — Word wraps the long index titles to 2–3 lines at 16 pt,
see §1.4), tbl44 r14 (word=0.0, bad match), and the 4 k=1 rows
(§1.4). Header rows (42,1), (44,1) stay excluded: `'رقم الصفحة'`
wraps to 3 lines in Word's narrow page-number column but 1 line
in WC — a column-width/wrap difference, not pitch.

### 1.2 Mechanism: the WC doc2 dump/render is Noto Naskh, not Simplified Arabic

fontTools on the system fonts (md5-verified):
Simplified Arabic upm 2048, hhea asc 2416 / desc −979 / gap 0
(bold: desc −989); Noto Naskh Arabic upm **1000**, hhea asc **1069**
/ desc **−634** / gap 0 (bold identical). Line pitches
(hhea asc+desc, gap 0 both fonts):

| size × multiple | SA | Noto | deficit |
|---|---|---|---|
| 16 pt × 1.15 | **30.502** | **31.335** | **0.833** |
| 16 pt × 1.0 | 26.523 | 27.248 | 0.725 |
| 11 pt × 1.15 | 20.970 | 21.543 | 0.573 |
| 11 pt × 1.0 | 18.235 | 18.733 | 0.498 |

The WC dump's SA16 cells show asc=17.104, desc=10.144 — exactly
Noto's (1069, 634) at 16 pt (1.069 em, 0.634 em), and the dump's
pitches are exactly Noto's (31.335 @16×1.15, 27.248 @16×1.0,
18.733 @11×1.0). The embedded fonts settle it: the **doc2 WC
render embeds `NotoNaskhArabic-Regular` + `NotoNaskhArabic-Bold`
and NO Simplified Arabic** (all Arabic body text on p25 is Noto
16 pt), while the **SM WC render embeds real `SimplifiedArabic` +
`SimplifiedArabic-Bold`**, and both Word PDFs embed real
Simplified Arabic. Word's own body pitch on doc2 p25 is
30.48–30.51 — SA's 30.502, not Noto's 31.335. So the R51 doc2
dump/render was produced while SA was unavailable to the engine
(R51's host replacement wiped `/usr/share/fonts` mid-round, as
Rounds 49/51/52/53/59 also suffered) and the engine fell back to
Noto Naskh for the whole document — body and tables alike. The
"row-pitch drift" is the Noto−SA line-height difference, and the
R60 banked lead is resolved as a stale-dump artifact, not a
Word behaviour. The 0.12-pt grid-phase candidate is refuted as
the mechanism: the deficit is a constant per-line amount (0.833
@16×1.15, 0.725 @16×1.0) on every row, and the tbl275 drift shape
(+37.59→+34.39 across 5 rows) is the linear accumulation of that
constant, not phase accumulation.

### 1.3 SA prediction: Word pitch predicted to +0.022 pt on 74 pairs

Predicted Word pitch = n × P_sa + E, where E = wc_pitch −
n × P_noto is the row's font-independent extra (margins/spacing)
and P_sa/P_noto are the hhea pitches for the row's (size,
multiple); k=1 rows use (n−1) × P_sa + E. Result on 74 pairs
(70 clean + 4 k=1): **mean residual +0.022, median +0.028,
max |resid| 0.168** — vs naive Word=WC (mean −2.836, max
33.831). Per table: tbl42 +0.023, tbl44 +0.002, tbl275 +0.033,
tbl280/285/290/295/300 +0.010..+0.037, tbl307 +0.028, tbl312
+0.006, tbl315 −0.012, tbl318 −0.014, tbl321 0.000, tbl324
0.000. The k=1 rows verify individually: tbl315 r3 +0.004,
r5 +0.036, tbl318 r6 +0.134, tbl324 r5 +0.014. The residuals
are the 0.12-pt grid quantization of Word's row tops (Word
pitches cluster at 47.28 / 47.19 / 47.40), not a remaining
mechanism. The pre-compaction joint fit agrees independently:
grid search over P_w ∈ [30.40, 30.60] gives best P_w=30.49,
dE=+0.04, RMS 0.056 over 54 SA16 pairs — the fitted Word pitch
equals SA's hhea pitch 30.502 to 0.01 pt. **No pitch correction
exists to implement: the engine already computes the SA pitch
Word uses (it uses hhea via `line_metrics`); only the stale
dump disagrees.** Remedy (measurement, Round 62): regenerate
the doc2 anchor dump + render with SA present (R46/R58
pattern: temporarily re-add the dump, validate byte-identical
on SM, revert before commit) and re-measure — the drift should
vanish to ≤0.04 pt/row.

### 1.4 The k=1 wrap rows and the tbl44 wrap rows are font-width effects

Four Likert rows wrap to one fewer line in Word than in WC
(tbl315 r3/r5, tbl318 r6, tbl324 r5; each −31.335 + per-line
deficit). Direct comparison on tbl315 r3 (`'يسهل الموقع
الإلكتروني على العملاء الوصول إلى المعلومات التي يحتاجون
إليها.'`, 75 chars, ~158 pt item column): Word fits 25
chars/line (`'يسهل الموقع الإلكتروني على'`, 149.5 pt) in 3
lines; WC/Noto fits 21 chars/line (`'يسهل الموقع
الإلكتروني'`, 135.8 pt) in 4 lines. **Noto is ~20–25% wider
per character than SA at the same nominal size** — the k=1
difference is a glyph-width artifact of the substitution, not
a line-breaking rule difference. tbl44 r10–r13 (Word 53.54 =
2×26.523+0.5 / 80.04 = 3×26.523+0.5 vs WC 46.481) are a
different wrap effect explained by §1.5, not by pitch.

### 1.5 Byproduct (major): the `szCs` fallback bug — 381 doc2 Arabic runs render at 11 pt in WC vs 16 pt in Word

The WC render draws tbl44's index titles mostly at **11.0 pt**
(Noto) while Word draws the whole title at **15.96 pt** (SA).
The docx runs carry `sz=32` and **no `szCs`**; the engine
resolves complex-script size from `szCs` through the style
chain and never falls back to the run's own `sz`, so it takes
docDefaults `szCs=22` (11 pt). Word falls back to the run's
`sz` (16 pt) when the paragraph style sets no `szCs`.

Counts (Arabic runs with `sz` but no `szCs`): doc2 **381**
(368 @16 pt, 8 @22 pt, 5 @20 pt), all in `Normal` paragraphs
whose style chain sets no `szCs` — **all 381 affected**. SM has
323 such runs, but **SM is unaffected**: its `Normal` style
sets `sz=22 szCs=22`, so they resolve to 11 pt in both engines
— verified directly on the dedication/abstract runs
(`'إلى والديّ العزيزين'` 11.0 WC vs 11.04 Word; `'هدف هذا
البحث'` likewise). SM's WC render SA span sizes match Word's
size set exactly ({10.5, 11, 12, 14, 16, 20, 24, 28, 36}).

The two orders are pinned by the two documents jointly:
**run `szCs` > paragraph-style `szCs` > run `sz` >
docDefaults `szCs`**. doc2 proves run `sz` beats docDefaults
`szCs` (no para style sets it; Word 16 pt vs WC 11 pt). SM
proves para-style `szCs` beats run `sz` (Normal `szCs=22`
beats run `sz=32`; both render 11 pt).

Site: `crates/doc/src/resolve.rs:448` `resolve_char_in`
builds `cp` from defaults → table style → paragraph style
chain → character style chain → direct formatting; the chain
always supplies a `size_cs` (docDefaults at the latest), so
`ResolvedChar::from`'s `size_cs: c.size_cs.or(c.size)`
(`resolve.rs:134`) never fires — the `.or(c.size)` fallback
is dead code whenever any style level sets `szCs`, including
docDefaults. (`shrink.rs:203-205` also freezes `size_cs`
from the chain, but only under `fit_document_typography`,
which the normal render path never calls.) The resolve.rs
comment already anticipates the borrow ("The size keeps
borrowing `w:sz` until generated styles carry a `w:szCs`
(#4197)") — the borrow just does not happen when the chain
supplies a value. **Fix sketch (banked for Round 62, NOT
implemented here):** in `resolve_char_in`, after overlaying
direct formatting, if the direct run has `size_cs=None` and
`size=Some(s)` and no style in the paragraph/character/table
chain sets `size_cs`, set `cp.size_cs = Some(s)` before
`ResolvedChar::from`. It is SM-neutral by construction (all
323 SM no-`szCs` Arabic runs sit in `Normal` paragraphs,
which set `szCs=22`, so the condition never fires on SM) —
but empirical verification (rebuild + SM render md5
unchanged + SSIM re-measurement under the ship rule) is
still required before shipping, with a §29 test. This bug
also explains the 4 mixed-pitch rows (tbl44 r10–r13, the
only mixed-pitch rows in doc2, 0 in SM): line 1 contains
16-pt digit runs (pitch 27.248) while line 2 contains only
11-pt Arabic runs (pitch 18.733).

### 1.6 Pagination: the drift does NOT explain 108-vs-107 on its own

Accounting (WC/Noto excess over Word/SA): tables, k=0 basis,
168.7 pt (0.24 pp); known k=1 rows, +122.0 pt; tbl44
Word-extra wraps, −81.4 pt; **net table excess +209.3 pt
(0.30 pp)**. Body: 2031 distinct Noto lines in the WC render
minus 209 table lines → ~1692 pt (~2.4 pp, rough — assumes
all body lines 16 pt ×1.15). **Total Noto excess ≈ 1900 pt
(≈2.7 pp) vs the observed 1-page divergence (WC 108 vs Word
107)** — it over-explains by ~1.7 pages, so ~1.7 pages of
offsetting Word-taller effects remain unaccounted (R46's
`keepNext` heading isolation — Word puts index headings on
their own pages — is the known candidate). The row-pitch
drift is therefore not the pagination explanation; the exact
accounting needs the regenerated SA dump. Step-1 erratum:
tbl285 r7 was pass-2-matched to tbl280's total row on Word
p71 (identical tokens `'المجموع'`/`'51'`/`'100%'`); the true
tbl285 r7 is on p73 at y=423.31. No pitch pair depends on it
(r7 is last in its table), but the digit alignment (§2)
needed the row-height band cap because of it.

## 2. Word PDF digit text-layer scrambling (`r61b_digits.py` → `r61b.out`; `r61b_sm.py` → `r61b_sm.out`)

Ground truth = docx cell text; Word PDF digit spans aligned
to docx cells by table/row/column (doc2: located rows from
§1; SM: anchor-dump cells by page/baseline/x). Two method
corrections recorded: spans must be matched by **origin
(baseline) y**, not bbox-top y (the 18.83-pt difference
shifted every freq row by one before the fix — the first
encoder test showed 1/49 freq matches purely from that bug);
`'%'` is a separate span in the Word PDF, and label cells
with digits embedded in Arabic text must be excluded (both
polluted the first tabulation).

### 2.1 doc2 regular (Simplified Arabic): one consistent substitution, 460 chars, 141/141 strings

| expected | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | . |
|---|---|---|---|---|---|---|---|---|---|---|---|
| observed | 6 | 5 | 2 | . | 7 | 1 | 0 | 4 | 0 | 9 | . |

Freq 190 chars + Likert 270 chars, **0 splits** on every
digit; encoder test 62/62 freq + 79/79 Likert strings match
exactly. (Counts: 0→6 n=40, 1→5 n=52, 2→2 n=38, 3→. n=28,
4→7 n=43, 5→1 n=33, 6→0 n=30, 7→4 n=26, 8→0 n=49, 9→9
n=29, .→. n=92.)

### 2.2 doc2 bold (Simplified Arabic,Bold): a DIFFERENT consistent substitution

| expected | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | . |
|---|---|---|---|---|---|---|---|---|---|---|---|
| observed | 2 | 0 | 9 | 3 | 4 | 1 | 2 | 7 | 2 | ? | . |

12/12 freq total-row strings match; the summary rows verify
manually (tbl315 r7 p85: `'4.36'→'4.32'`, `'87.2'→'27.9'`).
**This is R60's mapping** (0→2, 1→0, 2→9, 5→1, 6→2,
8→2; `'51'→'10'`, `'100'→'022'`, `87.2%→27.9%`) — now
confirmed as the **bold** map, not a global one. Digit 9
unobserved in bold. The bold-Likert pairs in the automated
tabulation (4→4, 7→7, 3→3 at n=1–2) are unreliable
(summary rows unlocated; spans assigned to r6's band) and
are superseded by the manual p85 verification.

### 2.3 SM Word PDF: a THIRD substitution for body tables; identity for the TOC

SM body (freq/likert/corr, Simplified Arabic): **0→2,
1→3, 2→5, 3→0, 4→., 5→2, 6→., 7→7, 8→., 9→p, .→.** —
584 chars (corr 268, freq 120, likert 196), **0 splits**,
identical across all three families. (Counts: 0→2 n=126,
1→3 n=57, 2→5 n=39, 3→0 n=81, 4→. n=36, 5→2 n=30,
6→. n=31, 7→7 n=23, 8→. n=21, 9→p n=26, .→. n=114.)
SM TOC (tbl25/27/29): **identity** on all 10 digits
(88 chars, 0 splits) — the TOC page numbers are not
scrambled. The doc2 maps predict 1/290 SM strings, so SM
does not share doc2's mapping. The SM Likert number cells
are multi-line in the Word PDF (each cell's value split
across two baselines ~21 pt apart, e.g. `'3'` + `'0.0'`),
which produced 81 length-mismatch pairs — those pairs
carry no mapping information and were excluded, not forced.

### 2.4 Verdict: NO universal decoder — per-(document, font-object) encoders only, and all are lossy

Three different consistent substitutions exist (doc2
regular, doc2 bold, SM body), plus SM TOC identity — so
the mapping is per-document AND per-font-object (the SM
body/TOC split shows it varies even within one document,
presumably by embedded font subset). **No single decoder
can be recorded.** Worse, every substitution is **lossy**:
doc2 regular collides 6→0 with 8→0 and 3→. with .→.;
SM body collides 0→2 with 5→2 and 4/6/8→.; doc2 bold
collides 0→2 with 6→2 and 8→2. Observed→expected
decoding is therefore ambiguous even within one pair.
The mappings are usable only as **encoders** (predict the
Word text layer from a docx value, for matching) and only
for the (document, font) they were measured on; a future
round must re-measure before using one. **Pixels remain
the only ground truth.** doc2 TOC mapping is unresolved
(the dump's tbl42/44/46 column x-ranges are not page
coordinates, so spans mis-assign; the observed page
numbers run exactly +10 over the docx values, which
suggests the docx TOC field results are stale rather than
a digit substitution — ground-truth uncertainty, not a
mapping measurement).

## 3. R59 V2b re-score on deduped POM cells (`r61c_dedupe.py` → `r61c.out`)

Deduped `pom_ltr59.json` by (table,row,col), keeping the
first fragment: 560 rows → **556 unique cells**; the 4
duplicate fragments are tbl230 r3 c0, tbl242 r6 c0,
tbl292 r4 c1, tbl292 r16 c1 (the R60 first-on-page lines).
All 4 fragments were V2b MISSES; 3 of their 4 first
fragments were exact (tbl292 r4 c1's first fragment was
also a miss). Results on 556 unique cells:

| variant | exact | % |
|---|---|---|
| V0 in-table→0 | 69/556 | 12.4% |
| V1 gap/2 | 356/556 | 64.0% |
| V2 gap/2−33u bold-corr | 400/556 | 71.9% |
| **V2b gap/2 with bold→0** | **425/556** | **76.4%** |

The V2b **count is unchanged at 425** (425/560 = 75.9%
published) — only the denominator changes. Refined
candidate combined: **684/869 = 78.7%** vs published
684/873 = 78.4%. **No R59 conclusion changes.**

## 4. Root causes per page (unchanged)

- p91 (0.9632): item-cell first lines (Tables 11/12 heading
  area) + paren-font residual (Word Arial `(` 12.31 pt vs
  Liberation Sans 10.32 pt — no layout fix exists). Step 1
  moves 0 lines here (the pitch finding is a dump artifact).
- p87 (0.9735) / p88 (0.9740) / p89 (0.9756): 6 dropped
  line-2s; conjunction vacuous cross-document, stays banked.
  Residual is center-cell placement at vmod ~0.09–0.12 +
  number pitch.
- p12 (0.9723): dec=+1 CEILs; blk35 unreachable by every
  tested gate.
- p78 (0.9848): blk191 inseparable R1 FP.
- p95 (0.9809): blk272 lost true DROP.

## 5. SSIM, references, host

**SSIM unchanged by construction** (no engine file touched,
no build run, no re-measurement): mean 0.9822 @150 dpi /
0.9829 @300 dpi, median 0.9804, min 0.9632 (p91), 100 pp,
0 pages regressing, 0 new drift. Engine stays r62
(commit bf20366). **No engine fix was implemented**: the
step-4 gate requires a pitch correction, and step 1's
mechanism is a stale dump, not an engine defect; the
`szCs` bug is banked for Round 62 (§1.5). VM never
touched (`pgrep qemu` empty throughout; no boot, no guest
commands, no build). Host: scikit-image had been wiped
again by a VM replacement — reinstalled 2026-12-06 via
`pip install --break-system-packages scikit-image`
(import verified); fonts verified present at start and
end (SA 2, Carlito 4, TNR 4, Arial 4). Reference md5s
unchanged at round end: SM docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, SM Word PDF
`bc2d013b38c5b3504a7010d0cf948103`, doc2 docx
`7861029a6ff70ae8649c9765db330ff9`, doc2 Word PDF
`fad9e569e2c6e31bde09d4330a9b6d09`, r62 render
`8a88b64936fab55df1294d2c7207666b`. Scratch (not
committed, §35): `~/workspace/r61-scratch/` —
`r61a_pitch.py` v6 + `r61a_v6.out` +
`doc2_word_rows61.json` + `doc2_pitch_pairs61.json`,
`r61a2_mech.py` + `r61a2.out`, `r61a3_sa.py` +
`r61a3.out`, `r61b_digits.py` + `r61b.out` +
`r61b_doc2_mapping.json`, `r61b_sm.py` + `r61b_sm.out` +
`r61b_sm_mapping.json`, `r61c_dedupe.py` + `r61c.out`.

## 6. What remains / next step

1. **Round 62 (measurement first): regenerate the doc2
   anchor dump + render with SA present** (R46/R58
   pattern; build only with the VM confirmed down via
   `pgrep` immediately before), then re-measure the
   pitch drift — it should vanish to ≤0.04 pt/row — and
   close the pagination accounting exactly (the ~1.7 pp
   of offsetting Word-taller effects, R46 `keepNext`
   heading isolation as the candidate).
2. **Round 62 (engine): implement the `szCs` fix**
   (§1.5) with a §29 test (a run with `sz` but no `szCs`
   in a style-less paragraph must resolve `size_cs` to
   its own `sz`; a run in a `Normal`-style paragraph
   must keep the style's `szCs`), rebuild, verify the
   SM render md5 is byte-identical (SM-neutrality), and
   re-measure SSIM at 150 + 300 dpi under the ship rule.
   The fix changes doc2's layout substantially (381
   runs 11→16 pt), so doc2 must be re-measured AFTER
   the fix, against the regenerated dump — do the dump
   regeneration and the fix in that order, not together.
3. **Banked, unchanged:** R59 refined LTR candidate
   (684/869 = 78.7% deduped, far from the 0-error ship
   gate); line-2-drop conjunction (n_lines==3 AND
   vp<0.055); [0.037,0.038] no-drop carve-out; R54
   30.592 lead; R59 V2b itself. None ships on current
   evidence. The digit mappings (§2) are recorded
   per-(document, font) encoders, not decoders.
