# fixes-round71.md — Round 71: solved-phase floor decision table — NOT CLEAN in any variant — STOP, do not implement — ENGINE STAYS r68

## 0. Verdict up front

1. **The solved-phase floor is NOT clean — in any of the three variants scored — so nothing is implemented, no prototype is built, no release build is run. ENGINE STAYS r68.** Decision table (error target, CURRENT 352 first lines = 275 SM + 77 doc2 current; 260 stale doc2 lines excluded and counted separately):
   - **Variant A (the proposal as specified — non-drop target → phase floor; drop target and drop gate unchanged): fixed 4, broken 30** (SM 3/23, doc2 1/7).
   - **Variant B (both targets on the phase grid; gate unchanged): fixed 4, broken 45** (SM 3/38, doc2 1/7).
   - **Variant C (full phase snap — floor, vmod and drop target all on the phase grid): fixed 18, broken 44** (SM 18/37, doc2 0/7).
2. **Two premises in the task brief are REFUTED by the measurement:**
   - (a) "The phase-grid floor subsumes the φ gate" is **FALSE for the literal proposal**: under variant A the drop gate is unchanged, so blk278/280/207 **still drop** — variant A fixes **0 of the 8 φ-rule lines**. Only variant C floors 6 of the 8 (blk43/44/58/152/207/280) — and still not blk278 (vmod_ph 0.049 < 0.06, still drops to 613.18, 0.12 below Word) or blk83 (still drops).
   - (b) "Moves every floored line by −δ′, δ′ ∈ {0.00, 0.03, 0.05, 0.08}" is **wrong on both the values and the sign**: measured δ′ = floor02 − phase_floor ∈ {0, ±0.03, ±0.05, ±0.08, +0.04, +0.07, +0.09}; moves are −δ′ ∈ {−0.09, −0.07, −0.04, 0, +0.03, +0.05, +0.08}; **81 of the 122 moved first lines move UP**, 41 move down, max |move| is **0.09** pt, not 0.08. 130 floored current lines have δ′ = 0 and do not move.
3. **The dominant breakage is the phantom ceils** — 28 current lines at (eng,dec) = (+1,+1): the engine's const-phase floor sits 0.07–0.09 above the phase floor, accidentally 0.03–0.05 pt from Word's CEILed position (phase_floor + 0.12). Any floor-to-phase-grid change moves them a full step away (err 0 → −1). This is the p81-revert mechanism at scale: the const-phase floor is not uniformly above Word — for these lines it is *below* Word's (ceiled) position by only a fraction of a step, and the "exact" phase floor is further from Word than the current floor.
4. **Pixel-boundary analysis confirms the error target** (it does not rescue any variant): variant A moves 259 lines (122 first lines + followers): **23 BAD vs 2 GOOD @150 dpi; 48 BAD vs 3 GOOD @300 dpi**. Variant C moves 397 lines: 24 BAD vs 22 GOOD @150 dpi; 53 BAD vs 38 GOOD @300 dpi — pixel-balanced, but it still fails the error target 18/44.
5. **Probes: jc=both + probe51ceil still await their Word runs.** Workspace-wide find returns no Word PDF for either.
6. **SSIM unchanged by construction** (no engine change, no new render): 0.9822 @150 / 0.9829 @300, min 0.9632 (p91), SM 100 pp, 0 regressions. Doc2 carried at 105 pp vs Word 107 (accounting unchanged, −2 front matter).

## 1. Method (reused, not re-derived)

- True-engine computation: Round 70's validated code (f32 `rem_euclid` legs + const-phase vmod in f64 with 1e-9 epsilon), re-validated here against the anchor-dump `shift` field on SM: **0 mismatches / 275**. `r54a_joint.json`'s `r1`/`drop_fires` (R54 model) are never used.
- Currentness vs the r68 dump renders (`r68-scratch/sm-r68-dump.pdf`, `doc2-r68-dump.pdf`), same method as R70: **SM 275/275 current, doc2 77/337 current, 260 stale** (R46-era v; pagination diverged from p11). Scoring uses CURRENT lines only (352).
- Error target: eng − dec, eng = round((engine baseline − phase_floor)/0.12), dec = Word's step on the phase scale. Fixed = |err| decreases; broken = |err| increases.
- Pixel rows: floor(baseline × dpi/72) from the actual Word PDF Tm (nearest within 0.30 on the page; 1 first line reconstructed from the phase grid) and the r68 render Tm. Subsequent chunk lines use the pitch chain (first + k×pitch), verified against Tm where a match exists. BAD = new row ≠ Word row while the r68 row == Word row; GOOD = new row == Word row while the r68 row ≠ Word row.

