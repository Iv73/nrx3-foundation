//! expect: clippy::return_self_not_must_use, clippy::must_use_candidate
//! RS-17: a builder method returning Self without #[must_use] (it is also pure, so must_use_candidate fires too).

/// Request options.
#[derive(Debug, Clone, Default)]
pub struct Options {
    retries: u8,
}

impl Options {
    /// Sets the number of retries.
    pub fn retries(mut self, retries: u8) -> Self {
        self.retries = retries;
        self
    }

    /// Returns the number of retries.
    #[must_use]
    pub const fn retry_count(&self) -> u8 {
        self.retries
    }
}
