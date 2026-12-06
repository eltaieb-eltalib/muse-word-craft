use super::boxes::{BoxInput, BoxLayout, Edges, Joint, frame_float, joined, layout_box, push_para};
use super::cache::has_page_number_fields;
use super::ctx::{Ctx, Joining};
use super::floats::{
    FloatAnchor, LateFloats, ObjFrame, ObjectPlacement, anchor_floats, body_wraps, continued_exclusions, fitting, float_rect, late_floats,
    place_late, place_objects, wrap_area,
};
use super::notes::{DECOR_STORY, NoteBox, para_notes};
use super::page::{PageBuilder, PageFrame, item_bottom};
use super::placed::Placed;
use super::table_flow::table_start_need;
use super::{
    Arc, Block, Counters, Document, HashMap, InlineObject, Level, LineEnd, Page, ParaLayout, Paragraph, Path, Rect, StoryRef, TextDirection,
    ViewMode, outline, para,
};
#[cfg(test)]
use crate::WRAP_RELAYS;
use wordcraft_doc::props::Align;

/// A body paragraph. One after a paragraph whose mark is hidden goes on from that one's last line,
/// as Word shows them, on one line (#3986): see [`Joint`].
pub(crate) fn place_para(ctx: &mut Ctx, pb: &mut PageBuilder, p: &Paragraph, block: usize, body_top: f32) {
    if place_page_text_frame(ctx, pb, p, block) {
        return;
    }
    let joint = pb.joint.take().filter(|j| !pb.web && j.next == block && j.page == pb.pages.len() && j.col == pb.col);
    let mark_hidden = ctx.mark_hidden(p, None);
    // Nothing of it is shown: the place passes on to the paragraph after it.
    if mark_hidden && ctx.text_hidden(p, None) {
        place_para_alone(ctx, pb, p, block, body_top);
        pb.joint = joint.map(|mut j| {
            j.next = block + 1;
            j
        });
        return;
    }
    let goes_on = joint.filter(|_| {
        p.section.is_none()
            && ctx.quiet_marks.binary_search(&block).is_err()
            && ctx.stacked_marks.binary_search(&block).is_err()
            && !ctx.doc.styles.resolve_para(&p.props).page_break_before
            && !ctx.doc.styles.resolve_para(&p.props).bidi
    });
    match goes_on {
        Some(j) => place_para_joined(ctx, pb, p, (block, body_top), j),
        None => place_para_alone(ctx, pb, p, block, body_top),
    }
    if mark_hidden {
        let path = Path::top(block);
        pb.joint = pb.page().and_then(|page| {
            page.items.iter().rev().find_map(|it| match it {
                Placed::Lines { story: StoryRef::Body, path: at, para, l0, l1, x, y, turn: TextDirection::Horizontal, .. } if *at == path => {
                    let room = if *l1 >= para.lines.len() { Rooms::of(ctx, block, para).bottom } else { 0.0 };
                    Joint::after(para, (*l0, *l1), block, (*x, *y), room)
                }
                _ => None,
            })
        });
        if let Some(j) = pb.joint.as_mut() {
            (j.page, j.col) = (pb.pages.len(), pb.col);
        }
    }
}

/// `p` going on from the last line of the paragraph before (`j`): its first line starts at that
/// line's top, beside that paragraph's text, with no space before and its list number counted
/// but not drawn; its space after and line spacing are its own (Word, #3986).
fn place_para_joined(ctx: &mut Ctx, pb: &mut PageBuilder, p: &Paragraph, (block, body_top): (usize, f32), j: Joint) {
    // The copy keeps the paragraph's revision, so the word being typed in it is found and its
    // layouts are reused from one pass to the next: the cache tells them apart by `Joining`.
    let mut q = p.clone();
    q.props.space_before = Some(0.0);
    q.props.space_before_auto = Some(false);
    let outer = ctx.joined.replace(Joining::new(q.rev, 0.0));
    let (gap, areas) = j.fit(ctx, &q, pb.col_w(), None);
    if gap > 0.0 {
        q.props.space_before = Some(gap);
        ctx.joined = Some(Joining::new(q.rev, gap));
    }
    pb.y = j.top;
    pb.prev = None;
    pb.unmark_block();
    pb.excl.extend(areas.iter().cloned());
    place_para_alone(ctx, pb, &q, block, body_top);
    ctx.joined = outer;
    Joint::unfit(&areas, &mut pb.excl);
    // The shared line is at least as tall as the first paragraph's, with its bottom border: what
    // follows starts below it.
    if (pb.pages.len(), pb.col) == (j.page, j.col) {
        pb.y = pb.y.max(j.bottom() + ctx.doc.styles.resolve_para(&q.props).space_after);
    }
}

/// A paragraph going on from the line of the one before (#3986) whose first line moves on to the
/// next column or page no longer shares that line: it is laid out as it is on its own there, its
/// list number drawn and its first-line indent and alignment its own.
fn unjoin(ctx: &mut Ctx, p: &Paragraph) {
    if let Some(j) = ctx.joined.as_mut().filter(|j| j.rev == p.rev) {
        j.shares = false;
    }
}

fn place_page_text_frame(ctx: &mut Ctx, pb: &mut PageBuilder, p: &Paragraph, block: usize) -> bool {
    if pb.web {
        return false;
    }
    let Some(fr) = ctx.doc.styles.resolve_para_in(&p.props, None).frame else { return false };
    if fr.h_anchor != "page" || fr.v_anchor != "page" {
        return false;
    }
    let width = fr.w.unwrap_or_else(|| pb.col_w()).clamp(1.0, 1584.0);
    let label = ctx.next_label(p);
    let pl = ctx.para_labelled(p, width, None, &[], 0.0, label);
    let notes = para_notes(ctx.doc, p, &pl);
    let mut new_notes = Vec::new();
    for line in &pl.lines {
        new_notes.extend(notes_on_line(ctx, pb, line, &notes, &new_notes));
    }
    add_notes(pb, new_notes, &notes, pl.lines.last().map_or(0, |line| line.c1));
    let height = fr.h.map_or(pl.height, |h| if fr.h_exact { h } else { h.max(pl.height) });
    let float = frame_float(&fr);
    let page = PageFrame { sect: pb.sect, margin_top: None, origin: (0.0, 0.0), number: pb.number, mirror: ctx.mirror };
    let rect = float_rect(Some(page), (pb.col_x(), pb.col_w()), pb.y, width, height, &float);
    let path = [block as u32];
    if let Some(page) = pb.page() {
        push_para(&mut page.items, (StoryRef::Body, &path), &pl, (0, pl.lines.len()), (rect.x, rect.y), width, Edges::own(&pl, 0, pl.lines.len()));
    }
    // The body text after the frame wraps around it as its wrap mode says.
    if let Some(area) = wrap_area(rect, &float, None) {
        pb.framed.push(area.0);
        pb.excl.push(area);
    }
    true
}

/// A closing mark before a continuous section takes no room after content. An otherwise empty
/// section starting a new page retains its paragraph line.
fn place_para_alone(ctx: &mut Ctx, pb: &mut PageBuilder, p: &Paragraph, block: usize, body_top: f32) {
    if !pb.web && ctx.quiet_marks.binary_search(&block).is_ok() {
        let follows_section = block.checked_sub(1).and_then(|i| ctx.doc.body.get(i)).and_then(|b| b.as_para()).is_some_and(|p| p.section.is_some());
        let section = pb.sect_idx;
        let own_page = pb.page().is_some_and(|page| page.section == section);
        // Word keeps the line when a new page's section contains only this mark.
        if p.section.is_some()
            && p.objects.is_empty()
            && (ctx.opts.show_hidden || !ctx.doc.styles.resolve_char(p.props.style.as_deref(), &p.mark).hidden)
            && !ctx.has_label(p)
            && (block == 0 || follows_section)
            && pb.at_top()
            && own_page
        {
            place_para_in_flow(ctx, pb, p, block, body_top);
            return;
        }
        // Its (empty) line stays where the text ended, even at the bottom of a full column.
        let (y, prev, bottom, content_bottom, at) = (pb.y, pb.prev.clone(), pb.bottom, pb.content_bottom, (pb.pages.len(), pb.col));
        let drawn = pb.page().map_or(0, |page| page.items.len());
        pb.bottom = f32::MAX / 4.0;
        place_para_in_flow(ctx, pb, p, block, body_top);
        pb.bottom = bottom;
        if (pb.pages.len(), pb.col) == at {
            (pb.y, pb.prev, pb.content_bottom) = (y, prev, content_bottom);
            if let Some(page) = pb.page() {
                strip_mark(page, drawn, true);
            }
        }
        return;
    }
    if !pb.web && ctx.stacked_marks.binary_search(&block).is_ok() {
        // A run of empty continuous-section marks uses each remaining line, but never starts a
        // new page just for a mark; later text starts there instead.
        let (y, prev, bottom, content_bottom, at) = (pb.y, pb.prev.clone(), pb.bottom, pb.content_bottom, (pb.pages.len(), pb.col));
        let drawn = pb.page().map_or(0, |page| page.items.len());
        pb.bottom = f32::MAX / 4.0;
        place_para_in_flow(ctx, pb, p, block, body_top);
        if pb.pages.len() == at.0 {
            pb.bottom = bottom;
        }
        if (pb.pages.len(), pb.col) == at && pb.y > bottom + 0.01 {
            (pb.y, pb.prev, pb.content_bottom) = (bottom.max(y), prev, content_bottom);
            if p.objects.is_empty()
                && let Some(page) = pb.page()
            {
                strip_mark(page, drawn, false);
            }
        }
        return;
    }
    place_para_in_flow(ctx, pb, p, block, body_top);
}

/// Remove the list label from a mark's lines; optionally keep its other drawing items.
fn strip_mark(page: &mut Page, drawn: usize, keep_others: bool) {
    let tail = page.items.split_off(drawn.min(page.items.len()));
    page.items.extend(tail.into_iter().filter_map(|item| match item {
        Placed::Lines { story, path, para, l0, l1, x, y, turn, baseline_shift } if para.label.is_some() => {
            let mut bare = (*para).clone();
            bare.label = None;
            Some(Placed::Lines { story, path, para: Arc::new(bare), l0, l1, x, y, turn, baseline_shift })
        }
        Placed::Lines { story, .. } if story == DECOR_STORY && !keep_others => None,
        line @ Placed::Lines { .. } => Some(line),
        other => keep_others.then_some(other),
    }));
}

/// How many times one body paragraph is laid out again for the page numbers of the later pages
/// it runs onto (#1352).
const MAX_PAGE_RELAYS: usize = 64;

/// Run `f`, a layout of a paragraph again, with the automatic equation numbers it counted from
/// (`eq_start`) the first time, and leave the count where it was: laying it out again doesn't
/// count its numbered equations twice.
pub(crate) fn again<T>(ctx: &mut Ctx, eq_start: u32, f: impl FnOnce(&mut Ctx) -> T) -> T {
    let now = std::mem::replace(&mut ctx.eq_count, eq_start);
    let out = f(ctx);
    ctx.eq_count = now;
    out
}

/// How many times one body paragraph's lines are broken again for the wrap areas of the later
/// columns and pages it runs onto (#1374).
const MAX_WRAP_RELAYS: usize = 64;

/// Run `f` with `map` as the field context's page map (`FieldCtx::page_from`), then take it back.
fn with_page_map<T>(ctx: &mut Ctx, map: &mut Vec<(usize, u32)>, f: impl FnOnce(&mut Ctx) -> T) -> T {
    ctx.fields.page_from = std::mem::take(map);
    let out = f(ctx);
    *map = std::mem::take(&mut ctx.fields.page_from);
    out
}

/// The room for a paragraph's top and bottom borders; those of a group joined in one box are
/// drawn by its first and last paragraph.
#[derive(Clone, Copy)]
struct Rooms {
    /// Joined to the paragraph above, and to the one below.
    above: bool,
    below: bool,
    top: f32,
    bottom: f32,
}