## 2. The three variants (why three)

The task's literal wording replaces only the non-drop target, leaving the drop target (`floor02 − 0.12`) and the drop gate's vmod (`vmod02`) on the const-phase grid. That is incoherent with the stated intent ("Word's baselines sit on the solved-phase grid"), so the decision table scores the literal proposal (A) and the two coherent readings (B: both targets on the phase grid, gate unchanged; C: floor, vmod and drop target all on the phase grid). All three fail; the differences between them are themselves informative (see §4).

## 3. Decision table (written before implementing — nothing was implemented)

### 3.1 Error-target confusion (current 352)

| (eng, dec) | r68 | A | B | C |
|---|---|---|---|---|
| (−1,−1) true drops | 72 | 72 | 72 | 82 |
| (−1,0) over-drops | 15 | 13 | 28 | 23 |
| (−1,+2) | 1 | 0 | 0 | 0 |
| (0,−1) missed drops | 17 | 17 | 17 | 7 |
| (0,0) correct floors | 154 | 157 | 142 | 147 |
| (0,+1) missed ceils | 56 | 84 | 84 | 84 |
| (0,+2) | 6 | 9 | 9 | 9 |
| (+1,0) | 1 | 0 | 0 | 0 |
| (+1,+1) phantom ceils | 28 | 0 | 0 | 0 |
| (+1,+2) | 2 | 0 | 0 | 0 |

Reading: variant A converts all 31 eng=+1 lines to eng=0 — fixing the 1 line at (+1,0) but breaking all 28 phantom ceils (+1,+1) and both (+1,+2). Variant B additionally converts 15 dropped-but-eng-0 lines to eng=−1 (the (−1,0) count jumps 15 → 28). Variant C converts 10 missed drops (0,−1) → (−1,−1) but also converts 14 floors (0,0) → (−1,0).

### 3.2 Fixed / broken per variant (error target, current lines)

| Variant | SM fixed (to zero) | SM broken | doc2 fixed | doc2 broken | Total |
|---|---|---|---|---|---|
| A | 3 (2) | 23 | 1 (1) | 7 | **4 / 30** |
| B | 3 (2) | 38 | 1 (1) | 7 | **4 / 45** |
| C | 18 (17) | 37 | 0 (0) | 7 | **18 / 44** |

Variant A fixed: SM blk6 p1 (err +1→0), blk193 p78 (−3→−2, partial), blk279 p95 (−1→0); doc2 blk364 p99 (−1→0). Variant A broken (SM 23): 22 phantom ceils (blk7 p1, blk38 p12, blk73/74 p17, blk80 p18, blk84/85 p19, blk89 p20, blk112 p26, blk114 p27, blk126 p35, blk130 p38, blk139 p44, blk147 p50, blk153 p55, blk155 p57, blk160 p60, blk164 p63, blk192 p78, blk206 p81, blk213 p82, blk254 p91 — all δ′ ∈ {+0.07, +0.09}, eng +1 → 0, dec +1, err 0 → −1) + blk184 p77 (dec +2, err −1→−2). Doc2 broken (7): blk9 p1 (dec +2), blk19 p3, blk278/283/288/293/298 p70–78 (all dec +1, δ′ +0.07/+0.09).

Variant B broken = A's 30 + 15 dropped-but-eng-0 lines (SM blk50 p14, blk54 p15, blk94 p21, blk115 p27, blk127 p35, blk131 p38, blk140 p44, blk148 p50, blk154 p55, blk156 p57, blk161 p60, blk165 p63, blk247 p90, blk251 p91, blk262 p92 — all δ′ ∈ {+0.07, +0.09}, drops=True, eng0=0, dec=0): moving their drop target to phase_floor − 0.12 puts them a full step below Word (err 0 → −1). These 15 lines are the reason B is worse than A: the engine's const-phase drop target (phase_floor + δ′ − 0.12) rounds to step 0 for them, and the phase drop target does not.

