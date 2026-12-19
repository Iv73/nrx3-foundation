//! Amounts of money in cents, so no rounding error enters a total.

use std::fmt;
use std::iter::Sum;
use std::ops::Add;

/// Number of cents in one dollar.
const CENTS_PER_DOLLAR: u64 = 100;

/// An amount of money in cents.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Default)]
pub struct Cents(u64);

impl Cents {
    /// Creates an amount from a number of cents.
    #[must_use]
    pub const fn new(cents: u64) -> Self {
        Self(cents)
    }

    /// Returns the amount as a number of cents.
    #[must_use]
    pub const fn value(self) -> u64 {
        self.0
    }

    /// Multiplies the amount by a quantity, or returns `None` on overflow.
    #[must_use]
    pub const fn checked_mul(self, quantity: u32) -> Option<Self> {
        match self.0.checked_mul(quantity as u64) {
            Some(total) => Some(Self(total)),
            None => None,
        }
    }

    /// Returns the given percentage of the amount, rounded down.
    #[must_use]
    pub const fn percent(self, percent: u8) -> Self {
        const PERCENT_BASE: u64 = 100;
        Self(self.0 * percent as u64 / PERCENT_BASE)
    }
}

impl Add for Cents {
    type Output = Self;

    fn add(self, other: Self) -> Self {
        Self(self.0 + other.0)
    }
}

impl Sum for Cents {
    fn sum<I: Iterator<Item = Self>>(iter: I) -> Self {
        iter.fold(Self::default(), Add::add)
    }
}

impl fmt::Display for Cents {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(
            f,
            "${}.{:02}",
            self.0 / CENTS_PER_DOLLAR,
            self.0 % CENTS_PER_DOLLAR
        )
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn display_pads_cents_to_two_digits() {
        assert_eq!(Cents::new(1205).to_string(), "$12.05");
    }

    #[test]
    fn checked_mul_returns_none_on_overflow() {
        assert_eq!(Cents::new(u64::MAX).checked_mul(2), None);
    }

    #[test]
    fn percent_rounds_down() {
        let cases = [
            (Cents::new(999), 10, Cents::new(99)),
            (Cents::new(1000), 0, Cents::new(0)),
        ];
        for (amount, percent, expected) in cases {
            assert_eq!(amount.percent(percent), expected, "{percent}% of {amount}");
        }
    }

    #[test]
    fn sum_of_no_amounts_is_zero() {
        assert_eq!(std::iter::empty::<Cents>().sum::<Cents>(), Cents::default());
    }
}