impl Rooms {
    fn of(ctx: &Ctx, block: usize, pl: &ParaLayout) -> Self {
        let above = joined(ctx.doc, &ctx.doc.body, block, block.checked_sub(1), None);
        let below = joined(ctx.doc, &ctx.doc.body, block, Some(block + 1), None);
        let own = Edges::own(pl, 0, pl.lines.len()).sharing(pl);
        Rooms { above, below, top: if above { 0.0 } else { own.top }, bottom: if below { 0.0 } else { own.bottom } }
    }
}

/// The lines of a paragraph that go on one page, and what goes with them.
struct Fit {
    /// The end of the lines (exclusive).
    l1: usize,
    /// How the last line ends, if it forces a break.
    forced: Option<LineEnd>,
    /// A page break followed only by the paragraph mark: the mark's (empty) line stays on this
    /// page with the break, so nothing of the paragraph goes to the next page (Word).
    mark_with_break: bool,
    /// The footnotes referenced on those lines.
    notes: Vec<NoteBox>,
}

/// A body paragraph being placed: its layout and what it was laid out for, which change as it is
/// laid out again for the columns and pages it runs onto.
/// Word 2013 lays a paragraph's baselines on a 1/600-inch (0.12 pt) grid (round 28):
/// consecutive baselines differ by multiples of 0.12 pt, and the grid's phase is 0.02 pt,
/// so baselines sit at 0.02 + k * 0.12. The pitch quantization
/// (`Breaker::quantize_line_grid`) quantizes a paragraph's baselines relative to its first
/// baseline, so unless that first baseline is itself on the grid the whole paragraph sits a
/// constant offset above Word's — which is why the quantization alone regressed (round 29,
/// build A: 33 pages worse, mean 0.9789 -> 0.9778).
const LINE_GRID: f32 = 0.12;
/// Phase of Word's baseline grid: baselines sit at 0.02 + k * 0.12 (round 28, probe28c).
const GRID_PHASE: f32 = 0.02;

/// Whether a line's first baseline drops one grid step below the floor (round 28,
/// re-derived from 24 probe points with 0 mismatches): the pitch's remainder is large while
/// the ascent and descent remainders sit in narrow bands. Round 29 build C adds the
/// grid-phase gate: the drop only fires when the baseline sits in the LOWER half of its
/// grid cell (`vmod < 0.06`). The thesis proved the metric-only rule over-fires — p47,
/// p45, p22 and p28 all satisfy the metric bands but Word takes the floor there (their
/// baselines sit at vmod 0.09–0.11), while p72, p66 and p50 drop at vmod 0.00–0.02 and the
/// probe drops at 0.020 and 0.050. The 0.06 threshold is the cell midpoint, inside the
/// observed gap (0.050, 0.090); it is a fit to that gap, not a derived law.
///
/// Round 31 widens the bands to include 11 pt lines: an 11 pt body line (pitch 20.970,
/// ascent 12.977, descent 5.258 — the Simplified Arabic 11 pt metrics, reached when a
/// run sets `w:sz` but no `w:szCs`, so the size falls back to the Normal style's 11 pt)
/// has ascent remainder 0.017 and descent remainder 0.098, just outside the old bands,
/// yet Word drops it (thesis p91, paragraph 698: WC 251.329, floor 251.30, Word 251.21).
/// The widened edges sit in observed gaps: the ascent lower edge 0.01 is below the 11 pt
/// 0.017 and above nothing in the data (no measured remainder falls in (0, 0.017)); the
/// descent upper edge 0.10 is above the 11 pt 0.098 and below the next value, 0.105 (a
/// 36 pt line whose ascent remainder 0.109 is outside the band anyway). The descent
/// lower edge stays at 0.05: a Bold 16 line (descent 7.727, remainder 0.047) sits just
/// below it and Word takes the floor there (thesis p12/p15, WC 90.875, floor 90.86,
/// Word 90.86) — widening the lower edge would drop those ~45 bold chunks. The
/// probe28c fit is unchanged (22/24; the two misses are the UPPER cases, which no
/// floor/drop rule handles).
pub(crate) fn first_baseline_drops(pitch: f32, asc: f32, desc: f32, vmod: f32) -> bool {
    let m = |v: f32| v.rem_euclid(LINE_GRID);
    m(pitch) > 0.06 && (0.01..0.08).contains(&m(asc)) && (0.05..0.10).contains(&m(desc)) && vmod < LINE_GRID / 2.0
}

/// Round 40 (a): the grid phase as a function of the chunk's absolute first-baseline
/// height (round 39: the phase model SOLVED). Word's jumps fire at FIXED ABSOLUTE
/// HEIGHTS — origin 83.5 pt, period 167.5 pt, jump sizes cycling +0.03/+0.02/+0.03
/// at y = 251.00, 418.53, 586.05 (then repeating every 167.5 pt) — not per-page
/// from the first baseline, which resets the accumulation on pages whose first
/// line sits far down the page (divider p24, chart pages p83–85). Chunk-first-line
/// phase 269/269 correct on the thesis; jump positions pinned in
/// (250.70, 251.21], (418.49, 419.23], (585.91, 586.30]. The comparison is strict
/// (`>`): a baseline exactly on a jump position has not yet jumped — the same
/// convention as the Python `phi_at` that measured it (round 39 `verify.py`).
/// The result is rounded to 2 decimals, as there: the phase takes only the values
/// 0.02, 0.05, 0.07, 0.10, 0.13, ...
pub(crate) fn grid_phase(v: f32) -> f64 {
    const ORIGIN: f64 = 83.5;
    const PERIOD: f64 = 167.5;
    const SIZES: [f64; 3] = [0.03, 0.02, 0.03];
    let v64 = f64::from(v);
    let mut jump = 0.0;
    let mut m = 1usize;
    while (v64 - ORIGIN) - jump > m as f64 * PERIOD {
        jump += SIZES[(m - 1) % 3];
        m += 1;
    }
    ((0.02 + jump) * 100.0).round() / 100.0
}

/// The paragraph's first run holding text (round 40 (d)): runs with no `w:t`
/// (empty, or only a tab, break or object marker) are skipped; a run of only
/// spaces counts — it is a `w:t` run. Both `first_run_bold` and
/// `first_run_size` read this same run.
fn first_text_run(p: &Paragraph) -> Option<&wordcraft_doc::Run> {
    let mut off = 0usize;
    for r in &p.runs {
        let text = p.text.get(off..off.saturating_add(r.len)).unwrap_or("");
        off = off.saturating_add(r.len);
        if text.is_empty() || text.chars().all(|c| matches!(c, '\t' | '\n' | '\u{000C}' | '\u{000E}' | '\u{FFFC}' | '\u{00AD}' | '\u{2011}')) {
            continue;
        }
        return Some(r);
    }
    None
}

/// Whether the paragraph's first run with text is bold, read from the document
/// runs exactly as the measured R1 rule reads it from the docx: the first run
/// with a non-empty `w:t`, its `w:b` if present else its `w:bCs` (`w:b` present
/// and off wins over `w:bCs`). Runs holding only a tab, break or object marker
/// carry no `w:t` and are skipped; a run of only spaces counts — it is a `w:t`
/// run. This is the R1 input, not the first laid-out cluster's script-resolved
/// bold (see the emit site).
pub(crate) fn first_run_bold(p: &Paragraph) -> bool {
    first_text_run(p).and_then(|r| r.props.bold.or(r.props.bold_cs)).unwrap_or(false)
}

/// The paragraph's first run with text's direct size in points, if it carries
/// one (round 41 (g)): the same first run `first_run_bold` reads, its `w:sz`
/// with no style fallback — the measured rule reads only the direct `w:sz`.
/// `None` when the run carries no direct size; the R1 size cap treats that
/// as "unknown, do not exclude".
pub(crate) fn first_run_size(p: &Paragraph) -> Option<f32> {
    first_text_run(p).and_then(|r| r.props.size)
}

/// Context inputs to [`chunk_baseline_shift`] beyond the line itself: what the
/// chunk's paragraph and its place on the page contribute to the grid decision
/// (round 40 (b) R1, round 41 gates). Bundled so the function stays under the
/// clippy argument-count lint as the gates accumulate; further fields join it
/// with the gates that read them. All fields default to the "no rule fires"
/// value, so tests pin only the inputs they exercise.
#[derive(Clone, Copy, Default)]
pub(crate) struct ShiftInputs {
    /// Whether the paragraph's first run is bold (R1 ceiling rule).
    pub bold_first: bool,
    /// Lines already placed above this chunk on the page (R1, Group-B gate).
    pub lines_above: usize,
    /// Whether a table sits above this chunk on the page (Group-B gate).
    pub table_above: bool,
    /// The paragraph's first run's size in points, when it carries a direct
    /// `w:sz` (R1 size cap). `None` leaves the ceiling rule as measured.
    pub first_size_pt: Option<f32>,
}

