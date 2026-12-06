# Round 40 — Solved phase model + R1 + DROP φ-gate implemented, measured exactly as predicted on first baselines, then REVERTED on SSIM (4 pages regress >0.002)

**Date:** 2026-12-06. **Scope:** host-side only — NO VM work, NO guest scripts, NO
Win7 VM boot (probe34 Word run still blocked, awaiting the user's plain-words
go-ahead via the parent). **Engine package implemented (commits
`d6d2cf4`/`cbb2a4f`/`95bfa2c`/`a71e652`), measured, then REVERTED in full
(commit `98f0a6e`); r61 numbers stand (mean SSIM 0.9821, median 0.9804, min
0.9626 p91, 100 pp).** Scratch: `~/workspace/r40-scratch/`
(`tm_compare.py`, `wc62-tm.json`, `wc63-tm.json`, `wc64-tm.json`, `tm40-r63.json`,
`tm40-r64.json`, `probe40a.py`, `probe40b.py`, `probe40_readout.py`,
`probe40_readout_byblock.py`, `anchor40a.log`, `anchor40b.log`,
`probe40a-predictions.json`, `probe40b-predictions.json`, `measure/`,
`measure64/`). Fonts: **wiped mid-round by a host replacement** (service
restart during the release build; `fc-list` 0/0/0) — reinstalled from
`~/workspace/fonts/` (md5s verified) + `fc-cache`; the first post-restart
render came out 109 pp (fallback) and was discarded, the re-render after the
reinstall is 100 pp.

## 0. Headline

The round-39 pipeline (solved phase + R1 + DROP φ-gate) was implemented in the
engine and **reproduced the prediction exactly on first baselines: 114 →
237/275 exact, 134 improved, 18 regressed; engine shift == pipeline
prediction 275/275** (r62 with a wrong bold input managed only 217/118/23 and
249/275). SSIM mean rose 0.9821 → 0.9825 and the worst page improved
(min 0.9626 → 0.9658), with 8 pages up by >0.002 — but **4 pages regressed
in SSIM by >0.002** (p12 −0.0065, p92 −0.0060, p95 −0.0033, p78 −0.0023),
and the round's ship rule forbids keeping a regressing fix. The regressions
are driven by the phase model itself (Group-B false DROPs on p95/p92,
non-bold ceiling misses on p12/p78) plus R1 false positives, and R1/the gate
were fit at the solved phase, so **no shippable subset separates out** — the
whole package was reverted. The revert was verified end to end: reverted
engine re-renders 100 pp, Tm-exact 114/114/0, SSIM mean 0.9821 with the
identical worst-5 list as r61. The two new probes are built and WC-rendered
with the round-40 engine; their WC predictions are recorded here for the
Word run to confirm or refute.

## 1. What was implemented (four commits, each separately revertable)

All in `crates/layout/src/flow.rs` (`chunk_baseline_shift`, new `grid_phase`,
new `lines_above_on_page`, emit wiring) and `crates/layout/src/tests.rs`.

