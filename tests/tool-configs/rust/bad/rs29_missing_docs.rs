//! expect: missing_docs
//! RS-29: an undocumented public function.

#[must_use]
pub const fn add(a: u32, b: u32) -> u32 {
    a + b
}
