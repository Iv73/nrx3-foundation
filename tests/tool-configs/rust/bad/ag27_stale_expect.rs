//! expect: unfulfilled_lint_expectations
//! AG-16, AG-27: a suppression that no longer suppresses anything.

/// Adds two numbers.
#[expect(clippy::too_many_arguments, reason = "kept from an older signature")]
#[must_use]
pub const fn add(a: u32, b: u32) -> u32 {
    a + b
}
