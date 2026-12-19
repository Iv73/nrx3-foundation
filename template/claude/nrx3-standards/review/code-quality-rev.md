# Review checklist: code quality (level 1, every language)

Rules and IDs: `.claude/rules/nrx3-standards/code-quality.md`. Severity: MUST is blocking, SHOULD without a written
reason is non-blocking. Dead code, scope, hidden problems and the Definition of Done are checked with
`agent-conduct-rev.md`.

## Check by reading (no tool catches these, or tools catch only part of them)

A rule marked `[tool: <languages>]` or `[tool, partly]` is read in full in the other languages, and for what the
tool misses in its own.

- Names: purpose clear without reading the body (CQ-01); magic numbers and sentinels (CQ-02).
- Routines: one purpose (CQ-06), mode-switching boolean parameters (CQ-07), hidden side effects (CQ-09).
- Trust boundaries: every external input validated (CQ-16).
- Code that continues from an impossible state (CQ-17), including a fallback (`??`, `||`, a default value) on a value
  that cannot be absent.
- Resources released on every path, error path included (CQ-20).
- Comments that no longer match the code (CQ-22).
- Duplicated knowledge: a rule, value or algorithm now lives in two places (CQ-23); a business value (delay, length,
  limit) typed into a translation instead of interpolated from its constant.
- A condition on business state (combination of fields, threshold, status test) written in a component, view,
  controller or endpoint instead of a named predicate of the business layer (CQ-35).
- Bug fixes without a test that reproduces the bug (CQ-30).
- Code the author could not explain, copied or generated (CQ-32): ask when in doubt.
- Tests: one behaviour each, named as one clause, assertions that all serve it; independent, deterministic, a
  shared resource (database, port, folder) isolated per run (CQ-33); normal, boundary and invalid inputs (CQ-34).
- User interface: a language convention (date, number, plural, separator) hand-coded outside the localization
  module (CQ-36); accessibility beyond what the lint sees: a custom control without keyboard support or label, an
  ARIA role used against its meaning (CQ-37); a refusal, warning or confirmation not announced to screen readers,
  a refused field not marked invalid (CQ-38).

## Caught by the tools the hooks run

Unused variables, imports and private members, unreachable code, and the rules marked `[tool]` in
`code-quality.md`, in the languages each mark names.
