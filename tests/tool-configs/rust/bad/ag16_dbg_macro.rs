//! expect: clippy::dbg_macro
//! AG-16: a debugging leftover.

/// Doubles a number.
#[must_use]
pub fn double(value: u32) -> u32 {
    dbg!(value * 2)
}