Variant C fixed (SM 18): blk6 + the 6 φ-rule lines blk43/44 p13, blk58 p15, blk152 p53, blk207 p81, blk280 p95 (all err −1→0) + 10 newly-dropping missed drops (blk48 p14, blk62/64 p16, blk212 p82, blk232 p86, blk235 p87, blk238 p88, blk241 p89, blk246 p90, blk253 p91 — vmod02 ≥ 0.06 blocked the drop, vmod_ph < 0.06 allows it, dec=−1) + blk193 (partial −3→−2). Variant C broken (SM 37): A's 23 phantom-ceil moves + 14 newly-dropping false drops (blk56 p15, blk65 p16, blk98 p22, blk117 p28, blk123 p32, blk135 p41, blk142 p45, blk171 p68, blk177 p73, blk229 p85, blk260 p92, blk274/275/276 p95 — vmod_ph < 0.06, dec=0, err 0 → −1). Doc2 under C: 0 fixed, 7 broken (same 7 as A).

### 3.3 Gate flips under variant C

47 drop-decision flips (46 SM + 1 doc2 blk364 p99, False→True, dec=0 — breaks under C? No: blk364 is in A's fixed list; under C it drops (vmod_ph 0.0072 < 0.06), base = fl − 0.12, eng −1, dec 0, err −1 — wait, it is NOT in C's fixed list and NOT in C's doc2 broken list either. Check: doc2 C broken = the same 7 as A (blk9/19/278/283/288/293/298); blk364 under C: engC = −1, err −1, same as err0 −1 — unchanged, neither fixed nor broken. Its A-fix (floored to phase_floor, err 0) is undone by C's drop.)
- 21 True→False (stop dropping): 6 fix φ-rule lines; 15 were already correct (eng0=0, dec=0) and stay correct.
- 25 False→True (start dropping): 10 fix missed drops, 14 break floors, 1 unchanged (blk279 p95, δ′=−0.08 artifact: eng0=−1, err −1 → engC=−1, err −1).
- Net on flips: 16 fixed, 14 broken — the gate change alone is nearly a wash, and the floor moves add the 23 phantom-ceil breaks.

### 3.4 δ′ census (floored current lines, n=252)

δ′ = floor02 − phase_floor: {−0.08: 3, −0.05: 41, −0.03: 37, 0.00: 130, +0.04: 10, +0.07: 17, +0.09: 14}. By (δ′, dec): the +0.07/+0.09 lines are almost all dec=+1 (15/17 and 13/14) — the phantom-ceil population; the −0.05/−0.03 lines split across dec −1/0/+1 (7/22/11 and 3/19/14); δ′=0 lines are 97 dec=0, 25 dec=+1, 7 dec=−1, 1 dec=+2. Dropped current lines (n=100): δ′ {−0.05: 2, −0.03: 13, 0: 61, +0.04: 9, +0.07: 7, +0.09: 8}; by (eng0, dec): (−1,−1): 72, (−1,0): 13, (0,0): 15 (the 15 B-breaks).

### 3.5 Moved-line sets + pixel-boundary enumeration

Variant A: 122 moved first lines (SM 99, doc2 23), 259 moved lines incl. chunk followers; moves (new − old): {−0.09: 14, −0.07: 17, −0.04: 10, +0.03: 37, +0.05: 41, +0.08: 3}. Pages touched: 1 (12 lines), 78 (6), 95 (5), 16/18/77 (4–5 each), 38 more pages with 1–3 lines. Pixel rows: **150 dpi: 25 row changes, 23 BAD vs 2 GOOD; 300 dpi: 51 changes, 48 BAD vs 3 GOOD.** BAD lines are dominated by the phantom ceils (blk38 p12, blk73 p17, blk85 p19, blk147/153/164, blk206 p81, blk213 p82, blk254 p91, doc2 blk9 p1, blk31 p5) plus upward moves crossing boundaries the other way (blk5 p1 k=1, blk42 p13 k=1, blk90 p20 k=1, blk117/123/135/171/177 k=1, blk212 p82 k=1, blk232 p86 k=1, blk274 p95 k=1). GOOD (2 @150 dpi): blk144 p47 k=5, blk192 p78 k=2.

