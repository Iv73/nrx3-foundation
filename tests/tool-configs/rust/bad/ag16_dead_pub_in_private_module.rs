//! expect: dead_code
//! AG-16: a `pub` function in a private module that is neither re-exported nor called (a dead export).

mod parsing {
    /// Parses a number.
    #[must_use]
    pub fn parse_count(text: &str) -> Option<u32> {
        text.parse().ok()
    }
}
