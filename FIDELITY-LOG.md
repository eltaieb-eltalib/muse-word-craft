## 2026-12-07 — Round 75: first-glyph ink alignment decision table — NOT CLEAN — STOP, do not implement — ENGINE STAYS r69

Report: `fixes-round75.md`. **Engine stays r69: measurement-only round — the decision table failed at step 1 for the global first-glyph shift, so no prototype was built, no engine change was made, and no release build was run.** Full table in `~/workspace/r75-scratch/decision-table.md`. **M1 (Word shifts every RTL line so the first glyph's ink touches the edge) is REFUTED on SM body:** on 33 truly-full justified body lines with first-glyph shortfall 0.5–5.55 pt, Δright mean −0.21 (M1 predicts +4.90), slope Δright ~ wc_short = **−0.038** (M1 = 1.0); 137 genuine body lines with wc_short ∈ [0.5,7]: Δright mean +0.06; all 1286 genuine body-para RTL lines: Δright mean −0.35, median +0.08. Word's ink falls short of the edge by the SAME amount as WC's. **M2/H0 (no global shift) CONFIRMED** (SM body; POM control: 1250 LTR lines, Δleft mean +0.01, 0 with |Δleft|>0.5). SM LTR outliers are whole-line footnote shifts (+5.3 both edges), not first-glyph effects. **The R74 residuals are re-explained — three of four are NOT first-glyph effects:** `يعملون بها` −6.41 and `قائمة الملاحق`/`قائمة المصادر` −5.00/−4.95 are **word-order reversal artifacts** (Word renders those paras LTR, WC renders RTL — a different glyph sits at the edge). Only `والمبيعات` −2.24 and header fragment `ةح` −1.04 are genuine first-glyph effects, narrow (nominal tables only) with **no clean rule**: char-level, Word's و is at the nominal box-left (WC applies HarfBuzz's waw GPOS xoff −2.34), Word's ا/ل sit at shaped positions (ا→ل gap 3.35 ≈ shaped 3.31, not nominal 8.10), Word's م and everything left of it sit at nominal positions (≤0.10) — but حة is shaped for ح only and المقدمة shows nothing (Δright +0.09); only the waw has a nonzero xoff. Banked as a narrow nominal-scope lead (parent judgment), NOT implemented. **MAJOR FINDING — the reversal mechanism is run-level `w:rtl`:** 300-dpi pixel crops + a tiling census prove Word 2013 lays out multi-word lines in doc2's front-matter index tables (tbl42/44/46) and certain headings/dividers in LTR word order; WC lays them out RTL. R74's "front matter matches exactly" holds for breaks/widths only, NOT positions. LTR-rendered paras' Arabic runs LACK `w:rtl` (tbl42/44/46 cell runs `['rFonts','b','sz']` only); RTL-rendered paras' runs HAVE `<w:rtl/>`; paragraph `w:bidi` is present on BOTH and does NOT determine direction. Census: doc2 **83 paras lack `w:rtl`** (49 in-table + 34 body); **SM 0** (explains zero reversal in SM); **POM 1** (the Basmala). Same text, different orientation on different pages (`الدراسات السابقة` LTR p15 vs RTL p20). The reversal fix (run-level `w:rtl` → direction) is a SEPARATE mechanism needing its own decision table/round — **Round 76 candidate**, do NOT bolt it on here. Measurement corrections: `r75e`'s uharfbuzz RSB prediction had a glyph-order bug (for RTL, `glyph_infos[0]` is the LAST logical char; the first glyph is `glyph_infos[-1]`) — the decisive SM test measures the shortfall directly from the PDFs and is unaffected; `r75c`/`r75c2` reversal tests are superseded (wrong), `r75d_tile.py` v2 is the correct tool. Probes: no Word PDF for probe64both or probe51ceil — both still await their Word runs. SSIM unchanged by construction (0.9822 @150 / 0.9829 @300, min 0.9632 p91, SM 100 pp, doc2 107 pp, POM 48 pp, 0 regressions); renders md5-verified unchanged; all six reference md5s unchanged; VM never touched (up the whole round — a build would have been blocked in any case). The φ gate stays reverted; solved-phase floor stays CLOSED (Round 71); no CEIL branch; no banked lead adopted.

# FIDELITY-LOG.md — WordCraft / Word 2013 Arabic fidelity work log

A running log of the work done in this repository to make WordCraft match
Microsoft Word 2013 for Arabic research documents. New entries go on top.
All numbers below were measured, never invented; the reference is always
real Word 2013 (never LibreOffice).

## 2026-12-07 — Round 74: nominal advances for tables holding a justified paragraph (doc2 front matter) — SHIPPED as r69

Report: `fixes-round74.md`. **Engine r68 → r69: the doc2 front-matter gap is closed — doc2 105 pp → 107 pp = Word's 107 pp.** Decision table first (full table in `~/workspace/r74-scratch/decision-table.md`): the Round 63 banked jc=both "stretch" mechanism is **REFUTED** — Word's inter-word spaces in these cells are explicit `[()] TJ` runs ~5.04 pt wide (natural space 5.078 pt), and Word's ink equals the NOMINAL (cmap/hmtx) sum on every measured row (single-line tbl44 rows match nominal to ≤0.18 pt; bold singles exact: `المقدمة` 43.0 = nominal-bold 42.98, `الموضوع` 56.45 = 56.55, `النتائج` 53.6 = 52.75). The real mechanism: for complex-script text in a table holding a justified paragraph, each cluster's layout advance is the nominal advance (sum over its characters of `face.advance(face.glyph_for(ch))`), while the drawn glyphs stay the shaped forms, positioned at nominal-advance origins (plus the shaper's x_offset); justification is unchanged. Scope is rule (B) — the table contains at least one jc=both paragraph — the narrowest of three extensionally-identical rules (A: tblStyle TableGrid; C: fixed layout + jc=both); it touches nothing else in the corpus (SM 0, POM 0, doc2-body 0 jc=both table paras). The causal reason Word uses nominal advances here is UNKNOWN (a correlate, exact on this corpus, may mis-fire on unseen documents). Implementation (`crates/layout/src/para/builder.rs` `apply_nominal_advance` + `nominal` flag per segment; `ParaEnv.nominal_advances` threaded through `Ctx`/`para_env`/`para_key`/cache `Key`; `table.rs` `table_uses_nominal_advances` + save/restore in `layout_table_rows`; `measure_table_columns` uses the same model): clippy cognitive-complexity 33/30 and too-many-arguments on the first cut were fixed by extraction, not silencing. Two §29 tests, each verified to FAIL with its function stubbed (`nominal_advance_moves_glyphs_to_nominal_origins`, `nominal_advances_scope_is_tables_holding_a_justified_paragraph`). Checks: fmt clean, clippy clean, `cargo test -p wordcraft-layout` **940 passed / 3 failed** (the 3 pre-existing i18n failures; 938 + 2 new). Release build exit 0, 13m 51s (retry — the first attempt was interrupted by a runtime restart/host replacement with no binary produced), binary md5 **`f2f89dc646cb742101590be415168564`**. Measurement (`r74z_measure.py`): SM **100 pp, md5 `8a88b649…` byte-identical to r68**, SSIM **0.9822 @150 / 0.9829 @300, 0 regressions, 0 improvements, all 100 per-page deltas exactly 0.0**; doc2 **107 pp, md5 `9f25d350…`**; POM **48 pp, md5 `1b424195…` byte-identical**. Front-matter verification: all 62 lines (tbl42 28 + tbl44 34) match Word exactly — same characters, same baselines (dy mean −0.08…−0.10 pt), same breaks, including every predicted wrap (tbl42 r13/r15; tbl44 r6/9/10/11/12/13/14/15/16); justified lines match Word's ink to ≤0.6 pt; front-matter SSIM @150 dpi p9 0.8810, p10 0.9951, p12 0.8498, p13 0.9489 (dense pages lower: sub-pixel baseline offset + last-line ink shortfall + glyph rendering). **Residual (new lead, not a ship-blocker): first-glyph shaped-ink shortfall on last lines** — the advances are proven correct (inter-word gap exactly the 5.08 pt space; nominal `يعملون بها` 77.38 vs Word ink 77.48), but the shaped glyphs' ink does not fill their nominal advance boxes at the word's entry side: `يعملون بها` −6.41 pt, `قائمة الملاحق`/`قائمة المصادر` −5.00/−4.95 pt (whole line), `والمبيعات` −2.24 pt, header fragment `ةح` −1.04 pt. A fix would align the first glyph's ink to the line edge — a global RTL change needing its own decision table; do NOT bolt it on here. Probes: no Word PDF for probe64both or probe51ceil anywhere in the workspace — both still await their Word runs. Host incident: the runtime restart mid-round was a host replacement that wiped `/usr/share/fonts` (all counts 0) and pip packages; fonts reinstalled from `~/workspace/fonts/` (md5s verified) + `fc-cache` (SA 2, Carlito 4, TNR 4, Arial 4), scikit-image 0.26.0 + PyMuPDF reinstalled; the first SM render after the restart was 109 pp (font fallback) and was discarded. VM never touched; all six reference md5s unchanged. The φ gate stays reverted; solved-phase floor, any CEIL branch, and all banked leads stay banked.

## 2026-12-07 — Round 73: mechanism hunt for the two fitted pitch-family CEILs + the 4 over-drop FPs — NO mechanism found — STOP, do not implement — ENGINE STAYS r68

Report: `fixes-round73.md`. **Engine stays r68: measurement-only round — no mechanism was found, so no prototype was built, no engine change was made, and no release build was run.** The hunt tested ~90 NEW engine-computable predicates (paragraph style, font size, line spacing, prev/next paragraph context, chunk position, transitions, run fonts — never tried in R68/R72), all pairs and triples over them, a phase-jump-straddle hypothesis, 2-D continuous scans, and a full run-font census, on the error target, CURRENT lines only (352 = 275 SM + 77 doc2 current; true r68 engine re-validated: 0 mismatches / 275 vs the anchor-dump `shift` field). **Best FP=0 single covering the families: `line_tw==480`, TP 10/62 — which IS the 53.047 family itself** (double spacing, doc2 dedication/acknowledgment pp4–5). **Pairs: 4,804 with FP=0; best family coverage among them 10/22** (all via `line_tw==480`); every pair covering all 22 family lines has FP ≥ 121. **Triples: 2,089 with FP=0; best family coverage 10/22**; every triple covering 22 has FP ≥ 129. **Phase-jump straddle: REFUTED** (best variant TP 15/62, FP 19/190, covers 2/12 of the 30.592 family). **2-D continuous scans: degenerate only** (best FP=0 point TP 11, a fitted constant in disguise). **Run fonts: all Simplified Arabic**; the two H-bases are NOT different fonts (asc 18.875 in both; desc 7.727 vs 7.648), and H is not a function of (size, bold). **blk35 stays unreachable** (new observation only: blk34's runs carry no explicit `sz` vs blk35's `szs=(32,)` — that marks the FLOOR of the minimal pair, not the ceil). **New exact structural fact (banked): pitch = (asc+desc) × m, exactly — max |H·m − pitch_ex| = 0.0000 pt over all 352 lines** (m = line_tw/240, auto → 1.15) — but no (H, m) cell separates ceils from floors (m=1.15 ceils 30.592/30.502/21.032 but floors 20.970 at 1/50; m=1.5 ceils 39.902 at 19/84 but never 39.785 at 0/148; m=2.0 and m=1.25 are clean only at n=10 and n=2). A THIRD clean pitch family was found in passing: 33.154 (2/2, doc2 p6 abstract/keywords, line_tw 300) — same fitted-constant class, n=2. **`gap` provenance tested and EXCLUDED** (same-page gap == (v_cur−v_prev)−pitch_prev only 109/193; not (v_cur−v_prev) 0/193, not sb+sa 55/193 — Word-Tm-derived). **The 4 over-drop FPs (blk228/257/261/283): full phase-scale drop-gate variants all fail** (best τ=0.01: 3 fixed / 11 broken; τ=0.06 "fixes" 4/4 only by un-dropping all 72 correct drops). **One clean partial exception emerged and is BANKED, not shipped (parent judgment call): don't-drop `bold AND vmod_ph<0.01` — fixed 3/4 (blk228/257/261), broken 0 on the full error target, 0 BAD pixels @150/@300 (1 GOOD @150, 3 GOOD @300)** — n=3, no causal mechanism, leaves blk283 (bullet line, not bold, vmod_ph 0.057). Probes: no Word PDF for probe64both or probe51ceil anywhere in the workspace — both still await their Word runs. SSIM unchanged by construction (0.9822 @150 / 0.9829 @300, min 0.9632 p91, SM 100 pp, 0 regressions); doc2 carried at 105 pp (accounting unchanged, −2 front matter). No host incident this round (fonts SA 2, Carlito 4, TNR 4, Arial 4; PyMuPDF + scikit-image 0.26.0 present; no reinstall needed). VM never touched; all six reference md5s unchanged; no engine files changed.

## 2026-12-07 — Round 72: CEIL-branch decision table — general branch NOT CLEAN — STOP, do not implement — ENGINE STAYS r68

Report: `fixes-round72.md`. **Engine stays r68: measurement-only round — the decision table failed at step 1 for the general CEIL branch, so no prototype was built, no engine change was made, and no release build was run.** The R54 model's ceil branch, re-derived from exact r68 inputs and scored as an addition to the true r68 engine (re-validated against the anchor-dump `shift` field: 0 mismatches / 275), CURRENT lines only (352 = 275 SM + 77 doc2 current; 260 stale doc2 lines excluded), in four implementations: **V1 (const-phase +0.12): fixed 54, broken 38** (breaks all 28 phantom ceils by overshooting them to eng +2, plus 10 correct floors); **V2 (phase-grid +0.12): fixed 52, broken 9** — the best general variant; the 9 broken are all (0,0) floors (SM blk1/3/81/191/211, doc2 blk1/4/5/32) and the 28 phantom-ceil fires are harmless under V2 (eng stays +1, move +0.03/+0.05 toward Word); **V3 (const-phase +0.24): fixed 6, broken 38; V4 (phase-grid +0.24): fixed 8, broken 38.** The engine-gate reading of the R54 branch (predicate on all engine non-drops, ignoring the drop-candidate exclusion) is far worse (V1 57/120, V2 53/91) — the literal reading's exclusion is load-bearing. **T-scan** (T ∈ {0.05…0.10} × {OR, vmod02-only, vmod_ph-only, AND}): no clean point anywhere; best cell is AND at T=0.10 with 12 fixed / 28 broken; the missed-ceil and correct-floor vmod ranges overlap completely (missed ceils vmod02 0.0010–0.1190; correct (0,0) floors 0.0010–0.1186). **Exact-inputs correction:** `v_ex` (features45 path) differs from `f32(v)` (anchor-dump path) by up to 5.035e-04 — all exact quantities here use `v64 = f32(v)`, the validated engine input; the R54 4-decimal rounded legs give identical verdicts, so rounding changes nothing. **Pixel-boundary analysis confirms the error target for the general branch:** R1-literal V2 moves 137 lines (92 first lines + followers): **9 BAD vs 32 GOOD @150 dpi; 13 BAD vs 47 GOOD @300 dpi** — the BAD lines are exactly the 9 (0,0) breakers (incl. blk191 p78 k=0, the minimal-pair floor); V1 is worse (19 BAD @150, 30 BAD @300). **The only 0-broken candidates are fitted pitch-family constants, and they fail the mechanism requirement — NOT adopted (parent judgment call):** the **30.592 lead V1: fixed 12, broken 0** on the true engine / current lines (R69's "10/0" was scored against the R54 model on all 612 lines) and pixel-clean (**0 BAD @150/@300**, 4 GOOD @150, 8 GOOD @300); a **new pitch-53.047 family V1: fixed 10, broken 0** (doc2 dedication/acknowledgment pp4–5, jc=both, not bold); their **union V1: fixed 22, broken 0, 0 BAD both dpis** (13 GOOD @150, 21 GOOD @300 over 26 moved lines). None fires on blk35, none explains why Word ceils these pitch families while flooring 39.902/26.523/26.602 ones, and none covers more than 22 of the 62 missed ceils — R54's "does NOT ship" verdict on the fitted 30.592 threshold stands, and the 53.047 family is the same kind of object. **blk35 is CLOSED harder than R68 closed it:** the hunt (singles, threshold scans on 18 continuous features, ~1,200 pairs, triples/quadruples of blk35-true features) finds no predicate firing on blk35 with FP=0 that fires on anything else — the only FP=0 pair is "ends_colon AND sb==8" (TP 1/62, blk35 alone); all 29 FP=0 triples and 228 FP=0 quadruples are TP 1. New minimal pair **blk34/blk35**: identical on every measured feature (pitch 39.902, bold, single-line, keepNext, sb=8, phi 0.02, δ′=0) except vmod02 (0.015 vs 0.037) and text ("أولاً: الإطار المنهجي للبحث" floors, "1-1 تمهيد:" ceils); no vmod band separates them globally. Best FP=0 pairs overall are TP 12 via dy0 — but dy0 is Word-derived (the answer, not an engine input), so those pairs are circular and not implementable. Probes: no Word PDF for probe64both or probe51ceil anywhere in the workspace (workspace-wide find) — both still await their Word runs. SSIM unchanged by construction (0.9822 @150 / 0.9829 @300, min 0.9632 p91, SM 100 pp, 0 regressions); doc2 carried at 105 pp (accounting unchanged, −2 front matter). No host incident this round (fonts SA 2, Carlito 4, TNR 4, Arial 4; PyMuPDF + scikit-image 0.26.0 present; no reinstall needed). VM never touched; all six reference md5s unchanged; no engine files changed.

## 2026-12-07 — Round 71: solved-phase floor decision table — NOT CLEAN in any variant — STOP, do not implement — ENGINE STAYS r68

Report: `fixes-round71.md`. **Engine stays r68: measurement-only round — the decision table failed at step 1, so no prototype was built, no engine change was made, and no release build was run.** The proposal (in `chunk_baseline_shift`, replace the non-drop target — the const-phase φ=0.02 grid point — with the R51 phase-grid floor) was scored on the error target using the TRUE r68 engine (re-validated against the anchor-dump `shift` field: 0 mismatches / 275), CURRENT lines only (352 = 275 SM + 77 doc2 current; 260 stale doc2 lines excluded), in three variants: **A (as specified — non-drop target only): fixed 4, broken 30** (SM 3/23, doc2 1/7); **B (both targets on the phase grid): fixed 4, broken 45** (SM 3/38, doc2 1/7); **C (full phase snap — floor, vmod and drop target all on the phase grid): fixed 18, broken 44** (SM 18/37, doc2 0/7). **Two brief premises REFUTED:** (a) "the phase-grid floor subsumes the φ gate" is FALSE for the literal proposal — under A the drop gate is unchanged, so blk278/280/207 still drop and A fixes 0 of the 8 φ-rule lines (only C floors 6 of the 8, not blk278 — vmod_ph 0.049 < 0.06, still drops to 613.18 — or blk83); (b) "moves every floored line by −δ′, δ′ ∈ {0.00, 0.03, 0.05, 0.08}" is wrong — measured δ′ = floor02 − phase_floor ∈ {0, ±0.03, ±0.05, ±0.08, +0.04, +0.07, +0.09}; moves are −δ′ ∈ {−0.09, −0.07, −0.04, 0, +0.03, +0.05, +0.08}; **81 of the 122 moved first lines move UP**, max |move| 0.09 pt; 130 floored lines have δ′ = 0 and do not move. **Dominant breakage: the phantom ceils** — 28 current lines at (eng,dec) = (+1,+1), where the const-phase floor sits 0.07–0.09 above the phase floor and accidentally 0.03–0.05 pt from Word's CEILed position (phase_floor + 0.12); any floor-to-phase-grid change moves them a full step away (err 0 → −1). Variant B additionally breaks 15 dropped-but-eng-0 lines (their const-phase drop target rounds to step 0; the phase drop target does not). Variant C flips 47 drop decisions (21 stop dropping: 6 fix φ-rule lines, 15 already correct; 25 start dropping: 10 fix missed drops, 14 break floors, 1 unchanged) — the phase-vmod gate is a wash on flips alone. **Pixel-boundary analysis confirms the error target:** A moves 259 lines (122 first lines + followers): **23 BAD vs 2 GOOD @150 dpi; 48 BAD vs 3 GOOD @300 dpi**; C moves 397 lines: 24 BAD vs 22 GOOD @150 dpi; 53 BAD vs 38 GOOD @300 dpi. Anchors: blk207 under A does not move (599.42, 150-dpi row 1248 = Word's); under C it lands at 599.50 = Word exactly with matching rows — but C breaks 44 other lines; blk278 under C still drops to 613.18 and introduces a 300-dpi pixel mismatch (row 2554 vs Word's 2555); blk280 under C lands at 688.18 = Word exactly. **Mechanism (measured): the engine's error is not "the floor is δ′ above Word" — it is "Word sometimes takes a different grid point than the floor, and the engine has no CEIL branch."** Word sits at k=+1 on 84 current lines and k=+2 on 9; the floor change only addresses k=0, where the engine is already mostly right. **The solved-phase floor is CLOSED as a shippable change in all three variants; the φ gate stays reverted.** New observation for a parent judgment call (not started): the missed-CEIL population is now the largest single error class — 62 current lines at (0,+1)/(0,+2) need a CEIL branch (the R54 model had one; the engine never has); any future CEIL attempt must start from that population and explain blk35/p12 (closed R68). Caution recorded for the banked cell-φ exclusion: its "15/0" was scored on the phase scale only, without a pixel-boundary analysis or a phantom-ceil check — the same mechanism may apply to cells. Probes: no Word PDF for probe64both or probe51ceil anywhere in the workspace (workspace-wide find) — both still await their Word runs. SSIM unchanged by construction (0.9822 @150 / 0.9829 @300, min 0.9632 p91, SM 100 pp, 0 regressions); doc2 carried at 105 pp (accounting unchanged, −2 front matter). No host incident this round (fonts SA 2, Carlito 4, TNR 4, Arial 4; PyMuPDF + scikit-image 0.26.0 present; no reinstall needed). VM never touched; all six reference md5s unchanged; no engine files changed.

## 2026-12-07 — Round 70: φ≠0.10 body gate found, shipped, then REVERTED per ship rule (p81 −0.0033 @150 dpi); R59 refined LTR candidate re-examined on exact r68 inputs (reproduces, 78.7%, no clean branch) — ENGINE STAYS r68

Report: `fixes-round70.md`. **Engine stays r68: the φ≠0.10 body gate was implemented, measured, and reverted in this round; the reverted tree is byte-identical to the r68 tree (HEAD still b25edf1).** (1) blk278/280 over-drops: **correction first — `r54a_joint.json`'s `r1`/`drop_fires` are the R54 model / solved-phase values, NOT the r68 engine** (true engine step validated against the anchor-dump `shift` field on SM: 0 mismatches / 275; true engine ≠ r1 on 152/612, ≠ drop_fires on 94/612; confusion TP 110, FP 27, FN 36). Threshold sweep at 0.001 resolution on the error target (current 352 lines): only clean candidate **φ ≠ 0.10 — fixed 9, broken 0 (current); 16/0 on full 612** (Word drops 0/146 body lines at φ=0.10; engine dropped 16, all wrongly). Implemented as a gate in `chunk_baseline_shift` (`solved_grid_phase`, body gate only) with §29 test `bottom_phase_band_first_baseline_never_drops` (passes with the fix, fails stubbed). Release build r69 (14m 52s, binary `b6c9aa30…`). Fire verification (Tm-diff): exactly the predicted chunks moved, all +0.12, no reflow — SM 16 lines (p13/15/18/53/81/95), doc2 15 lines; moved lines vs Word: **14 better (Tm err 0.08 → 0.04), 0 worse**, 2 WC-only extra Tm's. **But SSIM: p81 regressed −0.0033 at 150 dpi (> 0.002 ship threshold), mean unchanged 0.9822 / 0.9829, target pages unchanged (p95 0.9809 → 0.9809) — so the rule was REVERTED per the ship rule, no override.** Mechanism (measured): the engine's non-drop floor is the const-phase grid point, +0.04 pt above Word's phase-grid point (blk278 floor 613.34 vs Word 613.30; blk207 599.54 vs 599.50); p95/p13/p18/p53 renders are pixel-identical (moves below the hinting quantum), but blk207's floored baseline (1249.04 px) crosses the pixel boundary Word's (1248.96 px) sits just below, so its glyphs hint one row lower (p81 mean|d| 1.075 → 1.274; only line 1's band changed, line 2's band zero). The phase-scale fix is real in Tm but invisible-to-negative in pixels — the floor is +0.04 off Word, not exact. **Round 71 candidate (banked, parent judgment call): floor to the solved-phase grid** (would put blk278 at 613.30 = Word exactly, blk207 at 599.50 = same pixel row). Also banked: a cell-gate φ exclusion (would fix 15 SM cells / 0 broken, hypothetical). The 4 remaining body over-drop FPs (blk228/257/261/283) stay open. (2) R59 refined LTR candidate on exact r68 inputs (script `r70b_ltr.py`): **reproduces — 684/869 = 78.7%** (FULL-body 259 + V2b-cells 425; 687/878 = 78.2% with the 9 SM strict-LTR cells). POM cells reproduce R59 exactly (V0 69, V1 356, V2 400, V2b 425 /560; same numerators deduped /556). POM body FULL 259/313 (82.7%) and V2b 229/313 (73.2%) reproduce; plain V2 205, plain V2b 181 (new). SM strict-LTR 9 cells: 3/9 under every variant (SA gap 0). **Correction: doc2 strict-LTR is 0 cells, not 1** — R60's 'x' cell sits in an explicitly RTL `w:bidi` paragraph (RTL-base by paragraph direction). POM body currentness 313/313 (Word Tm + natural v vs r68 render; LTR body takes no snap). Failure modes: cells under V2b 131/556 miss (worst regular 10 pt 44%, pitch 11.499 42%); body under FULL 54/313 miss (2.x.1 group 7/7, pitch 21.158 0/21). Branch hunt B1–B7 all fail (B1 2.x.1: no constant offset fixes all 7; B2 pitch 11.499: best fixes 12 breaks 8; B4 vmod02 [0.02,0.04) is the clean-zero zone, other bands mixed-sign — snap-boundary scatter). **STOP — do not ship a 78–83% rule.** (3) Probes: no Word PDF for probe64both or probe51ceil anywhere in the workspace — both still await their Word runs. (4) Host incident: a VM replacement mid-round wiped `/usr/share/fonts` (all counts 0) and pip packages; fonts reinstalled from `~/workspace/fonts/` (md5s verified) + `fc-cache` (SA 2, Carlito 4, TNR 4, Arial 4), scikit-image 0.26.0 + PyMuPDF reinstalled (`pip3 install --break-system-packages`; plain install fails, PEP 668). The φ-rule renders/SSIM predate the replacement and are unaffected (md5s re-verified). Revert checks: fmt clean, clippy clean, `cargo test -p wordcraft-layout` 938 passed / 3 failed (same 3 pre-existing i18n failures) — back to r68 numbers. Revert rebuild: exit 0, 16m 15s, binary md5 `a42bdec44c1e0a1a90f9dad537e2a7d8` — byte-identical to the r68 binary. Revert verification: SM 100 pp md5 `8a88b649…` (identical), doc2 105 pp md5 `5d03d508…` (identical), POM 48 pp md5 `1b424195…` (identical); SSIM 150 dpi mean 0.9822 and 300 dpi 0.9829 with zero nonzero per-page deltas vs the r68 baselines. VM never touched; all six reference md5s unchanged; doc2 carried at 105 pp (accounting unchanged, −2 front matter).

## 2026-12-07 — Round 69: carve-out + 30.592 lead re-tested on exact r68 inputs (both still unfitted); blk272 is NOT a lost DROP in r68 (correction) — ENGINE STAYS r68 (measurement-only)

Report: `fixes-round69.md`. **Engine stays r68: measurement-only round — no engine change, no fix shipped, no release build run (no render made; all measurements reuse the verified r68 dump renders, byte-identical to the r68 release renders).** (1) [0.037,0.038] no-drop carve-out re-tested on exact r68 inputs (SM 548 / doc2 498 / POM 571 cells, Word + engine first-line steps from raw Tm at 0.30 tolerance against the phase floor): in-window SM 14 (all in-gate; Word 12 floors, 2 ceils), doc2 4 (0 in-gate), POM 0. Error-target score **0-FP on all three (SM 12 fix / 0 break, doc2 0/0, POM 0/0) — but the window is STILL bracketed by drops on both sides on exact inputs** (SM nearest in-gate Word drops 0.034397 below, 0.039258 above; in-gate histogram spiky and non-monotone: 5/5 drops at [0.034,0.035), 0/14 in-window, 6 ceils at [0.038,0.039), 9/9 drops at [0.039,0.040)) **and the exact window holds a different population than the banked one (7 rows, not R57's 14 — the banked "14 over-fire rows" was a 3-decimal-rounding artifact; the edge is arbitrary anywhere in (0.036934, 0.038047))**. Decision table: NOT clean as a rule — STOP, do not implement; flagged as a parent judgment call (the 3-decimal version would score 20 fix / 0 break / 2 improved). (2) R54 30.592 lead re-derived from the exact full-precision joint data (612 first lines, SM 275 + doc2 337): **reproduces EXACTLY — 23/35 TP (A 13/16, B 10/19), 0 FP on C+D+E; error-target fixed 10 (SM 4, doc2 6), broken 0** — but the mechanism hunt on five never-tested features (lines_above, prev pitch family, next_dec, chunk line count, keepNext/keepLines) finds nothing: within the 25-line family there is only ONE floor line (blk191), every candidate either subsets the step-ups (lines_above≤1: 7/24, keepNext: 6/24, next_dec∈(1,2): 12/24) or fires on the floor too (bold 24/24, jc=both 20/24), and prev_pitch is missing for ALL 15 doc2 family lines. No replacement rule beats single_line (23/35, 0 FP). STOP — do not implement a fitted pitch threshold. Doc2 currentness: the 0-FP verdict is pagination-stable (firing set + dec are pagination-independent); only the doc2 fixed-count could shift B↔C under r68 pagination. (3) **blk272 CORRECTION: the engine DOES drop it in r68.** All four DROP-gate legs pass with the engine's own arithmetic (pitch_mod 0.090, asc_mod 0.017, desc_mod 0.098, vmod_eng 0.037 < 0.06; allow_drop=True), and the render proves it: Word p95 first baseline 298.61, WC 298.58 = the constant-phase drop target (floor 298.70 − 0.12); Word's is the phase drop target (+δ 0.03); phase-scale error 0. The standing "p95: blk272 lost true DROP" root cause (r41/r42-era) is stale. **The real p95 first-line errors are the blk278 + blk280 over-drops** (render-confirmed: blk278 Word 613.30 = phase floor vs WC 613.22; blk280 Word 688.18 vs WC 688.10; phase-scale error −1 each) plus δ scatter. In the 20.970 family the vmod leg is fully interleaved between drops (0.007/0.037/0.041/0.049/0.050) and floors (0.009/0.024/0.028/0.031/0.039/0.053/0.054/0.057/0.058) — no threshold shift separates; the desc gate is not the failing leg (0.098 inside the band), so no desc tabulation applies. Negative result — STOP. (4) Probes: jc=both readout still exits 2 (no probe64both-word.pdf); no probe51ceil-word.pdf anywhere — both still await their Word runs. SSIM unchanged by construction (0.9822 @150 / 0.9829 @300, min 0.9632 p91, SM 100 pp, 0 regressions); doc2 carried at 105 pp (accounting unchanged, −2 front matter). No host incident; fonts present start and end; VM never touched; all six reference md5s + release binary md5 (`a42bdec4…`) unchanged.

## 2026-12-07 — Round 68: line-2 drops re-derived from exact r68 inputs — conjunction REFUTED on the error target; p12 CEIL re-check negative — ENGINE STAYS r68 (measurement-only)

Report: `fixes-round68.md`. **Engine stays r68: measurement-only round — no engine change, no fix shipped, no release build run (debug build only, for the temporary anchor dump, reverted before commit).** (1) jc=both probe readout SKIPPED — no Word run has been done: no `probe64both-word.pdf` exists anywhere in the workspace (workspace-wide find returns only `probe64both.docx`, `probe64both-wc.pdf`, `probe64both-wc-predictions.json`) and `r64b_readout.py` exits 2 ("No Word run has been done yet"); no matrix verdict M1–M8 can be read. (2) Line-2 drops re-derived from the CURRENT r68 engine with exact 6-decimal anchor-dump inputs (dump re-applied to the current `table_flow.rs` only, debug renders byte-identical to the r68 release renders — SM `8a88b649…` 100 pp, doc2 `5d03d508…` 105 pp, POM `1b424195…` 48 pp — dump reverted before analysis): SM dump byte-identical to the r62 dump (0 ANCHOR-CELL diffs); rebuilt SM cell table (548 cells) identical to R58's on all 488 shared keys in every field the analysis uses, plus the 60 LTR col-0 TOC cells the old table missed. **The 6 drops are still exactly 6** (tbl234/237/240 r2/r3, pp87–89, dy2 = −0.120 exactly); v3.1 TP 6 / FP 109 on k=1 (116 on all 149 non-first); per-line projection MOVE 138/149, fix 6, 132 new regressions — identical to R58. **Correction to R58's report text:** the conjunction's "FP 1" lives on a k=2 line (tbl231 r3 c1 k=2, vp 0.0490, floors), so on k=1 lines it is TP 6 / FP 0 on SM. **But scored on the ERROR target (eng − n) the conjunction is REFUTED:** doc2 has ZERO k=1 lines with error +1 (errors {0: 20, −1: 45, −2: 10}), and the conjunction fires on 4 doc2 lines where the engine is ALREADY one step BELOW Word (err −1 — it over-drops them; implementing it would push them from −1 to −2). The 19 doc2 "relative drops" are not line-2 errors at all: Word CEILs line 1 (+1) and returns to the floor, both engines advancing by the same 30.48 pt pitch (exact Tm residuals 0.0) — the engine's error is the missed line-1 CEIL propagating. On the relative target the conjunction is TP 4 / FP 0 / FN 2 on doc2 (tbl315 r3/r4 drop above the 0.055 gate at vp 0.0584/0.0742), and no single vp threshold separates both documents (doc2 needs > 0.0742, thesis needs < 0.0593). R59's "n_lines==3 is load-bearing" was a stale-dump artifact: with exact SA inputs, doc2 2-line cells drop relatively too (3/5 at vp 0.0315). New-separator hunt (row parity, row position, prev-row step, col-0 sibling, pitch family, last-row, line-3 vp₂): **no candidate is clean** — every feature keeping TP 6 on SM fires on doc2 (conjunction 4, +first-two-data-rows 3, vp₂ band [0.12,0.145) 1 on tbl318 r5, err −2), and every feature firing on zero doc2 lines catches only 3/6 drops (row-odd, prev-row-dropped). New data: the col-0 sibling's first line sits one step low (n₀=−1) on rows 2–4 of tbl234/237/240 (a phase proxy, not a mechanism — r4 shares it and floors); the 6 drops split into r2 cells (drop persists to line 3, err +1 there too) and r3 cells (drop recovers on line 3, err 0), so no single shift scope fixes both. Durable lessons: score DROP rules on the ERROR target, never the relative target; a drop rule must state what happens to the following line. (3) p12 CEIL re-check — NEGATIVE: the 5 TOC CEIL rows reproduce exactly from the fresh dump (tbl25 r16/r20/r21/r37/r41; 57 non-CEIL rows — the brief's "66" does not match the measured 62-row population). Five new features tested, none separates: section-start TP 4 / FP 14 / FN 1; page-number value-set {6,13,80,83} TP 5 / FP 1 (tbl25 r38 shares pgnum 80 with CEIL r37 and floors — even pure value-fitting fails); prev-row CEILs TP 1 / FP 3 / FN 4; line count constant (61/62 1-line); row height TP 1 / FP 4 / FN 4. blk35 ("1-1 تمهيد:", p12, bold 39.902) is likewise inseparable on its p12 features. Banked curiosity (NOT shipped): (lines_above==1 AND bold AND pitch 39.902) is 4/4 TP, 0 FP on the 275 first lines (blk35/52/76/108) — a 3-feature conjunction fitted to n=4 with no mechanism, catching only 1 of p12's 4 CEIL paragraphs. **SSIM unchanged by construction: 0.9822 @150 / 0.9829 @300 dpi, min 0.9632 (p91), 100 pp, 0 regressions** (no re-measurement run — renders byte-identical). Doc2 unchanged at 105 pp vs Word 107 (accounting closed, −2 = front matter tbl42 spill +1, tbl44 second page +1). Host incident: a host replacement wiped pip packages (PyMuPDF + scikit-image 0.26.0 reinstalled); fonts survived (SA 2, Carlito 4, TNR 4, Arial 4 at start and end). VM never touched. Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 50d2bb09…, doc2 Word PDF fad9e569…, POM e7a5bbfa…, POM Word PDF 9b034af0…). Next step (Round 69): the jc=both probe still awaits its Word run (the whole remaining doc2 gap is the front matter, tbl42 spill +1 and tbl44 second page +1); the line-2 drop and p12 CEIL questions are closed as fixable items on current evidence — any future attempt must start from the ERROR target and explain the r2/r3 split (line-2) or find a feature outside the ten now tested (CEIL).

## 2026-12-07 — Round 67: header-only first page on doc2 tbl315/324 fixed (SHIPPED as r68) — ENGINE IS NOW r68 (SHIPPED)

Report: `fixes-round67.md`. **Engine is now r68: the header-keeps-first-row rule ships under the ship rule (0 pages regressing >0.002 @150 dpi; SM render byte-identical to r67).** (1) jc=both probe readout SKIPPED — no Word run has been done: no `probe64both-word.pdf` exists anywhere in the workspace and `r64b_readout.py` exits 2 ("No Word run has been done yet"); no matrix verdict M1–M8 can be read. (2) Investigation FIRST (decision table over the 4 Likert tables + the corpus's own tests): the mechanism is `defer_kept` in `table_flow.rs` `place_table()` — on tbl315/324 the kept prefix (rows 1–5, 510.777 pt) fits a 570.066 pt fresh page while the follower (row 6, 78.684 pt) cannot start in the 59.289 pt left after it, so the first data row defers and leaves the repeated header alone on the page, although the chain (589.461 pt) fits nowhere and the follower still flows to a third page. Word places the prefix and lets the follower flow (header + rows 1–5 on Word pp 84/93, header + summary on pp 85/94). Corpus-wide enumeration: the ONLY `defer=true` fires in all three documents are those two (doc2 2, SM 0, POM 0); no first-data-row `fit=false` case exists anywhere, so `defer_kept` is the only header-only-page producer, and SM/POM have no header-only first page. A chain-fit formulation (defer only when prefix + follower fits on a fresh page) was tried and REJECTED by the corpus's own tests: it breaks the upstream Word-measured `oversized_kept_rows_finish` and `kept_prefix_stays_together` (a 24/104 pt prefix still moves with an AtLeast-400 follower taller than the page), and a follower-can-start formulation fails them too (the oversized row can neither fit whole nor start by splitting). The implemented gate is the header standing alone: `defer_kept` gains `!under_top_headers` (first data row under a header that started the page never defers) — the mirror of the existing bottom rule in the same function; the fit test stays the prefix alone. §29 test `header_at_the_top_of_a_page_keeps_its_first_row` (tbl315/324 shape: prefix ~552.5 pt, chain ~663 pt — verified FAILS with the gate stubbed, [0, 1, 2] vs [0, 0, 1], and PASSES with it) plus a control pinning the legitimate mid-page defer ([0, 1, 1], verified to be defer-only: with `defer_kept` disabled no filler count produces it). fmt/clippy clean; wordcraft-doc 358 passed, 0 failed; wordcraft-layout 938 passed, 3 failed — same 3 pre-existing failures (missing craft-i18n language data). Debug fire count: doc2 0 (was 2), SM 0, POM 0. Release build (VM down, `pgrep` checked immediately before): 14m 33s; r68 binary md5 `a42bdec44c1e0a1a90f9dad537e2a7d8`. **SM-neutrality proven: r68 SM render md5 `8a88b649…` byte-identical to r67, 100 pp; SSIM 150 dpi mean 0.9822 (delta 0.0), 300 dpi 0.9829 (delta 0.0), 0 regressions, 0 improvements, every page delta exactly 0.0.** Doc2 after the fix: **105 pp** (Word 107), md5 `5d03d5086fc90c20c0cb377ca5b1c8e0` (identical to the debug render), SA embedded, no Noto — all 4 Likert tables now match Word's shape exactly (titles alone WC pp 81/84/87/90 vs Word 83/86/89/92; each table 2 pp). Pagination accounting CLOSED EXACTLY (−2 = front matter −2: tbl42 spill +1, tbl44 second page +1; Likert 0; everything else 0) — the r67 count match (107 = 107) was coincidental (two front-matter pages missing, two Likert pages extra); the count now sits below Word by exactly the front-matter gap, which needs the jc=both wrap mechanism. POM unchanged (48 pp, md5 `1b424195…`). Host incident: a host replacement wiped `/usr/share/fonts` (all four families; the first `fc-list` counts were stale-cache phantoms) — contaminated renders (SM 109 pp, doc2 114 pp, Noto substitution) discarded, not measured; fonts reinstalled from `~/workspace/fonts/` (md5s verified) + `fc-cache`; PyMuPDF + scikit-image 0.26.0 intact. VM never touched. Root causes per page unchanged (p91 item-cell first lines + paren-font residual; p87–89 6 dropped line-2s; p12 dec=+1 CEILs; p78 blk191; p95 blk272). Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 50d2bb09…, doc2 Word PDF fad9e569…, POM e7a5bbfa…, POM Word PDF 9b034af0…). Next step (Round 68): (a) run the jc=both probe in Word and read it against the decision matrix; (b) the tbl42 spill / tbl44 second page (jc=both wrap mechanism) is now the whole remaining doc2 gap.

## 2026-12-06 — Round 66: heading-moves-with-chain design pass (36/36) + implementation (SHIPPED as r67) — ENGINE IS NOW r67 (SHIPPED)

Report: `fixes-round66.md`. **Engine is now r67: the heading-moves-with-chain rule ships under the ship rule (0 pages regressing >0.002 @150 dpi; SM render byte-identical to r66).** (1) jc=both probe readout SKIPPED — no Word run has been done: no `probe64both-word.pdf` exists anywhere in the workspace and `r64b_readout.py` exits 2 ("No Word run has been done yet"); no matrix verdict M1–M8 can be read. (2) Design pass FIRST (decision table over all 36 keepNext→table pairs: SM 16, doc2 20, POM 0, with exact engine quantities from temporary debug prints in `keep_together` + `place_table`, reverted before the release build): **the sequential formulation is clean 36/36, the single-advance variant (heading with the table to one fresh page, as sketched in the task) is refuted 5/36** (tbl44, tbl315/318/321/324 — Word puts the heading alone and the table on the next page) and would regress tbl315. Three corrections the enumeration forced: the table-side `remaining` is post-advance, so the decision-point room must be KT-derived (cross-check ~0 exactly when the heading stayed, on all 36 pairs); doc2 body[45] 'فهرس الأشكال' never reaches the advance logic (early return — it does not fit by itself — and overflows anyway, same outcome); the old rule already moves 17 of the 21 H-firing headings (redundant) — only 4 are decisive (doc2 tbl44 + Likert tbl318/321/324; tbl315's H-fire is redundant). F1 (total vs room after heading) vs F2 (heading+total vs room before) are indistinguishable on the corpus (only tbl42 differs, fresh-blocked); F1 implemented as the same comparison Rule T makes. Implemented in `flow.rs` `keep_together()` (new branch before the existing advance; helper `table_total_and_chain` + extracted `h_chained` predicate in `table_flow.rs`): a keepNext heading before an H-chained table advances when the whole-table total does not fit in the room left once the heading is placed — bypassing the next-room check (tbl44's need is 704.121 pt against a 648 pt room) and guarded by strict `!fresh` (on a fresh page the total still does not fit, so `keep_again` would loop forever). §29 test `keep_next_heading_moves_with_chained_table_when_the_whole_table_does_not_fit` (21-row ~641 pt table, tbl44 shape — verified FAILS with the rule stubbed and PASSES with it); the Round 65 test was updated as a supersession ([0,1] → [1,2]: its chained-table scenario is now governed by r67, the heading moves and the table starts on the page after it). fmt/clippy clean; wordcraft-doc 358 passed, 0 failed; wordcraft-layout 937 passed, 3 failed — same 3 pre-existing failures (missing craft-i18n language data). Debug fire count: SM 8 distinct fires (all redundant with the old rule), doc2 12 distinct fires (tbl44 + 4 Likert + 7 redundant freq; tbl46 absent via the early return, outcome unchanged), POM 0. Release build (VM down, `pgrep` checked immediately before): 14m 59s; r67 binary md5 `c228c719342d6f4427608b0b460faeed`. **SM-neutrality proven: r67 SM render md5 `8a88b649…` byte-identical to r66, 100 pp; SSIM 150 dpi mean 0.9822 (delta 0.0), 300 dpi 0.9829 (delta 0.0), 0 regressions, 0 improvements, every page delta exactly 0.0.** Doc2 after the fix: **107 pp** (Word 107), md5 `8c5704f2b057fe00bb12779b1e27444b` (identical to the debug render), SA embedded, no Noto — the task predicted 106 (3 Likert pages); the measured +4th page is tbl44's heading-alone page, which the decision table predicted. All 4 Likert titles are now alone on their pages (WC pp 81/85/88/91 vs Word pp 83/86/89/92) and 'فهرس الجداول' is alone on WC p10 (Word p11). Pagination accounting CLOSED EXACTLY (0 = front matter −2: tbl42 spill +1, tbl44 second page +1; Likert section +2: header-only first pages on tbl315/324; everything else 0). The header-only first page lead PERSISTS under r67 (tbl315/324 first table pages carry only the repeated header row, 3 pp vs Word's 2). No host incident this round (fonts SA 2, Carlito 4, TNR 4, Arial 4 at start and end; no pip reinstalls needed). Root causes per page unchanged (p91 item-cell first lines + paren-font residual; p87–89 6 dropped line-2s; p12 dec=+1 CEILs; p78 blk191; p95 blk272). Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 50d2bb09…, doc2 Word PDF fad9e569…, POM e7a5bbfa…, POM Word PDF 9b034af0…). Next step (Round 67): (a) run the jc=both probe in Word and read it against the decision matrix; (b) investigate the header-only first page on tbl315/324.

## 2026-12-06 — Round 65: jc=both probe still awaiting its Word run; H-cell-gated whole-table keepNext rule (SHIPPED as r66) — ENGINE IS NOW r66 (SHIPPED)

Report: `fixes-round65.md`. **Engine is now r66: the H-cell-gated whole-table keepNext rule ships under the ship rule (0 pages regressing >0.002 @150 dpi; SM render byte-identical to r65).** (1) jc=both probe readout SKIPPED — no Word run has been done: no `probe64both-word.pdf` exists anywhere in the workspace and `r64b_readout.py` exits 2 ("No Word run has been done yet"); no matrix verdict M1–M8 can be read. (2) H-cell discriminator verified on all three documents (36 keepNext→table pairs: SM 16, doc2 20, POM 0) — with a correction to the Round 64 framing: the cell-paragraph FRACTION does not separate isolated from together tables (SM tbl255 together at 40/45 = 0.889, above the isolated Likert tables at 36/42 = 0.857; doc2 tbl46 together at 12/14 = 0.857, exactly the Likert fraction). What separates them is the CONJUNCTION of the row chain with the fit: every table with any cell keepNext has the identical row pattern (every row full keepNext except the last row, which carries none), every together-table with a chain fits after its heading, and every isolated table has a chain and does not fit; the only SM table failing the fit test is tbl25 (total 1065.744 vs remaining 615.030) and it carries keepNext on 0 of 82 cell paragraphs. POM is vacuous (0 pairs, 0 cell keepNext, 0 cantSplit rows). Implemented in `table_flow.rs` `place()` as a single combined advance condition (one `pb.advance`, so no double-advance blank page where both rules fire): gate = ≥2 rows AND all rows cantSplit AND every row but the last keeps next (via the existing `row_keeps_next`), firing when the whole-table total exceeds the remaining room. §29 test `keep_next_table_with_cell_chain_starts_fresh_when_the_whole_table_does_not_fit` (25 can't-split rows, ~762 pt total — start need only ~30.5 pt, so the Round 64 rule cannot fire) — verified FAILS with the rule stubbed and PASSES with it. fmt/clippy clean; wordcraft-doc 358 passed, 0 failed; wordcraft-layout 936 passed, 3 failed — same 3 pre-existing failures (missing craft-i18n language data). Debug fire count: SM 0 fires (32 evaluations; tbl25 h_chain=false, tbl255 fits by 7.18 pt), doc2 6 distinct fires (tbl42, tbl44 — already fired under Round 64 — plus all 4 Likert tables, totals 667.395/728.309/728.398/667.395 vs remaining 563.195/376.437/298.772/237.679, needs header+first-row only 217.441/186.939). Release build (VM down, `pgrep` checked immediately before): 14m 34s; r66 binary md5 `61e12548760992e0fd9704891387962e`. **SM-neutrality proven: r66 SM render md5 `8a88b649…` byte-identical to r65, 100 pp; SSIM 150 dpi mean 0.9822 (delta 0.0), 300 dpi 0.9829 (delta 0.0), 0 regressions, 0 improvements, every page delta exactly 0.0.** Doc2 after the fix: **103 pp** (Word 107), md5 `f4ccb71c005e9794c9f2efae8e0dd8fa` (identical to the debug render), SA embedded, no Noto; all 4 Likert tables now start on a fresh page but only tbl315's title is ALONE on its page (p80) — tbl318/321/324 titles share their page with the previous table's tail; net +3 (tbl315's fire absorbed by reflow, shift 0 through p83; the other three fires +1 each). Pagination accounting CLOSED EXACTLY (−4 = front matter −3: tbl42 spill +1, tbl44 second page +1, 'فهرس الجداول' alone +1; Likert section −1: title-only pages −3 offset by table spans +2). New banked leads for Round 66: (a) heading-moves-with-chain — Word's table-last pages end at y=211/289/350 with 300–400 pt free, yet the next title is alone on the following page, so the title moves although it fits (title + whole-table total vs remaining, H-gated, at_top guard); (b) header-only first page on tbl315/324 (both total exactly 667.395; 3 pages vs Word's 2), pre-existing in r65, not caused by this rule. Host incident: a host replacement wiped pip packages (PyMuPDF + scikit-image reinstalled, 0.26.0); fonts survived (SA 2, Carlito 4, TNR 4, Arial 4 at start and end). Root causes per page unchanged (p91 item-cell first lines + paren-font residual; p87–89 6 dropped line-2s; p12 dec=+1 CEILs; p78 blk191; p95 blk272). Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 50d2bb09…, doc2 Word PDF fad9e569…, POM e7a5bbfa…, POM Word PDF 9b034af0…). Next step (Round 66): (a) run the jc=both probe in Word and read it against the decision matrix; (b) design + implement the heading-moves-with-chain rule and investigate the header-only first page on tbl315/324.

## 2026-12-06 — Round 64: jc=both space-widening probe designed (not run in Word) + keepNext table-fresh rule (SHIPPED as r65) — ENGINE IS NOW r65 (SHIPPED)

Report: `fixes-round64.md`. **Engine is now r65: the keepNext table-fresh rule ships under the ship rule (0 pages regressing >0.002 @150 dpi; SM render byte-identical to r64).** (1) Probe design (host-side only, NOT run in Word): `probe64both.docx` (md5 `d55863dc58b19a0d32e8343d559d6ed1`, 43 pages, one case per page) — jc ∈ {both, center, left} × n_spaces ∈ {0,1,2,3,5} × cell width ∈ {400, 150} pt, plus the verbatim tbl42 row-14/16 anchor texts, fixed-vs-autofit structure variants, and jc=both body-paragraph controls; WC predictions recorded (`probe64both-wc-predictions.json`, all 43 cases 1 line in WC) and a readout (`r64b_readout.py`) plus a 10-outcome decision matrix (`r64c_matrix.json`, written before any run). Measured WC behaviour recorded with it: every probe table renders 468.4 pt wide in WC whatever its gridCol. The Word run needs a separate coordinator with the user's fresh plain-words confirmation. (2) keepNext rule: SM check first — 16 keepNext→table pairs; formulation (A) (table_start_need vs remaining room) fires NOWHERE on SM, while formulation (B) (whole-table total vs remaining) fires only on body[24] → tbl25 (1065.74 pt vs 612.53 remaining) — and Word keeps that heading + table TOGETHER on p7 (heading y=71.8, table header y=107.4), so (B) ungated is REFUTED by Word on SM, not just SM-risky. Discriminator hunt: cell-paragraph keepNext separates all 19 observed pairs (doc2 isolated tables 34–40 of 36–42 cell paras keepNext; SM tbl25/27/29 zero of 82/28/14; every together-table with a cell keepNext chain also fits) — the H-cell-gated whole-table rule is banked for Round 65, not implemented here. Implemented formulation (A) in `table_flow.rs` `place()` (table starts fresh when its start need exceeds the remaining room; heading stays) with §29 test `keep_next_table_starts_fresh_when_its_need_does_not_fit` (21 can't-split rows of ≥30 pt, ~641 pt total — verified FAILS with the rule stubbed and PASSES with it). Debug fire count: SM 0 fires (32 evaluations), doc2 2 fires (tbl42 need 595.219 vs remaining 590.098; tbl44 need 646.219 vs remaining −5.121 — the latter a no-op in effect); Likert tables do not fire (need is header+first-row only, 187–217 pt). fmt/clippy clean; wordcraft-doc 358 passed, 0 failed; wordcraft-layout 935 passed, 3 failed — same 3 pre-existing failures (missing craft-i18n language data). Release build (VM down, `pgrep` checked immediately before): 14m 05s; r65 binary md5 `f974017b04d98bd43fea971afa6726e9`. **SM-neutrality proven: r65 SM render md5 `8a88b649…` byte-identical to r64, 100 pp; SSIM 150 dpi mean 0.9822 (delta 0.0), 300 dpi 0.9829 (delta 0.0), 0 regressions, 0 improvements, every page delta exactly 0.0.** Doc2 after the fix: still 100 pp (Word 107), md5 `beecf22392239cc099b6010c7b10baff` (identical to the debug render), SA embedded, no Noto; **tbl42 isolation MATERIALISED — 'الفهرس' alone on p8, table on p9, exactly Word's p8** (1 of the 6 isolation pages closed); tbl44 unchanged in effect; the 4 Likert title-only pages did NOT materialise. Host incidents: a runtime restart killed the first release build with no confirmed result (rebuilt from the intact tree); a VM replacement mid-rebuild wiped /usr/share/fonts and PyMuPDF — the first release render was contaminated (109 pp, Noto substitution) and was discarded, not measured; fonts reinstalled from `~/workspace/fonts/` (md5s verified) + `fc-cache`, PyMuPDF + scikit-image 0.26.0 reinstalled. Root causes per page unchanged (p91 item-cell first lines + paren-font residual; p87–89 6 dropped line-2s; p12 dec=+1 CEILs; p78 blk191; p95 blk272). Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 50d2bb09…, doc2 Word PDF fad9e569…, POM e7a5bbfa…). Next step (Round 65): (a) run the jc=both probe in Word and read it against the decision matrix; (b) implement the H-cell-gated whole-table rule as r66.

## 2026-12-06 — Round 63: tbl42 table-width difference fixed (Round 9 share floor removed — SHIPPED as r64); keepNext heading isolation measured, NOT implemented — ENGINE IS NOW r64 (SHIPPED)

Report: `fixes-round63.md`. **Engine is now r64: the centred-fixed share-floor removal ships under the ship rule (0 pages regressing >0.002 @150 dpi; SM render byte-identical to r63).** (1) tbl42 width — mechanism FOUND and fixed. tbl42 (doc2 body[42], main TOC table, 21 rows, 2 cols): gridCols [411.0, 56.7] pt (8220+1134 twips), tblW auto, tblLayout fixed, bidiVisual (RTL), jc=center, all rows cantSplit; cell paras keepNext, bidi, jc=both (col 0) / center (col 1). Word renders the grid exactly (col 0 [128.7, 539.7] = 411 pt, col 1 [72, 128.7] = 56.7 pt; digits centred at 100.5, 'الموضوع' centred at 334.25, topic ink right edge 534.5); WC r63 rendered [411, 234] (col-1 right 223.2, col-0 centre 423.0, ink to 616.5). Site: `crates/layout/src/table.rs` `table_frame()` — the Round 9 floor (`share = avail / ncols`, `grid = max(grid, share)`) for centred fixed auto-width tables. **Refutation (gate scan):** on SM the floor is redundant — all 13 SM tables in the gate have uniform tcW equal to exactly avail/ncols (156/117/52/93.6/58.5), so the Round 11 widest-cell rule already produces the measured renders; the ONLY tables in the corpus where the floor changes anything are doc2 body[42]/[44]/[46], and Word renders those at the grid. The Round 9 rule was a misattribution. Fix: floor block removed (comment rewritten); §29 test `fixed_auto_width_table_floors_columns_at_an_equal_share` rewritten as `fixed_auto_width_table_keeps_its_grid_columns` (asserts Word-measured grid [100,100,200] plus a tbl42-shaped [411, 56.7] case) — verified FAILS with the floor present ("keeps 100 pt, got 156") and PASSES with it removed. fmt/clippy clean; wordcraft-doc 358 passed, 0 failed; wordcraft-layout 934 passed, 3 failed — same 3 pre-existing failures (missing craft-i18n language data). Release build (VM down, `pgrep` checked immediately before): 14m 19s; r64 binary md5 `917704ff2548ecc529728487ed75d787`. **SM-neutrality proven: r64 SM render md5 `8a88b649…` byte-identical to r63, 100 pp; SSIM 150 dpi mean 0.9822 (delta 0.0), 300 dpi 0.9829 (delta 0.0), 0 regressions, 0 improvements, every page delta exactly 0.0.** Doc2 after the fix: still 100 pp (Word 107), md5 `3293bbe233896d839881cdd2e1bf7710`, SA embedded, no Noto; tbl42 columns now [411, 56.7] (digits centred 100.5, col-0 ink right edge 534.4), header 'رقم الصفحة' wraps to 2 lines (Word: 3), table now spans p8–p9 like Word (header p8, 20 data rows p9, header repeated) vs Word pp 9–10 — but the total stays 100 (front matter still ends p11, body pagination unchanged; the spill needs the wrap mechanism too: Word's table is 676 pt, WC's 595 pt). (2) Wrap difference banked, NOT fixed: Word wraps docx rows 14/16 to 2 lines; Word ink / harfbuzz = 1.32–1.48 on multi-word tbl42 rows, ~20 pt stretch per inter-word space (spaces render ~25 pt vs natural 5.08) on every line including last lines; scoped to jc=both cells only (freq/Likert cells are all jc=center and show NO widening — 'النسبة المئوية' ink identical 72.6 pt in Word and WC); spaces are plain U+0020, no w:spacing/scale, 0 kashida chars. Mechanism (Word's Arabic justification measurement in jc=both table cells) unidentified — no clean single-site fix; do NOT implement a fitted ~20 pt/space hack. (3) keepNext isolation measured, NOT implemented: 91 keepNext paras in doc2, all pStyle=None; the 6 isolating headings enumerated (body[41] 'الفهرس' → tbl42, body[43] 'فهرس الجداول' → tbl44, body[314]/[317]/[320]/[323] Likert titles → tbl315/318/321/324; body[45] 'فهرس الأشكال' is NOT isolated — heading + tbl46 together on Word p14 and WC p11). Word pp 83/86/89/92: titles at y0=72.0, alone on the page; WC r63: title + table start together. WC site: `flow.rs` `keep_together()` + `table_start_need()` (`table_flow.rs:82`) — whole-table need when all rows cantSplit and total ≤ body_h, else header + first-row room; WC moves the PARAGRAPH with the table, Word moves only the TABLE. The rule "heading + table fit on one page, else the table starts fresh" fits all 6 isolation cases + the together-cases (tbl46 333 pt, freq ~380, tbl312 ~250), but three formulations agree on this document and differ on the unobserved mid-page case, and the decision belongs in table placement, not `keep_together` — plus SM's 41-row TOC table (~860 pt) exceeds a page, so SM keepNext-before-table cases must be checked first. Documented as the Round 64 lead (r65), with the 'فهرس الأشكال' anomaly recorded (Word moves heading+tbl46 to p14 although ~399 pt remain on p13 and heading+table ≈ 342–351 pt fits — unexplained, does not affect the count). Root causes per page unchanged (p91 item-cell first lines + paren-font residual; p87–89 6 dropped line-2s; p12 dec=+1 CEILs; p78 blk191; p95 blk272). VM never touched; no host incident this round; fonts verified present at start and end (SA 2, Carlito 4, TNR 4, Arial 4); reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 50d2bb09…, doc2 Word PDF fad9e569…, POM e7a5bbfa…, r63/r64 render 8a88b649…). Next step (Round 64): (a) Word probe for the jc=both space-widening; (b) SM keepNext-before-table check, then the keepNext table-fresh rule as r65.

## 2026-12-06 — Round 62: doc2 dump + render regenerated with Simplified Arabic (drift GONE, pagination closed exactly); szCs fallback fix implemented, §29-tested, SM-neutral — ENGINE IS NOW r63 (SHIPPED)

Report: `fixes-round62.md`. **Engine is now r63: the szCs fallback fix ships under the ship rule (0 pages regressing >0.002 @150 dpi; SM render byte-identical to r62).** (1) doc2 dump + render regenerated with real SA present: the −0.80 pt/row drift is GONE (clean pairs n=77, mean +0.013, median +0.018, range −0.182..+0.168; all per-table means ≤0.04 pt/row — freq +0.006..+0.038, Likert +0.001..+0.023); render 99 pp (was 108 pp Noto), md5 `e3cf5c769d1ce176a963e05668cd8b6c`, embeds SimplifiedArabic + Bold, no Noto; 1020 ANCHOR-CELL lines; dump validated on SM (render byte-identical to r62, 0/976 old lines missing, 60 new LTR col-0 keys). Discrepancy found: R61 measured the non-final `marketing-thesis.docx` (md5 `7861029a…`), not the canonical `marketing-thesis-final.docx` (`50d2bb09…`) — document.xml differs only in TOC page-number runs (+10). **Pagination accounting CLOSED EXACTLY** (WC 99 vs Word 107 = −8): front matter +4 = heading isolation +2 (Word pp 8, 11 — keepNext, engine gap) + szCs +2 (tbl42 spill +1, tbl44 taller +1); body +4 = 4 title-only pages before Likert tables (Word pp 83/86/89/92). R61's ~1.7 pp unaccounted gap was built on the Noto 108-pp render. (2) szCs fix: site `crates/doc/src/resolve.rs` `resolve_char_in` + helper `style_sets_size_cs`; fallback order run `szCs` > paragraph-style `szCs` > run `sz` > docDefaults `szCs` (fires only when the direct run has size_cs=None, size=Some(s), and no style in the chain sets size_cs); only file changed `crates/doc/src/resolve.rs` (+49/−1); §29 test `complex_script_size_falls_back_to_the_runs_own_size` passes with the fix, verified FAILS without it (stub, never stash); fmt/clippy clean; wordcraft-doc 358 passed, 0 failed; wordcraft-layout 934 passed, 3 failed — same 3 pre-existing failures on the pristine tree (missing craft-i18n language data). Release build: first attempt SIGTERM-killed at ~896 s, retry finished 12m 40s; r63 binary md5 `468a3e12d09fb89103786b0a0b0cab27`. **SM-neutrality proven: r63 SM render md5 `8a88b649…` byte-identical to r62, 100 pp; SSIM 150 dpi mean 0.9822 (delta 0.0), 300 dpi 0.9829 (delta 0.0), 0 regressions, 0 improvements, every page delta exactly 0.0.** Doc2 after the fix: 100 pp (Word 107), md5 `a7d3bf1629255c55b5fa8bcaec0a721f`; 11.0 pt SA spans 379 → 0; rows located 118/141 (was 109); clean pairs n=81, mean +0.011, median +0.014; tbl44 now spans 2 pp like Word; pagination now −7 = isolation +2 + tbl42 spill +1 + 4 title-only pages. (3) k=1 rows RESOLVED: Likert item wraps 24/24 match Word exactly (tbl315 4/3/3/2/2, tbl318 3/4/4/3/3, tbl321 3/3/3/3/4, tbl324 3/3/3/3/2) — they were Noto-width artifacts; WC62 vs WC63 Likert line counts are identical, so the resolution is from the SA regeneration, not the fix. Method note: row bands must be per-page (sorting by y across pages mixes p87/p88 rows) and the item column is x0>=330 AND x1<=500 (the row-number digit at x0≈510 and the number columns poison the count). **New banked lead: WC lays tbl42 wider than Word** (item spans x0=92.1, x1=616.5, 524 pt wide past page edge 612; Word wraps within [80.5, 539.5]) — explains the missing tbl42 spill page. Absolute-y Tm-exact counts (36/109 → 36/118 ≤0.06) are NOT a valid comparator — they conflate pagination offsets with baseline errors; pitch measures are the valid ones. Root causes per page unchanged (p91 item-cell first lines + paren-font residual; p87–89 6 dropped line-2s; p12 dec=+1 CEILs; p78 blk191; p95 blk272). Host incident: a VM replacement mid-round wiped /usr/share/fonts, PyMuPDF, scikit-image (likely also the build SIGTERM); first r63 SM render contaminated (109 pp, Noto/Liberation) and discarded; fonts reinstalled from ~/workspace/fonts/ (md5s verified) + fc-cache. VM never touched; reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 50d2bb09…, doc2 Word PDF fad9e569…, POM e7a5bbfa…, r62/r63 render 8a88b649…). Next step (Round 63): tbl42 table-width difference and/or the keepNext heading-isolation gap — together they account for all 7 remaining doc2 pages.

## 2026-12-06 — Round 61: doc2 row-pitch drift resolved as Noto substitution (stale R51 dump); Word PDF digit scrambling maps per (document, font); R59 V2b re-score on deduped POM cells — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round61.md`. **Engine stays r62: measurement-only round — no engine change, no fix shipped, no release build run.** (1) doc2 row-pitch drift — **MECHANISM FOUND: stale-dump artifact, not an engine defect.** v6 matcher locates 106/141 rows (lam-after-hamza fix: Word PDF reorders the lam-alef ligature, `'الأول'` extracts as `'األول'`); 74 clean pitch pairs across 14 tables, Word−WC ≈ −0.80 pt/row on EVERY family (freq −0.797..−0.828, Likert −0.829..−0.843/line, TOC −0.628..−0.748) and **identical for bold vs regular** (tbl275 bold −0.805 vs regular −0.795) — not bold-specific, refuting the bold-line-height candidate. fontTools: Simplified Arabic hhea (2416, −979, upm 2048) gives pitch 30.502 @16×1.15, while the WC doc2 dump/render used **Noto Naskh Arabic** (upm 1000, hhea 1069/−634 → 31.335 @16×1.15) — dump cells show asc=17.104/desc=10.144 (Noto units) and the render embeds `NotoNaskhArabic-Regular/Bold` with NO Simplified Arabic, while the SM render embeds real SA and both Word PDFs embed real SA. The R51 doc2 dump/render was built while SA was absent from the host (fonts wiped by a host replacement). **SA prediction on 74 pairs: mean residual +0.022, median +0.028, max |0.168|** (vs naive Word=WC mean −2.836, max 33.831); joint fit gives P_w=30.49, RMS 0.056 — SA's hhea pitch 30.502 to 0.01 pt. No pitch correction exists to implement (the engine already computes the SA pitch Word uses); remedy is regenerating the doc2 dump + render with SA present (Round 62). The k=1 rows (tbl315 r3/r5, tbl318 r6, tbl324 r5 — Word wraps the item to one fewer line) are a Noto-width artifact: Noto is ~20–25% wider per character than SA (Word fits 25 chars/line, WC/Noto 21, in the same ~158 pt column). Pagination: net table excess +209.3 pt (0.30 pp) + body ~1692 pt (~2.4 pp) ≈ 2.7 pp vs the observed 1-page divergence (108 vs 107) — over-explains by ~1.7 pp, so the drift does NOT by itself explain the pagination divergence (R46 `keepNext` heading isolation is the candidate offset). **Byproduct (major, banked for Round 62): the `szCs` fallback bug — 381 doc2 Arabic runs with `sz` but no `szCs` render at 11 pt in WC vs 16 pt in Word** (tbl44 titles: WC 11.0 pt Noto vs Word 15.96 pt SA). Joint doc2/SM evidence pins the order run `szCs` > paragraph-style `szCs` > run `sz` > docDefaults `szCs`; SM is unaffected (Normal sets szCs=22; verified on the dedication/abstract runs). Site: `crates/doc/src/resolve.rs:448` `resolve_char_in` — the chain always supplies a `size_cs`, so `ResolvedChar::from`'s `.or(c.size)` (`resolve.rs:134`) never fires. Fix sketch: when the direct run has size_cs=None but size=Some(s) and no style in the chain sets size_cs, set cp.size_cs=Some(s); SM-neutral by construction but still needs rebuild + SM render-md5 + SSIM verification under the ship rule, with a §29 test. Also explains the 4 mixed-pitch rows (tbl44 r10–r13, only ones in doc2, 0 in SM). (2) Digit scrambling — **three consistent per-(document, font-object) substitutions, all lossy, NO universal decoder.** doc2 regular (Simplified Arabic): 0→6, 1→5, 2→2, 3→., 4→7, 5→1, 6→0, 7→4, 8→0, 9→9, .→. — 460 chars, 141/141 strings match. doc2 bold (Simplified Arabic,Bold): 0→2, 1→0, 2→9, 3→3, 4→4, 5→1, 6→2, 7→7, 8→2, 9→?, .→. — 12/12 strings; **this is R60's map, now confirmed as the bold map** (9 unobserved). SM body (freq/likert/corr): 0→2, 1→3, 2→5, 3→0, 4→., 5→2, 6→., 7→7, 8→., 9→p, .→. — 584 chars, 0 splits. SM TOC: identity (88 chars). Every map collides (doc2 regular 6/8→0, 3/.→.; SM body 0/5→2, 4/6/8→.) so decoding is ambiguous even within one pair — usable only as forward encoders keyed by (document, font); **pixels remain the only ground truth.** Method note: spans must be matched by origin (baseline) y, not bbox-top y (18.83-pt error shifted every freq row by one). doc2 TOC mapping unresolved (dump column x-ranges are not page coordinates; observed page numbers run +10 over docx values — stale TOC field results suspected). (3) Deduped R59 re-score: POM 560 rows → 556 unique cells (4 fragments: tbl230 r3 c0, tbl242 r6 c0, tbl292 r4 c1, tbl292 r16 c1); **V2b count UNCHANGED at 425/556 = 76.4%** (was 425/560 = 75.9%); V0 69/556 (12.4%), V1 356/556 (64.0%), V2 400/556 (71.9%); refined candidate **684/869 = 78.7%** (was 684/873 = 78.4%) — **no R59 conclusion changes.** SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). Root causes per page unchanged (p91 item-cell first lines + paren-font residual; p87–89 6 dropped line-2s; p12 dec=+1 CEILs; p78 blk191; p95 blk272). Host: scikit-image wiped again, reinstalled 2026-12-06 (import verified); fonts verified present at start and end (SA 2, Carlito 4, TNR 4, Arial 4); VM never touched. Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 docx 7861029a…, doc2 Word PDF fad9e569…, r62 render 8a88b649…).

## 2026-12-06 — Round 60: POM LTR first-on-page cluster decomposition; ±1-step boundary-flip population vs row position/vAlign/row-top phase; R59 refined LTR candidate bold-table→0 branch on SM/doc2 — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round60.md`. **Engine stays r62: measurement-only round — no engine change, no fix shipped, no release build run.** The step-4 gate (implement ONLY if step 1 is clean AND step 3 holds with 0 errors) is NOT met on either leg. (1) First-on-page cluster decomposition: 1 body line (p5 'Table of Contents:', TNR 12 regular, D=−0.40), 1 genuine cell first line (p26 tbl224 r7 '6–10 years', TNR 11 regular, D=−0.33), 4 page-split CONTINUATION lines (p27 tbl230 r3 Q6 'controlled postoperative', p29 tbl242 r6 Q16 'fundamentally a patient', p35 tbl292 r4 'diploma', p36 tbl292 r16 '(n = 35)', TNR 10/10/9/9 regular, D=−0.36/−0.36/−0.26/−0.26). (i) D+0.24 vs multiples of 0.12 (tol 0.02): 4/6 at 2-dp precision (p35/p36 exactly at the 0.020 boundary), **2/6 at full 3-dp precision**; p5 fails by 0.04 and p26 by 0.03 at both. Per-size gap/2: 0/6; median −0.217: 1/6 — NOT explained as LTR offset + phase step. **SIGN CORRECTION to R59 §3.3 and the R60 brief: R47's dy0 is WC−Word** (`tm_match.py` dys = y−w; `r47l_pom.py:190` comment), median +0.315 → Word−WC = −0.315 — the cluster (−0.26..−0.40) is the SAME sign and brackets the R47 median (cluster dy0 median +0.345, all 6 inside R47's [0.061, 0.504] range). The cluster IS the ordinary R47 LTR anchor offset, not a new anomaly; R59's "gap/2 would be +0.38..+0.60, Word below WC" is likewise backwards against the code convention (`pred = nearest_grid(v − gap/2)`). What remains unexplained is the phase-grid disagreement itself (Word's first-on-page baselines off-grid) — R51's "natural position" stands for that. Population correction: the POM dump has 571 rows but only 567 unique cells — the 4 second fragments above are double-counted (R59's 560 scored = 556 unique + 4 fragments; deduped flips 131 vs 133, no conclusion changes). WC Tm verified against the r62 POM render (83.203/82.77/81.836/81.836/80.902/80.902), so R59's offsets are stable. (2) Boundary flips (133/560: 101 down, 32 up; row_top joined 560/560): row position REFUTED as a separator (first rows 9/78 = 11.5% flip vs later rows 124/482 = 25.7% — later rows flip MORE); vAlign degenerate (all 560 top, no test possible); row-top phase CORRELATES but does not separate (U-shape: [0.00,0.03) 38.5%, [0.03,0.06) 9.3%, [0.06,0.09) 13.2%, [0.09,0.12) 33.1%; near-grid row tops 37.9% vs far 5.6%; corr −0.104). Boundary follow-up: flips concentrate where (v−off) sits near the snap boundary (bdist<0.01: 51.9% flip vs ≥0.04: 12.5%); x-phase [0.02,0.04) is a clean-zero zone (0/82); ALL 32 up-flips live in [0.04,0.06), down-flips dominate [0.06,0.08) (54/87 = 62.1%) — exactly the signature of ±0.02 residual scatter crossing a nearest-grid snap; best threshold rule leaves 128 errors vs 133 for predicting no flips at all, so nothing ships. Row clustering quantified: 135/138 multi-cell rows (97.8%) share one step; 34 rows all-flip, 101 no-flip, 3 mixed — the flip is a ROW-level property. (3) Bold-table→0 branch — UNTESTABLE on SM/doc2, neither holds nor fails. SM (R58 population, 546 unique cells): LTR 341, **bold LTR 0** — vacuous; all 341 are SA 11 pt (gap 0), so all variants score identically 109/341 = 32.0% (TOC LTR 29/60 at off=0, every miss +0.120). doc2: 498 cells, 26 bold digit cells (all SA 16 pt, bold total/summary rows of tbl275–324) — but **all 474 doc2 cell paragraphs carry explicit `w:bidi`, so they are RTL-base, not LTR**; strict LTR-base table cells are SM 9 ('i'–'ix' + 'Abstract', all regular) and doc2 1 ('x', regular) — bold 0 on both. The R59 "LTR" counts (SM 341, doc2 241) overcount by the digit cells; the no-strong-char → LTR rule holds only for an LTR document (POM). The 26 doc2 cells' exact test is BLOCKED three ways: pagination diverges (WC 108 vs Word 107; bold-row page offsets −3 for tbl275–300 but −2/−1/0/+2 for tbl315–324, non-monotone); Word-vs-WC computed row pitch differs ~0.75 pt/row in exactly those tables (tbl275: Word 47.28–47.40 vs WC 48.085; (word−v) drifts +37.59→+34.39 across 5 rows; no explicit `trHeight` in the docx); and the tbl315/318/321/324 summary rows are page-break orphans (alone on their page with a repeated header), so no same-page regular row anchors a relative test. The V2 correction at 16 pt (0.258) is 2.15 grid steps (0.018 mod 0.12), nearly invisible after snapping. Byproducts banked: doc2 Word PDF digit text layer is scrambled by a consistent glyph mapping (0→2, 1→0, 2→9, 5→1, 6→2, 8→2; 3,4,7,9 fixed — '51'→'10', '100'→'022', 87.2%→27.9%, 83.4%→23.4%, 86.4%→22.4%, 85.3%→21.3%), same phenomenon as SM p91 — never match SM/doc2 Word baselines by digit text, match by labels/structure; pixels are ground truth. Bold-row Word baselines located (tbl275 r5 p69 y=510.07; tbl280 r7 p71 y=423.31; tbl285 r7 p73 y=423.31; tbl290 r8 p75 y=470.59; tbl295 r7 p77 y=423.31; tbl300 r8 p79 y=470.59; tbl315 r7 p85 y=187.94; tbl318 r7 p88 y=280.97; tbl321 r7 p91 y=326.69; tbl324 r7 p94 y=187.94; tbl307 r6 not located). The computed-row-pitch difference is a new banked lead for row-height computation. SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). No host incident this round (fonts verified present at start: SA 2, Carlito 4, TNR 4, Arial 4; no reinstall needed); VM never booted. Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, r62 render 8a88b649…).

## 2026-12-06 — Round 59: POM LTR cells vs R49 gap/2; (n_lines==3 AND vp<0.055) conjunction cross-document test; R51 phase-fit disagreement re-check — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round59.md`. **Engine stays r62: measurement-only round — no engine change, no fix shipped, no release build run.** (1) POM LTR cells vs R49 gap/2: 571 cells → 560 LTR scored (1 RTL Basmala, 10 empty; digit/percent cells ARE LTR per UAX #9 — v1 wrongly excluded them). Grid-snapped Tm-exact: V0 in-table→0 69/560 = 12.3% (**in-table→0 REFUTED as a general rule** — regular in-table cells need gap/2); V1 gap/2 356/560 = 63.6%; V2 gap/2−33u bold-corr 400/560 = 71.4%; V2b gap/2 with bold→0 425/560 = 75.9% (clean 417/485 = 86.0%). But V2b does NOT transfer to the body: 229/313 = 73.2% vs V2's 259/313 = 82.7%, bold-other collapses 90.2% → 53.7% (8 → 38 errors) — bold in body needs the 33u correction, bold in cells needs offset ≈ 0. Refined candidate banked (regular→gap/2 everywhere; bold body→gap/2−33u; bold table→0): 684/873 = 78.4% combined, far from the 0-error ship gate. Row-top floor hypothesis REFUTED (S5/S6 44/482 = 9.1% vs nearest-phase 73.9%; corr +0.209, slope 0.276). Failure mode is precisely 133/560 ±1-step boundary flips (101 down, 32 up), row-clustered, no separator among pitch_mod/vmod_ph/bold/size/table; DROP-gate confusion TP=4 FP=16 FN=97 TN=443. Do NOT implement. (2) Conjunction cross-document test — VACUOUS on doc2 and POM, neither confirmed nor refuted. All 12 doc2 3-line center cells FLOOR (g1 = 30.48 ×10 / 30.50 ×2; DROP ⟺ 30.36, never seen); vp1 minimum 0.0692 > 0.055, so the conjunction fires on zero cells (TP 0 / FP 0 / FN 0 / TN 12). POM has 0 center 3-line cells. A 2-line vp<0.055 control (tbl324 r3 c5, vp 0.0372) FLOORs (g1 30.48) — the n_lines==3 clause is load-bearing. Matching notes: LCP≥18 fails on 6 rows only because first lines split into short spans; y0 verified by tm_check 0.0 + skeleton check (norm_ar + drop ا/ل absorbs the PDF's hamza/lam transposition) + y-order; doc2 pagination diverges so DROP must be tested on Word-side gaps, not phase steps. Stays banked. (3) Phase-fit disagreement re-check with full identities: lists IDENTICAL between 0.15 and 0.30 sets (69 center / 70 origin, diff 0 both ways); the 9 recovered TOC rows appear in NO disagreement list (0/4); the single cell disagreement at origin is still tbl25 r36 'الخاتمة' v=418.59 (obs 0.05 vs model 0.07; agrees at center). doc2's 62 are all chart text on pp70–80 (53 percent-labels + 9 Arabic category-axis labels, span-verified). POM's 7 are all first-on-page; 6/7 are LTR with a tight Word−WC cluster (−0.26..−0.40) that is NOT gap/2 (wrong sign — gap/2 would be +0.38..+0.60, Word below WC) — so the standing R51 "natural position" explanation stands, now with the LTR correlation and the measured offset cluster recorded; the 7th is the decorative Basmala first line (Arabic Typesetting). No disagreement is quantitatively explained by a feature in hand; all 69 are accounted for by out-of-scope / out-of-population categories. SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). Host incident: a VM replacement mid-round wiped /usr/share/fonts and PyMuPDF (fitz vanished between the r59b7 and r59c runs); fonts reinstalled from ~/workspace/fonts/ (md5s verified) + fc-cache, PyMuPDF reinstalled; no measurement used a fresh render, so no number is contaminated. **Correction to the round brief: `8a88b649…` is the r62 *render* md5, not the binary md5** — the on-disk release binary is `wordcraft-cli` (md5 `22e09194e299a690d8d68c42524689e8`), verified as the true r62 binary by a byte-identical re-render (8a88b649…, 100 pp) this round. Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, r62 render 8a88b649…).

## 2026-12-06 — Round 58: Word line-2 drop in 3-line item cells vs v3.1; [0.037,0.038] carve-out cross-document test; 0.30-tolerance re-runs — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round58.md`. **Engine stays r62: measurement-only round — no engine change, no fix shipped, no release build run (debug builds only, for the temporary anchor dump).** (1) Line-2 drop: exactly 6 dropped 2nd lines, not 15+ — all 3-line col-1 item-text cells in tbl234/237/240 r2/r3 (pp87–89), dy2 = −0.120 exactly, vp 0.0387 (r2) / 0.0490 (r3), dvp −0.0299, bands True, pitch 20.970, valign center. v3.1 catches 6/6 but adds 109 false drops on k=1 lines (116 on all 149 non-first); full-rule exact 11/149. Per-line layer projection: MOVE 138/149, fix 6, **132 new regressions** (p86 26/0/26, p87–89 37/2/35 each, p93 1/0/1) — do NOT implement. Minimal pair refutes any pure-vp rule: tbl231 r2 c1–c6 (p86, 2-line, vp 0.0387) all FLOOR while tbl234/237/240 r2 c1 (identical vp/dvp/v_k/vmod02/phi/dec/bands, 3-line) all DROP. Only separator is the fitted conjunction (n_lines==3 AND vp<0.055), TP 6 / FP 1, banked not shipped. Correction to R57 §2.4: the "20.88 first step in 17/19 classes" is the phase-grid floor step (floor_ph(v_1)−floor_ph(v_0) ∈ {20.88, 21.00}), not a drop; only 6 have n_1 = n_0 − 1 (tbl234 r3 steps [20.88, 21.15] = straddle 20.91 + drop recovery 0.24). (2) Carve-out cross-document: thesis 0/14 drops in-window (all in-gate, dec86 {0: 10, +1: 4}), doc2 0/3 (all outside the gate population — all 498 doc2 cells have pitch_mod ≤ 0.026; the 3 in-window cells are Tables 9/10/11 col-1 item cells, DROP EXCLUDED via border geometry: v_word ∈ [171.775, 172.495] vs drop needing ≥ 172.70; Word's own pitch 30.48 = hhea (18.875+7.648)×1.15, not the engine's 31.335), POM **0 cells in the window** (genuine vmod02 gap 0.035 → 0.039). Not refuted (0 drops in-window on all three) but not confirmed — stays banked and incoherent (thesis drops at 0.034 5/5 and 0.039 9/9 bracket the window); recorded as a candidate for a parent judgment call. POM dump reconstructed (571 cells, 19 tables): the R46 dump's RTL gate was why it had 1 line — relaxing the *emission* gate (shift application stays RTL-gated) recovers all POM cells plus the SM LTR col-0 cells (tbl25 r6 'Abstract' now present, v=247.797119 = R57's WC Tm). POM LTR cells do NOT follow the phase grid (median Word−WC −0.217; 343/485 near −0.24; 76 non-empty unmatched at 0.30, offset reaching −0.36) — the R49 LTR gap/2 mechanism confirmed on a new document; phase-scale dec is invalid for LTR cells. Dump-format findings from the SM validation (0/976 old lines missing): page must be `pb.pages.len()` (pb.number is the PRINTED number, trailing physical by 13 by Chapter 4); row_top is the first-line top (v − asc, 976/976); lines offsets are TOP-based (k×pitch [0, 20.97, 41.94], not baseline [0, 21.00, 42.00]) — all R44–R58 per-line features inherit that convention; left/right [0, width−10.8] (text-area width) not reproduced — reconstruction emits the Cell rect, field unused downstream. (3) 0.30 re-runs: R50 cells-tm.csv counts UNCHANGED, all 370 rows byte-identical (thesis FLOOR 151 / DROP 0 / CEIL 0 / OTHER 153; probes FLOOR 46 / DROP 2 / CEIL 13 / OTHER 5); R51 phase fit +9 cells recovered (exactly the R57 TOC rows), 3204 points, fine best 3135/3204 = 97.82%, cells 546/546, center/perfect region/boundaries/disagreements (69/70) IDENTICAL — fit strengthened, no downstream change. SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). No host incident; VM never booted. Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, r62 render 8a88b649…).

## 2026-12-06 — Round 57: TOC CEIL deep-dive; number-cell pitch from the thesis's own cells; blk39 pitch-anomaly family check — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round57.md`. **Engine stays r62: measurement-only round — no engine change, no variant built, no build run.** (1) TOC CEIL deep-dive: the full 124-para TOC table is built (62 col-1 from the dump + 58 inferred col-0 page-number cells, inference validated 0.000 on the 3 header cells; tbl25 row 6, the Latin 'Abstract' row, is missing from the anchor dump entirely and WC renders it unquantized, Tm 247.797 = v, while Word floors it to 247.70). All 124 paras carry spacing (40,40) twips, all vAlign top; the 6 bold paras are exactly the 3 header rows. R51's 5 "CEILs" are all phase-scale FLOORs — WC DROP over-fires (vmod02 0.037, pitch_mod 0.09) — and 9 more identical rows were hidden as UNMATCHED by the 0.15-pt Tm-matcher tolerance (Word−WC = 0.12+δ up to 0.20); total 14 over-fire rows (28 paras). The TRUE phase-scale CEILs are 5 rows (10 paras: tbl25 r16/r20/r21/r37/r41); no separator exists — non-monotonicity proven on vmod02 (δ=0.08: 0.038 ceils, 0.062 floors, 0.069 ceils), vmod_ph (0.112 floors, 0.108 ceils) and the phase gap; best single threshold errs 4–5 of 5; table==25 AND δ≥0.05 catches 5/5 at FP 4. Spacing (40,40) as a rule: 66 predicted CEILs, 5 true, errors 97→148 (+51); the before-spacing δ-shift (v±2.00) makes all rows off-grid; the vmod02<δ predicate (Word=floor02+δ) scores TP 5 / FP 90. Banked, not shipped: the [0.037,0.038] no-drop carve-out is 0-FP on the 488 cells but incoherent (Word drops at vmod02 0.034 and 0.039 on both sides) — a fitted 0.001-wide window with no mechanism, same class as the R54 lead. Durable lesson: the 0.15-pt matcher tolerance hides 0.12+δ differences; widen to 0.30 when recovering. FontTools: SA hhea asc 2416 / desc −979 (upm 2048) — TOC pitch 20.970 IS 11-pt SA (span size 11.04 in the Word PDF), no 14-pt mystery; 15.442 = Carlito 11 × 1.15. (2) Number-cell pitch: all 129 multi-line number cells in Tables 7–12 (44 classes) have Word pitch 21.00 rendered (20.970 unquantized), identical to WC's (WC Tm 21.000 in 44/44); candidates A (18.09) and B (17.79) miss by ~3 pt on every class (mean |Word−20.970| = 0.057 vs 2.87 / 3.17) — the 18.00 probe34-B anomaly does not reproduce in the thesis, and the 15.442 family exists there only as 8 EMPTY correlation cells (no text, unmeasurable), so probe34n's Word run remains the sole deciding test. All 344 Table 7–12 cells are vAlign=center — the top-vs-center question is untestable in the thesis. Side observation banked: Word drops the 2nd line (−0.12) of 3-line item-text cells in 15+ classes, span preserved; WC does not. (3) Pitch-anomaly scan over all 1088 decision lines (813 steps): 6 flagged (|anomaly| ≥ 0.11) — p1 blk5 k=1 +0.166 (title, 59.854), p12 blk39 k=0 +0.117 (26.523; the task's "k=1" is the line-1→line-2 step, 0-indexed k=0; Word pitch 26.640 vs WC 26.523; its p13 continuation is clean), p17 blk74 k=0 −0.152, p18 blk76 k=0 −0.182 (2-step swing in-chunk, consistent with R44's sequential-floor), p78 blk192 k=1 −0.112 (the minimal-pair partner gains an intra-chunk step anomaly while blk191's steps are clean), p79 blk197 k=0 +0.128 — 5 pitch families, 6 pages, both signs, all in 2–3-line chunks at k=0/1 (0 at k≥2 of 541 steps); bold enriched (4/6 vs 16/813 steps) but not clean (12/16 bold steps clean, signs mixed). No family, no rule ships. SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). No host incident; VM never booted. Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, r62 render 8a88b649…).

## 2026-12-06 — Round 56: probe51ceil decision matrix; narrow unblock for the 3 drop-band-blocked R1 misses; cross-link LTR 2.x.1 with SM/doc2 +1 CEILs — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round56.md`. **Engine stays r62: measurement-only round — no engine change, no variant built, no build run.** (1) probe51ceil decision matrix written BEFORE the Word run: full matrix (6 cells × DROP/FLOOR/CEIL/SPLIT, each with structural-vs-artefact verdict, R54-lead implication and DROP-gate implication, plus the low-zone discriminator and 7 aggregate patterns) recorded in the JSON manifest `~/workspace/r51-scratch/probe51ceil-decision-matrix.json` next to the readout, so the run's verdict is a lookup. Groundings: the 23 R54-lead TP rows span ALL THREE vmod zones (v02 low 8 / mid 9 / high 6), so the lead as stated is vmod-independent on the 612 — a mid/high-zone FLOOR in the probe contradicts that independence in cells; the 2 non-step-ups in the 30.592 family are blk191 (D) and blk192 (C), both multi-line, so within the family single-line ⟺ step-up (23/23). Low-zone discriminator: FLOOR on both A-low/B-low → gate threshold wrong (E1); FLOOR on exactly one → cell structure wrong (E2); DROP on both → neither (no over-fire at 0.016); CEIL on either → the DROP-gate framing itself is incomplete. Aggregate: NO CEIL in any of the 12 cells is the artefact verdict for the lead; a mid-zone CEIL is its strongest structural confirmation. (2) Narrow unblock for the 3 drop-band-blocked misses (SM blk259 p92, D2 blk394 p103, D2 blk425 p106; in-band both-pass 88 rows: D 82, E 3, B 3): NO candidate is clean — (a) pitch 30.592 fires on 0 rows (no 30.592 row exists in the 88; pitch mix 39.785×76, 20.970×12); (b) single-line 2/3 TP at FP_D 17 (errors 49→64); (c) vmod02 ∈ (0.03, 0.06) is VACUOUS (both-pass implies v02 > 0.066) and the data-driven threshold scan's best split is 3/3 at FP 51; (d) bold 1/3 at FP_D 3. The drop band stays load-bearing; POM is N/A (R1 must not be applied to LTR). (3) Cross-link LTR 2.x.1 ↔ SM/doc2 +1 CEILs: NOT one family, refuted three ways. The common coordinate is exact — `dec == round((Word_first − floor_phase(v))/0.12)` with 0 mismatches on all 313 POM rows and all 275 SM rows with woff0 — and in it the 2.x.1 rows are dec −1 (6/7) / −2 (1/7), Word BELOW the floor, while SM +1 CEILs are dec +1, Word ABOVE it: same magnitude (~1 step), opposite direction. gap/2 predicts exactly ZERO for all 148 +1 CEILs (every first run is (Simplified Arabic, Simplified Arabic), SA hhea gap = 0) and would point the wrong way anyway. The 2.x.1 rows fail the lead's pitch leg (single 7/7, bold 7/7, pitch_mod 0.0334 — 0/7 > 0.10); the lead fires on 0 POM rows. Shared shape only: a ~1-grid-step anomaly on single-line bold paragraphs in a 1.15×-inherited family (18.513 = TNR14 × 1.15). Banked observation: POM TOC bold in-table rows are dec +1 in 8/17 — LTR +1 CEILs live in TABLES, while 2.x.1 BODY rows are dec −1. SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). No host incident; VM never booted. Reference md5s unchanged (SM docx 99c2d9b9…, SM Word PDF bc2d013b…, doc2 50d2bb09…, probe51ceil 476f6ec1…, probe34e 5f4af893…, r62 render 8a88b649…).

## 2026-12-06 — Round 55: causal mechanism hunt for the 1.15× ceil (docx XML line spacing); the 12 misses; blk191/192 deep-dive with exact inputs — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round55.md`. **Engine stays r62: measurement-only round — no engine change, no variant built, no build run.** (1) Line-spacing XML: NO causal mechanism. All 25 paragraphs of the 30.592 family carry NO `w:spacing` element at all (no direct line/lineRule/before/after, pStyle None, no contextualSpacing) and inherit from docDefaults — step-ups and floors are byte-identical in the XML, and engine-computed pitch_ex/asc_ex/desc_ex are identical to 6 decimals (30.591797 / 18.875 / 7.726562). The spacing *condition* is strictly worse than the pitch *value* (single + docDefaults-inherited: 25/35 TP at FP_D 13, vs single + pitch 30.592: 23/35 at FP 0). New document fact: SM's docDefaults line=278 vs its Normal style line=276 (doc2: docDefaults 276, Normal has no spacing) — Word applies the 1.15 multiple (pitch 30.592), not the docDefaults 278 (which would give 30.808); the engine agrees. (2) The 12 misses (A+B minus the R54 lead: 26.602: 4, 39.902: 3, 39.785: 2, 30.502/20.970/53.047: 1 each) do NOT form a second clean family: restricted hunt (12 + 523 within-family comparators, line-spacing variable added) finds no single or pair separator (best pairs 8/12 TP at FP ≥ 112); position is a clean negative (0/12 first-on-page, at_top, before/after a table; page==1 only the 2 cover-page +2s); the 12 fail four different R1 legs (6 both-fail, 2 v02-only, 1 ph-only, 3 drop-band-blocked) — and unblocking the drop band would flip 82 in-band floors to +1 (88 in-band both-pass rows: D 82, E 3, B 3). (3) blk191/blk192 with exact 9-decimal inputs: identical in every formatting/spacing/style input; differ only in vmod/ph (the two legs fire in opposite directions), derived drift, content and neighbours; neither within 1e-4 of a phase boundary (nearest 13.06 / 78.98 pt) or of T=0.066; blk192's three lines all sit ph > T while blk191's all sit ph < T, but the ph-signal does not generalise (`ph > T AND v02 ≤ T` as a branch: 0 new TP, 40 new FP); 21 pair-separator candidates tested as supplementary branches, all fail with FP_DE ≥ 2 (mostly ≥ 14). The pair is the sharpest proven obstacle to any threshold CEIL branch. R1's error profile on the 612, banked: 29 FP on D+E (28 FP_D, all out-of-band; 0 in-band) + 20 missed A+B = 49. SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). No host incident; VM never booted. Reference md5s unchanged.

## 2026-12-06 — Round 54: joint mechanism hunt for +1/+2 bold headings finds no clean separator; space-before placement difference WITHDRAWN (no such difference exists) — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round54.md`. **Engine stays r62: measurement-only round — no engine change, no variant built, no build run.** Joint hunt over SM + doc2 first lines (612: 16 +2s, 19 R1-miss +1s, 129 R1-caught +1s, 302 floors, 146 drops) across content, position, run-level formatting, style/outline and following-paragraph features — singles, ~1,200 pairs and threshold scans: NO clean mechanism. Content (≤2 words 14/35, ends-colon 13/35), position (page==1 6/35; lines-since-heading/chapter all overlap), run-level (caps/smallCaps/underline/strike/vanish never occur in the cohort; mark-bold enriched 60% vs 16–31% but 21/35 at FP_C 40), style/outline (heading style 4/35; 31/35 step-ups are style-None), following paragraph (the "borrow" hypothesis is dead: next_dec ∈ (+1,+2) 12/35 at FP_C 36). Best supplementary candidate, banked not shipped: single-line AND pitch_mod > 0.10 (≡ pitch 30.592, the 1.15× default line-spacing pitch for bold SA16 with no explicit line spacing — asc/desc identical to 26.602) catches 23/35 (13/16 +2s, 10/19 misses) with ZERO FP on C+D+E, i.e. it would fix 10 B first lines with 0 new decision-data errors — but 12 misses remain across 6 pitch families (26.602: 4; 39.902: 3; 39.785: 2; 30.502/20.970/53.047: 1 each), all inseparable within-family, and the threshold is a fitted constant on n=25 with no causal mechanism, so it does not ship. Minimal pair blk191/blk192 (p78, identical formatting, one floors one ceils) defeats any threshold CEIL branch. **Space-before CORRECTION: Round 53 §2.6's "WC-vs-Word placement difference" is WITHDRAWN — no placement difference exists.** Both engines place space-before inside the cell; the probe eps (−0.99) is the anchor dump's row_top being the first-line top (v − asc, proven 479/479 thesis cells), not the true row top. Thesis: TOC tables (40,40) twips, body tables (20,20); gap term 0 on all 467 transitions; max |tm_diff| 0.120 (one grid step), no 1–2 pt shift; WC true-top spans equal prev row_h exactly on 100/100 pairs (9 +25.47 outliers are pairs spanning a skipped row). Code sites banked: boxes.rs paragraph_spacing (82–127), layout_box y += applied (321–322), table.rs row height (879) + align_dy (1013), layout_table_block row accumulation (182). Instrument bug found and fixed mid-round: the run-props extractor shadowed loop var `i` with the mark's `w:i`, collapsing ~176 paragraphs into one None key — first-draft §(c) results were void; fixed run re-verified (314/314 + 415/415 keys). SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). No host incident; VM never booted. Reference md5s unchanged.

## 2026-12-06 — Round 53: row-top/accumulation hypothesis REFUTED; CEIL re-fit on the phase scale finds no clean branch — ENGINE STAYS r62 (measurement-only)

Report: `fixes-round53.md`. **Engine stays r62: measurement-only round — no engine change, no variant built.** r62 rebuild verified byte-identical (15m 05s build; re-render md5 8a88b64936fab55df1294d2c7207666b, 100 pp). **Row-top/accumulation hypothesis REFUTED on thesis cells:** eps_k (Word border accumulation − WC true-top accumulation, n=136 rows, range [−0.090, +0.129], mean +0.0164) is a phase difference, not an independent rounding accumulation — Word row tops sit ON the phase grid, and only 22% of Word row heights are twip multiples. Best gate remains the 54-error vmod_ph baseline (T=0.01/0.02); vmod_a best 92, vmod_b 104, V1–V5 68–101, constant-offset scan best 92. Probe eps is VOID (space-before placement artifact: WC puts the +1.00 pt spacing change as an inter-row gap, Word puts it inside the cell; net v difference ≈ 0). New findings recorded: (a) Word row tops grid-snapped by the phase model (independent confirmation); (b) the space-before placement difference (thesis-unaffecting); (c) WC's last-row row_h is systematically +0.50 pt over Word's border-to-border last-row height (border bookkeeping, consistent with band_b). **CEIL re-fit on the phase scale:** (both/either) unchanged by (83.5)→(83.6) — 0 first lines change ph; SM catch 56/64, FP 11 (the 1-FP difference from Round 48 is a float-wrap fix, not the phase), doc2 73/84 FP 33, POM 14/14 FP 198 (still must not ship for LTR); phase-only variants strictly worse (R2 SM catch 45/64; the v02 leg is load-bearing — blk37 caught only via v02=0.080); G5 reproduces Round 47 exactly (SM non-bold 19/1, doc2 30/0); union R1+G5-first-line 57/64 catch, 11 FP; heading gates fail (best 62/64 at 43 FPs). Front-matter TOC CEILs: 1 true phase-scale CEIL (tbl25 r21, vmod_ph 0.109) with 15 comparators above 0.09 — no separator; 9 probe CEILs fully overlap floors. No CEIL branch is 0-error, so none ships — p12 (blk35 unreachable: bold 39.902, vmod 0.037) and the phase-gate over-fire remain open. SSIM unchanged by construction (mean 0.9822 @150 / 0.9829 @300, min 0.9632 p91, 100 pp, 0 regressions). Host incident: a VM replacement mid-round wiped /usr/share/fonts and all pip packages; fonts reinstalled from ~/workspace/fonts/ (md5s verified) + fc-cache, PyMuPDF + scikit-image 0.26.0 reinstalled; binary, render and scratch survived in ~/workspace/. Reference md5s unchanged.

## 2026-12-06 — Round 52: phase-floor-only variant (r52) implemented, measured, REVERTED; corrected cell DROP gate search finds no clean gate; p12 phase-step exception REFUTED — ENGINE STAYS r62

Report: `fixes-round52.md`. **Engine stays r62: the phase-floor-only variant was implemented, §29-tested, built and measured, then REVERTED under the ship rule (13 pages regress >0.002 at 150 dpi, 15 at 300 dpi, mean −0.0008 at both).** The variant applied `grid_phase(v)` (83.6, 167.5) to the floor only, keeping the DROP gates on the fixed 0.02 vmod. Measured: 150-dpi mean 0.9822→0.9814, min 0.9632→0.9563 (p91); per-line diagnosis on 15 pages (226 moved lines): 85 BETTER, 106 WORSE. Durable conclusion: the DROP gate must be evaluated on the same scale as the floor — r63 (phase floor + phase gate) beats floor-only on every target page. Two loss mechanisms, both gate disagreements: (a) missed true drops where vmod02 sits just above the gate threshold but vmod_ph is below it (p87–90 lines 481.87–565.75 go 0.07→0.12; also the new body-page regressions p13/p15/p27/p35/p38/p44/p57/p60 that r63 left at r62 values); (b) false drops with vmod02 < δ, dropped below the lowered phase floor (p91 body line 251.18→251.09, err 0.03→0.12). Corrected phase-scale gate search (537 cells): NO clean gate exists — best threshold T=0.02 leaves 67 errors (32 FP + 35 FN); no tested feature combination beats it; the 16 mixed Likert rows split exactly by within-row vmod_ph but identical values floor elsewhere. p12 phase-step exception REFUTED: Round 51's "Word's phase stays 0.05" was a δ-vs-absolute-phase convention error (494.47 has δ=0.05 but absolute phase 0.07, the model's band-3 phase); the v3.1+phase model is Tm-exact on p12 (resid 0.0000) and the regression is dec=+1 CEIL lines with no CEIL branch in the engine. Own-error withdrawals: the pre-build render-based prediction (+612 Tm-exact) is withdrawn — the true floor move is +δ iff vmod02 ≥ δ else δ−0.12, which a render alone cannot supply; and Tm-exact counts are not a ship criterion (SSIM punishes new 0.12 errors more than it rewards 0.03→0.00 fixes). Host incidents: Arial had been wiped from /usr/share/fonts (first re-render silently fell back to Liberation Sans; Tm cannot detect it) — reinstalled from ~/workspace/fonts/; the font checklist now includes Arial; r62 rebuild verified byte-identical (md5 8a88b64936fab55df1294d2c7207666b). Reference md5s unchanged.

## 2026-12-06 — Round 51: δ(y) IS the grid phase; phase fix (r63) implemented, measured, REVERTED; probe30b section E re-checked; CEIL 2×2 + probe34e designed — ENGINE STAYS r62

Report: `fixes-round51.md`. **Engine stays r62: the phase fix was implemented, §29-tested, built and measured, then REVERTED under the ship rule (4 pages regress >0.002 at 150 dpi: p7 −0.0027, p12 −0.0065, p92 −0.0066, p95 −0.0033).** δ(y) is the grid phase model solved in Round 46: ORIGIN 83.5, PERIOD 167.5, steps [0.03, 0.02, 0.03] — the three named hypotheses (twip rounding, pitch-units, centering-dy) are all refuted on the row-level data. Fine fit on 3195 points (537 cells + 1394 doc2 + 1264 POM): best 3126/3195; chosen (83.6, 167.5), boundaries B1=251.1, B2=418.63, B3=586.15 — the only maximum-score point giving cells 537/537. Correction: Round 50's "body lines do NOT drift" was wrong (lines45.json resid is Word − MODEL, not Word − r62 render); body lines DO drift by the same δ(y). Round 50's "Word never drops" was a labeling artifact — on the phase scale Word drops 113 cells and ceils 10; the engine drops 198 (over-drops by 95). doc2/POM: the phase model holds on doc2 tables and body (the 62 "disagreements" on pp70–80 are Excel chart/drawing text, not grid-snapped, out of scope); POM 99.41%, its 7 disagreements all first lines on their page. r63 at 150 dpi: mean 0.9822→0.9823, min 0.9632→0.9652 (p91); p86–90 improve +0.0043…+0.0058, but the phase-scale cell DROP gate over-fires at vmod_ph 0.01–0.02, and on p12 Word's phase stays 0.05 to y≈664 (the B2 step does not apply to that chunk). Phase-floor-only is the leading next candidate, unmeasured. probe30b section E from raw Tm: all three identical top-aligned cells FLOOR (tm_diff 0.000) — Round 49's "all three DROP −0.14" was bbox-based and is REFUTED; both the row rule and the vAlign rule predict DROP, Word floors. Two probes designed + built, not run in Word: probe51ceil (2×2 structure × vmod zone, WC predicts DROP on low, FLOOR on mid/high) and probe34e (2.x.1: prefix × chapter × sa, WC predicts 85.07 on all 13 pages; sign correction — the originals' anomaly is Word − WC ≈ −0.195, Word ABOVE the prediction). Predictions in `fixes-round51/probe51-wc-predictions.json`; readouts smoke-tested on WC renders. Reference md5s unchanged.

## 2026-12-06 — Round 50: cell-feature dump, Tm re-classification, the δ(y) drift, LTR '2.x.1' + option attribution, probe34c/n/d readouts — NO ENGINE CHANGE (measurement-only)

Report: `fixes-round50.md`. **Engine stays r62: measurement-only round.**
CORRECTION: Round 49's "vAlign cell rule fits all 66 probe cells with
0 errors" is WITHDRAWN — it was measured with a bbox (ink-top) matcher,
and raw-Tm re-classification disagrees with it on 222/359 cells (61.8%).
Under raw Tm, thesis cells NEVER drop and NEVER ceil (0/304); Word is
either exactly WC's grid line (151 cells) or 0.03–0.08 pt below it (153).
The residual is a row-uniform sub-grid drift δ(y) growing with absolute y
(0.00 below y≈230, +0.03 at y≈247–426, +0.05 at y≈502–573, +0.08 at
y≈596–693), superposed on real grid steps; body lines do NOT drift
(pp86–91 body resid +0.0000), so it is a table/cell phenomenon. WC's Tm
lines are all on phase 0.02 mod 0.12; Word's occupy {0.02, 0.05, 0.07,
0.10} — Word's cell baselines are not confined to WC's grid. Probe
center cells DO ceil (13, +0.12/+0.15, U-shaped in vmod: <0.032 or
>0.082) and probe top cells almost never drop (2: the known C5 miss +
the 0.044-boundary cell). No separator ships: there is no grid decision
left to separate on the thesis. Live candidates for the probe-only CEIL:
table structure (thesis tables are fixed-layout + cantSplit + tblHeader +
keepNext; probes are none of those) — a 2×2 probe is proposed, not built.
LTR: '2.x.1' still unresolved (sa=160 refuted as mechanism — the 24
non-bold sa=8.0 followers sit in the regular cluster, median +0.322);
option attribution DOUBLY REFUTED by font cmap (TNR contains U+25CB, so
○ needs no fallback; Arial lacks U+2610, yet ☐ rows cluster identically
at 1852). Both anomalies are ±1 grid step from the gap/2 prediction.
Readouts committed for probe34c (drift vs flat), probe34n (pitch 18.00
constant vs tracking before+after; majority ≥7/12), probe34d (glyph vs
indent/spacing); smoke-tested on WC renders. SSIM unchanged by
construction (dump render byte-identical to r62): 0.9822 @150, 0.9829
@300, 100 pp, 0 regressions. Next: δ(y) mechanism; CEIL 2×2 probe;
probe34c/n/d Word runs (separate coordinator).

## 2026-12-06 — Round 49: (both/either) FPs, LTR lineGap/2, probe33b readout, probe34c/n/d — NO ENGINE CHANGE (vAlign cell rule implemented, measured, REVERTED)

Report: `fixes-round49.md`. **Engine stays r62: measurement-only round.**
The vAlign cell rule (top cells drop iff pitch_mod > 0.06 AND vmod < 0.044;
center cells never drop, ceil iff vmod > 0.087) fits all 66 probe cells with
0 errors — probe33b (raw Tm, not cluster means) narrows T_c to (0.077,
0.097], and probe30b section E (all three rows of identical top-aligned
cells drop −0.14) refutes the row-based ROLE rule — but BOTH branches are
refuted on the thesis: the rule moves 47 lines on p86–89, nearly all from
r62-exact (err 0.00) to +0.12 away; a branch-separation build ((i)-only)
moves 27 of them, so center-never-drops AND center-ceils both fail on
thesis center cells. Measured Phase-11 style: mean SSIM 0.9822 @150 and
0.9829 @300, unchanged; 0 pages regressed >0.002, 0 improved; p86–89
−0.0006..−0.0012; p91 untouched (0.9632). Reverted in full; binary rebuilt
so binary == source == r62. Banked: (both/either) ceiling has NO clean
refinement (best joint Td = 0.070/Tc = 0.075 → 522/612, 17 regressions);
LTR mechanism FOUND — Word splits the external leading (lineGap/2:
dy0 ≈ gap/2, 0.297 pt @14pt; FULL RULE 259/313 = 82.7% Tm-exact, not
0-error, so not shipped; '2.x.1' rows and the option-branch attribution
still open; validated: moves 0 SM/doc2 first lines). Designed, WC-rendered,
NOT run in Word: probe34c (single-spaced bold SA16, 7 lines — drift vs
flat), probe34n (number-cell pitch: 18.09 constant vs 17.79 tracking
before+after), probe34d (LTR option separator: glyph vs indent/spacing).
Next: Round 50 cell-feature dump to find the separator (line count? dy?)
between probe and thesis center cells. Root causes per worst page
(p91 item-cell first lines; p87/p88 table pages; p12 G5 floor; p78 blk191;
p95 blk272) in the report §6.

## 2026-12-06 — Round 48: LTR anchors, probe34 readout rules, 26.602 drift, break-inflation fix — ONE FIX SHIPPED (r62)

Report: `fixes-round48.md`. **Engine r61 → r62: one fix shipped — a manual
line break (`<w:br/>`) no longer inflates its line with the paragraph mark's
taller formatting (probe34 §C: the 10 pt first-baseline error was exactly the
break run's Times 11 pt ascent 10.270 vs Calibri 10 pt 9.521, +0.749 pt).
§29 test added, verified to fail without the fix. Re-measured Phase-11 style
at 150 + 300 dpi: mean SSIM 0.9821 → 0.9822 @150, 0.9829 → 0.9829 @300;
min 0.9626 → 0.9632 (p91); 100 pp; 0 pages regressed at either DPI;
4 pages improved >0.002 (p86–89, +0.0023 @150). Ship rule PASS.**
Banked, NOT shipped: (a) LTR per-type offset rule — (bold, sa) cells predict
POM first baselines at 79–82% Tm-exactness held out (split-half; r61: 1.3%),
but it is a fit, not a mechanism; (b) corrected DROP band — single edge
T = 0.066 on phased vmod, separates all §A DROP/FLOOR rows; (c) high-vmod
ceiling (both/either) — SM 166→243/275, doc2 208→270/337 step-correct, but
5/29 regressions vs r61, so not clean; (d) cell ROLE discriminator —
header vs item separates probe34-B with 0/30 errors (engine: 12/30), but
row-index vs vAlign is confounded and SM tables sit on the confound;
(e) number-cell pitch — Word 18.00 pt exactly vs WC 15.48, component still
open. 26.602 last-line drift: NOT a general Word behaviour — probe34-A
(16 pages) shows no last-line elevation in any tested class. Root causes
per worst page (p91/p87/p88 item-cell first lines; p12 solved-phase floor;
p78 blk191 R1 FP; p95 blk272 lost DROP) in the report §4.

## 2026-12-06 — Round 47: 26.6 pitch family ("G5 AND NOT bold" + 26.602 rule), POM third document, +2 vs +1 headings — measurement-only, NO engine change

Report: `fixes-round47.md`. **No engine code changed: no candidate rule
is clean, and the third-document results refute the doc2-only keepNext
rule and bound v3.1 to phase-snapped anchors, so per the round rule this
was measurement-only; r61 numbers stand (mean SSIM 0.9821 at 150 dpi,
0.9829 at 300 dpi, min 0.9626 p91, 100 pp, 0 pages regressed).**
Step 1 (26.6 pitch family, `fixes-round47/scripts/r47a/b/c.py`):
**"G5 AND NOT bold" is a CLEAN cross-document refinement (v3.1b)** —
G5 on non-bold fires 50×, 50 ceilings (49× +1, 1× +2); on bold 2×,
0 ceilings; doc2 515→517/546 (fixes blk96/97 k1, breaks nothing), SM
unchanged 806/813 — but it cannot ship alone (needs the per-line
layer; fixes neither blk174 nor blk192), so it is banked as v3.1b.
**No 26.602 rule exists**: doc2's 37 non-first 26.602 lines (6
ceilings, 16 floors, 10 drops, 5 double-drops) overlap completely on
vp/vmod/φ/dec/k/la/dvp; best gate 17/37 vs 16/37 all-zero baseline;
forcing the DROP bands open scores 14/37 — WORSE. The error
paragraphs are bold + numbered + space_after 160, but only bold has
a vertical mechanism (pitch 26.602 vs 26.523, descent only). Two
corrections: SM has TWO chunks at 26.602, not seven (both +2
headings; zero non-first 26.602 lines); the "projected totals"
1061/1088 and 852/883 overstate any shippable engine — honest
v3.1b totals with r61 first lines are SM 920/1088 (84.6%), doc2
622/883 (70.5%); first lines, not non-first lines, are the
bottleneck (r61 Tm-exact 41.5% SM / 31.2% doc2). Step 3 (+2 vs +1
headings, `r47d/e/g.py`): 16 +2 vs 115 +1 bold headings, both
documents — **no single feature, no pair (22,366 tested, 0 clean),
no inter-chunk gap separates them**; the +2 phenomenon is still
unexplained. Step 2 (third document: POM thesis v5, TNR 14, docx md5
`e7a5bbfa…`, Word PDF 48 pp md5 `9b034af0…`,
`fixes-round47/scripts/r47k/l.py`, `tm_extract/match2.py`,
`r46e_build.py`): the pipeline exposed **two instrument bugs**
(the anchor dump's `page` is the LOGICAL number — POM's sections
restart numbering, so dump p1 held the dedication AND the Ch1 body;
Word emits Tm baselines for empty paragraphs — 153 dropped by a
bbox visibility filter), both fixed; 313/479 chunks matched, 928
lines, 0 line-count mismatches (569 table-cell paragraphs remain
unmeasured — no ANCHOR-CELL dump). **Phase model CONFIRMED on the
third document with the SAME (83.5, 167.5)**: chunk first lines
312/313 = 99.68%, body baselines 863/864 = 99.88%, 2D scan joint-top
1257/1264 = 99.45%. **keepNext-ceiling rule REFUTED**: 4 POM
candidates (Q4/Q9/Q13/Q18), TP=0 FP=4 — all floors. **v3.1b FAILS
on POM**: relative 258/615 = 42.0%, worse than the no-decision
baseline 386/615 = 62.8% — POM's per-line n′ is driven by the pitch
mismatch (WC 18.513 vs Word's effective 18.48) and phase jumps, not
vmod/vp/φ. **The anchor is the POM bottleneck**: r61 first lines
Tm-exact 4/313 = 1.3%; LTR anchors sit a median +0.315 pt low
(range 0.06–0.50) for regular TNR 14, while bold anchors ~exact
(median +0.064) — asc/desc identical for bold/regular at the same
pitch, so the offset is accumulated position (pitch drift
0.033/line, bounded by phase jumps). Next: LTR anchor work
(phase-grid snap for LTR first baselines, or pitch correction),
the 4 missed SM ceilings, the 26.602 last-line drift (probe34).
Probe34/probe40 approved 2026-12-06 ~09:30, running under a
separate coordinator (VM up under that work; this round booted
nothing, attempted no guest work); 2026-12-04 Command Center
log-confirmation still outstanding, held per the no-report order.

## 2026-12-06 — Round 46: new features for the 4 missed ceilings (all negative) + first out-of-sample test on a second document — measurement-only, NO engine change

Report: `fixes-round46.md`. **No engine code changed: no new-feature
discriminator is clean, and the second-document results validate v3.1's
existing choices rather than changing them, so per the round rule this
was measurement-only; r61 numbers stand (mean SSIM 0.9821 at 150 dpi,
0.9829 at 300 dpi, min 0.9626 p91, 100 pp, 0 pages regressed).**
Step 1 (new features for the 4 missed ceilings, `fixes-round46/scripts/r46a/b/c.py`,
`lines46.json`): later-line content, paragraph keep behaviour, following-line
decision, vertical neighbourhood, "second ceiling in a ceilinging chunk" —
**no 0-error discriminator with a mechanism**. Best: `w_nwords==1 & bold`
TP=2 FN=2 FP=0 (catches blk5 k2, blk174 k1; misses blk192/279); best
combined `to_end<=4 & (dec=+1 & bold | w_nwords==1 & bold)` TP=3 FN=1
FP=4; the (e) gate `dec=+1 & bold & vp>0.15 & k==1` TP=2 FP=1 (blk74 k1
p17, a perfect confusable with vp 0.2056). Keep behaviour is a dead end
on the thesis (all 4 missed ceilings have keepNext=False, docx and engine
agree — a Round-46 first draft misstated keepNext as all-False on the
document; it is in fact True on 84/275 chunks). The 4 missed ceilings
remain inseparable on layout + step + content + keep + next-line +
neighbourhood features. Step 2 (second document: e-marketing thesis,
docx md5 `50d2bb09…`, Word PDF 107 pp md5 `fad9e569…`,
`fixes-round46/scripts/r46d/e/f/g*.py`): the solved phase model
**(83.5, 167.5) is the BEST fit for the second document too —
1332/1394 = 95.55% of body-area Word baselines; chunk first lines
336/337 = 99.70%, matched body baselines 846/846 = 100%** — strong
out-of-sample confirmation. **la gate beats is_cont gate 1–0 on the
single disagreeing line** (blk217 p53 k3, a real drop the is_cont rule
misses; la perfect on both 39.785 cells) — v3.1 already uses la, so
nothing changes. **v3.1 per-line exactness on doc2: 515/546 = 94.32%**
(SM 99.14%), projected total 852/883 = 96.5%; 31 errors = 24 in the
26.6 pitch family (pp19–24, bold previous-study summaries; G5 fires
on bold 26.523 and never on 26.602) + 4 missed 39.785 ceilings +
3 missed 39.902 ceilings (bold & keepNext & la=0 & k==1, TP=3 FP=0 on
doc2, 0 such lines on SM — doc2-only observation). **ceil2 gate
(vmod>0.115 → +2) REFUTED out-of-sample: doc2 has 0 non-first +2
lines and the gate fires 6 times with 0 TP — C3 must NOT ship.**
Pagination diverges (WC 99 pp vs Word 107 pp — Word isolates each
index heading on its own page before its table; WC flows them
continuously), so a global content alignment replaced per-page Tm
matching (937/1043 WC lines aligned, 89.8%, 337 synthetic TM rows).
The temporary anchor dump (6-decimal, `shift_ran`-gated) was validated
on SM (288/288 chunk keys identical, re-render byte-identical) and
**reverted before commit — the tree is exactly r61 + report**. First-line
+2 headings reproduce on doc2 (10 chunks). Next round: the 26.6 family
(test "G5 AND NOT bold"), keepNext ceilings on a third document, +2
headings on both documents. Probe34/probe40 still blocked; 2026-12-04
Command Center log-confirmation still outstanding, held per the
no-report order.

## 2026-12-06 — Round 45: tm_match off-by-one FIXED, decision data rebuilt (1088 lines) — step-quantization model tested and REFUTED — measurement-only, NO engine change

Report: `fixes-round45.md`. **No engine code changed: no step variant meets
the ship gate (it must beat v3.1 on the two lines v3.1 regresses, blk174 k1
and blk192 k1, without losing anything else), so per the round rule this
was measurement-only; r61 numbers stand (mean SSIM 0.9821 at 150 dpi,
0.9829 at 300 dpi, min 0.9626 p91, 100 pp).** The Round-44 tooling debt is
closed: `tm_match.py` line 32 fixed (`n = l1−l0`, l1 exclusive — the old
`+1` invented one phantom WC line per chunk), the matching re-run, and the
decision data rebuilt (`lines45.json`, `features45.json` in
`~/workspace/r45-scratch/`; `tm_table.pre-r45.json` is the pre-fix backup).
lines45 = lines43 minus exactly the phantom `(18,83,3)` — every other line
identical; only blk83 p18's dys-derived fields changed in features45
(`tm_drift` 0.195→0.01). v3.1 re-scored on the rebuilt data is
**byte-identical** (806/813 non-first, 1061/1088 projected, same 7 errors,
292 fixed / 2 regressed vs r61), and the Round-39 phase model re-checks
identically (**269/269 chunk phases, 1041/1041 body baselines** — the
phantom sat at y≈750, outside the 70–640 body window). The
step-quantization model (Word's STEPS quantized to pitch + m·0.12 with
cumulative n) was formalised and tested in every specified form with
odd↔even held-out splits: **best step model Model A anchor δ=+0.005,
707/813 (86.9%)** vs v3.1's 806/813; free-running sequential Model B
collapses to 185/813 (22.8%); literal variant (a) is **provably identical
to r61** (Q-round prediction = dec on all 813 lines); variant (b)
cumulative-dec 374/813; variant (c) cumulative-N 67/135. The step sign is
necessary but not sufficient (F8: `dvmod_step`>0.06 gives Δn=+1 in 125
cases and 0 in 129 — a coin flip). The step rule fixes 3 of v3.1's 7
errors (blk174/192/279 k1) but **no gate selects them without regressions**
(best: `pitch≠39.785`, TP=3 FP=9; `vp>0.15 & dec==+1`, TP=2 FP=2). The
best honest free-running combination (v3.1 + ceil2 gate vmod>0.115) reaches
807/813 (projected 1062/1088, 0 new regressions) by fixing only blk39 k1
— a gate fitted on the document's single non-first +2 line, not shipped.
The blk76 −2 gate looked 0-error teacher-forced but **never fires
free-running** (it needs the true k1=−1; the engine predicts 0). The only
combination fixing both regressed lines (C4) regresses 9 lines total and
scores 1052/1088. **What remains:** the 4 missed ceilings are now proven
inseparable on layout AND step features; the ceil2 gate needs a second
document with another non-first +2 to validate; blk76's sequential drop,
the la-vs-is_cont ambiguity, the six +2 headings, and the save round-trip
are still open; probe34/probe40 still blocked on the user's go-ahead.

## 2026-12-06 — Round 44: per-line rule fitted cleanly (v3.1, 1061/1088) — measurement-only, NO engine change

Report: `fixes-round44.md`. **No engine code changed: v3.1 does not meet
the ship gate (it regresses 2 lines vs r61), so per the round rule this
was measurement-only; r61 numbers stand (mean SSIM 0.9821 at 150 dpi,
0.9829 at 300 dpi, min 0.9626 p91, 100 pp).** The round replaced Round
43's fitted tree with clean per-cell rules, each 0-error on its cell with
real threshold gaps and held-out stability (odd 404/407, even 402/406):
**39.785 dec=−1 la-split** — (la==0 & dvp<0.058) | (la>0 & vp<0.095),
158/158 (dvp gap (0.0516, 0.0652), vp gap (0.0928, 0.0975)); **39.785
dec=0 parity-split** — (k even & vp<0.0676) | (k odd & la≥1 & dvp<−0.04
& vp<0.095), 68/68 (even-k vp gap (0.0589, 0.0763)); **20.97** tab
vp<0.13, dec=−1 non-tab vp<0.061, dec=0 non-tab vp<0.072 (0 errors on
non-first lines). The **blk110/blk117 contradiction is RESOLVED** — the
separator is drift from the chunk start (dvp), not absolute vp. The
**vmod_phi threshold 0.0932 is NOT a real boundary globally** (drops
and floors interleave at identical vp; no gap) — it is real only within
cells. The **per-line R1-analog does NOT transfer** (non-first TP=3/33,
FP=8) and is removed; ceilings come from **G5** (pitch_mod≤0.0421 &
vp>0.095, TP=19 FP=0, gap (0.0939, 0.0966)) and the **late-ceiling
rule** (k≥12 & k even & vp>0.17 & la=0, TP=10 FP=0, fitted not proven).
**Rule v3.1: 806/813 non-first (99.14%), projected 1061/1088 (97.5%)**
with r41b first lines (255/275). **blk83 k3 (−2) is a PHANTOM LINE** —
tm_match.py off-by-one (n = l1−l0+1, should be l1−l0); WC has 3 lines
for blk83 p18, Word 4; it is the only phantom in the document, and the
decision table is really 1088 lines, not 1089 (real phenomenon: Word
fits 4 lines of blk83 on p18 vs WC 3 — a 0.12 pt page-break threshold
effect). blk39 k1 (+2) is real sequential-ceiling (Word step
pitch+0.117, off exactly +0.2400) and blk76 k2 (−2) real
sequential-floor (d=−0.1777); the per-line "ceiling → +1" mapping
cannot express them — only a sequential step model can. **7 errors
remain:** 4 missed ceilings (blk5 k2, blk174 k1, blk192 k1, blk279 k1 —
inseparable on layout features; blk192 k1 vs k2 share bold/dec/n_prev/
la/pitch/size), 2 sequential ±2, 1 sequential drop (blk76 k1).
**Ship gate failed: v3.1 regresses 2 lines vs r61** (blk174 k1 p71,
blk192 k1 p78 — bold ceilings where per-chunk dec=+1 was accidentally
right) while fixing 292. The la-vs-is_cont gate is empirically
indistinguishable on this document (0 disagreements); a second document
is needed to separate them. Next: a step-quantization model (Word's
steps quantized to pitch + m·0.12, n cumulative) for the ceilings and
the ±2s; tm_match.py off-by-one fix owed; six +2 headings still
unexplained; save round-trip (Phase 15) still unproven.

## 2026-12-06 — Round 43: new-feature discriminator research (blk191 / blk272) + the per-line decision model — measurement-only, NO engine change

Report: `fixes-round43.md`. **No engine code changed: no CLEAN (0-error +
mechanism) discriminator emerged, so per the round rule this was
measurement-only; r61 numbers stand (mean SSIM 0.9821 at 150 dpi, 0.9829
at 300 dpi, min 0.9626 p91, 100 pp).** The round's major discovery is
structural: **all 1089 matched body lines sit exactly on the solved phase
grid (max |resid| 0.000017), but 298 of 814 non-first lines (36.6%, in 105
chunks) differ from their chunk's first-line decision** — the engine's
per-chunk `baseline_shift` is wrong on over a third of later lines (r61
per-line exact 630/1089 = 57.9%; r41b-per-chunk 771/1089 = 70.8%). A
fitted per-line decision tree (layout-only, depth ≤ 4; content features
add nothing) reaches 91.9% train / 84.9% held-out (odd→even pages) on
non-first lines (vs 63.4% per-chunk baseline; fixes 271 lines, breaks
39) — a fitted model, not a clean rule, so it does not ship. Its top
split is **vmod_phi = vmod + φ** (the ideal's offset from the nearest
lower multiple of 0.12 on the absolute grid): DROP iff bands AND
vmod_phi < 0.0932 gives err 119/1089 (vs 149 for the old vmod+φ-gate
form); first lines err 13, or 10 with the G1 gate — but the combined
first-line projection (246/275) does not beat r41b's 255/275, and the G1
table override HURTS under vmod_phi (3 FNs fixed, 6 FPs added). The
blk110/blk117 φ=0.07 contradiction stands: same (vmod, φ), different n.
**blk191:** all three lines floor in Word ([0,0,0]); per-line R1 would
wrongly ceiling only line 0 (the FP remains) instead of all 3. **blk272:**
offsets [−1, 0] — Word drops only line 1, so even a perfect Group-B
first-line discriminator cannot make it exact under the per-chunk model.
blk260's later drops (lines 1, 5) are missed by the tree. The ±2 lines:
blk39 k1 (+2) and blk76 k2 (−2) are explained by sequential
ceiling/floor of the sequential ideal; **blk83 k3 (−2) is verified real
(Word baseline 750.22 in word-tm p18) but sequential-unexplainable.**
Cumulative drift does NOT explain the six +2 headings (best_err 3–7 on
cum_dy/cum_intra/drift_since_jump; dy0/woff0 separations are circular).
The part-A blk191 "0-error" later-line claim was destroyed by an
effective-n audit (only 6/51 TP ceilings are multi-line); drift
correlates with dec globally. An RTL-direction bug in the first-line
content feature (bullet-led lines treated as LTR) was found and fixed;
content does not separate either target. Host-side only, VM stayed
down, fonts verified present, reference md5s unchanged.

## 2026-12-06 — Round 42: 300-dpi SSIM arbiter test + exact-input discriminator search (blk191 / blk272) + the six dec=+2 headings — measurement-only, NO engine change

Report: `fixes-round42.md`. **No engine code changed: steps 2–3 found no
clean (0-error + mechanism) discriminator, so per the round rule this was
measurement-only; r61 numbers stand (mean SSIM 0.9821 at 150 dpi, 0.9829 at
300 dpi, min 0.9626 p91 / 0.9643 p87, 100 pp).** 300-dpi SSIM (same Phase-11
method, `pdftoppm -gray -r 300`, 400 PNGs, 350 s for 3 renders): r41b's
mean gain holds in direction but shrinks (+0.0007 → +0.0004); **p78 still
regresses >0.002 at 300 dpi (−0.0033, was −0.0051) but p95's regression
evaporates (−0.0023 → −0.0008) — a 150-dpi rasterization artifact.** The
Round-41 revert verdict is CONFIRMED in outcome under either arbiter, but
the diagnosis changes: only p78/blk191 is a genuine regression. r63 at 300
dpi: 4 regressing pages → 1 (p12, −0.0045). Proposed arbiter rule recorded
for a parent judgment call (Tm-exact + 300-dpi SSIM, 150-dpi as guard) —
NOT adopted. Exact-input search (anchor41b.log f32 values + features39):
**top_mod is near-degenerate** — v−asc lands within ~2e-6 of a grid
multiple for 11 chunks, so 3-decimal data corrupts top_mod by a full 0.12
for 15 chunks; G4 re-verified clean at exact inputs (0 TPs lost, blk107
safe on desc_mod). **blk191 inseparable**: inside the TP range on all 30
exact features; only 46 pair / 2940 triple conjunctions, all mechanism-free
(several use unobservable prev_dec). **blk272 inseparable**: zero 0-error
pair gates over Group-B's 32 firers (27 after removing 5 centered
allow_drop=False); on the G1-edge subset (n=8) only a 0.00056 pt vmod margin
or a mechanism-free prev_vmod split. **The six +2 headings do not separate
from the 64 ceilings / 146 floors on any exact feature, and their pPr XML
is literally identical to their +1 siblings' — the +0.24 offset is NOT a
spacing difference.** Host-side only, VM stayed down, fonts verified
present, reference md5s unchanged.

## 2026-12-06 — Round 41: narrower gates for the 4 pages Round 40 regressed (p12, p92, p95, p78) — implemented, measured exactly as predicted on first baselines (255/275), then REVERTED — 2 pages regress in SSIM >0.002

Report: `fixes-round41.md`. **Package implemented (Round-40 re-application
`8b2dd80`/`c90b25f`/`a56f671`/`23e7658` + gates G1–G5
`0e84b4b`/`9098e91`/`a8ab7c4`/`7f280d6`/`53cf7f6`/`9c4539c`/`aeffeb3`),
measured, then reverted in full (`885d0a6`); r61 numbers stand (mean SSIM
0.9821, median 0.9804, min 0.9626 p91, 100 pp).** Tm-exact on the r41b render:
**114 → 255/275 exact, 149 improved, 5 regressed — exactly the step-1
prediction, engine shift == pipeline prediction 275/275** (after a 1e-4
epsilon fix to the G4 top-mod exclusion, diagnosed from the anchor dump:
the decision data's 3-decimal inputs hid the engine's real blk267 top_mod
0.0800019 against its f32 grid). SSIM mean 0.9821 → 0.9828, 10 pages up
>0.002 (p12 +0.0048 and p92 +0.0010 fixed) — but **2 pages regressed
>0.002** (p78 −0.0051, p95 −0.0023), which the ship rule forbids. The
regressions are not isolable: p78's is the inseparable R1 false positive
blk191 (and fixing its other two chunks still left it worse than r63's
−0.0023 — SSIM is non-monotonic in chunk exactness at 150 dpi), p95's is
blk272, the one true DROP the G1 gate knowingly sacrifices. **Durable
lesson: decision data rounded to 3 decimals cannot resolve thresholds
finer than ~0.003 pt — re-check any such gate against the engine's exact
anchor-dump inputs.** Revert verified: reverted render byte-identical to
the r64 (r61) render, Tm 114/114/0, SSIM 0.9821 per-page identical to r61.
Host replacement mid-round wiped the fonts again (reinstalled, md5s
verified) and interrupted a release build (rebuilt).

## 2026-12-06 — Round 40: solved phase + R1 + DROP φ-gate implemented, measured exactly as predicted on first baselines (237/275), then REVERTED — 4 pages regress in SSIM >0.002

Report: `fixes-round40.md`. **Package implemented (d6d2cf4/cbb2a4f/95bfa2c/
a71e652), measured, then reverted in full (98f0a6e); r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp).** Tm-exact on the r63
render: **114 → 237/275 exact, 134 improved, 18 regressed — exactly the
round-39 prediction, engine shift == pipeline prediction 275/275.** SSIM
mean 0.9821 → 0.9825, 8 pages up >0.002 — but **4 pages regressed >0.002**
(p12 −0.0065, p92 −0.0060, p95 −0.0033, p78 −0.0023), which the ship rule
forbids. Cause: the phase model itself (Group-B false DROPs, non-bold
ceiling misses) + R1 FPs; no shippable subset separates (R1/gate were fit at
the solved phase). **Key diagnosis: R1's bold must read the docx first
run's w:b-else-w:bCs, not the first cluster's script-resolved bold** — the
cluster reading missed 26 ceilings (w:b-only Arabic headings and w:bCs-only
digit-led headings both read non-bold); fixing it took the render from
217/118/23 to exactly 237/134/18. Revert verified: reverted engine
re-renders 100 pp, Tm 114/114/0, SSIM 0.9821 with the r61 worst-5 list.
Probes probe40a (20.970 bullets, 53/53 WC predictions: 29 floor / 24 drop)
and probe40b (ceiling sweep + +2 pattern, 34/34: 12 floor / 22 ceiling;
both sweeps straddle the 0.0325 edge exactly) are built and WC-rendered,
awaiting the guest Word run. Host replacement mid-round wiped the fonts
(109 pp fallback render discarded; reinstalled, re-rendered 100 pp).

