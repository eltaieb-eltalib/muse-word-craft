# Round 56: probe51ceil decision matrix; narrow unblock for the 3 drop-band-blocked R1 misses; cross-link LTR 2.x.1 with SM/doc2 +1 CEILs — ENGINE STAYS r62 (measurement-only)

**Verdict: measurement-only round. No engine change, no variant built, no
build run, no SSIM re-measurement needed (no engine file touched — all SSIM
numbers are the r48 r62 baselines by construction).** All three steps end
without a shippable fix:

1. **probe51ceil decision matrix — written BEFORE the Word run exists.**
   The full matrix (6 cells × 4 outcomes: DROP / FLOOR / CEIL / SPLIT, each
   with its structural-vs-artefact verdict, R54-lead implication and
   DROP-gate implication, plus the low-zone discriminator and 7 aggregate
   patterns) is recorded in the JSON manifest
   `~/workspace/r51-scratch/probe51ceil-decision-matrix.json` next to the
   readout script, so the Word run's verdict is a lookup, not a re-analysis.
   The matrix is summarised in §1 below. Two groundings sharpen it: the 23
   R54-lead TP rows span ALL THREE vmod zones (v02 low 8 / mid 9 / high 6),
   so the lead as stated is vmod-independent on the 612 — a mid- or
   high-zone FLOOR in the probe contradicts that independence in cells; and
   the 2 non-step-ups in the 30.592 family are blk191 (D) and blk192 (C),
   both multi-line, so within the family single-line ⟺ step-up (23/23).
2. **Narrow unblock for the 3 drop-band-blocked misses — NO candidate is
   clean.** (a) pitch 30.592 fires on 0 rows (there is NO 30.592 row at all
   in the 88 in-band both-pass rows: pitch mix is 39.785 × 76, 20.970 × 12).
   (b) single-line catches 2/3 at FP_D 17 (612 errors 49 → 64 by the R55
   count). (c) vmod02 ∈ (0.03, 0.06) is VACUOUS — both-legs-pass implies
   v02 > 0.066, so it fires on 0 rows; the data-driven threshold scan's
   best split catches 3/3 at FP 51 (v02 ≤ 0.1072) / FP 72 (ph > 0.0766).
   (d) bold catches 1/3 at FP_D 3. No conjunction is clean either. The drop
   band stays load-bearing; nothing ships.
3. **Cross-link LTR 2.x.1 ↔ SM/doc2 +1 CEILs — NOT one family, refuted three
   independent ways.** The common coordinate is exact: `dec ==
   round((Word_first − floor_phase(v)) / 0.12)` with 0 mismatches on all 313
   POM rows and all 275 SM rows with woff0 — so `dec` IS Word−floor in grid
   steps in both tables. In that coordinate the 2.x.1 rows are dec −1 (6/7)
   and −2 (1/7) — Word sits BELOW the floor — while SM +1 CEILs are dec +1
   — Word sits ABOVE the floor. Opposite signs, same magnitude (~1 step).
   (b) gap/2 predicts exactly ZERO for all 148 +1 CEILs: every one has
   first-run (ascii, cs) = (Simplified Arabic, Simplified Arabic), SA hhea
   gap = 0 — and gap/2 would move Word DOWN, the wrong direction for a CEIL
   anyway. (c) The 2.x.1 rows fail the R54 lead's pitch leg: single-line 7/7
   ✓, bold 7/7 ✓, pitch_mod 0.0334 — 0/7 > 0.10; the lead applied to POM
   fires on 0 rows. The shared shape is only "a ~1-grid-step anomaly on
   single-line bold paragraphs in a 1.15×-inherited family" — a resemblance,
   not a mechanism.

No host incident this round: fonts verified present before measuring
(Simplified Arabic 2, Carlito 4, Times New Roman 4, Arial 4); PyMuPDF +
scikit-image present (no re-render was needed); VM confirmed DOWN (`pgrep
qemu` empty) and never booted; no build was run (none needed); `git status
-- crates/` empty at round end.

## 1. probe51ceil decision matrix (`r56a_matrix.py` → `probe51ceil-decision-matrix.json`)

