# fixes-round73.md — Round 73: mechanism hunt for the two fitted pitch-family CEILs + the 4 over-drop FPs — NO mechanism found — STOP, do not implement — ENGINE STAYS r68

## 0. Verdict up front

1. **No mechanism explains the two fitted pitch-family CEILs — nothing is implemented, no prototype is built, no release build is run. ENGINE STAYS r68.** The hunt tested ~90 NEW engine-computable predicates (never tried in R68/R72: paragraph style, font size, line spacing, prev/next paragraph context, chunk position, transitions, run fonts), all pairs and triples over them, a phase-jump-straddle hypothesis, 2-D continuous scans, and a full run-font census — on the error target, CURRENT lines only (352 = 275 SM + 77 doc2 current; true r68 engine, re-validated: 0 mismatches / 275 vs the anchor-dump `shift` field):
   - **Best FP=0 single covering the families: `line_tw==480`, TP 10/62 — which IS the 53.047 family itself** (double spacing, doc2 dedication/acknowledgment pp4–5). No other new single has FP=0 with TP > 2.
   - **Pairs: 4,804 with FP=0; best family coverage among them is 10/22** (all via `line_tw==480`). Every pair covering all 22 family lines has **FP ≥ 121**. **Triples: 2,089 with FP=0; best family coverage 10/22**; every triple covering 22 has **FP ≥ 129**.
   - **Phase-jump straddle: REFUTED.** Best variant (`[v−pitch, v]` straddles a jump) is TP 15/62, FP 19/190, and covers only 2/12 of the 30.592 family; distance-to-next-jump scans show no separation (TP grows with FP at every threshold).
   - **2-D continuous scans: degenerate only** (best thresholds are trivial cover-everything cuts; best FP=0 point is TP ≤ 11, and is a fitted constant in disguise).
   - **Run fonts: all Simplified Arabic** (ascii/cs/hAnsi); eastAsia varies (SA vs TNR) but does not separate any family from its siblings or the 9 breakers. The two H-bases are NOT different fonts.
   - **blk35: still unreachable.** New observation only: blk34's runs carry no explicit `sz` (`szs=()`, `size_ex=None`) vs blk35's `szs=(32,)` — but that marks the FLOOR of the minimal pair, not the ceil, and is a 1-line quirk, not a CEIL mechanism.
2. **The 4 remaining body over-drop FPs (blk228/257/261/283) are still inseparable as a set — but one clean partial exception emerged and is BANKED, not shipped:** the don't-drop exception **`bold AND vmod_ph<0.01` fixes 3 of the 4 (blk228/257/261) with 0 broken on the FULL error target (all 352) and 0 BAD pixels at both DPIs** (1 GOOD @150, 3 GOOD @300). It leaves blk283 (a bullet recommendation line, not bold, vmod_ph 0.057). It is a 2-feature conjunction fitted on n=3 with no causal mechanism — the same class of object R54/R69 refused to ship at 12/0 — so per the task's mechanism requirement it is a **parent judgment call, NOT adopted here**. The full phase-scale drop-gate variants all fail badly (best τ=0.01: 3 fixed / 11 broken; τ=0.06 "fixes" 4/4 only by un-dropping all 72 correct drops).
3. **New exact structural fact (banked): pitch = (asc+desc) × m, exactly** — max |H·m − pitch_ex| = **0.0000 pt over all 352 lines**, where H = asc_ex+desc_ex and m = line_tw/240 (auto → 1.15). The fitted pitch constants are therefore line-height products (font-metrics × spacing-multiple), but no (H, m) combination separates ceils from floors: m=1.15 ceils 30.592/30.502/21.032 but floors 20.970 (1/50 in M); m=1.5 ceils 39.902 (19/84) but never 39.785 (0/148); m=2.0 ceils 10/10 (n=10, doc2 front matter only); m=1.25 ceils 2/2 (n=2, a THIRD clean pitch family, pitch 33.154, doc2 p6 abstract/keywords).
4. **Probes: jc=both + probe51ceil still await their Word runs.** Workspace-wide find returns only the known docx / wc-pdf / prediction files; no Word PDF for either.
5. **SSIM unchanged by construction** (no engine change, no new render): 0.9822 @150 / 0.9829 @300, min 0.9632 (p91), SM 100 pp, 0 regressions. Doc2 carried at 105 pp vs Word 107 (accounting unchanged, −2 front matter).