## 2026-12-06 — Round 39: phase model SOLVED (269/269 chunk phases, jump positions pinned to fixed absolute heights); Group-B 20.970 discriminator still absent; R1 FPs / +2s inseparable — measurement-only, no engine fix

Report: `fixes-round39.md`. **No engine fix shipped; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Host-side only (probe34 Word run still blocked; VM stayed down). The phase
model — open since round 36 — is **solved**: jumps fire at **fixed absolute
heights** (origin 83.5, T = 167.5, sizes +0.03/+0.02/+0.03 at
y = 251.00/418.53/586.05), not from the page's first baseline — 269/269 chunk
first-line phases and 1041/1041 body baselines correct, jump positions inside
tight intervals J1 ∈ (250.70, 251.21], J2 ∈ (418.49, 419.23],
J3 ∈ (585.91, 586.30]. This fixes all 4 BAD pages (p24's 6 phases exact;
p82's transitions [5, 7, 13] exact, the late 2nd transition fixed; p83/84/85
all chunk phases correct) and predicts the p86–89 staircase jumps. The
±0.02 table-page "wobbles" are a **tm_extract 0.5 pt clustering artifact**
(two raw baselines 0.12 apart averaged into a phantom baseline) — proven
from raw Tm — and the same artifact explains p91's late-line anomalies;
0/275 decision chunks have ambiguous first lines. **Pipeline with the
solved phase (phase + R1 + DROP φ-gate): 114 → 237/275 exact, 134 improved,
18 regressed** (round-38 benchmark: 227/18) — +10 exact, same regressions;
p82/83/84/86/87/88/89/91/93 go fully exact on body chunks. The phase model
is ready to ship the moment the discriminators resolve — it does NOT ship
this round (phase alone regresses 47). **Group-B 20.970: no clean
separator** — the 27 firers (16 true / 11 false) have literally identical
metrics (asc_mod 0.017, desc_mod 0.098), all first chunks, all justified;
best triple errs 1 and has no mechanism; only `table_above_page` is a
one-sided clean rule (9/16 true, 0 false). **Carry hypothesis tested and
refuted** (68/193 vs 113/193; on 83 disagreements carry is right 1×,
independent right 46×). **R1 under the solved phase: TP 51, FP 9, FN 13**;
the 5 dec=0 FPs are indistinguishable from the 51 TPs on every measured
feature. **The 6 +2 headings remain unexplained** (4/6 improve one step
under the pipeline, none exact) — new characterisation: a +2 is consistent
with Word's ideal baseline being +0.24 pt above WC's, but no feature
identifies which chunks get it. Next: probe34 guest run (still blocked) +
a body-20.970 probe + a ceiling probe, then ship phase + discriminators
together.

