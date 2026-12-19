# Review checklist: Rust (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/rust-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading (no tool catches these)

- Unstable features (RS-21, MUST).
- `#[rustfmt::skip]` outside the guide's cases (RS-01).
- Module and file names, imports through the module, one module per `use` (RS-02, RS-04, RS-05).
- `Rc` / `Arc` where ownership or borrowing would do (RS-06); type aliases where a newtype is meant (RS-12).
- Traits defined only to organize code; option structs without `Default`, extension traits not ending in `Ext`
  (RS-14, RS-15).
- Library code: `Vec<T>` returned where an iterator would do (RS-09); public types used by other teams without
  `#[non_exhaustive]` (RS-16).
- Lifetime and generic parameter names (RS-19); missing explicit types (RS-25); long combinator chains (RS-26);
  string building (RS-27); macros or operator overloading without need (RS-28).

## Partly caught by tools (read for what they miss)

- `.clone()` used to dodge the borrow checker (RS-07).

## Caught by the tools the hooks run

`rustfmt` after each edit; `cargo fmt --check`, Clippy with the kit's lint tables (`Cargo.toml`, `clippy.toml`)
as errors, and `cargo machete` when installed, at stop. They check every rule marked `[tool]` in
`rust-dev.md`: glob imports, boolean parameters, panics and `unwrap`, `unsafe` documentation, `#[must_use]`,
public API docs (RS-03, RS-08, RS-10, RS-11, RS-13, RS-17, RS-18, RS-20, RS-22 to RS-24, RS-29).
