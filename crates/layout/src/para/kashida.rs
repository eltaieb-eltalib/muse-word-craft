//! Kashida (tatweel) justification for Arabic text.
//!
//! Word justifies Arabic by elongating words with the tatweel (U+0640) as
//! well as widening spaces; this module is the eligibility side of that:
//! where a tatweel may be inserted, and how much slack it may take.
//! The rendering side (drawing the stretched tatweel) lives in
//! `display/lines.rs`, which emits the tatweel as a `Draw::Glyphs` item
//! with `x_scale`.
//!
//! A tatweel may be inserted at a cluster boundary only when the letter
//! before it joins forward and the letter after it joins backward (UAX #9
//! joining types). It must never split a joining word at a place where the
//! letters do not join, and never inside a non-joining sequence (digits,
//! Latin, punctuation). Combining marks (tashkeel) are transparent: the
//! base letter on either side decides.

use super::model::{ClKind, Cluster};

/// Unicode joining type (UAX #9, ArabicShaping.txt), reduced to what
/// kashida eligibility needs.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum JoiningType {
    /// Joins to both neighbours (most Arabic letters).
    Dual,
    /// Joins to the preceding letter only (alef, dal, reh, waw, ...).
    Right,
    /// Causes joining both ways (tatweel itself, ZWJ).
    Cause,
    /// Ignored when finding the base letter (combining marks).
    Transparent,
    /// Joins to neither neighbour (hamza, digits, Latin, punctuation, ZWNJ).
    NonJoining,
}

/// The joining type of a character, from the Arabic joining data
/// (Unicode ArabicShaping.txt). Letters not listed here are `NonJoining`:
/// the safe default — a missed kashida opportunity is invisible, a wrong
/// one would break a word's joining.
pub fn joining_type(c: char) -> JoiningType {
    let u = c as u32;
    // Transparent: combining marks (tashkeel and friends) — skipped when
    // finding the base letter on either side of a boundary.
    if matches!(u,
        0x0610..=0x061A | 0x064B..=0x065F | 0x0670 | 0x06D6..=0x06DC
        | 0x06DF..=0x06E8 | 0x06EA..=0x06ED | 0x08D3..=0x08FF | 0x0300..=0x036F
    ) {
        return JoiningType::Transparent;
    }
    // Join-causing: the tatweel itself and the zero-width joiner.
    if matches!(u, 0x0640 | 0x200D) {
        return JoiningType::Cause;
    }
    // Right-joining only: joins to the preceding letter, never to the
    // following one — no tatweel may follow these.
    if matches!(
        u,
        // Alef family.
        0x0622 | 0x0623 | 0x0624 | 0x0625 | 0x0627 | 0x0671 | 0x0672 | 0x0673
        | 0x0675 | 0x0676 | 0x0677
        // Teh marbuta, alef maksura.
        | 0x0629 | 0x0649
        // Dal / thal / reh / zain family.
        | 0x062F | 0x0630 | 0x0631 | 0x0632 | 0x0688
            ..=0x0699
        // Waw family.
        | 0x0648 | 0x06C4 | 0x06CF | 0x06D2 | 0x06D3 | 0x06D5 | 0x06EE | 0x06EF
        // Heh goal and friends.
        | 0x06C0 | 0x06C3 | 0x06CD
    ) {
        return JoiningType::Right;
    }
    // Dual-joining: the letters that join both ways.
    if matches!(u,
        // The main consonants.
        0x0626 | 0x0628 | 0x062A | 0x062B | 0x062C | 0x062D | 0x062E | 0x0633
        | 0x0634 | 0x0635 | 0x0636 | 0x0637 | 0x0638 | 0x0639 | 0x063A | 0x0641
        | 0x0642 | 0x0643 | 0x0644 | 0x0645 | 0x0646 | 0x0647 | 0x064A
        | 0x066E | 0x066F
        // Extended Arabic letters (dual-joining ones).
        | 0x0678..=0x0687 | 0x069A..=0x06BF | 0x06C1 | 0x06CC | 0x06CE
        | 0x06D0 | 0x06D1 | 0x06FA..=0x06FC | 0x06FF
        | 0x0750..=0x0758 | 0x075B..=0x077F | 0x08A0..=0x08FF
    ) {
        return JoiningType::Dual;
    }
    JoiningType::NonJoining
}

/// May this letter join to the following one (so a tatweel may follow it)?
pub fn joins_forward(c: char) -> bool {
    matches!(joining_type(c), JoiningType::Dual | JoiningType::Cause)
}

