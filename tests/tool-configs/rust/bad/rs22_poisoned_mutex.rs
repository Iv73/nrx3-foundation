//! expect: clippy::disallowed_methods
//! RS-22: reaching inside a poisoned mutex.

use std::sync::Mutex;

/// Increments a shared counter.
pub fn increment(counter: &Mutex<u32>) {
    let mut guard = counter.lock().unwrap_or_else(std::sync::PoisonError::into_inner);
    *guard += 1;
}