Variant C: 161 moved first lines (SM 136, doc2 25), 397 moved lines; moves {−0.09: 19, −0.07: 36, −0.04: 15, +0.03: 53, +0.05: 31, +0.08: 7}. Pixel rows: **150 dpi: 46 changes, 24 BAD vs 22 GOOD; 300 dpi: 91 changes, 53 BAD vs 38 GOOD.** C's GOOD lines are the φ-rule floors (blk115/127/131/140/156/161 k=3, blk232 k=4, blk235/238/241 k=0/3, blk246 k=0/3, blk253 p91 k=0) and the fixed missed drops; its BAD lines are the same phantom ceils plus the 14 new false drops (blk117/123/135/171/177 k=0, blk260 p92, blk276 p95).

Anchor lines (exact):
- blk207 p81: v=599.594, drops under r68, base0=599.42, Word=599.50, fl=599.50. A: no move (599.42; 150-dpi row 1248 = Word's; 300-dpi row 2497 = Word's). C: 599.50 = Word exactly, rows match both dpis — the task's "same pixel row, no p81 regression" holds for C, but C breaks 44 other lines.
- blk278 p95: v=613.349, base0=613.22, Word=613.30, fl=613.30. A: no move (still drops). C: 613.18 (still drops — vmod_ph 0.049 < 0.06): 150-dpi row 1277 = Word's, **300-dpi row 2554 vs Word's 2555 — C introduces a pixel mismatch on the target line itself**.
- blk280 p95: v=688.259, base0=688.10, Word=688.18, fl=688.18. A: no move (still drops). C: 688.18 = Word exactly, rows match both dpis.

### 3.6 Decision-table verdict

| Check | A | B | C |
|---|---|---|---|
| 0 broken on the error target (current 352) | FAIL (30) | FAIL (45) | FAIL (44) |
| Fixes the φ-rule targets (blk278/280/207) | FAIL (0/8) | FAIL (0/8) | PARTIAL (6/8; not blk278, blk83) |
| 0 predicted pixel-boundary crossings away from Word | FAIL (23 BAD @150, 48 @300) | — (not enumerated; error target already fails) | FAIL (24 BAD @150, 53 @300) |
| Population stable / mechanism | The breakage is structural: 28 phantom ceils + 15 dropped-but-eng-0 lines are lines where the const-phase grid point happens to sit closer to Word than the phase grid point. No threshold or gate variant avoids this — it is inherent to replacing the floor. | Same | Same, plus 47 gate flips that are wrong more often than right on floors (14 break / 10 fix) |
| **Ship** | **NO — STOP** | **NO — STOP** | **NO — STOP** |

## 4. Why the floor change fails (mechanism)

The R51 phase model says Word's baselines sit ON the solved-phase grid — and they do, in the sense that Word's first baselines are phase_floor + k×0.12 for integer k. But k is not always 0: Word takes k=+1 (CEIL) on 84 current lines ((0,1): 56 missed ceils + (1,1): 28 phantom ceils) and k=+2 on 9. The engine's const-phase floor is a *different* grid point that happens, for the 28 phantom ceils, to sit 0.03–0.05 pt from Word's k=+1 position — closer than the phase floor (0.12 away) is. Replacing the floor with the phase floor therefore moves those 28 lines AWAY from Word, in Tm and in pixels. The same accident protects the 15 dropped-but-eng-0 lines under A (their const-phase drop target rounds to step 0) and breaks them under B.

