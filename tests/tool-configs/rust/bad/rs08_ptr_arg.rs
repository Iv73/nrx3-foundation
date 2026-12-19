//! expect: clippy::ptr_arg
//! RS-08: `&String` instead of `&str`.

/// Returns the length of a name.
#[must_use]
pub fn name_length(name: &String) -> usize {
    name.len()
}
