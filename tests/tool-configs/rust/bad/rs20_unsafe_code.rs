//! expect: unsafe_code
//! RS-20: unsafe without a written justification.

/// Returns the first byte, or `None` for an empty slice.
#[must_use]
pub fn first(bytes: &[u8]) -> Option<u8> {
    if bytes.is_empty() {
        return None;
    }
    // SAFETY: the slice is not empty, checked above.
    Some(unsafe { *bytes.get_unchecked(0) })
}
