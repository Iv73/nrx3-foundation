//! expect: unused_imports
//! AG-16: an import nothing uses.

use std::collections::HashMap;

/// Says hello.
#[must_use]
pub const fn greeting() -> &'static str {
    "hello"
}