/// The render-time baseline shift that puts a chunk's first baseline on Word's grid: the
/// floor grid point below it, one step lower when it drops, one step higher when it
/// ceilings. `v` is the chunk's first baseline in absolute (page) coordinates;
/// `pitch`, `asc` and `desc` are that line's height and text ascent/descent.
/// `allow_drop` is false for a centered paragraph that Word floors (round 32).
/// `inputs` carries the paragraph/page context (`bold_first`, `lines_above` —
/// see [`ShiftInputs`]). The shift is the same for every
/// chunk of one paragraph (all its lines share the first baseline's grid offset),
/// so the pitch chain stays intact across pages — which is why the snap must be
/// per-placement, not a change to the shared `ParaLayout` (that would move lines
/// already placed on the previous page).
///
/// Round 40 (a): the grid phase is `grid_phase(v)` — the phase at the chunk's absolute
/// height — not the constant 0.02. The floor, and the `vmod` the DROP rule reads, are
/// both computed at that phase.
///
/// Round 40 (b): R1 (rounds 38–39) — a bold chunk ceilings when its remainder is
/// large and it sits past the first jump or near the top of the page: ceiling ⟺
/// bold AND vmod > 0.0325 AND (φ > 0.035 OR lines_above ≤ 1). Measured TP 51,
/// FP 9, FN 13 at the solved phase; clean inside bold pitch 39.902 (φ ≥ 0.05:
/// vmod > 0.033, 0 errors; φ = 0.02: + lines ≤ 1, 0 errors). When the DROP rule
/// and R1 fire together the target is the floor (the measured pipeline's
/// conflict rule; no thesis chunk hits it — a dropping chunk's descent remainder
/// sits in (0.05, 0.10) while a bold chunk's is 0.047).
///
/// Round 32 tried an UPPER branch (leave the baseline at its natural position when
/// `vmod > 0.10` and the paragraph's advance is nearly a multiple of the grid): it was
/// reverted. It missed its design target — the thesis Table 7 title (vmod 0.117,
/// pitch 21.032, space after 4 pt, advance remainder 0.072) stays natural in Word but
/// the rule floored it — and it fired falsely on paragraphs Word floors (the abstract
/// heading at vmod 0.117, and body lines at vmod 0.102–0.108). No (vmod, advance)
/// rule separates the UPPER cases from the flooring ones: the Table 7 title and the
/// abstract heading share vmod 0.117, pitch 21.032 and center alignment yet Word
/// treats them oppositely, so UPPER is recorded as an open residual, not guessed.
///
/// The grid math is done in f64 with a 1e-9 epsilon: in f32, a baseline exactly on the
/// grid — p50's 90.86, (90.86 − 0.02) / 0.12 = 757.0 — floored one step low (756), so the
/// floor came out 90.74 and the drop pushed it to 90.62, a −0.24 shift where Word wants
/// −0.12 (round 29 build B).
pub(crate) fn chunk_baseline_shift(v: f32, pitch: f32, asc: f32, desc: f32, allow_drop: bool, inputs: ShiftInputs) -> f32 {
    let grid = f64::from(LINE_GRID);
    let phase = grid_phase(v);
    let v64 = f64::from(v);
    let k = ((v64 - phase) / grid + 1e-9).floor();
    let floor = k * grid + phase;
    let vmod = (v64 - floor) as f32;
    let drop = allow_drop && first_baseline_drops(pitch, asc, desc, vmod);
    // Round 40 (c), refined round 41 (e): DROP φ-gate (round 38 §2, round 39
    // §1e) — pitch 39.785 (SA16 1.5× regular) splits nearly cleanly by phase:
    // 40/41 true drops sit at φ ≤ 0.05 and 0/10 false drops do, so suppress
    // the DROP when φ > 0.05. The one casualty was the lone true drop at
    // φ 0.07 (thesis p15 blk57) — but it is separable after all: its vmod
    // (0.008) is below every false drop's (0.029–0.057), so the gate only
    // suppresses when vmod > 0.02, and blk57 drops. Pitch 20.970 does NOT
    // split by phase, so the gate is 39.785-only — it does not touch the
    // Group-B false drops.
    let drop = if drop && (pitch - 39.785).abs() < 0.01 && phase > 0.05 && vmod > 0.02 { false } else { drop };
    // Round 41 (f): Group-B gate — pitch 20.970 (SA11 1.15×) drops only above
    // a table or early on the page (rounds 38–39: 27 firers, 16 true / 11
    // false; table_above is one-sided 9 true / 0 false, and lines_above ≤ 7
    // keeps the same 15 true / 4 false as chunk_idx ≤ 3.5 — the kept sets are
    // identical on all 27 firers, and lines_above is the engine-side form of
    // chunk_idx, which the emit site cannot count directly. The kept false
    // drops (blk228/229/257/283) sit early with few lines above; the one lost
    // true drop is p95 blk272, lines_above 8 with no table above. The gate is
    // 20.970-only: other pitches drop wherever the DROP rule fires.)
    let drop = if drop && (pitch - 20.970).abs() < 0.01 && !(inputs.table_above || inputs.lines_above <= 7) { false } else { drop };
    // Round 40 (b): R1 ceiling rule (see the doc comment above).
    let ceil = inputs.bold_first && vmod > 0.0325 && (phase > 0.035 || inputs.lines_above <= 1);
    // Round 41 (g): R1 size cap — the rule ceilings 16 pt bold body text, not
    // 18–20 pt headings: the two harmful R1 false positives with a first size
    // above 16 pt (thesis p1 blk1 at 20 pt, p90 blk247 at 18 pt) floor in Word,
    // while all 55 true ceilings sit at 16 pt or below, so the cap loses no
    // true ceiling. Unknown size (no direct `w:sz`) does not exclude.
    let ceil = ceil && inputs.first_size_pt.is_none_or(|s| s <= 16.0);
    // Round 41 (h): R1 top-mod exclusion — among the R1 firers whose descent
    // remainder is large (desc_mod ≥ 0.058: pitches 20.970/26.523/39.785/
    // 33.252), the four harmful false positives sit at top_mod ≤ 0.08 while
    // the two true ceilings sit above it (0.083, 0.110), so a bold chunk
    // whose line top sits low in its grid cell does not ceiling. The
    // remainders are f64, as the grid math: thesis p95 blk267's top_mod is
    // 0.0799971 in f64 but 0.0800019 in f32, so f32 would miss it. The
    // remaining false positive (p78 blk191, desc_mod 0.047) is not excluded
    // by any 1–2 feature gate in this data and stays. The comparisons carry
    // a 1e-4 epsilon, because the grid itself is f32 0.12 — 0.11999999731779099
    // in f64 — so a remainder that is mathematically 0.08 computes above it:
    // the engine's real blk267 inputs (v 98.9765625, asc 12.9765625, v−asc
    // 86.0 exactly, 716 grid steps) give top_mod 0.0800019, and desc 9.658
    // gives desc_mod 0.05799999999999983 against a true 0.12 grid. The
    // offset grows with the number of grid steps (2.68e-9 each, at most
    // ~1.4e-5 over this document), so 1e-4 covers it with margin while
    // staying 30× smaller than the 0.003 gap to the nearest true ceiling
    // (p1 blk7, top_mod 0.083137) and 110× smaller than the 0.011 gap to
    // the nearest desc_mod below (0.047).
    let top_mod = (f64::from(v) - f64::from(asc)).rem_euclid(grid);
    let desc_mod = f64::from(desc).rem_euclid(grid);
    let ceil = ceil && !(top_mod <= 0.08 + 1e-4 && desc_mod >= 0.058 - 1e-4);
    // Round 41 (i): non-bold ceiling — the r61 engine only ceilings bold
    // chunks, but the thesis has 9 non-bold chunks Word ceilings (dec +1):
    // their pitch remainder is small (pitch_mod < 0.023 — pitches 26.523,
    // 30.502, 33.252) and their remainder large (vmod ≥ 0.05), a pair that
    // catches 8 of the 9 with only one false ceiling (thesis p79 blk197, 2
    // lines); the 9th (p81 blk206, a 20.970 caption) is not caught. The
    // threshold is 0.023, not 0.022: pitch 30.502's pitch_mod is 0.0220008
    // in f32. The vmod is f64, as the grid math (thesis p12 blk37's vmod
    // is 0.0500073). Bold chunks are excluded — a bold chunk at these
    // pitches already ceilings through R1, and the rule must not ceiling
    // bold chunks R1 floors (thesis p1 blk3). A DROP can never co-fire:
    // the DROP rule needs pitch_mod > 0.06.
    let pitch_mod = f64::from(pitch).rem_euclid(grid);
    let vmod64 = v64 - floor;
    let ceil = ceil || (!inputs.bold_first && pitch_mod < 0.023 && vmod64 >= 0.05);
    let target = if drop && ceil {
        floor
    } else if drop {
        floor - grid
    } else if ceil {
        floor + grid
    } else {
        floor
    };
    (target - v64) as f32
}

/// Lines already placed on the current page strictly above `v` (round 40 (b)):
/// the count of `Placed::Lines` baselines on the page being built whose baseline
/// sits more than 0.01 pt above `v`. The measured R1 rule (rounds 38–39) reads
/// `lines_above` from Word's Tm baselines on the page — every text line counts,
/// body and table alike — so this counts every placed line, whatever its story;
/// footnote lines sit below the body area and never count (their baselines are
/// below any body chunk's first baseline), and headers/footers live in separate
/// item lists. The current chunk is not yet placed when this runs, so its own
/// lines are excluded; lines of the same paragraph placed earlier on this page
/// (a split around a float) are above it and count, as they should.
fn lines_above_on_page(pb: &PageBuilder, v: f32) -> usize {
    let Some(page) = pb.pages.last() else { return 0 };
    let mut n = 0;
    for it in &page.items {
        if let Placed::Lines { para, l0, l1, y, .. } = it {
            let Some(first) = para.lines.get(*l0) else { continue };
            for line in para.lines.get(*l0..*l1).into_iter().flatten() {
                if y + (line.baseline - first.top) < v - 0.01 {
                    n += 1;
                }
            }
        }
    }
    n
}

/// Whether a table sits above `v` on the current page (round 41 (f)): any
/// body-story table cell whose bottom is at or above `v` (within 0.5 pt).
/// The measured Group-B gate (rounds 38–39) reads "a table above on the page"
/// from the table spans' bottoms, so the bottom — not the top — is what
/// counts: a table below the chunk does not count, and neither does one
/// continuing past it (its bottom sits below `v`). Tables are placed in flow
/// order, so a table above this chunk in the document is already on the page
/// when this runs, as `place_table` pushes its cells straight into it.
fn table_above_on_page(pb: &PageBuilder, v: f32) -> bool {
    let Some(page) = pb.pages.last() else { return false };
    page.items.iter().any(|it| matches!(it, Placed::Cell { story: StoryRef::Body, rect, .. } if rect.bottom() <= v + 0.5))
}

/// Whether a table cell's first baseline drops one grid step below the floor (round 30).
/// A cell's lines are laid out inside a box before the table knows which page they land
/// on, so the body flow's snap never runs for them — the snap has to happen at placement
/// time, from the absolute first baseline (see `place_table`). The rule is NOT the body's
/// rule: synthetic probes in Word 2013 (probe30/probe30b, 20 cell points) show the cell
/// drop ignores the body's ascent/descent bands — an 11 pt single-spaced cell drops
/// (ascent remainder 0.017, descent 0.098, both outside the body bands) while a page-top
/// paragraph with the same metrics takes the floor. What the cell points do fit, 19 of
/// 20, is a pitch gate plus a grid-phase gate: the pitch remainder must clear 0.06 (an
/// 11 pt 1.1x cell at 0.018, a Bold 11 cell at 0.049 and a 16 pt single cell at 0.003
/// all take the floor) and the baseline must sit in the lower part of its grid cell.
/// The phase threshold is 0.044 (round 33): mid-page 11 pt cells drop at vmod 0.00–0.04
/// (probe30) and take the floor at 0.047 (probe33, ten cells in every variant) and at
/// 0.06–0.11 (the probe30 space_after sweep), so the threshold sits in (0.04, 0.047].
/// It is a fit to that gap, not a derived law.
/// Known miss (1 of 20): a Bold 14 single-spaced cell drops at vmod 0.08 — its deficit
/// is larger than 0.05. No Bold 14 cells occur in the measured thesis, so the miss is
/// recorded, not chased.
/// Round 32 tried narrowing the threshold to 0.044 (the probe32 B5 mini-table's row-1
/// item cell at vmod 0.047 and the thesis Table 7 row-1 item cell at vmod 0.049 both
/// floor in Word) and reverted it, believing it regressed ~10 other cell lines that
/// drop at the same vmod (thesis p16/p17/p18 table lines and p86–p89 item-cell third
/// lines). Round 33 re-examined that evidence and it does not hold: physical p16–p18
/// have no tables at all — the only p16–p18 moves between r56 and r57 are four body
/// lines moved by r56's UPPER rule, which was reverted in the same build — and the
/// p86–p89 third lines are subsequent lines of their cell paras (chain residuals),
/// moved by the UPPER rule, not by the threshold. The threshold change itself, measured
/// line by line, moved the p86–p91 cell first lines from −0.07 to +0.05 (marginally
/// closer to Word) and regressed no cell first line. Probe33 then proved in Word 2013
/// that item cells floor at vmod 0.047 in every variant tried — first, second and third
/// rows, vAlign center and top, 3-line and 2-line item paras (10 cells, 0 drops) — so
/// vmod does separate them after all, with the boundary in (0.04, 0.047]: probe30's
/// cells drop at vmod 0.00–0.04, probe33's floor at 0.047. The 0.044 threshold is a
/// fit to that gap, not a derived law.
pub(crate) fn cell_first_baseline_drops(pitch: f32, vmod: f32) -> bool {
    let m = |v: f32| v.rem_euclid(LINE_GRID);
    m(pitch) > 0.06 && vmod < 0.044
}

/// The render-time baseline shift for a table cell's lines: the floor grid point below
/// the absolute first baseline, one step lower when it drops (see
/// `cell_first_baseline_drops`). Same f64 grid math as `chunk_baseline_shift`: the
/// shift moves every line of the placed chunk by the same amount, so the pitch chain
/// stays intact — Word's cell lines sit a uniform 0.14 pt below WordCraft's, pitches
/// unchanged (probe30b multi-row table: all three rows drop by exactly 0.14).
pub(crate) fn cell_baseline_shift(v: f32, pitch: f32) -> f32 {
    let grid = f64::from(LINE_GRID);
    let phase = f64::from(GRID_PHASE);
    let v64 = f64::from(v);
    let k = ((v64 - phase) / grid + 1e-9).floor();
    let floor = k * grid + phase;
    let vmod = (v64 - floor) as f32;
    let target = if cell_first_baseline_drops(pitch, vmod) { floor - grid } else { floor };
    (target - v64) as f32
}

