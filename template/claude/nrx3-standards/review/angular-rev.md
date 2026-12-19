# Review checklist: Angular (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/angular-dev.md`. Also apply `ts-js-rev.md` and `code-quality-rev.md`.

## Check by reading (no tool catches these)

- Business logic inside components or directives instead of separate functions, classes or services (NG-11, MUST).
- Complex logic in templates instead of TypeScript (NG-12).
- Members used only by the template left `public` (NG-13).
- Angular-specific properties not grouped near the top of the class (NG-10).
- Event handlers named after the event (`handleClick`) (NG-16).
- Files: hyphenated names matching the identifier, `.spec.ts` beside the code, UI code under `src`, shared base
  name per component, no generic names, folders by feature, one concept per file (NG-01 to NG-07).

## Caught by the tools the hooks run

ESLint with angular-eslint for TypeScript (after each edit and at stop) and templates (at stop). It checks every
rule marked `[tool]` in `angular-dev.md` (NG-08, NG-09, NG-14, NG-15, NG-17), and in templates the accessibility
basics of CQ-37 (text alternatives, labels, keyboard handlers, valid ARIA).
