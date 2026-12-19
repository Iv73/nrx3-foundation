//! expect: unused_variables
//! AG-16: a variable computed and never read.

/// Returns the length of a name.
#[must_use]
pub fn name_length(name: &str) -> usize {
    let trimmed = name.trim();
    name.len()
}