struct Flow<'a> {
    p: &'a Paragraph,
    block: usize,
    body_top: f32,
    width: f32,
    label: Option<(String, Level)>,
    /// Where it was expected to start; floats anchored here are placed again if it starts elsewhere.
    guess: f32,
    /// The space before it that its layout (`pl`) was broken with: the declared space before
    /// until the flow settles what it really lays out, then that, so a later relay keeps a
    /// Top-and-Bottom object in it pushing the first line to the same place.
    space_applied: f32,
    excl_mark: usize,
    /// Where its automatic equation numbers start: each layout of it again counts from here.
    eq_start: u32,
    float_rects: HashMap<usize, Rect>,
    pl: Arc<ParaLayout>,
    rel: Vec<para::Exclusion>,
    /// The page its fields were laid out for, and the width.
    laid_page: u32,
    laid_width: f32,
    /// The anchor paragraph's top (above its space before) the floats were placed from.
    anchor_y: f32,
    /// The pages this paragraph's fields are on after its first (`FieldCtx::page_from`), kept here
    /// and lent to the field context only while this paragraph itself is laid out, so footnotes,
    /// text boxes and headers laid out in between never see it (#1352).
    page_map: Vec<(usize, u32)>,
    /// How many times it was laid out again for a later page (bounded: a paragraph over hundreds
    /// of pages keeps the last number it got), and for the wrap areas of a later column (#1374).
    page_relays: usize,
    wrap_relays: usize,
    /// The first line not placed yet.
    l0: usize,
    /// Its floats anchored on a later page or column than its first piece (#4250).
    late: LateFloats,
    /// Whether the floats past the first piece were checked ([`Flow::recheck_late`]), and those
    /// it held back.
    rechecked: bool,
    forced: Vec<usize>,
    /// The space before it at the top of the piece being placed (a paragraph starting with a page
    /// break has it on the new page): late floats there are positioned from above it.
    space_here: f32,
}

impl<'a> Flow<'a> {
    /// [`PageBuilder::fresh`] for this paragraph's text, which its negative indents take past the
    /// column's edges: the first line's indent while it is still to place, the other lines'
    /// indent while lines after the first are, on the physical sides the paragraph's direction
    /// puts them.
    fn fresh(&self, pb: &PageBuilder) -> bool {
        let rp = &self.pl.rp;
        let first = rp.indent_left + rp.indent_first;
        let leading = match (self.l0 == 0, self.pl.lines.len() > 1) {
            (true, true) => rp.indent_left.min(first),
            (true, false) => first,
            (false, _) => rp.indent_left,
        };
        let (leading, trailing) = ((-leading).max(0.0), (-rp.indent_right).max(0.0));
        pb.fresh(if rp.bidi { (trailing, leading) } else { (leading, trailing) })
    }
    fn new(ctx: &mut Ctx, pb: &mut PageBuilder, p: &'a Paragraph, (block, body_top): (usize, f32)) -> Self {
        let width = pb.col_w();
        // Floating objects anchored here join the page's wrap areas before the text is laid out; if
        // the paragraph then starts somewhere else (another column or page, or contextual spacing
        // drops its space before), they are placed again there.
        let space_before = ctx.doc.styles.resolve_para(&p.props).space_before;
        let excl_mark = pb.excl.len();
        let guess = pb.y + space_before;
        let label = ctx.next_label(p);
        let eq_start = ctx.eq_count;
        let (float_rects, pl, rel, late) =
            anchor_floats(ctx, pb, FloatAnchor { p, block, y0: guess, before: space_before, excl_mark, label: &label, place: true }, &[]);
        Flow {
            p,
            block,
            body_top,
            width,
            label,
            guess,
            space_applied: space_before,
            excl_mark,
            eq_start,
            float_rects,
            pl,
            rel,
            laid_page: pb.number,
            laid_width: pb.col_w(),
            anchor_y: pb.y,
            page_map: Vec::new(),
            page_relays: 0,
            wrap_relays: 0,
            l0: 0,
            late: LateFloats::new(&late),
            rechecked: false,
            forced: Vec::new(),
            space_here: 0.0,
        }
    }

    fn n(&self) -> usize {
        self.pl.lines.len()
    }

    /// Place the floats and lay the paragraph out again from `y0`, `before` the space before it,
    /// leaving those in `force` for a later piece.
    fn reanchor(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder, (y0, before): (f32, f32), force: &[usize]) {
        let (rects, pl, rel, late) = again(ctx, self.eq_start, |ctx| {
            anchor_floats(
                ctx,
                pb,
                FloatAnchor { p: self.p, block: self.block, y0, before, excl_mark: self.excl_mark, label: &self.label, place: true },
                force,
            )
        });
        (self.float_rects, self.pl, self.rel) = (rects, pl, rel);
        self.late = LateFloats::new(&late);
        self.space_applied = before;
        (self.laid_page, self.laid_width) = (pb.number, pb.col_w());
    }

    /// Lay the paragraph out again around the wrap areas `rel`, with its fields on their pages.
    fn relay(&mut self, ctx: &mut Ctx, rel: &[para::Exclusion]) -> Arc<ParaLayout> {
        let (p, width, eq_start, label, space_before) = (self.p, self.laid_width, self.eq_start, &self.label, self.space_applied);
        with_page_map(ctx, &mut self.page_map, |ctx| again(ctx, eq_start, |ctx| ctx.para_labelled(p, width, None, rel, space_before, label.clone())))
    }

    /// The space before the paragraph, after the one between it and the previous paragraph is
    /// settled: same-style contextual spacing removes it, or subtracts the previous paragraph's
    /// after-space from the merged gap (ISO/IEC 29500-1 §17.3.1.9).
    fn gap_before(&self, ctx: &Ctx, pb: &mut PageBuilder, broke_before: bool) -> f32 {
        let mut before = self.pl.rp.space_before;
        let prev_para = pb.prev.clone();
        // At the top of a page, measured in Word for Windows: no space before after a paragraph that
        // ended with a page break, nor (from Word 2013's layout, compatibility mode 15) for a page
        // break before; a section break or, in older modes, a page break before keeps it.
        let after_break_mark = std::mem::take(&mut pb.after_break_mark);
        if pb.at_top() && (after_break_mark || (broke_before && ctx.doc.settings.compat_mode >= 15)) {
            before = 0.0;
        } else if pb.at_top()
            && !ctx.doc.settings.sum_paragraph_spacing
            && let Some((_, _, after, _, _)) = &prev_para
        {
            // After a page break before or a section break the space between the paragraphs is
            // still counted as one: the previous paragraph's space after (left on its page) comes
            // off the space before here (Word: 24 pt before after 10 pt after leaves 14 pt).
            before = (before - after.max(0.0)).max(0.0);
        }
        if let Some(prev) = pb.prev.take()
            && !pb.at_top()
        {
            before = self.merge_gap(ctx, pb, before, prev);
        }
        // Automatic spacing: none at the top of the document.
        if self.pl.rp.before_auto && self.block == 0 {
            before = 0.0;
        }
        // An empty paragraph after a document's leading table, placed floating on this page, has no
        // space before (Word's PDFs: 0 pt and 12 pt before put the text after it at the same place).
        // Only that shape is observed: later pages and columns keep theirs.
        if self.block == 1
            && self.fresh(pb)
            && !pb.web
            && pb.pages.last().is_some_and(|pg| pg.float_tables.contains(&Path::top(0)))
            && only_markers(self.p, 0..self.p.text.len())
        {
            before = 0.0;
        }
        before
    }

    /// `before`, the space before the paragraph, with the previous paragraph (`prev`) taken into account.
    fn merge_gap(&self, ctx: &Ctx, pb: &mut PageBuilder, mut before: f32, prev: (String, bool, f32, bool, bool)) -> f32 {
        let (style, ctxl, mut after, after_auto, listed) = prev;
        let rp = &self.pl.rp;
        // Contextual spacing suppresses each paragraph's own side of the gap.
        if style == rp.style {
            if ctxl {
                pb.y -= after;
                before = (before - after).max(0.0);
                after = 0.0;
            }
            if rp.contextual_spacing {
                before = 0.0;
            }
        }
        // Automatic spacing: none between two list items (as in an HTML list; measured in Word:
        // any two items, of one list or two, at any level).
        if listed && self.label.is_some() {
            if after_auto {
                pb.y -= after;
                after = 0.0;
            }
            if rp.before_auto {
                before = 0.0;
            }
        }
        // The space between two paragraphs is the larger of the first's space after and the
        // second's space before, not their sum.
        if before > 0.0 && after > 0.0 && !ctx.doc.settings.sum_paragraph_spacing {
            before = (before - after).max(0.0);
        }
        before
    }

    /// Keep lines together: if it doesn't fit but would on an empty column, move it. Keep with
    /// next alone moves a paragraph only when it would fit here by itself (Word for Windows): one
    /// that doesn't breaks as usual, its last lines going over with the next paragraph. Returns
    /// the space before applied (`before`, or what is left of it at the top of the next column).
    fn keep_together(&self, ctx: &mut Ctx, pb: &mut PageBuilder, rooms: Rooms, before: f32) -> f32 {
        let rp = &self.pl.rp;
        // A terminal page-break mark stays with the break and draws no bottom border there.
        let break_mark = !pb.web
            && self.pl.lines.len() >= 2
            && self.pl.lines.get(self.pl.lines.len() - 2).is_some_and(|line| {
                line.end == LineEnd::PageBreak && self.pl.lines.last().is_some_and(|mark| only_markers(self.p, mark.start..mark.stop))
            });
        let height = self.pl.height + rooms.top + if break_mark { 0.0 } else { rooms.bottom };
        // It fits by itself where its last line does, that line's leading past its text in the bottom
        // margin (Word moves a kept double-spaced caption whose text ends above the margin).
        let own = self.pl.lines.last().map_or(height, |l| height - l.height + fit_height(pb, l, rp, pb.notes.is_empty()));
        if !(rp.keep_lines || (rp.keep_next && pb.y + own <= pb.bottom + 0.01)) {
            return before;
        }
        // A paragraph closing a section that the next one starts on a new page keeps with
        // nothing: what follows is not on this page (Word ignores Keep with next there; measured for a next-page break, odd and even by analogy).
        let closes_page = pb.next_starts_page && self.p.section.is_some();
        // A table starts below the paragraph's space after. A paragraph after it starts
        // below the larger of this paragraph's space after and its own space before (Word
        // does not add the two); `next_first_line` already counts the next paragraph's
        // space before, so the gap adds only the part of the space after that exceeds it.
        // Without it a heading whose space after is 10 pt is kept where it fits by a few
        // points too few, and Word moves it with its paragraph.
        let gap = match ctx.doc.body.get(self.block + 1).map(|b| &**b) {
            Some(Block::Table(_)) => rp.space_after,
            Some(Block::Para(p)) => (rp.space_after - ctx.doc.styles.resolve_para(&p.props).space_before).max(0.0),
            _ => 0.0,
        };
        // A kept paragraph measures its keep-with-next fit by its own fit height (`own`,
        // which lets its last line's leading run into the bottom margin) when the next
        // block is a paragraph: a heading whose leading runs into the margin stays where
        // the full height would move it. A caption kept with a table measures by its full
        // height, because the table starts below it.
        let need = if rp.keep_next && !closes_page {
            let base = match ctx.doc.body.get(self.block + 1).map(|b| &**b) {
                Some(Block::Para(_)) => own,
                _ => height,
            };
            base + gap + next_first_line(ctx, self.block, self.laid_width, 0, pb.next_starts_page, &mut ctx.counters.clone())
        } else {
            height
        };
        // (Against the whole column: balanced columns grow to hold it.)
        // With the 0.01 pt of slack the other fit checks take. Balancing from Word 2013's layout
        // keeps the lines and the next paragraph together at the top of a column too (#6821).
        if pb.y + need > pb.bottom + 0.01 && (!self.fresh(pb) || Self::strict_widow_control(ctx, pb)) && need <= pb.next_room(self.body_top) {
            pb.advance(self.block, self.body_top);
            unjoin(ctx, self.p);
            pb.y += rp.space_before.min(0.0);
            return rp.space_before.min(0.0);
        }
        before
    }

