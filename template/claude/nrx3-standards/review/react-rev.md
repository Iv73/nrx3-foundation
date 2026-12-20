# Review checklist: React (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/react-dev.md`. Also apply `ts-js-rev.md` and
`code-quality-rev.md`. Every React rule is a MUST: a violation is blocking.

## Check by reading (no tool catches these)

- Values passed to a Hook, or returned by one, modified afterwards (RX-04).
- Hooks passed around as values, mutated or chosen dynamically (RX-07).

## Partly caught by tools (read for what they miss)

- Mutation of props or state, for example through a helper function the lint cannot follow (RX-03).

## Caught by the tools the hooks run

ESLint with `eslint-plugin-react-hooks` (Rules of Hooks, exhaustive dependencies, compiler diagnostics), after
each edit and at stop. It checks every rule marked `[tool]` in `react-dev.md` (RX-01, RX-02, RX-05, RX-06,
RX-08 to RX-10). `eslint-plugin-jsx-a11y-x` checks the accessibility basics of CQ-37 (text alternatives, labels,
keyboard handlers, valid ARIA) on HTML elements only. In React Native (and React Native Web) components are not HTML
elements and no lint checks them: read the accessibility props of each pressable, image and field (`accessibilityLabel`
or `aria-label`, `role`, `accessible`), and check that the end-to-end tests run axe-core on the rendered pages.