## 1. Method (reused, not re-derived)

- True-engine computation: Round 70's validated code (f32 `rem_euclid` legs + const-phase vmod in f64 with 1e-9 epsilon), re-validated here against the anchor-dump `shift` field on SM: **0 mismatches / 275**. `r54a_joint.json`'s `r1`/`drop_fires` (R54 model) are never used as the engine. All exact quantities use `v64 = f32(v)` (Round 72 correction: `v_ex` differs from `f32(v)` by up to 5.035e-04).
- Currentness vs the r68 dump renders (`r68-scratch/sm-r68-dump.pdf`, `doc2-r68-dump.pdf`), same method as R70/R71/R72: **SM 275/275 current, doc2 77/337 current, 260 stale**. Scoring uses CURRENT lines only (352).
- Error target: eng − dec, eng = round((engine baseline − phase_floor)/0.12). Missed ceils M = (0,+1)/(0,+2): 62 lines. FP set = 190 non-dropping non-M lines. The 9 V2 breakers (SM blk1/3/81/191/211, doc2 blk1/4/5/32) and blk35 are checked explicitly for every candidate.
- Word-derived features are EXCLUDED as candidates (dy0/dy1/dy2/dys, cum_*, cur_dy, drift, woff0, shift, resid, maxdev, slope, step12/23, later_mean, prev_vmod/next_vmod, h, line1_ink_*, dy_last, next_dy0, next_dy_jump, top_mod*) — R72 showed dy0-based pairs are circular. `gap`/`gap_mod` were carried as SUSPECT (provenance unclear) and their provenance was tested this round (§5) — EXCLUDED.
- Pixel-boundary method: same as R72 (`r72b_pixels.py`): BAD = new row ≠ Word row while the r68 row == Word row; GOOD = new row == Word row while the r68 row ≠ Word row; 1 px = 0.48 pt @150 dpi, 0.24 pt @300 dpi.

## 2. What the two families actually are (profiles)

### 2.1 The 30.592 family (12 lead fires: 9 in M + 3 partials)

All 14 lines in the pitch family live on SM pp77–78 (the Chapter 3 heading block: "الفصل الثالث", "الجانب الميداني", "منهجية البحث", "المنهج المستخدم", "أداة البحث", "عينة البحث", "حدود البحث", "أخلاقيات البحث") plus doc2 p1 (the four author names). Uniform signature: **size 16, bold, sb=0, sa=0, first_class arabic, prev/next type p, H=26.6016, m=1.15 (line_tw None = auto)**. The 2 non-fires in the family are blk191 (multi-line, floors — the minimal-pair floor) and blk192 (multi-line, phantom ceil eng0=+1, already correct). Within the family, the ONLY separator between the 12 ceil lines and blk191/192 is `single_line_para` — which is exactly the lead's own conjunct. No other feature differs: same font, same size, same spacing, same jc (both on SM; None on doc2 cover), same sb/sa. The 3 lead fires outside M are blk184 (eng0=+1, dec=+2), blk193 (eng0=−1, dec=+2), doc2 blk9 (eng0=+1, dec=+2) — the lead fixes them partially (V1: blk184 +1→+2, blk193 −1→0, doc2 blk9 +1→+2).

### 2.2 The 53.047 family (10 lines, all in M, zero siblings)

All doc2 pp4–5, dedication/acknowledgment paragraphs ("إلى والدينا الكريمين…", "الحمد لله الذي وفقنا لإتمام هذا البحث، و…"). Uniform signature: **size 16, NOT bold, jc=both, sa=6, sb=0, line_tw=480 (m=2.0, double spacing), H=26.5234, pm=0.0069**. There are NO other current lines at pitch 53.047 and NO other current lines with line_tw=480 — the family and the spacing value coincide exactly, which is why `line_tw==480` scores TP 10 / FP 0. The two families share almost nothing: 30.592 is bold/single/m=1.15/H=26.6016/pm=0.112; 53.047 is non-bold/mixed-single/m=2.0/H=26.5234/pm=0.007. Common to both: size 16, Arabic first class, prev/next type p — all near-universal (`size_ex<=16`: TP 62 FP 177).

### 2.3 The 43 missed ceils outside both families