Probe facts (all re-verified this round): `probe51ceil.docx` md5
`476f6ec18ad716801f3e696f30aed4cc`; 6 pages A-low (p1), A-mid (p2), A-high
(p3), B-low (p4), B-mid (p5), B-high (p6). Structure A (thesis-like):
tblLayout=fixed + cantSplit + tblHeader (row 0) + keepNext. Structure B
(probe-like): autofit + none. All cells: vAlign=center, Simplified Arabic
11, pitch 18.235 (pitch_mod 0.115), 1-line paras, justified, trHeight
atLeast 420 twips (21.00 pt) so both rows share one vmod; all tables in band
1 (y < 251.1), phase = 0.02, vmod_ph == vmod_02. WC predictions (from
`fixes-round51/probe51-wc-predictions.json`): low vmod 0.016 → DROP (placed
112.70/133.70 = floor − 0.12); mid vmod 0.056 → FLOOR (112.58/133.58);
high vmod 0.106 → FLOOR (112.58/133.58). The readout
(`r51k_ceil_readout.py`) classifies each cell ABSOLUTELY against the
phase-grid floor (floor = v − vmod): CEIL = Word ≈ floor + 0.12, FLOOR =
Word ≈ floor, DROP = Word ≈ floor − 0.12. A low-zone FLOOR reads d = +0.12
vs WC (WC drops there) but is a FLOOR absolutely, NOT a CEIL — the matrix
is written on absolute outcomes only.

**Scoping caveat (recorded in the manifest):** the probe tests CELLS; the
R54 lead is about BODY paragraphs. A cell CEIL proves the (single-line +
pitch_mod > 0.10) shape produces CEILs in Word outside the 30.592 family
(structural evidence for the SHAPE), but the BODY-paragraph application
still needs a body probe before the lead ships for body text. Conversely a
cell non-CEIL shows the shape produces nothing outside the family IN CELLS;
the lead as a body rule would remain unproven (artefact-or-body-only), not
disproven outright.

### 1.1 Per-cell verdicts (condensed; the manifest carries the full text)

| cell (WC) | Word outcome | Structural verdict | R54 lead | DROP gate |
|---|---|---|---|---|
| A-low / B-low (DROP) | DROP | Gate confirmed at vmod 0.016; no over-fire here | Neutral-to-negative: shape does not ceil in cells at low vmod | Gate CORRECT; thesis over-fire must come from elsewhere |
| A-low / B-low (DROP) | FLOOR | No ceil (FLOOR ≠ CEIL) | Neutral: shape produces no CEIL here | **OVER-FIRE confirmed** at 0.016 — see §1.2 discriminator |
| A-low / B-low (DROP) | CEIL | **CONFIRMS ceil as STRUCTURAL** (floor + 0.12, d = +0.24 vs WC, outside 30.592, SA11, cells) | Shape generalises; A-only → structure-gated, body application still unproven; B-only → REFUTES lead for thesis body step-ups | Gate doubly wrong (predicts DROP where Word CEILs); needs a CEIL branch |
| A-mid / B-mid (FLOOR) | FLOOR | No ceil at mid vmod; consistent with U-shape if low/high ceil | **CONTRADICTS lead's vmod-independence in cells** — lead TPs include 9 mid-vmod step-ups; lead as stated is WRONG in general, needs a zone condition | Neutral (gate does not fire at 0.056) |
| A-mid / B-mid (FLOOR) | CEIL | **STRONGEST structural confirmation** — ceil follows the pitch shape regardless of vmod, NOT zone-gated | Confirms lead as vmod-independent pitch rule (in cells) | Neutral |
| A-mid / B-mid (FLOOR) | DROP | ANOMALY (vmod 0.056 > 0.044 edge) — vmod landscape not understood | No direct implication, but lead's zone assumptions unsafe | Gate edge wrong in the OTHER direction (too low) |
| A-high / B-high (FLOOR) | FLOOR | High lobe does NOT reproduce; Round-50 high-lobe CEILs were probe-context artefacts | **CONTRADICTS lead's vmod-independence in cells** — lead TPs include 6 high-vmod step-ups; ceil (if real) is low-only in cells | Neutral |
| A-high / B-high (FLOOR) | CEIL | U-shape high lobe reproduced — ceil is ZONE-driven, not structure-driven (if both structures) | Supports lead's high-vmod TPs but pitch shape alone INSUFFICIENT — needs a zone condition | Neutral |
| A-high / B-high (FLOOR) | DROP | ANOMALY (vmod 0.106, far above edge) | As mid DROP | As mid DROP |
| any cell | SPLIT (rows disagree) | INCONCLUSIVE — on A pages implicates tblHeader (row 0 only); on B pages (identical rows) an unmodelled variable | INCONCLUSIVE | INCONCLUSIVE |

