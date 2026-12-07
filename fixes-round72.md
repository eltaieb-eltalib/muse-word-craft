# fixes-round72.md — Round 72: CEIL-branch decision table — general branch NOT CLEAN — STOP, do not implement — ENGINE STAYS r68

## 0. Verdict up front

1. **The general CEIL branch is NOT clean — nothing is implemented, no prototype is built, no release build is run. ENGINE STAYS r68.** The R54 model's ceil branch, re-derived from exact r68 inputs and scored as an addition to the true r68 engine on the error target (CURRENT 352 first lines = 275 SM + 77 doc2 current; 260 stale doc2 lines excluded and counted separately):
   - **R54 ceil, literal re-derivation** — non-drop-candidate lines (NOT (bands AND allow_drop)) with (vmod02 > 0.066 OR vmod_ph > 0.066):
     - **V1 (const-phase +0.12): fixed 54, broken 38** — breaks all 28 phantom ceils (overshoots them to eng +2) plus 10 correct floors.
     - **V2 (phase-grid +0.12): fixed 52, broken 9** — the best general variant; the 9 broken are all (0,0) floors (SM blk1/3/81/191/211, doc2 blk1/4/5/32). The 28 phantom-ceil fires are harmless under V2 (eng stays +1; the move is +0.03/+0.05 toward Word), but the 9 (0,0) breakers are not.
     - **V3 (const-phase +0.24): fixed 6, broken 38. V4 (phase-grid +0.24): fixed 8, broken 38.**
   - **R54 ceil, engine-gate reading** (predicate on all engine non-drops, ignoring the drop-candidate exclusion): V1 57/120, V2 53/91 — far worse, because it fires on drop-candidate lines Word floors (vmod02 ≥ 0.06, bands pass). The literal reading is the correct re-derivation.
   - **T-scan** (T ∈ {0.05…0.10} × {OR, vmod02-only, vmod_ph-only, AND}, engine-gate reading): no clean point anywhere; best V2 is T=0.10 vmod_ph-only at 13 fixed / 29 broken. The missed-ceil and correct-floor vmod ranges overlap completely (missed ceils vmod02 0.0010–0.1190, vmod_ph 0.0010–0.1173; correct (0,0) floors vmod02 0.0010–0.1186, vmod_ph 0.0000–0.1190).
