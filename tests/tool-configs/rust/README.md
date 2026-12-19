# Rust tool configuration: proof fixtures

Proves that `tool-configs/rust/` (the `cargo-lints.toml` tables, `clippy.toml`, `rustfmt.toml`) does what it claims:

- `good/`: a small, idiomatic crate (library, binary, unit tests, an integration test) that must pass
  `cargo fmt --check` and `cargo clippy --all-targets -- -D warnings` with zero findings.
- `bad/*.rs`: one violation per file. Line 1 lists the lint codes the file must produce
  (`//! expect: code[, code...]`); line 2 names the kit rule. The check requires exactly those codes and no other,
  so each fixture also proves the configuration is precise.
- Unused dependency (AG-16): if `cargo-machete` is on PATH, the check builds a crate with an unused path dependency
  (must fail) and runs `cargo-machete` on the good crate (must pass). Without it, this check is reported as SKIP.

`good/` and `bad/` have no `Cargo.toml` on purpose: `check.py` assembles each scratch crate from the kit files
(package header + `cargo-lints.toml`, `clippy.toml` and `rustfmt.toml` copied next to it), so the test always checks
the configuration the kit ships.

## Run

Requirements: Rust stable with Clippy and rustfmt (checked with Rust 1.98.1, Clippy 0.1.98, rustfmt 1.9.0), Python 3.

```sh
rustup component add clippy rustfmt
cargo install cargo-machete --locked          # optional; checked with 0.10.1
python tests/tool-configs/rust/check.py       # from the kit root
python tests/tool-configs/rust/check.py --keep   # keep the scratch crates to inspect them
```

Expected end of output: `38 passed, 0 failed` (37 without cargo-machete, plus one SKIP line). Exit code 0 on success,
1 on any failure (the failing fixture's compiler output is printed).

Manual check of one fixture, from an empty folder:

```sh
cargo new --lib probe && cd probe
cat <kit>/tool-configs/rust/cargo-lints.toml >> Cargo.toml
cp <kit>/tool-configs/rust/clippy.toml <kit>/tool-configs/rust/rustfmt.toml .
cp <kit>/tests/tool-configs/rust/bad/rs24_unwrap.rs src/lib.rs
cargo clippy --all-targets -- -D warnings     # fails with clippy::unwrap_used
```

## Adding a fixture

Add `bad/<rule-id>_<what>.rs` whose first line is `//! expect: <code>` (`//!` lines also serve as the crate
documentation `missing_docs` requires). Keep everything else in the file clean: document public items, add
`#[must_use]` to pure public functions, so only the intended code fires.

The fixtures in `bad/` contain deliberate violations, including a suppression without a reason
(`ag27_allow_without_reason.rs`). Do not copy them into a project that runs the kit's hooks.