By pitch: 39.902: 19, 21.032: 11, 30.502: 6, 26.602: 2, 26.523: 2, 33.154: 2, 20.970: 1 (plus the 3 partial lead fires outside M). Notable sub-families:
- **21.032 (13 lines, 11 in M):** table-caption lines ("جدول (N): …", SM pp81–93), bold, single, jc=center, size 14, line_tw 276 (m=1.15), sa=4, keepNext. The 2 non-M lines (blk213, blk254) are phantom ceils (eng0=+1, dec=+1) — already correct; the R54 branch fixes the 11 and leaves the 2 alone under V2. No new separator needed or found; fully consistent with the vmod story.
- **33.154 (2 lines, 2 in M, 0 FP):** doc2 p6 abstract/keywords, non-bold, multi-line, jc=both, line_tw=300 (m=1.25), H=26.5234 — a THIRD clean pitch family, same fitted-constant class as 53.047 (n=2).
- **30.502 (10 lines, 6 in M):** non-bold body, m=1.15, H=26.5234. Within-family interleaving is total: in-M blk194 (vmod02 0.015, vmod_ph 0.055) vs non-M blk195 (vmod02 0.015, vmod_ph 0.015) differ only in vmod_ph/φ; non-M blk197 (0.063/0.063) sits between in-M lines. No within-family separator exists.
- **39.902 vs 39.785 (the m=1.5 contrast):** 39.902: 84 lines, 19 in M, ALL bold, H=26.6016; 39.785: 148 lines (all current, incl. drops), 0 in M, 145/148 non-bold, H=26.5234. The contrast tracks bold — but bold alone is 42 TP / 87 FP globally (R72), and 39.785's 3 bold lines are all non-M. Bold does not explain the 53.047 family (non-bold, 10/10) or the 30.502 family (non-bold, 6/10).

## 3. The hunt — every candidate tested

### 3.1 NEW singles (~90 predicates)

Best by (TP, −FP): nothing new beats R72's singles. FP=0 singles: `line_tw==480` (TP 10 — the 53.047 family itself), `pstyle=Heading1` (TP 2), `line_tw==300` (TP 2 — the 33.154 family itself), and five TP-0 predicates (`next_type=sectPr`, `prev_jc=right`, `prev_pitch==53.047`, `first_class=latin`, `pos_frac<0.1`, `prev_docx_is_caption`, `widowControl`). Notable near-misses: `mark_sz==32` TP 40 FP 130 (covers 12/12 of 30.592, 0/10 of 53.047); `line_tw==360` TP 19 FP 131 (covers 0/12, 0/10 — the 39.902 lines); `size_ex<=16` TP 62 FP 177 (covers 22/22 — trivially, it covers everything).

### 3.2 Pairs and triples over NEW × R72-BIN

- **Pairs:** 4,804 with FP=0; best family coverage among them **10/22** (every one via `line_tw==480`). Pairs covering all 22 family lines: 36 exist, best FP is **121** (`prev_sb==0 AND is_first_chunk`, TP 55/62). The most "complete" pair (`size_ex<=16 AND lines_since_table is None`, TP 62/62) has FP 164 and fires on 3/9 breakers.
- **Triples** (over the 42 NEW features with family coverage ≥ 4): 2,089 with FP=0; best family coverage **10/22** (all via `line_tw==480`). Best triple covering 22: FP **129** (`size_ex<=16 AND lines_since_table is None AND is_first_chunk`, TP 61/62).
- **Conclusion:** no conjunction of document features covers both families without sweeping in ≥121 floors. The two families have no shared document-level signature beyond size-16 Arabic body text.

### 3.3 Phase-jump straddle hypothesis (new, structural)

Jump points per page: 251.1, 418.63, 586.15, 753.68 (origin 83.6, period 167.5, jumps [0.03, 0.02, 0.03]). Hypothesis: a line whose pitch interval straddles a phase jump gets pushed one step up by Word. Results: `[v, v+pitch]` straddles: TP 7/62 FP 19, F30592 0/12; `[v−pitch, v]` straddles: TP 15/62 FP 19, F30592 2/12; `[v−asc, v+desc]` straddles: TP 15/62 FP 11, F30592 1/12; `[floor02, floor02+pitch]` straddles: TP 7/62 FP 19; 167.5-period-boundary variants: identical numbers. Distance-to-next-jump scans: TP 0/62 at <5 pt rising to 10/62 at <50 pt, FP 3→26 — no separation. **REFUTED.** (The hypothesis also fails on its own terms: the 53.047 lines straddle no more than floors do — 3/10 vs 19/190.)