### 1.2 Low-zone discriminator: gate threshold wrong vs cell structure wrong

The phase-scale cell DROP gate over-fires at vmod_ph 0.01–0.02 (R52: no
clean gate, best T=0.02 → 67 errors). Two competing explanations:
(E1) gate threshold wrong — the gate fires at vmod 0.016 but Word's true
drop edge is lower (or its pitch_mod condition is wrong),
structure-independent; (E2) cell structure wrong — the gate is right for one
structure but the cells' structure changes Word's drop behaviour.

- **FLOOR on BOTH A-low and B-low → E1 wins** (threshold wrong): the
  over-fire is structure-independent. Fix direction: move the gate's vmod
  edge below 0.016 (or re-fit its pitch_mod condition); do NOT condition
  the gate on structure.
- **FLOOR on exactly one of A-low / B-low → E2 wins** (structure wrong):
  the gate is right for the structure that DROPs and wrong for the structure
  that FLOORs. Fix direction: condition the cell DROP gate on structure
  (fixed/cantSplit/tblHeader/keepNext). Which structure floors determines
  the sign of the condition.
- **DROP on BOTH → neither:** no over-fire at vmod 0.016 in this probe —
  the gate is right here, and the thesis over-fire must come from elsewhere
  (thesis cells' pitch_mod/asc/desc mods, the body-vs-cell distinction, or
  a vmod sub-range below 0.016). The gate stands; the over-fire hunt moves
  to those differences.
- **CEIL on either low cell → neither E1 nor E2 as stated:** a CEIL means
  the gate is not merely over-firing — Word goes the OTHER way. The
  DROP-gate framing itself is incomplete; a CEIL branch is needed.

### 1.3 Aggregate patterns (lookup keys)

- CEIL on A at all zones, FLOOR on B → structure causes the CEIL; the
  lead's BODY application is then UNPROVEN (body paragraphs have no table
  structure) — the ceil is a table-structure phenomenon, not a body rule.
- CEIL on low+high, FLOOR on mid, both structures → zone causes the CEIL
  (U-shape reproduced, structure-independent); the lead needs a zone
  condition.
- CEIL on mid cells (either structure) → strongest structural confirmation
  (vmod-independent, follows the pitch shape).
- CEIL everywhere → the shape ceils unconditionally in cells; the lead
  generalises as a pitch rule (modulo cell-vs-body); the U-shape and the
  DROP gate are both wrong.
- **NO CEIL in any of the 12 cells → ARTEFACT verdict:** the shape produces
  no CEIL outside the 30.592 family in cells. The lead stays a
  fitted-threshold artefact (or body-only, untestable by this probe) and
  must NOT ship on the threshold alone.
- FLOOR on both low cells + FLOOR on both mid/high cells → WC is right
  everywhere except the low-zone over-fire (if the low cells floor): the
  ONLY defect in the probe is the DROP gate's vmod edge.
- Any DROP at mid or high → anomaly; re-fit the cell DROP gate before
  drawing any ceil verdict from the affected cells.

### 1.4 Grounding: the lead's vmod distribution (`r56a_lead_vmod.out`)

The 23 lead-TP rows (single-line + pitch 30.592; cohorts A 13, B 10, C/D/E
0) span all three zones — v02: low (<0.032) 8, mid (0.032–0.082) 9, high
(>0.082) 6; ph: low 10, mid 9, high 4. The 2 non-step-ups in the 30.592
family are blk191 (D, multi-line, v02 0.072, ph 0.042) and blk192 (C,
multi-line, v02 0.028, ph 0.098) — the minimal pair itself. So within the
family, single-line ⟺ step-up (23/23), which is why the lead is 0-FP — and
why a mid/high-zone FLOOR in the probe contradicts the lead's
vmod-independence in cells rather than merely weakening it. (All 35 A+B
step-ups: v02 low 12, mid 15, high 8.)

## 2. Narrow unblock for the 3 drop-band-blocked R1 misses (`r56b_unblock.py` → `r56b.out`)

