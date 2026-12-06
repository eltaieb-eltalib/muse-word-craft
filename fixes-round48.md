# Round 48 — LTR anchors, probe34 readout rules, 26.602 drift, and the break-inflation fix

Measurement + one engine fix. Engine r61 (`de92185`) → r62 (this round).
**Result: the 10 pt first-baseline bug is fixed and ships (0 pages regressed at
150 dpi). Everything else is banked measurement — no other engine change.**

## 0. What shipped

One fix in `crates/layout/src/para/lines.rs` (`Breaker::extents`): a manual line
break (`<w:br/>`, page break, column break) no longer contributes its run's
ascent/descent to the line's extents. The run holding a break may carry the
paragraph mark's formatting (a run with no `rPr` inherits it), and that taller
face inflated the line. A line of only a break still takes the mark's height
through the existing empty-line fallback, as an empty paragraph does.

§29 test: `a_manual_line_break_does_not_inflate_its_line_with_a_taller_break_run`
in `crates/layout/src/tests.rs` — verified it FAILS without the fix (first
baseline 14 vs 10) and passes with it.

Checks: `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout
--all-targets -- -D warnings` clean (only pre-existing unused-workspace-
dependency warnings); full layout suite 934 passed, 3 failed — the same 3
pre-existing failures, verified to fail identically without the change
(`auto_hyphenation_breaks_long_words`,
`fragmented_hidden_text_lays_out_like_the_visible_text`,
`hyphenation_and_proofing_follow_each_runs_language` — hyphenation/proofing
needs craft-i18n language data, absent here).

## 1. LTR anchor work (POM +0.315 median offset)

### 1a. Drift model: REFUTED
dy0 vs lines_above: slope 0.0007, corr 0.042 — flat. No per-line drift.

### 1b. Pitch correction to 18.48: REFUTED
Word's within-chunk TNR14 steps are 18.48 (51×) and 18.60 (19×) — grid
quantized, mean 18.513 = WC's pitch. The correct pitch mechanism is grid
quantization of the chain (RTL-style), which does not change first baselines.

### 1c. Phase-grid snap for LTR first baselines
floor_phased(v) alone: POM Tm-exact 84/313 (vs r61 4/313). With the
(both/either) first-line rule on top: 44/313 — the rule hurts on POM, because
POM dec is −2/−3 for body lines (the offset dominates the grid decision).

### 1d. The real effect: per-paragraph TYPE offset
Body dy0 ≈ +0.28–0.33, headings ≈ +0.03–0.10. Transitions: bold→regular
+0.274 (n=66), regular→bold −0.327 (n=51), bold→bold +0.034,
regular→regular −0.006. Bold is NOT the variable (regular '4.x' Heading1
headings have LOW dy0, +0.05–0.10). Intermediate: bold '2.x.1' sub-headings
+0.17–0.25; bold sa=8.0 median +0.195 (n=7); regular sa=2.0 (questionnaire
options) median +0.409 (n=64). TNR bold/regular font metrics are identical
except typo asc (33 units = 0.226 pt, wrong sign) — no font metric explains
the ~0.28 split. Mechanism unresolved.

