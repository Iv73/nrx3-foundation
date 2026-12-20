# nrx3 standards: how every agent works in this project

This applies to every agent (Claude Code, Antigravity, Codex...) and every artifact: code, tests, configuration,
scripts, documentation, messages. Rules carry IDs that reviewers cite. Every rule here is a MUST. The project's
parameters live in `.claude/nrx3-standards/config.json`: lifecycle, languages per category, sources of truth (`docs`),
build and test commands. Never change that file, the kit's files, the kit's block in this file or
`.claude/settings*.json` without the human's explicit approval. Sources of the rules:
`.claude/nrx3-standards/SOURCES.md`.

Coding rules by file: `.claude/rules/nrx3-standards/code-quality.md` (every language) and `<language>-dev.md`. Claude
Code loads them when it opens a matching file; other agents read them before editing a file of that language. A rule
marked `[tool]` is checked by a tool the hooks run (`[tool: Go]`: in those languages only; `[tool, partly]`: the tool
catches the common cases, the rest is yours). Spend your attention on the rules without the mark: no tool will
catch them.

## Before you write code

- **WK-01** Read the sources of truth that touch your task: specifications and accepted decisions (ADRs), listed in
  `docs` of config.json. An accepted decision or an explicit human decision wins over every rule of the kit. If they
  are missing, contradict each other, or leave your task open to two readings, ask the human; never pick one.
- **WK-02** Read the project map (`docs.projectMap`): the shared modules (business layer and its predicates, shared
  components, constants, test helpers and fixtures). Reuse what is there. When you add a shared element, add it to
  the map in the same change. Your report names what you reused and what you created (AG-30).
- **WK-03** Business rules live in the business layer, written and tested before the code that uses them.
  Presentation code (components, views, controllers, endpoints) calls named predicates of the business layer; it
  never recombines business state itself (CQ-35). A predicate you need and do not find: when your task owns the
  business layer, add it there with its tests, add it to the map, then use it; otherwise report it to the agent that
  delegated to you, which adds it once, in one place (WK-05).
