# nrx3 foundation: standards for AI coding agents

Install it in a project, and the AI agents that write and review its code (Claude Code first; Codex, Antigravity and
other agents through `AGENTS.md`) follow one charter, one set of coding rules, and tools that check every rule a tool
can check. Languages: **C#, Go, Rust, TypeScript/JavaScript, Angular, React, SQL Server (T-SQL), PostgreSQL**.

Version 2.0 was rebuilt from the analysis of a project where agents produced 123 blocking review findings on a small
codebase. Its causes, and what 2.0 does about each:

| Cause on that project | 2.0 |
|---|---|
| Rules a tool could check, but no tool was installed (20 findings) | Strict tool configurations per language, installed with the kit, every rule proven by a faulty fixture (`tests/tool-configs/`) |
| Errors found only at the end, piled up | The linter runs right after each edit and answers the agent that made it |
| Parallel agents blocked by each other's unfinished files (about 46 blocks) | Each agent is checked only on what it changed, and only when it changed something; parallel work in separate worktrees (WK-05) |
| Business conditions re-coded in views and handlers; values typed twice (14) | Business layer first, named predicates, a project map of shared elements (WK-02, WK-03, CQ-35) |
| Rules too abstract (20) | Forbidden examples and their correction on the rules agents broke |
| Reviewers told to ignore duplicates, given no diff | Reviewers get the diff or an area, read their grids, refuse a narrowed scope (WK-08) |
| The kit's own config comment flagged as a suppression (97 blocks) | Suppressions matched only where the tool reads them |

Version 2.1 adds what the later review rounds of that project found: a rule the human states comes with its check,
and a project's own checks are tested both ways (AG-36); review rounds end when nothing is left (AG-37); tests isolate
shared resources (CQ-33); user interface rules for languages and accessibility, with lint for React and Angular
(CQ-36 to CQ-38); routine size checked in TS/JS (CQ-08, CQ-10, CQ-11); PostgreSQL migrations checked for long locks
once released (PG-24).

Version 2.2 comes from the first real project updated to 2.1. A project that keeps its own ESLint config is checked
for every kit rule it lacks (AG-36, `eslintRulesOff`); files a tool generates are left out of the linters
(`generated`); the size and assertion thresholds are written in the rules (CQ-08, CQ-10, CQ-11, CQ-33); a review
round that found only wording ends once it is fixed (AG-37); HTTP status codes are not magic numbers (CQ-02); a
test's computed fallback and `?? null` are allowed (CQ-17); Prettier formats the project's own part of AGENTS.md.

## What is in the kit

```
template/
  AGENTS.md                    the charter for every agent: workflow (WK-xx) and conduct (AG-xx)
  CLAUDE.md                    imports AGENTS.md; Claude Code specifics
  docs/project-map.md          template of the project map (shared modules, predicates, constants, test helpers)
  claude/
    rules/nrx3-standards/      coding rules: code-quality.md (CQ-xx) and <language>-dev.md, loaded by file type
    agents/                    developer (writes code) and standards-reviewer (read-only review)
    skills/architecture-design/  architecture rules (AR-xx), for design work
    nrx3-standards/
      hooks/                   the checks Claude Code runs (below)
      review/                  review checklists, one per rule file
      config.json              the project's parameters
      SOURCES.md               where each rule comes from
tool-configs/<language>/       strict linter and analyzer configurations
tests/run_tests.py             the kit's own tests (hooks, installer, upgrade)
tests/tool-configs/<language>/ proof of each tool configuration: a clean project passes, each fixture fails its rule
install.py                     installs or updates the kit in a project
```

Every rule has an ID (`AG-16`, `CQ-35`, `GO-14`...), a strength (MUST blocks a review; SHOULD needs a written reason
to deviate) and a source tag. A rule marked `[tool]` is checked by a tool the hooks run; agents spend their attention
on the others.

## How it holds the agents

1. **Instructions every agent reads.** The kit writes its block at the top of the project's `AGENTS.md` (the
   project's own text below it is kept) and makes `CLAUDE.md` import it. Coding rules load when Claude Code opens a
   file of their language; other agents are told to read them.
2. **Hooks (Claude Code).** Deterministic: the agent cannot skip them.

   | When | Hook | What it does |
   |---|---|---|
   | Session start, resume, after a compaction | `session` | Gives the project's parameters: lifecycle, languages, specifications, ADRs, project map, build and test commands. A missing one: the agent asks the human first. |
   | Each message of the human | `prompt` | Recalls the language to answer in. |
   | Before a write or a shell command | `guard` | Asks the human to approve: a change to the kit, its config, the kit's block in `AGENTS.md`/`CLAUDE.md`, `.claude/settings*.json`, a tool configuration, an edit of `package.json`, `tsconfig*.json` or `Cargo.toml` that touches a check, and the commands listed in `askCommands` (`git push` by default). Refuses code written through the shell (`cat > file.ts`, `sed -i`): code goes through Write and Edit, which the `edit` hook checks. Deleting, moving and copying files is fine. |
   | After each edit | `edit` | Formats the file, runs the charter checks and the file's linter (ESLint on TS/JS files, SQLFluff; Angular templates are linted at stop); a finding goes back at once to the agent that wrote it. |
   | When an agent or subagent stops | `check` | Only when the agent changed something, on what it changed: a subagent's own files (in a worktree, its commits too), the main agent's changes since it last stopped (a merge included; never the human's own unfinished work, never another agent's). Charter checks, each language's tools, requirements no test cites, numbers typed into translations, the build and tests (`verifyCommands`), and its report (Definition of Done). Red: it may not stop. After 3 refusals it may, and the human is told what is still red (a subagent's red files are reported to the main agent). |

   Agents without hooks run the same checks with `python .claude/nrx3-standards/hooks/standards_check.py --cli`.
