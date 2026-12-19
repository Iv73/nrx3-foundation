//! expect: clippy::missing_safety_doc
//! RS-20: a public unsafe fn without its `# Safety` section.
#![expect(unsafe_code, reason = "fixture: checks the Safety section rule")]

/// Reads the first byte.
#[must_use]
pub unsafe fn first_unchecked(bytes: &[u8]) -> u8 {
    // SAFETY: the caller guarantees that `bytes` is not empty.
    unsafe { *bytes.get_unchecked(0) }
}
