# Fixes round 20: the per-word shrink cap depends on the space count — measured, implemented, and REVERTED

## Question

Round 19 left one regression: **p61 (0.9653 → 0.8497)**. Its paragraph 380, line 10, breaks
before «التسويق» in WordCraft (cap 0.344) but Word keeps it. For Word to keep it, the cap for
that word must be **≥ 0.3504** — while the synthetic probes measured 0.344–0.349 across words.
So the cap varies by word (0.344–0.350) and no single constant can be exact. This round asks
**what the per-word cap depends on**. Candidates: the word's glyphs/length, the line's space
count (p61's line has 13 spaces vs ~23 in the synthetic lines), or paragraph context. A cap of
0.351 would thread the four thesis cases (p56 needs < 0.3524, p61 needs ≥ 0.3504) but it
contradicts the direct synthetic measurement (0.3446 for «وتأتي»), so it must NOT be adopted
without a measurement that explains the variation. No total-fit DP breaker (rounds 11/13/16
reverted it three times).

## Answer (measured in Word 2013)

**The cap depends on the number of spaces on the line — not on the word, and not on the
host-minus-Word advance gap.** Least squares over 16 synthetic points (Rounds 19–20):

    cap = 0.3338 + 0.2270 / n_spaces        (RMS residual 0.0007, max 0.0017)

At n = 13 the cap is 0.351; at n = 22 it is 0.344 (the Round 19 constant); at n = 29 it is
0.342. The dependence is real and the formula fits within the sweep granularity — but it
does **not** resolve p56 vs p61 (see § Validation), so the engine change is **reverted** and
the shipped engine is unchanged from Round 19 (r33, constant 0.344).

## Method — synthetic probes in Word 2013 (Win7 VM)

Same instrument as Round 19: a justified paragraph of filler words + a tuning word + a test
word + a trailing word, column width swept in 1-twip (0.05 pt) steps via per-paragraph right
indent; the indent at which the test word moves from line 1 to line 2 gives the cap. This
round varies **one candidate at a time**: the same word at different space counts, and
different words at the same space count.

### New host word_args (to fill the tuning-word gaps)

Round 19's table had gaps (27.3 → 30.9 pt, 35.5 → 43.1 pt) that blocked several designs.
40 new words were measured on the host (wordcraft-cli render, `pdftotext -bbox`, median of
adjacent x0 diffs, 16 pt Simplified Arabic). Key values: النهر 29.734, القمر 30.031,
السنة 30.102, البيت 30.930, الزمن 31.547, البحر 31.906, الكتاب 37.000, المدينة 37.219,
الشركة 37.625, الإنتاج 37.586, المتجر 38.211, الهاتف 38.203, المطعم 39.023, الشمس 39.641,
العملاء 40.523, الصباح 41.828, التطوير 42.422, الجامعة 42.461, المدرسة 43.023,
المنتجات 49.383. (Full table in `fixes-round20/host-probe20-results.json`.)

### Probe designs (8 combos, 64 steps each, 527 blocks)

| test word | filler | N | spaces n | tuning | X (pt) | purpose |
|---|---|---|---|---|---|---|
| وتأتي | البحث | 12 | 13 | التي | 9.70 | the key n-test (low n, low δ) |
| وتأتي | الناس | 13 | 14 | النهر | 9.90 | filler/δ test (high δ ≈ 0.52) |
| وتأتي | من | 21 | 22 | السوق | 9.70 | Round-19 replicate (control) |
| وتأتي | ما | 28 | 29 | النهر | 9.95 | extreme δ (≈ 1.49) discriminator |
| التسويق | البحث | 12 | 13 | إن | 12.82 | **the p61 test** (low n, low δ) |
| التسويق | هذا | 19 | 20 | التواصل | 14.00 | |
| التسويق | في | 22 | 23 | السنة | 13.12 | |
| التي | هذا | 21 | 22 | لا | 6.56 | outlier control (was 0.3493 at n=14) |

Design rules (from Round 19, kept): the word cap must bind, i.e. `0.25 × space_w` must exceed
the predicted cap by ≥ 1 pt; the tuning word is chosen so the starting overrun X lands within
0.5 pt of `0.35 × word_arg − 1.575`. Host validation: the wordcraft-cli render gives a clean
transition at f ≈ 0.344 for **all 8 combos** (per-combo caps 10.92–10.93 for وتأتي, 14.82–
14.85 for التسويق, 8.63 for التي) — the probe design is sound, and the host uses a constant
cap as it should.

### Word 2013 render

VM booted from `office-spss-ready`; `word-probe20.docx` (41,911 B) downloaded to the guest,
rendered in Word 2013, exported to PDF (228,352 B, 55 pp, Letter), uploaded back to the host.
Analyser: `fixes-round20/scripts/analyze_word_probe.py` (Round 19's, unchanged).

## Results — per-combo Word 2013 caps

| word | filler | n | cap (pt) | f (host basis) | δ_line (pt) |
|---|---|---|---|---|---|
| وتأتي | البحث | 13 | 11.178 | **0.3520** | 0.151 |
| وتأتي | الناس | 14 | 11.125 | **0.3503** | 0.523 |
| وتأتي | من | 22 | 10.923 | **0.3439** | 0.178 |
| وتأتي | ما | 29 | 10.879 | **0.3426** | 1.487 |
| التسويق | البحث | 13 | 15.146 | **0.3515** | 0.093 |
| التسويق | هذا | 20 | 14.872 | **0.3451** | 0.127 |
| التسويق | في | 23 | 14.799 | **0.3434** | 1.194 |
| التي | هذا | 22 | 8.583 | **0.3430** | 0.166 |

All 8 transitions are clean step functions (0.05 pt gap, 0 flagged blocks). Calibration
(Word word_arg vs host): وتأتي −0.014, التسويق −0.034, التي −0.078, البحث −0.005,
الناس −0.039, من −0.007, ما −0.053, هذا −0.005, في −0.052, النهر −0.001, السوق −0.025,
إن +0.001, التواصل −0.006, السنة −0.017, لا +0.008 — the same small negative pattern as
Round 19.

### The cap depends on n — three independent proofs

1. **Same word, different n, different cap.** «وتأتي»: f = 0.3520 (n=13) → 0.3503 (n=14) →
   0.3439 (n=22) → 0.3426 (n=29). «التسويق»: 0.3515 (n=13) → 0.3451 (n=20) → 0.3434
   (n=23). The cap falls monotonically as the space count rises.
2. **Different words, same n, same cap.** At n=13: وتأتي 0.3520 vs التسويق 0.3515 (Δ 0.0005,
   within the 0.05 pt sweep granularity). At n=22: وتأتي 0.3439 vs التي 0.3430 (Δ 0.0009).
   The word itself does not drive the cap.
3. **The Round-19 outlier is explained by n, not the word.** «التي» measured 0.3493 at n=14
   in Round 19; at n=22 it measures **0.3430** — it falls onto the same curve as every other
   word. It was never a word effect; it was the low space count (its Round-19 design used
   only 13 fillers).

### δ_line is REFUTED

The largest-δ lines measure the **lowest** caps — the opposite of what a δ-driven cap would
do. «وتأتي»/ما (δ = 1.487 pt) gives f = 0.3426, the lowest of all; «التسويق»/في (δ = 1.194)
gives 0.3434. If δ drove the cap, the ما line should measure ≈ 0.39 (0.344 + 1.49/31.7).
It measures 0.3426. A δ-corrected cap `(measured cap − δ_line)/word_arg` scatters 0.327–
0.340 and does not cluster. δ_line is not the explanation.

### The fit

Least squares over all 16 synthetic points (8 Round-19 + 8 Round-20), f = A + B/n:

    A = 0.3338, B = 0.2270, RMS residual 0.0007, max |resid| 0.0017

A linear-in-n model (f = 0.3590 − 0.000662n) fits worse (RMS 0.0011, max 0.0027). An
additive-constant room model (room = a×word_arg + C) is definitively refuted by Round 20:
the same word «وتأتي» measures f = 0.3520 at n=13 and 0.3426 at n=29 — at fixed word_arg,
the cap varies, so it cannot be a function of word_arg alone. (Round 19's refutation of
that model is now redundant.)

Predicted: f(13) = 0.3513, f(20) = 0.3452, f(22) = 0.3441, f(29) = 0.3417.

## Implementation (then reverted)

`crates/layout/src/para/justify.rs`: new `word_overrun_cap(n_spaces)` returning
`0.3338 + 0.2270 / n_spaces`, used by `space_room(spaces, n_spaces, word)`; the constant
`MAX_WORD_OVERRUN` (0.344) removed. `crates/layout/src/para/lines.rs`: the line builder
tracks `space_n` (count of spaces after the last tab) alongside `space_w`, resetting it on
tabs. `crates/layout/src/para.rs`: `mod justify` → `pub(crate) mod justify` so the tests can
call the cap function. `crates/layout/src/tests.rs`: the 9 room computations that pinned
0.344 now call `word_overrun_cap(n)` with the test's space count (including the two
`all_room` hypotheticals, which use the total count). Doc comments updated to cite Rounds
19–20. Checks before revert: `cargo fmt` clean, `cargo clippy -p wordcraft-layout` clean,
`cargo xtask layers` OK, layout suite **919 passed / 3 failed** — the same 3 pre-existing
hyphenation/proofing failures, verified identical on the clean tree by stashing.

## Validation on the thesis (r34 vs r33) — the cap fixes p61 and breaks p56

Render: `wordcraft-cli convert thesis-final-v3.docx fixes-round20/sm-thesis-wordcraft-r34.pdf`
(**100 pp**, md5 `73431495b6725c3224fd1e6e8e439ded`). Reference md5s unchanged (docx
`99c2d9b9…`, Word PDF `bc2d013b…`). Metrics the Phase 11 way (150 dpi, content-aligned).

| | r33 (cap 0.344) | r34 (cap f(n)) |
|---|---|---|
| SSIM mean | 0.9706 | **0.9702 (−0.0004)** |
| SSIM median | 0.9711 | 0.9711 |
| SSIM min | 0.8497 (p61) | **0.8432 (p56)** |
| Pages ≥ 0.90 | 99 | 99 |
| Median \|dx\| / \|dy\| | 0.13 / 0.09 pt | 0.13 / 0.09 pt |
| Alignment | 1:1 on all 100 pages | 1:1 on all 100 pages |

Per-page changes > 0.002 (only 4 pages move at all):

| page | r33 | r34 | Δ | |
|---|---|---|---|---|
| **61** | 0.8497 | **0.9653** | **+0.1156** | FIXED — «التسويق» now kept, exactly the r32 value |
| **50** | 0.9533 | **0.9708** | **+0.0175** | improved (same low-n effect) |
| **56** | 0.9708 | **0.8432** | **−0.1276** | REGRESSED — «وتأتي» now kept, exactly the r32 value |
| **57** | 0.9668 | **0.9230** | **−0.0438** | REGRESSED — cascade from p56, exactly the r32 value |

p28 (0.9655) and p70 (0.9649) unchanged; p1 (0.9241) unchanged. All other 96 pages change
by ≤ 0.002.

**The n-dependent cap trades p56+p57 for p61+p50, net −0.0004, and the worst page gets worse
(0.8432 < 0.8497).** It does not meet the validation bar (page count stays 100, no page
regresses, p61 improves without breaking p56/p28/p57) — p56 and p57 regress. So the engine
change is **reverted**: the shipped engine is byte-identical to Round 19's r33 (constant
0.344). The r34 render and metrics are kept here as the measurement evidence.

