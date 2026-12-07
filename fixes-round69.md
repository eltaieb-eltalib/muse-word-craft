# Round 69 — carve-out + 30.592 lead re-tested on exact r68 inputs (both still unfitted); blk272 is NOT a lost DROP in r68 (correction) — ENGINE STAYS r68 (measurement-only)

Engine r68 → r68. No engine change, no fix shipped, no release build run
(no render made this round — all measurements reuse the verified r68
dump renders, byte-identical to the r68 release renders). Three
re-derivations from exact inputs, all negative as shippable fixes, plus
one correction to the standing root-cause record:

1. **[0.037,0.038] no-drop carve-out: 0-FP on the error target on all
   three documents (SM 12 fix / 0 break, doc2 0/0, POM 0/0) — but the
   window is STILL bracketed by drops on both sides on exact inputs,
   and the exact window holds a DIFFERENT population than the banked
   one (7 rows, not R57's 14 — a 3-decimal rounding artifact). STOP —
   do NOT implement a fitted carve-out.** The decision table is in §2.
2. **R54 30.592 lead: reproduces EXACTLY (23/35 TP, 0 FP on C+D+E;
   error-target fixed 10, broken 0) — but the mechanism hunt finds
   nothing: within the 25-line family there is only ONE floor line, and
   no new feature separates beyond `single_line` itself. STOP — do NOT
   implement a fitted pitch threshold.** Decision table in §3.
3. **blk272 (p95): CORRECTION — the engine DOES drop it in r68.** All
   four DROP-gate legs pass with the engine's own arithmetic, and the
   render proves it (WC 298.58 = the drop target; Word 298.61 = the
   phase drop target; the 0.03 gap is the phase δ, not a lost step).
   The brief's p95 root cause ("blk272 lost true DROP") is stale
   r41/r42-era history. The real p95 first-line errors are the
   blk278 + blk280 over-drops, confirmed in the render. No failing
   leg exists, so no threshold shift and no desc-gate tabulation
   apply. Negative result — STOP.
4. **jc=both probe + probe51ceil: both still await their Word runs.**
   `r64b_readout.py` exits 2; no `probe51ceil-word.pdf` anywhere.

## 1. Method note — what "exact r68 inputs" means for each step

- Step 1 uses the CURRENT r68 anchor dumps directly (exact 6-decimal
  `v`): SM 548 cells, doc2 498, POM 571 (`r69a_carve.py` →
  `cells69.json`). Word first-line step n0 from raw Tm at 0.30
  tolerance against the phase floor (origin 83.6); engine step eng0
  the same way from the r68 render Tm. The carve-out is scored as a
  rule on the ERROR target: fixed = in-window, in-gate, eng0=−1,
  n0=0; broken = eng0=−1, n0=−1; improved-not-fixed = eng0=−1, n0=+1.
- Step 2 uses `r54a_joint.json`, which ALREADY carries exact
  full-precision inputs (v, pitch, pitch_mod, vmod02 as floats — not
  the 3-decimal decision data). The anchor dumps are cell-only, so no
  body-line anchor dump exists to re-derive from; the re-derivation
  is the recomputation from those exact values plus the currentness
  analysis in §3.4 (SM is provably current — its r68 render is
  byte-identical to r62; doc2's 0-FP verdict is pagination-stable,
  see §3.4).
- Step 3 uses the same joint-json exact values plus the engine's own
  arithmetic (`f32 rem_euclid`, f64 floor math, constant phase 0.02
  — `flow.rs` `first_baseline_drops` / `chunk_baseline_shift`) and a
  direct Tm + span check on p95 of both PDFs.

## 2. Step 1 — [0.037,0.038] no-drop carve-out on exact r68 inputs

### 2.1 Populations and in-window counts

| document | cells | in-gate (pitch_mod>0.06 AND vmod02<0.044) | in-window [0.037,0.038] | in-window AND in-gate | Word n0 in-window |
|---|---|---|---|---|---|
| SM | 548 | 214 | 14 | 14 | 12 floor, 2 ceil |
| doc2 | 498 | 25 | 4 | **0** | 2 ceil, 2 unmatched |
| POM | 571 | 36 | **0** | 0 | — |

SM in-window cells (exact vmod02 0.037119–0.037861, all pitch_mod
0.090093, all TOC): tbl25 r8/r12/r29/r33 (floors, eng0=−1) and r37
(CEIL, eng0=0 — the engine already floors it, the carve-out would not
touch it), tbl27 r8/r12 (floors, eng0=−1). Doc2's 4 in-window cells
are all OUT of the gate (pitch_mod 0.003/0.022): tbl46 r7 (2 cells,
n0 unmatched) and tbl321/324 r5 c5 (2 cells, n0=+1). POM's window is
empty by `v` alone, as in R58.

### 2.2 Bracketing drops — the window is still bracketed on both sides

Nearest in-gate Word-drop (n0=−1) vmod02 values:

| document | nearest drop BELOW 0.037 | nearest drop ABOVE 0.038 |
|---|---|---|
| SM | **0.034397** (5 cells; 77 in-gate drops below in total) | **0.039258** (9 cells; 9 in-gate drops above in total) |
| doc2 | none in-gate (0 in-gate drops at all; nearest all-cells drop below 0.033125, none above) | none |
| POM | 0.030801 in-gate (20) — LTR-offset artifacts, phase scale invalid | none |

SM in-gate vmod02 histogram (0.001 bins): [0.034,0.035) 5/5 drops;
[0.035,0.036) 0/3; [0.036,0.037) 0/8; [0.037,0.038) 0/14 drops (12
floors, 2 ceils); [0.038,0.039) 0 drops, 6 ceils; [0.039,0.040) 9/9
drops; [0.041,0.042) 0/3. The pattern is spiky and non-monotone:
drops at 0.034 and 0.039 with floors AND ceils between them. **The
exact data does NOT open a clean gap — the window is still bracketed
by drops on both sides, exactly as R57 found on 3-decimal inputs.**

### 2.3 Error-target score

| document | fixed | broken | improved-not-fixed | no-effect |
|---|---|---|---|---|
| SM | **12** (tbl25 r8/r12/r29/r33, tbl27 r8/r12) | **0** | 0 | 2 (tbl25 r37, eng0=0) |
| doc2 | 0 | 0 | 0 | 0 (no in-gate in-window cell) |
| POM | 0 | 0 | 0 | 0 (window empty) |

So the carve-out IS 0-FP on the error target on all three documents.

### 2.4 The exact window is NOT the banked window — rounding artifact

R57's "vmod02 ∈ [0.037, 0.038] holds exactly the 14 over-fire rows"
was a **3-decimal** statement: `round(vmod02, 3) ∈ {0.037, 0.038}` is
the exact interval [0.0365, 0.0385), which holds **28 cells / 14
rows** (tbl25 r4/r8/r12/r16/r20/r25/r29/r33/r37/r41, tbl27 r4/r8/r12,
tbl29 r4). The EXACT [0.037, 0.038] interval holds **14 cells / 7
rows** — the other 7 rows sit at exact vmod02 0.036748–0.036934 (r4,
r25, tbl27 r4, tbl29 r4 — floors the engine over-drops) and
0.038047–0.038418 (r16, r20, r41 — CEILs; r20 is an engine over-drop
at error −2, eng0=−1 vs n0=+1). The rule's boundary is arbitrary
anywhere inside (0.036934, 0.038047): any window there captures the
same 7 rows. For the record, the 3-decimal version would score 20
fix / 0 break / 2 improved (tbl25 r20) / 6 no-effect (r16/r37/r41,
eng0=0, n0=+1) — also 0-FP, but it is a different rule with a
different population, which is itself the point: **the "clean" 0-FP
score does not survive un-rounding as a stable rule.** Half the
banked population falls outside the exact window, and there is no
principled reason the edge sits at 0.037000/0.038000 rather than at
0.0365/0.0385.

### 2.5 Decision table — STOP

| condition | result |
|---|---|
| 0-FP on the error target, all three documents | PASS (12/0 SM, 0/0 doc2, 0/0 POM) |
| Exact data opens a clean gap (no bracketing drops) | **FAIL — bracketed both sides (0.034397 / 0.039258), non-monotone histogram** |
| Population stable under exact inputs | **FAIL — exact window is 7 rows, banked window was 14 rows (rounding artifact); edge arbitrary in (0.036934, 0.038047)** |
| Causal mechanism for a 0.001-wide window | none (same class as the R54 lead) |

**Verdict: NOT clean as a rule — do NOT implement.** The 0-FP score
is necessary but not sufficient, and the task's own sub-question
(iii) returns the incoherence finding R57 banked it for. Flagged as
a parent judgment call: if the parent judges the 12 SM TOC fixes
worth the fitted window despite the bracketing, the implementation is
a one-line exemption in the cell DROP gate (`vmod02 NOT IN
[0.037,0.038]`); the exact-window version fixes 12 cells, the
3-decimal version 20 cells + 2 improved. Until such a call, the
carve-out stays banked.

## 3. Step 2 — R54 30.592 lead on exact inputs

### 3.1 Re-derivation — reproduces EXACTLY

612 first lines (SM 275, D2 337; dec {0: 302, 1: 148, −1: 146, 2:
16}; r1 {1: 173, 0: 305, −1: 134}); cohorts A 16 / B 19 / C 129 /
D 302 / E 146 — identical to R54. Lead = `single_line_para AND
pitch_mod > 0.10`:

| | SM | doc2 | POM | total |
|---|---|---|---|---|
| lead fires | 8 (4 A + 4 B) | 15 (9 A + 6 B) | n/a (no population in the 612) | 23 |
| TP A / B | 4/16, 4/19 | 9/16, 6/19 | — | **13/16, 10/19, 23/35** |
| FP C / D / E | 0 / 0 / 0 | 0 / 0 / 0 | — | **0 / 0 / 0** |

Error-target score (rule sets pred +1 where it fires, else r1):
**fixed 10, broken 0, unchanged 13.** Fixed: SM blk180/181/188/190
(p77–78, bold, jc=both — 'الفصل الثالث', 'الجانب الميداني', 'عينة
البحث', 'حدود البحث') and doc2 blk7 (p1, author name), blk76/102/
114/123/143 (pp18–24). The 13 unchanged firing lines are all cohort
A (dec +2, r1 already +1 — the rule sets +1 and still misses +2);
0 firing lines are cohort C. Family check: pitch_mod > 0.10 holds
exactly 25 lines, pitch 30.5918/30.5920 only (SM 10, doc2 15).

### 3.2 Mechanism hunt — no separator (new features only)

Within the 30.592 family there are **24 step-ups (dec 1/2) vs 1
floor (dec 0)** — SM blk191 (3-line, dec 0, r1=1, the known
inseparable R1 FP). Separation inside the family is therefore nearly
vacuous, and no new feature separates anyway:

| candidate feature (within family) | step-ups hit | floor hit |
|---|---|---|
| lines_above == 0 / == 1 / ≤ 1 | 3 / 4 / 7 of 24 | 0/1 (blk191 la=9; step-ups span 0–16) |
| lines_above ≥ 2 | 17/24 | 1/1 |
| prev_pitch is None | 16/24 | 0/1 |
| prev_pitch also 30.592 family | 4/24 | **1/1** |
| prev_pitch not 30.592 | 4/24 | 0/1 |
| next_dec ∈ (1,2) / == 0 / == −1 | 12 / 10 / 2 of 24 | **1/1** / 0 / 0 |
| para_lines_all == 1 (≡ single_line) | **23/24** | 0/1 |
| para_lines_all ≥ 2 | 1/24 (blk192) | 1/1 |
| keepNext / keepLines | 6/24 / 0/24 | 0/1 / 0/1 |
| first_on_page / at_top | 5/24 / 3/24 | 0/1 |
| bold first / jc == both / pstyle None | 24/24 / 20/24 / 24/24 | **1/1 / 1/1 / 1/1** |
| is_heading / is_heading_style | 0/24 | 0/1 |

Replacement-rule scores (`pitch_mod > 0.10 AND P`, TP on A+B, FP
on C+D+E): single_line (baseline) 23/35, 0 FP; `prev NOT 30.592`
20/35, 0 FP; `lines_above ≤ 1` 7/35, 0 FP; `keepNext` 6/35, 0 FP;
`single_line AND next_dec ∈ (1,2)` 11/35, 0 FP; `bold` 23/35 but
**FP 2** (blk191 D + blk192 C); `prev also 30.592` 3/35, FP 2;
`next_dec ∈ (1,2)` 11/35, FP 2. **Nothing beats the baseline, and
nothing adds a mechanism.** Two structural notes: (a) `prev_pitch`
is None for ALL 15 doc2 family lines (and 16/24 step-ups) — the
feature is simply not computed for doc2 in the joint data, so
"preceding paragraph's pitch family" cannot be a cross-document
mechanism on this evidence; (b) the only feature that (nearly)
separates inside the family is `single_line` itself — the lead,
not an explanation of it.

### 3.3 Decision table — STOP

| condition | result |
|---|---|
| Reproduces on exact inputs, 0 FP on C+D+E | PASS (23/35 TP, 0 FP; error-target 10 fix / 0 break) |
| Causal mechanism found | **FAIL — no new feature separates; family is 24 step-ups vs 1 floor** |
| Fitted threshold justified | **FAIL — pitch_mod > 0.10 remains a fit on n=25 (R55: no XML cause)** |

**Verdict: do NOT implement a fitted pitch threshold.** The lead
stays banked, as in R54.

### 3.4 Currentness note (doc2 r1 staleness)

The joint json's `r1` values were computed from R54-era `v`. SM is
provably current (r68 render byte-identical to r62, so SM `v`/`r1`
are unchanged). Doc2's pagination changed r62→r68, so a doc2 firing
line's `r1` could flip (B↔C on dec==1 lines) — the fixed-count of 6
on doc2 could move between "fixed by the rule" and "already fixed by
R1". The 0-FP verdict is NOT affected: the firing set depends only
on `single_line` + `pitch_mod` (pagination-independent) and `dec` is
Word-fixed, so no firing line can become a D/E line under r68; and
in every flip case the rule's new prediction (+1) equals `dec` on
firing lines, so 0 broken holds either way. POM has no body
first-line population in the 612 (its decision data is cell-only in
this corpus), so no POM score exists for this lead.

## 4. Step 3 — blk272 re-derived precisely (CORRECTION)

### 4.1 Exact feature set

SM blk272, p95, chunk_idx 5, 2-line bullet paragraph "• بلغ المتوسط
العام لدور الثقة بالعلامة …": v = 298.737, pitch = 20.970,
pitch_mod = 0.090, asc = 12.977 (asc_mod 0.017), desc = 5.258
(desc_mod 0.098), vmod (solved-phase) = 0.007, vmod02
(const-phase) = 0.037, φ = 0.05, single_line = False, bold = False,
jc = both, lines_above = 8, prev_dec = 0, prev_vmod = 0.097,
next_dec = 0, sb = 0, sa = 6, first_class = other (bullet),
allow_drop = True, dec = −1, r1 = −1, drop_fires = True.

### 4.2 DROP-gate legs with the ENGINE's own arithmetic — NO leg fails

| leg (body rule, `flow.rs` `first_baseline_drops`) | value | passes? |
|---|---|---|
| pitch_mod > 0.06 | 0.090000 (f32 rem_euclid) | yes |
| asc_mod ∈ (0.01, 0.08) | 0.017001 | yes |
| desc_mod ∈ (0.05, 0.10) | 0.098000 | yes |
| vmod < 0.06 (engine: const-phase 0.02, f64 floor math) | 0.037000 (floor 298.700) | yes |

`first_baseline_drops` = **True**; `allow_drop` = True. There is no
failing leg to shift.

### 4.3 Render proof — the engine DROPS blk272

p95 Tm + spans: Word first baseline **298.61**, WC first baseline
**298.58**. The engine's target is the constant-phase drop point
(floor 298.70 − 0.12 = 298.58) — the WC baseline sits exactly on it.
Word's is the phase drop point (298.58 + δ 0.03, φ = 0.05 here).
Phase-scale steps: Word n = −1, engine eng = −1 → **error 0**.
**blk272 is NOT a lost DROP in r68: the engine drops it, exactly as
Word does on the step scale; the residual is a 0.03 pt phase-δ
offset, not a lost 0.12 step.** The standing root-cause line ("p95:
blk272 lost true DROP", carried since R41/R42 when the old gate
missed it) is stale and is corrected here: the old gate's miss does
not survive into the current engine — the v3.1 gate fires on blk272.

### 4.4 Corrected p95 root cause + neighbours

p95 first lines (pitch family 20.970, 13 lines): the engine is exact
on the step scale for blk268/270/272 (dec −1, legs 1111, Word and WC
baselines identical for blk268/270 at 127.82 / 202.70, 0.03 apart
for blk272) and for the floor lines (legs 1110). The real p95
first-line errors are **blk278 + blk280, two over-drops, confirmed
in the render**: blk278 Word 613.30 (= phase floor, n=0) vs WC
613.22 (const-phase drop target; phase-scale error −1); blk280 Word
688.18 (= phase floor) vs WC 688.10 (error −1). Both are R1 FPs
(r1=−1, dec=0) that the engine also makes. Plus the δ = 0.03 offsets
on the dropped lines. Neighbour comparison in the 20.970 family
(n=50, SM+doc2): legs 1111 are shared by 9 true drops AND 10
allow_drop=True floors (blk207/228/247/251/257/261/262/278/280/283;
4 more legs-1111 floors are centered with allow_drop=False and are
correctly floored). The vmod leg is fully interleaved — drops at
vmod_eng 0.007/0.037/0.041/0.049/0.050, floors at
0.009/0.024/0.028/0.031/0.039/0.053/0.054/0.057/0.058 — **no
threshold shift on any leg separates drops from floors**. The desc
gate is NOT the failing leg (desc_mod 0.098 sits inside (0.05,0.10)),
so the task's conditional desc_mod [0.04,0.06] tabulation does not
apply; there is no gate to widen. **Negative result — STOP, do not
widen a gate on a fitted margin.**

## 5. Step 4 — probes still awaiting Word runs

- jc=both: `python3 r64b_readout.py` → "Word PDF not found:
  /home/hatch/workspace/r64-scratch/probe64both-word.pdf / No Word
  run has been done yet", exit 2. No matrix verdict M1–M8, no
  per-space stretch. Still awaits its Word run via a separate
  coordinator with the user's fresh plain-words confirmation.
- probe51ceil: no `probe51ceil-word.pdf` anywhere in the workspace
  (workspace-wide find returns nothing). Still awaits its Word run;
  no verdict against `probe51ceil-decision-matrix.json`.

## 6. Implementation — none (measurement-only)

No engine file was changed (`git status --short -- crates/` clean).
No §29 test (no fix), no `cargo fmt`/`clippy`/`test` run needed for
an unmodified tree, no release build — nothing ships, so the on-disk
release binary remains the true r68 binary (md5
`a42bdec44c1e0a1a90f9dad537e2a7d8`, verified unchanged).

**SSIM: unchanged by construction.** No engine change and no new
render was made this round — all measurements reuse the r68 dump
renders already proven byte-identical to the r68 release renders
(SM `8a88b649…` 100 pp, doc2 `5d03d508…` 105 pp, POM `1b424195…`
48 pp). Overall SSIM stands at **0.9822 @150 dpi / 0.9829 @300 dpi**,
mean; min 0.9632 (p91); SM 100 pp; 0 pages regressed; 0 new drift.
Target pages unchanged: p91 0.9632, p87 0.9735, p88 0.9740, p89
0.9756, p12 0.9723, p78 0.9848, p95 0.9809 (@150 dpi).

## 7. Doc2 re-measurement (carried from r68 — no re-render)

No engine change, so no re-render was run: **105 pp** (Word 107),
md5 `5d03d5086fc90c20c0cb377ca5b1c8e0`, pagination accounting
unchanged from R67/R68 (CLOSED EXACTLY, −2 = front matter −2: tbl42
spill +1, tbl44 second page +1; pre-Likert 0; Likert 0 — all 4 Likert
tables match Word's shape exactly; post-Likert 0). POM unchanged:
48 pp, md5 `1b424195…`.

## 8. Root causes per page (corrected for p95)

- p91 (0.9632) — item-cell first lines (Tables 11/12) + paren-font
  residual (Word Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — no
  layout fix). Unchanged.
- p87 (0.9735) / p88 (0.9740) / p89 (0.9756) — the 6 dropped line-2s;
  CLOSED as a fixable item in R68 (conjunction refuted on the error
  target). Unchanged.
- p12 (0.9723) — dec=+1 CEILs; blk35 unreachable; CLOSED in R68.
  Unchanged.
- p78 (0.9848) — blk191 inseparable R1 FP (also the single floor
  line inside the 30.592 family, §3.2). Unchanged.
- p95 (0.9809) — **CORRECTED: not blk272.** blk272 is dropped
  exactly by the r68 engine (phase-scale error 0; residual 0.03 pt
  δ). The p95 cost is the blk278 + blk280 over-drops (engine −0.08
  vs Word on each, phase-scale error −1) plus δ scatter on the
  dropped lines. The vmod leg cannot separate the over-drops from
  the true drops (fully interleaved in the 20.970 family).

## 9. What remains / next step

- The carve-out and the 30.592 lead are both still banked, now with
  exact-input decision tables: carve-out 12/0 on the error target
  but bracketed + rounding-unstable; lead 10/0 but mechanism-less.
  Either needs a parent judgment call to adopt despite its
  incoherence — neither ships on this round's evidence.
- The p95 root-cause record is corrected (blk272 → blk278/280
  over-drops). The over-drop problem is the vmod leg's interleaving
  in the 20.970 family (R1 TP 51 / FP 9 shape, unchanged) — no
  threshold shift exists on current features.
- doc2's whole remaining gap is still the front matter (tbl42 spill
  +1, tbl44 second page +1), both needing the jc=both wrap mechanism
  — the probe still awaits its Word run via a separate coordinator
  with the user's fresh plain-words confirmation. Same for
  probe51ceil.
- Banked, unchanged: R59 refined LTR candidate (684/869), R59 V2b,
  (both/either) ceiling rule, corrected DROP band T=0.066, G5
  ceiling, v3.1 per-line rule (line-2 conjunction REFUTED on the
  error target — do not re-try), LTR FULL RULE, the rejected
  chain-fit formulation for `defer_kept`, the (lines_above==1 AND
  bold AND pitch 39.902) triple, and now: the exact-window
  carve-out (7 rows, not 14 — the banked population was a rounding
  artifact) and the 30.592 lead (re-verified, mechanism hunt
  exhausted on the five new features).

## 10. Host incident

None. Fonts verified present at round start and end (SA 2, Carlito
4, TNR 4, Arial 4 — no reinstall needed, no contaminated render).
PyMuPDF + scikit-image 0.26.0 present (import verified). VM never
touched (`pgrep qemu` empty at start and end). All six reference
md5s unchanged at round end (SM docx 99c2d9b9…, SM Word PDF
bc2d013b…, doc2 docx 50d2bb09…, doc2 Word PDF fad9e569…, POM docx
e7a5bbfa…, POM Word PDF 9b034af0…). Release binary still r68
(`a42bdec44c1e0a1a90f9dad537e2a7d8`).

## Scratch

`~/workspace/r69-scratch/` (NOT committed, per §35): `r69a_carve.py`
(+ `r69a.out`, `cells69.json` — per-cell first-line table for all
three documents from the r68 dumps), `r69b_lead.py` (+ `r69b.out`,
`lead69.json`), `r69c_blk272.py` (+ `r69c.out`, `blk272_69.json`).
