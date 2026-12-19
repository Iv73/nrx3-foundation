//! expect: clippy::missing_panics_doc
//! RS-11, RS-29: a public function that can panic does not say so.

/// Parses a port number.
#[must_use]
pub fn port(text: &str) -> u16 {
    text.parse().expect("caller passes a validated port")
}
