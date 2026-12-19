//! expect: clippy::allow_attributes
//! AG-27: suppressions use #[expect(..., reason = "...")]; an #[allow] would go stale without anyone noticing.

/// Builds a label from many parts.
#[allow(clippy::too_many_arguments, reason = "the label format has eight fixed parts")]
#[must_use]
pub fn label(a: u8, b: u8, c: u8, d: u8, e: u8, f: u8, g: u8, h: u8) -> String {
    format!("{a}{b}{c}{d}{e}{f}{g}{h}")
}
