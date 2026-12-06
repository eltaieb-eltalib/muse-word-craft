# Round 41 — Narrower gates for the 4 pages Round 40 regressed (p12, p92, p95, p78): implemented, measured exactly as predicted on first baselines, then REVERTED on SSIM (2 pages regress >0.002)

**Date:** 2026-12-06. **Scope:** host-side only — NO VM work, NO guest scripts, NO
Win7 VM boot (probe34/probe40 Word runs still blocked, awaiting the user's plain-words
go-ahead via the parent). **Engine package implemented (Round-40 re-application
`8b2dd80`/`c90b25f`/`a56f671`/`23e7658` + Round-41 gates `0e84b4b`/`9098e91`/`a8ab7c4`/
`7f280d6`/`53cf7f6`/`9c4539c`/`aeffeb3`), measured, then REVERTED in full
(commit `885d0a6`); r61 numbers stand (mean SSIM 0.9821, median 0.9804, min
0.9626 p91, 100 pp).** Scratch: `~/workspace/r41-scratch/`
(`gates41.py`, `search41.py`, `search41b.py`, `gates41b.py`, `groupb41.py`,
`tm_compare41.py`, `wc41-tm.json`, `wc41b-tm.json`, `tm41b.json`, `anchor41.log`,
`anchor41b.log`, `sm-thesis-wordcraft-r41.pdf`, `sm-thesis-wordcraft-r41b.pdf`,
`sm-thesis-wordcraft-r41-reverted.pdf`, `measure/`, `measure-reverted/`).
Fonts: **wiped mid-round by a host replacement** (runtime restart during the
release build after (h2); `fc-list` 0/0/0) — reinstalled from
`~/workspace/fonts/` (md5s verified) + `fc-cache` before any re-measurement;
the interrupted release build had not updated the binary and was rebuilt
from scratch (13m 56s). Reference md5s unchanged throughout (docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
`bc2d013b38c5b3504a7010d0cf948103`).

## 0. Headline

The Round-40 package regressed 4 pages in SSIM (p12, p92, p95, p78). This
round gated it five ways (G1–G5) and **reproduced the gated prediction
exactly on first baselines: 114 → 255/275 exact, 149 improved, 5 regressed;
engine shift == pipeline prediction 275/275** (after one diagnosis fix, §3).
SSIM mean rose 0.9821 → 0.9828 and the worst page improved (min 0.9626 →
0.9671), with 10 pages up by >0.002 — p12 (+0.0048) and p92 (+0.0010) are
fixed — but **2 pages still regress in SSIM by >0.002** (p78 −0.0051, p95
−0.0023), and the round's ship rule forbids keeping a regressing fix. The
regressions are not isolable to a component (§5): p78's last chunk regression
is the inseparable R1 false positive blk191, and p95's is blk272, the one
true DROP the G1 gate knowingly sacrifices. The whole package was reverted.
The revert was verified end to end: the reverted render is **byte-identical
to the r64 (r61) render** (md5 `c5378ffb6f869a8e38ec9630154111b5`), 100 pp,
Tm-exact 114/114/0, SSIM mean 0.9821 with per-page SSIM identical to r61
and the identical worst-5 list.

## 1. Decision-level analysis (Python first, no engine change)

Data: `features39.json` (275 chunks), `tm_table.json` (r61 shift_cur),
`tm40-r63.json` (measured r63). The pipeline reproduction was validated
first: **0 mismatches vs measured r63, 237/134/18 reproduced exactly.**

Two corrections to the task's framing, established from the data:

- **p12 blk38/39 are NOT DROP firings** — `drop_fires=False`, vmod 0.088/0.115
  > 0.06, pred_shift = −vmod (plain floor). They regress because the
  solved-phase floor sits 0.07/0.04 pt lower than r61's constant-phase floor,
  not because DROP fires. Candidate gate (c) as framed (phased-vmod DROP
  gate) does NOT fix them.
- **SSIM measure dirs:** `r40-scratch/measure/` = r63 (mean 0.9825),
  `measure64/` = r64 = r61 baseline (mean 0.9821).

