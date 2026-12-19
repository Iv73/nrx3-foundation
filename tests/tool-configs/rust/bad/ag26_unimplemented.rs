//! expect: clippy::unimplemented
//! AG-26: a placeholder left in the code.

/// Computes the tax on an amount.
#[must_use]
pub fn tax(amount: u64) -> u64 {
    if amount == 0 {
        return 0;
    }
    unimplemented!()
}
