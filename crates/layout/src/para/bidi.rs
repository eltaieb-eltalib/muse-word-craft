use super::ParaLayout;
use super::model::{ClKind, Line, VisCl};

/// The bidi levels a piece of text is shaped by.
#[derive(Clone, Copy)]
pub(super) enum Dir<'l> {
    /// Paragraph text: the paragraph's levels at the piece's offset.
    Para,
    /// Text laid out on its own (a field result): these levels, by byte of the text.
    Own(&'l [u8]),
    /// Each strong run in its own direction (list labels, ruby, left-to-right results).
    Guess,
}

/// The direction of `c` if it is a strong letter (UAX #9 P2): `Some(true)` right to left.
pub(super) fn strong_rtl(c: char) -> Option<bool> {
    use unicode_bidi::BidiClass::{AL, L, R};
    // In ASCII only the letters are strong (L).
    if c.is_ascii() {
        return c.is_ascii_alphabetic().then_some(false);
    }
    match unicode_bidi::bidi_class(c) {
        R | AL => Some(true),
        L => Some(false),
        _ => None,
    }
}

/// The paragraph's first strong character (UAX #9 P2): `Some(true)` right to left,
/// `None` when the paragraph has no strong character. Word takes the bidi algorithm's
/// base level from it even when the paragraph carries an explicit direction: an English
/// footnote in a right-to-left document carries `w:bidi`, but Word puts its reference
/// number at the line's start (left), while an Arabic footnote's number goes right.
pub(super) fn first_strong(text: &str) -> Option<bool> {
    text.chars().find_map(strong_rtl)
}

/// Bidi embedding levels per byte of `text` (UAX #9 rules up to I2), or empty when the
/// paragraph is left to right and has no right-to-left characters.
pub fn bidi_levels(text: &str, rtl_para: bool) -> Vec<u8> {
    if !rtl_para && !text.chars().any(wordcraft_fonts::is_rtl) {
        return Vec::new();
    }
    let level = if rtl_para { unicode_bidi::Level::rtl() } else { unicode_bidi::Level::ltr() };
    let info = unicode_bidi::ParagraphBidiInfo::new(text, Some(level));
    let mut levels: Vec<u8> = info.levels.iter().map(|l| l.number()).collect();
    keep_latin_text_together(text, level.number(), &mut levels);
    if rtl_para {
        european_terminators_to_paragraph_level(text, &mut levels);
    }
    levels
}

/// A European terminator (`%`, `$`) in a right-to-left paragraph takes the paragraph level
/// when it is not part of Latin text: Word draws a bare "0.0%" cell as "%0.0" — the sign
/// follows the number in logical order, and in right-to-left text that puts it to the
/// number's left — while unicode-bidi's W5 makes the sign a European number (level 2), so the
/// cell read "0.0%". A sign embedded in Arabic text already resolves to the paragraph level
/// (rule N1), and a sign inside a Latin run ("50% off") keeps its letters' level, so only a
/// level-2 run with no Latin letter has its terminators reset to the paragraph level.
/// (Round 25, p86-89: the Table 7 percentage rows.)
fn european_terminators_to_paragraph_level(text: &str, levels: &mut [u8]) {
    use unicode_bidi::BidiClass::{ET, L};
    let chars: Vec<(usize, char, unicode_bidi::BidiClass)> = text.char_indices().map(|(i, c)| (i, c, unicode_bidi::bidi_class(c))).collect();
    let mut start = 0;
    while start < chars.len() {
        let Some(first) = chars[start..].iter().position(|&(i, _, _)| levels.get(i).is_some_and(|l| *l == 2)) else { break };
        let run_start = start + first;
        let run_end = chars[run_start..].iter().position(|&(i, _, _)| !levels.get(i).is_some_and(|l| *l == 2)).map_or(chars.len(), |k| run_start + k);
        if !chars[run_start..run_end].iter().any(|&(_, _, c)| c == L) {
            for &(i, c, class) in &chars[run_start..run_end] {
                if class == ET
                    && let Some(l) = levels.get_mut(i..i + c.len_utf8())
                {
                    l.fill(1);
                }
            }
        }
        start = run_end;
    }
}