/// May this letter join to the preceding one (so a tatweel may precede it)?
pub fn joins_backward(c: char) -> bool {
    matches!(joining_type(c), JoiningType::Dual | JoiningType::Right | JoiningType::Cause)
}

/// The first base (non-transparent) letter of a string, if any.
fn first_base(s: &str) -> Option<char> {
    s.chars().find(|c| joining_type(*c) != JoiningType::Transparent)
}

/// The last base (non-transparent) letter of a string, if any.
fn last_base(s: &str) -> Option<char> {
    s.chars().rev().find(|c| joining_type(*c) != JoiningType::Transparent)
}

/// Whether a tatweel may be inserted between the two letters (the last
/// base letter of the text before the boundary, the first base letter of
/// the text after it).
pub fn kashida_between(before: &str, after: &str) -> bool {
    match (last_base(before), first_base(after)) {
        (Some(a), Some(b)) => joins_forward(a) && joins_backward(b),
        _ => false,
    }
}

/// For each cluster index `k`, whether a tatweel may be inserted between
/// cluster `k` and cluster `k + 1`. Only text clusters inside one word
/// qualify: both clusters must be `Text`, adjacent in the paragraph text
/// (no space, break or object between them), and their boundary letters
/// must join across the boundary. The last cluster never qualifies.
pub fn kashida_after_flags(text: &str, clusters: &[Cluster]) -> Vec<bool> {
    let mut flags = vec![false; clusters.len()];
    for k in 0..clusters.len().saturating_sub(1) {
        let (a, b) = (&clusters[k], &clusters[k + 1]);
        if a.kind != ClKind::Text || b.kind != ClKind::Text {
            continue;
        }
        // Adjacent in the paragraph text: one word, no gap between them.
        if a.end != b.start {
            continue;
        }
        let Some(before) = text.get(a.start..a.end) else { continue };
        let Some(after) = text.get(b.start..b.end) else { continue };
        flags[k] = kashida_between(before, after);
    }
    flags
}

/// How far one tatweel may stretch, as a multiple of its run's font size
/// (1 em). Word's kashida elongations are bounded; beyond this the slack
/// goes to the spaces instead.
pub const MAX_KASHIDA_PER_EM: f32 = 1.0;

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn joining_types_of_common_letters() {
        // Dual-joining consonants.
        for c in ['ب', 'ت', 'ث', 'ج', 'ح', 'خ', 'س', 'ش', 'ص', 'ض', 'ط', 'ظ', 'ع', 'غ', 'ف', 'ق', 'ك', 'ل', 'م', 'ن', 'ه', 'ي']
        {
            assert_eq!(joining_type(c), JoiningType::Dual, "{c}");
        }
        // Right-joining only: never join forward.
        for c in ['ا', 'أ', 'إ', 'آ', 'د', 'ذ', 'ر', 'ز', 'و', 'ؤ', 'ة', 'ى'] {
            assert_eq!(joining_type(c), JoiningType::Right, "{c}");
        }
        // Non-joining.
        assert_eq!(joining_type('ء'), JoiningType::NonJoining);
        assert_eq!(joining_type('5'), JoiningType::NonJoining);
        assert_eq!(joining_type('a'), JoiningType::NonJoining);
        // Join-causing and transparent.
        assert_eq!(joining_type('\u{640}'), JoiningType::Cause);
        assert_eq!(joining_type('\u{64B}'), JoiningType::Transparent); // fathatan
        assert_eq!(joining_type('\u{651}'), JoiningType::Transparent); // shadda
    }

    #[test]
    fn kashida_between_letters() {
        // Inside a joining word: valid.
        assert!(kashida_between("ع", "ر")); // ع joins forward, ر joins backward
        assert!(kashida_between("ب", "ي"));
        assert!(kashida_between("ل", "م"));
        // After a right-joining letter: invalid (it does not join forward).
        assert!(!kashida_between("ا", "ل"));
        assert!(!kashida_between("ر", "ب"));
        assert!(!kashida_between("و", "ا"));
        // Before a non-joining letter: invalid.
        assert!(!kashida_between("ب", "ء"));
        assert!(!kashida_between("ب", "5"));
        // Diacritics are transparent: the base letter decides.
        assert!(kashida_between("بَ", "ي")); // fatha on beh is skipped
        assert!(kashida_between("ع", "رَ"));
    }
}
