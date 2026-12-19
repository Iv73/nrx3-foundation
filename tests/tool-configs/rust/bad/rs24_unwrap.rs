//! expect: clippy::unwrap_used
//! RS-24: unwrap() in production code.

/// Parses a port number.
///
/// # Panics
///
/// Panics if `text` is not a port number.
#[must_use]
pub fn port(text: &str) -> u16 {
    text.parse().unwrap()
}
