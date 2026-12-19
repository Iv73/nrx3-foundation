//! expect: unused_must_use
//! AG-26: an error swallowed by ignoring the Result.

use std::fs;

/// Writes a marker file.
pub fn write_marker(path: &str) {
    fs::write(path, "done");
}
