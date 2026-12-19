//! expect: clippy::implicit_clone
//! RS-07: copies an owned String through to_owned().

/// Returns the title followed by its upper-case form.
#[must_use]
pub fn title_and_shout(title: &str) -> (String, String) {
    let owned = title.to_owned();
    let mut copy = owned.to_owned();
    copy.make_ascii_uppercase();
    (owned, copy)
}