### 1e. Split-half validation of a per-type offset rule
dy0_pred per (bold, sa) cell + nearest phased-grid point:
- bold-only: 102/149 (68.5%) and 105/164 (64.0%) Tm-exact on held-out pages.
- (bold, sa): 119/149 (79.9%) and 129/164 (78.7%); median |err| 0.000.
- (bold, sa, sb): 120/149 and 134/164 (81.7%).
- floor/nearest-grid alone: 29/149, 29/164 (~18%). Baseline r61: 4/313 (1.3%).
The rule VALIDATES (79–82% Tm-exactness, held out) but is a fit, not a
derived law — the (bold, sa) cells are type proxies, and it is POM/TNR14-
specific. NOT shipped: it does not meet the CLEAN gate (0 errors), and there
is no POM SSIM baseline to confirm the visual improvement. Banked as a
candidate; a mechanism ships only if it improves POM substantially with 0
regressions on SM/doc2 first lines (the rule is LTR-gated, so SM/doc2 RTL
anchors would not move; doc2's single Latin first line is the only exposure).

## 2. probe34 readout — corrected rules

### 2a. Corrected DROP band (per-cell table, §A)
Single edge T = 0.066 on phased vmod separates ALL §A DROP rows from FLOOR
rows, except bold rows blocked by the desc gate (desc_mod 0.047 < 0.05).

| pitch class | DROP at vmod | FLOOR at vmod | edge |
|---|---|---|---|
| 39.785 reg (pm 0.065, am 0.035, dm 0.088) | 0.045, 0.065 | 0.085, 0.105 | (0.065, 0.085] |
| 39.902 bold (pm 0.062, dm 0.047) | — | 0.045, 0.065 | desc gate blocks DROP |
| 20.970 reg (pm 0.090, am 0.017, dm 0.098) | 0.027, 0.047 | 0.067, 0.087 | (0.047, 0.067] |
| 21.032 bold (pm 0.032, dm 0.032) | — | 0.027, 0.047 | pitch + desc gates block DROP |
| 30.502 reg (pm 0.022) | — | 0.045, 0.065 | pitch gate blocks DROP |
| 30.592 bold (pm 0.112, dm 0.047) | — | 0.045, 0.065 | desc gate blocks DROP |

The engine gate (vmod < 0.06) is too low: Word DROPs A16-150-reg at phased
vmod 0.065 where WC floors. The new edge is a SINGLE number (T ≈ 0.066),
not pitch-dependent, on phased vmod.

### 2b. High-vmod ceiling rule — (both/either), T = 0.066
DROP iff bands() & allow_drop & vmod02 < T & phased < T; CEIL iff non-bands
& (vmod02 > T | phased > T).
- SM first lines: 243/275 step-correct (88.4%) vs r61 166/275 (60.4%); 5
  regressions, 82 fixes.
- doc2: 270/337 (80.1%) vs r61 208/337 (61.7%); 29 regressions, 91 fixes.
- Ceiling branch alone: SM catches 56/64 +1s, misses 8, FP 12 (7 on dec=0,
  5 on dec=+2); doc2 catches 73/84, misses 11, FP 33 (22 dec=0, 1 dec=−1,
  10 dec=+2); POM catches 14/14, FP 198 (54 dec=0, 19 dec=−1, rest on
  dec=−2/−3) — the ceiling rule must NOT be applied to LTR until the offset
  is fixed.
- Missed SM ceilings (8): blk35, blk108 (39.902 bold, vmod 0.037 — the
  bold-low ceiling cases); blk180, blk181, blk188, blk190 (30.592 bold, low
  vmod); blk194 (30.502 reg, vmod 0.015/phased 0.055); blk259 (20.970 bold,
  vmod 0.107 — a bands line at high vmod that CEILs, where the DROP branch
  only returns 0).
- NOT shipped: 5 SM / 29 doc2 regressions vs r61 on decision data — does not
  meet the CLEAN gate. Banked. (An SSIM-validated attempt would need a parent
  judgment call to relax the decision-data gate; the ship rule itself is
  unchanged.)

### 2c. Cell ROLE discriminator
Role from the docx: header = the table's first row (row 0; in the SM thesis
carries `w:tblHeader`, in probe34 marked only by `tblLook firstRow=1`);
item = all other rows. (vAlign does NOT define the role: SM data tables have
ALL cells `vAlign=center`, header row included — only `tblHeader`/row 0
separates them.)
- probe34-B, 30 non-number cells: role rule 0 errors; engine r61 12 errors
  (6 false drops on items at vmod 0.017/0.027; 6 missed ceilings at
  0.097/0.117).
- Header rule: DROP iff vmod < T_h, T_h ∈ (0.037, 0.067]; else FLOOR.
  (Headers DROP at 0.017/0.037, FLOOR from 0.067.)
- Item rule: NEVER drop; CEIL iff vmod > T_c, T_c ∈ (0.067, 0.097]; else
  FLOOR. (Items FLOOR at 0.017/0.027/0.047/0.067, CEIL at 0.097/0.117.)
- At the same vmod the roles behave oppositely: vmod 0.017 header DROPs
  (p28) while item FLOORs (p25); vmod 0.117 header FLOORs (p30) while item
  CEILs (p27). vmod alone cannot separate them.
