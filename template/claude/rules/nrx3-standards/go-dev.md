---
paths:
  - "**/*.go"
---

# nrx3 standards, level 2: Go (developer)

Applies to every `.go` file, on top of `code-quality.md`. MUST and SHOULD as defined there; sources in
`.claude/nrx3-standards/SOURCES.md`. Main source: the Google Go Style Guide, in three parts: Guide [GO-GUIDE],
Decisions [GO-DEC] and Best Practices [GO-BP]. When the guide is silent, follow the code around you (local
consistency) [GO-GUIDE].

**Tool-enforced, do not do by hand:** `gofmt` formatting (the hook runs it after each edit), then golangci-lint with
the kit's `.golangci.yml` (includes `go vet`) and `deadcode` before you stop. Rules marked `[tool]` are theirs.

## Formatting and names

- **GO-01** [tool] MUST: Every file is formatted by `gofmt`. [GO-GUIDE]
- **GO-02** [tool] MUST: Multi-word names use MixedCaps or mixedCaps, never underscores, constants included (`MaxLength`,
  not `MAX_LENGTH`). Exceptions are the guide's: test package `_test` suffix, generated code. [GO-GUIDE] [GO-DEC]
- **GO-03** [tool] MUST: Package names are short, lowercase letters and digits only, unbroken (`tabwriter`). No `util`,
  `helper` or `common` package names. [GO-DEC] [GO-BP]
- **GO-04** [tool] MUST: Receiver names are short (one or two letters), an abbreviation of the type, the same on every
  method of the type, never `this`, `self` or `_`. [GO-DEC]
- **GO-05** [tool] MUST: Initialisms keep one case: `URL` or `url`, `ID`, `DB`; never `Url` or `Id`. [GO-DEC]
- **GO-06** SHOULD: No `Get` prefix on getters (`Counts`, not `GetCounts`) unless the concept is a "get" (HTTP GET).
  [GO-DEC]
- **GO-07** SHOULD: Name length grows with scope size and shrinks with frequency of use. Avoid repetition with the
  package name, the type or the surrounding context (`widget.New`, not `widget.NewWidget`). [GO-DEC]
- **GO-08** SHOULD: No fixed line length. If a line feels too long, refactor rather than wrap; keep function
  signatures and `if` conditions on one line. [GO-GUIDE] [GO-DEC]

## Comments and imports

- **GO-09** [tool] MUST: Every exported top-level name has a doc comment: full sentences beginning with the name. Unexported
  declarations with unobvious behaviour get one too. [GO-DEC]
- **GO-10** [tool] MUST: One package comment per package, immediately above the `package` clause with no blank line.
  [GO-DEC]
- **GO-11** [tool] SHOULD: Imports in two groups, standard library first, then other packages. Rename an import only to
  avoid a collision or an unclear name. [GO-DEC]
- **GO-12** [tool, partly] MUST: `import _` only in a `main` package or a test. Never `import .`. [GO-DEC]

## Errors

- **GO-13** [tool] MUST: A function that can fail returns `error` as its last result, and `nil` on success. [GO-DEC]
- **GO-14** [tool] MUST: Handle every error deliberately: handle it, return it, or (exceptionally) stop the program. Discard
  one with `_` only when the callee is documented never to fail, with a comment saying so. [GO-DEC]
- **GO-15** [tool] MUST: Error strings are not capitalized and do not end with punctuation. [GO-DEC]
- **GO-16** [tool] SHOULD: No in-band error values (`-1`, `""`, `nil` meaning "failed"); return an extra `bool` or `error`.
  [GO-DEC]
- **GO-17** [tool] SHOULD: Indent the error flow: handle the error first and return, keep the normal path unindented.
  [GO-DEC]
- **GO-18** [tool] SHOULD: When adding context to an error, use `%w` only if callers should inspect the wrapped error
  (otherwise `%v`), and put `%w` at the end of the message. [GO-BP]
- **GO-19** MUST: No `panic` for normal error handling. `MustXxx` helpers only at program start-up, never on user
  input. [GO-DEC]

## Language

- **GO-20** [tool] MUST: `context.Context` is the first parameter of any function that takes one (exceptions: HTTP handlers
  and streaming RPCs use the request's context; tests use `t.Context()`). No custom context types. [GO-DEC]
- **GO-21** MUST: When you start a goroutine, make it clear when and how it exits; no goroutine leaks. [GO-DEC]
- **GO-22** SHOULD: Prefer synchronous functions; let callers add concurrency. [GO-DEC]
- **GO-23** [tool] MUST: Never copy a struct that contains synchronization objects (`sync.Mutex`) or that its package does
  not mean to be copied. [GO-DEC]
- **GO-24** [tool] SHOULD: Define an interface only when there is a real need. The consumer package defines it with the
  methods it uses; do not export it without reason. [GO-DEC] [GO-BP]
- **GO-25** [tool] SHOULD: Struct literals of types from other packages name their fields. [GO-DEC]
- **GO-26** SHOULD: Do not pass pointers just to save a few bytes. [GO-DEC]
- **GO-27** SHOULD: Use generics only where they meet a real requirement better than slices, maps and interfaces.
  [GO-DEC]
- **GO-28** [tool] SHOULD: Use `any` rather than `interface{}`; use `%q` to print quoted strings; no redundant `break` at the
  end of a `switch` case. [GO-DEC]
- **GO-29** [tool] MUST: Use `crypto/rand`, never `math/rand`, to generate keys, even throwaway ones. [GO-DEC]
- **GO-30** SHOULD: Libraries do not expose package-level state that controls behaviour for all clients; let clients
  create instances. [GO-BP]

## Tests

- **GO-31** SHOULD: Failure messages let someone diagnose without reading the test: function, input, got before
  want (`YourFunc(%v) = %v, want %v`). [GO-DEC]
- **GO-32** SHOULD: No home-made assertion libraries; use the standard `testing` package and compare whole
  structures (with a diff for large output). [GO-DEC]
- **GO-33** [tool] SHOULD: Keep going after a failure: `t.Error`, not `t.Fatal`, except when setup fails or inside a `t.Run`
  subtest that cannot continue. Never call `t.Fatal` from another goroutine. Use table-driven tests for many similar
  cases, with readable subtest names, never the row index. [GO-DEC] [GO-BP]