## 2026-12-06 — Round 38: floor-vs-ceiling separator — best partial rule R1 (49/64) + phase-model boundary errors identified; Group-B DROP discriminator refuted; dec=+2 fixes rejected — measurement-only, no engine fix

Report: `fixes-round38.md`. **No engine fix shipped; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Host-side only (probe34 Word run still blocked; VM stayed down). Built a
45-feature table over the 275 decision chunks (also corrected round 37's
`at_top`, which was True for all 275 rows — a `bool("false")` bug; real value
76 True / 199 False). **No clean floor-vs-ceiling separator exists.**
Best partial: **R1 — ceiling ⟺ bold AND vmod > 0.0325 AND (φ > 0.035 OR
lines_above ≤ 1): TP 49, FP 9, FN 15.** Clean inside bold pitch 39.902
(φ ≥ 0.05: vmod > 0.033, 0 errors on 30 C / 8 F; φ = 0.02: + lines ≤ 1,
0 errors on 5 C / 24 F) and bold 14 pt is 13/13 ceiling — but R1 fails on
the 9 non-bold ceilings (chapter-start pages p12/p77–79, desc_mod 0.088)
and 6 bold ceilings, and does not work at phase 0.02 (the engine's current
phase). Ceiling is NOT a missed phase jump (Word's phase equals the model
phase for 60/62 ceilings) and does NOT propagate (isolated single `C`s per
page). **Group-B "follows a table" discriminator REFUTED** (54/59 drops
follow body text, like all 20 false drops); a φ ≤ 0.05 gate separates pitch
39.785 nearly cleanly (40/41 drops kept, 0/10 false, 1 error: blk57) but
pitch 20.970 does not split at all. **Height-model boundary: the 4 BAD pages
(p24, p82, p83, p85) are NOT a T mis-estimate** (T = 163–164 plateau, same 4
BAD; p24/p83/p85 start at phase 0.05, p82's 2nd transition is one line late
after a table); origin confirmed first baseline (68/72 vs 11/72 line-top,
8/72 margin-72); table pages 86–89 have 9 Word transitions vs 2–3 predicted
— lead: accumulate height over ALL page lines incl. table rows. **dec=+2:
both fixes rejected with numbers** — widening the DROP desc edge 0.05 →
0.047 fixes 0/6, makes 3 worse (−0.27 → −0.39 etc.) and newly breaks 39
chunks; a bold-heading +2 rule hits 77 chunks (39 ceiling / 32 floor / 6 +2).
**Combined pipeline (phase + R1 + DROP φ-gate): 114 → 227/275 first baselines
exact, 125 improved, 18 regressed — best yet, but NOT shippable** (5 R1
false-positive floors, 5 non-bold ceiling misses, 6 pitch-20.970 false DROPs,
blk57 gate casualty, blk265 boundary). Under it p86–89 and p91 go fully exact
and p12 blk35 is fixed exactly; the remaining p12 problem is its three
non-bold ceilings (blk37/38/39).

