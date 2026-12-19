//! expect: clippy::excessive_nesting
//! CQ-10: nesting deeper than the threshold instead of guard clauses.

/// Counts the even, non-zero values of the rows that start with a positive value.
#[must_use]
pub fn count(rows: &[Vec<i64>]) -> usize {
    let mut found = 0;
    for row in rows {
        if let Some(first) = row.first() {
            let positive = *first > 0;
            if positive {
                for value in row {
                    let even = value % 2 == 0;
                    if even {
                        let non_zero = *value != 0;
                        if non_zero {
                            found += 1;
                        }
                    }
                }
            }
        }
    }
    found
}
