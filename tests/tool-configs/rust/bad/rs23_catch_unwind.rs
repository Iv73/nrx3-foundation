//! expect: clippy::disallowed_methods
//! RS-23: catching a panic.

/// Runs a job and reports whether it panicked.
#[must_use]
pub fn survived(job: fn()) -> bool {
    std::panic::catch_unwind(job).is_ok()
}