R1 recomputed from `r55a_joint.json` matches the stored `r1` field on all
612 rows (0 mismatches), so the tests run on verified ground. The 3 misses
(both legs pass, in-band, R1 → 0, truth +1): SM blk259 (p92, pitch 20.970,
v02 0.1072, ph 0.0772, single-line, bold), D2 blk394 (p103, pitch 39.785,
v02 0.0769, ph 0.1169, multi-line, not bold), D2 blk425 (p106, pitch
39.785, v02 0.0788, ph 0.1188, single-line, not bold). In-band both-pass
population: 88 rows (D 82 floors, E 3 drops, B 3 misses). A full unblock
would flip all 88 to +1 (TP 3, FP_D 82, FP_E 3).

Confusion matrices per candidate (unblock fires ONLY where R1 currently
returns 0, i.e. in-band both-legs-pass, plus the stated condition; TP = of
the 3 B misses flipped to +1; FP_D = of the 82 D floors flipped; FP_E = of
the 3 E drops flipped — each FP_E is a 1-step error becoming a 2-step
error). Baseline: R55's error count 49 (FP 29 = r1=+1 on D/E, + missed A+B
20 = r1=0 on dec +1/+2). Exact-equality mismatches are 99 (the extra 50
are 23 missed drops (E predicted 0), 15 A-rows predicted +1 (under by one
step), and 12 D-rows predicted −1) — both framings agree on every
candidate's delta, so the R55 count is used below.

| candidate | fires | TP /3 | FP_D | FP_E | 612 errors (R55 count) |
|---|---|---|---|---|---|
| (a) pitch == 30.592 | 0 | 0 | 0 | 0 | 49 → 49 (vacuous) |
| (b) single_line_para | 19 | 2 | 17 | 0 | 49 → 64 |
| (c-literal) v02 ∈ (0.03, 0.06) [DROP band upper half] | 0 | 0 | 0 | 0 | 49 → 49 (vacuous) |
| (c-literal-lo) v02 ∈ (0.00, 0.03) [DROP band lower half] | 0 | 0 | 0 | 0 | 49 → 49 (vacuous) |
| (d) bold_ex | 4 | 1 | 3 | 0 | 49 → 51 |
| (d2) first_bold | 4 | 1 | 3 | 0 | 49 → 51 |
| (b) AND (d) single AND bold | 3 | 1 | 2 | 0 | 49 → 50 |
| (b) AND NOT (d) single AND NOT bold | 16 | 1 | 15 | 0 | 49 → 63 |
| (a) AND (b) pitch 30.592 AND single | 0 | 0 | 0 | 0 | 49 → 49 (vacuous) |

Why (a) and (c) are vacuous, not merely weak:

- (a): there is NO 30.592 row at all in the in-band both-pass set — pitch
  mix is 39.785 × 76, 20.970 × 12. The R54 lead family never enters the
  drop band with both legs passing. The 3 misses are 20.970 / 39.785 /
  39.785, so the lead family cannot unblock them by construction.
- (c): both-legs-pass implies v02 > 0.066 by definition, so v02 ∈
  (0.03, 0.06) — the DROP band's upper half — fires on zero both-pass
  rows. The candidate as stated cannot unblock anything; it is not a
  near-miss, it is a category error in the task's phrasing (the DROP band
  is the region where the legs FAIL, v02 < T; the both-pass rows sit
  above it). The data-driven replacement — a threshold scan on v02 and ph
  over the 88 rows — finds no clean split either: best v02 split
  (≤ 0.1072) catches 3/3 at FP_DE 51; best ph split (> 0.0766) catches 3/3
  at FP_DE 72. The 3 misses sit inside the D floors' ranges on every axis
  (v02: misses 0.0769/0.0788/0.1072 vs D 0.0736–0.1186, median 0.1025; ph:
  0.0772/0.1169/0.1188 vs D 0.0675–0.1177, median 0.0937; vmod:
  0.0770/0.1169/0.1188 vs D 0.0670–0.1180). Note the 3 in-band E drops are
  all identical (v02 = ph = 0.0731; SM blk110, D2 blk166, D2 blk205; all
  pitch 39.785, non-single, non-bold) — and they too sit inside the D
  range, so no v02/ph split separates the E drops from the D floors either.

