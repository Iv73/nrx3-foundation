---
paths:
  - "**/*.{cs,go,rs,ts,tsx,mts,cts,js,jsx,mjs,cjs,sql}"
---

# nrx3 standards, level 1: code quality (every language)

This file loads when you read or edit a code file. Apply it together with `AGENTS.md` (always loaded), the
language file for that file (`*-dev.md` in this folder) and, for design work, the `architecture-design` skill. Dead
code, scope, hidden problems and the Definition of Done are ruled once, in `AGENTS.md`.

- **MUST**: required. A violation blocks the review. **SHOULD**: strong default. Deviate only with a reason written
  in a code comment or in the pull request.
- Tags in brackets name the source. The full list is in `.claude/nrx3-standards/SOURCES.md`. `[nrx3]` marks a kit
  decision that is not taken from a published source.
- **Precedence when two rules conflict:** 1) the project's accepted decisions (ADRs, `docs.decisions`) and explicit human
  decisions; 2) `AGENTS.md`; 3) the language file; 4) this file; 5) the style of the surrounding code. Name the
  conflict in the pull request.
- **Formatting belongs to the tools.** The hooks run the formatter after each edit and the linters before you stop.
  Never hand-format against the formatter, never disable a linter rule to get green without a written reason.

## Names

- **CQ-01** MUST: Names reveal purpose. A reader knows what a variable holds or what a routine does without reading
  its body. [CC] [CLEAN]
