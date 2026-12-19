//! expect: clippy::undocumented_unsafe_blocks
//! RS-20: an allowed unsafe block without its SAFETY comment.
#![expect(unsafe_code, reason = "fixture: checks the SAFETY comment rule")]

/// Returns the first byte, or `None` for an empty slice.
#[must_use]
pub fn first(bytes: &[u8]) -> Option<u8> {
    if bytes.is_empty() {
        return None;
    }
    Some(unsafe { *bytes.get_unchecked(0) })
}
