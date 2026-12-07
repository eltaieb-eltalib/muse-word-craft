# fixes-round70.md — Round 70: φ≠0.10 body gate (found, shipped, then REVERTED per ship rule) + R59 refined LTR candidate re-examined on exact r68 inputs

## 0. Verdict up front

1. **Step 1 — blk278/280 over-drops: φ≠0.10 rule found, implemented, measured, then REVERTED.** The rule is correct on the phase scale (Tm error 0.08 → 0.04 on all 14 matched moved lines, 0 FP on the full corpus) but the ship arbiter says otherwise: **p81 regressed −0.0033 at 150-dpi SSIM, past the 0.002 ship threshold — so the rule is reverted, per the ship rule, with no override.** The mechanism is understood (see §4): the engine's non-drop floor is the const-phase grid point, +0.04 pt above Word's phase-grid point; blk207's floored baseline (599.54) crosses the pixel boundary Word's baseline (599.50) sits just below, so its glyphs hint one row lower and the page reads worse in pixels even though it is closer in Tm. The phase-scale fix is real but invisible-to-negative in rendered pixels — because the floor is +0.04 off Word, not exact. The real fix is a different change (floor to the solved-phase grid, §6) — a Round 71 candidate, not bolted on here. **Engine stays r68.**
2. **Step 2 — R59 refined LTR candidate re-examined on exact r68 inputs: reproduces, still far from the ship gate, NO clean branch found — STOP, do not ship.** Refined candidate 684/869 = 78.7% (687/878 = 78.2% with the SM strict-LTR cells included). POM cells reproduce R59 exactly; POM body FULL 259/313 and V2b 229/313 reproduce; doc2 strict-LTR corrected to 0 (not 1 — the 'x' cell sits in an explicitly RTL `w:bidi` paragraph). Seven branch candidates tested (B1–B7), all fail. Decision table in §5.
3. **Probes: jc=both + probe51ceil still await their Word runs.** No Word PDF for either exists anywhere in the workspace.
4. **Host incident:** a VM replacement mid-round wiped `/usr/share/fonts` (all counts 0) and the pip packages (PyMuPDF, scikit-image). Fonts reinstalled from `~/workspace/fonts/` (md5s verified) + `fc-cache` (SA 2, Carlito 4, TNR 4, Arial 4); scikit-image 0.26.0 + PyMuPDF reinstalled. The φ-rule renders and SSIM measurements were made before the replacement and are unaffected (files on disk, md5s verified after).

## 1. Step 1 — blk278/280 over-drops on p95

### 1.1 Correction discovered this round (record it)

`r54a_joint.json`'s `r1` is the R54 **model** (corrected DROP band T=0.066 on solved-phase vmod, plus a ceil branch the engine does not have), and `drop_fires` is `drop_fires_solved` (R45/R46: solved-phase vmod < 0.06). **Neither is the r68 engine.** The engine (`flow.rs` `first_baseline_drops` / `chunk_baseline_shift`, GRID_PHASE = 0.02 const) drops iff its legs pass with const-phase vmod (vmod02) < 0.06. Proof: blk280 has `drop_fires=False`, `r1=0`, but the r68 render sits exactly on the drop target (WC 688.10 = floor02 688.22 − 0.12). Round 69's lead scoring used r1 as "the engine" — its error-target scores were model-vs-Word, not engine-vs-Word.

