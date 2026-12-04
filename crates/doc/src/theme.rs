//! Theme fonts: resolving a run's `w:cstheme` / `w:eastAsiaTheme` slot through the document's
//! theme, the way Word does when it lays text out.
//!
//! The docx reader (craft-libs) keeps the theme's font scheme in the document passthrough
//! under the key `wordcraft:theme.fonts`, one line per face:
//! `{major|minor}\t{face|script}\t{cs|ea|<script>}\t<typeface>`. The Latin faces
//! (`a:latin`) live in `Settings::major_font` / `minor_font`. The reader resolves the Latin
//! theme slots (`w:asciiTheme`, `w:hAnsiTheme`) into the run's `font` at read time, so this
//! module only resolves the complex-script and East Asian slots, which the reader keeps as
//! slots (`CharProps::font_cs_theme`, `font_ea_theme`) for the layout to resolve.
//!
//! Resolution mirrors craft-libs' `bidi_theme_font` (measured in Word for Mac): a `…Bidi`
//! slot takes the theme's font for the script of the settings' `w:themeFontLang/@w:bidi` (its
//! `a:latin` for a Latin script), else the theme's `a:cs`, else Times New Roman; with no bidi
//! language, Times New Roman whatever the theme says. WordCraft has no theme font language in
//! the model, so the caller passes the script of the run's text (ISO 15924, e.g. `"Arab"`);
//! for the documents this matters for, the text's script is the script Word resolves by.
//! When the document carries no theme fonts at all, there is nothing to resolve through and
//! this returns `None` (the named font keeps the line height, as before).

use crate::props::ThemeFont;
use crate::{Document, Settings};

/// The passthrough key the docx reader keeps the theme's font scheme under.
pub const THEME_FONTS_KEY: &str = "wordcraft:theme.fonts";

/// The font a `…Bidi` theme slot falls back to (craft-libs' `BIDI_THEME_FALLBACK_FONT`,
/// measured in Word): Times New Roman.
pub const BIDI_THEME_FALLBACK_FONT: &str = "Times New Roman";

/// A document's theme fonts, parsed from the passthrough: the `a:cs` / `a:ea` faces and the
/// per-script faces (`a:font script="Arab"`), for the major (headings) and minor (body) fonts.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct ThemeFonts {
    /// The theme's `a:cs` face (`""` when the theme names none).
    pub major_cs: String,
    pub minor_cs: String,
    /// The theme's `a:ea` face (`""` when the theme names none).
    pub major_ea: String,
    pub minor_ea: String,
    /// Per-script faces (`(script, typeface)`, script an ISO 15924 code such as `"Arab"`).
    pub major_scripts: Vec<(String, String)>,
    pub minor_scripts: Vec<(String, String)>,
}

impl ThemeFonts {
    /// The theme fonts of `doc`, or `None` when the document carries no theme font scheme
    /// (a document the reader never saw a theme for, or one not read from a .docx file).
    pub fn from_document(doc: &Document) -> Option<ThemeFonts> {
        let bytes = doc.passthrough.get(THEME_FONTS_KEY)?;
        let text = std::str::from_utf8(bytes).ok()?;
        let mut fonts = ThemeFonts::default();
        let mut any = false;
        for line in text.lines() {
            let mut parts = line.split('\t');
            let (Some(which), Some(kind), Some(name), Some(face)) = (parts.next(), parts.next(), parts.next(), parts.next()) else { continue };
            if face.is_empty() {
                continue;
            }
            let major = match which {
                "major" => true,
                "minor" => false,
                _ => continue,
            };
            match kind {
                "face" => match name {
                    "cs" => {
                        if major {
                            fonts.major_cs = face.to_string();
                        } else {
                            fonts.minor_cs = face.to_string();
                        }
                        any = true;
                    }
                    "ea" => {
                        if major {
                            fonts.major_ea = face.to_string();
                        } else {
                            fonts.minor_ea = face.to_string();
                        }
                        any = true;
                    }
                    _ => {}
                },
                "script" => {
                    if major {
                        fonts.major_scripts.push((name.to_string(), face.to_string()));
                    } else {
                        fonts.minor_scripts.push((name.to_string(), face.to_string()));
                    }
                    any = true;
                }
                _ => {}
            }
        }
        any.then_some(fonts)
    }