The 18 r63 regressions decompose as: 5 R1 FPs (blk1 p1, blk44 p13, blk191
p78, blk247 p90, blk267 p95), 5 non-bold ceiling misses (blk38/39 p12,
blk187 p77, blk194 p78, blk206 p81), 7 pitch-20.970 false DROPs (blk229 p85,
blk260 p92, blk274/275/276/278/279 p95), 1 φ-gate casualty (blk57 p15).

### Candidate gates (decision-level, all 275 chunks)

- **(a) 20.970 DROP gated on table_above_page (V1a):** exact 241, improved
  139, regressed 18. Fixes 11 false DROPs but loses 7 true DROPs (blk202
  p81, blk217 p83, blk222 p84, blk227 p85, blk268/270/272 p95) — new chunk
  regressions on previously-clean pages. p92 fixed, p95 6→4 regs, p12/p78
  unchanged. Does NOT meet the ship criterion alone.
- **(c) phased-vmod DROP gate (vmod02 < 0.06 / < 0.08):** REFUTED. vmod02 <
  0.06 gives 233/130/22 (breaks true drops on p82/86/87/88/89/90/91); < 0.08
  is a wash (237/134/18, fixes 3, breaks 3). vmod02 does not separate true
  from false drops.
- **(a2) ALL DROPs gated on table_above:** catastrophic (201/130/58). Rejected.
- **R1 FP discriminator:** no clean single-feature separator (best err 3/60 is
  base-rate noise). AND-pair search (439 pairs exclude ≥2 FPs with 0 TPs)
  found **`top_mod ≤ 0.08 AND desc_mod ≥ 0.058` excludes 4/5 FPs (blk1,
  blk44, blk247, blk267) with 0 TPs lost** — but NO pair covers BOTH blk191
  and blk267 at 0 TPs, and **blk191 is inseparable by top_mod** (TPs bracket
  it: 0.043 below, 0.061 above). `top_mod = mod12(v − asc)`.
- **R1 size cap (first_sz ≤ 32):** fixes blk1 (sz 40) and blk247 (sz 36) with
  **ZERO TPs lost**. Clean gap (TPs all ≤ 32).
- **Non-bold ceiling rule:** pair **`vmod ≥ 0.05 AND pitch_mod < 0.023`
  catches 8/9 misses with only 1 false ceiling** (p79 blk197, 2 lines,
  pitch 30.502, vmod 0.063). The 9th miss (blk206, pitch 20.970 caption)
  is not caught. Pitches covered by pitch_mod < 0.023: 26.523 (0.003),
  30.502 (0.022), 33.252 (0.012). **f32 trap:** pitch 30.502 has pitch_mod
  0.0220008… > literal 0.022 — threshold must be 0.023, not 0.022.
- **Refined 39.785 φ-gate:** pre-gate firers at φ > 0.05: blk57 (true drop,
  vmod 0.008) vs 10 false drops (vmod 0.029–0.057) — **clean separation:
  suppress only if φ > 0.05 AND vmod > 0.02**; blk57 drops.
- **Group-B (20.970) firers (27: 16 true / 11 false):** `table_above OR
  chunk_idx ≤ 3.5` keeps 15 true / 4 false (loses only blk272 p95, 2 lines);
  `table_above OR lines_above ≤ 7` gives **identical kept sets** on all 27
  firers and is the engine-side form (chunk_idx is not directly countable at
  emit; lines_above already computed). Near-identical pair blk257 (false,
  v 115.9, gap 10) vs blk268 (true, v 127.9, gap 8) proves no perfect
  discriminator exists in these features.
- **SSIM calibration from r64 per-page deltas:** single small-chunk (1–3 line)
  regressions cost ≤0.0005 SSIM (p1 blk1, p13 blk44, p15 blk57, p81 blk206,
  p85 blk229), BUT p92's single 6-line chunk (blk260, −0.03 → −0.12) cost
  −0.0060 despite 3 other chunks improving — chunk-level prediction cannot
  prove SSIM outcomes; only measurement decides. (This calibration was
  **refuted by the r41b measurement**, §4: blk191 costs ~−0.0051 and blk272
  ~−0.0023 as single remaining regressions.)

