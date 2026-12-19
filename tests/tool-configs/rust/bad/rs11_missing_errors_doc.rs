//! expect: clippy::missing_errors_doc
//! RS-11, RS-29: a public function returning Result does not document its errors.

use std::num::ParseIntError;

/// Parses a port number.
pub fn port(text: &str) -> Result<u16, ParseIntError> {
    text.parse()
}