### 3.4 2-D continuous scans (derived quantities, exact inputs)

16 derived quantities scanned (`pm±vmod02`, `pm±vmod_ph`, `vmod02±vmod_ph`, `pm·pitch`, `vmod02·pitch`, `am±dm`, `pm−am`, `pm−dm`, `pitch−2·asc`, `pitch−2·desc`, `v mod 167.5`, dist-to-jump, dist-to-nearest-jump, `vmod02/pm`). Every best threshold is a trivial cover-everything cut (TP 62/62 with FP 159–190); the best FP=0 point anywhere is TP 11 (`vmod02/pm`), and the `pitch−2·asc` FP=0 point (TP 10) is the 53.047 family again (its `pitch−2·asc` = 15.297 is the corpus maximum — a fitted constant in disguise). No 2-D separator exists.

### 3.5 Run-font census (extra_run_props, never merged into the joint table before)

Block == body-paragraph index, so fonts were extracted directly from both docx files (read-only). Font sets over current 352: Simplified Arabic (ascii/cs/hAnsi) 248 lines, 38 in M; +eastAsia=Simplified Arabic 90 lines, 24 in M; +eastAsia=Times New Roman 13 lines, 0 in M; +cs=Times New Roman 1 line, 0 in M. Both families are plain Simplified Arabic; the 9 breakers span all font sets (incl. eastAsia=TNR for doc2 blk32). **Fonts do not separate anything.** The two H-bases (26.6016 vs 26.5234) are the same font: asc is 18.875 in both; desc is 7.727 vs 7.648. H is NOT a function of (size, bold) — size=16 bold=True spans H ∈ {18.2349, 18.3984, 26.5234, 26.6016} (asc/desc aggregate mixed-size runs) — so H carries run-level information beyond size_ex+bold, but it still does not separate ceils from floors (§3.6 shows why: the (H, m) grid is fully interleaved).

### 3.6 Pitch decomposition — exact, and why it does not yield a mechanism

**pitch = (asc+desc) × m, with max |H·m − pitch_ex| = 0.0000 pt over all 352 lines**, where m = line_tw/240, auto (line_tw None) → 1.15. Per-family (H, m): 30.592 = 26.6016×1.15; 53.047 = 26.5234×2.0; 33.154 = 26.5234×1.25; 21.032 = 18.2886×1.15; 20.970 = 18.2349×1.15; 39.902 = 26.6016×1.5; 39.785 = 26.5234×1.5; 30.502 = 26.5234×1.15; 26.523/26.602 = H×1.0. So the fitted pitch constants are line-height products — but the (H, m) cells are fully interleaved with respect to the ceil decision: m=1.15 ceils in three H-cells and floors in a fourth (20.970: 1/50); m=1.5 ceils in H=26.6016 (19/84) and never in H=26.5234 (0/148); m=2.0 and m=1.25 are clean only because n=10 and n=2, both confined to doc2 front matter. A mechanism would need a reason Word treats (26.6016, 1.15) and (26.5234, 2.0) the same way while treating (26.5234, 1.15) and (26.6016, 1.5) differently — no such reason exists in the document. **The pitch families remain fitted constants.**

### 3.7 blk35 (p12) — unchanged, one new observation

No new feature fires on blk35 without firing on floors; its font/size/H (Simplified Arabic, szs=(32,), size 16, H=26.6016) are identical to blk34's. New observation: blk34's runs carry **no explicit `sz`** (`szs=()`, `size_ex=None` — it inherits 16 pt from the style) while blk35's runs carry explicit `sz=32`. That marks the FLOOR of the minimal pair, not the ceil, and `szs` empty is a 1-line quirk (only blk34 in the current set is size-less) — it cannot be a CEIL mechanism, and it does not change R72's closure: blk35 is unreachable by any conjunction of its own features tested to date.

### 3.8 gap provenance — EXCLUDED

