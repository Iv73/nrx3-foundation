//! expect: clippy::wildcard_imports
//! RS-03: a glob import.

use std::collections::*;

/// Counts distinct words.
#[must_use]
pub fn distinct(words: &[&str]) -> usize {
    words.iter().collect::<HashSet<_>>().len()
}
