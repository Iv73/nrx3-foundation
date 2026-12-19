//! expect: E0133
//! Rust reports the unsafe_op_in_unsafe_fn lint under the error code E0133.
//! RS-20: an unsafe operation in an unsafe fn without its own unsafe block.
#![expect(unsafe_code, reason = "fixture: checks unsafe blocks inside unsafe fns")]

/// Reads the first byte.
///
/// # Safety
///
/// `bytes` must not be empty.
#[must_use]
pub unsafe fn first_unchecked(bytes: &[u8]) -> u8 {
    *bytes.get_unchecked(0)
}
