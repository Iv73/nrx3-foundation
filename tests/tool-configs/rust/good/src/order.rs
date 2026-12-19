//! Order lines read from text, and the total of an order under a discount policy.

use std::fmt;
use std::str::FromStr;

use crate::money::Cents;

/// Separator between the fields of an order line: `sku;quantity;unit_price_cents`.
const FIELD_SEPARATOR: char = ';';

/// One line of an order.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct OrderLine {
    sku: String,
    quantity: u32,
    unit_price: Cents,
}

impl OrderLine {
    /// Creates an order line.
    #[must_use]
    pub fn new(sku: impl Into<String>, quantity: u32, unit_price: Cents) -> Self {
        Self {
            sku: sku.into(),
            quantity,
            unit_price,
        }
    }

    /// Returns the product code.
    #[must_use]
    pub fn sku(&self) -> &str {
        &self.sku
    }

    /// Returns the price of the line, or `None` when it does not fit in a `u64`.
    #[must_use]
    pub const fn subtotal(&self) -> Option<Cents> {
        self.unit_price.checked_mul(self.quantity)
    }
}

/// Why a text line is not a valid order line.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum ParseOrderLineError {
    /// The line does not have exactly three fields.
    WrongFieldCount(usize),
    /// The SKU field is empty.
    EmptySku,
    /// The quantity is not a positive whole number.
    InvalidQuantity(String),
    /// The unit price is not a whole number of cents.
    InvalidPrice(String),
}

impl fmt::Display for ParseOrderLineError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::WrongFieldCount(count) => write!(f, "expected 3 fields, found {count}"),
            Self::EmptySku => write!(f, "the SKU is empty"),
            Self::InvalidQuantity(text) => write!(f, "invalid quantity: {text:?}"),
            Self::InvalidPrice(text) => write!(f, "invalid price: {text:?}"),
        }
    }
}

impl std::error::Error for ParseOrderLineError {}

impl FromStr for OrderLine {
    type Err = ParseOrderLineError;

    fn from_str(line: &str) -> Result<Self, Self::Err> {
        let fields: Vec<&str> = line.split(FIELD_SEPARATOR).map(str::trim).collect();
        let [sku, quantity, price] = fields[..] else {
            return Err(ParseOrderLineError::WrongFieldCount(fields.len()));
        };
        if sku.is_empty() {
            return Err(ParseOrderLineError::EmptySku);
        }
        let quantity = quantity
            .parse::<u32>()
            .ok()
            .filter(|&value| value > 0)
            .ok_or_else(|| ParseOrderLineError::InvalidQuantity(quantity.to_owned()))?;
        let unit_price = price
            .parse::<u64>()
            .map_err(|_| ParseOrderLineError::InvalidPrice(price.to_owned()))?;
        Ok(Self::new(sku, quantity, Cents::new(unit_price)))
    }
}

/// How an order total is discounted.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub enum DiscountPolicy {
    /// No discount.
    #[default]
    None,
    /// A percentage off the whole order once its total reaches a threshold.
    PercentAbove {
        /// Minimum total for the discount to apply.
        threshold: Cents,
        /// Percentage taken off, from 0 to 100.
        percent: u8,
    },
}

/// An order: its lines and the discount policy that applies to it.
#[derive(Debug, Clone, Default)]
pub struct Order {
    lines: Vec<OrderLine>,
    policy: DiscountPolicy,
}

impl Order {
    /// Creates an empty order with the given discount policy.
    #[must_use]
    pub const fn new(policy: DiscountPolicy) -> Self {
        Self {
            lines: Vec::new(),
            policy,
        }
    }

    /// Adds a line to the order.
    pub fn add_line(&mut self, line: OrderLine) {
        self.lines.push(line);
    }

    /// Returns the lines of the order, in the order they were added.
    pub fn lines(&self) -> impl Iterator<Item = &OrderLine> {
        self.lines.iter()
    }

    /// Returns the total after discount, or `None` when the total does not fit in a `u64`.
    #[must_use]
    pub fn total(&self) -> Option<Cents> {
        let mut gross = Cents::default();
        for line in &self.lines {
            gross = Cents::new(gross.value().checked_add(line.subtotal()?.value())?);
        }
        let discount = match self.policy {
            DiscountPolicy::PercentAbove { threshold, percent } if gross >= threshold => {
                gross.percent(percent)
            }
            DiscountPolicy::PercentAbove { .. } | DiscountPolicy::None => Cents::default(),
        };
        Some(Cents::new(gross.value() - discount.value()))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn line(text: &str) -> OrderLine {
        text.parse().unwrap()
    }

    #[test]
    fn parses_a_valid_line() {
        assert_eq!(
            line(" ABC-1 ; 3 ; 250 "),
            OrderLine::new("ABC-1", 3, Cents::new(250))
        );
    }

    #[test]
    fn rejects_invalid_lines() {
        let cases = [
            ("ABC;1", ParseOrderLineError::WrongFieldCount(2)),
            (" ;1;250", ParseOrderLineError::EmptySku),
            (
                "ABC;0;250",
                ParseOrderLineError::InvalidQuantity("0".to_owned()),
            ),
            (
                "ABC;1;2.50",
                ParseOrderLineError::InvalidPrice("2.50".to_owned()),
            ),
        ];
        for (text, expected) in cases {
            assert_eq!(text.parse::<OrderLine>(), Err(expected), "input {text:?}");
        }
    }

    #[test]
    fn discount_applies_at_the_threshold() {
        let policy = DiscountPolicy::PercentAbove {
            threshold: Cents::new(1000),
            percent: 10,
        };
        let mut order = Order::new(policy);
        order.add_line(line("A;4;250"));
        assert_eq!(order.total(), Some(Cents::new(900)));
    }

    #[test]
    fn total_is_none_on_overflow() {
        let mut order = Order::default();
        order.add_line(OrderLine::new("A", 2, Cents::new(u64::MAX)));
        assert_eq!(order.total(), None);
    }
}
