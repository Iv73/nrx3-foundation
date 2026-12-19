# Proof of tool-configs/angular

Fixtures for `tool-configs/angular/eslint.config.mjs` (with the shared knip, jscpd, dependency-cruiser, tsconfig and
Prettier files of `tool-configs/ts-js` and `tool-configs/prettier`):

- `good/`: a small Angular 22 application (standalone components, signal inputs and outputs, `inject()`, an external
  template with the built-in control flow, a Vitest spec, a Playwright test) that every tool must pass with zero
  findings. It is linted, type-checked and analysed, not built: there is no Angular CLI workspace (`angular.json`),
  so `ng build` and the Angular template type-checker are not part of the proof.
- `bad/eslint/`: one file per Angular rule (NG-08, NG-09, NG-14, NG-15, NG-17, and TS-22, TS-27 in a template); its
  first line names the rules ESLint must report.

Run from the kit's root (the runner, its pinned `package.json` and its full description live in `../ts-js/`):

```sh
node tests/tool-configs/ts-js/check.mjs --profile angular
```