**No narrow unblock ships.** The best candidate by error count, (d) bold,
still trades 1 TP for 3 FP (49 → 51); (b) single-line, the only candidate
catching 2/3, costs 17 FP_D (49 → 64). The drop band stays load-bearing:
it never fires +1 on a floor (0 in-band FP_D in R1 as shipped), and every
attempt to carve a hole in it for the 3 misses lets floors through. POM is
N/A for this rule: R1 is an RTL body rule and must NOT be applied to LTR
(R48).

## 3. Cross-link LTR 2.x.1 with SM/doc2 +1 CEILs (`r56c_crosslink.py` → `r56c.out`)

### 3.0 The common coordinate is exact

`dec == round((Word_first − floor_phase(v)) / 0.12)` with **0 mismatches**
on all 313 POM rows (origin 83.5) and all 275 SM rows with woff0 (origin
83.6). So `dec` IS Word−floor in grid steps in both tables, and the
cross-document comparison below is on identical ground — not on two
differently-defined dy0s. (Sign conventions, verified not assumed: POM dy0
= v_ex − Word_first; SM dy0 = WC_rendered − Word_first; SM woff0 =
Word_first − v_ex.)

### 3.1 (a) dy0 distributions — same magnitude, opposite direction

| group | dy0 (native convention) | Word − floor (pt) | dec |
|---|---|---|---|
| POM regular body (n=130) | +0.309 med (+0.206..+0.377) | −0.240 med (−0.360..−0.120) | −3: 14, −2: 109, −1: 7 |
| POM bold other (n=74) | +0.050 med (−0.036..+0.124) | +0.000 med (−0.120..+0.120) | −1: 1, 0: 68, +1: 5 |
| POM Heading1 (n=8) | +0.068 med | +0.000 med (0.000..+0.120) | 0: 7, +1: 1 |
| POM TOC bold in-table (n=17) | +0.001 med | +0.001 med (0.000..+0.120) | 0: 9, +1: 8 |
| **POM 2.x.1 bold sa=8 (n=7)** | **+0.195 med (+0.136..+0.247)** | **−0.120 med (−0.240..−0.120)** | **−2: 1, −1: 6** |
| POM option sa=2 (n=64) | +0.409 med (+0.313..+0.504) | −0.360 med (−0.480..−0.240) | −4: 3, −3: 56, −2: 5 |
| POM regular 12pt centered (n=13) | +0.225 med | −0.120 med | −3: 1, −2: 4, −1: 8 |
| SM dec=−1 (n=59) | +0.000 med (WC−Word) | −0.120 (exact) | −1 |
| SM dec=0 (n=146) | +0.000 med | +0.000 (exact) | 0 |
| **SM dec=+1 (n=64)** | **−0.120 med (−0.170..−0.030)** | **+0.120 (exact)** | **+1** |
| SM dec=+2 (n=6) | −0.220 med (−0.320..−0.150) | +0.240 (exact) | +2 |

Rule-deviation in grid steps (deviation of Word from the group's own
baseline rule):

- POM 2.x.1 vs bold rule (dy0 ≈ +0.047 = gap/2 − 0.25): median deviation
  **+0.148 pt = +1.23 steps, Word LOWER than the rule**.
- POM options vs regular rule (dy0 ≈ +0.297 = gap/2 @14pt): median
  deviation +0.112 pt = +0.93 steps, Word LOWER than the rule.
- SM +1 CEIL vs WC floor: deviation **+0.120 pt = +1.00 step, Word
  HIGHER**.
- SM +2 vs WC floor: +0.240 pt = +2.00 steps, Word HIGHER.

In the WC-relative coordinate (Word − WC_rendered; for the 2.x.1 rows
WC_rendered = floor, since pitch_mod 0.033 < 0.06 means no body DROP):
2.x.1 rows are −0.120 (6/7) and −0.240 (1/7) — Word BELOW WC — while SM
+1 CEILs are +0.120 — Word ABOVE WC. **Same magnitude (~1 grid step),
opposite direction.** The 2.x.1 rows are DROP-like in the RTL coordinate
(dec −1), not CEIL-like. The "0.12 vs 0.195 vs 0.24" magnitudes do not
identify one family: 0.195 is a dy0 (v-relative), not a step above a
floor; converted to the common coordinate the 2.x.1 step is −0.120, the
+1 CEIL step is +0.120, the +2 step is +0.240.

