//! expect: clippy::derivable_impls
//! RS-13: a manual Default impl that #[derive] can replace.

/// Request options.
#[derive(Debug)]
pub struct Options {
    /// Number of retries.
    pub retries: u8,
}

impl Default for Options {
    fn default() -> Self {
        Self { retries: 0 }
    }
}