### Chosen gated variant — V41f (G1+G2+G3+G4+G5), predicted 255 exact / 149 improved / 5 regressed

- G1: 20.970 DROP requires `table_above_page OR lines_above ≤ 7`.
- G2: 39.785 φ-gate suppresses only if φ > 0.05 AND vmod > 0.02 (blk57 kept).
- G3: R1 requires first_sz ≤ 32 (first run's direct `w:sz`, half-points;
  engine `CharProps.size` in points, so ≤ 16.0 pt; None → allow).
- G4: R1 excludes `top_mod ≤ 0.08 AND desc_mod ≥ 0.058` — **MUST be computed
  in f64**: blk267's top_mod is 0.0799971 in f64 but 0.0800019 in f32 (would
  fail the gate in f32); nearest TP blk7 is 0.0829915 (f64). Gap is thin
  (0.003 pt) — recorded as a caveat. (The caveat proved real, §3: the
  engine's grid makes it 0.0800019, and the fix is a 1e-4 epsilon.)
- G5: extra ceiling iff NOT bold AND pitch_mod < 0.023 AND vmod ≥ 0.05 (f64
  vmod; blk37's vmod is 0.0500073). No DROP conflicts exist; bold chunks
  excluded (p1 blk3 would wrongly ceiling otherwise).

Remaining predicted regressions under V41f: p78 blk191 (R1 FP, 3 lines,
inseparable), p79 blk197 (G5 false ceiling, 2 lines), p81 blk206 (caption
miss, 1 line), p85 blk229 (Group-B false DROP kept by idx≤3.5, 5 lines —
p85 was SSIM-neutral under V0 with this exact regression), p95 blk272 (lost
true drop, 2 lines). p12 CLEAN, p92 CLEAN in chunk terms; p95 down to 1 reg
(was 6), p78 down to 1 reg (was 2). No regressions on the improving pages
(p24, p82, p86–91). The strict step-1 criterion (0 of the 4 regressing
pages still regressing in chunk terms) is NOT literally met — p78/p95 keep
one small-chunk regression each — but the r64 evidence argued such single
small-chunk regressions cost ≤0.0005 SSIM, so the variant was worth building
and measuring; the ship rule applies to MEASURED SSIM.

## 2. What was implemented (eleven commits, each separately revertable)

All in `crates/layout/src/flow.rs` (`chunk_baseline_shift`, emit site) and
`crates/layout/src/tests.rs`. The Round-40 package was re-applied by
cherry-pick (`8b2dd80`/`c90b25f`/`a56f671`/`23e7658` = 40a–d); the Round-41
gates are new.

- **(e0) `0e84b4b` — bundle `chunk_baseline_shift` context inputs into a
  `ShiftInputs` struct** (no behaviour change; `bold_first`,
  `lines_above`; further fields join with the gates that read them). Done
  because clippy `too_many_arguments` (threshold 7) would fail with 9 scalar
  params, and AGENTS.md rule 13 forbids silencing lints with `allow`.
- **(e) `9098e91` — G2 refined φ-gate** (`phase > 0.05 && vmod > 0.02`); the
  (c) test updated (vmod 0.01 drops at φ 0.07, vmod 0.03 floors); §29 stub
  check passed.
- **(f) `a8ab7c4` — G1 Group-B gate:** DROP suppressed when pitch ≈ 20.970
  and NOT (`table_above || lines_above <= 7`); new `table_above_on_page`
  helper (any body-story `Placed::Cell` with `rect.bottom() <= v + 0.5` on
  the current page — the measured gate reads table-span bottoms, and
  `place_table` pushes cells straight into the page, so a table above is
  already there at emit). New test pins the table / lines_above 7 / 8 edges
  and the 20.970-only scope; §29 stub check passed. The φ-gate test's 20.970
  line now passes `table_above: true`.
- **(g) `7f280d6` — G3 R1 size cap:** new `first_run_size(p)` (the first text
  run's direct `w:sz`, sharing the factored `first_text_run` helper with
  `first_run_bold`); R1 requires `first_size_pt.is_none_or(|s| s <= 16.0)`.
  Two new tests (§29 stub checks passed for both).
- **(h) `53cf7f6` — G4 R1 top-mod exclusion** (f64 remainders, §3 for the
  epsilon): `ceil && !(top_mod <= 0.08 && desc_mod >= 0.058)`. New test pins
  blk267 (features values at this point) + a synthetic pair; §29 stub check
  passed. The R1 test's drop+ceiling conflict line moved to values where
  both rules genuinely fire (phase 0.10, pitch 39.80 outside the φ-gate
  window, top_mod 0.085): the old values no longer conflict, because (h)
  suppresses the ceiling first and the DROP then fires on its own — and the
  decision data confirms no thesis chunk has drop+ceiling+suppression.
- **(i) `9c4539c` — G5 non-bold ceiling:** `ceil || (!bold_first &&
  pitch_mod < 0.023 && vmod64 >= 0.05)` (f64 remainders; a DROP can never
  co-fire — the DROP rule needs pitch_mod > 0.06). New test pins blk38's
  real values + synthetic + bold controls; §29 stub check passed.
- **(h2) `aeffeb3` — 1e-4 epsilon on the G4 comparisons** (the §3 diagnosis):
  `top_mod <= 0.08 + 1e-4 && desc_mod >= 0.058 - 1e-4`. The blk267 test now
  pins the engine's real inputs (v written `98.976_56`, the same f32, for
  clippy's excessive-precision lint); §29 stub check passed (test FAILS
  with the epsilon stubbed off).

Full suite during the round: r61 **933 passed**, same 3 pre-existing
failures (`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language`), 2 ignored; after
(40a–d) 937, (f) 938, (g) 940, (h) 941, (i)/(h2) 942. `cargo fmt --all
--check`, `cargo clippy -p wordcraft-layout --all-targets -- -D warnings`,
`cargo xtask layers` clean at every step. `cell_baseline_shift` UNCHANGED
throughout. No scratch files committed (§35); no stray stash left.

## 3. The blk267 diagnosis (why the first r41 render measured 254, not 255)

First r41 render (release build, md5 `e6a28c45fd646625858303ee53c0fc14`,
100 pp): **Tm-exact 254/149/6, engine shift == pipeline prediction 274/275**.
The one mismatch: **p95 blk267 — predicted shift −0.077 (floor), actual
shift +0.043 (ceiling)**. Everything else matched the prediction exactly.

Diagnosis (anchor dump — temporary, uncommitted; debug render byte-identical
to release, md5 `e6a28c45…`): the decision data's inputs are **3-decimal
roundings** (`tm_table.json` stores v/asc/desc/pitch as 3-decimal strings).
The engine's real blk267 inputs are v = 98.9765625, asc = 12.9765625
(v−asc = 86.0 exactly), pitch = 20.970093, desc = 5.258301, bold, la = 0,
size = Some(16.0). Against the engine's grid — `LINE_GRID` is f32 0.12,
i.e. 0.11999999731779099 in f64 — that gives top_mod = **0.0800019**, above
the bare `<= 0.08` (the features' 0.0799971 was the rounded-input artifact;
against a true 0.12 grid the same inputs give 0.08000000000000318). The
same hazard exists on the other side: desc 9.658 gives desc_mod
0.05799999999999983 against a true 0.12 grid.

Fix (h2): a **1e-4 epsilon** on both G4 comparisons. The grid-representation
offset is 2.68e-9 per grid step, at most ~1.4e-5 over this document, so 1e-4
covers it with margin while staying 30× smaller than the 0.003 gap to the
nearest true ceiling (p1 blk7, engine top_mod 0.083137) and 110× smaller
than the 0.011 gap to the nearest desc_mod below (0.047). Recomputed in
ENGINE values (anchor log, f32 grid), the G4 separation is: suppress-wanted
blk44 0.025952, blk267 0.080002; suppress-unwanted blk7 0.083137, blk259
0.110655. G5's engine values were checked the same way and sit safely off
their thresholds (blk37 vmod64 0.050312; blk187/194/197 pitch_mod 0.021953).

Lesson (durable): **the decision data's 3-decimal inputs cannot resolve
thresholds finer than ~0.003 pt.** Any gate fit within ~0.005 pt of a
boundary must be re-checked against the engine's exact anchor-dump inputs
before it is trusted — the G4 fit's 0.003 pt margin was an artifact of the
rounding, not a real gap.

## 4. Measurement — r41b render (fixed engine)

Release build 13m 56s, binary 78,786,384 B. Render
`sm-thesis-wordcraft-r41b.pdf` (md5 `4c1daf5073d1050b398bcb11d16413cf`):
**100 pages**, Letter. Reference md5s unchanged.

### Tm-exact first baselines (`tm_compare41.py`, `tm41b.json`)

275/275 chunks matched, 0 unmatched. **Exact 114 → 255, improved 149,
regressed 5 — exactly the step-1 prediction; engine shift == pipeline
prediction 275/275.** The 5 regressions are exactly the predicted ones:
blk191 p78 (R1 FP), blk197 p79 (G5 false ceiling), blk206 p81 (caption
miss), blk229 p85 (Group-B false DROP kept), blk272 p95 (lost true drop).
Per-page exact: p91 0/5 → 5/5, p86–89 2/2 each, p82–84 fully exact,
p12 2/6 → 6/6, p92 2/7 → 6/7, p95 5/13 → 12/13 (only blk272 regresses),
p13 3/6 → 6/6, p90 0/5 → 5/5, p77 0/8 → 4/8 (6 improved), p78 1/8 → 4/8
(5 improved, 1 regressed), p85 0/4 → 2/4 (3 improved, 1 regressed).

### SSIM (Phase-11 method, `measure/`)

Mean **0.9821 → 0.9828** (+0.0007), median 0.9804 → 0.9806,
min 0.9626 → 0.9671; 100 pp ≥0.95 (99 ≥0.97); median |dx| 0.13 pt,
|dy| 0.07 → 0.06 pt. Target pages:

| page | r61 | r63 | r41b | Δ vs r61 |
|------|------|------|------|------|
| p91 | 0.9626 | 0.9671 | 0.9671 | +0.0045 |
| p87 | 0.9712 | 0.9802 | 0.9802 | +0.0090 |
| p88 | 0.9717 | 0.9810 | 0.9810 | +0.0093 |
| p12 | 0.9723 | 0.9658 | 0.9771 | **+0.0048** |
| p92 | 0.9831 | 0.9771 | 0.9841 | **+0.0010** |
| p95 | 0.9809 | 0.9776 | 0.9786 | **−0.0023** |
| p78 | 0.9848 | 0.9825 | 0.9797 | **−0.0051** |

**Regressed by >0.002 (2 pages):** p78 −0.0051, p95 −0.0023.
**Improved by >0.002 (10 pages):** p12 +0.0048, p24 +0.0028, p77 +0.0068,
p82 +0.0045, p86 +0.0087, p87 +0.0090, p88 +0.0093, p89 +0.0089, p90 +0.0075,
p91 +0.0045. Worst 5 now: p91 0.9671, p26 0.9727, p64 0.9738, p33 0.9739,
p19 0.9750.

### Reconciliation (chunk counts vs SSIM)

The chunk numbers and the SSIM numbers agree on the direction but not on
the verdict: 149 chunks move toward Word and only 5 move away, yet 2 pages
get visibly worse. Two findings:

- **p78 is non-monotonic in chunk exactness.** r63 had TWO chunk regressions
  on p78 (blk191 R1 FP + blk194 non-bold ceiling miss) and measured −0.0023;
  r41b has ONE (blk191 only — blk187 and blk194 are now exact, p78 2/8 →
  4/8 exact) and measures −0.0051, worse. Moving two chunks' first
  baselines a full 0.12 pt toward Word made the 150-dpi rasterized page
  LESS similar. `baseline_shift` moves every line of a chunk together (see
  `display/lines.rs`: `base = top + (line.baseline - line.top) +
  baseline_shift` per line), so this is not an internal-spacing artifact —
  it is a sub-pixel rasterization effect: at 150 dpi, 0.12 pt ≈ 0.25 px, and
  SSIM over anti-aliased glyphs does not move in lockstep with baseline
  exactness. Chunk-level prediction cannot prove SSIM outcomes.
- **The step-1 SSIM calibration is refuted.** Single small-chunk regressions
  do NOT cost ≤0.0005: blk191 (3 lines) costs ~−0.0051 on p78 and blk272
  (2 lines) ~−0.0023 on p95 as the sole remaining regressions on their
  pages. (p79 blk197, p81 blk206, p85 blk229 cost ≤0.0005 as before — their
  pages show no >0.002 move — so the cost varies by chunk, not just by size.)

## 5. Ship decision: REVERT

**REVERTED in full (commit `885d0a6`)**: 2 pages regress in SSIM by >0.002
(p78 −0.0051, p95 −0.0023), and the ship rule forbids keeping a regressing
fix. The regressions are not isolable to a component:

- p78's regression is blk191, an R1 false positive with **no discriminator**
  in the data (step-1: inseparable by top_mod; no 1–2 feature pair covers
  both blk191 and blk267 at 0 TPs). Removing R1 would lose all 51 true
  ceilings (+0.009 on p87/p88). Removing G5 returns p78 only to r63's
  −0.0023 — still regressing — so no G5-removal fixes p78 either.
- p95's regression is blk272, the one true DROP the G1 gate knowingly
  sacrifices (lines_above 8, no table above). Raising the gate's edge to 8
  would re-admit p92's false DROP blk260 (lines_above 8, −0.0060 in r63).
  Removing G1 restores all 11 false DROPs.

No shippable subset separates out. The revert restores the r61 engine
(`de92185`) byte-for-byte in `flow.rs`/`tests.rs`.

**Revert verified end to end:** reverted render
`sm-thesis-wordcraft-r41-reverted.pdf` is **byte-identical to the r64 (r61)
render** (md5 `c5378ffb6f869a8e38ec9630154111b5`), 100 pp, Tm-exact
114/114/0, SSIM mean 0.9821 with per-page SSIM identical to r61 and the
identical worst-5 list (p91 0.9626, p87 0.9712, p88 0.9717, p12 0.9723,
p26 0.9727).

## 6. What remains / next step (Round 42)

- **probe34/probe40a/probe40b Word runs** still blocked on the user's
  plain-words go-ahead for the guest PowerShell step; the probes' WC
  predictions stand. The G1 chunk_idx/lines_above mechanism and the G4
  top_mod split still need probe confirmation before being trusted beyond
  this document — and this round showed the decision data's rounding can
  hide a 0.003 pt error, so probe thresholds need the same care.
- **blk191 (p78) and blk272 (p95)** remain the two open chunk regressions.
  blk191 needs a discriminator the current features do not contain (or a
  mechanism beyond first-baseline placement); blk272 needs a Group-B
  discriminator that separates it from blk260 (both lines_above 8, one true
  one false) — the near-identical blk257/blk268 pair already showed no
  perfect discriminator exists in the current features.
- **SSIM-vs-Tm non-monotonicity (p78)** is an open question: whether SSIM at
  150 dpi is the right arbiter for 0.12 pt moves, or whether the comparison
  needs a higher dpi or a different measure. The ship rule as given stands
  (zero pages regressing >0.002); changing the arbiter needs a parent
  judgment call, not a silent re-measurement.
- The 6 dec=+2 headings are still unexplained (consistent with a +0.24 pt
  ideal-baseline offset); the save round-trip (Phase 15) is still unproven.
- r61 numbers stand: mean SSIM 0.9821, median 0.9804, min 0.9626 (p91),
  100 pp, Tm-exact 114/275.
