//! expect: clippy::let_underscore_must_use
//! AG-26: an error swallowed with `let _ =`.

use std::fs;

/// Writes a marker file.
pub fn write_marker(path: &str) {
    let _ = fs::write(path, "done");
}