## 2026-12-06 — Round 37: post-table gap isolated (not a table error); p12 isolated (not a section-start error); phase mechanism confirmed, ceiling rule missing — measurement-only, no engine fix

Report: `fixes-round37.md`. **No engine fix shipped; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Host-side only (probe34 Word run still blocked; VM stayed down). Post-table
gap (p86–89, p91): decomposed component by component from Tm baselines +
PDF border rects/strokes + docx — every geometric component agrees within
0.05 (last cell baseline −0.05/0.00, table bottom +0.02/+0.01, bottom→1st
baseline +0.05/−0.04); Table 11 (p91) is the exact control (dy −0.03), so
**the +0.07 is not a table-geometry error**. (Also corrected: the يتضح paras
are justified, before 0 / after 6 pt — the centered paragraph is the table
caption; the "last row 0.5 too tall" reading was a rect-top measurement
artifact.) **The phase mechanism reproduces the post-table paragraphs
exactly:** height model (T = 163.5) predicts Word's phase (0.07 on p86–89,
0.05 on p91), and with that phase WC's existing floor+DROP shift gives
Word's first baseline exactly on all five paragraphs — the DROP rule is
correct, only its phase input was wrong. p12: first chunk exact (0.00);
errors are per-chunk floor-vs-ceiling decisions (Word floors blk34/36,
ceilings blk35/37/38/39); the height model predicts Word's phase exactly
on all six p12 chunks; not a section-start error (same −0.12 on plain
pages p78/p82; section starts p81/p95 exact). **Phase-corrected shift
tested globally (275 chunks): median |dy| 0.030 → 0.000, exact 114 → 174,
improved 80 — but 47 regressions (27 missing-ceiling-rule, 16 false-DROP,
3 bold-heading dec+2, 1 phase-boundary blk265 +0.03), mean unchanged, p12
worse — NOT shipped.** Decision analysis (275 chunks): floor 146, ceiling
64, drop 59, +2 steps 6; DROP rule predicts 57/59 drops at the corrected
phase, with 20 false drops (10 same-metrics-as-post-table but following
body text, not tables). No (vmod, pitch, asc, desc) separator found for
floor-vs-ceiling. Unblocks: a ceiling probe, the height model's boundary
errors, and the Group-B DROP discriminator — all need the probe34 Word
run. Fonts were wiped by a host replacement at the round's start and
reinstalled (Simplified Arabic, Carlito, Times New Roman verified in
`fc-list`). No repo checks re-run (no engine code changed).