### Why the fit does not resolve p56 vs p61

Both lines have **n = 13 spaces and space_w = 66.016 pt** — they are identical in every
variable the cap depends on. The thesis needs the cap at n=13 to satisfy both:

- p56 (para 275 L6, «وتأتي», word_arg 31.758, overrun 11.164): break needs cap < 0.3513.
- p61 (para 380 L10, «التسويق», word_arg 43.094, overrun 15.109): keep needs cap ≥ 0.3504.

So f(13) must fall in the window **[0.3504, 0.3513)** — 0.0009 wide, narrower than the
synthetic sweep granularity (0.05 pt ≈ 0.0012–0.0016 in f). The fitted f(13) = 0.3513 sits
on the window's top edge, and the direct n=13 measurements (0.3515, 0.3520) sit just above
it; the engine's r34 behaviour (it fits «وتأتي») confirms the implemented value lands
above the p56 threshold in practice. A pure function of n, fitted to synthetic data, cannot
reliably land inside a window narrower than the measurement precision.

## What remains

- **Worst page (shipped r33): p61 (0.8497).** The r34 experiment would have made p56 the
  worst (0.8432) instead — a trade, not a fix. p56 in the shipped engine is 0.9708.
- The n-dependence is real but insufficient on its own. The next step is to find what else
  distinguishes the p56 line from the p61 line at the same n=13 — candidates: a second
  factor in the cap (e.g. the line's space width vs count, the paragraph, or the specific
  words on the line), or a δ_line correction to the thesis thresholds (the bounds above are
  computed from host overruns, which overstate Word's by δ_line ≈ 0.15–0.6 pt per line).
  Alternatively, a finer measurement of f(13) — the 1-twip sweep cannot resolve the
  0.0009-wide window; a method that varies the word width continuously (different test
  words at fixed n) could pin f(13) to ±0.0002.
- The save round-trip (Phase 15) remains unproven.

## Files

- `word-probe20.docx` / `word-probe20-spec.json` — the 8-combo Word probe (527 blocks).
- `word-probe20-word.pdf` (228,352 B, 55 pp) — the Word 2013 render, via the Win7 VM.
- `word-probe20-word-results.json` / `word-probe20-word-bbox.html` — per-combo transitions.
- `word-probe20-host.pdf` / `word-probe20-host-results.json` — host validation (f ≈ 0.344 all combos).
- `host-probe20.docx` / `host-probe20.pdf` / `host-probe20-results.json` — the 40 new
  candidate word_args.
- `scripts/build_word_probe20.py`, `scripts/build_host_probe20.py` — probe builders
  (copied `probe_docx.py` + `analyze_word_probe.py` from Round 19 into `scripts/`).
- `sm-thesis-wordcraft-r34.pdf` (100 pp, md5 `73431495b6725c3224fd1e6e8e439ded`),
  `metrics.json` / `metrics.csv`, `wordcraft-layout.txt`, `wordcraft-bbox.xml`,
  `wordcraft/p-*.png`, `word-layout.txt`, `word-bbox.xml`, `alignment.json` — the r34
  validation render and its Phase-11 metrics.
- `scripts/compute_metrics.py`, `scripts/align_seq.py`, `scripts/diff_pages.py`,
  `scripts/pdf_lines.py` — measurement scripts (copied from Round 19).

## Incidents

- Win+R via QMP (`meta_l r`) opened the Run dialog with a long delay, overlapping the
  Start-menu search; Ctrl+Esc opened the Start menu reliably and `cmd` launched from its
  search box. The probe was downloaded with `certutil` and run with
  `powershell -executionpolicy bypass -file probe20.ps1` (downloads the docx, opens a fresh
  Word instance, `ExportAsFixedFormat(pdf, 17)`, uploads via WebClient). The script's
  `UploadFile` return printed the server's "OK" as bytes 79, 75 before "uploaded".
- `pdftohtml -xml` in poppler 24.02 produces pdf2xml format, not the XHTML `<word>` format
  the analyser expects; `pdftotext -bbox` is the right tool (Round 19 used it).
- `pdftoppm -gray` writes `.pgm`, not `.png`; the metrics need `-png -gray`.
- The Win7 VM was shut down cleanly via QMP `quit` before the release build (to free
  memory); disk + `office-spss-ready` snapshot (835 MiB) verified intact afterwards.
- No host VM replacement during this round; fonts (Simplified Arabic + Carlito) verified
  present before the r34 render.
