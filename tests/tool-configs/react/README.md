# Proof of tool-configs/react

Fixtures for `tool-configs/react/eslint.config.mjs` (with the shared knip, jscpd, dependency-cruiser, tsconfig and
Prettier files of `tool-configs/ts-js` and `tool-configs/prettier`):

- `good/`: a small React 19 cart (components, custom hooks, Testing Library tests, Playwright tests) that every tool
  must pass with zero findings.
- `bad/eslint/`: one file per rule (RX-01 to RX-10, CQ-02 in JSX, CQ-37 accessibility, TS-30 and TS-35 on
  components, CQ-33 in a component test, unhandled promise in an event handler); its first line names the rules
  ESLint must report.

Run from the kit's root (the runner, its pinned `package.json` and its full description live in `../ts-js/`):

```sh
node tests/tool-configs/ts-js/check.mjs --profile react
```