/// Latin text keeps the digits, spaces and punctuation inside it: "2-naphthol" or "Windows 11"
/// after a Persian word reads as typed, as in Word, instead of "naphthol-2" or "11 Windows"
/// (UAX #9 alone sends a neutral between a Latin letter and a digit to the paragraph's direction,
/// and a digit after Arabic letters becomes an Arabic number) (#2150). The Latin text runs from
/// the word with the first left-to-right letter to the word with the last letter or digit after
/// it, without crossing a right-to-left letter, a tab or an explicit embedding mark; it all takes its
/// letters' level, except sentence punctuation at either end, which stays the paragraph's. The
/// spaces and punctuation between it and the right-to-left text around it then sit between
/// opposite directions and take the paragraph's level (rule N2), so a space after a Persian word
/// stays between the two.
fn keep_latin_text_together(text: &str, base: u8, levels: &mut [u8]) {
    use unicode_bidi::BidiClass::{AL, AN, B, BN, CS, EN, ES, ET, FSI, L, LRE, LRI, LRO, NSM, ON, PDF, PDI, R, RLE, RLI, RLO, S, WS};
    let chars: Vec<(usize, char, unicode_bidi::BidiClass)> = text.char_indices().map(|(i, c)| (i, c, unicode_bidi::bidi_class(c))).collect();
    let stop = |c: &unicode_bidi::BidiClass| matches!(c, R | AL | B | S | LRE | RLE | LRO | RLO | PDF | LRI | RLI | FSI | PDI);
    let sentence_end = |c: char| matches!(c, '.' | ',' | ';' | ':' | '!' | '?' | '…' | '،' | '؛' | '؟');
    // Whether each byte is inside an explicit embedding, override or isolate: the paragraph's
    // level isn't the neutrals' one there. The marks split the segments, so a segment is all in
    // or all out.
    let mut embedded = vec![false; text.len()];
    let mut depth = 0u32;
    for &(i, c, class) in &chars {
        match class {
            LRE | RLE | LRO | RLO | LRI | RLI | FSI => depth = depth.saturating_add(1),
            PDF | PDI => depth = depth.saturating_sub(1),
            B => depth = 0,
            _ => {}
        }
        if let Some(e) = embedded.get_mut(i..i + c.len_utf8()) {
            e.fill(depth > 0);
        }
    }
    for seg in chars.split(|(_, _, c)| stop(c)) {
        let Some(first) = seg.iter().position(|(_, _, c)| *c == L) else { continue };
        let Some(last) = seg.iter().rposition(|(_, _, c)| matches!(c, L | EN | AN)) else { continue };
        let word_start = seg.get(..first).and_then(|s| s.iter().rposition(|(_, _, c)| *c == WS)).map_or(0, |k| k + 1);
        let start = seg.get(word_start..first).and_then(|s| s.iter().position(|&(_, c, _)| !sentence_end(c))).map_or(first, |k| word_start + k);
        let word_end = seg.get(last..).and_then(|s| s.iter().position(|(_, _, c)| *c == WS)).map_or(seg.len(), |k| last + k);
        let end = seg.get(..word_end).and_then(|s| s.iter().rposition(|&(_, c, _)| !sentence_end(c))).map_or(0, |k| k + 1).max(last + 1);
        let Some(span) = seg.get(start..end) else { continue };
        let mut letter_levels = span.iter().filter(|(_, _, c)| *c == L).filter_map(|&(i, _, _)| levels.get(i).copied());
        let Some(lv) = letter_levels.next() else { continue };
        if !letter_levels.all(|l| l == lv) {
            continue;
        }
        let mut set = |&(i, c, _): &(usize, char, unicode_bidi::BidiClass), to: u8| {
            if let Some(l) = levels.get_mut(i..i + c.len_utf8()) {
                l.fill(to);
            }
        };
        // Combining marks the span starts with belong to the right-to-left letter just before the
        // segment (rule W1): they keep its level, so that letter is shaped with them.
        span.iter().skip_while(|(_, _, c)| *c == NSM).for_each(|ch| set(ch, lv));
        // Inside an explicit embedding the paragraph's level isn't the neutrals' one: leave them.
        if lv > base.saturating_add(1) || seg.first().is_some_and(|&(i, _, _)| embedded.get(i).copied().unwrap_or(false)) {
            continue;
        }
        // A combining mark at the edge belongs to the right-to-left letter before it (rule W1):
        // it keeps that letter's level, so the word is shaped as one run.
        let neutral = |ch: &&(usize, char, unicode_bidi::BidiClass)| matches!(ch.2, WS | ON | CS | ES | ET | BN);
        let before = seg.get(..start).unwrap_or_default().iter().rev().take_while(neutral);
        let after = seg.get(end..).unwrap_or_default().iter().take_while(neutral);
        before.chain(after).for_each(|ch| set(ch, base));
    }
}

/// Rule L2 of UAX #9: the visual order (left to right) of items with these levels: from the
/// highest level down to the lowest odd one, reverse every run at that level or above.
pub fn visual_order(levels: &[u8]) -> Vec<usize> {
    let mut order: Vec<usize> = (0..levels.len()).collect();
    let Some(min_odd) = levels.iter().copied().filter(|l| l % 2 == 1).min() else { return order };
    let max = levels.iter().copied().max().unwrap_or(0);
    let level_at = |order: &[usize], i: usize| order.get(i).and_then(|&o| levels.get(o)).copied().unwrap_or(0);
    let mut lvl = max;
    while lvl >= min_odd {
        let mut i = 0;
        while i < order.len() {
            if level_at(&order, i) >= lvl {
                let mut j = i;
                while j < order.len() && level_at(&order, j) >= lvl {
                    j += 1;
                }
                if let Some(run) = order.get_mut(i..j) {
                    run.reverse();
                }
                i = j;
            } else {
                i += 1;
            }
        }
        if lvl == 0 {
            break;
        }
        lvl -= 1;
    }
    order
}