Two further notes. (i) SM dec=+1 split: cohort B (misses, n=8) woff0
median +0.083 (range +0.043..+0.119) vs cohort C (caught, n=56) woff0
median +0.024 (+0.003..+0.079) — the misses sit higher above v than the
caught rows, consistent with R55 (B rows have higher v02/ph); no new
separator. (ii) Banked observation, not a claim: POM TOC bold in-table
rows are dec +1 in 8/17 — a +1 CEIL cluster exists in LTR TABLES, while
the 2.x.1 BODY rows are dec −1. The table/body distinction, not the
LTR/RTL distinction, is where LTR +1 CEILs live.

### 3.2 (b) gap/2 on the +1 CEIL fonts — predicts exactly zero

First-run font of every +1 CEIL paragraph (via `r47docx.load_docx`,
first_font/first_fontCs, joined on (doc, block)): **all 148 dec=+1 rows
and all 16 dec=+2 rows have (ascii, cs) = (Simplified Arabic, Simplified
Arabic)**. Rows with a non-zero-gap font in the first run: **0**. The
dec=0 controls are identically all-SA (30.592: 1, 39.902: 78, 26.602: 16).
SA hhea lineGap = 0, so gap/2 = 0.000 pt for every +1 CEIL. The LTR
gap/2 mechanism cannot produce a +0.12 step here — and even if a gap
existed it would move Word DOWN (baseline lower by gap/2), the wrong
direction for a CEIL (Word UP by 0.12). Reference gaps (fontTools,
/2048): TNR 87 (gap/2 @16pt = 0.340), Arial 67 (0.262), SA 0, Carlito 0.
**The gap/2 mechanism does not transfer to the RTL +1 CEILs, on size AND
on direction.**

### 3.3 (c) 2.x.1 rows vs the R54 lead's shape — fails the pitch leg

| lead leg | 2.x.1 rows |
|---|---|
| single-line | 7/7 ✓ |
| bold | 7/7 ✓ |
| pitch_mod > 0.10 | **0/7** — pitch_mod = 0.0334 |

The lead applied to POM fires on **0 rows** (and 0 on the bold-TNR14
1.15× subset). The lead does NOT generalise across LTR/RTL. What IS
shared: pitch_ex 18.513 **is** a 1.15× pitch (TNR14 line height
(1825+443+87)/2048×14 = 16.099; ×1.15 = 18.513) with line_tw None
(inherited default, no explicit line spacing) — the same
"1.15×-inherited" shape as the 30.592 family. But R55 already showed the
spacing condition is strictly worse than the pitch value on the 612, and
the pitch VALUES differ (18.513 vs 30.592, pitch_mod 0.033 vs 0.112), so
no pitch-based gate unifies them. The 2.x.1 rows also differ in sa (8.0
pt vs 0 for the lead family). And the +1 CEILs themselves span 11 pitch
families on SM/doc2 (39.902: 71, 26.602: 16, 30.502: 13, 21.032: 13,
30.592: 11, 53.047: 10, 26.523: 7, 39.785: 2, 20.970: 2, 33.154: 2,
18.398: 1) — the lead's pitch accounts for only 11/148 of them. The
lead was never a general +1 CEIL rule, only a 23/35 subset.

The Word_asc framing, for the record: 2.x.1 median 1883u is regular
(1867u) +16u ≈ +1 step — but the rows ARE bold, and the bold-other norm
is 1905u, so relative to their own group they are −22u ≈ −1.2 steps.
The bold norm (n=74, std 5u) is the correct baseline, not regular; the
"+1 step above regular" reading is a baseline error, and it is the same
error that would make the options (−15u vs regular) look like "−1 step"
while the bold-relative reading puts the 2.x.1 rows at −1.2 steps and the
options at −0.9 steps from their own norms — both Word LOWER than their
group rule, both ≈1 step, both the opposite direction from an RTL +1
CEIL.

### 3.4 Verdict: NOT one family

Three independent refutations: (1) direction — in the common
floor-relative coordinate the 2.x.1 rows are dec −1/−2 (Word below the
floor) while +1 CEILs are dec +1 (Word above it); (2) mechanism — gap/2
predicts 0 for all 148 +1 CEILs and points the wrong way; (3) shape — the
2.x.1 rows fail the lead's pitch leg and the lead fires on 0 POM rows.
What remains shared is only "a ~1-grid-step deviation on single-line bold
paragraphs in a 1.15×-inherited family" — a resemblance, not a mechanism.
**No common-mechanism hypothesis survives; none is proposed.** (The
probe34e Word run — prefix × chapter × sa on TNR 14 bold keepNext
paragraphs — remains the designed test for the 2.x.1 rows themselves;
it tests the LTR anomaly on its own terms, not as a CEIL.)