The true engine step (computed from exact features with engine arithmetic: f32 `rem_euclid` legs + const-phase vmod in f64 with 1e-9 epsilon) was validated against the anchor-dump `shift` field on SM: **0 mismatches / 275, max diff 0.001004**. True engine ≠ r1 on 152/612 lines; ≠ drop_fires on 94/612. True-engine confusion on 612: TP 110, FP(dec 0) 27, FP(dec +1) 0, FN (missed drops) 36. (R54's "TP 51 / FP 9" was the model's, not the engine's.)

The phase-scale **error target** (eng − dec, rounded) is the correct decision target: the engine's baseline sits δ′ off the phase grid, and rounding accounts for it. δ′ = floor02 − phase_floor. (eng,dec)=(+1,+1): 42 lines are phantom ceils (δ′ ∈ {0.07, 0.09}, engine floors, Word also reads +1). (0,−1): 36 are true missed drops (engine floors). (−1,0): 27 over-drops, of which only 21 are real gate FPs — 6 are δ′-artifacts (δ′=−0.08, engine floored but eng rounds to −1; a gate refinement cannot fix them).

**Currentness vs r68 renders** (engine baseline vs render Tm within 0.05, same page): SM 275/275 current; doc2 only 77/337 current, 260 stale (R46-era v; pagination diverged from p11, first stale blk43 p11 'فهرس الجداول'). Scoring uses CURRENT lines only (352 = 275 SM + 77 doc2) unless stated. The 20.970 family is all SM (50/50), so unaffected by doc2 staleness. POM has no body first-line population in the 612-line joint json.

### 1.2 blk278/blk280 exact features (SM p95, pitch family 20.970, all legs pass)

| | blk278 | blk280 |
|---|---|---|
| v | 613.349 | 688.259 |
| pitch / pitch_mod | 20.970 / 0.0900 (+0.030 margin) | 20.970 / 0.0900 |
| asc_mod / desc_mod | 0.0170 / 0.0980 (+0.0020 to upper edge) | 0.0170 / 0.0980 |
| vmod02 / vmod_solved | 0.0090 / 0.0490 | 0.0390 / 0.0790 |
| φ / δ′ | 0.1 / +0.04 | 0.1 / +0.04 |
| allow_drop / jc / bold | True / both / False | True / both / False |
| single_line / para_lines_all | True / 1 | False / 2 |
| lines_above / keepNext | 21 / True | 22 / False |
| prev_dec / next_dec | 0 / 0 | 0 / 0 |
| first_class | arabic | other (bullet) |

Engine drops both, dec=0, error −1 each. Render: Word 613.30 = phase floor exactly; WC 613.22 = drop target exactly. Word 688.18 = phase floor; WC 688.10 = drop target.

**20.970 family (n=50):** drops at vmod02 0.007/0.037/0.041/0.049/0.050 (9 legs-1111) + 7 missed drops at vmod02 ≥ 0.06 (engine floors, err +1); floors at 0.007–0.117 fully interleaved. blk257 vs blk268: same vmod02 0.007, φ 0.02, nl/la/keepNext/jc — one floors, one drops (mini-inseparability, like blk191/192).

### 1.3 Threshold sweep (0.001 resolution, current 352 lines, error target, recomputing eng per candidate)

- vmod-T best 13 fixed / 74 broken; vmod bands best 13/68; solved-vmod T best 13/79; R54-model shape (both<T) best 14/16 at T=0.074; pitch_mod/asc/desc edges 13/87, 13/87, 18/94. Two-hole vmod band [0.008,0.010)+[0.038,0.040): 2 fixed / 1 broken. φ<0.06: 10/8; φ<0.03: 10/26.
- **ONLY clean candidate: φ ≠ 0.10** (equivalently φ < 0.08; equivalently on droppers δ′ == +0.04; equivalently v > 586.15 on the page): **fixed=9, broken=0, targets 2/2 on current 352; fixed=16, broken=0 on full 612** (9 current + 7 stale doc2). Fixed lines: SM blk43 p13, blk44 p13, blk58 p15, blk83 p18, blk152 p53, blk207 p81, blk278 p95, blk280 p95; doc2 blk258 p66 (current) + blk207 p46, blk237 p62, blk354 p97, blk372 p100, blk410 p105, blk424 p106, blk426 p106 (stale). All δ′=+0.04, all v ∈ (586, 720], pitch families 39.785 (5) and 20.970 (3 SM + doc2 39.785), lines_above 12–22. Census: Word drops ZERO of 146 body lines at φ=0.10 in the joint corpus (dec ∈ {2:5, 1:13, 0:26} among 44 φ=0.10 lines); Word drops by φ: {0.02:95, 0.05:32, 0.07:19, 0.10:0}; engine drops at φ=0.10: 16, all wrong. POM body: φ rule 0/0 vacuous (engine drops no POM body line at φ=0.10; also the snap never runs for LTR paragraphs — `flow.rs` emit gates on `self.pl.rp.bidi`, so POM body is doubly out of scope; its 4 Word dec=−1 at φ=0.10 are LTR phase-scale artifacts — that population has dec −4..+1 — and POM-body currentness vs r68 render was only 119/313 because my computed baseline wrongly assumed the gate applies to LTR lines).
- Cells regularity (cells69.json, r68 dumps): SM in-gate Word drops 0/86 at φ=0.10; engine over-drops 15 at φ=0.10. Doc2: 0 in-gate Word drops at all. POM cells: 8 in-gate Word drops at φ=0.10 — but phase-scale dec is INVALID for LTR cells (standing lesson 8: POM LTR cells don't follow the phase grid, median Word−WC −0.217), so those are artifacts, not genuine drops. Hypothetical cell-gate φ exclusion would fix 15 SM cells / 0 broken — **BANKED as a follow-up, NOT implemented this round** (different gate function, separate decision table needed; task scope is the body gate).

### 1.4 Separator hunt (40+ predicates, current 352)

Real over-drops: 13 (9 at φ=0.10 + 4 remaining: blk228 p85, blk257 p92, blk261 p92, blk283 p96 — share no single tested feature). True drops: 72 (φ: 0.02:61, 0.05:10, 0.07:1, 0.10:0). Only 0-FP predicates: φ≠0.10 / v>586.15 / δ′==+0.04 (same 9 lines). Narrower 0-FP fits fix only the 2 targets: lines_above≥20 (2/0), chunk_idx≥10 (2/0) — strictly worse. lines_above≥12: 10/3 (breaks blk247/252/262). δ′>0: 9/15 — must be exactly +0.04. Everything else breaks ≥1. The 4 remaining FPs stay open.

### 1.5 Decision table (Step 1, written before implementing)

| Check | Result |
|---|---|
| Floors blk278+blk280 | PASS (both err −1→0, render-verified in §2) |
| 0 FP SM body | PASS (8/0 current; 8/0 full SM) |
| 0 FP doc2 body | PASS (1/0 current; 8/0 full incl. stale) |
| 0 FP POM body | PASS vacuous (0/0; snap never runs for LTR) |
| Word drops at φ=0.10 on RTL docs | 0/146 body + 0/86 SM cells — categorical |
| Population stable | PASS — φ is a discrete phase-grid value (no rounding); boundary B3=586.15 is a model boundary, not a fitted number |
| Mechanism | PARTIAL — δ′ story (on droppers φ=0.10 ⟺ δ′=+0.04; engine's drop point floats 0.04 above Word's phase-grid drop point; all true Word drops land at δ′≤0); no causal mechanism proven for WHY Word never drops there; the 4 remaining FPs (δ′≤0) show δ′ alone doesn't fully explain Word's decision |
| No other single feature does better | PASS |
| Distinguished from stopped carve-out / 30.592 lead | φ rule is a discrete phase-band exclusion at a structural grid boundary, cross-family, cross-document, 16/0 — not a 0.001-wide window in a continuous variable, not a pitch threshold fit on n=25 with no mechanism |

## 2. Step 1 — implementation, measurement, and REVERT

### 2.1 What was implemented (then reverted)

`crates/layout/src/flow.rs`: added `solved_grid_phase(v: f64) -> f64` (origin 83.6, period 167.5, steps [0.03, 0.02, 0.03], rounded to 2 decimals, doc comment with R51/R70 evidence) and gated the drop in `chunk_baseline_shift`: `allow_drop && first_baseline_drops(...) && (solved_grid_phase(v64) - 0.10).abs() > 1e-9`. Body gate only — `cell_first_baseline_drops` / `cell_baseline_shift` untouched. `first_baseline_drops` signature unchanged.
`crates/layout/src/tests.rs`: §29 test `bottom_phase_band_first_baseline_never_drops` (exact blk278 v=613.349→613.34, blk280 v=688.259→688.22, controls blk268 v=127.947→127.82, blk272 v=298.737→298.58). Verified: passes WITH fix; FAILS without fix (stubbed the phase condition with `&& false`, test failed, restored via /tmp/flow.rs.r70bak, `git diff` confirms restoration, no stray stash).
Checks with the fix in place: `cargo fmt --all --check` clean; `cargo clippy -p wordcraft-layout --all-targets -- -D warnings` clean; `cargo test -p wordcraft-layout`: 939 passed, 3 failed — the 3 pre-existing i18n failures, unrelated.
Release build r69: `pgrep` confirmed VM down immediately before; 14m 52s; new binary md5 `b6c9aa308cd70dc9cbe143941fa98d63` (r68: `a42bdec44c1e0a1a90f9dad537e2a7d8`).

### 2.2 Fire verification (Tm-diff r68 render → r70 φ-rule render; `r70d_verify.py` → `r70d_verify.out`)

Exactly the predicted chunks moved, all +0.12, no line-count change (no reflow), nothing else moved. SM 16 lines: p13 2 (blk43/44 first lines), p15 3 (blk58 first line + its 2nd line + a WC-only extra Tm 1.72 below it), p18 3 (blk83's 3 lines on p18, pitch 39.785 — its p19 continuation chunk has φ=0.02 and did not move), p53 2 (blk152's 2 lines on p53), p81 2 (blk207's 2 lines on p81), p95 4 (blk278, blk280 + its 2nd line + a WC-only extra Tm 1.18 below it). Doc2 15 lines: p44 2, p60 2, p64 1, p65 2, p95 2, p98 2, p103 2, p104 2.
Moved lines vs Word (absolute Tm error): **14 better, 0 worse, 2 no Word counterpart** — every matched line improved 0.08 → 0.04 (e.g. blk278 613.22→613.34 vs Word 613.30; blk207 599.42→599.54 vs Word 599.50). The 2 unmatched lines (p15 626.22, p95 689.28) are pre-existing WC-only extra Tm's (a run rendered 1.18–1.72 pt below its line's baseline; Word has no line there) that moved with their chunks; the φ rule did not create them (they exist in r68 too; p95 has another, 662.40, that did not move).
Renders: SM 100 pp, md5 `0fe8aae900bbfaf8ba199c0ed3127b6c` (differs from r68 `8a88b649…`, as expected); doc2 105 pp, md5 `85579db8c63780612680693b23ad4ea4` (differs from r68 `5d03d508…`); POM 48 pp, md5 `1b424195…` (IDENTICAL to r68 — the gate never fires for POM, as predicted).

### 2.3 SSIM before/after — the ship-rule trigger

| dpi | mean r68 → r70 | min | regressions >0.002 | improvements >0.002 |
|---|---|---|---|---|
| 150 | 0.9822 → 0.9822 (Δ 0.0) | 0.9632 → 0.9632 | **1: p81 −0.0033** | 0 |
| 300 | 0.9829 → 0.9829 (Δ 0.0) | 0.9659 → 0.9659 | 0 (p81 −0.0012, p13 −0.0014, p18 −0.0012, p95 −0.0001) | 0 |

Target pages (150 dpi): p12 0.9723→0.9723, p78 0.9848→0.9848, p87 0.9735→0.9735, p88 0.9740→0.9740, p89 0.9756→0.9756, p91 0.9632→0.9632, **p95 0.9809→0.9809** — the target page did not improve at all. Every page except p81 has delta exactly 0.0 at 150 dpi.

**The ship rule triggers: p81 regressed −0.0033 at 150 dpi (> 0.002) ⇒ REVERT.** No override was adopted; the rule was not changed.

### 2.4 Why p81 regressed while Tm improved (mechanism, measured)

Pixel check on the target pages (150 dpi, `r70d_verify.py`): p95/p13/p18/p53 are **pixel-identical** between the r68 and r70 renders (r68-vs-r70 mean|d| = 0.0000) — the 0.12 pt moves are below the 150-dpi hinting quantum (1 px = 0.48 pt), so they change no pixel at all. Only p81 changed (r68-vs-r70 mean|d| = 0.2484), and only in **line 1's band**: 5,449 differing pixels (>10), y 1228–1256, x 151–1125; line 2's band (y 1283–1303) has ZERO differing pixels. p81 mean|d| vs Word got worse (1.0750 → 1.2740) and SSIM fell −0.0032.
The mechanism is a pixel-boundary crossing: line 1's baseline in px (150 dpi, 1 pt = 2.0833 px) is Word 599.50 → 1248.96, r68 599.42 → 1248.79, r70 599.54 → 1249.04. Word and r68 sit on the SAME side of the 1249.0 boundary; r70 sits on the opposite side, so its glyphs' anti-aliasing coverage flips and the line renders one row lower than Word's. Line 2 (620.42 → 1292.54, 620.54 → 1292.79) crosses no boundary and renders identically.
Root cause: **the engine's non-drop floor is the const-phase grid point, +0.04 pt above Word's phase-grid point** (blk278: engine floor 613.34 vs Word 613.30; blk207: 599.54 vs 599.50). The φ rule moves the line from the drop (Word −0.08) to the floor (Word +0.04) — closer in Tm, but the floor is still not Word's position, and on a line whose baseline sits just below a pixel boundary the +0.04 overshoot flips the hinted row. At 300 dpi the same crossing gives p81 −0.0012 (below threshold) — consistent, smaller at higher DPI.
Consequence: the phase-scale "fix" (err −1→0, Tm 0.08→0.04) is real in Tm but **invisible-to-negative in rendered pixels**, because the floor position itself is +0.04 off Word. The p95 SSIM staying at 0.9809 (delta 0.0) while its two over-drops were "fixed" is the same fact from the other side: those lines were already within a fraction of a pixel of Word, and the fix moves them within a fraction of a pixel on the other side.

### 2.5 Revert (per ship rule)

Reverted with `git checkout -- crates/layout/src/flow.rs crates/layout/src/tests.rs` (the φ gate was the only tracked change in either file); `git diff` empty afterwards; no trace of `solved_grid_phase` / `bottom_phase_band_first_baseline_never_drops` remains in the tree. The §29 test was removed with the fix it tested (it asserts the reverted behavior; keeping it would fail). Checks after revert: fmt clean; clippy clean; `cargo test -p wordcraft-layout`: **938 passed, 3 failed** (the same 3 pre-existing i18n failures) — back to the r68 numbers exactly.
Revert rebuild: `pgrep` confirmed VM down immediately before; exit 0, 16m 15s, binary md5 `a42bdec44c1e0a1a90f9dad537e2a7d8` — **byte-identical to the r68 binary** (deterministic rebuild of the r68 tree).
Revert verification (`r70z_revert_check.py` → `r70z.out`): SM 100 pp, md5 `8a88b64936fab55df1294d2c7207666b` (IDENTICAL to r68); doc2 105 pp, md5 `5d03d5086fc90c20c0cb377ca5b1c8e0` (IDENTICAL to r68); POM 48 pp, md5 `1b424195e359937d6a17963c147b478b` (IDENTICAL to r68); SSIM 150 dpi mean 0.9822 with **zero** nonzero per-page deltas vs the r68 baseline; 300 dpi mean 0.9829 with **zero** nonzero deltas. **The revert is confirmed at every level: source, binary, renders, SSIM.**

## 3. Step 2 — R59 refined LTR candidate re-examined on exact r68 inputs

Script: `~/workspace/r70-scratch/r70b_ltr.py` (→ `r70b.out`, 211 lines). It rebuilds the LTR populations from the CURRENT r68 anchor dumps with exact inputs (POM/SM/doc2 cells via r69a-style `build_cells` extended to store raw Word Tm + `wc_first`, plus docx join for font/size/bold/bidi via the style hierarchy; dedups to unique cells).

### 3.1 Populations re-derived (exact r68 inputs)

- **SM:** 548 rows, 546 unique (2 repeated-header fragments tbl25 r1). LTR loose 341, **strict 9**, bold strict 0, bidi 422. Fonts: Simplified Arabic 540, Calibri 8. All size 11. The 9 strict-LTR cells reproduce R60 exactly (tbl25 r2–r9 c0 Roman numerals i–vi, viii, ix + r6 c1 'Abstract').
- **doc2:** 498 rows, 474 unique (24 repeated-header fragments, Likert tables). LTR loose 241, **strict 0**, bold strict 0, bidi 498. **Correction to R60: doc2 has ZERO strict-LTR cells, not 1.** R60's 'x' (tbl42 r2 c1) sits in an explicitly RTL paragraph (all 474 doc2 cell paragraphs carry `w:bidi`), and under strict UAX #9 + paragraph direction an explicit `w:bidi` overrides the first-strong-character rule — the cell is RTL-base. (The same logic already made R60's 26 bold digit cells RTL-base; it just wasn't applied to the 'x' cell.)
- **POM:** 571 rows, 567 unique + 4 page-split continuation fragments (tbl230 r3, tbl242 r6, tbl292 r4, tbl292 r16 — exactly R60's four). LTR loose 560, strict 255, bold strict 74, bidi 1. Sizes 14/11/10/9. Fonts: Times New Roman 570, Arabic Typesetting 1 (the Basmala cell — excluded from scoring, font unknown to the rule).
- **POM body:** 313 lines. Currentness verified against the r68 POM render AND the Word PDF: **313/313 for both** — Word Tm (v_ex − dys[0]) matches the Word PDF on the same page, and the natural v matches the r68 render (LTR body lines take NO snap — the engine applies no shift — so the render baseline is the natural v). The body population is on exact current inputs. (My earlier POM-body currentness figure of 119/313 was measuring the wrong thing — the DROP-gate baseline, which never applies to LTR lines.)
- Font gaps (measured from the installed TTFs with fontTools): Times New Roman 87/2048, Simplified Arabic 0/2048, Carlito 0/2048, Arial 67/2048. TNR gap/2 = 0.297 @14 pt, 0.234 @11 pt; bold correction 33/2048×size.

### 3.2 Re-scores (Tm-exact: |nearest_grid(v−off) − Word| ≤ 0.005, origin 83.5)

**POM cells (560 with fragments / 556 deduped) — reproduce R59 EXACTLY:**

| Variant | with-frag | deduped |
|---|---|---|
| V0 in-table→0 | 69/560 (12.3%) | 69/556 (12.4%) |
| V1 gap/2 | 356/560 (63.6%) | 356/556 (64.0%) |
| V2 gap/2−33u | 400/560 (71.4%) | 400/556 (71.9%) |
| V2b gap/2, bold→0 | 425/560 (75.9%) | 425/556 (76.4%) |
| REFINED (regular→gap/2; bold→0) | 425/560 (75.9%) | 425/556 (76.4%) |
| FULL (body rule applied to cells = V0) | 69/560 | 69/556 |

The 4 fragments contribute 0 exact under every variant (same numerators deduped). V0 69/560 (12.3%) is REFUTED as a general rule again. **V2b 425/556 = 76.4% reproduces exactly.**

**POM body (313) — reproduces R59's numbers once the variant definitions are read exactly:**

| Variant | Score |
|---|---|
| FULL (= R59's "V2": in-table→0 + option + bold→gap/2−33u) | **259/313 (82.7%)** ✓ reproduces |
| V2b_R59 (in-table→0 + option + bold→0) | **229/313 (73.2%)** ✓ reproduces |
| REFINED_R59 (option + bold→0 if in-table else gap/2−33u; regular→gap/2) | 259/313 (82.7%) — identical to FULL on this population, because all 17 in-table body lines are bold (regular in-table = 0), so FULL's "regular in-table→0" branch never fires on a regular line |
| Plain V2 (gap/2−33u, no intab/option branches) | 205/313 (65.5%) — new number, R59 never reported the branchless version |
| Plain V2b (bold→0, no branches) | 181/313 (57.8%) — new number |

Note on definitions: R59's `off_body(r,'V2')` in `r59a2_body_v2b.py` IS the FULL rule (in-table→0 + option + bold-corr); R59's "V2 259/313" is the FULL score. My first pass implemented V2/V2b/REFINED without the intab/option branches (211/181/205) — corrected in Part 3 of the script. The 48-line gap between plain-V2 (205) and FULL (259) is exactly the in-table (17) + option (64, of which the branch fixes a net 31) lines. Body groups: option 64, in-table 17 (all bold), non-in-table bold 89, regular body 143.

**SM strict-LTR cells (9): 3/9 under EVERY variant** (SA gap 0 → off=0 for all). The 6 misses are all +0.120 (Word one step below the grid prediction); the 3 hits are exact. No variant distinguishes them.

**Combined (refined candidate, R59 definition):**

| Rule | Cells + body (+ SM-strict) | Score |
|---|---|---|
| REFINED (stated rule, applied uniformly) | 259 + 425 (+3) | **684/869 (78.7%) without SM-strict; 687/878 (78.2%) with it** |
| FULL-body + V2b-cells (= R59's 684) | 259 + 425 | 684/869 (78.7%) — reproduces EXACTLY |

R59's 684/869 reproduces exactly as FULL-body + V2b-cells. The uniformly-applied stated refined rule gives the same 684/869 on cells+body (because REFINED_R59 ≡ FULL on the body population, §3.2) and 687/878 when the 9 SM strict-LTR cells are included (only 3/9 exact, diluting slightly). **Either way: ~78–79%, far from the 0-error ship gate.**

### 3.3 Failure-mode tables (exact inputs)

**POM cells under V2b (best cell variant): 131/556 miss (23.6%).** By bold×size: regular 9 pt 24/120 (20%), regular 10 pt 28/64 (44%), regular 11 pt 66/268 (25%), regular 14 pt 4/26 (15%), bold 9 pt 0/8 (0%), bold 10 pt 4/12 (33%), bold 11 pt 3/56 (5%), bold 14 pt 2/2 (100%, n=2). By pitch family: 10.349 → 24/128 (19%), 11.499 → 32/76 (42%), 12.649 → 69/324 (21%), 16.099 → 6/28 (21%). Miss magnitudes: +0.12 ×96, −0.12 ×32, +0.14 ×3. By row position: first row 9/78 (12%) vs later rows 122/478 (26%).
**POM body under FULL (best body variant): 54/313 miss (17.3%).** By group: option 12/64 (19%), TOC table 3/17 (18%), **2.x.1 7/7 (100%)**, bold other 8/82 (10%), regular body 24/143 (17%). By pitch family: 15.869 → 3/13 (23%), 18.513 → 51/278 (18%), 21.158 → 0/21 (0% — already exact), 23.803 → 0/1. Miss magnitudes: −0.12 ×18, +0.12 ×35, +0.14 ×1.

### 3.4 Branch hunt (B1–B7) — all negative

- **B1 — body 2.x.1 (n=7, 7/7 miss under FULL):** all 7 are bold 14 pt subsection headings ("2.1.1 Distinguishing Pain…", etc.), dy0 +0.136…+0.247, FULL err +0.12 each. **No constant offset fixes all 7** (sweep ±0.120 pt at 0.001 steps: none). The needed offsets (mod 0.12) span 0.007…0.090 with no pattern (vmod02 0.030 → 0.090 twice, but 0.085 → 0.075 vs 0.086 → 0.016 — same vmod02, different needed offset). No vmod02 rule either. Dead.
- **B2 — cells pitch 11.499 (n=76, 32 miss):** gap/2 fixes 12 but breaks 8; off=0 breaks 36; off=gap/2−33u fixes 4 breaks 40. No clean offset. Dead.
- **B3 — cells first row (n=78, 9 miss):** first-row cells are predominantly bold header cells (off=0 under V2b already); off=0 fixes 0 breaks 0, off=gap/2 breaks 69. No clean branch. Dead.
- **B4 — cell vmod02 bands:** [0.02,0.04) is the clean-zero zone (0/80 miss — reproduces R60 exactly). Other bands: [0.00,0.02) 14/119, [0.04,0.06) 25/109, [0.06,0.08) 25/66 (all +0.12), [0.08,0.10) 43/77 (56%, mixed +27/−16), [0.10,0.12) 24/105 (all +0.12). The pure-sign bands would need a step-down branch that breaks their 41/81 hits. Snap-boundary scatter (R60's conclusion), no clean branch. Dead.
- **B5 — SM strict-LTR 9 cells:** vmod02 of hits 0.037, 0.037, 0.067; misses 0.097, 0.007, 0.067, 0.097, 0.097, 0.007 — vmod02 0.067 is BOTH a hit (r9) and a miss (r5). Interleaved, no band separates. Dead.
- **B6 — body regular-body misses by size:** 12 pt 3/13, 14 pt 21/130 — no size separator. Dead.
- **B7 — cells regular 10 pt (n=64, 28 miss):** offset sweep — no alternative offset fixes ANY of the 28 misses (off=0, gap/2−33u, gap all break 36/36 hits). Dead.

### 3.5 Decision table (Step 2, written before implementing — nothing was implemented)

| Check | Result |
|---|---|
| Refined candidate reproduces on exact r68 inputs | PASS — 684/869 (78.7%) exactly as FULL-body + V2b-cells; 687/878 (78.2%) with SM-strict |
| POM cells reproduce | PASS — V0 69, V1 356, V2 400, V2b 425 /560, exact |
| POM body reproduces | PASS — FULL 259/313, V2b_R59 229/313 |
| Any variant at 0-error on the full LTR population (878) | FAIL — best is 687/878 (78.2%), 191 lines wrong |
| Any new branch clean (0 FP) | FAIL — B1–B7 all fail (best: B2 fixes 12 breaks 8) |
| Cross-document transfer | FAIL — SM strict-LTR 3/9 under every variant; doc2 strict-LTR is 0 cells; V2b does not transfer to body (229 vs FULL 259) |
| **Ship a 78–83% rule** | **NO — STOP.** The ship gate is 0-error; a rule wrong on 1 in 5 LTR lines is not shippable. |

## 4. Step 3 — probes

- jc=both: workspace-wide `find` for `*probe64both*word*` returned nothing; `~/workspace/r64-scratch/` contains only `probe64both.docx` (md5 d55863dc…), `probe64both-wc.pdf`, `r64b_readout.py`, `r64c_matrix.json`. `r64b_readout.py` still reports no Word PDF. **No M1–M8 verdict, no per-space stretch. Still awaits its Word run.**
- probe51ceil: workspace-wide `find` for `*probe51ceil*word*` returned nothing; `~/workspace/r51-scratch/` contains only `probe51ceil.docx`, `probe51ceil-wc.pdf`, `probe51ceil-decision-matrix.json`. **Still awaits its Word run.**
- Neither probe was run in Word (out of scope; needs a separate coordinator with the user's fresh confirmation).

## 5. Ship / SSIM / doc2 (final state = r68)

**Engine stays r68.** The φ rule was implemented, measured, and reverted in this round; the reverted tree is byte-identical to the r68 tree (`git diff` empty; HEAD still b25edf1, Round 69 measurement-only commit). Revert verification: reverted binary md5 `a42bdec44c1e0a1a90f9dad537e2a7d8` (byte-identical to r68); SM 100 pp md5 `8a88b649…`, doc2 105 pp md5 `5d03d508…`, POM 48 pp md5 `1b424195…` (all identical to r68); SSIM 0.9822 @150 / 0.9829 @300 with zero nonzero per-page deltas vs the r68 baselines.
Doc2: 105 pp vs Word 107 (accounting unchanged: −2 front matter = tbl42 spill +1, tbl44 second page +1); POM 48 pp. The doc2 gap is still the front matter, needing the jc=both wrap mechanism — probe still awaits its Word run.

## 6. Root causes per SM page (r68, unchanged — renders back to r68)

- **p91 (0.9632):** item-cell first lines (Tables 11/12 heading area) + paren-font residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; digits match exactly) — NO layout fix exists.
- **p87 (0.9735) / p88 (0.9740) / p89 (0.9756):** Likert table pages; 6 dropped line-2s — CLOSED as a fixable item in Round 68 (conjunction refuted on the error target); residual is center-cell placement at vmod ~0.09–0.12 + number pitch; R60 adds snap-boundary scatter, not a row-top effect.
- **p12 (0.9723):** dec=+1 CEILs; blk35 unreachable — CLOSED as a fixable item in Round 68.
- **p78 (0.9848):** blk191 inseparable R1 FP; blk192 gains a k=1 step anomaly; pair still inseparable for a first-line branch.
- **p95 (0.9809):** blk278 + blk280 over-drops (phase-scale error −1 each) + δ scatter. NOT blk272 — the engine DOES drop blk272 (Round 69 correction). **Round 70 addendum:** the over-drops are real on the phase scale, but the engine's floor sits +0.04 above Word's phase-grid floor, so "fixing" them by flooring moves the lines from Word−0.08 to Word+0.04 — closer in Tm, invisible in pixels (p95 SSIM unchanged at 0.9809), and harmful where a baseline straddles a pixel boundary (p81). The p95 deficit is δ scatter + the +0.04 floor offset, not just the two over-drops.

## 7. What remains / next step

1. **Round 71 candidate (banked lead, needs a parent judgment call — it changes the floor for every floored line, not just φ=0.10): floor to the solved-phase grid.** In `chunk_baseline_shift`, the non-drop target is currently `floor` = the const-phase (φ=0.02) grid point. Word's baselines sit on the solved-phase grid (φ per R51). Replacing the non-drop target with the phase-grid floor would put blk278 at 613.30 (= Word exactly, Tm err 0.00), blk207 at 599.50 (= Word exactly, same pixel row — no p81 regression), and every floored line exactly on Word's grid instead of +δ′ above it. This is a bigger change than the φ gate (it moves every floored line by −δ′, up to 0.08 pt) and needs its own decision table (score on the error target + SSIM at both dpis + the pixel-boundary analysis) before implementing. The φ gate itself stays reverted; a phase-grid floor would subsume it (at φ=0.10 the phase floor IS the non-drop target, so the gate becomes unnecessary).
2. **Banked cell-φ exclusion (from §1.3):** a φ≠0.10 gate on `cell_first_baseline_drops` / `cell_baseline_shift` would fix 15 SM cells / 0 broken (hypothetical, needs its own decision table; different gate function). Note the same +0.04 floor caveat applies — cell floors also sit on the const-phase grid.
3. **The 4 remaining body over-drop FPs** (blk228 p85, blk257 p92, blk261 p92, blk283 p96) stay open — no tested feature separates them.
4. **LTR: no shippable rule.** The refined candidate (78.7%) and FULL (82.7% body) stay banked. Any future LTR attempt must start from the failure modes in §3.3 (the 2.x.1 7/7 miss with no constant fix; the [0.02,0.04) clean zone vs mixed-sign other bands) and explain why a 0.12-step grid with ±0.005 tolerance leaves 131/556 cells and 54/313 body lines wrong — the residual looks like snap-boundary scatter, not a missing offset.
5. **Probes:** jc=both + probe51ceil still await Word runs via a separate coordinator with the user's fresh confirmation.
6. **Doc2:** whole remaining gap is the front matter (tbl42 spill +1, tbl44 second page +1), needing the jc=both wrap mechanism.
7. **Standing corrections recorded this round:** (a) `r54a_joint.json`'s `r1`/`drop_fires` are the R54 model / solved-phase values, NOT the r68 engine — Round 69's lead scoring measured model-vs-Word. (b) Doc2 strict-LTR is 0 cells, not 1 (the 'x' cell is RTL-base by explicit `w:bidi`). (c) POM-body currentness is 313/313 when measured correctly (natural v, no snap for LTR). (d) The engine's non-drop floor sits +δ′ above Word's phase-grid floor — the φ-rule revert turned on this fact.

## 8. Host incident (Round 70)

A host VM replacement mid-round (between the φ-rule measurement and the pixel analysis) wiped `/usr/share/fonts` (all `fc-list` counts 0) and the pip packages (PyMuPDF, scikit-image). Recovery: fonts reinstalled from `~/workspace/fonts/` (md5s verified: SA dd1e2ecd…, SA-Bold 55f991fd…, TNR 01d51f02…/a0ca394c…/4e082879…/325b7ab3…) + `fc-cache` (SA 2, Carlito 4, TNR 4, Arial 4 verified); `pip3 install --break-system-packages scikit-image==0.26.0 PyMuPDF` (plain `pip3 install` fails: PEP 668 externally-managed environment). The φ-rule renders and SSIM measurements predate the replacement and are unaffected (render md5s re-verified after). The r70 release binary (`b6c9aa30…`) and the repo survived (both in `~/workspace`).

## 9. Files

- Scratch (NOT committed, §35): `~/workspace/r70-scratch/` — `r70a_blk278.py`, `r70a_family.json`, `r70a_sweep.out`, `r70a_validate.json`, `r70a4_phi.py`, `r70a4.out`, `r70a_hunt.out`, `r70b_ltr.py` + `r70b.out` (211 lines) + `r70b_counts.json`, `r70c_tmdiff.py` (superseded — imports `raw_tm` from `tm_extract`, which doesn't export it), `r70d_verify.py` + `r70d_verify.out` (Tm-diff + Word-error + pixel evidence for the revert), `r70y_measure.py` + `r70y.out` (φ-rule SSIM), `r70_build.out` (φ-rule build, 14m 52s), `r70b_build.out` (revert build, 16m 15s), `r70z_revert_check.py` + `r70z.out` (revert verification), `sm-r70.pdf` (φ-rule render, md5 `0fe8aae9…` — kept as evidence), `doc2-r70.pdf` (md5 `85579db8…`), `pom-r70.pdf` (md5 `1b424195…`), `ssim150-r70.json`, `ssim300-r70.json`, `cells70.json`, `dpi150/r70/`, `dpi300/r70/`, `sm-r70rev.pdf` (md5 `8a88b649…`), `doc2-r70rev.pdf` (md5 `5d03d508…`), `pom-r70rev.pdf` (md5 `1b424195…`), `ssim150-r70rev.json`, `ssim300-r70rev.json`, `dpi150/r70rev/`, `dpi300/r70rev/`.
- Committed: `fixes-round70.md` (this file) + `FIDELITY-LOG.md` entry. No engine files changed (revert restored the r68 tree byte-identically).

## 10. Checks

- `pgrep qemu` empty before the φ-rule build, before the revert build, and at round end (VM never touched).
- Reference md5s verified at round end: SM docx `99c2d9b9…`, doc2 docx `50d2bb09…`, POM docx `e7a5bbfa…`, SM Word PDF `bc2d013b…`, doc2 Word PDF `fad9e569…`, POM Word PDF `9b034af0…` — all unchanged.
- Fonts verified at round end: SA 2, Carlito 4, TNR 4, Arial 4. PyMuPDF + scikit-image 0.26.0 present.
- `git show --stat` verified before committing (engine files: none — revert restored them; commit is report + log only).