/// Make a row's lines as tall as its tallest, and return that height.
pub(super) fn even_row(row: &mut [Line]) -> f32 {
    let h = row.iter().map(|l| l.height).fold(0.0f32, f32::max);
    for l in row {
        l.baseline += h - l.height;
        l.height = h;
    }
    h
}

/// Finish a broken line of a bidirectional paragraph: resolve each cluster's level for the line
/// (UAX #9 rule L1), order the clusters visually (rule L2) and give each its box. `line.xs`
/// arrive in logical order measured from the paragraph's start edge (mirrored for a
/// right-to-left paragraph); afterwards `line.vis` holds the boxes and `xs` their left edges.
pub(super) fn reorder_line(pl: &ParaLayout, line: &mut Line, width: f32) {
    let rtl_para = line.rtl;
    if rtl_para {
        let (l, r) = (line.left, line.right);
        line.left = width - r;
        line.right = width - l;
    }
    let (c0, c1) = (line.c0, line.c1);
    let n = c1.saturating_sub(c0);
    if n == 0 {
        if rtl_para {
            line.xs = line.xs.iter().map(|x| width - x).collect();
        }
        return;
    }
    // Two different "paragraph levels" live here, and they must not be confused. The level
    // a cluster falls back to when the level vector does not cover it is the bidi
    // algorithm's base level: the vector is empty exactly when the base level is left to
    // right and the text has no right-to-left characters, so the fallback is what puts an
    // English footnote in a right-to-left layout on level 0 (its marker stays first). The
    // per-line rule L1, on the other hand, takes the line's layout direction: a trailing
    // space in an Arabic paragraph with no explicit direction stays at the line's end
    // (level 0), as Word draws it — giving it the base level 1 reverses it to the line's
    // start and shifts the whole line right by a space (Round 26: p3/p4/p5/p7/p97/p99/p100
    // regressed, p5 by 0.094, before this split).
    let para_level = u8::from(rtl_para);
    let base_level = u8::from(pl.bidi_rtl);
    let mut levels: Vec<u8> = (c0..c1).map(|k| pl.clusters.get(k).and_then(|c| pl.bidi_levels.get(c.start)).copied().unwrap_or(base_level)).collect();
    // L1: tabs and breaks, and the whitespace before them or at the end of the line, take the
    // paragraph level (so trailing spaces stay at the line's end edge).
    let mut trailing = true;
    for (i, k) in (c0..c1).enumerate().rev() {
        let kind = pl.clusters.get(k).map(|c| c.kind);
        let reset = match kind {
            Some(ClKind::Tab | ClKind::LineBreak) => {
                trailing = true;
                true
            }
            Some(ClKind::Space | ClKind::PageBreak | ClKind::ColumnBreak | ClKind::Marker) => trailing,
            _ => {
                trailing = false;
                false
            }
        };
        if reset && let Some(v) = levels.get_mut(i) {
            *v = para_level;
        }
    }
    if !rtl_para && levels.iter().all(|l| *l == 0) {
        return; // A left-to-right line of a paragraph with right-to-left text elsewhere.
    }
    let order = visual_order(&levels);
    let hyph = line.hyphen.map_or(0.0, |h| h.2);
    let mut w: Vec<f32> = (0..n).map(|i| line.xs.get(i + 1).zip(line.xs.get(i)).map_or(0.0, |(b, a)| b - a)).collect();
    if let Some(last) = w.last_mut() {
        *last -= hyph;
    }
    // Trailing spaces hang: they take no room in the line's width past its last
    // visible cluster — but only on an unstretched line whose base level is left to right.
    // A justified line stretches to fill the column including the trailing space, and a
    // right-to-left-base line keeps its trailing space in the line's width too: Word includes
    // it there (Round 27: excluding it moved a centred cover line 18.0 pt and six heading
    // lines a space or two right). Which side they hang on follows the visual order: a
    // left-to-right line in a right-to-left paragraph starts with its first visible cluster,
    // and counting the trailing space moved the whole line a space too far left (Round 27:
    // the English footnotes on p22/p23 sat 2.3 pt left of Word's — one trailing space's
    // width). A line of only spaces keeps the full width, so it still hangs at the start edge
    // as before.
    let last_content = order.iter().rposition(|&i| !matches!(pl.clusters.get(c0 + i).map(|c| c.kind), Some(ClKind::Space)));
    let total: f32 = if line.justified || base_level != 0 {
        w.iter().sum()
    } else {
        match last_content {
            Some(p) => order.iter().take(p + 1).map(|&i| w[i]).sum(),
            None => w.iter().sum(),
        }
    };
    let x0 = line.xs.first().copied().unwrap_or(0.0);
    let mut x = if rtl_para { width - x0 - total } else { x0 };
    let mut vis = vec![VisCl { x: 0.0, w: 0.0, level: para_level }; n];
    for &i in &order {
        if let (Some(v), Some(wi), Some(l)) = (vis.get_mut(i), w.get(i), levels.get(i)) {
            *v = VisCl { x, w: *wi, level: *l };
            x += *wi;
        }
    }
    line.vis = vis;
    let end = line.end_x();
    line.xs = line.vis.iter().map(|v| v.x).chain(std::iter::once(end)).collect();
}