- **(a) `d6d2cf4` — solved grid phase:** `grid_phase(v)` replicates round 39's
  `phi_at` exactly (origin 83.5, period 167.5, sizes [0.03, 0.02, 0.03],
  strict `>`, result rounded to 2 decimals). `chunk_baseline_shift` uses
  `grid_phase(v)` instead of constant `GRID_PHASE` 0.02.
  `cell_baseline_shift` UNCHANGED (still 0.02 — body chunks only). Test
  `grid_phase_follows_the_fixed_absolute_jumps` pins the J1/J2/J3 boundaries
  (incl. exact-boundary strict-`>` behaviour) and the cycle repeat; the J4
  exact boundary is not asserted (f32(753.58) = 753.580017… is already past
  it). The p91 snap expectation moved 251.18 → **251.21** (Word's exact value).
- **(b) `cbb2a4f` — R1 ceiling rule:** ceiling ⟺ bold AND vmod > 0.0325 AND
  (φ > 0.035 OR lines_above ≤ 1); drop+ceiling conflict → floor.
  `lines_above_on_page` counts every `Placed::Lines` baseline on the current
  page strictly above `v − 0.01`. Test `bold_chunk_ceilings_at_the_solved_phase`
  pins the φ=0.05 ceiling, the vmod 0.0325 edge, the p12 blk35 real values
  (lines_above 1 ceilings / 2 floors), and the conflict → floor.
- **(c) `95bfa2c` — DROP φ-gate:** DROP suppressed when pitch is 39.785
  (±0.01) and φ > 0.05. Test `pitch_39_785_drop_is_gated_by_phase` pins the
  gate at φ=0.07, 20.970 still dropping at φ=0.07, and 39.80 outside the window
  still dropping.
- **(d) `a71e652` — R1 bold reads the docx first run, not the cluster style**
  (the round's diagnosis, §2): new `first_run_bold(p)` reads the paragraph's
  first run with text — its `w:b` if present else `w:bCs` — from the document
  runs. Test `first_run_bold_reads_the_docx_first_run` pins w:b-only,
  w:bCs-only, w:b-off-wins, empty/tab-run skipping, and space-run counting.
  §29 stub checks passed for all four tests (each FAILED with its function
  stubbed).

Full suite at every step: **937 passed, same 3 pre-existing failures, 2
ignored** (933 + 4 new tests); `cargo fmt --all --check`, `cargo clippy -p
wordcraft-layout --all-targets -- -D warnings`, `cargo xtask layers` all clean.

## 2. The R1 bold diagnosis (why r62 measured 217, not 237)

The first r62 render (release build from commits a–c) measured 217/118/23
with engine==prediction on only 249/275 chunks. All 26 mismatches were bold
chunks where the engine did NOT ceiling but the pipeline predicted ceiling.
Root cause, proven from the docx + `resolve.rs` + `builder.rs`:

- The emit site read bold from the first laid-out cluster's `StyleRun.rc.bold`.
  But a complex-script cluster's style is `rc.complex()`, whose bold comes
  from `w:bCs` only (`builder.rs`: the segment's bold is `(rc.bold_cs,
  rc.italic_cs)` for complex segments, `(rc.bold, rc.italic)` for Latin ones;
  `resolve.rs`: `w:b` feeds `bold_cs` only for non-cs/non-rtl runs).
- So a `w:b`-only Arabic heading (thesis `أولاً:`/`ثانياً:` paras, table
  captions) reads **non-bold** in the engine, and a `w:bCs`-only Latin-led
  heading (`'1- …'`, `'3- …'`) also reads **non-bold** (its first cluster is
  the Latin digit, whose bold comes from `w:b` only). The engine ceilings
  only when a run carries BOTH — which is why blk35/blk78/blk107/blk108
  (b+bCs) worked and blk52/blk55/blk85/blk89/blk97 did not.
- The measured R1 rule reads the docx first run's `w:b` if present else
  `w:bCs` (python `features.py`), which is a different input from the
  script-resolved cluster bold. The engine's cluster bold is correct for
  *drawing* (Word draws w:b-only Arabic in the regular face — `resolve.rs`
  comment), but the ceiling decision follows the docx-level property.
- Fix (d) reads `first_run_bold` from `Paragraph.runs` (direct `CharProps`,
  `bold.or(bold_cs)` — `w:b` present-and-off wins, exactly as Python's
  `on(b) if on(b) is not None else on(bcs)`). Runs with no `w:t` (empty,
  tab/break/object-marker only) are skipped; a space-only run counts.
- After (d), the r63 render reproduces the prediction exactly (§3). Note
  blk44 (a known R1 FP): the cluster reading had accidentally floored it
  exactly (new_dy 0.0); with the correct bold it ceilings and regresses to
  +0.12, as the pipeline predicted — the engine was right for the wrong reason.

## 3. Measurement — r63 render (round-40 engine)

Release build 14m 18s, binary 78,784,136 B. Render
`sm-thesis-wordcraft-r63.pdf` (md5 `6e5329662986a69ebd781ef8b4736435`):
**100 pages**, Letter. Reference md5s unchanged (docx
`99c2d9b97ebc6b7bc10b082fdbb3badb`, Word PDF
`bc2d013b38c5b3504a7010d0cf948103`).

### Tm-exact first baselines (`tm_compare.py`, `tm40-r63.json`)
275/275 chunks matched, 0 unmatched. **Exact 114 → 237, improved 134,
regressed 18 — exactly the round-39 prediction; engine shift == pipeline
prediction 275/275.** The 18 regressions are exactly the predicted ones:
5 R1 FPs (blk1, blk44, blk191, blk247, blk267), 5 non-bold ceiling misses
(blk38, blk39, blk187, blk194, blk206), 7 pitch-20.970 false DROPs (blk229,
blk260, blk274/275/276/278/279), blk57 gate casualty. Per-page exact:
p91 0/5 → 5/5, p86–89 2/2 each, p82–84 fully exact, p13 5/6 (blk44 regressed
as predicted), p95 7/13 with 6 regressed (worst page on chunks).

### SSIM (Phase-11 method, `measure/`)
Mean **0.9821 → 0.9825** (+0.0004), median 0.9804 → 0.9805,
min 0.9626 → 0.9658; 100 pp ≥0.95 (98 ≥0.97); median |dx| 0.13 pt,
|dy| 0.07 pt (unchanged). Target pages:

| page | r61 | r63 | Δ |
|------|------|------|------|
| p91 | 0.9626 | 0.9671 | +0.0045 |
| p87 | 0.9712 | 0.9802 | +0.0090 |
| p88 | 0.9717 | 0.9810 | +0.0093 |
| p12 | 0.9723 | 0.9658 | **−0.0065** |
| p95 | 0.9809 | 0.9776 | **−0.0033** |
| p77 | 0.9760 | 0.9765 | +0.0005 |
| p78 | 0.9848 | 0.9825 | **−0.0023** |

**Regressed by >0.002 (4 pages):** p12 −0.0065, p92 0.9831 → 0.9771
(−0.0060), p95 −0.0033, p78 −0.0023. **Improved by >0.002 (8 pages):**
p24 +0.0028, p82 +0.0045, p86 +0.0087, p87 +0.0090, p88 +0.0093, p89 +0.0089,
p90 +0.0067, p91 +0.0045. Worst 5 now: p12 0.9658, p91 0.9671, p26 0.9727,
p64 0.9738, p33 0.9739.

### Reconciliation (chunk counts vs SSIM)
The chunk numbers and the SSIM numbers agree on the direction but not on
the verdict: 134 chunks move toward Word and only 18 move away, yet 4 pages
get visibly worse. The 18 regressions are each a full 0.12 pt (one grid
step) move of a whole chunk's first baseline — and SSIM is a pixel measure,
so a 0.12 pt shift of a multi-line chunk (a heading, a bullet block) costs
more pixels than the many small wins repay on that page. p12's regression is
blk38/39 moving 0.07/0.04 pt further from Word (phase-model DROP firings);
p92's is blk260's Group-B false DROP (−0.12); p95's is six Group-B false
DROPs plus the blk267 R1 FP; p78's is blk191 (R1 FP) + blk194 (non-bold
ceiling miss). The phase model is doing exactly what round 39 measured —
including its known 18 regressions — and the SSIM rule says those 18 are
too expensive to ship as a package.

## 4. Ship decision: REVERT

Per the round's rule (any page regressing in SSIM by >0.002 ⇒ revert), the
package was **reverted in full** (commit `98f0a6e`, reverting a–d; tree
verified identical to `e78aaad` for `crates/`). No component was isolable as
a shippable subset: the regressions come from the phase model itself
(Group-B false DROPs, non-bold ceiling misses), and R1/the gate were fit at
the solved phase — without the phase, R1's (φ > 0.035) clause and the gate
(φ > 0.05) can never fire, so keeping (b)/(c) without (a) is a dead rule,
and dropping (a) while keeping (b)/(c) was never measured. A phase-only or
phase+R1-without-DROP variant would be a new unmeasured package (round-41
work), not a ship decision for this round.

**Revert verified end to end:** reverted engine checks pass (933 passed,
same 3 pre-existing failures, 2 ignored; fmt/clippy/layers clean); release
rebuild 14m 33s; re-render `sm-thesis-wordcraft-r64.pdf` (100 pp) measures
Tm-exact **114 → 114, 0 improved, 0 regressed** and SSIM **mean 0.9821,
median 0.9804, min 0.9626**, worst 5 identical to r61 (p91 0.9626, p87
0.9712, p88 0.9717, p12 0.9723, p26 0.9727). The baseline is exactly
restored; the r64 render + metrics are in `fixes-round40/r64-reverted/`.

## 5. Probes built (host-side only, NOT run in Word)

Both in `~/workspace/r40-scratch/`, built per the task spec; WC-rendered
with the round-40 engine (debug binary with the temporary anchor dump —
debug thesis render byte-identical to release r63, md5 `6e532966…`; the dump
patch was reverted with `git checkout` and verified absent before the
revert commit). The manifests' page numbers were the builder's pagination
guess — WC paginates the probes differently (40a: 12 pp vs 9 guessed; 40b:
46 pp vs 30 guessed) — so the readout matches on **block** index, not
(page, block) (`probe40_readout_byblock.py`); all entries classified.

- **(a) `probe40a-20970.docx`** (53 bullets, SA11 1.15× justified, literal
  `• `, sb=0, sa=6 pt, p95 pattern) + `probe40a.py` +
  `probe40a-manifest.json` + `probe40a-wc.pdf` (12 pp). WC predictions
  (`probe40a-predictions.json`): **53/53 classified, 29 floor / 24 drop**.
  Every (context, φ) cell has firing-zone bullets: page-top φ 0.02/0.05,
  page-top+temhid φ 0.02/0.05, body-above φ 0.02/0.05/0.07/0.10,
  table-above-page φ 0.02/0.05/0.07, table-directly-above φ 0.02/0.05.
  The probe is ready: the Word run only has to confirm or refute WC's
  drop/floor per bullet, which discriminates the Group-B table-above and
  early/late hypotheses.
- **(b) `probe40b-ceiling.docx`** (34 probe paras) + `probe40b.py` +
  `probe40b-manifest.json` + `probe40b-wc.pdf` (46 pp). WC predictions
  (`probe40b-predictions.json`): **34/34 classified, 12 floor / 22 ceiling**.
  B1 sweep (bold 39.902, SA16 1.5× bold): landed at **fixed φ 0.07** (not the
  designed 0.05 — the temhid pages paginated one jump further), vmod
  0.009–0.119: **floor at 0.009/0.019/0.029, ceiling at 0.039+** — the R1
  edge 0.0325 is straddled exactly. B2 sweep (fixed φ 0.02, page top):
  floor at 0.005/0.015/0.025, **ceiling at 0.035+** — same clean straddle.
  B3 (+2 pattern, sb=0, sa=0): chains floor, floor, ceiling (3rd heading
  vmod 0.038–0.039 at φ 0.05) for both 26.602 and 30.592; isolated
  mid-page headings ceiling (vmod 0.108, φ 0.07); isolated top headings
  floor (vmod 0.015, φ 0.02). WC predicts **no +2 anywhere** — the Word
  run will say whether Word does +2 on these patterns.
- No probe spacing adjustment was needed: both sweeps straddle 0.0325 and
  every 40a design cell is covered. Probe files stay in scratch only (§35).

## 6. What remains / next step (Round 41)

- **The package is not dead — it is gated.** The phase model, R1 and the
  gate are implemented, tested and measured (commits a–d remain in history
  under the revert); what they need is the missing discriminator, and that
  is exactly what the probe40 Word run settles: Group-B 20.970 (does Word
  drop table-above bullets and floor body-above ones? does early/late
  position matter?) and the ceiling edge (is 0.0325 the true vmod edge at
  fixed phase? do keepNext chains / isolated headings get +2?).
- **Next step:** run probe40a + probe40b in Word 2013 in the guest when the
  user approves the guest run (same blocked-workflow approval as probe34),
  read the Word decisions per para, and re-fit: if the Word run confirms a
  Group-B discriminator (e.g. table-above → DROP), the phase model can ship
  with that gate and the 7 false DROPs disappear; if it confirms the R1
  edge and no +2, R1 ships as measured. Re-ship only when a variant
  measures **0 pages regressing in SSIM by >0.002**.
- Also outstanding from round 39: the probe34 Word run (still blocked) and
  the 6 +2 headings (probe40b B3 is the designed test for them).
- The 2026-12-04 daily Command Center log confirmation is STILL
  OUTSTANDING — held per the no-report-between-rounds order; send it when
  100% is reached or he asks.
