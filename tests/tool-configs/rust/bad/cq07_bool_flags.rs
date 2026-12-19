//! expect: clippy::fn_params_excessive_bools
//! CQ-07, RS-10: boolean parameters that switch the routine's mode.

/// Formats a name.
#[must_use]
pub fn format_name(name: &str, upper: bool, trim: bool) -> String {
    let name = if trim { name.trim() } else { name };
    if upper { name.to_uppercase() } else { name.to_owned() }
}