## 4. Root cause per worst page (updated with Round 56 evidence)

- **p91 (0.9632, worst).** Unchanged. Gap = paren-font residual (Word
  Arial `(` 12.31 pt vs Liberation Sans 10.32 pt — NO layout fix exists) +
  CEIL cells + phase-gate over-fire cells. New this round: the cross-link
  shows all 148 +1 CEILs are all-SA first runs (gap 0) — no gap/2
  mechanism exists for them — and the R54 lead does not generalise to POM;
  p91's CEIL cells are not 30.592-family and the lead would not move p91
  at all.
- **p87/88/89 (0.9735/0.9740/0.9756).** First lines land exactly; the
  481.87–565.75 true-drop block is missed by the fixed gate (r63 caught
  it: +0.005). New this round: the 3 drop-band-blocked misses are NOT on
  these pages (SM blk259 is p92; D2 blk394/425 are pp 103/106), and NO
  narrow unblock of the band is clean (§2) — the band stays load-bearing
  and the gate has no known separator. The low-zone discriminator (§1.2)
  is now the defined test for whether the over-fire is a threshold error
  or a structure error.
- **p12 (0.9723).** dec=+1 CEIL lines blk35/37/38/39. blk35 remains
  unreachable — confirmed again: it is one of the 6 both-fail misses
  (v02 = ph = 0.0373), not band-blocked, so no unblock touches it; the
  39.902 family (3 misses vs 68 C + 78 D + 5 E) has no separating
  predicate.
- **p78 (0.9848).** blk191/192: the pair sits INSIDE the 30.592 family
  and both are multi-line, so the R54 lead correctly excludes them — the
  lead's 0 FP is exactly the pair staying out. The pair remains the
  sharpest proven obstacle to any threshold CEIL branch (R55 §3.5).
- **p95 (0.9809).** blk272 lost true DROP. Unchanged.
- **p7 (0.9782).** TOC cells; the 1 true phase-scale CEIL (tbl25 r21) has
  no separating feature (Round 53 §3.3). Unchanged.
- **p92 (0.9831 @150 / 0.9782 @300).** Not a worst page, but it holds SM
  blk259 — one of the 3 drop-band-blocked misses (§2). No unblock reaches
  it (single-line catches it but costs 17 FP_D; bold catches it but costs
  3 FP_D; pitch 30.592 and the vmod02 band-halves do not fire on it).

## 5. SSIM / page count — unchanged by construction

No engine change was made, no variant was built, no build was run and no
re-render was produced: the on-disk release binary is the Round 53 r62
binary, untouched (`git status -- crates/` empty), and the r62 reference
render stands (md5 `8a88b64936fab55df1294d2c7207666b`, 100 pp). Overall mean
**0.9822 @150 dpi / 0.9829 @300 dpi**, min 0.9632 (p91), median 0.9804;
page count **100 pp**; **0 pages regressed** (no change); drift 0.0000.

| page | SSIM @150 (before → after) | SSIM @300 (before → after) | Δ |
|---|---|---|---|
| p91 | 0.9632 → 0.9632 | 0.9712 → 0.9712 | 0 |
| p87 | 0.9735 → 0.9735 | 0.9659 → 0.9659 | 0 |
| p88 | 0.9740 → 0.9740 | 0.9678 → 0.9678 | 0 |
| p12 | 0.9723 → 0.9723 | 0.9739 → 0.9739 | 0 |
| p78 | 0.9848 → 0.9848 | 0.9837 → 0.9837 | 0 |
| p95 | 0.9809 → 0.9809 | 0.9749 → 0.9749 | 0 |
| p7 | 0.9782 → 0.9782 | 0.9827 → 0.9827 | 0 |
| p92 | 0.9831 → 0.9831 | 0.9782 → 0.9782 | 0 |
| **mean (100 pp)** | **0.9822 → 0.9822** | **0.9829 → 0.9829** | **0** |

## 6. What remains / next step