- NOT shipped: in probe34-B row-0 == vAlign-top and rows 1–3 ==
  vAlign-center, so row-index vs vAlign is CONFOUNDED, and the SM tables sit
  exactly on the confound (row-0 + center). A separating probe is needed
  (probe33 variant (b): all vAlign=top — designed, Word run exists, readout
  not yet done). The thesis Table 7 row-1 item cell (vmod 0.049) FLOORs,
  consistent with the item rule; no thesis header-cell first-line Word data
  exists yet (cell lines unmeasured on all three documents).

### 2d. Number-cell pitch — component NOT exactly identified
Word's number-cell pitch is EXACTLY 18.00 pt (18/18 cells, 6 pages) vs WC's
15.48 (Carlito 115%: 15.442). The font size is genuinely 11 pt (Word PDF Tf
11.04). In body text (§C) Word's Calibri 11 at 115% is 15.44–15.46 = WC's —
so the 18.00 is a CELL effect (vAlign=center, 2 lines via `<w:br/>`), not a
font metric. WC's number first baseline is 2.76 too low (142.34 vs 139.58);
the second baselines coincide within 0.24.
- Candidates, both off: (Calibri asc 10.474 + SA desc 5.258) × 1.15 = 18.09
  (0.09 off); line height + before + after = 15.442 + 1.0 + 1.35 = 17.79
  (0.21 off). The exact component is OPEN — needs a targeted probe (a
  vertically-centered Calibri cell with varying before/after would separate
  the two candidates). WC uses Carlito's hhea (1950/−550, gap 0) for the
  number pitch; Word's 18.00 matches no Calibri/Carlito metric.

### 2e. 10pt first-baseline-only — SOLVED, shipped (see §0)
WC 0.74 too low on 10 pt Latin first baselines (81.48 Word vs 82.22 WC);
pitch matches after step 1 (rendered steps [12.24, 12.12, 12.24, 12.24]).
Root cause, traced to the exact component: the `<w:br/>` cluster ending the
first line takes the paragraph mark's style (Times New Roman 11 pt in
probe34: asc 10.270, desc 2.379 — verified from the empty-paragraph anchor
row, block=2), and `extents()` let that ascent inflate the line: asc 10.270
instead of the 10 pt Calibri/Carlito ascent 9.521 (+0.749), pitch field
12.955 instead of 12.207 (+0.748). Proven by a minimal-docx experiment with
the prebuilt binary: WITH the break asc=10.270/pitch=12.955/v=82.270;
WITHOUT the break asc=9.521/pitch=12.207/v=81.521; 11 pt control with a
break is unaffected (run asc 10.474 > mark asc 10.270). The fix (§0) removes
the break clusters from the extent accumulation.

## 3. 26.602 last-line drift — verdict: NOT a general Word behaviour
doc2 blk107/110/127/144/147 (+0.19..+0.24 on the last line; n=3 chunks
+0.13..+0.16, n=2 chunks +0.05..+0.08 — i.e. ~+0.069/line, growing with n).
probe34-A (16 pages, 6 classes: 150%/115%, reg/bold, SA16): per-line dys
oscillate ±0.15 (grid wobble) with NO upward trend and NO last-line
elevation (last-line dys −0.15..−0.03, including the BOLD 150% pages, where
a bold-pitch drift would put line 7 at ~+0.71). The drift does NOT reproduce
in any tested class. It is confined to the single-spaced bold 26.602 class
(the ONE class probe34-A never tested — all its classes are 115%/150%) and/or
the doc2 list-item context, and its per-step size (0.069) matches no font
metric. Most probable: document-specific (single-spaced bold + list context)
or an alignment artefact in the pagination-divergent region (WC p16 vs Word
p20). A targeted probe (probe34c: single-spaced bold SA16, 7 lines) would
close it definitively. NO engine change follows from it.

## 4. Re-measurement (r61 → r62, Phase-11 style, 150 + 300 dpi)

Render: release binary rebuilt 2026-12-06 (14m 34s; VM confirmed down,
`pgrep` exit 1, before the build). Fonts verified present before measuring
(Simplified Arabic Regular+Bold, Carlito 4 faces, Times New Roman 4 faces).
Reference md5s verified unchanged (docx `99c2d9b9…`, Word PDF `bc2d013b…`).