    /// Balancing from Word 2013's layout, a paragraph that was moved to the top of a column by
    /// the lines before it (not by `keep_together`) keeps its lines, or itself with the next
    /// paragraph, together there too: asks again, and places the paragraph's floats again where it
    /// ends up (#6821).
    fn keep_again(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder, rooms: Rooms) {
        while self.l0 == 0 && (self.pl.rp.keep_lines || self.pl.rp.keep_next) && self.fresh(pb) && Self::strict_widow_control(ctx, pb) {
            let (col, pages) = (pb.col, pb.pages.len());
            let before = self.keep_together(ctx, pb, rooms, 0.0);
            if (pb.col, pb.pages.len()) == (col, pages) {
                break;
            }
            // Reflow before testing the new column: wraps can change the paragraph's height.
            let y0 = pb.y;
            self.reanchor(ctx, pb, (y0, before), &[]);
            self.anchor_y = y0 - before;
            (self.rechecked, self.forced) = (false, Vec::new());
        }
    }

    /// The lines going into a new column (or page) were broken around the wrap areas where the
    /// paragraph started: break them again around this column's (the lines before stay as they
    /// were, and so do the paragraph's own floating objects), when they differ (#1374).
    fn relay_wrap(&mut self, ctx: &mut Ctx, pb: &PageBuilder) {
        if self.l0 == 0 || pb.web || self.wrap_relays >= MAX_WRAP_RELAYS {
            return;
        }
        let Some((resume, t)) = self.pl.lines.get(self.l0).map(|l| (l.start, l.top)) else { return };
        let here = continued_exclusions(&self.rel, &body_wraps(ctx, pb), pb.col_x(), pb.y, t, self.laid_width);
        if here == self.rel {
            return;
        }
        self.wrap_relays += 1;
        ctx.fields.page = self.laid_page;
        #[cfg(test)]
        WRAP_RELAYS.with(|c| c.set(c.get() + 1));
        let relaid = self.relay(ctx, &here);
        // Only if the rest still starts at the same line, at the same height (an outline
        // reaching above it could move the lines before down, and the column's areas with them).
        if let Some(k) = relaid.lines.iter().position(|l| l.start == resume)
            && relaid.lines.get(k).is_some_and(|l| (l.top - t).abs() < 0.01)
        {
            (self.pl, self.rel, self.l0) = (relaid, here, k);
        }
    }

    /// Page fields in the lines going onto a new page show that page's number: lay the
    /// paragraph out again with the fields from there on on this page (the lines before stay as
    /// they were, so the line the rest starts with is still there), breaking the rest again for
    /// the new results' widths (#1352). Only a paragraph with page fields pays for this.
    fn relay_pages(&mut self, ctx: &mut Ctx, pb: &PageBuilder) {
        if self.l0 == 0 || !self.pl.has_page_fields || pb.web || self.page_relays >= MAX_PAGE_RELAYS {
            return;
        }
        let Some(resume) = self.pl.lines.get(self.l0).map(|l| l.start) else { return };
        if self.page_map.last().map_or(self.laid_page, |e| e.1) == pb.number || !has_page_number_fields(self.p) {
            return;
        }
        self.page_relays += 1;
        self.page_map.push((resume, pb.number));
        ctx.fields.page = self.laid_page;
        let rel = self.rel.clone();
        let relaid = self.relay(ctx, &rel);
        match relaid.lines.iter().position(|l| l.start == resume) {
            Some(k) => (self.pl, self.l0) = (relaid, k),
            None => {
                self.page_map.pop();
            }
        }
    }

    /// The lines from `l0` that go on this page (`lead`: the room above the first line, from a
    /// float pushing it down or its border), with the footnotes on them.
    fn fit_lines(&self, ctx: &mut Ctx, pb: &PageBuilder, notes: &[(usize, u32)], lead: f32) -> Fit {
        let (pl, n, l0) = (&self.pl, self.n(), self.l0);
        let first_top = pl.lines.get(l0).map_or(0.0, |f| f.top);
        let mut fit = Fit { l1: l0, forced: None, mark_with_break: false, notes: Vec::new() };
        // Worked out only for a last line on a page with notes.
        let mut after_on_page: Option<f32> = None;
        while let Some(l) = pl.lines.get(fit.l1) {
            let line_notes = notes_on_line(ctx, pb, l, notes, &fit.notes);
            let limit = notes_limit(pb, &fit.notes, &line_notes);
            let free = pb.notes.is_empty() && fit.notes.is_empty() && line_notes.is_empty();
            let bottom = pb.y + lead + (l.top + fit_height(pb, l, &pl.rp, free) - first_top);
            // On a page with footnotes the paragraph's last line keeps its space after clear of
            // the separator (Word): if the space doesn't fit, the line goes to the next page (and,
            // with widow control, one more with it). Without notes the space after may run past
            // the bottom margin as usual.
            let tail = if !free && fit.l1 + 1 == n {
                *after_on_page.get_or_insert_with(|| space_after_kept(ctx, self.block, &pl.rp, self.label.is_some()))
            } else {
                0.0
            };
            let over = bottom + tail > limit + 0.01;
            let split = bottom > limit + 0.01 && notes_split(pb, (&fit.notes, &line_notes), bottom);
            if over && fit.l1 > l0 && !split {
                break;
            }
            if over && fit.l1 == l0 && !self.fresh(pb) && !split && !self.stays_at_bottom(pb, l) {
                break;
            }
            fit.notes.extend(line_notes);
            fit.l1 += 1;
            if self.ends_page(pb, l, &mut fit) || split {
                break;
            }
        }
        fit
    }

    /// Whether the line (the paragraph's line `l0`) may overflow the page: one holding nothing but
    /// a page or column break, with text after it in the paragraph, stays at the bottom of the
    /// page even when it doesn't fit (it only ends the page, and moving it would leave a blank
    /// page behind it, as in Word), and so does an empty paragraph closing a section before a new
    /// page (measured in Word: it stays on a full page instead of starting one of its own).
    /// Measured in Word: a paragraph of only a page break is an ordinary line, and when its mark's
    /// text doesn't fit it goes to the next page, blank page and all.
    fn stays_at_bottom(&self, pb: &PageBuilder, l: &para::Line) -> bool {
        let p = self.p;
        let mark_only_after =
            l.end == LineEnd::PageBreak && self.pl.lines.get(self.l0 + 1..).is_some_and(|rest| rest.iter().all(|m| only_markers(p, m.start..m.stop)));
        let only_break = matches!(l.end, LineEnd::PageBreak | LineEnd::ColumnBreak)
            && !mark_only_after
            && p.text
                .get(l.start..l.stop)
                .is_some_and(|t| t.chars().all(|c| matches!(c, wordcraft_doc::para::PAGE_BREAK | wordcraft_doc::para::COLUMN_BREAK)));
        only_break || (pb.next_starts_page && p.section.is_some() && p.text.is_empty())
    }

    /// Whether the line (just taken, `fit.l1` is after it) forces a break, noted in `fit`.
    fn ends_page(&self, pb: &PageBuilder, l: &para::Line, fit: &mut Fit) -> bool {
        if !matches!(l.end, LineEnd::PageBreak | LineEnd::ColumnBreak) || pb.web {
            return false;
        }
        fit.forced = Some(l.end);
        let mark_follows = self.pl.lines.get(fit.l1).is_some_and(|m| only_markers(self.p, m.start..m.stop));
        if l.end == LineEnd::PageBreak && fit.l1 + 1 == self.n() && mark_follows {
            fit.l1 += 1;
            fit.mark_with_break = true;
        }
        true
    }

    /// The end of the lines on this page after widow/orphan control, and keeping the rows beside
    /// floating objects together.
    /// Also says whether, balancing from Word 2013's layout, widow/orphan control alone moved every
    /// line back (the next column has them, #6821).
    fn settled_end(&self, ctx: &Ctx, pb: &PageBuilder, fit: &Fit) -> (usize, bool) {
        let (n, l0, mut l1) = (self.n(), self.l0, fit.l1);
        // Widow/orphan control (2-line minimum at either end). Balancing the columns of a
        // section's last page from Word 2013's layout (compatibility mode 15) applies it at the
        // top of a column too, where moving on is no loss, and never leaves one line of a
        // paragraph that goes on in the next column, even when the paragraph began in an earlier
        // one (#6821).
        let strict = Self::strict_widow_control(ctx, pb);
        if fit.forced.is_none() && l1 < n && self.pl.rp.widow_control && n >= 2 {
            if l1 - l0 == 1 && l0 == 0 && (!self.fresh(pb) || strict) {
                l1 = l0; // orphan: move the first line to the next page
            } else if n - l1 == 1 && (l1 - l0 >= 3 || (l0 > 0 && l1 - l0 >= 2)) {
                l1 -= 1; // widow: take one more line along
            } else if n - l1 == 1 && l0 == 0 && l1 - l0 == 2 && (!self.fresh(pb) || strict) {
                // Neither split of a three-line paragraph is allowed (two and a widow, or an
                // orphan and two): it moves whole, as in Word.
                l1 = l0;
            }
            // One line of a continued paragraph, with more after it (what was left of two lines
            // after the widow line went along included): the rest moves with it.
            if strict && l0 > 0 && l1 - l0 == 1 && l1 < n {
                l1 = l0;
            }
        }
        let moved_on = strict && fit.l1 > l0 && l1 == l0;
        // A row (text both sides of a floating object) stays together.
        while l1 > l0 && l1 < n && self.pl.lines.get(l1).is_some_and(|l| l.beside) {
            l1 -= 1;
        }
        (l1, moved_on)
    }

    /// Whether the columns of this page are being balanced (`balance_columns`) and the document
    /// has Word 2013's layout: Word then keeps the lines of a paragraph together that widow or
    /// orphan control would split, at the top of a column as anywhere (#6821). Before compatibility
    /// mode 15 it splits them.
    fn strict_widow_control(ctx: &Ctx, pb: &PageBuilder) -> bool {
        ctx.doc.settings.compat_mode >= 15 && !pb.relaxed && pb.balance.is_some_and(|(page, _)| page + 1 == pb.pages.len())
    }

    /// Nothing fits on this page: move to the next column or page, and place the floats again
    /// there if this is the paragraph's start.
    fn move_on(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder) {
        pb.advance(self.block, self.body_top);
        if self.l0 == 0 {
            unjoin(ctx, self.p);
            let y0 = pb.y;
            self.reanchor(ctx, pb, (y0, 0.0), &[]);
            self.anchor_y = y0;
            // Its floats are checked again on the new page.
            (self.rechecked, self.forced) = (false, Vec::new());
        }
    }