2. **Pixel-boundary analysis confirms the error target for the general branch:** R1-literal V2 moves 137 lines (92 first lines + followers): **9 BAD vs 32 GOOD @150 dpi; 13 BAD vs 47 GOOD @300 dpi**. The 9 BAD @150 are exactly the 9 (0,0) breakers (incl. blk191 p78 k=0 — the minimal-pair floor — blk81, blk211, doc2 blk1/5/32). V1 is worse: 19 BAD @150, 30 BAD @300.
3. **The only 0-broken candidates are fitted pitch-family constants, and they fail the mechanism requirement — they are NOT adopted here (parent judgment call, see §9):**
   - **30.592 lead (single_line AND pitch_mod32 > 0.10), V1: fixed 12, broken 0** on the true engine / current lines (R69's "10/0" was scored against the R54 model on all 612 lines; the true-engine current-lines score is 12/0). Pixel-clean: **0 BAD @150, 0 BAD @300** (4 GOOD @150, 8 GOOD @300). V2: 10/0, also 0 BAD.
   - **Pitch 53.047 family (alone), V1: fixed 10, broken 0** — new this round; the 10 lines are doc2's dedication/acknowledgment paragraphs (p4–5, "إلى والدينا الكريمين…", jc=both, not bold).
   - **Union (30.592 lead OR pitch 53.047), V1: fixed 22, broken 0; 0 BAD @150, 0 BAD @300** (13 GOOD @150, 21 GOOD @300 over 26 moved lines).
   - None of the three fires on blk35, none explains why Word ceils these pitch families while flooring 39.902/26.523/26.602 ones, and none covers more than 22 of the 62 missed ceils. R54's verdict on the 30.592 lead stands ("does NOT ship: fitted threshold on n=25 with no causal mechanism"); the 53.047 family is the same kind of object (fitted constant, n=10, doc2 front matter only). A CEIL rule that cannot explain blk35 is not a mechanism (task requirement), and banked leads need a parent judgment call — so the table's cleanliness does not transfer to these.
4. **blk35 is CLOSED harder than R68 closed it:** the hunt (singles, threshold scans, ~1,200 pairs, triples/quadruples of blk35-true features) finds **no predicate firing on blk35 with FP=0 that fires on anything else** — the only FP=0 pair is "ends_colon AND sb==8" (TP 1/62, i.e. blk35 alone); all 29 FP=0 triples and 228 FP=0 quadruples are TP 1 (blk35 alone). New minimal pair: **blk34 vs blk35** — identical on every measured feature (pitch 39.902, bold, single-line, keepNext, sb=8, phi 0.02, δ′=0) except vmod02 (0.015 vs 0.037) and text ("أولاً: الإطار المنهجي للبحث" floors, "1-1 تمهيد:" ceils). No vmod band separates them globally.
5. **Probes: jc=both + probe51ceil still await their Word runs.** Workspace-wide find returns no Word PDF for either.
6. **SSIM unchanged by construction** (no engine change, no new render): 0.9822 @150 / 0.9829 @300, min 0.9632 (p91), SM 100 pp, 0 regressions. Doc2 carried at 105 pp vs Word 107 (accounting unchanged, −2 front matter).

## 1. Method (reused, not re-derived)

- True-engine computation: Round 70's validated code (f32 `rem_euclid` legs + const-phase vmod in f64 with 1e-9 epsilon), re-validated here against the anchor-dump `shift` field on SM: **0 mismatches / 275**. `r54a_joint.json`'s `r1`/`drop_fires` (R54 model) are never used as the engine.
- **Exact-inputs correction (new this round):** `v_ex` (features45 path) differs from `f32(v)` (anchor-dump path) by up to **5.035e-04** — they are NOT the same value. The R70/R71-validated engine input is `f32(v)`, so ALL exact quantities here (floor02, vmod02, phase floor, vmod_ph) use `v64 = f32(v)` consistently, the same value `engine0` uses. The R54 rounded legs (v02/ph, 4-decimal) were also scored: identical verdicts (92 fired, V1 54/38, V2 52/9) — rounding does not change anything at T=0.066.
- Currentness vs the r68 dump renders (`r68-scratch/sm-r68-dump.pdf`, `doc2-r68-dump.pdf`), same method as R70/R71: **SM 275/275 current, doc2 77/337 current, 260 stale** (R46-era v; pagination diverged from p11). Scoring uses CURRENT lines only (352).
- Error target: eng − dec, eng = round((engine baseline − phase_floor)/0.12), dec = Word's step on the phase scale. Fixed = |err| decreases; broken = |err| increases.
- Four implementations scored for every predicate P (P applies only to lines the r68 engine does NOT drop): **V1** base = floor02 + 0.12 (const-phase one-step ceil); **V2** base = fl + 0.12 (phase-grid one-step ceil, eng = +1 exactly); **V3** base = floor02 + 0.24; **V4** base = fl + 0.24. V2/V4 matter because the engine floor sits at fl + δ′: V1 on a δ′=+0.07/+0.09 line overshoots to eng +2, while V2 lands exactly on Word's k=+1 grid point — and a V2 fire on a phantom ceil moves it +0.03/+0.05 *toward* Word instead of breaking it.
- Pixel rows: floor(baseline × dpi/72) from the actual Word PDF Tm (nearest within 0.30 on the page; 1 first line reconstructed from the phase grid in C1) and the r68 render Tm. Subsequent chunk lines use the pitch chain (first + k×pitch), verified against Tm where a match exists. BAD = new row ≠ Word row while the r68 row == Word row; GOOD = new row == Word row while the r68 row ≠ Word row. Boundary proximity: distance of the NEW baseline to the nearest multiple of 0.48 pt (150 dpi) / 0.24 pt (300 dpi); lines within 0.05 pt are listed.

## 2. The R54 ceil branch, re-derived (what it is, on exact inputs)

R54's model R1 (`r54a_joint.py::r1_pred`, T=0.066, v02/ph 4-decimal-rounded):

```
if bands and allow_drop:  return -1 if (v02 < T and ph < T) else 0
return 1 if (v02 > T or ph > T) else 0
```

The ceil branch is the second line: for a line that is NOT a drop candidate, ceil iff (vmod02 > T OR vmod_ph > T). On the current 352, R1 itself catches 51/62 missed ceils (r1==1) and misses 11 (the B cohort on current lines: 10 at dec=+1, 1 at dec=+2). The re-derivation scores that predicate as an addition to the r68 engine — whose drop gate (vmod02 < 0.06) differs from R1's (v02 < T and ph < T), and which has no ceil branch at all.

Missed-ceil population (error target, current 352): (0,+1) 56 + (0,+2) 6 = 62 (SM 46, doc2 16). By (δ′, dec): (−0.05,+1) 11, (−0.05,+2) 1, (−0.03,+1) 14, (−0.03,+2) 1, (0,+1) 25, (0,+2) 1, (+0.04,+1) 6, (+0.04,+2) 3. By (φ, dec): (0.02,+1) 25, (0.02,+2) 1, (0.05,+1) 14, (0.05,+2) 1, (0.07,+1) 11, (0.07,+2) 1, (0.10,+1) 6, (0.10,+2) 3. Note δ′ and φ are locked together on these lines ((δ′,φ) ∈ {(−0.05,0.07), (−0.03,0.05), (0,0.02), (+0.04,0.10)}), so a φ-band rule and a δ′-band rule are the same rule here. Phantom ceils (+1,+1): 28, all δ′ ∈ {+0.07 (15), +0.09 (13)}. Correct floors (0,0): 154, δ′ {−0.05: 22, −0.03: 19, 0: 97, +0.04: 1, +0.07: 7, +0.09: 8} — the (0,0) population shares every δ′/φ band with the missed ceils.

## 3. Decision table (written before implementing — nothing was implemented)

### 3.1 The general branch: R54 ceil, literal re-derivation

| Variant | Fired (non-drops) | Fixed | Broken | No-change | Phantom-ceil fires | blk35 | blk191 | blk192 |
|---|---|---|---|---|---|---|---|---|
| V1 const +0.12 | 92 | 54 | **38** | 0 | 28 | no | YES | YES |
| V2 phase +0.12 | 92 | 52 | **9** | 31 | 28 | no | YES | YES |
| V3 const +0.24 | 92 | 6 | **38** | 48 | 28 | no | YES | YES |
| V4 phase +0.24 | 92 | 8 | **38** | 46 | 28 | no | YES | YES |

V1 broken (38): all 28 phantom ceils (eng +1 → +2, err 0 → +1) + 10 (0,0) floors (SM blk1/3/6/81/211/191, doc2 blk1/4/5/32 — blk6 is (+1,0), eng +1 → +2, err +1 → +2). V2 broken (9): SM blk1 p1 (vmod02 0.091, vmod_ph 0.091), blk3 p1 (0.075/0.075), blk81 p18 (0.067/0.017), blk191 p78 (0.072/0.042), blk211 p82 (0.083/0.053); doc2 blk1 p1 (0.079/0.079), blk4 p1 (0.119/0.089), blk5 p1 (0.068/0.038), blk32 p6 (0.095/0.095) — all (0,0) floors where a vmod leg exceeds 0.066 but Word floors. V2 no-change (31): the 28 phantom ceils (eng stays +1) + 2 (+1,+2) + 1 (+1,0). V2 fixed (52): 46 (0,+1) → +1, 5 (0,+2) → +1 (err −2 → −1, partial — a one-step ceil cannot fully fix a +2), 1 (−1,+2) blk193 → +1 (err −3 → −1). The 6th (0,+2) line, SM blk186, is not fired on at all (vmod02 0.006, vmod_ph 0.046 — both below T; it is one of the 11 R1-missed lines, caught only by the 30.592 lead).
- f64-bands variant and rounded-legs variant: identical numbers to the f32/exact-literal row on every variant (bands f32 vs f64 disagree on 0 current lines; rounding changes nothing).
- blk35: no variant fires on it (vmod02 0.0370, vmod_ph 0.0370 — both below T=0.066; R1 says floor, r1=0).

### 3.2 The general branch, engine-gate reading (predicate on all engine non-drops)

| Variant | Fired | Fixed | Broken |
|---|---|---|---|
| V1 | 177 | 57 | **120** |
| V2 | 177 | 53 | **91** |
| V3 | 177 | 6 | **120** |
| V4 | 177 | 8 | **122** |

85 extra fires vs the literal reading — all drop-candidate lines (bands AND allow_drop, vmod02 ≥ 0.06) that Word floors. The literal reading's exclusion is load-bearing: the R54 branch only ever applied to non-drop-candidates. The engine-gate reading is REFUTED as a re-derivation.

### 3.3 T-scan of the R1 form (engine-gate reading; the literal reading at T=0.066 is §3.1)

| T | OR V1 | OR V2 | vmod02-only V1 | vmod02-only V2 | vmod_ph-only V1 | vmod_ph-only V2 | AND V1 | AND V2 |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 60/143 | 56/114 | 52/114 | 50/114 | 45/109 | 43/80 | 37/80 | 37/80 |
| 0.055 | 58/138 | 54/109 | 52/109 | 50/109 | 42/107 | 40/78 | 36/78 | 36/78 |
| 0.06 | 58/136 | 54/107 | 51/107 | 49/107 | 40/107 | 38/78 | 33/78 | 33/78 |
| 0.066 | 57/120 | 53/91 | 50/91 | 48/91 | 38/94 | 36/65 | 31/65 | 31/65 |
| 0.07 | 57/115 | 53/86 | 50/86 | 48/86 | 34/92 | 32/63 | 27/63 | 27/63 |
| 0.075 | 56/108 | 52/83 | 48/82 | 46/82 | 31/87 | 29/62 | 23/61 | 23/61 |
| 0.08 | 46/97 | 43/74 | 42/73 | 40/73 | 22/81 | 21/58 | 18/57 | 18/57 |
| 0.09 | 40/81 | 38/61 | 37/60 | 36/60 | 20/67 | 19/47 | 17/46 | 17/46 |
| 0.10 | 24/56 | 23/38 | 22/37 | 22/37 | 14/47 | 13/29 | 12/28 | 12/28 |

Cells are fixed/broken. No T, no leg, no variant reaches 0 broken; the least-broken cell (AND, T=0.10) still breaks 28 while fixing 12. The vmod threshold cannot separate Word's ceil decision from its floor decision — the interleaving Rounds 69–70 found on vmod02 applies to vmod_ph too, on the same lines. blk35 fires under NO cell (its legs are 0.037/0.037 — below every T ≥ 0.05; T < 0.037 was not scanned because the (0,0) population at vmod02 < 0.037 numbers in the dozens — see §4).

### 3.4 Banked 30.592 lead, re-scored on the true engine / current lines

| Variant | Fired | Fixed | Broken | Phantom fires | blk35 |
|---|---|---|---|---|---|
| V1 | 12 | **12** | **0** | 0 | no |
| V2 | 12 | 10 | 0 | 0 | no |
| V3 | 12 | 5 | 0 | 0 | no |
| V4 | 12 | 7 | 0 | 0 | no |

Fixed under V1 (12): SM blk180/181/182/184/186/188/190/193 (pp77–78, the +2 heading block) + doc2 blk7/8/9/10 (p1, cover). Two are partial (blk193: −1 → 0, err −3 → −2; blk184/doc2 blk9: +1 → +2, err −1 → 0). V1 is the best implementation (V2 leaves blk184 and doc2 blk9 unchanged at eng +1). Correction to R69: the "10 fixed / 0 broken" there was scored against the R54 model's r1 on all 612 lines; on the true engine / current lines it is 12/0. The lead's mechanism status is unchanged: fitted pitch threshold, no causal story (R54 §1.8, R69 §2) — it does not fire on blk35 and leaves 50 missed ceils unfixed.

### 3.5 New: pitch 53.047 family, and the union

| Rule | Variant | Fired | Fixed | Broken | blk35 |
|---|---|---|---|---|---|
| pitch 53.047 alone | V1 | 10 | **10** | **0** | no |
| pitch 53.047 alone | V2 | 10 | 10 | 0 | no |
| 30.592 lead OR pitch 53.047 | V1 | 22 | **22** | **0** | no |
| 30.592 lead OR pitch 53.047 | V2 | 22 | 20 | 0 | no |

The 53.047 lines are all doc2, pp4–5, dedication/acknowledgment paragraphs ("إلى والدينا الكريمين، اللذين ك…", "الحمد لله الذي وفقنا لإتمام هذ…"), jc=both, not bold, single- and multi-line mixed (blk27/28/29/30 are multi-line — the family needs no single_line restriction, unlike 30.592). Disjoint from the 30.592 fires (0 overlap). Both families are fitted pitch constants; the union is two fitted constants, not a mechanism.

### 3.6 Decision-table verdict

| Check | R54 ceil literal (best: V2) | R54 ceil engine-gate | T-scan (best cell) | 30.592 lead V1 | Union V1 |
|---|---|---|---|---|---|
| 0 broken on the error target (current 352) | FAIL (9) | FAIL (91) | FAIL (28) | PASS (0) | PASS (0) |
| Fires on blk35 / explains p12 | FAIL (no) | FAIL (no) | FAIL (no) | FAIL (no) | FAIL (no) |
| 0 BAD pixel-boundary crossings | FAIL (9 @150, 13 @300) | — (not enumerated; error target already fails) | — | PASS (0/0) | PASS (0/0) |
| Mechanism (not a fitted constant) | — (vmod-threshold rule; fails on its own terms) | — | — | FAIL (pitch constant, R54/R69) | FAIL (two pitch constants) |
| **Ship** | **NO — STOP** | **NO — STOP** | **NO — STOP** | **NO — parent judgment call, not adopted** | **NO — parent judgment call, not adopted** |

## 4. The hunt — why no general CEIL predicate exists on current features (§4 of the task: blk35)

Hunt population: 252 non-dropping current lines; target M = 62 missed ceils; FP set = 190 non-dropping non-M lines. Scored: singles, threshold scans on 18 continuous features, ~1,200 pairs over 52 binarised predicates, triples/quadruples of blk35-true features.

- **Singles:** best by (TP, −FP) is single_line_para 47/94; bold 42/87; jc=both 44/151; keepNext 32/54. No single has FP < 1 at TP > 6 (is_heading_style 6/9, dprime=+0.04 9/1, phi=0.10 9/4, pitch 53.047 10/0, pm>0.10 9/5). The vmod features are fully interleaved (threshold scans: FP=0 only at trivial extremes, TP ≤ 2).
- **Pairs:** 658 pairs have FP=0; best TP among them is 12 — pitch 39.902 AND dy0≤−0.15, and line_tw==360 AND dy0≤−0.15. **dy0 is Word-derived (Word Tm − WC Tm from the anchor dump) — it is the answer, not an engine input; dy0-based pairs are circular and not implementable.** The best non-dy0 FP=0 pairs are the pitch-53.047 family (TP 10). Best pair overall by (TP, −FP): single_line AND n_lines_chunk==1, 47/94.
- **blk35:** 22 binarised features are true for it (bold, single, keepNext, heading_style, has_digit, ends_colon, jc=both, phi=0.02, δ′=0, pitch 39.902, pm>0.06, allow_drop, sb>0, sa>0, sb==8, mark_bold_T, next_dec==0, n_lines_chunk==1, para_lines_all==1, line_tw==360, dprime≥0). **Pairs firing on blk35: 231; the only one with FP=0 is "ends_colon AND sb==8" (TP 1/62 — blk35 alone).** Triples of blk35-true features with FP=0: 29, best TP 1. Quadruples with FP=0: 228, best TP 1. **Every FP=0 predicate that fires on blk35 fires on blk35 alone.** This is a stronger closure than R68's (10 features): blk35 is unreachable by any conjunction of up to 4 of its own features.
- **Minimal pair blk34/blk35 (p12):** blk34 ("أولاً: الإطار المنهجي للبحث") floors (dec=0), blk35 ("1-1 تمهيد:") ceils (dec=+1); identical on pitch 39.902, bold, single-line, keepNext, sb=8, phi 0.02, δ′=0, sa=4 — differing only in vmod02 (0.015 vs 0.037), text, nwords (4 vs 2), has_digit (no vs yes), lines_since_h1 (blk35: 0 — the previous chunk is a heading). A vmod band (0.015, 0.037] separates this pair and nothing else: the threshold scan finds no clean vmod cut globally. p12's other CEIL lines (blk37/39) are R1-caught (vmod_ph 0.050/0.115); blk38 is a phantom ceil (already correct).
- **Exclusion hunt for the 9 V2 breakers:** no single NOT(Q) removes all 9 without gutting the fixes — best are AND NOT(bold) (2 breakers left, 18/62 fires left) and AND NOT(n_runs==1) (2 left, 19/62). The 9 breakers share no feature the 52 fixed lines lack: 5 of the 9 are p1 cover lines (SM blk1/3, doc2 blk1/4/5) but so are 6 of the fixed (SM blk4/10, doc2 blk8/9/10 — the +2s); blk191 is the minimal-pair floor; blk81/blk211/doc2 blk32 are mid-document.
- **Uncovered missed ceils:** after the 30.592 lead, 50 remain, spread over 8 pitch families (39.902: 19, 21.032: 11, 53.047: 10, 30.502: 6, 26.602: 2, 26.523: 2, 33.154: 2, 20.970: 1) — no pitch family beyond 30.592/53.047 is clean (39.902: 19 TP at 65 FP; 30.502: 6/4; 26.602: 2/3).

## 5. Pixel-boundary enumeration (moved lines, first + followers)

| Candidate | Moved first lines | Moved lines | Near-boundary (<0.05 pt) 150 dpi | Near-boundary 300 dpi | BAD @150 | GOOD @150 | BAD @300 | GOOD @300 |
|---|---|---|---|---|---|---|---|---|
| C1 30.592 lead V1 | 12 | 12 | 4 | 8 | **0** | 4 | **0** | 8 |
| C1 30.592 lead V2 | 12 | 12 | 3 | 7 | **0** | 3 | **0** | 7 |
| C2 union V1 | 22 | 26 | 13 | 21 | **0** | 13 | **0** | 21 |
| C3 R54 ceil literal V2 | 92 | 137 | 34 | 56 | **9** | 32 | **13** | 47 |
| C3 R54 ceil literal V1 | 92 | 137 | 51 | 78 | **19** | 19 | **30** | 49 |

- C1 V1: every boundary-proximate move lands exactly on Word's row (e.g. SM blk181 p77: word=131.54, new=131.54, dist 0.02; blk186: word=639.46, new=639.38 — 300-dpi GOOD; doc2 blk7 p1: word=467.59, new=467.54). No "changed, still mismatched" lines: every pixel-row change is a GOOD.
- C2 V1: same — 13 GOOD @150, 21 GOOD @300, 0 BAD, 0 still-mismatched. The 53.047 front-matter moves are all pixel-GOOD.
- C3 V2 BAD @150 (9): SM blk74 p17 k=1, blk81 p18 k=1, blk174 p71 k=1, blk187 p77 k=1, blk191 p78 k=0, blk211 p82 k=0; doc2 blk1 p1 k=0, blk5 p1 k=0, blk32 p6 k=0 — the same 9 (0,0) breakers (followers included where the first line moved). BAD @300 adds blk1 p1 k=0, blk67 p16 k=1, blk76 p18 k=2, blk191 p78 k=2 (13 total). The pixel analysis and the error target agree line-for-line: the general branch's breakage is real in pixels, not a Tm-scale artifact.
- Note the asymmetry that decides V2 over V1 for the general branch: under V2 the 28 phantom-ceil fires move +0.03/+0.05 toward Word (0 BAD from them); under V1 the same fires move +0.12 past Word to eng +2 (28 of the 38 broken, and the extra BAD lines @150/300). The phase-grid ceil is the right implementation shape — it is the predicate, not the step size, that fails.

## 6. Probes

- jc=both: workspace-wide `find` for `*probe64both*` returns only the known `probe64both.docx`, `probe64both-wc.pdf`, `probe64both-wc-predictions.json` in `~/workspace/r64-scratch/`; no Word PDF. **No M1–M8 verdict, no per-space stretch. Still awaits its Word run.**
- probe51ceil: workspace-wide `find` for `*probe51ceil*` returns only `probe51ceil.docx`, `probe51ceil-wc.pdf`, `probe51ceil-decision-matrix.json` in `~/workspace/r51-scratch/`; no Word PDF. **Still awaits its Word run.**
- Neither probe was run in Word (out of scope; needs a separate coordinator with the user's fresh confirmation).

## 7. Ship / SSIM / doc2 (final state = r68)

**Engine stays r68.** No code changed, no prototype built, no release build run — the decision table failed at step 1 for the general CEIL branch, so steps 2–3 were not attempted per the task. SSIM unchanged by construction (no engine change, no new render): **0.9822 @150 / 0.9829 @300, min 0.9632 (p91), SM 100 pp, 0 pages regressed.** Target pages unchanged: p91 0.9632, p87 0.9735, p88 0.9740, p89 0.9756, p12 0.9723, p78 0.9848, p95 0.9809. Doc2 carried at **105 pp** vs Word 107 (accounting unchanged, −2 front matter: tbl42 spill +1, tbl44 second page +1); POM 48 pp.

## 8. Root causes per SM page (r68, unchanged — R72 addenda)

- **p91 (0.9632):** item-cell first lines (Tables 11/12) + paren-font residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; digits match exactly) — NO layout fix exists. R72 addendum: the p91 missed ceils (blk249, blk254-phantom) are untouched by every clean candidate — blk254 is a phantom ceil (already correct), blk249 is a (0,+1) line the R54 branch would fix but only at the cost of 9 (0,0) breakers elsewhere.
- **p87 (0.9735) / p88 (0.9740) / p89 (0.9756):** Likert table pages; 6 dropped line-2s — CLOSED as a fixable item in Round 68 (conjunction refuted on the error target); residual is center-cell placement at vmod ~0.09–0.12 + snap-boundary scatter. R72 addendum: the p87–89 missed ceils (blk233/236/239 etc., all vmod02 0.117) ARE fixed by the R54 branch — but the branch breaks blk191 (p78) and the p1 cover lines to do it.
- **p12 (0.9723):** dec=+1 CEILs; blk35 unreachable — CLOSED harder in Round 72 (§4): no predicate of up to 4 of blk35's own features fires on anything but blk35 with FP=0; the blk34/blk35 minimal pair differs only in vmod02 (0.015 vs 0.037) and text.
- **p78 (0.9848):** blk191 inseparable R1 FP; blk192 gains a k=1 step anomaly; pair still inseparable for a first-line branch. R72 addendum: blk191 is one of the 9 lines the general CEIL branch breaks (it fires on blk191's vmod02 0.072 and breaks it in pixels too — BAD @150 k=0 and @300 k=0/k=2), while blk192 is a phantom ceil the branch leaves correct only under V2 (under V1 it breaks blk192 to eng +2).
- **p95 (0.9809):** blk278 + blk280 over-drops (phase-scale error −1 each) + δ scatter. NOT blk272 — the engine DOES drop blk272 (Round 69 correction). R72 addendum: the over-drops are DROP-gate errors, not CEIL errors — no CEIL branch touches them (both lines drop under r68, and the ceil predicate applies only to non-drops). The p95 deficit is δ scatter + the two over-drops + the missing CEIL on blk253 (a (0,+1) line the R54 branch would fix).
- **p77 (new note):** the 30.592 family lives here (blk180–193) — the +2 heading block. The 30.592 lead would fix 8 first lines on pp77–78 with 0 breakage and 0 BAD pixels, but it is a fitted pitch constant, not a mechanism.

## 9. What remains / next step

1. **The general CEIL branch is CLOSED** (this round). The R54 ceil branch, re-derived from exact r68 inputs in all four implementations and across a full T-scan, cannot fire on the (0,+1) population without breaking (0,0) lines that share their vmod02/φ — the vmod legs are fully interleaved. Do not re-propose a vmod-threshold CEIL branch without a new feature that separates the 9 breakers (SM blk1/3/81/191/211, doc2 blk1/4/5/32) from the 52 fixed lines; the exclusion hunt (§4) shows no single feature does it.
2. **Parent judgment call (flagged, NOT adopted): the union rule (30.592 lead OR pitch 53.047), V1 — 22 fixed / 0 broken on the error target, 0 BAD @150/@300 (13 GOOD @150, 21 GOOD @300).** It is clean on both checks the task names, but it is two fitted pitch constants with no mechanism, covers only 22/62 missed ceils, does not explain blk35, and the 53.047 half is doc2 front matter only. Adopting it would be a fitted-constants rule of the kind R54/R69 refused to ship. The parent decides: ship the union as a supplementary branch, ship the 30.592 lead alone (12/0, 0 BAD), or hold both until a mechanism exists.
3. **blk35/p12 is CLOSED as a fixable item on all features tested to date** (R68's 10 + this round's full hunt incl. triples/quadruples). Any future attempt must bring a feature outside the joint table (e.g. something in the XML the joint table never extracted — the probe51ceil Word run is the remaining discriminator for the low-vmod CEIL region).
4. **Banked leads, unchanged:** [0.037,0.038] carve-out (R69: 12/0 but bracketed + rounding-unstable); R54 30.592 lead (now 12/0 true-engine + 0 BAD — see item 2); R59 refined LTR candidate (78.7%, R70); cell-φ exclusion (hypothetical 15/0 on the phase scale only — needs its own decision table WITH the pixel-boundary analysis and a phantom-ceil check, given R71's finding); the 4 remaining body over-drop FPs (blk228/257/261/283). **New banked lead this round: pitch 53.047 family (10/0, V1; doc2 dedication/acknowledgment, pp4–5) — same fitted-constant caveat as 30.592.**
5. **Probes:** jc=both + probe51ceil still await Word runs via a separate coordinator with the user's fresh confirmation.
6. **Doc2:** whole remaining gap is the front matter (tbl42 spill +1, tbl44 second page +1), needing the jc=both wrap mechanism.

## 10. Files

- Scratch (NOT committed, §35): `~/workspace/r72-scratch/` — `r72a_decision.py` + `r72a.out` (1,471 lines: true-engine validation, currentness, error-target confusion, R54 literal + engine-gate + T-scan + 30.592 lead + rounded-leg check, all four variants) + `r72a_current.json` (352 current lines with exact features); `r72c_hunt.py` + `r72c.out` (hunt: singles, threshold scans, pairs, R1-lit exclusion hunt, uncovered-family census) + `r72c_hunt.json`; `r72d_sup.out` (supplementary: FP=0 pairs/triples/quadruples on blk35, union scoring, 53.047 line list); `r72b_pixels.py` + `r72b.out` (619 lines: moved-line sets + boundary-proximity enumeration + BAD/GOOD analysis for C1/C1-V2/C2/C3-V2/C3-V1) + `r72b_pixels.json`.
- Committed: `fixes-round72.md` (this file) + `FIDELITY-LOG.md` entry. No engine files changed.

## 11. Checks

- `pgrep qemu` empty at round start and end (VM never touched; no build run).
- Reference md5s verified at round end: SM docx `99c2d9b9…`, SM Word PDF `bc2d013b…`, doc2 docx `50d2bb09…`, doc2 Word PDF `fad9e569…`, POM docx `e7a5bbfa…`, POM Word PDF `9b034af0…` — all unchanged.
- Fonts verified at round end: SA 2, Carlito 4, TNR 4, Arial 4. PyMuPDF + scikit-image 0.26.0 present (verified at round start; no reinstall needed this round — no host replacement occurred).
- `git show --stat` verified before committing (engine files: none — measurement-only commit).