The deeper point (Round 70's lesson, now measured at scale): **the engine's error is not "the floor is δ′ above Word" — it is "Word sometimes takes a different grid point than the floor, and the engine has no CEIL branch."** The floor change only addresses the k=0 case (Word at the phase floor), where the engine is already mostly right: of the 154 (0,0) lines, only 1 sits at eng=+1; the (0,0) population is 139 floored lines at eng 0. The lines the floor change actually moves are disproportionately the ones Word ceils. A phase-grid floor without a CEIL rule cannot win: it fixes at most the handful of eng=+1/dec=0 and δ′=−0.08-artifact lines (4 under A) while breaking every phantom ceil it touches (30 under A).

Variant C adds a second, independent failure: recomputing vmod on the phase grid flips 47 drop decisions, and the flips are a wash on the error target (16 fixed / 14 broken on flips alone, before the floor moves). The phase-vmod gate is not a better drop gate — it trades the φ=0.10 over-drops (6 fixed) against an equal number of new false drops on lines whose vmod_ph fell below 0.06 while Word floors. The vmod leg, in either phase, does not separate Word's drop decision from its floor decision on these lines (the same interleaving Round 69/70 found on vmod02, now on vmod_ph).

## 5. What this closes, what it corrects

- **CLOSED: the solved-phase floor as a shippable change, in all three variants.** The banked Round 71 lead is now a measured rejection, not an open candidate. The φ gate stays reverted; the phase-grid floor does not subsume it (variant A fixes 0/8 φ-rule lines; variant C fixes 6/8 but breaks 44).
- **CORRECTION to the task brief (record it):** δ′ is not confined to {0.00, 0.03, 0.05, 0.08} and the move is not uniformly −δ′. Measured δ′ ∈ {0, ±0.03, ±0.05, ±0.08, +0.04, +0.07, +0.09}; 81/122 moved first lines move UP (+0.03/+0.05/+0.08); max |move| 0.09 pt. Any future floor proposal must use the signed per-line δ′ = floor02 − phase_floor, not the phase offset.
- **CORRECTION to R70 §7's framing:** "the engine's non-drop floor sits +0.04 above Word's phase-grid floor" is true only for the φ=0.10 band (δ′=+0.04). In the φ=0.05 band δ′ is +0.09 or −0.03; in φ=0.07 it is +0.07 or −0.05; in φ=0.02 it is 0. The floor offset is band- and position-dependent, not a single +0.04.
- **New observation (for a parent judgment call, not started here): the missed-CEIL population is now the largest single error class.** Current 352: (0,+1) missed ceils 56 + (0,+2) 6 = 62 lines where Word sits 1–2 steps above the phase floor and the engine floors (err −1/−2); plus (1,+2) 2 and (−1,+2) 1. No floor/drop rule can fix these — they need a CEIL branch (the R54 model had one; the engine never has). Note the p12 CEIL question was CLOSED as fixable in Round 68 (blk35 unreachable on 10 features) — a general CEIL rule would have to explain the (0,+1) population, and any future attempt must start there, not from the floor.
- **Caution for the banked cell-φ exclusion:** the same phantom-ceil mechanism may apply to cells (cell floors also sit on the const-phase grid). Its "15 SM cells / 0 broken" was scored on the phase scale only, without a pixel-boundary analysis and without checking for cell phantom ceils (eng=+1, dec=+1). Any future cell decision table must run both checks first.
- The 4 remaining body over-drop FPs (blk228 p85, blk257 p92, blk261 p92, blk283 p96) stay open — no tested feature separates them, and the floor change does not touch them (all four still drop under every variant; blk283 is not in any fixed list).

## 6. Probes

- jc=both: workspace-wide `find` for `*probe64both*word*` / `*word*probe64both*` returns nothing (only the known `probe64both.docx`, `probe64both-wc.pdf`, `r64b_readout.py`, `r64c_matrix.json` in `~/workspace/r64-scratch/`). **No M1–M8 verdict, no per-space stretch. Still awaits its Word run.**
- probe51ceil: workspace-wide `find` for `*probe51ceil*word*` / `*word*probe51ceil*` returns nothing (only `probe51ceil.docx`, `probe51ceil-wc.pdf`, `probe51ceil-decision-matrix.json` in `~/workspace/r51-scratch/`). **Still awaits its Word run.**
- Neither probe was run in Word (out of scope; needs a separate coordinator with the user's fresh confirmation).

## 7. Ship / SSIM / doc2 (final state = r68)

**Engine stays r68.** No code changed, no prototype built, no release build run — the decision table failed at step 1, so steps 2–3 were not attempted per the task. SSIM unchanged by construction (no engine change, no new render): **0.9822 @150 / 0.9829 @300, min 0.9632 (p91), SM 100 pp, 0 pages regressed.** Target pages unchanged: p91 0.9632, p87 0.9735, p88 0.9740, p89 0.9756, p12 0.9723, p78 0.9848, p95 0.9809. Doc2 carried at **105 pp** vs Word 107 (accounting unchanged, −2 front matter: tbl42 spill +1, tbl44 second page +1); POM 48 pp.

## 8. Root causes per SM page (r68, unchanged)

- **p91 (0.9632):** item-cell first lines (Tables 11/12 heading area) + paren-font residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; digits match exactly) — NO layout fix exists.
- **p87 (0.9735) / p88 (0.9740) / p89 (0.9756):** Likert table pages; 6 dropped line-2s — CLOSED as a fixable item in Round 68 (conjunction refuted on the error target); residual is center-cell placement at vmod ~0.09–0.12 + snap-boundary scatter.
- **p12 (0.9723):** dec=+1 CEILs; blk35 unreachable — CLOSED as a fixable item in Round 68.
- **p78 (0.9848):** blk191 inseparable R1 FP; blk192 gains a k=1 step anomaly; pair still inseparable for a first-line branch.
- **p95 (0.9809):** blk278 + blk280 over-drops (phase-scale error −1 each) + δ scatter. NOT blk272 — the engine DOES drop blk272 (Round 69 correction). Round 70 addendum stands: the over-drops are real on the phase scale, but the engine's floor sits off Word's phase-grid floor by a band-dependent δ′ (here +0.04), so "fixing" them by flooring moves the lines from Word−0.08 to Word+0.04 — closer in Tm, invisible in pixels (p95 SSIM unchanged at 0.9809 in the R70 experiment), and harmful where a baseline straddles a pixel boundary (p81). **Round 71 addendum: the floor change that would put blk280/blk207 exactly on Word also breaks 30–44 other lines, because the floor is not the error — the missing CEIL branch is.** The p95 deficit is δ scatter + the missing CEIL + the two over-drops, in that order of tractability: none of the three is shippable on current evidence.

## 9. What remains / next step

1. **The solved-phase floor is CLOSED** (this round). Do not re-propose it without a CEIL branch alongside it — a floor-only change cannot win while 84 current lines sit at dec=+1/+2.
2. **Next candidate for a parent judgment call (not started): a CEIL branch.** Population: 62 current lines at (0,+1)/(0,+2) (engine floors, Word ceils 1–2 steps) + the 28 phantom ceils the engine already matches by accident. Any CEIL rule must (a) fire on the (0,+1) lines without breaking the (0,0) lines that share their vmod02/φ (the interleaving that killed every vmod threshold in Rounds 69–70 applies here too), and (b) explain blk35/p12 (closed R68 on 10 features). The R54 model had a ceil branch — re-derive it from exact r68 inputs before proposing anything.
3. **Banked leads, unchanged:** [0.037,0.038] carve-out (12/0 but bracketed + rounding-unstable, R69); R54 30.592 lead (10/0 but mechanism-less, R69); R59 refined LTR candidate (78.7%, R70); cell-φ exclusion (hypothetical 15/0 on the phase scale only — needs its own decision table WITH the pixel-boundary analysis and a phantom-ceil check, given this round's finding); the 4 remaining body over-drop FPs (blk228/257/261/283).
4. **Probes:** jc=both + probe51ceil still await Word runs via a separate coordinator with the user's fresh confirmation.
5. **Doc2:** whole remaining gap is the front matter (tbl42 spill +1, tbl44 second page +1), needing the jc=both wrap mechanism.

## 10. Files

- Scratch (NOT committed, §35): `~/workspace/r71-scratch/` — `r71a_decision.py` + `r71a.out` (224 lines: true-engine validation, currentness, error-target confusion + fixed/broken per variant per document, gate flips, δ′ census) + `r71a_current.json` (352 current lines with per-variant predicted baselines/steps/errors); `r71b_pixels.py` + `r71b.out` (moved-line sets + pixel-boundary enumeration at 150/300 dpi, anchors blk278/280/207) + `r71b_moved.json`.
- Committed: `fixes-round71.md` (this file) + `FIDELITY-LOG.md` entry. No engine files changed.

## 11. Checks

- `pgrep qemu` empty at round start and end (VM never touched; no build run).
- Reference md5s verified at round end: SM docx `99c2d9b9…`, SM Word PDF `bc2d013b…`, doc2 docx `50d2bb09…`, doc2 Word PDF `fad9e569…`, POM docx `e7a5bbfa…`, POM Word PDF `9b034af0…` — all unchanged.
- Fonts verified at round end: SA 2, Carlito 4, TNR 4, Arial 4. PyMuPDF + scikit-image 0.26.0 present (verified at round start; no reinstall needed this round — no host replacement occurred).
- `git show --stat` verified before committing (engine files: none — measurement-only commit).
