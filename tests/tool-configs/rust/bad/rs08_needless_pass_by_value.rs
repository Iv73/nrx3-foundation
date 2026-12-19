//! expect: clippy::needless_pass_by_value
//! RS-07, RS-08: takes ownership of a value it only reads.

/// Returns the length of a name.
#[must_use]
pub fn name_length(name: String) -> usize {
    name.len()
}
