//! expect: clippy::match_same_arms
//! CQ-23: two match arms with the same body.

/// A day of the week.
#[derive(Debug, Clone, Copy)]
pub enum Day {
    /// Monday.
    Monday,
    /// Saturday.
    Saturday,
    /// Sunday.
    Sunday,
}

/// Returns the opening hour of the shop.
#[must_use]
pub fn opening_hour(day: Day) -> u8 {
    match day {
        Day::Monday => 9,
        Day::Saturday => 10,
        Day::Sunday => 10,
    }
}