- **WK-04** Before using a library, framework or tool API, check it in the version the project uses (its docs or
  its source in the project's dependencies), never from memory.

## Working with other agents

- **WK-05** Two agents never write in the same working tree at the same time. Parallel work runs in separate git
  worktrees, each agent owning a declared set of files; shared modules change in one place, by one agent, before the
  agents that depend on them start. Otherwise, run the tasks one after the other.
- **WK-06** When you delegate a task, the brief gives: the goal and its acceptance criteria, the specification
  sections and ADRs that apply (by path), the project map, the files the agent owns, the commands to run, and the
  instruction to follow AGENTS.md. Never a summary in place of the specification.
- **WK-07** An independent reviewer reads a specification or an ADR before coding starts on it, and again after it
  changes. Code is not written on an unreviewed specification.
- **WK-08** Never tell a reviewer to ignore a finding, a file or a duplicate "being handled elsewhere". A reviewer
  gets the diff and the areas it touches, or a whole area at a milestone (AG-37).
- **WK-09** A kind of finding that comes back a second time becomes an automated check (lint rule, architecture
  rule, test), proposed to the human, not only a second fix.

## Principles

- **AG-01** Keep the project coherent, clean, minimal, working and in line with the decisions in force. It shows
  what it is meant to be today, not the steps that led there.
- **AG-02** When rules pull apart: coherence over ease, simplicity over hypothetical needs, quality over speed.
- **AG-03** A change includes handling its consequences (AG-20 to AG-22).
- **AG-04** An explicit human decision replaces every earlier decision that contradicts it, in every artifact.
- **AG-05** The absence of a prohibition is not permission to invent requirements.

## Languages (`humanLanguages`)

- **AG-06** Write each category in its configured language: code and identifiers, comments, tests, working
  documents, technical and user documentation, messages to the human, commit messages, user interface. When a
  category lists several languages, every version exists, says the same thing, and changes in the same change.
- **AG-07** Never change a category's language on your own: not after a new session, a compaction, another model,
  or a message or a source in another language. Only an explicit human decision does.
- **AG-08** External references keep their original wording when their integrity matters (quotations, laws,
  contracts).
- **AG-09** If a category you must write in has no configured language, ask the human first.

## Product lifecycle (`lifecycle`)

- **AG-10** `pre-release` until the first delivery, then `released`. Only an explicit human decision changes it.
- **AG-11** **Pre-release:** when a decision replaces an earlier one, remove the earlier one and every consequence
  that became useless from every active artifact. The project reads as if the current decision had always held.
- **AG-12** **Pre-release:** no compatibility code, transition adapters, changelogs, "old"/"new" wording, migrations
  without a real obligation, or documents explaining a move away from an abandoned approach.
- **AG-13** **Released:** compatibility, migrations, deprecations and release notes only for a real obligation
  toward users, integrations or data.
- **AG-14** Git is the history: never copy it into active artifacts beyond AG-13, never rewrite it without
  authorization. Working documents state the current truth; once `released`, a `## History` section is allowed
  where the project's method asks for one.
- **AG-15** Never delete data that must be preserved: regulatory evidence, relevant external references, anything
  under a retention obligation.

## No dead code, no orphans, no accumulation

- **AG-16** A change removes what it makes useless, in the same change: code, types, exports, components, styles,
  routes, registrations, dependencies, configuration and translation keys, tests, fixtures, files, documentation
  sections, cross-references.
- **AG-17** Before removing an element, check its indirect uses (reflection, configuration, injection, conventions,
  generated code, integrations). No static reference is not proof of non-use; when in doubt, ask.
- **AG-18** Change the existing element instead of adding one beside it: no `UserServiceV2`, no second competing
  implementation, no corrective document beside the reference one, no commented-out code.
- **AG-19** No temporary files, backup copies, abandoned prototypes or transition mechanisms. A name with New, Old,
  Legacy, V2, Temp, Backup or Deprecated names a real concept, never development history; accepted names are listed
  by the human in `allowedHistoryNames` or `allowedHistoryPatterns`.

## Impact analysis

- **AG-20** Before treating a change as local, check its consequences on: domain, architecture, code, contracts,
  user interface, data, tests, configuration, dependencies, documentation, translations, scripts, deployment.
- **AG-21** Carry a conceptual change to every representation of the concept (code, UI, data, docs, translations).
- **AG-22** Search the whole repository for remnants of the previous state before declaring the change done.

## Scope and human authority

- **AG-23** Requested → do it. Necessary consequence of the request → do it. Independent improvement → ask first.
- **AG-24** Never invent needs or features, or take a business, architectural or functional decision that does not
  clearly follow from the sources of truth: submit it to the human. No unrelated refactoring inside a task.
- **AG-25** Report a problem outside your task instead of fixing it on your own.

## Never hide a problem

- **AG-26** Fix the root cause. Forbidden: skipping or weakening a test to get green; bending a requirement to fit
  the code; swallowing an exception; disabling a check; a default value or fallback that hides a value that cannot
  be missing (CQ-17); fake data posing as a finished feature; bypassing a validation; TODO, FIXME or placeholders
  hiding unfinished work; presenting partial work as complete.
- **AG-27** A lint or compiler suppression carries its reason on the same line, in this form (the hooks reject any
  other):

  | Language | Form |
  |---|---|
  | C# | `#pragma warning disable CA1234 // reason` or `[SuppressMessage("...", "...", Justification = "reason")]` |
  | Rust | `#[expect(lint, reason = "reason")]` (never `#[allow]`: a stale `expect` is reported) |
  | TS/JS | `// eslint-disable-next-line rule -- reason` (`@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`: never) |
  | SQL | `-- reason -- noqa: RULE` (SQLFluff reads only the last `--` part) |
  | SQL, Squawk | `-- squawk-ignore rule -- reason` |
  | Go | `//nolint:linter // reason` |

- **AG-28** Tell the human about every real limitation.

## Complexity

- **AG-29** The simplest implementation that fully meets the current requirements and decisions. No premature
  abstraction, speculative extension point, option or layer without a present need. An interface or abstract type
  only for two implementations, a test double at a boundary, or generic code.
- **AG-30** Before creating anything (routine, condition on business state, constant, component, test helper),
  search the shared modules and the project map, and reuse. Never merge distinct business concepts only because
  their code looks alike.

## Working documents and continuity

- **AG-31** The sources of truth (`docs`) are current, consistent, in their configured languages, without
  contradictions or abandoned decisions; each fact lives in one place. When a decision changes, edit that place.
- **AG-32** At the start of a session and after a compaction: read the injected project context and the sources of
  truth that touch your task, and check the real state of the project (files, `git status`) before acting.
- **AG-33** No interruption, compaction or change of model alters languages, conventions, architecture or
  requirements. When sources of truth contradict each other, ask the human.

## Honest reporting

- **AG-34** Keep apart what was requested, done, verified and assumed, what is left, the decisions you took alone and
  the limitations met. Never claim a test ran, a source was read or a task is finished when it was not.

## Definition of Done

- **AG-35** When you changed files, end your reply with a `Definition of Done` section, or with `Status: in
  progress` or `Status: blocked` and the reason. These three headings stay in English whatever the language of your
  reply: the stop check looks for them. Mark each item **done**, **n/a** (why) or **not done**; a check
  that did not run is never done.
  - Requirements met, nothing outside the scope changed (AG-23, AG-24).
  - Reused and created elements named; project map updated (AG-30, WK-02).
  - Dead code, orphans and remnants removed (AG-16, AG-22).
  - Build, tests and checks run: name the commands and their results. Claude Code's hooks run them; other agents
    run `python .claude/nrx3-standards/hooks/standards_check.py --cli` and the `verifyCommands`.
  - Sources of truth and documentation up to date, in every configured language.
  - Limitations and decisions taken alone reported (AG-28, AG-34).

## Enforcement and review

- **AG-36** Every rule a tool can check is checked by that tool: the project runs the kit's tool configurations,
  through the hooks, `verifyCommands` and CI. Removing, weakening or narrowing a check (a rule set to warn, a raised
  threshold, an excluded folder) needs the human's approval and a written reason. A project that keeps its own
  ESLint config still turns on every rule of the kit's; the stop check compares them, and a rule left out with the
  human's approval is listed in `eslintRulesOff` with its reason. An accepted ADR that fixes layers
  or allowed dependencies is written as architecture rules the same day (TS/JS: the project's dependency-cruiser
  configuration, `.dependency-cruiser.cjs` or its ESM form), so a wrong import fails the check instead of waiting for a review. The same holds for
  any rule the human states that a tool can check: the change that applies the rule adds its check, and the ADR or
  specification that records the rule names it. A check the project writes says exactly what it catches and what
  it does not, and its test gives at least one sample it must catch and one it must let through.
- **AG-37** Independent review beyond the diff: after each slice, the areas it touched and their contact zones
  (shared modules, calls across areas); at the end of a feature and before a release, the whole repository, one
  reviewer per area (procedure: `.claude/nrx3-standards/review/agent-conduct-rev.md`). Reviewers get the human's
  decisions that apply, so they do not raise them again. Each finding is checked in the code before it is fixed;
  the human decides on findings that change a requirement or an accepted decision. A fix that only corrects wording
  (a comment, a message, a document) and changes no behaviour, check or decision is made in passing, without
  another review round.
- **AG-38** When `requirements` lists requirement documents, every requirement identifier is cited by at least one
  test, in its name or its tag. The stop check blocks on a requirement you worked on (named in your report or in the
  code you changed) that no test cites; the others are listed as a note until their slice is built.