## 2026-12-06 — Round 36: phase-jump height model (94%), 10 pt Latin, row-top quantization — measurement-only, no engine fix

Report: `fixes-round36.md`. **No engine fix shipped; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Host-side only (probe34 Word run still blocked; VM stayed down). Phase jumps:
transitions fire at the first line whose ideal accumulated height from the
page's first baseline exceeds m·T with **T ≈ 163.5 pt** and the fixed size cycle
+0.03/+0.02/+0.03 — **68/72 pages exact (94%)** on p12–85; global accumulator,
paragraph-line schedule, top-margin origin and chunk carry-over all refuted.
The d-offset (per-chunk grid phase) still has no predictor (oracle fits 77/78
chunks; d=0 gives 80 line errors). Prototype: applying the height-model jumps
improves median |dy| 0.045 → 0.030 but regresses 212/1089 lines, and the worst
pages regress with 0 improvements (p87 0/7, p89 0/7, p88 0/6) — **not
implemented**. 10 pt Latin: measured on all 38 footnote pages (113 lines),
median |dy| 0.08, pitch diff mean −0.011 — the probe28d numbers do not
reproduce in the thesis; no fix. Row-top quantization: row first baselines dy
≤0.05, pitches match, cumulative grid mod 0.00 — already exact; no snap rule.
WC "extra" table Tm baselines are combining-mark Tm ops (+1.18/+3.33), not
extra lines. Worst-page root causes (Tm-exact): p87/88/89 post-table centered
paragraph ("يتضح من الجدول") first baseline +0.07 too low (table-bottom /
anchor error, sub-component not yet isolated); p91 is NOT a layout error
(rows exact, post-table paragraph −0.03) — its SSIM gap is the Table 12 "(…)"
font-substitution residual + para 698 phase/dy. p12 section-start anchor
−0.12..−0.19. No repo checks re-run (no engine code changed).

## 2026-12-06 — Round 35: probe34 Word run still blocked; mark-baseline "quirk" traced to GPOS (no fix); readout ready