3. **Tools.** What each language's hook runs:

   | Language | After each edit | When the agent stops |
   |---|---|---|
   | TS/JS, React, Angular | Prettier, ESLint (strict, type-checked; accessibility rules for React and Angular) | ESLint, Prettier, `tsc`, knip (dead code), jscpd (duplication), dependency-cruiser (layers, cycles) |
   | C# | `dotnet format whitespace` | `dotnet build` (compiler, .NET analyzers, Sonar, as errors), `dotnet format --verify-no-changes` |
   | Go | `gofmt` | `gofmt -l`, golangci-lint (includes `go vet`), `deadcode` |
   | Rust | `rustfmt` | `cargo fmt --check`, `cargo clippy` with the kit's lint tables, `cargo machete` |
   | SQL | `sqlfluff fix`, `sqlfluff lint` | `sqlfluff lint`; PostgreSQL once `released`: Squawk on the `migrations` files (long locks) |

4. **Independent review.** The `standards-reviewer` agent (read, search; no edit) reviews each slice's diff and its
   contact zones, and whole areas at milestones (AG-37). It reports only what a rule, the specification or an ADR
   covers, with the ID.

## Install

Requirements: Python 3.8+, Git, and on Windows Git for Windows (Claude Code runs the hooks in Git Bash).

Clone the kit once per machine, outside your projects, then run the installer on the project (a Git repository; on
an existing project, from a clean working tree on a new branch, with `--dry-run` first):

```
git clone https://github.com/Iv73/nrx3-foundation.git C:\tools\nrx3-foundation
python C:\tools\nrx3-foundation\install.py --target C:\path\to\project --lifecycle pre-release --langs ts-js,react
```

Options:

- `--lifecycle pre-release|released` (a human decision; required at the first install): `released` once the product
  is delivered.
- `--langs`: any of `csharp, go, rust, ts-js, angular, react, tsql, postgresql` (Angular and React add `ts-js`; one
  SQL dialect per project). Without it: the charter, agents and hooks, without the coding rules.
- `--web-dir frontend`: the folder of the web app's `package.json`, when it is not the root.
- `--angular-paths`: where Angular files are (default `<web-dir>/src/**/*.ts,<web-dir>/src/**/*.html`).
- `--dry-run`: show what would change.

What it writes:

- the kit block in `AGENTS.md` and `CLAUDE.md` (the rest of those files is kept);
- `.claude/` (rules, agents, skill, hooks, config);
- the project map, if there is none;
- the hooks in `.claude/settings.json` (your own hooks are kept);
- a line each in `.gitattributes` and `.gitignore`;
- the tool configurations, only where the project has none of its own.
- For TS/JS, it also adds the lint scripts and the tools' tested versions to `package.json`, without changing a key
  you already have.
- For Rust, it appends the lint tables to `Cargo.toml` when it has none.

Where you already have a configuration, it tells you which kit file to merge by hand.

Then:

1. **Install the tools.** The installer prints the commands, for example `npm install`, `pip install sqlfluff==4.6.1`,
   or `go install` for golangci-lint and deadcode. A missing tool is reported once and does not block, unless
   `missingTool` is `block`. Set it to `block` once the tools are installed on every machine that runs agents.
2. **Set the project's parameters** in `.claude/nrx3-standards/config.json`, or let the agent ask you at the first
   session (below).
3. **TS/JS: make `tsconfig.json` extend the kit's compiler options** (`"extends": "./tsconfig.nrx3.json"`; your own
   options there still win). Several ESLint rules rely on them (`strict`, `noUncheckedIndexedAccess`).
4. **Write your ADR layer rules** into the tool configuration, for example the TEMPLATE section of
   `.dependency-cruiser.cjs` (AG-36).
5. **Fill in the project map** as the business layer takes shape.
6. **Commit** `AGENTS.md`, `CLAUDE.md`, `.claude/`, the project map and the tool configurations, so every developer
   and agent works under the same standards.
7. **Existing code.** Only changed files are checked, and the charter checks look only at the lines an agent adds.
   The language tools work on a whole unit, though: a changed file brings in its C# project, Go module (`deadcode`)
   or Rust crate, and TS/JS runs `tsc`, knip, jscpd and dependency-cruiser on its package. Before agents work on old
   code, run those tools once over the whole project and fix or record what they find, in a separate pull request.