- **CQ-02** [tool: TS, C#, Go] MUST: No magic numbers or unexplained sentinel values. Use named constants that state the meaning and,
  where relevant, the unit. HTTP status codes (`404`) are names in their own right; the TS lint accepts the
  common ones. [CC] [CLEAN] [RFC9110]
- **CQ-03** SHOULD: Names are pronounceable and searchable, with no type encodings or prefixes beyond what the
  language file requires. [CLEAN]
- **CQ-04** SHOULD: Make meaningful distinctions: no `data1` / `data2`, no `info` next to `data` for the same thing.
  [CLEAN]
- **CQ-05** SHOULD: One word per concept across the codebase, taken from the project glossary when there is one.
  [CLEAN] [PP]

## Routines (functions, methods)

- **CQ-06** MUST: One routine, one purpose. Its name describes the result or the action, not the implementation.
  [CC] [CLEAN]
- **CQ-07** [tool: Go, Rust] MUST: No boolean parameter that switches the routine's mode. Split the routine, or use an enum or a
  named option. [CC] [CLEAN]
- **CQ-08** [tool: Rust, TS] SHOULD: Keep parameter lists short. Group parameters that travel together into a type.
  The tools refuse more than 7 parameters (Clippy's default). [CC] [CLEAN]
- **CQ-09** MUST: No hidden side effects. A routine does what its name says and nothing a caller would not expect.
  [CC] [CLEAN]
- **CQ-10** [tool: Rust, TS] SHOULD: Prefer guard clauses to deep nesting, so the normal path is easy to find. The
  tools refuse more than 4 nested blocks inside a routine (Clippy's setting is 5 because it counts the body). [CC]
- **CQ-11** [tool: Rust, TS] SHOULD: Keep routines small. Split a routine that mixes setup, validation, computation and side
  effects. The tools refuse a routine over 60 lines, blank lines and comments not counted in TS; a component in a
  JSX or TSX file gets 100, since formatted markup takes one line per attribute (kit choice). Tests are not
  measured. [CC] [CLEAN] [nrx3]

## Data and control flow

- **CQ-12** SHOULD: Keep each variable's scope as small as possible and declare it close to its first use. [CC]
  [CLEAN]
- **CQ-13** SHOULD: Choose types that make invalid values hard to represent: an enum for a closed set, a value type
  instead of a bare primitive for a domain value with a unit or a rule. [CC] [CLEAN]
- **CQ-14** SHOULD: Replace a complex boolean expression with a well-named predicate. Prefer positive conditions.
  [CC] [CLEAN]
- **CQ-15** SHOULD: No clever one-liner that hides the logic. Clarity beats brevity. [CC]

## Errors and defensive programming

- **CQ-16** MUST: Validate every input that crosses a trust boundary (user, network, file, another service). [CC]
- **CQ-17** [tool, partly: TS, C#, Go] MUST: Never continue from an impossible state. Fail fast with a message that helps diagnosis. A fallback
  (`??`, `||`, a default parameter, `GetValueOrDefault`, `unwrap_or`, `getOrElse`) is allowed only where absence is a
  normal case, and a comment or the name says which case; never to quiet a value that cannot be absent. [CC] [PP]
  - Forbidden: `const seats = game.seats ?? 0` when every game has seats; `Math.max(0, free)` to hide a count that
    went negative; `players.find(...)!` or `?? players[0]` when the player must exist.
  - Instead: make the type say it cannot be absent, or check and throw with the identifiers involved:
    `if (!player) throw new Error(\`player \${id} not in game \${code}\`)`.
- **CQ-18** SHOULD: Use the error mechanism (exceptions, error values) for exceptional problems, not for normal
  control flow. [PP]
- **CQ-19** SHOULD: Handle an error at the level that can act on it, and keep error handling from burying the
  normal path. [CC]
- **CQ-20** [tool: C#, Go] MUST: Release every resource you acquire (file, connection, lock, transaction), on the error path too,
  with the language's scoped construct. [PP]

## Comments

- **CQ-21** SHOULD: Say it in code first (names, structure). Comment only intent, rationale, contracts, warnings and
  facts the code cannot show. [CC] [CLEAN]
- **CQ-22** [tool: C#] MUST: Keep comments true. Update or delete a comment when the code it describes changes. [CC]

## Design at the code level

- **CQ-23** [tool, partly: TS, C#, Go, Rust] MUST: Do not repeat knowledge. Each rule, value or algorithm has one authoritative place (DRY). This
  covers tests (helpers, fixtures, setup), configuration and user-facing text: a business value shown to users (a
  delay, a length, a limit) is interpolated from its constant, never typed into a translation. [PP] [CC]
  - Forbidden: `"closes 30 minutes before"` in a translation file while the domain has `CLOSING_MINUTES = 30`; the
    same `minLength: 2` in a form, an API schema and a database column; a test helper copied into a second test file;
    `const THIRTY_MINUTES = 30 * 60_000` in a test while the domain exports the constant.
  - Instead: `"closes {minutes} minutes before"` filled from the constant; one schema imported by all; one shared
    helper listed in the project map; tests import the domain's constant (`CLOSING_MINUTES * MS_PER_MINUTE`).
- **CQ-24** SHOULD: Talk to close collaborators only (Law of Demeter). Avoid chains such as `a.b().c().d()` that
  reach through objects. [PP] [CLEAN]
- **CQ-25** SHOULD: Keep unrelated things independent: a change in one module does not force changes in unrelated
  modules (orthogonality). [PP]
- **CQ-26** SHOULD: Inject dependencies instead of creating them inside business logic. No hidden global state.
  [CLEAN]
- **CQ-27** SHOULD: Classes and modules are small and cohesive. No class that mixes persistence, formatting,
  business logic and integration. [CC] [CLEAN]
- **CQ-28** SHOULD: Prefer polymorphism or a validated table or map to a long repeated if/switch chain when the
  mapping is stable. [CLEAN] [CC]
- **CQ-35** [tool, partly: TS layer rules] MUST: Presentation code (components, views, controllers, endpoints) does not combine business state on
  its own. A condition on business state, such as a combination of fields, a threshold or a status test, calls a
  named predicate from the business layer, tested there. [PP] [nrx3]
  - Forbidden, in a view or a handler: `if (!game.closed && game.startsAt - now > 30 * 60_000)`,
    `players.length < game.seats`, `status === 'confirmed' && !game.closed`.
  - Instead: `if (isRegistrationOpen(game, now))`, `hasFreeSeat(game)`, `canLeave(game, player, now)`, defined and
    tested in the business layer, and listed in the project map.

## Change discipline

- **CQ-29** SHOULD: Keep refactoring and behaviour changes in separate commits when that eases the review. [CC]
- **CQ-30** MUST: Reproduce a bug with a failing test before fixing it (root cause first: AG-26). [CC] [PP]
- **CQ-31** SHOULD: Do not optimise without a measured need. Measure before and after. [CC]
- **CQ-32** MUST: Do not program by coincidence: never keep code, generated or copied, that you do not understand.
  [PP]

## Tests

- **CQ-33** [tool, partly: TS] MUST: Tests are fast, independent, repeatable and readable, and each test checks one behaviour: its
  name states that behaviour as one clause (no "and", nor its equivalent in the tests' configured language), and its
  assertions all serve it. A data table (`it.each`, `[Theory]`, table-driven test) is one behaviour over several
  inputs. A test that uses a shared resource (database, port, folder, queue) gets its own instance or its own data
  for each run, so two runs at once cannot change each other's results. In TS the lint refuses more than 3
  assertions in a unit test and 5 in an end-to-end journey (kit choice; a project raises them only by an ADR).
  [CLEAN] [DORA-TDM] [nrx3]
- **CQ-34** SHOULD: Test normal, boundary and invalid inputs. [CC]

## User interface

For code that renders a user interface (web, desktop, mobile). The conformance level the product targets (WCAG 2.2 A
or AA, for example) is a human decision recorded in an ADR; the rules below hold in every case.

- **CQ-36** SHOULD: When the interface has several languages (`humanLanguages`), code outside the project's
  localization module hand-codes no language convention: no date, time, number, currency, list or plural format,
  word order, casing or separator. The module takes them from the platform's locale data (`Intl` in JavaScript,
  `CultureInfo` in .NET, an ICU or CLDR library elsewhere), and every visible text comes from the translations.
  Adding a language then changes only the module and the translations. [W3C-INTL] [nrx3]
- **CQ-37** [tool, partly: React, Angular] MUST: Every image has a text alternative, every form control has a label,
  every action works with the keyboard alone, and ARIA roles and attributes are valid and complete. The lint checks
  HTML elements in React and Angular templates, not React Native components. [WCAG22]
- **CQ-38** MUST: A message shown without moving the focus (a refusal, a warning, a confirmation, a result count) is
  announced to screen readers: `role="alert"` for an error or an urgent warning, `role="status"` for the rest (its
  container is in the page before the message is put in it). A refused field is marked invalid and its error is
  described in text. [WCAG22]