Report: `fixes-round35.md`. **No engine fix shipped; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
The probe34 guest run is blocked a second time: a runtime security check
flagged the tool result echoing the guest PowerShell download commands, and
the notice forbids running the flagged content (including the `guest.py`
driver) on the agent's own authority — the step needs the user's plain-words
go-ahead via the parent; no file reached the guest, no `probe34-word.pdf`
exists. The VM is left running (QEMU PID 22605, control 8900, transfer 8000
serving the probe files). **Round 34 finding 5 is withdrawn: the "+1.18/+3.33
pt paren runs" are not parens — the WC subset font's ToUnicode maps them to
U+064B fathatan and U+064F dammah — and the offsets are exactly Simplified
Arabic's GPOS MarkBasePos attachment (fathatan anchor 1800 vs alef base
anchor 1580 → −220 units = −1.1816 pt at 11 pt; dammah anchor 1800 vs
yehmedial base anchor 1180 → −620 units = −3.3301 pt), carried faithfully
from the shaper through layout to the PDF Tm; Word 2013 applies the
identical offsets (its stream uses `TD` vertical moves −1.2 and −3.36) and
the mark ink lands within 0.03 pt of WC's — no bug, no fix.** Readout script
`~/workspace/r35-scratch/probe34_readout.py` is written and smoke-tested
(WC-vs-WC: all dy 0.00); WC's predictions awaiting Word's verdict: §A regular
drops while bold floors at phased vmod 0.027–0.047 (A16-150 after=6, A11-115
after=4/6; A16-115 never drops — pitch gate), §B number cells FLOOR at vmod
0.107 / DROP at 0.037. Per-line chain still blocked on phase jumps; 10 pt
Latin line-height and row-top quantization still open. No repo checks re-run
(no engine code changed).

## 2026-12-06 — Round 34: anchor-accuracy investigation (Tm-exact); NO engine change; probe34 built, Word run blocked

Report: `fixes-round34.md`. **No engine fix shipped; r61 numbers stand (mean
SSIM 0.9821, median 0.9804, min 0.9626 p91, 100 pp, 0 improved / 0 regressed).**
Measurement upgrade: exact Tm baselines replace yMin (`tm_extract.py`) — yMin
anchor errors were systematically ~0.04 low; exact anchor error median |err|
0.058, p90 0.120, max 0.276 (275/288 body chunks matched). Headline findings:
**bold first-line offset is exactly +0.12 (one grid step) in all three
size/spacing comparisons** (clean page-top exact anchor_err: SA16 1.5× reg
+0.075 / bold −0.045; SA16 1.15× reg −0.045 / bold −0.165; SA11 1.15× reg +0.057
/ bold −0.063) — hypothesis: bold descent remainder 0.047 sits just below the
DROP band's lower edge (0.05), so bold floors where regular drops; the regular
base itself has no clean fit yet and no bold fix was applied (a bare +0.12
would overshoot bold by ~0.09). **Grid phase varies per chunk (0.02/0.05/0.07/
0.10) with +0.02/+0.03 jumps every ~4 lines** (158 jumps, monotonic) — the
absolute-floor chain (r59) fits only 59/159 chunks within 0.03, so the chain
stays blocked on the phase-jump mechanism, not just anchor accuracy.
**p91 para 698 line 3 is NOT +0.14** (exact Tm: dys −0.03/−0.03/+0.09/−0.03/
−0.03/−0.03) — round 33's chain-residual diagnosis was a yMin paren artifact;
also found WC draws single-glyph paren runs +1.18/+3.33 pt below the line
baseline. probe34 (33 pp: §A bold offset sweep, §B number cells at vmod
~0.047, §C Calibri pitch) is built and WC-rendered; **its Word run is blocked:
a runtime security check flagged the tool result echoing the guest PowerShell
commands, so the guest download/export step needs the parent's go-ahead** —
the VM is left booted from `office-spss-ready` (QEMU PID 22605, VNC :1,
control 8900, transfer server 8000 serving the probe files). Temporary ANCHOR
dump reverted; tree clean at `de92185`. No repo checks re-run (no engine code
changed).

## 2026-12-06 — Round 33: probe33 cell-DROP discriminator; cell threshold 0.05 → 0.044 SHIPPED (r61); B-chain chain and body gate REVERTED

Report: `fixes-round33.md`. **One engine fix, shipped (engine r61). r61 vs r57: mean SSIM
0.9821 → 0.9821; median 0.9804; min 0.9626 (p91); 100 pp; 0 pages improved >0.002,
0 pages regressed >0.002.** The cell-DROP threshold goes 0.05 → 0.044: probe33 (Word
2013, 4 pp) proves item cells FLOOR at vmod 0.047 in every variant — first/second/
third rows, vAlign center/top, 3-line/2-line item paras (10 cells, 0 drops) — and a
line-by-line re-examination dissolves round 32's counterevidence (physical p16–p18
have no tables; their r56 moves are UPPER-rule artifacts, and the p86–p89 third
lines are chain residuals, also UPPER-moved; the threshold change itself regressed
no cell first line). Baselines: Table 7 row-1 cells move −0.07 → +0.05 (now flooring
like Word; the Table 7 row-1 cell lands on Word's 155.90 exactly); third lines go
+0.05 → +0.17 (the correct floor unmasks the chain residual). **Two builds tested
and REVERTED:** r59, the per-line absolute-floor chain (`per_line_shifts` through
`Placed::Lines`) — probe32 B-chain 30/30 exact, but thesis 18 improved / 8 regressed
(p26, p43, p59, p66, p71, p72, p77, p78): the floor model needs sub-0.06 anchor
accuracy and thesis chunk anchors are off by up to 0.15–0.21 pt (p73 para 2 starts
at −0.21); r60, the body DROP gate 0.06 → 0.05 — 0 improved / 2 regressed (p46,
p81), blocks 235/238 unfixed (their +0.12 is an anchor error, not a gate error; the
(0.05, 0.06) band is mixed in Word). Reverted builds kept as evidence in
`fixes-round33/r59-reverted/` and `fixes-round33/r60-reverted/`. Layout suite 933
passed / 3 pre-existing hyphenation failures / 2 ignored. Host incident: the Win7
VM was OOM-killed during the r61 release build (build ran while the VM was up);
probe PDF already received, disk verified intact (snapshot `office-spss-ready`
present, `qemu-img check` clean except 2 leaked clusters). Next: anchor-accuracy
investigation before re-attempting the per-line chain; a number-column cell probe at
vmod 0.047; an engine-side per-line metrics dump for p91 para 698.

## 2026-12-05 — Round 32: centered-caption gate for the DROP rule (r57); cell threshold and UPPER rule REVERTED

Report: `fixes-round32.md`. **One engine fix, shipped (engine r57). r57 vs r55: mean SSIM
0.9821 → 0.9821 (Δ 0.000000 — a 0.12 pt shift is 0.25 px at 150 dpi, below SSIM
resolution); median 0.9804; min 0.9626 (p91); 100 pp; 0 pages regressed.** A centered
paragraph no longer DROPs unless it follows a table or has space before ≥ 10 pt
(probe32/probe32b: centered targets floor in Word after a title, mid-page, after a
chart, and across a section break, but drop after a table or with before=358–360;
block 199, the centered divider title, drops correctly and is preserved by the
exceptions). Baselines: 58 words on 6 pages (p11, p81, p83, p84, p85, p90), all
centered captions or divider headings, move +0.12 pt onto Word (dy +0.10…+0.25 →
−0.02…+0.05 by exact Tm/bbox); p11 keeps a +0.11/+0.13 residual (second mechanism
on 28 pt divider lines, still open). **Two fixes tested in r56 and REVERTED:**
cell-DROP threshold 0.05 → 0.044 (fixed Table 7 row-1 cells at vmod 0.047–0.049 but
regressed ~10 other cell lines that drop at the same vmod — vmod alone does not
separate them) and the UPPER rule (vmod > 0.10 AND advance remainder < 0.04 — it
missed its design target, the Table 7 title, whose space after is 4 pt not 6 pt,
and fired falsely on the abstract heading and body lines Word floors; the Table 7
title and the abstract heading share vmod 0.117, pitch 21.032 and center alignment
yet Word treats them oppositely). Reverted build kept as evidence in
`fixes-round32/r56-reverted/`. Probe32 B-chain proves Word's cumulative rounding
is an absolute-floor model (`floor_0.02(v + k·p − 0.05)`, 30/30 lines), which needs
per-line shifts through `Placed::Lines` — a refactor for a later round. Layout
suite 933 passed / 3 pre-existing hyphenation failures; fmt/clippy/layers clean.
Release binary md5 `2c095205c29f39d4aadb23006b1dcae9` (r56 reverted:
`ac0543bfa19016d2a36cae6829d19514`). Host incident: two release builds were
SIGTERM-killed mid-compile by the runtime (~8–15 min); retrying resumed
incrementally and finished (13–24 min). Temporary SNAP/CELL probe dumps removed;
reference md5s unchanged; Win7 disk + `office-spss-ready` snapshot verified intact.

## 2026-12-05 — Round 31: the body DROP rule, re-derived for 11 pt lines (p91 body FIXED); gate test REVERTED

Report: `fixes-round31.md`. **One engine fix, shipped (engine r55). r55 vs r53: mean SSIM
0.9818 → 0.9821 (+0.0003), median 0.9798 → 0.9804, min 0.9565 → 0.9626 (p91, +0.0061);
median |dy| 0.08 → 0.07 pt; pixdiff mean 1.471 → 1.451. 8 pages improved >0.002,
0 regressed >0.002. Page count stays 100 pp.** Rule C widens the body DROP bands to
include 11 pt lines — ascent (0.02, 0.08) → (0.01, 0.08), descent (0.05, 0.09) →
(0.05, 0.10) — after a correction to Round 30: p91's body text is SA11 1.15×, not SA16
1.5× (para 698 sets `w:sz` but no `w:szCs`, so the size falls back to the Normal
style's 11 pt). The widened edges sit in observed gaps (fits, not laws); the descent
lower edge stays 0.05 because Bold 16 (desc_mod 0.047) floors in Word, and a
pitch+vmod-only rule was rejected (would drop ~45 Bold 16 chunks). **Table 12's "(…)"
second lines (+1.9–2.0) are a glyph-box difference, not a baseline error** — digits
match exactly, baselines within 0.2 pt, only Word's Arial paren box (12.31 pt) vs WC's
Liberation Sans box (10.32 pt) differs; no layout fix exists, recorded as a
font-substitution residual. **Gate test (r54) REVERTED**: `rp.bidi → rp.bidi ||
bidi_rtl` alone reproduces r52 exactly (p4 +0.0039, p100 −0.0026). Known miss: rule C
over-fires on two centered figure captions (p83/p84, +0.02 → −0.10; discriminator is
`jc=center` vs `jc=both`, Round 32 lead). p87/p88 unchanged (0.9712/0.9717): parens
+1.95, cell first lines +0.14. Host incident: a VM replacement wiped all host fonts
mid-round; the first r55 render came out 109 pp (fallback fonts), fonts reinstalled
from `~/workspace/fonts/` and re-rendered at 100 pp. Layout suite 932 passed / 3
pre-existing hyphenation failures; fmt/clippy/layers clean. Release binary md5
`4619304fbd5ae9fb35a2017179c05cfb`.

## 2026-12-05 — Round 30: the cell DROP rule, re-derived (p91, p86, p82 FIXED)

Report: `fixes-round30.md`. **One engine fix, shipped (engine r53). r53 vs r51: mean SSIM
0.9817 → 0.9818 (+0.0001), median 0.9791 → 0.9798 (+0.0007), min 0.9535 → 0.9565 (p91,
+0.0030); pixdiff mean 1.477 → 1.471. 2 pages improved >0.002, 0 regressed >0.002.
Page count stays 100 pp.** Two Word 2013 probes (probe30, probe30b) prove the DROP is a
property of the cell context, not of the metrics alone: identical Reg11 1.0× paragraphs
match WordCraft exactly (FLOOR) at page top but DROP by a full grid step (−0.14) in a
cell. The D-series (same metrics, vmod varied in 0.05 steps) pins the cell deficit δ ∈
(0.04, 0.06]. **Adopted cell rule: DROP ⟺ pitch_mod > 0.06 AND vmod < 0.05 — fits 19/20
cell points** (both thresholds are fits, not derived laws; known miss: Bold14 1.0× cell
drops at vmod 0.08 — no Bold14 cells occur in the thesis). Applied as a place-time snap
in `place_table`'s `place` closure, computed from the absolute first baseline (the
Round 29 Build D mechanism, now with the correct rule). Targets: p91 0.9535 → 0.9565,
p86 0.9732 → 0.9752, p82 0.9791 → 0.9808, p87/p88 +0.0007/+0.0008. **p91 is still
worst (0.9565):** its tables are fixed (per-line dy +0.15 → +0.05, exact Tm baselines
dy 0.00), but its body text still sits +0.12…+0.14 (body snap floors where Word drops —
a body-flow root cause) and Table 12's "(…)" second lines sit ~+1.9–2.0 off (two-line
cell pitch). Side finding: r52's p4 +0.0039 (a page with NO tables) is attributed to
Build D's flow.rs gate widening (`rp.bidi` → `rp.bidi || bidi_rtl`) — follow-up lead,
test it alone. Layout suite 932 passed / 3 pre-existing hyphenation failures; fmt/clippy/
layers clean. Release binary md5 `888044f2d6c5f31ba038c4437e2d49a8`.

## 2026-12-05 — Round 29: the 0.12 pt grid, per-chunk snap FIXED (p47/p49/p50/p67) — table path reverted

Report: `fixes-round29.md`. **Four builds, one shipped (engine r51). r51 vs r47: mean SSIM
0.9789 → 0.9817 (+0.0028), median 0.9759 → 0.9791, min 0.9535 (p91, unchanged); pages ≥0.97:
90 → 99; pixdiff mean 1.699 → 1.477. 34 pages improved >0.002, 0 regressed >0.002. Page count
stays 100 pp.** Build A (pitch quantization alone, r49): regressed, mean 0.9778, 33 pages worse.
Build B (per-chunk snap, r50): mixed, mean 0.9796, 34 improved but 20 regressed — two faults
found by signed-dy diagnosis: (1) an f32 float bug in the floor (p50's 90.86 is exactly on the
grid, floored one step low, δ = −0.24 instead of −0.12); (2) the DROP rule over-fires (p47/p45/
p22/p28 satisfy the metric bands but Word takes the floor — their baselines sit at vmod
0.09–0.11, while drops sit at 0.00–0.05). Build C fixes both — f64 grid math with a 1e-9
epsilon, and a grid-phase gate (`vmod < 0.06`, the cell midpoint, a fit to the observed gap, not
a derived law) — and ships. Targets: p47 0.9671 → 0.9790, p49 0.9671 → 0.9763, p50 0.9747 →
0.9799, p67 0.9678 → 0.9769, p72 stays fixed at 0.9805. Build D (a place-time snap for table
cells, r52): measured and REVERTED — a wash (mean identical, p4 +0.0039, p100 −0.0026); the
table pages barely moved because the DROP bands (fit to SA16 1.5×) don't fire for 11pt
single-spaced cell lines (asc_mod ≈ 0.02, desc_mod ≈ 0.10), so only the −0.02 floor snap
applies while Word drops the cell lines a full step. **p91 (0.9535, worst) is still open:** its
row tops already match Word to ≤0.10 pt, so row-top quantization (≤0.06 pt of movement) is NOT
the fix — the DROP rule needs re-deriving for 11pt cells from Word probes. p25 needs the UPPER
grid point (not cleanly separable from FLOOR). Layout suite 931 passed / 3 pre-existing
hyphenation failures; fmt/clippy/layers clean. Revert verified: the release binary md5 is again
`2869a2e16ca1c2b2884a59b968c19bd9`, byte-identical to r51's.

## 2026-12-05 — Round 28: the 0.12 pt grid — mechanism PROVEN, fix REVERTED (it regressed)

Report: `fixes-round28.md`. **Mechanism found and proven in synthetic probes, implemented as
engine r48, measured on the thesis — and REVERTED. r48 vs r47: mean SSIM 0.9789 → 0.9779
(−0.0010), 12 pages improved >0.002, 32 pages regressed >0.002, 56 neutral; pages ≥0.97 fell
90 → 80; min 0.9580 → 0.9546; pixdiff mean 1.699 → 1.777. Page count stays 100 pp. p91
0.9580 → 0.9546, p49 0.9671 → 0.9612, p67 0.9678 → 0.9616 — all three targets regressed.
The tree is back at the Round 27 engine (r47); the r48 render and metrics are kept as evidence.**
Word 2013 lays a paragraph's lines on a 1/600-inch (0.12 pt) grid: consecutive baselines differ
by multiples of 0.12 pt, cumulatively from the first baseline (probe28/28b/28c/28d, fontmap Tm);
the first baseline is snapped to the grid (0.02 + k×0.12) and sometimes one step lower (DROP),
with the DROP rule `pitch_mod > 0.06 AND 0.02 < asc_mod < 0.08 AND 0.05 < desc_mod < 0.09`
fitting 24/24 probe points (a fit, not a derived law). **Proof it works where it fires: p72,
first baseline 90.88 → 90.74 (dy 0.00) and every following line exact, SSIM +0.0093.** The
regression is a gating fault: the DROP snap was gated on the paragraph's first chunk
(`l0 == 0`), but most thesis pages start with a continuation line of a paragraph begun on the
previous page, so no snap fires there and the pitch quantization leaves a constant ~+0.12
offset that measures worse than r47's oscillation. p91 needs a separate table row-top
quantization (its single-line rows are n=0 in their own cell paragraphs). Next round:
per-chunk page-top anchor snap for continuations, then re-test the pitch quantization alone,
then the table row-top quantization. Layout suite 929 passed / 3 pre-existing hyphenation
failures after the revert; fmt/clippy/layers clean.

## 2026-12-05 — Round 27: the trailing space hangs on left-to-right-base lines (p22/p23 FIXED)

Report: `fixes-round27.md`. **One engine fix, validated. p22 0.9636 → 0.9763
(+0.0127), p23 0.9677 → 0.9798 (+0.0121). 2 pages improved >0.002, 0 regressed
>0.002. Mean SSIM 0.9787 → 0.9789, median 0.9757 → 0.9759, min 0.9580 (p91,
unchanged); all 100 pages ≥0.95 (90 ≥0.97, was 88). Page count stays 100 pp.**
`reorder_line` counted the trailing space in the line's width, so the English
footnotes sat a space (2.26 pt) too far left; Word hangs the trailing space
past the margin there. **Fix:** the trailing space is excluded from the line's
width only on an unstretched left-to-right-base line (`!line.justified &&
base_level == 0`) — a `justified` flag threaded from `align()` through
`para::Line`. Two unscoped versions were measured and NOT shipped: r45
(excluded everywhere) regressed 40 pages (one justified line per page shifted
a space right); r46 (justified-only scope) regressed 6 (a centred cover line
+18.0 pt, six headings a space or two right — Word includes the trailing space
on right-to-left-base lines). Two §29 tests pin the rule. p91/p49/p67 measured
with finer tools and found to be the noise floor (p91's ~0.15 pt constant
offset, non-accumulating, document-wide; p49/p67 indistinguishable from good
pages) — no fix guessed. Layout suite 929 passed / 3 pre-existing hyphenation
failures; fmt/clippy clean. Remaining: p91's ~0.15 pt offset, p49/p67, the
save round-trip (Phase 15, unproven).

## 2026-12-05 — Round 26: the bidi base level follows the first strong character (p22 footnote markers FIXED)