    /// Put the lines `l0..fit.l1` on the page, with their notes, objects and line numbers.
    fn emit(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder, rooms: Rooms, (lead, fit, notes): (f32, Fit, &[(usize, u32)])) {
        let (l0, l1, n) = (self.l0, fit.l1, self.n());
        add_notes(pb, fit.notes, notes, self.pl.lines.get(l1.saturating_sub(1)).map_or(0, |l| l.c1));
        // Mirror indents: on an even (left-hand) page the inside indent is on the right, so the
        // paragraph's lines (broken for the same width) move over by the indents' difference.
        let x = pb.col_x() + mirror_shift(&self.pl.rp, pb.number, pb.web);
        let y = pb.y + lead;
        // Notes that no longer fit below the text (a long one, or the rest of one continued from
        // the page before) get what's left under it and continue on the next page.
        if !pb.notes.is_empty()
            && !pb.web
            && let Some(placed_bottom) = item_bottom(y, &self.pl, l0, l1)
            && placed_bottom > pb.bottom + 0.01
        {
            pb.bottom = pb.body_floor().max(placed_bottom).min(pb.orig_bottom);
        }
        let mut items = Vec::new();
        let mut edges = Edges {
            top: if l0 == 0 { rooms.top } else { 0.0 },
            bottom: if l1 >= n { rooms.bottom } else { 0.0 },
            up: 0.0,
            joined: [l0 == 0 && rooms.above, l1 >= n && rooms.below],
        };
        if l0 == 0
            && rooms.above
            && let Some((page, col, end)) = pb.para_end
            && page == pb.pages.len()
            && col == pb.col
        {
            edges.up = (y - end).max(0.0);
        }
        let end = {
            // Snap the chunk's first baseline to Word's 0.12 pt grid (round 29). The pitch
            // quantization leaves a paragraph's baselines at its first baseline's grid offset,
            // so the snap must fire for every chunk — including a continuation chunk (l0 > 0)
            // starting a page, where the shared layout cannot move. It is render-time only:
            // the flow below is untouched. RTL only (the probe measured only that; the Latin
            // multiple-spacing test pins baseline-top constant) and never in the web view.
            // Skipped when the first line carries an inline object: a picture sets `text_asc`
            // to its height, which is not a font metric, so the DROP rule misfires there
            // (round 28). The shift is set on the one Lines item `push_para` just placed
            // (this vec is fresh, so it is unambiguous); `push_para` itself stays at seven
            // arguments.
            let baseline_shift = if !pb.web && self.pl.rp.bidi {
                match self.pl.lines.get(l0) {
                    Some(first)
                        if !self
                            .pl
                            .clusters
                            .get(first.c0..first.c1)
                            .is_some_and(|cs| cs.iter().any(|c| matches!(c.kind, para::ClKind::Object(_)))) =>
                    {
                        let v = y + (first.baseline - first.top);
                        // Round 32: a centered paragraph does not drop — probe32 A1/A2/A3
                        // and the thesis figure captions (vmod 0.031–0.053) all floor in
                        // Word — unless it follows a table (probe32 A4, probe32b P3) or
                        // has a large space before it (thesis divider 199 and probe32b
                        // P1, before 358–360 twips; the thesis gap is (80, 360] twips,
                        // so the 10 pt edge is a fit, not a derived law).
                        let allow_drop = if self.pl.rp.align == Align::Center {
                            let after_table = l0 == 0
                                && self.block.checked_sub(1).and_then(|i| ctx.doc.body.get(i)).is_some_and(|b| matches!(&**b, Block::Table(_)));
                            after_table || self.pl.rp.space_before >= 10.0
                        } else {
                            true
                        };
                        // Round 40 (b): R1 reads the PARAGRAPH's first run bold (the
                        // measured rule is paragraph-level: the docx first run's
                        // w:b/w:bCs, so a continuation chunk uses its paragraph's
                        // bold, not its own first line's) and the lines already
                        // placed above this chunk on the page. Read from the
                        // document runs, NOT from the first laid-out cluster's
                        // script-resolved bold: a complex-script cluster resolves
                        // bold from w:bCs only (so a w:b-only Arabic heading reads
                        // non-bold) and a Latin cluster from w:b only (so a
                        // w:bCs-only '1- ' lead reads non-bold) — the cluster
                        // reading missed 26 ceilings Word makes (Round 40
                        // diagnosis: thesis w:b-only headings and w:bCs-only
                        // digit-led headings).
                        let bold_first = first_run_bold(self.p);
                        let lines_above = lines_above_on_page(pb, v);
                        let table_above = table_above_on_page(pb, v);
                        let first_size_pt = first_run_size(self.p);
                        chunk_baseline_shift(
                            v,
                            first.height,
                            first.text_asc,
                            first.text_desc,
                            allow_drop,
                            ShiftInputs { bold_first, lines_above, table_above, first_size_pt },
                        )
                    }
                    _ => 0.0,
                }
            } else {
                0.0
            };
            let end = push_para(&mut items, (StoryRef::Body, &[self.block as u32]), &self.pl, (l0, l1), (x, y), self.width, edges);
            if baseline_shift != 0.0
                && let Some(Placed::Lines { baseline_shift: placed, .. }) = items.iter_mut().find(|it| matches!(it, Placed::Lines { .. }))
            {
                *placed = baseline_shift;
            }
            end
        };
        pb.para_end = Some((pb.pages.len(), pb.col, end));
        // Late floats whose anchor line came here after all are placed with these lines.
        self.late.piece = (pb.pages.len(), pb.col);
        if !pb.web && !self.late.placed.is_empty() {
            let top = if l0 == 0 { self.anchor_y } else { y - self.space_here };
            self.place_due(ctx, pb, 0..l1, top);
        }
        self.space_here = 0.0;
        // Pictures, shapes and text boxes in these lines (web view: floats placed by this piece).
        let at = ObjFrame {
            page: Some(PageFrame { sect: pb.sect, margin_top: None, origin: (0.0, 0.0), number: pb.number, mirror: ctx.mirror }),
            col: (x, self.width),
            para_y: if pb.web { y } else { self.anchor_y },
            table_chr: None,
            pinned: None,
            late: Some(&self.late),
        };
        let (behind, front) = place_objects(
            ctx,
            &ObjectPlacement {
                story: StoryRef::Body,
                path: &[self.block as u32],
                p: self.p,
                pl: &self.pl,
                lines: (l0, l1),
                origin: (x, y),
                at: &at,
                floats: &self.float_rects,
                depth: 0,
            },
        );
        self.late.drew();
        let raised = items.len()..items.len() + front.len();
        items.extend(front);
        items.extend(line_numbers(ctx, pb, &self.pl, (l0, l1), y));
        add_items(pb, behind, items, raised);
        if let (Some(f), Some(l)) = (self.pl.lines.get(l0), self.pl.lines.get(l1 - 1)) {
            pb.y = y + (l.top + l.height - f.top);
            pb.content_bottom = pb.content_bottom.max(pb.y);
        }
        self.l0 = l1;
    }

    /// Start the next page or column if the lines just placed end one, or are not the last.
    fn after_lines(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder, forced: Option<LineEnd>, mark_with_break: bool) {
        let (block, body_top) = (self.block, self.body_top);
        // A paragraph that starts with a page break starts on the new page, its space before
        // there (Word).
        let starts_with_break = self.l0 == 1
            && self.pl.lines.first().is_some_and(|l| {
                self.p.text.get(l.start..l.stop).is_some_and(|t| !t.is_empty() && t.chars().all(|c| c == wordcraft_doc::para::PAGE_BREAK))
            });
        match forced {
            Some(LineEnd::PageBreak) if mark_with_break => {
                pb.new_page(block, body_top);
                pb.after_break_mark = true;
            }
            Some(LineEnd::PageBreak) if starts_with_break && !pb.web => {
                pb.new_page(block, body_top);
                self.space_here = self.pl.rp.space_before.max(0.0);
                pb.y += self.space_here;
            }
            Some(LineEnd::PageBreak) => pb.new_page(block, body_top),
            Some(LineEnd::ColumnBreak) => {
                pb.col_break_page = Some(pb.pages.len().saturating_sub(1));
                pb.advance(block, body_top);
                self.rewidth_after_column_break(ctx, pb);
            }
            _ if self.l0 < self.n() => pb.advance(block, body_top),
            _ => {}
        }
    }

    /// Unequal columns: the text after a column break is broken for its own column's width (Word),
    /// not the width of the column it started in.
    fn rewidth_after_column_break(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder) {
        if (pb.col_w() - self.width).abs() <= 0.5 {
            return;
        }
        let Some(resume) = self.pl.lines.get(self.l0).map(|l| l.start) else { return };
        let y0 = pb.y;
        // The floats were placed and drawn with the first piece: they stay there.
        let (p, block, excl_mark, eq_start, label) = (self.p, self.block, self.excl_mark, self.eq_start, &self.label);
        let (rects, relaid, relaid_rel, _) = with_page_map(ctx, &mut self.page_map, |ctx| {
            again(ctx, eq_start, |ctx| anchor_floats(ctx, pb, FloatAnchor { p, block, y0, before: 0.0, excl_mark, label, place: false }, &[]))
        });
        if let Some(k) = relaid.lines.iter().position(|l| l.start == resume) {
            (self.float_rects, self.pl, self.rel) = (rects, relaid, relaid_rel);
            (self.laid_page, self.laid_width) = (pb.number, pb.col_w());
            self.anchor_y = y0;
            self.space_applied = 0.0;
            self.l0 = k;
        }
    }

    /// Late floats anchored in the lines that fit in this column are placed here, so these lines
    /// are broken again around them ([`Flow::relay_wrap`]).
    fn place_due_late(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder) {
        if self.l0 == 0 || pb.web || self.late.placed.is_empty() {
            return;
        }
        self.late.piece = (pb.pages.len(), pb.col);
        let lines = self.l0..fitting(&self.pl, self.l0, pb.y, pb.bottom, (0, pb.top));
        self.place_due(ctx, pb, lines, pb.y - self.space_here);
    }

    /// Place the late floats due with this piece whose anchor line is in `lines`, positioned from
    /// `top`.
    fn place_due(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder, lines: std::ops::Range<usize>, top: f32) {
        for oi in self.late.due(self.p, &self.pl, lines) {
            place_late(ctx, pb, self.p, oi, top, &mut self.late);
        }
    }

    /// Late floats placed for lines past `l1` wait for the next piece. An overflow line keeps
    /// its floats because it is still emitted here. Whether the lines from `l0` are to be broken
    /// again without the released floats. Does nothing once the wrap relays are used up
    /// ([`MAX_WRAP_RELAYS`]).
    fn settle_late(&mut self, pb: &mut PageBuilder, l1: usize, overflow: bool) -> bool {
        let l0 = self.l0;
        if l0 == 0 || pb.web || self.late.placed.is_empty() || self.wrap_relays >= MAX_WRAP_RELAYS {
            return false;
        }
        let end = l1 + usize::from(overflow);
        let moved = self.late.release(self.p, &self.pl, end, &mut pb.excl) || self.late.keep_back(self.p, &self.pl, l0..end);
        moved && l1 > l0
    }

    /// The first piece's lines end at `l1` on this page. Floats anchored past them, on the next
    /// page, though [`anchor_floats`] thought they would fit here (footnotes, widow control…),
    /// are held back after all, once; and those held back whose anchor came back once they were
    /// out of the way are placed here as before, with the text wrapping around them rather than
    /// over it (before the notes of these lines are kept: the wrap can push their references on).
    /// Whether the paragraph was laid out again.
    fn recheck_late(&mut self, ctx: &mut Ctx, pb: &mut PageBuilder, l1: usize) -> bool {
        if self.l0 != 0 || pb.web {
            return false;
        }
        if l1 < self.n() && !self.rechecked && pb.col + 1 >= pb.cols.len() {
            self.rechecked = true;
            self.forced = late_floats(self.p, &self.pl, l1).into_iter().filter(|oi| !self.late.placed.contains_key(oi)).collect();
            if !self.forced.is_empty() {
                let mut force = self.forced.clone();
                force.extend(self.late.placed.keys());
                force.sort_unstable();
                let top = (pb.y, pb.y - self.anchor_y);
                self.reanchor(ctx, pb, top, &force);
                return true;
            }
        }
        let back = if self.forced.is_empty() { Vec::new() } else { self.late.due(self.p, &self.pl, 0..l1) };
        if !back.iter().any(|oi| self.forced.contains(oi)) {
            return false;
        }
        // The others are still held back.
        self.forced.retain(|oi| !back.contains(oi));
        let (keep, top) = (std::mem::take(&mut self.forced), (pb.y, pb.y - self.anchor_y));
        self.reanchor(ctx, pb, top, &keep);
        true
    }