| metric | r61 | r62 | delta |
|---|---|---|---|
| pages | 100 | 100 | 0 |
| SSIM mean @150 dpi | 0.9821 | **0.9822** | +0.0001 |
| SSIM mean @300 dpi | 0.9829 | **0.9829** | +0.0001 |
| SSIM min @150 dpi | 0.9626 (p91) | **0.9632** (p91) | +0.0006 |
| SSIM min @300 dpi | 0.9643 (p87) | **0.9659** (p87) | +0.0016 |
| pages regressing >0.002 @150 dpi | — | **0** | — |
| pages improving >0.002 @150 dpi | — | **4** (p86–89) | — |
| pages regressing >0.002 @300 dpi | — | **0** | — |

**Ship rule: PASS — 0 regressions at either DPI. The fix SHIPS.**

The fix moves exactly the pages it should: only p86–89 change by ≥0.001
(the table pages whose cell first lines contained break runs), +0.0023 at
150 dpi and +0.0015–0.0017 at 300 dpi. Everything else is unchanged to
4 decimals except p91 (+0.0006 / +0.0005). probe34 re-render confirms the
root cause is gone at the PDF level: C10-100 first baseline 81.5 (Word
81.48; r61 was 82.22).

Evidence: `~/workspace/r48-scratch/r48p_measure.py`,
`ssim150-r48.json`, `ssim300-r48.json`, `sm-r48.pdf`, `probe34-r48.pdf`,
`dpi150/r48/`, `dpi300/r48/` (renders, not committed).

### Root cause per worst page (measured evidence)

| page | r61 150 dpi | r62 150 dpi | r61 300 dpi | r62 300 dpi | cause |
|---|---|---|---|---|---|
| p91 | 0.9626 | 0.9632 (+0.0006) | 0.9707 | 0.9712 (+0.0005) | Item-cell first lines (Round 42: Tm-exact 0/5 in r61 → 5/5 in r41b). Still worst at 150 dpi; the break fix helps only +0.0006 — the remaining gap is the cell first-line rule (§2c), not break inflation. |
| p87 | 0.9712 | 0.9735 (+0.0023) | 0.9643 | 0.9659 (+0.0016) | Table page; same cause as p91. Still worst at 300 dpi. |
| p88 | 0.9717 | 0.9740 (+0.0023) | 0.9661 | 0.9678 (+0.0017) | Same as p87. |
| p12 | 0.9723 | 0.9723 (0.0000) | 0.9739 | 0.9739 (0.0000) | Solved-phase floor for blk38/39 sits 0.07/0.04 pt below r61's constant-phase floor (Round 42); fixed by the banked G5 ceiling (§2b), not by this fix. |
| p78 | 0.9848 | 0.9848 (0.0000) | 0.9837 | 0.9837 (0.0000) | blk191, the inseparable R1 false positive (Round 42 §2.3) — genuine regression under r41b at both dpis. Untouched by this fix. |
| p95 | 0.9809 | 0.9809 (0.0000) | 0.9749 | 0.9749 (0.0000) | blk272, the lost true DROP (Round 42 §2.4); the 150-dpi r41b regression was a rasterization artifact. Untouched by this fix. |

## 5. What remains / next step
- (both/either) first-line rule + ceiling: banked, needs a parent judgment
  call to relax the decision-data gate for an SSIM-validated attempt, or a
  refinement that removes the 5 SM / 29 doc2 regressions.
- LTR per-type offset rule: banked (79–82% Tm-exact held out); needs a
  mechanism (not a fit) and a POM SSIM baseline.
- Cell ROLE: banked (0/30 on probe34-B); needs the separating probe (row-0
  vs vAlign) and thesis header-cell Word data (ANCHOR-CELL + Word baselines).
- Number-cell pitch: open (candidates 0.09 / 0.21 off); needs a targeted probe.
- 26.602 drift: needs probe34c (single-spaced bold SA16).
- +2 first-line headings (6 SM + 10 doc2, unpredicted, all quadrants): still
  unexplained.

## Files
- Engine: `crates/layout/src/para/lines.rs` (fix), `crates/layout/src/tests.rs` (test).
- Round-48 scripts: `fixes-round48/scripts/` (r48b–r48p).
- Scratch: `~/workspace/r48-scratch/` (r48*.py + .out, r48o.out, r48n.out,
  test34.pdf, c10a_br/c10b_nobr/c11a_br docx+pdf, sm-r48.pdf, dpi150/dpi300).
