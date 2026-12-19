//! expect: clippy::too_many_arguments
//! CQ-08: a long parameter list.

/// Builds a label from many parts.
#[must_use]
pub fn label(a: u8, b: u8, c: u8, d: u8, e: u8, f: u8, g: u8, h: u8) -> String {
    format!("{a}{b}{c}{d}{e}{f}{g}{h}")
}