8. **Remove duplicated instructions.** Delete instructions in your own files that repeat or contradict the kit: when
   two instructions disagree, an agent may follow either.

**Update** a project: `git pull` in the kit, then re-run the installer (`--lifecycle` and `--langs` may be left out:
the project's are kept). Kit files are replaced; your parameters, hooks, text and tool configurations are kept, and
the rule files of languages you no longer select are removed. A project on kit 1.x is migrated: `workingDocs` moves
into `docs`, type checking is turned on, agent worktrees are excluded, and the old charter file and old hook entries
are removed.

## Project parameters (`.claude/nrx3-standards/config.json`)

`null` means "not set yet": the agent asks the human. An empty list means "none".

| Key | Meaning |
|---|---|
| `lifecycle` | `pre-release` or `released` (set by the installer; a human decision) |
| `programmingLanguages` | languages the hooks handle (set by the installer) |
| `humanLanguages` | language(s) of code, comments, tests, references, intent, technical and user docs, communication with the human, commits, UI |
| `docs` | `specs`, `decisions` (ADRs), `projectMap`, `references`, `intent`: paths the agents read before working |
| `verifyCommands` | build and test commands the stop check runs (`name`, `command`, optional `cwd`) |
| `requirements` | `docs`, `idPattern` (e.g. `R-[A-Z]+-\\d{2}`), `testGlobs`: blocks while a requirement is cited by no test (AG-38) |
| `translations` | `globs` of JSON translation files, `exemptKeys`: blocks on a number typed into a translation (CQ-23) |
| `allowedHistoryNames`, `allowedHistoryPatterns` | names accepted despite a history word (`ApiV2Client` for a real v2 API) |
| `typeCheck` | `tsc --noEmit` at stop (default on) |
| `lintOnEdit` | the linter after each edit (default on; ESLint takes 5 to 9 s per file) |
| `missingTool` | `warn` (default) or `block` |
| `maxStopBlocks` | refusals in a row before an agent may stop (default 3) |
| `askCommands` | shell commands that need the human's approval each time, by prefix (default `["git push"]`; add e.g. `"git reset --hard"`) |
| `migrations` | globs of the PostgreSQL migration files Squawk checks once the project is `released` (PG-24) |
| `eslintRulesOff` | kit ESLint rules the human agreed to leave out of the project's own ESLint config, each with its reason (AG-36); the stop check blocks on any other kit rule the config lacks |
| `generated` | globs of files a tool writes (e.g. drizzle-kit migrations): never formatted, linted or checked by the charter checks; Squawk still checks those in `migrations` |
| `sqlDialect`, `commandTimeoutSeconds`, `exclude` | SQLFluff dialect without a `.sqlfluff`, per-tool timeout, globs the hooks never touch |

## What is tested, and what is not

- `python tests/run_tests.py` covers the hooks, the installer and the upgrade from 1.x. On Windows 11 with Git Bash,
  Python 3.14, Node 26, Go 1.27, Rust 1.98, .NET 10, SQLFluff 4.6.1 and Squawk 2.75.0: 146 passed, 1 skipped. The
  skipped test is the C# stand-in test, which runs on Linux and macOS only.
- Each tool configuration is proven on its own (`tests/tool-configs/<language>/`, each has a README with the
  command). A realistic clean project passes with zero findings, and each faulty fixture fails with exactly its rule.
  Proven: TS/JS, React and Angular (107 checks), C# (42 fixtures), Go (63 findings), Rust (37 fixtures), T-SQL and
  PostgreSQL (62 and 52 checks).
- **Used on a real project: TypeScript only.** For C#, Go, Rust, Angular and SQL, the configurations have only been
  proven on fixtures. Expect a few false positives on a large real codebase; report them so the kit is fixed (AG-36).
- Known gaps (the rules without a `[tool]` mark): no tool checks magic numbers in Rust or SQL, duplication in Rust
  or SQL, "one behaviour per test" outside TS, business logic in presentation code outside TS layer rules, or
  accessibility outside HTML elements in React and Angular templates (React Native included). These rules rest on
  the agents and the reviewer.
- Left to the project's CI, not run by the hooks (too slow for each stop, or about the whole repository): secret
  scanning (Gitleaks), dependency audits (osv-scanner, `npm audit`), accessibility of the running pages (axe-core in
  end-to-end tests), mutation testing (Stryker) and coverage thresholds.
- Rules and reviews are guidance to a model; only hooks and tools are enforced. No published study measures this
  setup; it is built on Claude Code's documented behaviour, verified on this machine, and on the sources in
  SOURCES.md.

## Changing the kit

Do not edit the kit's files in a project: the next update replaces them. Project rules go in the project's ADRs or
in its own files; accepted project decisions win over the kit. To change a rule for every project, change it here,
with its source and, for a tool-checked rule, its fixture; then re-run the installer in each project.

## License

MIT, see [LICENSE](LICENSE). Third-party material keeps its own license: the base of
`tool-configs/csharp/.editorconfig` comes from Microsoft's dotnet/docs repository (MIT, notice kept in the file). The
rules summarise the guides listed in SOURCES.md in the kit's own words; those guides remain under their authors'
terms.