`gap` does NOT equal the engine-computable (v_cur − v_prev) − pitch_prev: same-page consecutive blocks match only 109/193 (SM; doc2 has no gap values at all), with same-page mismatches as large as pred 142.617 vs gap 10.002 (blk36→37 — a section/table transition where v jumps a page-worth). It also does not equal (v_cur − v_prev) (0/193) or sb_cur + sa_prev (55/193). `gap` is Word-Tm-derived / unclear provenance and stays EXCLUDED as a candidate (its SUSPECT predicates in §3.1 were not relied on for any verdict).

## 4. The 4 over-drop FPs, re-examined (step 2)

Dropped by r68: 100 lines; correct drops (dec=−1): 72; over-drops (dec≠0→ dec=0): 28, of which the 4 named (blk228 p85, blk257 p92, blk261 p92, blk283 p96) are all pitch 20.970 (H=18.2349, asc 12.977, desc 5.258, m=1.15). The 4: blk228 ("المبحث الثاني: عرض نتائج محاور الاستبانة", bold, single, keepNext, sb=14, sa=8, vmod_ph 0.001); blk257 ("اختبار الفرضية الأولى", bold, single, keepNext, sb=10, sa=6, vmod_ph 0.007); blk261 ("اختبار الفرضية الثالثة", bold, single, keepNext, sb=10, sa=6, vmod_ph 0.008); blk283 ("• إجراء دراسات مستقبلية بعينات أكبر وأكث…", NOT bold, multi-line bullet, vmod_ph 0.057). Three are bold single-line keepNext headings sitting almost exactly ON the phase grid (vmod_ph < 0.01); the fourth is a different kind of line entirely.

- **New-feature separation test (4 vs 72 correct drops):** best singles are `lines_since_h1>=800` (4/4, FP 5), `pitch 20.970` / `dm>0.09` / `am<0.02` (4/4, FP 9 each), `prev_pitch==pitch` (4/4, FP 12). Best pairs: 4/4 with FP 4 (`lines_since_h1>=800 AND prev_pitch==pitch`); 174 pairs have FP=0 but best TP among them is 3 (`bold AND vmod_ph<0.01`, `sb>=10 AND next_dec==0`, `sb>=10 AND vmod_ph<0.01`, `line_tw is None AND next_dec==0`, `line_tw is None AND vmod_ph<0.01`). Best triples: 4/4 with FP 4 — no FP=0 triple reaches 4/4. **No predicate separates all 4 from the 72 correct drops.**
- **Full phase-scale drop-gate variants (scored as a new engine on all 352):** adding `AND vmod_ph>τ` to the r68 gate: τ=0.005 → 1 fixed / 8 broken; τ=0.01 → 3 fixed / 11 broken; τ=0.015 → 3/17; τ=0.02 → 3/37; τ=0.03 → 3/39; τ=0.04 → 3/45; τ=0.05 → 4/63; τ=0.06 → 7/72 (the "4/4" at τ=0.06 is vacuous — it un-drops all 72 correct drops). Replacing vmod02 with vmod_ph: τ=0.03 → 14/56; τ=0.05 → 19/39 (best); τ=0.06 → 16/31. Both legs: 6/15. Either leg: 10/16. **Every phase-scale drop-gate variant fails; the drop gate's vmod leg must stay vmod02.**
- **The one clean partial exception (BANKED, not shipped):** don't-drop exception `bold AND vmod_ph<0.01` — **fixed 3, broken 0 on the full error target** (fixes blk228/257/261; the 3 are the only dropped lines it fires on in the whole corpus: 0/72 correct drops fire on it; 3/28 over-drops). Pixel-boundary enumeration (§5): **0 BAD @150, 0 BAD @300; 1 GOOD @150, 3 GOOD @300** (every moved line lands exactly on Word's row; blk261's new baseline 420.50 sits 0.02 pt from a 150-dpi boundary and lands on Word's row 420.55). Variants `single AND bold AND vmod_ph<0.01` and `keepNext AND bold AND vmod_ph<0.01` score identically (3/0); `sb>=10 AND vmod_ph<0.01` also 3/0; `vmod_ph<0.01` alone is 3/11 (the bold conjunct is load-bearing — 11 correct drops sit on the phase grid but none is bold). **Why not shipped:** n=3, no causal mechanism (nothing in Word's layout explains why boldness would exempt an on-grid line from the drop, and the three lines' asc/desc are the REGULAR 14-pt metrics despite being bold — the bold/desc story does not cohere), and it leaves blk283. It is the same class of object as the 12/0 leads R54/R69 refused to ship. **Parent judgment call:** ship the exception as a supplementary drop-gate carve-out, or hold it with the union rule until a mechanism exists.

