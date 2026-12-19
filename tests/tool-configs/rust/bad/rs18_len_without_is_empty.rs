//! expect: clippy::len_without_is_empty
//! RS-18: len() without is_empty().

/// A list of tags.
#[derive(Debug, Default)]
pub struct Tags(Vec<String>);

impl Tags {
    /// Returns the number of tags.
    #[must_use]
    pub fn len(&self) -> usize {
        self.0.len()
    }
}
