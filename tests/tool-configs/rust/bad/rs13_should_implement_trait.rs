//! expect: clippy::should_implement_trait
//! RS-13: an inherent from_str instead of the FromStr trait.

/// A colour.
#[derive(Debug, PartialEq, Eq)]
pub struct Colour(String);

impl Colour {
    /// Parses a colour name.
    ///
    /// # Errors
    ///
    /// Returns an error when the name is empty.
    pub fn from_str(name: &str) -> Result<Self, String> {
        if name.is_empty() { Err("empty colour".to_owned()) } else { Ok(Self(name.to_owned())) }
    }
}