    /// The font `slot` names for `script` (an ISO 15924 code such as `"Arab"`, or `None` when
    /// no bidi language is known): `Some(name)` when the theme resolves the slot, `None` when
    /// it does not (a Latin slot, whose font the reader already resolved into the run's
    /// `font`, or an East Asian slot the theme names no face for).
    pub fn resolve(&self, slot: ThemeFont, script: Option<&str>, settings: &Settings) -> Option<String> {
        let major = slot.is_major();
        if slot.is_bidi() {
            let (cs, scripts) = if major { (&self.major_cs, &self.major_scripts) } else { (&self.minor_cs, &self.minor_scripts) };
            let named = |f: &str| (!f.is_empty()).then(|| f.to_string());
            let Some(script) = script else { return Some(BIDI_THEME_FALLBACK_FONT.to_string()) };
            let by_script = if script == "Latn" {
                named(if major { &settings.major_font } else { &settings.minor_font })
            } else {
                scripts.iter().find(|(s, _)| s == script).and_then(|(_, f)| named(f))
            };
            Some(by_script.or_else(|| named(cs)).unwrap_or_else(|| BIDI_THEME_FALLBACK_FONT.to_string()))
        } else if matches!(slot, ThemeFont::MajorEastAsia | ThemeFont::MinorEastAsia) {
            let ea = if major { &self.major_ea } else { &self.minor_ea };
            (!ea.is_empty()).then(|| ea.clone())
        } else {
            None
        }
    }
}

impl Document {
    /// The font a theme slot (`w:cstheme`, `w:eastAsiaTheme`) names for `script` (an ISO 15924
    /// code such as `"Arab"`, or `None` when no bidi language is known), resolved through the
    /// document's theme the way Word does: the theme's per-script font, else its `a:cs`, else
    /// Times New Roman for a `…Bidi` slot. `None` when the document carries no theme fonts, or
    /// the slot is one the reader already resolved (a Latin slot).
    pub fn theme_font(&self, slot: ThemeFont, script: Option<&str>) -> Option<String> {
        ThemeFonts::from_document(self)?.resolve(slot, script, &self.settings)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn doc_with_theme(lines: &str) -> Document {
        let mut doc = Document::new();
        doc.passthrough.insert(THEME_FONTS_KEY.into(), std::sync::Arc::new(lines.as_bytes().to_vec()));
        doc
    }

    /// The Office theme of the SM thesis: majorBidi/Arab is Times New Roman, major Latin is
    /// Aptos Display, no `a:cs` face.
    #[test]
    fn major_bidi_arab_resolves_to_times_new_roman() {
        let mut doc = doc_with_theme("major\tscript\tArab\tTimes New Roman\nmajor\tscript\tHebr\tTimes New Roman\n");
        doc.settings.major_font = "Aptos Display".to_string();
        assert_eq!(doc.theme_font(ThemeFont::MajorBidi, Some("Arab")), Some("Times New Roman".to_string()));
        assert_eq!(doc.theme_font(ThemeFont::MajorBidi, Some("Hebr")), Some("Times New Roman".to_string()));
        // A script the theme names no font for falls back to Times New Roman, not the named font.
        assert_eq!(doc.theme_font(ThemeFont::MajorBidi, Some("Thai")), Some("Times New Roman".to_string()));
        // No bidi language: Times New Roman whatever the theme says.
        assert_eq!(doc.theme_font(ThemeFont::MajorBidi, None), Some("Times New Roman".to_string()));
        // A Latin script takes the theme's Latin face.
        assert_eq!(doc.theme_font(ThemeFont::MajorBidi, Some("Latn")), Some("Aptos Display".to_string()));
    }

    /// The `a:cs` face is the fallback when the theme names no font for the script.
    #[test]
    fn bidi_falls_back_to_the_theme_cs_face() {
        let doc = doc_with_theme("major\tface\tcs\tTraditional Arabic\nmajor\tscript\tHebr\tTimes New Roman\n");
        assert_eq!(doc.theme_font(ThemeFont::MajorBidi, Some("Arab")), Some("Traditional Arabic".to_string()));
        assert_eq!(doc.theme_font(ThemeFont::MinorBidi, Some("Arab")), Some("Times New Roman".to_string()));
    }

    /// No theme fonts in the document: nothing to resolve through.
    #[test]
    fn no_theme_means_no_override() {
        let doc = Document::new();
        assert_eq!(doc.theme_font(ThemeFont::MajorBidi, Some("Arab")), None);
        assert_eq!(doc.theme_font(ThemeFont::MajorEastAsia, Some("Arab")), None);
    }

    /// A Latin slot is already resolved by the reader into the run's font.
    #[test]
    fn latin_slots_are_not_resolved_here() {
        let doc = doc_with_theme("major\tscript\tArab\tTimes New Roman\n");
        assert_eq!(doc.theme_font(ThemeFont::MajorAscii, Some("Arab")), None);
        assert_eq!(doc.theme_font(ThemeFont::MinorHAnsi, Some("Latn")), None);
    }

    /// An East Asian slot resolves to the theme's `a:ea` face, when it names one.
    #[test]
    fn east_asia_slot_resolves_to_the_theme_ea_face() {
        let doc = doc_with_theme("minor\tface\tea\tMS Mincho\n");
        assert_eq!(doc.theme_font(ThemeFont::MinorEastAsia, Some("Jpan")), Some("MS Mincho".to_string()));
        assert_eq!(doc.theme_font(ThemeFont::MajorEastAsia, Some("Jpan")), None);
    }
}
