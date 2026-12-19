//! expect: clippy::unused_result_ok
//! AG-26: an error swallowed with `.ok();`.

use std::fs;

/// Writes a marker file.
pub fn write_marker(path: &str) {
    fs::write(path, "done").ok();
}