1. **probe51ceil Word run** (separate coordinator + user's fresh
   plain-words confirmation — NOT this round's scope). The decision matrix
   is now written and the manifest is in place
   (`~/workspace/r51-scratch/probe51ceil-decision-matrix.json`); the run's
   verdict is a lookup via `r51k_ceil_readout.py` + the manifest. The run
   answers four questions (§1): does the (single-line + pitch_mod > 0.10)
   shape ceil outside the 30.592 family; is the ceil zone-gated or
   vmod-independent; is it structure-gated; is the DROP-gate over-fire a
   threshold error or a structure error. **No-CEIL-anywhere is the artefact
   verdict** for the R54 lead; a mid-zone CEIL is its strongest structural
   confirmation.
2. **R54 lead banked, still unshipped** (single-line AND pitch_mod > 0.10):
   this round adds two negatives — it fires on 0 POM rows (no LTR
   generalisation) and its family never enters the drop band with both legs
   passing (no unblock role). It ships only if the probe51ceil Word run
   gives it a mechanism, or if a parent judgment call accepts it as a
   fitted rule despite the missing mechanism — it must not ship silently
   on the threshold alone.
3. **Drop band: no narrow unblock exists** (§2). The band stays
   load-bearing exactly as shipped. The only remaining discriminator for
   the over-fire is the probe51ceil low-zone outcome (§1.2).
4. **LTR 2.x.1 ↔ RTL +1 CEIL cross-link: CLOSED as "not one family"** (§3).
   The common coordinate (`dec` = Word−floor in grid steps) is verified
   exact on both tables (0/313 POM, 0/275 SM mismatches) and is now
   available as a cross-document tool. probe34e remains the designed test
   for the 2.x.1 rows on their own (LTR) terms.
5. Banked observations: POM TOC bold in-table rows are dec +1 in 8/17 — a
   +1 CEIL cluster exists in LTR TABLES while 2.x.1 BODY rows are dec −1;
   the table/body distinction, not LTR/RTL, is where LTR +1 CEILs live.
   Worth a look if a table-CEIL branch is ever proposed — it is not one
   now.
6. Standing open items unchanged: number-cell pitch (Word EXACTLY 18.00
   pt vs WC 15.48); probe34c/n/d and probe34e Word runs (separate
   coordinator); probe34n verdict needs majority ≥7/12; LTR FULL RULE
   banked (259/313, 82.7% Tm-exact, not 0-error); v3.1b banked; the
   2026-12-04 Command Center log-confirmation still outstanding (held per
   the no-report-between-rounds order).

## Appendix: files

- Report: `fixes-round56.md` (this file). Log entry prepended to
  `FIDELITY-LOG.md`.
- Scratch (not committed): `~/workspace/r56-scratch/` —
  `r56a_matrix.py` / `r56a_lead_vmod.out` (decision-matrix generator +
  lead vmod distribution) / `r56b_unblock.py` / `r56b.out` (narrow-unblock
  confusion matrices, threshold scans, R55-vs-exact error reconciliation)
  / `r56c_crosslink.py` / `r56c.out` (common-coordinate verification,
  dy0 distributions, gap/2 font test, lead-shape test).
- Decision-matrix manifest (scratch, next to the readout script, per the
  task): `~/workspace/r51-scratch/probe51ceil-decision-matrix.json` —
  6 cells × 4 outcomes + low-zone discriminator + 7 aggregate patterns +
  verdict lookup; validated (all 6 cells × DROP/FLOOR/CEIL/SPLIT present).
- No engine files changed; no tests added (measurement-only round —
  nothing to §29-test; the §29 rule needs a fix to test); no scratch
  files committed (§35); no push to GitHub (parent handles pushes); this
  round booted nothing and attempted no guest work.
- Reference md5s verified unchanged at round end: SM docx
  `99c2d9b97ebc6b7bc10b082fdbb3badb` (282,659 B); SM Word PDF
  `bc2d013b38c5b3504a7010d0cf948103` (100 pp); doc2 docx
  `50d2bb09274900857530c5032d95f87f`; probe51ceil.docx
  `476f6ec18ad716801f3e696f30aed4cc`; probe34e.docx
  `5f4af89339ea897b12e134a6dbcf8f32`; r62 reference render
  `8a88b64936fab55df1294d2c7207666b` (100 pp).