    /// Leave the space after the paragraph, for the next one to merge with.
    fn finish(&self, pb: &mut PageBuilder, rooms: Rooms) {
        // A mark that stayed with its page break keeps its space after on that page too, and its
        // bottom border, drawn there: the next page starts with the next paragraph (Word,
        // compatibility modes 12 to 15).
        let rp = &self.pl.rp;
        let (bottom_room, space_after) = if pb.after_break_mark { (0.0, 0.0) } else { (rooms.bottom, rp.space_after) };
        pb.y += bottom_room + space_after;
        pb.prev = Some((rp.style.clone(), rp.contextual_spacing, space_after, rp.after_auto, self.label.is_some()));
    }
}

/// The footnotes referenced on line `l` that aren't on the page yet, laid out.
fn notes_on_line(ctx: &mut Ctx, pb: &PageBuilder, l: &para::Line, notes: &[(usize, u32)], new_notes: &[NoteBox]) -> Vec<NoteBox> {
    let mut out = Vec::new();
    if pb.web {
        return out;
    }
    for (ci, id) in notes {
        if *ci >= l.c0
            && *ci < l.c1
            && !pb.notes.iter().chain(new_notes).any(|x| x.id == *id)
            && let Some(part) = ctx.doc.parts.get(id).filter(|p| p.kind == wordcraft_doc::PartKind::Footnote)
        {
            let blocks = part.blocks.clone();
            let BoxLayout { items, height: h, .. } = layout_box(ctx, BoxInput::other(StoryRef::Part(*id), &blocks, pb.sect.text_width(), 0, None));
            out.push(NoteBox { id: *id, items, h, cont: false });
        }
    }
    out
}

/// The bottom of the room for text on a page with the notes of the lines before (`new_notes`)
/// and those of this line (`line_notes`) at its foot.
fn notes_limit(pb: &PageBuilder, new_notes: &[NoteBox], line_notes: &[NoteBox]) -> f32 {
    let height = |notes: &[NoteBox]| notes.iter().map(|n| n.h).sum::<f32>();
    let extra = height(line_notes) + if pb.notes.is_empty() && new_notes.is_empty() && !line_notes.is_empty() { pb.seps.sep_h(false) } else { 0.0 };
    pb.bottom - height(new_notes) - if pb.notes.is_empty() && !new_notes.is_empty() { pb.seps.sep_h(false) } else { 0.0 } - extra
}

/// How much of the line has to fit. Multiple spacing above single puts its extra leading below
/// the text (see `baseline_offset`), and Word lets that leading of a page's last line run into the
/// bottom margin: only the text has to fit (observed: a double-spaced 12pt line stays on the page
/// while its text ends above the margin, about half a line lower than when the whole line must
/// fit). Only the bottom margin takes that leading, or the top of a footer that reaches above it
/// (see [`PageBuilder::at_margin`]): footnotes (`free` is false) keep the whole line clear of them.
fn fit_height(pb: &PageBuilder, l: &para::Line, rp: &wordcraft_doc::resolve::ResolvedPara, free: bool) -> f32 {
    let at_margin = pb.at_margin();
    match rp.line_spacing {
        // The text (or a taller picture) ends `leading` above the line's bottom.
        wordcraft_doc::props::LineSpacing::Multiple(m) if m > 1.0 && at_margin && free => (l.height - l.leading).clamp(0.0, l.height),
        _ => l.height,
    }
}

/// Notes too long for the rest of the page continue on the next one: the line still fits if the
/// notes before its last one, and that one's first line, fit below it. The notes then take the
/// rest of the page.
fn notes_split(pb: &PageBuilder, (new_notes, line_notes): (&[NoteBox], &[NoteBox]), bottom: f32) -> bool {
    line_notes.split_last().is_some_and(|(last, others)| {
        let before: f32 = pb.notes.iter().chain(new_notes).chain(others).map(|n| n.h).sum();
        let sep = pb.seps.sep_h(pb.notes.first().is_some_and(|n| n.cont));
        pb.body_floor().max(bottom) + sep + before + last.first_piece() + pb.seps.notice_h() <= pb.orig_bottom + 0.01
    })
}

/// Keep the notes of the lines that are placed (those referenced before `placed_end`) on the page.
fn add_notes(pb: &mut PageBuilder, mut new_notes: Vec<NoteBox>, notes: &[(usize, u32)], placed_end: usize) {
    new_notes.retain(|n| notes.iter().any(|(ci, nid)| *nid == n.id && *ci < placed_end));
    let before = pb.notes_h();
    pb.notes.extend(new_notes);
    if pb.balance.is_some() {
        // Balanced columns end where the balance puts them unless the notes reach higher.
        pb.cap_columns();
    } else {
        // Relative, so a bottom moved down for notes continuing on the next page stays put.
        pb.bottom -= pb.notes_h() - before;
    }
}

/// Line numbers for lines `l0..l1` of `pl` laid out from `y`, left of the column they are in:
/// each column of a multi-column section gets its own (#6018), as in Word.
fn line_numbers(ctx: &mut Ctx, pb: &mut PageBuilder, pl: &ParaLayout, (l0, l1): (usize, usize), y: f32) -> Vec<Placed> {
    let mut items = Vec::new();
    if let Some(ln) = pb.sect.line_numbers.clone().filter(|_| !pb.web && pl.rp.style != "Header" && !pl.rp.suppress_line_numbers)
        && let Some(first) = pl.lines.get(l0)
    {
        for li in l0..l1 {
            let Some(line) = pl.lines.get(li).filter(|l| !l.beside) else { continue };
            // The first line of a paragraph going on from the line of the one before (#3986)
            // shares that line, numbered already, unless its first word went on the next one.
            if li == 0 && pl.shares_line() {
                continue;
            }
            pb.line_no = pb.line_no.saturating_add(1);
            let n = pb.line_no.saturating_add(ln.start.saturating_sub(1));
            if ln.count_by > 1 && !n.is_multiple_of(ln.count_by) {
                continue;
            }
            let num = ctx.number_para(n);
            let w = num.lines.first().and_then(|l| l.xs.last().copied()).unwrap_or(10.0);
            let dist = if ln.distance > 0.0 { ln.distance } else { 18.0 };
            let ly = y + (line.top - first.top) + (line.baseline - line.top) - num.lines.first().map(|l| l.baseline).unwrap_or(10.0);
            items.push(Placed::Lines {
                story: DECOR_STORY,
                path: Path(vec![]),
                para: num.clone(),
                l0: 0,
                l1: 1,
                x: pb.col_x() - dist - w,
                y: ly,
                turn: TextDirection::Horizontal,
                // A line number is its own placement, not a body chunk: no grid snap.
                baseline_shift: 0.0,
            });
        }
    }
    items
}

/// Add a piece's items to the last page: those `behind` the text at the front, the rest at the end,
/// the `raised` ones among them (its floating objects) to be drawn over the page's text.
fn add_items(pb: &mut PageBuilder, behind: Vec<Placed>, items: Vec<Placed>, raised: std::ops::Range<usize>) {
    let n_behind = behind.len();
    if let Some(pg) = pb.pages.last_mut() {
        let at = pg.items.len().saturating_sub(pb.behind.last().copied().unwrap_or(0));
        if !raised.is_empty()
            && let Some(f) = pb.front.last_mut()
        {
            f.push(at.saturating_add(raised.start)..at.saturating_add(raised.end));
        }
        for (i, it) in behind.into_iter().enumerate() {
            pg.items.insert(i.min(pg.items.len()), it);
        }
        pg.items.extend(items);
    }
    if let Some(b) = pb.behind.last_mut() {
        *b += n_behind;
    }
}

fn place_para_in_flow(ctx: &mut Ctx, pb: &mut PageBuilder, p: &Paragraph, block: usize, body_top: f32) {
    let mut f = Flow::new(ctx, pb, p, (block, body_top));
    let spot = |pb: &PageBuilder| (pb.pages.len(), pb.col);
    let placed_at = spot(pb);
    // A continuous section's top mid-page is not a page top, so the break still applies. A
    // page-anchored frame is not content above the paragraph, so it does not make the break
    // apply either: the frame's wrap area moves the text below or beside it (#8577).
    let broke_before = f.pl.rp.page_break_before && !pb.at_page_top() && !pb.web;
    if broke_before {
        pb.new_page(block, body_top);
    }
    let before = f.gap_before(ctx, pb, broke_before);
    pb.y += before;
    let mut rooms = Rooms::of(ctx, block, &f.pl);
    let applied_before = f.keep_together(ctx, pb, rooms, before);
    // A different top only matters when there is something to wrap around.
    if spot(pb) != placed_at || ((pb.y - f.guess).abs() > 0.01 && !pb.excl.is_empty()) {
        let y0 = pb.y;
        f.reanchor(ctx, pb, (y0, applied_before), &[]);
        f.anchor_y = y0 - applied_before;
    }
    while f.l0 < f.n() {
        // A paragraph moved on from the shared line (`unjoin`) is laid out again with borders of its own.
        rooms = Rooms::of(ctx, block, &f.pl);
        f.keep_again(ctx, pb, rooms);
        rooms = Rooms::of(ctx, block, &f.pl);
        f.place_due_late(ctx, pb);
        f.relay_wrap(ctx, pb);
        f.relay_pages(ctx, pb);
        // What is laid out for these lines from here (their footnotes) is on this page.
        ctx.fields.page = pb.number;
        // A paragraph's first line may start below its top (pushed down by a floating object).
        let Some(first) = f.pl.lines.get(f.l0) else { break };
        let lead = if f.l0 == 0 { first.top.max(0.0) + rooms.top } else { 0.0 };
        let notes = para_notes(ctx.doc, p, &f.pl);
        let mut fit = f.fit_lines(ctx, pb, &notes, lead);
        let (end, widowed) = f.settled_end(ctx, pb, &fit);
        fit.l1 = end;
        // On a fresh column an unfitting line can overflow. Strict widow control instead moves
        // the lines on without emitting anything and must release their late floats as well.
        let overflow = end == f.l0 && f.fresh(pb) && !widowed;
        if f.settle_late(pb, end, overflow) {
            continue;
        }
        if fit.l1 == f.l0 {
            // Balancing: widow/orphan control moved all the lines that fit on to the next column
            // (or, short of room, the page after, which fails the try), where the lines of a
            // column's first paragraph would otherwise overflow it. Lines pushed back for a row
            // beside a floating object keep the overflow as before.
            if !overflow {
                f.move_on(ctx, pb);
                continue;
            }
            fit.l1 = f.l0 + 1; // can't fit even one line on an empty page: overflow
        }
        if f.recheck_late(ctx, pb, fit.l1) {
            continue;
        }
        let (forced, mark_with_break) = (fit.forced, fit.mark_with_break);
        f.emit(ctx, pb, rooms, (lead, fit, &notes));
        f.after_lines(ctx, pb, forced, mark_with_break);
    }
    f.finish(pb, rooms);
}

/// Whether `range` of `p`'s text holds nothing but zero-width markers (bookmarks, field and
/// control boundaries…), or nothing at all: a line of them takes no room after a page break.
fn only_markers(p: &Paragraph, range: std::ops::Range<usize>) -> bool {
    let Some(text) = p.text.get(range.clone()) else { return false };
    text.char_indices().all(|(i, c)| c == wordcraft_doc::para::OBJ && p.object_at(range.start + i).is_some_and(InlineObject::is_marker))
}

/// The outline of the body for an Outline view pass.
pub(crate) struct OutlinePass {
    view: outline::OutlineView,
    levels: Vec<u8>,
    pub(crate) hidden: Vec<bool>,
}

impl OutlinePass {
    pub(crate) fn new(doc: &Document, view: outline::OutlineView) -> Self {
        let levels = outline::levels(doc);
        let hidden = outline::hidden(&levels, &view);
        OutlinePass { view, levels, hidden }
    }
}

