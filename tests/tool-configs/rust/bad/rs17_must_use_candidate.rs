//! expect: clippy::must_use_candidate
//! RS-17: a pure public function without #[must_use].

/// Adds two numbers.
pub const fn add(a: u32, b: u32) -> u32 {
    a + b
}