Report: `fixes-round26.md`. **One engine fix, validated. p22 0.9595 → 0.9636
(+0.0041). 1 page improved >0.002, 0 regressed >0.002. Mean SSIM 0.9786 →
0.9787, median 0.9757 → 0.9758, min 0.9580 (p91, unchanged); all 100 pages
≥0.95 (88 ≥0.97). Page count stays 100 pp.** Word puts the English footnotes'
markers at the line's start (left) and the Arabic ones' at the right; WordCraft
took the paragraph level from `w:bidi`, so the English markers landed at the
right end. **Fix:** the bidi base level follows the paragraph's first strong
character even with an explicit direction — except an explicitly left-to-right
paragraph stays left to right (#2150) — and `reorder_line` takes its fallback
level from the base level while L1 keeps the layout direction (the first
version conflated them and regressed p5 by 0.094; the split restored all 7
pages exactly). One §29 test
(`a_paragraphs_bidi_base_level_follows_its_first_strong_character`), fails
without the fix. p91's table-height excess REFUTED (Δ −0.06/0.00) and its
+0.08–0.17 pt baseline offset measured at the noise floor — no fix. Layout
suite 927 passed / 3 pre-existing hyphenation failures; fmt/clippy clean.
Remaining: p91 baseline offset, p22's ~2.3 pt footnote-line left shift,
p49/p23/p67 unmeasured.

## 2026-12-05 — Round 25 follow-up: percent sign at the paragraph level (p86–89 FIXED)

Report: `fixes-round25.md` (addendum). **One root cause, measured.** Word
renders a bare "0.0%" cell as "%0.0" (sign left of digits); WordCraft
rendered "0.0%" (sign right). The sign embedded in Arabic text already
resolved to the paragraph level (rule N1); only a paragraph with no strong
text around the number differed — unicode-bidi's W5 makes the sign a
European number (level 2) there ("0.0%" RTL → levels [2,2,2,2]; "بعدد
(53.3%) من" RTL → the `%` is level 1). **Engine fix
(`crates/layout/src/para/bidi.rs`, new
`european_terminators_to_paragraph_level`, called from `bidi_levels`):** in
a right-to-left paragraph, a level-2 run with no Latin letter has its
European terminators reset to the paragraph level (1); LTR paragraphs
untouched; a sign inside a Latin run keeps its letters' level. **Validation
r42 (100 pp, all four fixes): SSIM mean 0.9782 → 0.9786, median 0.9756 →
0.9757, min 0.9580 (p91, unchanged); pixdiff 1.742 → 1.718; pages ≥ 0.97:
84 → 88; all 100 ≥ 0.95. p86 0.9658 → 0.9760, p87 0.9633 → 0.9738, p88
0.9644 → 0.9743, p89 0.9655 → 0.9759. 4 pages improved >0.0005, 0
regressed.** Isolated (r41, fixes 1+2+3 without the border fix): p86–89
+0.0100…+0.0105 vs the face-fixes-only render, 0 regressed. One §29 test
(`percent_sign_in_a_right_to_left_paragraph_stays_with_its_number`), fails
without the fix. Layout suite 926 passed / 3 pre-existing hyphenation
failures; fmt/clippy clean. Remaining: p91 baseline offset (+0.08–0.17 pt)
+ ~0.18 pt table-height excess, p22 (footnote-ref marker placement,
0.9595), round-trip (Phase 15).

## 2026-12-05 — Fixes round 25: footnote Arabic in the theme font, punctuation stays in the cs font, table bottom border — p19/p21/p91 FIXED

Report: `fixes-round25.md`. **Three root causes, all measured.** (1)
**Footnote Arabic:** Word draws the 2,913 footnote Arabic characters in
Times New Roman 9.96 pt; WordCraft drew them in Simplified Arabic 10.0 pt
(the line height already came from the theme font since Round 11; only the
drawing face was wrong). **Engine fix (`crates/layout/src/para/builder.rs`,
new `fallback_glyph_face` + arm in `segment_keys`):** a complex-script
character the run's cs font lacks draws in the theme's major font for the
script. **36 footnote pages improved >0.002** (p19 0.9540 → 0.9719, p21
0.9566 → 0.9714, p20 +0.0068); the TNR+Arabic page set matches Word's 38
pages exactly. (2) **Punctuation in RTL runs:** Word draws `%` and `(`
`)` of table cells in Arial (the run's cs font) while digits/`.` draw in
Simplified Arabic; the Round 14 Latin arm moved everything. **Engine fix
(`latin_face_char`):** by bidi class — L/EN and number-internal separators
move to the Latin face, other neutrals stay in the cs font; AN digits stay
too. (3) **Table bottom border:** Word's bottom rule sits with its bottom
edge on the table's bottom edge ([237.62, 238.10]); WordCraft drew it half
a width below (+0.74). **Engine fix (`crates/layout/src/table.rs`,
`finish_table_rows`):** the last row's bottom rule moves up by half a width;
inside rules unchanged. Table 1 bottom centre 238.60 → 238.10 (Word 237.86);
**14 table pages improved >0.002** (p91 0.9475 → 0.9580, p87/p88/p89
+0.0035/+0.0037/+0.0037). **Validation r40 (100 pp): SSIM mean 0.9756 →
0.9782, median 0.9724 → 0.9756, min 0.9475 → 0.9580; pages ≥ 0.95: 100 (was
99), ≥ 0.97: 84 (was 71). 50 pages improved >0.002, 0 regressed.** p22
unchanged (0.9595 — it has no footnote Arabic in Word; root cause open).
Layout suite 925 passed / 3 pre-existing hyphenation failures; doc suite
357 passed; fmt/clippy clean; layers OK. Three §29 tests, each verified to
fail without its fix. Remaining: p91 baseline offset (+0.08–0.17 pt, at the
measurement noise floor) + ~0.18 pt table-height excess, p22, round-trip
(Phase 15). Note: a concurrent worker's fourth fix in this round (bidi-level
`%` direction, p86-89) is NOT in this commit or the r40 render — preserved
in `~/workspace/r25-scratch/sibling-bidi-fix.patch`, awaiting its own render.

## 2026-12-05 — Fixes round 24: cstheme glyphs through the theme face + the theme line gap — p1 and p24 FIXED

Report: `fixes-round24.md`. **Two root causes, both measured, both in the 8
paragraphs carrying their own `w:cstheme`.** (1) **Basmala kern:** WC shaped
cstheme runs in Simplified Arabic (reh+hah GPOS kern −4.69 pt) while Word
shapes them through the theme face Times New Roman (no such kern) — proven at
the shaper level first: real TNR (extracted read-only from the Win7 guest disk
via `qemu-img convert` + `ntfscat`, installed as a host prerequisite, documented
in `SETUP.md`) matches Word to ≤0.15 pt on all 11 probe words («الرحمن» 56.46
vs 56.47; «الله» 19.03 vs 19.03, the U+FDF2 ligature forms). **Engine fix
(`crates/layout/src/para/builder.rs`, `segment_keys`):** a run with its own
`w:cstheme` draws its complex-script text — digits, punctuation and spaces
included — in the theme face; the arm sits BEFORE the Latin arm (probe found the
year «2026م» digits must be TNR Bold, the cs weight, not the Latin face's
Regular). §29 test
`a_run_with_its_own_cstheme_draws_complex_text_in_the_theme_font` (incl. the
bold-cs arm-order variant; verified it fails with the arm disabled). (2)
**Vertical drift:** Word INCLUDES the theme font's hhea line gap in a cstheme
line's ascent — 4 independent pitch-into measurements match the gap to ≤0.12 pt
(p24's 36 pt divider lines by 1.8 pt); Round 11's no-gap claim was circular (a
pitch can only see the descent). **Engine fix:** `style()` uses
`line_metrics` (gap included) for the theme line face; `line_metrics_no_gap`
removed and its test updated to the new behaviour (§31). The fallback path did
NOT regress (p21 unchanged, footnote position byte-identical). **Validation r39
(100 pp): SSIM mean 0.9748 → 0.9756, median 0.9722 → 0.9724, min 0.9473 →
0.9475; pages ≥ 0.95: 99 (was 98), ≥ 0.97: 71 (was 69). p1 0.9473 → 0.9848
(Basmala widths now ≤0.07 pt off; baselines within ±0.2 pt on all 16 lines,
was −0.8…−3.0; para-11 wrap fixed as a consequence — TNR spaces are wider),
p24 0.9578 → 0.9943 (median |dy| 2.35 → 0.20). 2 pages improved, 0 regressed.**
Layout suite 922 passed / 3 pre-existing hyphenation failures (same on the
pristine tree); fonts suite 148 passed; fmt/clippy clean. Remaining: p91 root
cause (now the worst page, 0.9475; diffuse ±0.1–0.2 pt, stroke width and Latin
widths refuted), p19/p21/p22/p87, round-trip (Phase 15).

## 2026-12-05 — Fixes round 23: Allah ligature + same-family Latin face — p91 improved, 0 regressions

Report: `fixes-round23.md`. **Two root causes, both measured.** (1) **Basmala
«الله»:** the thesis's Normal style sets `w14:ligatures="none"`, so the builder
passed `[liga=0, clig=0, hlig=0, dlig=0]` to harfrust and the Allah ligature
never formed — Word draws it as the single U+FDF2 glyph (19.03 pt) even with
ligatures="none", because Word's Arabic shaper treats it as required shaping.
A `[R23]` eprintln probe proved the feature slice was the culprit (harfrust
forms the ligature with `liga` on, in every context). **Engine fix
(`crates/layout/src/para/builder.rs`, `shaping_features()`):** a complex-script
segment keeps `liga` on even when `w14:ligatures` turns it off; `clig`/`hlig`/
`dlig` still follow the setting, Latin runs untouched. §29 test
`arabic_segment_keeps_liga_on_when_ligatures_are_none`. (2) **p6 "Abstract":**
Word draws it Regular (36.34 pt), WC drew it Bold (40.16 pt) — `segment_keys`
moved Latin chars to the run's Latin face whenever the face IDs differed, but
here ascii and cs are the same family (Simplified Arabic) and the cs face is
Regular per the Round 22 `w:bCs` rule. **Engine fix:** the arm fires only when
the cs font's *family* differs from the Latin font's, not when the face IDs
differ (p91's digits, cs Arial vs Latin Simplified Arabic, still move).
**Validation r38 (100 pp): SSIM mean 0.9741 → 0.9748, median 0.9722, min
0.9365 → 0.9473; pages ≥ 0.90: 100 of 100 (98 ≥ 0.95, 69 ≥ 0.97). 9 pages
improved >0.002, 0 regressed.** p91 0.9365 → 0.9475 (+0.0110, no longer the
worst page), p17 +0.0139, p81 +0.0123, p2 +0.0044 (Ayah's «الله»); p1
0.9471 → 0.9473 («الله» 23.91 → 19.76 pt, ligature confirmed; «الرحمن»/«الرحيم»
still −4.7 pt — the separate reh+hah kern issue, Word shapes the cstheme run
through TNR), p6 0.9799 → 0.9804 ("Abstract" 40.16 → 36.31 pt, Word 36.34).
Layout suite 921 passed / 3 pre-existing hyphenation failures; doc suite 357
passed / 0 failed; fmt clean. Remaining: Basmala kern (shape cstheme runs
through the theme face for glyphs — untested probe needed), p91 root cause
(stroke width and Latin widths REFUTED; +0.1–0.3 pt baseline offset on body
lines only), vertical drift (p1 to −3.0 pt, p24), round-trip (Phase 15).

## 2026-12-05 — Fixes round 22: real Simplified Arabic Bold + the `w:bCs` rule — p1/p12/p77 FIXED

Report: `fixes-round22.md`. **Two root causes.** (1) Word uses the real **Simplified Arabic
Bold** face for the title and bold headings; WordCraft had only the Regular face and synthesised
bold. Title words measured 9.3 pt narrow (المستهلكين 120.5 vs Word 129.8); the face was fetched
from the Win7 guest (`C:\Windows\Fonts\simpbdo.ttf`, 116,376 B, md5
`55f991fdf8b6fafeea3407839babafd9`, weight 700) and installed as a host prerequisite
(`/usr/share/fonts/truetype/simplified-arabic/simpbdo.ttf`, copy at
`~/workspace/fonts/Simplified-Arabic-Bold.ttf`) — **not in the repo** (proprietary Monotype
face, AGENTS.md §25); `SETUP.md` now documents it. A bold-face-only probe (r36) fixed the
targets but regressed 30 pages (p91 0.9607 → 0.9106), proving (2): **Word bolds
complex-script text only via `w:bCs`** — table headers carry `<w:b/>` with no `<w:bCs/>` and
Word draws them in the Regular face (its p91 PDF embeds no Bold face; "المحور" 23.8 pt regular,
not 24.9 pt bold). **Engine fix (`crates/doc/src/resolve.rs`):** `bold_cs`/`italic_cs` no
longer borrow the Latin values for RTL runs either (`c.cs != Some(true) && c.rtl != Some(true)`),
plus regression test `rtl_run_borrows_no_latin_bold_for_complex_script` (§29). **Validation r37
(100 pp): SSIM mean 0.9719 → 0.9741, median 0.9712 → 0.9722, min 0.9241 → 0.9365; pages ≥ 0.90:
100 of 100 (98 ≥ 0.95). p1 FIXED 0.9241 → 0.9471 (+0.0230), p12 0.9442 → 0.9724 (+0.0282),
p77 0.9504 → 0.9822 (+0.0318); p86–p89 improved slightly; 39 pages improved, 13 regressed
(worst p91 −0.0242, now the worst page at 0.9365; p6 −0.0125), 48 neutral. Net clearly
positive, fix kept.** Remaining: p91 (Table 12 data band ink slightly low, 9.7 vs Word 10.1),
p1 Basmala (الرحمن −4.7 pt, الله +4.9 pt — regular face, not bold; a separate root cause),
p6. Doc suite 357 passed / 0 failed; layout suite 920 passed / 3 pre-existing hyphenation
failures (verified identical on the clean tree); fmt/clippy/layers clean; reference md5s
unchanged; VM booted from snapshot only to fetch the font, then shut down.

## 2026-12-05 — Fixes round 21: the second factor is line composition — p61 FIXED, all 100 pages ≥ 0.90

Report: `fixes-round21.md`. **Engine changed: `word_overrun_cap(n_spaces)` refit to
`0.3344 + 0.2141 / n_spaces`, fitted to the thesis-line values at n=13 (not to the
uniform-filler ladder).** Round 20's fit (0.3338 + 0.2270/n, f(13)=0.3513) sat on the
top edge of the 0.0009-wide thesis window [0.3504, 0.3513) and regressed p56; this
round measured the window's other side in Word 2013 (Win7 VM, 446-block probe: a
7-word n=13 ladder with uniform «البحث» filler + exact replications of the two
thesis lines at COLUMN=470). **Key finding: the ladder C-interval [0.3513, 0.3520)
and the thesis window [0.3504, 0.3512) do NOT overlap** — a single constant at n=13
cannot match both. The thesis lines measure ~0.03–0.04 pt lower in cap than
uniform-filler lines at the same n=13 (composition offset −0.0007 in f: repl-p56
f=0.3508, repl-p61 f=0.3512 vs ladder mean 0.3517). The refit lands f(13)=0.3509
inside the window (RMS 0.0006 over 18 points, n=13..29). **Validation r35 (100 pp):
SSIM mean 0.9719 (r33: 0.9706), median 0.9712, min 0.9241 (r33: 0.8497); pages ≥ 0.90:
100 of 100 (r33: 99); pixdiff 2.289 → 2.204; median |dx| 0.13 pt, |dy| 0.09 pt;
alignment 1:1 on all 100 pages. p61 FIXED 0.8497 → 0.9653 (+0.1156); p56 0.9708,
p28 0.9655, p57 0.9668 unchanged (still fixed); p50 +0.0175. Zero pages regressed
> 0.002. Worst page is now p1 (0.9241, cover).** Also found: «قرارات» is the only
splitter in the 88-word table (qaf detaches; fragment-method word_arg 35.22656) and
the p61 line is docx para 282, not 380. Layout suite 920 passed / 3 pre-existing
hyphenation failures (verified identical on the clean tree); fmt/clippy/layers clean;
reference md5s unchanged. VM shut down cleanly via QMP; disk + snapshot intact.

## 2026-12-04 — Fixes round 20: the per-word shrink cap depends on the space count — measured, implemented, and REVERTED

Report: `fixes-round20.md`. **Engine unchanged (reverted to r33)** — the n-dependent cap
was implemented, measured, and reverted because it trades one worst page for another.
**Finding (proven in Word 2013): the shrink cap depends on the number of spaces on the
line, not on the word and not on the host-minus-Word advance gap.** Synthetic probes in
Word 2013 in the Win7 VM (8 combos, 64-step 1-twip sweeps, 16 pt Simplified Arabic; 40 new
host word_args measured to fill the tuning gaps): «وتأتي» f = 0.3520 (n=13) → 0.3503 (n=14)
→ 0.3439 (n=22) → 0.3426 (n=29); «التسويق» 0.3515 (n=13) → 0.3451 (n=20) → 0.3434 (n=23);
«التي» 0.3430 at n=22 (was 0.3493 at n=14 in Round 19 — the outlier was the low space
count, not the word). At fixed n, different words give the same cap (n=13: وتأتي 0.3520 vs
التسويق 0.3515). δ_line is refuted: the largest-δ lines (ما δ=1.487, في δ=1.194) measure
the lowest caps (0.3426, 0.3434), the opposite of a δ-driven cap. Least squares over the 16
synthetic points: **cap = 0.3338 + 0.2270 / n_spaces (RMS 0.0007)**. Implemented as
`word_overrun_cap(n)` in `justify.rs` + a `space_n` counter in the line builder; the 9
pinning `room` computations in `tests.rs` updated. Validation r34 (100 pp): **p61 FIXED
0.8497 → 0.9653 (+0.1156)** and p50 +0.0175, but **p56 REGRESSED 0.9708 → 0.8432 (−0.1276)**
and p57 −0.0438; mean 0.9706 → 0.9702 (−0.0004), worst page 0.8497 → 0.8432. Both thesis
lines sit at n=13, and the cap there must fall in the 0.0009-wide window [0.3504, 0.3513)
to fix both — narrower than the sweep granularity — so a pure function of n, fitted to
synthetic data, cannot reliably land inside it. **Reverted; shipped engine is r33
(constant 0.344).** Next: find what else distinguishes the p56 line from the p61 line at
the same n=13, or pin f(13) finer than the 1-twip sweep allows. Layout suite 919 passed /
3 pre-existing hyphenation failures (verified identical on the clean tree); fmt/clippy/
layers clean; reference md5s unchanged. VM shut down cleanly via QMP; disk + snapshot
intact.

## 2026-12-04 — Fixes round 19: Word 2013's shrink cap is 0.344, not 0.355 — p56/p28/p57 FIXED, p61 regressed — DONE

Report: `fixes-round19.md`. **Engine changed: one constant** — `MAX_WORD_OVERRUN`
0.355 → **0.344** (`crates/layout/src/para/justify.rs`; the 9 pinning `room`
computations in `tests.rs` and the `space_room` doc comment updated; new
2026-12-04 entry in `docs/layout-parity.md`). Synthetic cap-factor probes rendered in
Word 2013 in the Win7 VM (Arabic: 8 words, 16 pt Simplified Arabic; Latin: 6 words,
12 pt Calibri — disambiguation): **Word 2013's cap is ~0.344 (Arabic, cluster
0.3439–0.3446, median 0.3443) and ~0.341 (Latin, median 0.3410)** — the upstream 0.355
was Word for Mac, so the difference is the product, not the script. No monotonic
word-width trend. The cap applies identically to last lines (no-trailing cross-checks
match the main transitions exactly, Arabic and Latin). Thesis re-render r33: **100 pp**,
SSIM mean **0.9691 → 0.9706**, min 0.8432 → 0.8497, pixdiff 2.387 → 2.289. **p56 FIXED
0.8432 → 0.9708 (+0.1276); p28 0.9212 → 0.9655; p57 0.9230 → 0.9668**; p70/p50/p51 also
improved; **ONE regression: p61 0.9653 → 0.8497 (−0.1156)**, now the worst page. Root
cause (r32 fit-log, para 380 L10 «التسويق»): overrun 15.109, word_arg 43.094, r32 margin
+0.1989; with 0.344 the margin is −0.275, so it breaks early and cascades (37 → 38
lines). Word needs cap ≥ 0.3504 for that word — **the cap varies by word (0.344–0.350),
so no single constant can be exact**; round 20 must find its determinant (do NOT adopt
0.351 on the thesis bounds alone — it contradicts the direct synthetic measurement).
Layout suite 919 passed / 3 pre-existing hyphenation failures (verified identical on the
clean tree); fmt/clippy/layers clean; text layer intact (القرار 110, القارر 0); reference
md5s unchanged.

## 2026-12-04 — Fixes round 18: greedy-breaker fit-test numbers measured — both candidates REFUTED, no fix — DONE

Report: `fixes-round18.md`. **Negative result — engine unchanged** (the
temporary probe was removed; `lines.rs`/`para.rs`/`paragraph.rs` reverted to
round-17 HEAD). A `WC_FIT_LOG=1`-gated probe logged the breaker's exact
fit-test numbers (x, advance, auto_space_after, kern, word_from, space_w,
shrink, right_edge, lhs, rhs, margin, word_arg, overrun) for every
shrink-assisted fit and wrap: 7822 lines (1184 PARA / 2967 LINE / 3671 FIT).
**Para 275 L6** (log para 1160, «وتأتي» cluster «ي»): x=469.7500,
advance=9.4141, asa=0, **kern=+0.0000**, word_from=447.4062,
space_w=66.0156, shrink=11.2740 (word cap binds: 0.355×word=11.2740 <
0.25×S=16.5039), lhs=479.1641, rhs=479.2840, **margin=+0.1200**,
word_arg=31.7578, overrun=11.1641, fits=True. **Para 236 L8** (log para 1122,
«معها،» cluster «،»): x=474.5156, advance=5.1016, asa=0, **kern=+0.0000**,
word_from=446.8516, space_w=60.9375, shrink=11.6318 (word cap binds:
11.6318 < 15.2344), lhs=479.6172, rhs=479.6418, **margin=+0.0246**,
word_arg=32.7656, overrun=11.6172, fits=True. **(i) kern REFUTED** (exactly
0.0000 on every decisive cluster). **(ii) universal sub-point difference
REFUTED:** the tightest kept lines have SMALLER margins than the early
lines — para 290 L10 «ك» +0.0034, para 236 L14 «ش» +0.0048 (both
spot-checked genuinely kept), vs early +0.1200 / +0.0246; all word-capped.
**(i) word width REFUTED to PDF-ink precision:** per-word ink widths agree
±0.11 pt (para 275: 13 words; para 236: 12 words); «وتأتي» Word 26.56 vs WC
26.68 and «معها،» 27.61 vs 27.69 — Word measures NARROWER, the wrong
direction (a flip needs +0.19 / +0.04 pt wider). The «لمنتج» 8.41 pt ink
difference is a Word text-layer artifact («ج» missing from the bbox row;
«كرؤية»→«كرثية» with identical widths is the same quirk class). Bounds for
round 19: a word-dependent cap factor would need f(31.76) < 0.3516,
f(32.77) < 0.3546, f(26.50) ≥ 0.3553, f(25.36) ≥ 0.3552, f(15.52) =
0.3550 — no natural rule fits (fixed cap, fixed subtraction and rounding
all refuted). Build interrupted once by a service restart (~20:11, host VM
replacement — also wiped the fonts; first r32 render was an invalid 109 pp
on fallback fonts, re-rendered valid after reinstall). **r32: 100 pp,
byte-identical to r31** (md5 `9b8aeb87abbca1fc647a5b18a3895d7d`), **SSIM mean
0.9691, median 0.9708, min 0.8432, 99/100 pages ≥0.90, 0 regressions**;
p56 0.8432, p28 0.9212, p57 0.9230 unchanged. Layout suite 919 passed / 3
pre-existing failures after the probe removal; fmt/clippy clean. Next step:
a synthetic cap-factor experiment in Word 2013, a breaker-lookahead rule,
or a direct advance measurement of «وتأتي»/«معها،» — see the report.

## 2026-12-04 — Fixes round 17: alef/reh text-layer transposition FIXED; local shrink rule REFUTED — DONE

Report: `fixes-round17.md`. **Task 2 FIXED, Task 1 CLOSED as a negative result.**
**Task 2 — the PDF text-layer alef/reh transposition is fixed.** Root cause, measured
with a debug dump of the «القرار» run: `visual_order` sorted clusters by origin x, and
the shaper offsets the alef rightwards, so its origin (526.46) sorts after the reh's
(526.01) although it belongs to its left — the pair came out swapped (القرار →
القارر). Fix (`crates/pdf/src/glyphs.rs`): a run of only right-to-left text is written
with its clusters in the reverse of their logical order; clusters (a letter and its
marks, a lam-alef) stay together and keep their within-cluster order. The first
attempt (reverse the flat glyph list) was measured and rejected — it split lam-alef
ligatures and misplaced vowel marks (3 pdf tests failed). §29 test
`rtl_nonjoining_alef_extracts_in_logical_order` added (failed before, passes after).
Thesis re-render r31: `pdftotext` returns **القرار 110, القارر 0** (r27: 0 / 110);
مراحل 25, مارحل 0. **SSIM-neutral: mean 0.9691, median 0.9708, min 0.8432 — identical
to r27 on all 100 pages (0 pages with |ΔSSIM| > 0.0005), 100 pp, 0 regressions.**
`cargo test -p wordcraft-pdf --lib`: 105 passed, 0 failed. **Task 1 — no local rule
fixes p56/p28/p57.** Hypothesis (a) refuted by measurement (`shrink_populations.py`):
342 kept lines vs 2 early lines, and the early shrink ratios (−0.762, −0.676) sit
inside the kept range (−1.444..−0.001) — no threshold separates them; Word keeps lines
shrunk to 3.25 pt gaps but breaks early from lines at 4.11–4.22 pt gaps. Hypothesis (b)
as a room-formula change refuted: the word-alone variant (B) breaks the pinned shrink
test (`'nn': overrun 5.41 of 5.51 allowed` — the test measures Word for Mac: 0.355 of
space+word), so it was reverted; the layout engine is byte-identical to round 16 (only
a comment remains). Layout suite back to baseline 919 passed / 3 pre-existing
failures. p56 (0.8432) remains the ONLY page below 0.90. Next step: instrument the
greedy breaker to log the exact fit-test numbers at para 275 L6 / para 236 L8.

## 2026-12-04 — Fixes round 16: line-count-constrained DP breaker implemented, measured, REVERTED — DONE

Report: `fixes-round16.md`. **Engine unchanged from round 15** (the DP
was implemented, measured twice and reverted; `lines.rs`/`tests.rs`
identical to round-15 HEAD `29270f7`). (1) **r28 — symmetric cost**
(round 15's objective as written: minimise lines, then sum 100|r|³):
**p56 FIXED 0.8432 → 0.9072** (DP breaks before «وتأتي», matching Word),
but **63 of 100 pages regressed**, SSIM mean 0.9691 → 0.9229, pages
≥0.90 fell 99 → 60, median |dx| 0.13 → 0.58 pt; p28 0.9212 → 0.9075,
p57 0.9230 → 0.8594. The regressions are changed breaks WITHIN the same
line count in body paragraphs where greedy already matched Word — the
round-15 census only proved Word wins on cost in the 2 divergent
paragraphs, not that the DP's cost-minimising partition equals Word's on
the other 88. (2) **r29 — shrink-only cost** (stretch free, only shrink
priced): WORSE — **101 pages**, SSIM aligned mean 0.8981, pages ≥0.90
fell to 49, bbox median |dx| 3.40 pt. With stretch free the DP has no
signal for stretch lines and the tie-break does not reproduce greedy.
(3) **r30 — reverted: 100 pp, byte-identical to r27** (md5
`405c415705cbc0f62e862a2528bfe316`), SSIM 0.9691 restored; layout suite
back to baseline 919 passed / 3 pre-existing failed. **Conclusion: the
round-15 lexicographic objective does NOT reproduce Word's breaks as a
global objective** — Word is not a global minimiser of sum 100|r|³.
Next hypotheses: a local shrink-avoidance rule in the greedy scanner
(severe-shrink threshold), or a fit-test difference of a fraction of a
point (para 275's «وتأتي» overrun 11.2 pt vs room ~11.36 pt is a 0.16 pt
margin). Also found and fixed in the reverted code: a single-word
loophole (no-spaces line cost 0 → manufactured 1-word lines) and the
bidi scoping the Latin/CJK tests forced (the objective does not
reproduce Word's Latin shrink-test behaviour — DP picked [12,12,12]
over Word's [13,13,10]). §29 test
`justified_rtl_paragraph_breaks_by_total_fit_not_greedily` added and
removed with the feature (it guards DP behaviour; listed per §32).
Mid-round a host VM replacement wiped `/usr/share/fonts` (first r29
render 110 pp on fallback fonts); fonts reinstalled from
`~/workspace/fonts/` and the render redone. Worst still: 56 (0.8432),
28 (0.9212), 57 (0.9230), 1 (0.9241), 70 (0.9369) — unchanged from
round 15.

## 2026-12-04 — Fixes round 15: duplicate top border fixed; Word's break objective identified (lexicographic: line count, then cost) — DONE

Report: `fixes-round15.md`. One engine fix + break-objective research
(r27): **SSIM mean 0.9691, median 0.9708, 100 pp — identical to r26
(max |ΔSSIM| = 0.0 per page), 0 improved, 0 regressed, 1:1 alignment.**
(1) The round-14 "duplicate top border" was the **top edge of the grey
header shading fill**, starting on the row edge while Word starts its
shading below the top border rect (p7: border [105.02, 105.50], shading
from 105.51; p91: border [96.98, 97.46], shading from 97.46).
`table.rs` `finish_table_rows` now insets the fill's top by the visible
top border's width; r27's p7 stream shows the unshifted line at y=104.97
gone (only the shifted rule at 105.22 and the fill top at 105.47 remain).
§29 test `cell_shading_starts_below_the_top_border` fails without the
fix, passes with it. SSIM-neutral at 150 dpi (a 0.48 pt move), reported
honestly as neutral. (2) **Word's break objective identified** from the
thesis data with a new partition extractor (`break_objective.py`,
`census.py` — the first working one; it had to undo pdftotext's
character-reversed Arabic, the lam-alef ligature order, dropped/misread
letters, and footnote-word collisions): **lexicographic — (1) minimise
line count, then (2) minimise sum 100|r|³ over full lines, last line
free.** Evidence: census over all 90 matchable body paragraphs — line
counts EQUAL 90, Word MORE 0; where breaks differ, Word wins on cost
2–0 (para 275: 73.8 vs 132.4; para 236: 42.0 vs 69.1); shrink test Word
3 lines vs DP 4. Last-line penalty refuted as the objective (p28's last
lines are identical, 1 word, yet its breaks diverge); balance-only-the-
last-few-lines refuted (p28: WC's last-3 0.712 beats Word's 0.908).
**No breaker implemented this round** (synthetic validation still
outstanding — the adversarial search was OOM-blocked by host memory
with the Win7 VM running; the VM later died, disk/snapshot verified
intact). **New finding:** WordCraft's PDF writer transposes adjacent
alef/reh in the embedded text (`القرار` → `القارر`, `وإذا` → `إوذا`) —
rendered glyphs correct, text layer wrong; worth its own round. Worst
still: 56 (0.8432), 28 (0.9212), 57 (0.9230), 1 (0.9241), 70 (0.9369).
**p56 still the only page below 0.90.** Next: the line-count-constrained
DP breaker (Round 16).

## 2026-12-04 — Fixes round 14: Latin digits draw in the Latin font (p91); table borders start on the row edge (p7) — DONE

Report: `fixes-round14.md`. Two engine fixes, both measured clean (r26):
**SSIM mean 0.9657 → 0.9691, median 0.9681 → 0.9708, 100 pp, 15 pages
improved >0.001, 0 regressed.** (1) Latin text in an RTL run draws in the
run's Latin font, not the cs font (`para/builder.rs` `segment_keys`): the
correlation table's digit runs carry no `w:cs`, so their cs font was the Normal
style's Arial (Liberation Sans) while Word draws them in Simplified Arabic —
r25 "0.356" bbox height 18.23 pt (Word 18.30, was 14.28), width 26.65 pt (Word
26.56, was 27.09); the segment stays marked complex so line height, size and
kerning are unchanged (unlike round 7's narrowing of `complex`, which regressed
the page count). (2) Horizontal table borders start on the row edge
(`table.rs` `finish_table_rows`): Word draws each as ONE filled rect whose top
sits on the boundary and extends down 0.48 pt; WC drew a centred stroke — both
rules shift down by half the width, inside borders stay coincident. **p7
0.9172 → 0.9783 (+0.0611)**, **p91 0.9166 → 0.9607 (+0.0441)**, p8 +0.0364,
p9/p10 +0.0222, p82–p93 +0.0031…+0.0229. p7/p91 out of the worst 5. Worst now:
56 (0.8432), 28 (0.9212), 57 (0.9230), 1 (0.9241), 70 (0.9369). **p28/p57
root-caused, not fixable this round:** break divergence in the top paragraph
cascades through the page (p28 top 65% of diff, rest 35%; 15/17 lines differ in
word sequence; p57 Word 16 lines vs WC 17) — same greedy-vs-total-fit cause as
p56; no DP re-implementation per round 13. **Known imperfection:** each table's
TOP border is drawn twice (a second, unshifted line inset ~0.2 pt — source not
identified, not a paragraph `pBdr`); inside borders are single lines.
Layout suite 918 passed / 3 pre-existing failures; both new tests fail
without their fix, pass with it. Checks: fmt clean, clippy clean. Reference
md5s unchanged. Next: p56/p28/p57 need Word's true break objective
reverse-engineered from synthetic paragraphs; fix the duplicate top border.

## 2026-12-04 — Fixes round 13: DP total-fit breaker re-implemented — p56 FIXED, but 64 pages regressed; DP REVERTED

Report: `fixes-round13.md`. Re-implemented round 11's DP total-fit
breaker from scratch (prefix sums + DAG DP, cost 100|r|³, last line
free) in `crates/layout/src/para/lines.rs`. **p56 FIXED: 0.8432 →
0.9072 (+0.0640)** — r24 p56 line 3 ends with «…معين.» exactly like
Word; the «وتأتي» break now matches. But the DP regressed **64 of 100
pages** (mean SSIM 0.9657 → 0.9026, only 52 pages ≥ 0.90, median |dx|
0.13 → 0.38 pt); only p56 improved. Worst: p74 −0.2342, p64 −0.2340,
p72 −0.2265. The DP also broke both shrink guards (layout suite 914
passed / 5 failed). **Why, measured:** the 100|r|³ cost prefers
stretch over shrink (shrink-test "nn": stretch 5.6 vs shrink 42.4 per
line, but Word picks the shrink), so the DP breaks early in most
paragraphs, making them longer and cascading pagination (r24 p64 starts
with a heading Word has at the bottom of p63). **Proof no per-line
cost works:** shrink test needs shrink-capacity factor c > 0.49, p56
needs c < 0.357 — impossible; Word accepts a higher max |r| in the
shrink test (0.751) than it rejects on p56 (0.679). **DP REVERTED
entirely** (`lines.rs` identical to round-12 HEAD, no code change in
this commit); layout suite back to 916 passed / 3 pre-existing
failures, both shrink guards passing. Engine state unchanged from
round 12: 100 pp, SSIM 0.9657, p56 0.8432 still the only page below
0.90. Next step is research, not another DP round: reverse-engineer
Word's true break objective from synthetic paragraphs in Word 2013.
Checks: fmt clean, clippy clean. Reference md5s unchanged.

## 2026-12-04 — Fixes round 12: p56 shrink measured, kashida fixed, breaker cost calibrated — DONE (biggest SSIM jump yet)

Report: `fixes-round12.md`. WordCraft still renders the SM thesis at
**100 pp vs Word's 100 pp (SSIM mean 0.9657, median 0.9682, r23
release)** — up from round 11 (0.9492). **99 of 100 pages ≥ 0.90 SSIM**;
**ZERO regressions — not one page went down**. Worst pages now: 56 (0.8432),
91 (0.9166), 7 (0.9172), 28 (0.9212), 57 (0.9230). Only p56 is below 0.90.
**Word's shrink, measured (fragment-safe):** 748 justified body lines,
218 (29%) shrunk; overrun max 19.1 pt, median 6.2 pt; spaces_ratio max
0.241 — the 0.25 spaces cap is confirmed. **Round 10's 23.2 pt figure is
REFUTED** (p13 recomputed: 15.4 pt — the old figure counted pdftotext
fragments as words). **Kashida, FIXED:** WC's words were systematically
wider than Word's on loose lines (+33.1 pt on one 10-word line) because
`justify_line` gave slack to kashida first while Word stretches the spaces;
the fix gives all slack to the spaces (`kashida.rs` kept for eligibility).
p49 +0.051, p58 +0.045, p54 +0.044 — but **p56 only 0.8398 → 0.8432**: the
«وتأتي» break divergence remains. **Breaker calibration (p56-only):**
Word's partition beats WC's on both sum 100|r|³ (58.3 vs 121.5) and minimax
(0.634 vs 0.823); a per-line shrink cap is definitively ruled out (p13
accepts ratio 0.936). The DP was NOT re-implemented this round (no code
remnants — must be rewritten from the round-11 design); re-attempting it
now that kashida is fixed is Round 13's work.
Checks: fmt clean, clippy clean, layout tests 916 passed / 3 pre-existing
failures / 2 ignored (new kashida test passes with the fix, fails without
it). Fonts were wiped by a host replacement mid-round and reinstalled
before measuring. Reference md5s unchanged.

## 2026-12-04 — Fixes round 11: p22 recovered, p7/p100 fixed, p56 attempted and reverted — DONE (best round yet)

Report: `fixes-round11.md`. WordCraft still renders the SM thesis at
**100 pp vs Word's 100 pp (SSIM mean 0.9492, median 0.9445, r22
release)** — up from round 10 (0.9431) and round 9 (0.9437).
**99 of 100 pages ≥ 0.90 SSIM** (r19: 98; r17: 97); **zero pages
regressed > 0.002**. Worst pages now: 56 (0.8398), 28 (0.9049), 57
(0.9096). Only p56 is below 0.90.
**Task 1 — p22 regression, FIXED:** Word p21 holds 13 body lines, WC
r16 held 12 — the 13th line spilled to p22. Root cause: Word renders
footnote Arabic in **Times New Roman 10 pt** (11.07 pt/line) while WC
fell back Calibri-lacking-Arabic to Simplified Arabic (16.58 pt/line),
making WC's footnote area ~13.85 pt taller (bottoms identical) and
pushing the 13th line off p21 (FIT diagnostic: line bottom 629.21 vs
limit 628.63, over by 0.58 pt). Fix (builder.rs only, line-height-only via
`line_face`): a fallback complex segment takes the theme major Bidi face
("Times New Roman", resolving to Liberation Serif metrics) for its line
height; glyphs stay Simplified Arabic. p22 **0.8284 → 0.9265**, p23
0.8644 → 0.9427.
**Task 2 — p56 total-fit breaker, IMPLEMENTED, MEASURED, REVERTED:**
a DP total-fit breaker (cost 100|r|³, last line free) was built and
measured — mean **0.9294, 37 regressions > 0.005**, p56 barely moved
0.8398 → 0.8408, and it broke 2 shrink tests — so it was fully reverted
(`lines.rs` clean). p56 remains unfixed; next step is to measure Word's
actual shrink on synthetic Arabic justified lines before any new breaker
(round 10's 23.2 pt figure was NOT reproduced in the shrink log; max
overrun found 16.53 pt).
**Task 3a — p7 TOC, FIXED:** a fixed table sizes each column by the
**widest explicit cell width in that column across all rows**, not the
grid alone (TOC rows 35–40 ask 234 pt; maxima [234, 382.7] scaled to
tblW 467.75 → [177.5, 290.3], matching Word's 250.1 pt border; the
lists of tables/figures have no `<w:tcW>` and keep the grid). p7
0.8922 → 0.9172, p8 0.9064 → 0.9425. (A first "floor at avail/ncols"
hypothesis was wrong and reverted — it moved the lists' borders too.)
**Task 3b — p100 questionnaire, FIXED:** the items («10- …») carry no
`w:bidi`, and Word reads them right to left (the "10-" at the line's
start) while WC put it at the end. Root cause: the bidi algorithm's base
level follows the first strong character (UAX #9 P2/P3) when no direction
is set, while the layout direction comes from `w:bidi` only. Setting
`rp.bidi` itself was tried and reverted (r20: mean 0.9416, 8 regressions
— it flips 128 paragraphs' layout direction). The kept fix feeds the
inferred direction only into `bidi_levels`, never `rp.bidi`. p100
**0.8997 → 0.9915**, p99 0.9035 → 0.9829, p97 0.9038 → 0.9911.
Checks: fmt clean, clippy clean, layout tests 915 passed / 3 pre-existing
failures / 2 ignored, `cargo xtask layers` OK. Reference md5s unchanged.

## 2026-12-04 — Fixes round 10: p56 drift + p23 shift — MIXED (p23 improved, p56 root-caused, p22 regressed)

Report: `fixes-round10.md`. WordCraft still renders the SM thesis at
**100 pp vs Word's 100 pp (SSIM mean 0.9431, median 0.9432, r16)** —
essentially unchanged from round 9 (0.9437). **p23 improves 0.8399 →
0.8644** and p83 0.9625 → 0.9703; **p22 regresses 0.8977 → 0.8284**
and p85 0.9774 → 0.9704; 95 of 100 pages ≥ 0.90 SSIM (unchanged).
**p23 root cause — Calibri substituted by Liberation Sans in the
footnotes (fixed as a host prerequisite):** the footnote Latin text is
Calibri 10 pt, but neither Calibri nor its metric twin Carlito is
installed, so WordCraft used Liberation Sans, ~12% wider (`Consumer`
41.4 → 46.1 pt), making footnote 2 take 3 lines instead of Word's 2,
growing the footnote area and spilling p22's 13th body line to p23.
Installing **Carlito** (OFL, google/fonts) makes the footnote widths
match Word to ±0.1 pt and footnote 2 is back to 2 lines (see SETUP.md).
**p56 root cause — greedy vs total-fit line breaking (NOT fixed):** the
compat-15 shrink gate packs an extra word onto 7 lines of para 275
(probe proof: compat 14 breaks before «وتأتي» like Word, compat 15
fits it like WordCraft). A first fix disabling the shrink for RTL was
measured, **proven wrong and reverted** (101 pp, SSIM 0.8703): Word
*does* shrink in RTL (219 of 671 body lines). No per-line gate can
reproduce Word — p56 rejects a 10.9 pt overrun while p13 accepts a
23.2 pt one, with identical paragraph properties — so Word optimises
the whole paragraph and WordCraft needs a total-fit breaker (Round 11).
**p22 regression** is a pagination cascade: Carlito moves a razor-thin
`notes_limit` threshold on p21 (12 body lines instead of 13), and the
spill shifts p22. Worst pages now: 22 (0.8284), 56 (0.8398), 23 (0.8644).
No code change in this round (the shrink-disable fix was reverted).

## 2026-12-04 — Fixes round 9: centred fixed auto-width tables floor columns at an equal share — DONE

Report: `fixes-round9.md`. WordCraft still renders the SM thesis at **100 pp
vs Word's 100 pp (SSIM mean 0.9437, median 0.9434, r15)** — up from round 8
(0.9376). **11 pages improved >0.005, 0 pages regressed; 95 of 100 pages ≥
0.90 SSIM** (was 90). **p91 0.8533 → 0.9161, p89 0.8316 → 0.9286, p87
0.8368 → 0.9346, p88 0.8395 → 0.9375**; p86 0.8435 → 0.9349, p84 0.9083 →
0.9480, p82 0.9101 → 0.9413, p90 0.9199 → 0.9480, p93 0.9353 → 0.9627. p92
unchanged at 0.9417 (round-8 fix holds); p56/p23 unchanged (0.8398/0.8399).
**The "5 pt baseline offset" was DISPROVEN:** pixel ink on p91 is identical
in Word and WordCraft r14 to the pixel and the baselines coincide exactly
(538.91 pt in both) — it was a `pdftotext -bbox` measurement artifact
(poppler reports a word's bbox as baseline ± the font's declared
ascent/descent: Simplified Arabic 12.98 pt vs Liberation Sans 8.01 pt).
**The real cause:** Word renders auto-width fixed-layout tables **wider
than their grid**; WordCraft rendered them at grid width. Rule, validated
exactly on 5 tables: **columnWidth[i] = max(gridCol[i], 468 / nCols)** —
e.g. grid [141.75, 85.05, 113.4] renders [156, 156, 156]. Scoped to
**centred tables with no explicit width and no percentage cell widths**
(the first version floored every fixed auto-width table and broke 5
existing tests). Suite 912 passed, 3 failed (same 3 pre-existing
hyphenation/proofing failures). Grey shading was never missing — the diff
was table width (p91 grey header extent now identical: 37.0–574.6 pt).

## 2026-12-04 — Fixes round 8: line-height-only fix for Word 92 — DONE

Report: `fixes-round8.md`. WordCraft still renders the SM thesis at **100 pp
vs Word's 100 pp (SSIM mean 0.9376, median 0.9424, r14)** — up from 0.9341.
**Word 92 is fixed: 0.6855 → 0.9417** (+0.2562), no longer the worst page. The
fix: a complex segment whose text has no complex-script characters (Latin
digits in an RTL run) now takes its line height from the run's Latin font via
the existing `line_face` mechanism (`line_face_for` in `builder.rs`) — the
glyphs keep drawing in the complex font, so widths and line breaking are
untouched. The correlation table's data rows are now 47 pt pitch like Word's
(was 40.5 pt: p-value rows 17.05 pt, now 23.5 pt), and the note after the table
is back on p92 in both. Word 91: 0.8140 → 0.8533, Word 93: 0.8893 → 0.9353;
**0 pages regressed**. A regression test guards it (fails without the fix:
p-value row 13.81 pt vs Arabic row 18.73 pt; passes with it). Worst pages now:
89 (0.8316), 87 (0.8368), 88 (0.8395). Residual (pre-existing, not from this
fix): Latin digits in RTL table cells sit 5 pt below their Arabic neighbours
on the same row — the main thing limiting p91; candidate for round 9.

## 2026-12-04 — Fixes round 7: keepNext threshold refined (pp 78/79 recovered); Word 92 fix reverted — DONE

Report: `fixes-round7.md`. WordCraft still renders the SM thesis at **100 pp
vs Word's 100 pp (SSIM mean 0.9341, median 0.9424, r13)** — up from 0.9318.
The round-6 regression is fully recovered: heading block 186 ("أداة البحث")
stays at the bottom of p77 (p78: 0.7835 → 0.9499, p79: 0.9248 → 0.9828),
0 pages regressed. The fix: in `keep_together` (`flow.rs`), a kept paragraph's
`need` is now based on its fit height (`own`) when the next block is a
paragraph, and on its full height when the next block is a table — the
discriminator round 6's global `own` attempt missed (it broke 3 caption
tests). Word 92 (0.6855) is unchanged and is now the worst page.

**Word 92 root cause confirmed, fix reverted:** the correlation table's
p-value rows are 17.05 pt instead of Word's 23.5 pt because the Latin digits
in the RTL runs take their line height from the style's complex-script font
(Arial) instead of the run's Latin font (Simplified Arabic) — Word picks a
character's font by script, not by run direction. The segmenter fix (narrow
`complex` to `rc.cs || is_complex_script`) made the rows match in a unit test
but changed line breaking document-wide and the render went to **102 pp**,
so it was reverted. Next (round 8): a line-height-only fix via the existing
`line_face` mechanism — tall line height from the Latin font, drawing face
unchanged. The reverted test is documented in the report for re-adding.

**Environment:** a host replacement wiped Simplified Arabic from
/usr/share/fonts again during the CLI rebuild; the first r12 render came out
at 111 pp (Noto Naskh fallback + the reverted fix). Reinstalled from
`~/workspace/fonts/Simplified-Arabic.ttf` + `fc-cache` before measuring.

## 2026-12-04 — Fixes round 6: table kept whole + keepNext counts space after — DONE

Report: `fixes-round6.md`. WordCraft still renders the SM thesis at **100 pp
vs Word's 100 pp (SSIM mean 0.9318, median 0.9422, r10)** — up from 0.9227.
The keepNext heading is fixed (Word 49: 0.7347 → 0.9238) and the table pages
improved (86: 0.74 → 0.84, 87: 0.73 → 0.83, 91: 0.69 → 0.81). 12 pages
improved, 2 regressed (pp 78/79 — see below). Word 92 (0.6855) is unchanged
and is now the worst page.

**Fix A — table kept whole** (`table_flow.rs`, `table_start_need`): a table whose
rows all have `cantSplit` and that fits on one page is kept whole — the caption
kept with it goes over with the whole table, not just its header + first-row
start. The −24.9 pt offset on p91 was the caption staying on p90 with the
header while the rows spilled to p91. **Fix B — keepNext counts space after**
(`flow.rs`, `keep_together`): the `need` omitted the kept paragraph's
`space_after` before a following paragraph (it was counted only before a
table). Heading block 145 fit by 4.0 pt without it; Word moves it. Both fixes
have regression tests verified to fail without the fix and pass with it.
Layout suite: 910 passed (908 + 2 new), 3 failed (pre-existing hyphenation).

**Regression:** the gap fix also moves heading block 186 ("أداة البحث"), which
Word keeps at the bottom of p77 — it exceeds by only 1.5 pt with the gap,
vs 6.0 pt for block 145, so Word's added amount is between 4 and 8.5 pt, not
the full 10 pt space_after. pp 78 (0.95 → 0.78) and 79 (0.98 → 0.93) are
worse. Next: refine the keepNext threshold; then Word 92 (correlation-table
note on p91 in WC vs p92 in Word, plus correlation row heights drifting ~19 pt).

**Environment:** a host restart wiped Simplified Arabic from /usr/share/fonts
and the first r9 render came out at 109 pp (Noto Naskh fallback) — reinstalled
from `~/workspace/fonts/Simplified-Arabic.ttf` + `fc-cache` before measuring.

## 2026-12-04 — Fixes round 5: Arabic kerning (GPOS `kern`) — DONE, last +1 page CLOSED

Report: `fixes-round5.md`. WordCraft now renders the SM thesis at **100 pp
vs Word's 100 pp (SSIM mean 0.9227, median 0.9421, r8)** — the Ch2 split is
closed and the alignment is 1:1 on all 100 pages. Word positions are now
essentially exact (median |dx| 0.22 pt, |dy| 0.10 pt, was 99.58 / 54.60 pt;
84.2% / 83.6% of words within 2 pt).

**Root cause (probe-measured):** WordCraft turned kerning off in the shaper
(`kern=0`) and only re-enabled it when `rc.kerned()` (the `w:kern`
"Kerning for fonts" setting) was true. The thesis has no `w:kern`, so
Arabic got no kerning at all. But Uniscribe applies the GPOS `kern`
lookups as part of Arabic shaping unconditionally — `w:kern` only gates
Latin kerning. The font has GPOS `kern` for `arab` and no legacy `kern`
table. HarfBuzz with kern on matches Word to 0.1 pt on every Table-13 word
("التواصل" 27.5 vs 27.5; full label 215.5 vs 215.4); with kern off it
reproduces the old widths exactly (29.1; 220.4). The difference is one
glyph: waw (gid 195) kerns from 885 to 585 in "التواصل".

**Fix:** `crates/layout/src/para/builder.rs` — two lines, both gated on
`rc.kerned() || key.complex`: a complex-script run always lets the shaper
kern, and `pair_with_next` now runs for complex runs (so `line_end_kern`
works for Arabic). Latin is untouched. New regression test
`arabic_shaping_kerns_like_uniscribe` (fails without the fix, verified by
stash; must use `kern: Some(0.0)` — `None` passes even unfixed because a
new Document defaults kern to 1.0). Also fixed the bidi test
`letters_join_across_a_change_of_formatting`: its sanity check required
initial/medial/final beh to be three different glyphs, but Simplified
Arabic draws initial and medial with one glyph (343) — a font property,
not an engine bug; the check now requires only initial != final. The
failure was exposed by the new test loading Simplified Arabic, not by the
kern fix (verified: it failed the same way with `builder.rs` stashed).

**Re-measurement (Phase 11 way):** SSIM 0.8456 → 0.9227, median 0.7971 →
0.9421; mean pixel diff 11.67 → 5.159. Word 42: 0.7383 → 0.9438 (single
page [42]); Word 64: 0.7346 → 0.9427; Word 74: 0.7364 → 0.9490. The 10 pt
anomaly at WC p43 top is gone (dy 0.16 pt). Worst 5 now: Word 92 (0.6855),
91 (0.6873), 87 (0.7263), 49 (0.7347), 86 (0.7404). **Remaining:** table
pages sit ~25–31 pt too high (p91 header y=73.5 vs Word 98.4); Word 92
regressed (0.8179 → 0.6855) as the table block moved a page; Word 49 is a
heading `keepNext` pagination gap (heading on WC p48, Word p49).

**Checks:** fmt clean; clippy clean; layers OK (19 crates); layout 908
passed + 3 pre-existing failures; fonts 148 passed; doc 356 passed.
Release build 14m 23s, binary 78,764,976 B. Test docx and reference PDF
md5s unchanged.

## 2026-12-04 — Fixes round 4: Phase 10 theme plumbing + paragraph-mark spaces line — DONE, cover spill CLOSED

Report: `fixes-round4.md`. WordCraft now renders the SM thesis at **101 pp
vs Word's 100 pp (SSIM mean 0.8456, r7)** — down from 102 pp. The year
"2026م" is back on p1 (r7 p1: 56 words, same as Word; year y0=693.71,
bottom within 0.45 pt of Word's). The remaining +1 is the Ch2 split at
Word p42 → WC [42,43] (shaping width, next).

**Fix A — theme plumbing:** `font_cs_theme` carried from craft-libs through
the docx bridge into `CharProps` (serde-identical enums, no bridge code
needed); a run's line-height font resolves through the theme
(`majorBidi` → Times New Roman for Arabic) when it carries `cstheme` —
**line height only**, glyphs stay in the explicit `cs` font. New
`crates/doc/src/theme.rs` (theme fonts from passthrough, mirrors
craft-libs' `bidi_theme_font`); `line_metrics_no_gap` in fonts (the theme
line-height path leaves the lineGap out — Word's Basmala is 26.58, not
27.60); `StyleRun.line_face` in layout. Basmala pitch 45.07 → 38.78 pt
(Word 38.88); supervisor baseline −30.82 pt, exactly round 3's predicted
excess. **Trap found and fixed:** `w:cstheme` is inherited (docDefaults
minorBidi + 22 majorBidi in styles) — the first render came out 77 pp
because every run got a theme line font. Only a run's OWN `w:cstheme`
counts (`font_cs_theme_direct`); a test guards it and fails on the
resolved slot. Documented limitation: `bidi_script`/themeFontLang is not
in the model (craft-libs change needed, not vendored); script is derived
from the run's text.

**Fix B — paragraph-mark spaces line:** the theme fix alone did not close
the spill — p11's spaces-only first line was 41.40 pt in WC vs ~16.64 pt
in Word. p11's paragraph mark is 36 pt while its runs are 14 pt (anomalous;
all other paragraphs' marks match their runs). `extents()` fell back to the
mark's height for any text-less line; corrected rule: a spaces-only line
takes its own spaces'/tabs' height, the mark only for a line with no
clusters at all. New test fails without the fix (verified by stash).

**Re-measurement (Phase 11 way, alignment regenerated for 101 pp, 0
disputed pages):** SSIM 0.8450 → 0.8456; median |dx| 43.18 → 33.49 pt,
|dy| 24.83 unchanged; cover SSIM 0.8746 → 0.9118, dy 11.84 → 1.83; worst 5
pages identical to r5 (table/shaping pages untouched). Drift now 0 to
Word 42, +1 after (was +2).

**Checks:** fmt clean; clippy clean (doc/fonts/layout); layers OK (19
crates); doc 356 passed, fonts 148 passed (1 ignored), layout 906 passed
+ 3 pre-existing hyphenation failures (craft-i18n data missing) + 1 new
spaces test. Release build 14m 10s, binary 78,765,128 B.

## 2026-12-04 — Fixes round 3: line/page breaking + table geometry — DONE (measurement), gap NOT closed

No engine code changed. Report: `fixes-round3.md`. The two spills were
root-caused precisely by measurement; both need work that is not a small
layout fix. WordCraft still renders the thesis at **102 pp vs Word's 100 pp
(SSIM mean 0.8450, r5)**.

**Cover spill (year "2026م" alone on WC p2): theme font for line height.**
Only 3 cover lines differ, all by the same ratio — Word uses Times New Roman
metrics (1.107×), WC uses Simplified Arabic (1.658×): Basmala 24pt Word 26.57
vs WC 39.79 (TNR (1825+443)/2048×24 = 26.578, exact); إعداد الطالبة: and
إشراف: 16pt Word 17.7 vs WC 26.5. Excess +30.7 pt (cover excess ≈27 pt).
The three paragraphs are exactly the ones whose runs carry
`w:cstheme="majorBidi"`; the theme's `majorBidi` for script `Arab` is Times
New Roman. Rule measured: a run with `cstheme` resolves its line-height font
through the theme, overriding the explicit `cs`; a run with only explicit `cs`
uses that font (p10's mark alone has `cstheme` but its runs do not, and Word
uses SimpArab). Only 8 of 314 paragraphs carry `cstheme`. craft-libs already
parses `font_cs_theme` and has `bidi_theme_font`, but the theme is not in the
model and wordcraft-doc's `CharProps` has no `font_cs_theme` field — so the
fix needs **Phase 10 plumbing** (carry it through the bridge, resolve via the
theme, use for line height only; glyphs stay in the explicit `cs` font).
Ruled out: mixed-size runs (cover-exact vs clean-Basmala docx identical),
the ":" as a separate line (WC's own layout dump shows "إعداد الطالبة:" on
one line; the ":" bbox split is a pdftotext grouping artefact — the ":"
glyph is short, so its ink top sits 7.23 pt lower), font-file difference
(Linux simpo.ttf 124,628 B v5.92 = VM copy).

**Ch2 split (Word p42 → WC [43,44]) and table pages: shaping width.**
WC fits 12.19 vs Word's 13.44 words/line in Ch2 body (~9% fewer). Tbl 13
(Cronbach, worst page p91 SSIM 0.6844): columns are **correct** — `tblLayout`
fixed, grid [227, 85, 113] pt matches the data rows' tcW; only the header
row's equal-thirds tcW is stale, and `apply_cell_widths` correctly keeps the
grid (do not "fix" it). The label wraps because WC measures it 220.4 pt vs
Word's 215.4 pt against 216.2 pt available (column 227 − default 5.4 pt
margins/side); Word has 0.8 pt spare, WC is 4.2 pt over. Word-by-word the
Arabic is ~2.6% wider in WC (worst "التواصل" +1.6 pt, +5.8%); gaps match.
Shared root cause: **harfrust vs Uniscribe advances for the same font file**.
Also noted: a single unexplained extra 10.0 pt pitch at the top of WC p43
(L0→L1 49.79 vs 39.79 elsewhere); `line_metrics` lineGap left unchanged
(Simplified Arabic gap is 0, so it cannot move this thesis, and the
Word-on-macOS basis of the existing test is unresolved).

Next: (1) Phase 10 theme plumbing — closes the cover spill (+1 page);
(2) shaping-width investigation (start with "التواصل") — closes the Ch2
split and the table pages; (3) the 10 pt anomaly at WC p43. Re-render and
re-measure the Phase 11 way after each fix. Reference files verified
unchanged by md5 (docx 99c2d9b9…, Word PDF bc2d013b…).

## 2026-12-04 — Fixes round 2: kashida justification (Phase 7 core) — DONE, gap NOT closed

Commit `0045a9e` (431 files). Implemented kashida-aware justification:
new `crates/layout/src/para/kashida.rs` (joining-type table from Unicode
ArabicShaping.txt), `justify_line` rewritten to give slack to kashida
first (even split, capped per position), then the rest to spaces; rendered
as a `Draw::Fill` rectangle (not a glyph) so the justification kashida
does not pollute the PDF text layer (the glyph version fragmented the
text layer ~3×).

**Honest result: the +2 gap did NOT close.** r5 = 102 pp (same as r3),
SSIM mean 0.8450 (r3: 0.8458), drift identical, same worst 5 pages.
Measured BEFORE coding: **Word 2013 does NOT use kashida in this
thesis** — only 2 tatweels in its 100-page PDF, both source text;
inter-word gaps Word 5.55 pt vs WordCraft 5.51 pt (identical — spaces
carry all slack). Kashida redistributes slack *within* a line; it cannot
change line breaking (breaking runs on natural widths before
justification). For this thesis kashida moves WordCraft *away* from Word
(Word stretches spaces to 5.37 pt; kashida narrows them to 4.88 pt) — the
space-only behaviour of r3 was already the Word-matching behaviour here.
Kashida is a real capability for documents whose Word rendering actually
uses it; it is not a fix for this thesis.
Remaining +2: cover-year "2026م" spill (WC p2) + one Ch2 split at Word
p42 → WC [43,44]. Next: line-breaking / page-breaking at those two
boundaries, and table geometry — not justification.
Checks: fmt, clippy, layers clean; `cargo test -p wordcraft-layout`:
906 passed, 3 failed (pre-existing, verified by stashing), 2 ignored.
Reference files verified unchanged by md5.

## 2026-12-04 — GitHub push (this repo)

- Repository created: `eltaieb-eltalib/muse-word-craft` (private).
- The 9 local commits (baseline + Phases 2, 3, 5, 6, 11) are pushed to
  `main` step by step via the GitHub Git Data API — plain `git push`
  cannot authenticate here (the stored PAT is wired for api.github.com
  only). Procedure: `push-to-github.py` (see PUSH.md).
- Note: the local baseline tree is NOT byte-identical to upstream HEAD
  (`storytold/wordcraft` 8d75a12b). It has our `ARCHITECTURE.md` added
  and lacks 18 upstream `log/` probe files (fredfix rounds 6/17/18).
  The baseline pushed here is our local tree (1,409 files, 35 MB).

## 2026-12-04 — Fixes round 1 (font substitution) — in progress

Coordinator working in `fixes-round1/` (not yet committed):
1. Re-run the smoke test with the real Simplified Arabic now installed on
   the host — does WordCraft pick up system fonts?
2. Fix 1: bundle the genuine Simplified Arabic into `assets/fonts/` OR
   wire fontdb to prefer the installed system font; verify `w:cs` /
   `font_cs` drives face choice.
3. Fix 2: Arabic entry in `script_fallbacks` + a fallback that never
   splits a joining word.
4. Verify PDF visual-order / ToUnicode for RTL.
5. Write `fixes-round1.md`.
Kashida justification is NOT in this round — it is the next turn's work
(the biggest engine change).

## 2026-12-03 — Phase 11: baseline comparison (DONE)

Compared the SM thesis (Word 2013 reference PDF, 100 pp) against the
WordCraft render (109 pp) page by page — `comparison-baseline/`.
- SSIM mean **0.8124**, median 0.7971; mean abs pixel diff 11.67.
- Position median |dx| 99.58 pt, |dy| 54.60 pt. Divider pages
  near-perfect (|dx| 2.6–7.0, |dy| 0.2–0.8).
- Worst pages: Word 6 (abstract split, SSIM 0.6519), Word 87/89/92
  (table geometry).
- Drift by section: front matter +2, Ch1 +1, Ch2 +6, Ch3/Ch4/Conclusion/
  References/Appendix 0. Total **+9 pages**.
- No content missing or invented in either direction; 83 footnotes render.
- Cover logo duplicated on WordCraft p1 (minor).

## 2026-12-03 — Root cause of the +9-page gap (measured)

**Arabic font substitution.** Simplified Arabic is name-matched to Noto
Naskh Arabic (`crates/fonts/src/word.rs:86`, `:304`):
- +3.7% wider advances, +2.7% taller lines (fontTools-measured).
- Line height is built from the substitute's hhea metrics
  (`word.rs:756` `line_metrics()`, `lines.rs:589–596`): 40.9 vs Word's
  39.8 pt/line (+1.1 pt × ~2,500 lines).
- Justified lines absorb width via spaces only (no kashida), so lines
  break earlier (~7–8 words/line vs Word's ~10–11 in Ch2).
Also flagged: data-table `tblGrid` sums (340–482 pt) disagree with
first-row `tcW` sums (468 pt) in all 13 tables — the table-geometry cause
for the worst table pages.

## 2026-12-03 — Phase 6: prior-art research (DONE)

`prior-art.md` — all 9 user-listed sources apply with caveats. Three new
benchmark tests added: `justify-kashida`, `rtl-narrow-block`,
`line-spacing-matrix`. Two ONLYOFFICE community threads were unread
(fetch failed) and are marked as such in the file.

## 2026-12-03 — Phase 5: settings comparison (DONE)

`word-settings-comparison.html` — 59 settings: **39 match / 12 differ /
8 unknown**. Geometry all matches (Letter, 1″ margins, 14 sections,
restarts lowerRoman i; decimal 1/13/64/67/80/83, footnote restart each
page, cell margins 108 twips). Differences concentrate in fonts +
justification + line height. The 8 unknowns all trace to craft-libs not
being vendored (docGrid snapping, docDefaults, themeFontLang,
defaultTabStop, etc.).

## 2026-12-03 — Phase 2: architecture (DONE)

`ARCHITECTURE.md` (922 lines). WordCraft 0.18.1, Rust edition 2024, MIT
OR Apache-2.0, 15 crates, 3 apps (desktop, CLI, WASM). Custom pure-Rust
layout engine (no browser/CSS). Arabic shaping = real HarfBuzz via
pure-Rust harfrust 0.13.3; bidi = real UAX #9 via unicode-bidi 0.3.18.
Model already carries `rtl` / `cs` / `font_cs` / `size_cs` / `lang_bidi`,
`ParaProps.bidi`, `SectionProps.rtl`, `Document.passthrough`.
GAPS found:
- (a) no Arabic font bundled (`assets/fonts/` = Inter, JetBrains Mono,
  Source Sans 3, Source Serif 4 only);
- (b) **no kashida/tatweel justification** — spaces only
  (`layout/src/para/justify.rs`, `lines.rs:813` `justify_line`);
- (c) no Arabic arm in `script_fallbacks` (`fonts/src/script.rs`);
- (d) "Simplified Arabic" name-matched to Naskh substitutes
  (`fonts/src/word.rs:86–87, 304`), no metric twin;
- (e) PDF RTL is a separate re-derivation (`pdf/src/glyphs.rs`
  `visual_order`).
CRITICAL: the DOCX parser is NOT in this checkout — `crates/docx` is a
thin bridge to `craft-docx` / `craft-wordmodel` in external craft-libs
rev `d73e274…` (not vendored); DOCX-parser work needs that source.

## 2026-12-03 — Phase 3: reference environment (DONE)

`REFERENCE_ENV.md` — Word 2013 SP1 32-bit (WINWORD.EXE 15.0.4569.1504),
Windows 7 Pro SP1 32-bit, locale 0409 en-US, Simplified Arabic at
`C:\Windows\Fonts\simpo.ttf` (124,628 B, genuine Monotype).

## 2026-12-03 — Phase 1: independent copy (DONE)

- Upstream: `https://github.com/storytold/wordcraft` (ArtCraft team's
  pure-Rust clean-room Word reimplementation), HEAD
  `8d75a12b482092a9188022e9b956f9fad6f71404`. Pristine clone kept
  read-only at `~/workspace/.wordcraft-upstream/`.
- This repo is the independent copy for Arabic fidelity work.
- Toolchain: rustc/cargo 1.100.1 via rustup. Build OK:
  `cargo build -p wordcraft-cli --release` in 16m 13s; binary
  `target/release/wordcraft-cli` (78,710,904 B), `wordcraft-cli 0.18.1`.
- Build gotcha: cargo's built-in git fetch ignores the egress proxy and
  stalls — MUST use `CARGO_NET_GIT_FETCH_WITH_CLI=true`.
- Test file: the SM thesis docx (282,659 B) + its Word 2013 reference
  PDF (100 pp). Also available: e-marketing thesis (107 pp), POM thesis
  (48 pp).

## Rules of this project (user orders)

- Follow the 17-phase plan exactly, in order, no shortcuts.
- Word 2013 is the ONLY reference (never LibreOffice as reference).
- Use the SAME real docx in both; never modify the test docx to make
  WordCraft look good; never invent results or metrics.
- Fix the ENGINE, not the test.
- Separate Rendering Fidelity from Round-trip Fidelity.
- Never claim 100% unless the full benchmark proves it.