## 5. Pixel-boundary enumeration (the banked exception)

| Candidate | Moved first lines | Moved lines | Near-boundary (<0.05 pt) 150 dpi | Near-boundary 300 dpi | BAD @150 | GOOD @150 | BAD @300 | GOOD @300 |
|---|---|---|---|---|---|---|---|---|
| bold AND vmod_ph<0.01 (don't-drop) | 3 | 3 | 1 | 3 | **0** | 1 | **0** | 3 |

Moved: SM blk228 p85 (399.02 → 399.14, Word 399.17), blk257 p92 (115.82 → 115.94, Word 115.94), blk261 p92 (420.38 → 420.50, Word 420.55). All three are single-line chunks (no followers). No "changed, still mismatched" lines. The exception is pixel-clean — which is why it is banked rather than discarded — but pixel-cleanliness does not supply the missing mechanism.

## 6. Probes

- jc=both: workspace-wide `find` for `*probe64both*` returns only the known `probe64both.docx`, `probe64both-wc.pdf`, `probe64both-wc-predictions.json` in `~/workspace/r64-scratch/`; no Word PDF. **No M1–M8 verdict, no per-space stretch. Still awaits its Word run.**
- probe51ceil: workspace-wide `find` for `*probe51ceil*` returns only `probe51ceil.docx`, `probe51ceil-wc.pdf`, `probe51ceil-decision-matrix.json` in `~/workspace/r51-scratch/`; no Word PDF. **Still awaits its Word run.**
- Neither probe was run in Word (out of scope; needs a separate coordinator with the user's fresh confirmation).

## 7. Ship / SSIM / doc2 (final state = r68)

**Engine stays r68.** No code changed, no prototype built, no release build run — the decision table failed at step 1 for the CEIL mechanism hunt and step 2 produced no mechanism-backed clean rule for the over-drop FPs, so steps 3–4 were not attempted per the task. SSIM unchanged by construction (no engine change, no new render): **0.9822 @150 / 0.9829 @300, min 0.9632 (p91), SM 100 pp, 0 pages regressed.** Target pages unchanged: p91 0.9632, p87 0.9735, p88 0.9740, p89 0.9756, p12 0.9723, p78 0.9848, p95 0.9809. Doc2 carried at **105 pp** vs Word 107 (accounting unchanged, −2 front matter: tbl42 spill +1, tbl44 second page +1); POM 48 pp.

## 8. Root causes per SM page (r68, unchanged — R73 addenda)

- **p91 (0.9632):** item-cell first lines (Tables 11/12) + paren-font residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt; digits match exactly) — NO layout fix exists. R73 addendum: the p91 missed ceils (blk249, a 21.032 caption line, and blk254, a phantom) are untouched by every clean candidate — blk254 is a phantom ceil (already correct); blk249 would be fixed by the R54 branch, at the cost of the 9 breakers. The 21.032 caption family (11/13 in M) is now fully characterised: bold centered 14-pt captions, sa=4, keepNext — but no new feature separates its 11 ceil lines from floors elsewhere.
- **p87 (0.9735) / p88 (0.9740) / p89 (0.9756):** Likert table pages; 6 dropped line-2s — CLOSED as a fixable item in Round 68; residual is center-cell placement at vmod ~0.09–0.12 + snap-boundary scatter. R73 addendum: the p87–89 missed ceils are the 21.032 caption lines (blk233/236/239 etc., all vmod02 0.117) — fixed by the R54 branch, which breaks blk191 (p78) and the p1 cover lines to do it.
- **p12 (0.9723):** dec=+1 CEILs; blk35 unreachable — CLOSED in R68/R72, unchanged in R73 (§3.7): the only new datum is blk34's missing explicit `sz`, which marks the floor, not the ceil.
- **p78 (0.9848):** blk191 inseparable R1 FP; blk192 gains a k=1 step anomaly; pair still inseparable for a first-line branch. R73 addendum: blk191/192 are the only multi-line lines in the 30.592 pitch family — `single_line_para` is the sole within-family separator, i.e. the lead itself; no document feature beyond it distinguishes them.
- **p95 (0.9809):** blk278 + blk280 over-drops (phase-scale error −1 each) + δ scatter. NOT blk272 — the engine DOES drop blk272 (Round 69 correction). R73 addendum: blk278/280 are NOT among the 3 lines the banked exception fixes (their vmod_ph are 0.049/0.079, not <0.01; neither is bold) — the p95 deficit is unchanged by this round's only clean candidate.
- **p85/p92/p96 (new note):** the 4 over-drop FPs live here (blk228 p85, blk257/261 p92, blk283 p96). Three would be fixed by the banked `bold AND vmod_ph<0.01` exception (0 broken, 0 BAD pixels); blk283 would not.

## 9. What remains / next step

1. **The CEIL mechanism hunt is CLOSED on all document features tested to date** (R68's 10 + R72's ~1,200 pairs + this round's ~90 new predicates, all pairs/triples, jump-straddle, 2-D scans, fonts). The two fitted pitch families remain fitted constants. Do not re-propose a CEIL branch — general (R72: closed), pitch-family (fitted, parent judgment), or feature-conjunction — without a feature outside the joint table (e.g. something in the XML the joint table never extracted, or the probe51ceil Word run, which is the remaining discriminator for the low-vmod CEIL region).
2. **Parent judgment calls (flagged, NOT adopted):** (a) the union rule (30.592 lead OR pitch 53.047), V1 — 22 fixed / 0 broken, 0 BAD both dpis (R72); (b) the NEW don't-drop exception `bold AND vmod_ph<0.01` — 3 fixed / 0 broken, 0 BAD both dpis (this round; fixes blk228/257/261, leaves blk283); (c) the third clean pitch family, 33.154 (2/2, doc2 p6, line_tw 300) — same fitted-constant caveat, n=2. Adopting any of these would be a fitted-constants rule of the kind R54/R69 refused to ship. The parent decides: ship any of them as supplementary branches, or hold all until a mechanism exists.
3. **Banked structural fact (new this round): pitch = (asc+desc) × m exactly** (max err 0.0000 pt / 352). Any future pitch-family claim must be stated as an (H, m) cell, and must survive the interleaving table in §3.6.
4. **blk35/p12 stays CLOSED** as a fixable item on all features tested to date. **The 4 over-drop FPs stay open as a set** (3/4 cleanly separable by a fitted exception, 1/4 — blk283 — not).
5. **Probes:** jc=both + probe51ceil still await Word runs via a separate coordinator with the user's fresh confirmation.
6. **Doc2:** whole remaining gap is the front matter (tbl42 spill +1, tbl44 second page +1), needing the jc=both wrap mechanism.

## 10. Files

- Scratch (NOT committed, §35): `~/workspace/r73-scratch/` — `r73a_hunt.py` + `r73a.out` (531 lines: family profiles, sibling comparison, pitch census, ~90 NEW singles, pair search, triple search, over-drop re-examination with new features) + `r73a_hunt.json`; `r73b_sup.py` + `r73b.out` (161 lines: pitch decomposition, jump-straddle hypothesis, 2-D scans, gap provenance, over-drop pair/triple search, run-font census) + `r73b_sup.json`; `r73c_dropgate.py` + `r73c.out` (gap provenance with page handling, bold↔H correlation, per-(pitch,bold,single) M rates, phase-scale drop-gate variants, don't-drop exceptions on the full error target); `r73d_pixels.py` + `r73d_pixels.json` (pixel-boundary enumeration for the banked exception: 0 BAD @150/@300).
- Committed: `fixes-round73.md` (this file) + `FIDELITY-LOG.md` entry. No engine files changed.

## 11. Checks

- `pgrep qemu-system` empty at round start and end (VM never touched; no build run).
- Reference md5s verified at round end: SM docx `99c2d9b9…`, SM Word PDF `bc2d013b…`, doc2 docx `50d2bb09…`, doc2 Word PDF `fad9e569…`, POM docx `e7a5bbfa…`, POM Word PDF `9b034af0…` — all unchanged.
- Fonts verified at round end: SA 2, Carlito 4, TNR 4, Arial 4. PyMuPDF + scikit-image 0.26.0 present (verified at round start; no reinstall needed this round — no host replacement occurred).
- `git show --stat` verified before committing (engine files: none — measurement-only commit).
