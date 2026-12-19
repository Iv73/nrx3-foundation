# Review checklist: Go (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/go-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading (no tool catches these)

- `panic` used for ordinary errors, `Must` helpers on user input (GO-19, MUST).
- Goroutines with no clear exit (GO-21, MUST); concurrency forced on callers (GO-22).
- `Get` prefixes, name length out of step with scope, repetition with the package name (GO-06, GO-07).
- Long lines wrapped instead of refactored (GO-08).
- Pointers passed only to save bytes (GO-26); generics without a real need (GO-27).
- Package-level state in libraries that controls behaviour for all clients (GO-30).
- Tests: failure messages without function, input, got and want; home-made assertion libraries (GO-31, GO-32).

## Partly caught by tools (read for what they miss)

- `import _` outside a `main` package or a test, `import .` (GO-12).

## Caught by the tools the hooks run

`gofmt` after each edit; `gofmt -l`, golangci-lint with the kit's `.golangci.yml` (includes `go vet`) and
`deadcode` at stop. They check every rule marked `[tool]` in `go-dev.md`: formatting, names and initialisms,
doc comments, error handling and error strings, contexts, copied mutexes, interfaces, `math/rand`, tests (GO-01
to GO-05, GO-09 to GO-11, GO-13 to GO-18, GO-20, GO-23 to GO-25, GO-28, GO-29, GO-33).