/// A body paragraph in Outline view (one long sheet: no page or column breaks, no floats
/// wrapping): indented by its level behind its symbol; hidden when collapsed or deeper than Show
/// Level; body text cut to its first line with Show First Line Only.
pub(crate) fn place_outline_para(ctx: &mut Ctx, pb: &mut PageBuilder, p: &Paragraph, block: usize, o: &OutlinePass) {
    // List numbers count the hidden paragraphs too.
    let label = ctx.next_label(p);
    if o.hidden.get(block).copied().unwrap_or(false) {
        return;
    }
    let level = o.levels.get(block).copied().unwrap_or(outline::BODY);
    let indent = outline::indent(&o.levels, block);
    let x = pb.col_x() + indent + outline::SYMBOL_W;
    let width = (pb.col_w() - indent - outline::SYMBOL_W).max(72.0);
    let q = outline::outline_para(ctx.doc, p, o.view.plain);
    ctx.fields.page = pb.number;
    let pl = ctx.para_labelled(&q, width, None, &[], 0.0, label);
    pb.y += pl.rp.space_before.max(0.0);
    let n = pl.lines.len();
    let l1 = if o.view.first_line_only && level >= outline::BODY { n.min(1) } else { n };
    // Its borders take their room above and below its lines.
    let edges = Edges::own(&pl, 0, l1);
    let y = pb.y + pl.lines.first().map(|f| f.top.max(0.0)).unwrap_or(0.0) + edges.top;
    let bottom_room = edges.bottom;
    let mut items = Vec::new();
    push_para(&mut items, (StoryRef::Body, &[block as u32]), &pl, (0, l1), (x, y), width, edges);
    let at = ObjFrame {
        page: Some(PageFrame { sect: pb.sect, margin_top: None, origin: (0.0, 0.0), number: pb.number, mirror: ctx.mirror }),
        col: (x, width),
        para_y: y,
        table_chr: None,
        pinned: None,
        late: None,
    };
    let (behind, front) = place_objects(
        ctx,
        &ObjectPlacement {
            story: StoryRef::Body,
            path: &[block as u32],
            p: &q,
            pl: &pl,
            lines: (0, l1),
            origin: (x, y),
            at: &at,
            floats: &HashMap::new(),
            depth: 0,
        },
    );
    items.extend(front);
    let children = level < outline::BODY && outline::has_children(&o.levels, block);
    // Collapsed, or with something under it hidden by Show Level: the wavy line says so.
    let collapsed = children && o.hidden.get(block + 1).copied().unwrap_or(false);
    items.extend(outline::symbol_items(&pl, x, y, level, children, collapsed));
    if let Some(pg) = pb.page() {
        for (i, it) in behind.into_iter().enumerate() {
            pg.items.insert(i.min(pg.items.len()), it);
        }
        pg.items.extend(items);
    }
    if let (Some(f), Some(l)) = (pl.lines.first(), l1.checked_sub(1).and_then(|k| pl.lines.get(k))) {
        pb.y = y + (l.top + l.height - f.top);
    }
    pb.y += bottom_room + pl.rp.space_after.max(0.0);
}

/// How far a paragraph with mirrored indents (`w:mirrorIndents`) moves right on page `number`:
/// its left and right indents are the inside and outside ones, which swap sides on even pages.
fn mirror_shift(rp: &wordcraft_doc::resolve::ResolvedPara, number: u32, web: bool) -> f32 {
    if !rp.mirror_indents || web || !number.is_multiple_of(2) {
        return 0.0;
    }
    let (left, right) = rp.visual_indents();
    right - left
}

/// The space after body paragraph `block` (resolved as `rp`) that is really left below it: none
/// when contextual spacing or automatic spacing between list items drops it before the next
/// paragraph. Same tests as the spacing between paragraphs in `place_para_in_flow`: contextual
/// spacing removes this paragraph's space after only when this one asks for it, and the next
/// counts as a list item when it gets a label.
fn space_after_kept(ctx: &Ctx, block: usize, rp: &wordcraft_doc::resolve::ResolvedPara, listed: bool) -> f32 {
    let after = rp.space_after.max(0.0);
    if after <= 0.0 {
        return 0.0;
    }
    if let Some(Block::Para(next)) = ctx.doc.body.get(block + 1).map(|b| &**b) {
        let nrp = ctx.doc.styles.resolve_para(&next.props);
        if nrp.style == rp.style && rp.contextual_spacing {
            return 0.0;
        }
        if listed && rp.after_auto && ctx.has_label(next) {
            return 0.0;
        }
    }
    after
}

/// The room the paragraphs after `block` need on the page for keep with next: enough of the
/// next one to start there — its first line, two of its lines with widow/orphan control (it
/// doesn't leave a single line at the bottom of a page; it moves over whole instead), all three
/// of a three-line one under that control (two would leave a widow), or all
/// of it under keep lines together — or all of it and what it keeps with in turn when it is
/// kept with the next too (a chain moves together in Word). Word carries a kept heading over
/// when the paragraph after it cannot start on the page (#966). `new_page`: the next section starts
/// on a new page, so the chain ends at the paragraph closing this one.
fn next_first_line(ctx: &mut Ctx, block: usize, width: f32, depth: usize, new_page: bool, counters: &mut Counters) -> f32 {
    match ctx.doc.body.get(block + 1).map(|b| &**b) {
        Some(Block::Para(p)) => {
            // Keep list indents and label metrics without consuming the document counters.
            let rp = ctx.doc.styles.resolve_para(&p.props);
            let label =
                p.props.numbering.or(rp.numbering).filter(|n| n.num != 0).and_then(|n| counters.next_label_indexed(&ctx.numbering, n.num, n.level));
            let pl = match ctx.para_ahead(p, width, label.clone()) {
                Some(pl) => pl,
                None => {
                    let env = para::ParaEnv {
                        doc: ctx.doc,
                        width,
                        label,
                        fields: &ctx.fields,
                        show_hidden: ctx.opts.show_hidden,
                        field_codes: ctx.opts.field_codes,
                        hide_deleted: ctx.opts.hides_deleted(StoryRef::Body),
                        table: None,
                        proofing: None,
                        typing_word: None,
                        numeral: ctx.opts.numeral,
                        exclusions: &[],
                        space_before: 0.0,
                        eq_number: ctx.eq_count,
                        read_line_spacing: if ctx.opts.view == ViewMode::Read { ctx.opts.read_line_spacing } else { None },
                        grid: ctx.grid,
                        fit_objects: false,
                        fitted: &[],
                        joined: false,
                    };
                    Arc::new(para::layout_para(p, &env))
                }
            };
            // Its border room, unless it joins the paragraph before (or after) in one box.
            let own = Edges::own(&pl, 0, pl.lines.len());
            let top = if joined(ctx.doc, &ctx.doc.body, block + 1, Some(block), None) { 0.0 } else { own.top };
            // The paragraph closing the section, when the next section starts a new page, keeps
            // with nothing on this page (Word ignores its Keep with next).
            if pl.rp.keep_next && depth < 8 && !(new_page && p.section.is_some()) {
                let bottom = if joined(ctx.doc, &ctx.doc.body, block + 1, Some(block + 2), None) { 0.0 } else { own.bottom };
                pl.rp.space_before
                    + top
                    + pl.height
                    + bottom
                    + pl.rp.space_after
                    + next_first_line(ctx, block + 1, width, depth + 1, new_page, counters)
            } else {
                // The room this one needs to start on the page with the kept paragraph before
                // it (#966).
                let to = |k: usize| match (pl.lines.first(), pl.lines.get(k)) {
                    (Some(first), Some(last)) => last.top + last.height - first.top,
                    _ => 0.0,
                };
                pl.rp.space_before
                    + top
                    + if pl.rp.keep_lines {
                        pl.height
                    } else if pl.rp.widow_control && pl.lines.len() >= 2 {
                        // Neither split of three lines is allowed (`settled_end`).
                        to(if pl.lines.len() == 3 { 2 } else { 1 })
                    } else {
                        to(0)
                    }
            }
        }
        Some(Block::Table(t)) if t.props.float.is_none() => table_start_need(ctx, t, block + 1, width),
        Some(Block::Table(_)) => 24.0,
        None => 0.0,
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use wordcraft_doc::Pos;
    use wordcraft_doc::para::{Anchor, Float, LINE_BREAK, Wrap, WrapText};
    use wordcraft_doc::props::LineSpacing;

    #[test]
    fn strict_balancing_remeasures_kept_lines_in_the_next_column() {
        crate::test_fonts();
        let mut doc = Document::new();
        doc.settings.compat_mode = 15;
        doc.last_section.columns.count = 2;
        let mut p = Paragraph::with_text("One two three four five six", Default::default());
        p.props.line_spacing = Some(LineSpacing::Exactly(14.0));
        p.props.keep_lines = Some(true);
        doc.body = vec![wordcraft_doc::para_block(p)];
        let p = doc.body[0].as_para().unwrap();

        crate::pass::with_flow_page(&doc, |ctx, pb| {
            let top = pb.top;
            pb.balance = Some((0, 28.1));
            pb.cap_columns();
            // A preceding floating object leaves a narrow strip of the first column, but does
            // not occupy the second column. The same kept paragraph fits there in one line.
            pb.excl.push((Rect::new(pb.col_x(), top, pb.col_w() - 26.0, 100.0), false, None, WrapText::BothSides, false));
            place_para_in_flow(ctx, pb, p, 0, top);

            assert_eq!(pb.pages.len(), 1, "a fitting candidate kept the balance attempt on its page");
            assert_eq!(pb.col, 1);
            assert!(
                pb.pages[0]
                    .items
                    .iter()
                    .any(|item| { matches!(item, Placed::Lines { x, l0: 0, l1: 1, story: StoryRef::Body, .. } if (*x - pb.col_x()).abs() < 0.01) })
            );
        });
    }

    #[test]
    fn strict_widow_control_releases_a_late_float_when_no_line_is_emitted() {
        crate::test_fonts();
        let mut doc = Document::new();
        doc.settings.compat_mode = 15;
        doc.last_section.columns.count = 2;
        let mut p = Paragraph::with_text(&format!("First{LINE_BREAK}Second{LINE_BREAK}Third"), Default::default());
        p.props.line_spacing = Some(LineSpacing::Exactly(14.0));
        p.props.widow_control = Some(true);
        doc.body = vec![wordcraft_doc::para_block(p)];
        let anchor = Pos::body(0, "First".len() + LINE_BREAK.len_utf8());
        let float = Float { wrap: Wrap::Square, h_rel: Anchor::Column, v_rel: Anchor::Paragraph, ..Default::default() };
        doc.insert_object(&anchor, crate::tests::rect_shape(20.0, 20.0, float), &Default::default()).unwrap();
        let p = doc.body[0].as_para().unwrap();

        crate::pass::with_flow_page(&doc, |ctx, pb| {
            let top = pb.top;
            let height = 14.1;
            pb.advance(0, top); // start in the last column of the previous page
            pb.bottom = top + height;
            pb.balance = Some((1, height));
            let mut flow = Flow::new(ctx, pb, p, (0, top));
            assert!(pb.excl.is_empty(), "the float waits for its anchor line");

            // Continue after the first line. The balance attempt can fit only one of the two lines left.
            flow.l0 = 1;
            pb.advance(0, top);
            assert!(flow.fresh(pb));
            assert!((pb.bottom - pb.top - height).abs() < 0.01);
            flow.place_due_late(ctx, pb);
            assert_eq!(pb.excl.len(), 1, "the anchor line fits before widow control");

            let fit = flow.fit_lines(ctx, pb, &[], 0.0);
            assert_eq!(fit.l1, 2);
            let (end, widowed) = flow.settled_end(ctx, pb, &fit);
            assert_eq!((end, widowed), (1, true));
            let overflow = end == flow.l0 && flow.fresh(pb) && !widowed;
            assert!(!flow.settle_late(pb, end, overflow));
            assert!(pb.excl.is_empty(), "no text is emitted here, so no wrap area may remain here");
        });
    }
}
