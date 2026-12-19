# Review checklist: TypeScript and JavaScript (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/ts-js-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading (no tool catches these)

- Names: descriptive for a new reader, no ambiguous abbreviations, no type information in names (TS-36).
- JSDoc on exported symbols and on members whose purpose is not obvious (TS-37).
- File names that do not follow the framework's convention (TS-38).
- New decorators defined by the project (TS-33).
- Arrow-function properties in classes without need; named functions passed as callbacks (TS-17, TS-18).
- Functions past about 40 lines that would split without harm (TS-19).

## Partly caught by tools (read for what they miss)

- `Array()` / `Object()` constructors, non-numeric properties on arrays (TS-08).
- `#private` fields instead of TypeScript visibility; visibility not limited, missing `readonly` (TS-12).
- Impure getters, side effects in parameter initializers (TS-20).
- Throwing non-`Error` values, a `cause` that is not an `Error` (TS-24).

## Caught by the tools the hooks run

Prettier and ESLint with the kit's `eslint.config.mjs` (after each edit and at stop); `tsc`, knip (unused files,
exports, dependencies), jscpd (duplication) and dependency-cruiser (layers, cycles) at stop. They check every
rule marked `[tool]` in `ts-js-dev.md`: modules and exports, types and assertions, suppressions, equality,
naming case, import cycles (TS-01 to TS-07, TS-09 to TS-11, TS-13 to TS-16, TS-21 to TS-23, TS-25 to
TS-32, TS-34, TS-35).
