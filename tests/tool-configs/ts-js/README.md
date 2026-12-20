# Proof of the TS/JS tool configs (ts-js, react, angular)

`check.mjs` proves, for `tool-configs/ts-js`, `tool-configs/react` and `tool-configs/angular`:

- **good/**: a realistic project written the way a careful developer writes it, tests included. ESLint, `tsc`,
  Prettier, knip, jscpd and dependency-cruiser must all pass with zero findings.
- **bad/eslint/**: one file per rule. Its first line names the ESLint rules it must trigger
  (`// expect: rule-a, rule-b`, or `<!-- expect: ... -->` in a template). ESLint must report exactly those rules for
  that file: none missing, none extra.
- **bad/&lt;tool&gt;/&lt;case&gt;/**: files laid over a copy of good/, and `case.json` (`run`: the command, `expect`: texts
  its output must contain). The tool must fail and print every expected text.

Fixtures: `good/` and `bad/` in this folder (ts-js), in `../react/` and in `../angular/`.

The run also compares the rules each kit config turns on, as errors, for a source file (`eslint --print-config`)
with `template/claude/nrx3-standards/eslint-rules.json`, the list the stop hook uses to find kit rules a project's
own ESLint config lacks (AG-36). After changing a config, run with `--write-rules` to rewrite that list.

## Run

Requires Node 22 or later and network access for the first `npm install`. From the kit's root:

```sh
node tests/tool-configs/ts-js/check.mjs                      # every profile
node tests/tool-configs/ts-js/check.mjs --profile react      # one profile (ts-js, react, angular)
node tests/tool-configs/ts-js/check.mjs --work /some/dir     # work folder (default: <tmp>/nrx3-toolcfg-ts-js)
```

The script installs this folder's `package.json` (exact versions) in the work folder, copies each fixture project
there with the kit's configs (`eslint.config.mjs` of the profile, plus `ts-js/knip.jsonc`, `ts-js/.jscpd.json`,
`ts-js/.dependency-cruiser.cjs`, `ts-js/tsconfig.nrx3.json`, `prettier/.prettierrc.json`) and runs, in each project:

```sh
eslint . --max-warnings=0
tsc --noEmit -p tsconfig.json
prettier --check .
knip
jscpd
depcruise src --config .dependency-cruiser.cjs
```

It ends with `ALL CHECKS PASSED` (exit 0) or the number of failed checks (exit 1). Nothing is written in the kit.

## Measured run time (Windows 11, Node 26, good/ projects of about 10 files)

| Command                 | Whole project | Notes                                                                                        |
| ----------------------- | ------------- | -------------------------------------------------------------------------------------------- |
| `eslint` (type-checked) | 6.5 to 11 s   | one file alone: 5 to 9 s; the cost is start-up (config load about 1.7 s, TypeScript program) |
| `tsc --noEmit`          | 1.2 to 1.9 s  |                                                                                              |
| `prettier --check`      | 0.3 to 0.6 s  |                                                                                              |
| `knip`                  | 1.3 to 2.3 s  | whole project only                                                                           |
| `jscpd`                 | 0.1 to 0.3 s  | whole project                                                                                |
| `depcruise`             | 1.2 to 2.4 s  | whole project                                                                                |

## Rules no tool checks (they stay for review)

CQ-01, CQ-06, CQ-07, CQ-09, CQ-16, CQ-20, CQ-22, CQ-30, CQ-32, CQ-35 (beyond the layer rules a project writes in
`.dependency-cruiser.cjs`), TS-08 (non-numeric properties on arrays), TS-12 (least visibility), TS-20 (pure getters,
side-effect-free initializers), TS-24 (`cause` given when not rethrowing from a catch), RX-01 to RX-05 beyond what
eslint-plugin-react-hooks proves (a mutating method call such as `props.items.push(x)` is not reported; an assignment
such as `props.user.name = x` is), NG-01, NG-02, NG-05, NG-11, and the agent-conduct rules other than AG-16, AG-26
(placeholders, disabled tests) and AG-27.
