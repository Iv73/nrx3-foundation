---
paths:
  - "**/*.{ts,tsx,mts,cts,js,jsx,mjs,cjs}"
---

# nrx3 standards, level 2: TypeScript and JavaScript (developer)

Applies to every TypeScript and JavaScript file, on top of `code-quality.md`. Angular and React files also get
`angular-dev.md` or `react-dev.md`; where a framework file and this file disagree, the framework file wins. MUST and
SHOULD as defined in `code-quality.md`; sources in `.claude/nrx3-standards/SOURCES.md`.

Main source: Google's TS/JS Style Guide [GTS], which uses RFC 2119 words (must, should, may; "prefer" and "avoid"
mean should). Google's JavaScript Style Guide [GJS] is no longer updated and Google recommends TypeScript and the TS
guide; plain JavaScript files therefore follow this file too, minus the type-system rules.

**Tool-enforced, do not do by hand:** Prettier and ESLint with the kit's config after each edit; `tsc`, knip, jscpd
and dependency-cruiser before you stop. Rules marked `[tool]` are theirs.

## Modules, imports, exports

- **TS-01** [tool] MUST: Use ES modules (`import` / `export`). No TypeScript `namespace`. [GTS]
- **TS-02** [tool] MUST: Named exports only; no default exports (unless a framework requires one for a file). [GTS] [nrx3]
- **TS-03** [tool] MUST: No mutable exports (`export let`). Export only what is used outside the module. [GTS]
- **TS-04** [tool] SHOULD: No container classes with only static members for namespacing; export functions and constants.
  [GTS]
- **TS-05** [tool] SHOULD: Use `import type` for symbols used only as types and `export type` when re-exporting types.
  [GTS]
- **TS-06** [tool] MUST: No import cycles between modules. [GJS]

## Variables and literals

- **TS-07** [tool] MUST: `const` by default, `let` when reassigned, never `var`. One variable per declaration. [GTS]
- **TS-08** [tool, partly] MUST: No `Array()` or `Object()` constructor; use literals. No non-numeric properties on arrays (use a
  `Map`). [GTS]
- **TS-09** [tool] MUST: No unfiltered `for...in` on objects; prefer `for...of` for arrays and `Object.keys`/`entries` for
  objects. [GTS]
- **TS-10** [tool] SHOULD: Single-quoted strings; template literals instead of complex concatenation; no line
  continuations. [GTS]
- **TS-11** [tool] MUST: Explicit semicolons; never rely on automatic semicolon insertion. [GTS] [GJS]

## Classes and functions

- **TS-12** [tool, partly] MUST: Use TypeScript visibility (`private`, `protected`), not `#private` fields. Limit visibility as much
  as possible; mark properties never reassigned after construction `readonly`. [GTS]
- **TS-13** [tool] SHOULD: Initialize fields where they are declared when they do not depend on constructor parameters;
  use parameter properties instead of plumbing; no member used only in the constructor. [GTS]
- **TS-14** [tool] MUST: No `this` in static context; call static methods on the class that defines them. [GTS]
- **TS-15** [tool] MUST: Do not manipulate prototypes directly; never modify built-in objects. [GTS]
- **TS-16** [tool] SHOULD: Function declarations for named functions; arrow functions for callbacks and nested functions.
  No function expressions. [GTS]
- **TS-17** SHOULD: Classes usually do not hold arrow-function properties (exception: a handler that must be
  uninstalled). [GTS]
- **TS-18** SHOULD: Pass an arrow function as a callback rather than a named function, unless the callee's
  arguments are certain. [GTS]
- **TS-19** SHOULD: Keep functions small and focused, and look for a split that does not hurt readability well
  before the limit the lint enforces (CQ-11: 60 lines, 100 for a component in a JSX or TSX file). [GTS]
- **TS-20** [tool, partly] MUST: Getters are pure (no observable side effect). Parameter initializers have no side effects. Use rest
  parameters, never `arguments`. [GTS]

## Control flow and errors

- **TS-21** [tool] MUST: Braces on every control statement, even one-line bodies. [GTS]
- **TS-22** [tool] MUST: `===` and `!==` only. [GTS]
- **TS-23** [tool] MUST: `switch` statements have a `default` group, last. [GTS]
- **TS-24** [tool, partly] MUST: Throw only `Error` (or subclasses), created with `new`. When chaining, `cause` is an `Error`.
  [GTS]
- **TS-25** [tool] MUST: No empty `catch` block without a comment explaining why doing nothing is right. Keep `try` blocks
  focused on the code that can throw. [GTS]
- **TS-26** [tool] SHOULD: No explicit boolean coercion in `if` / `for` / `while` conditions; avoid assignments inside
  conditions. [GTS]

## Type system (TypeScript)

- **TS-27** [tool] MUST: No `any` without a comment that suppresses the lint warning and says why it is legitimate. Prefer
  `unknown` or a specific type. [GTS]
- **TS-28** [tool] MUST: No `@ts-ignore`, `@ts-expect-error` or `@ts-nocheck`. [GTS]
- **TS-29** [tool] SHOULD: Type assertions (`as`) and non-null assertions (`!`) only with a clear reason; never angle-bracket
  assertions; annotate object literals with `: Type` rather than `as Type`. [GTS]
- **TS-30** [tool] MUST: Exported API carries explicit types (what `isolatedDeclarations` requires), return types
  included. [GTS]
- **TS-31** [tool] SHOULD: Prefer interfaces to type-literal aliases for object types; `T[]` for simple array types; no
  `|null` or `|undefined` inside a type alias. [GTS]
- **TS-32** [tool] MUST: No wrapper types (`String`, `Boolean`, `Number`, `Object`) and no `{}` type for "any value". No
  `const enum`. [GTS]
- **TS-33** SHOULD: Do not define new decorators; use only those of the framework (Angular, for example). [GTS]

## Disallowed

- **TS-34** [tool] MUST: No `eval` or `Function(string)`, no `with`, no `debugger` statement in committed code, no
  non-standard features. [GTS]

## Names and comments

- **TS-35** [tool] MUST: `UpperCamelCase` for classes, interfaces, types, enums, type parameters and TSX component
  functions; `lowerCamelCase` for variables, parameters, functions, methods, properties; `CONSTANT_CASE` for global
  constant values, enum values included. Treat acronyms as words (`loadHttpUrl`). [GTS]
- **TS-36** SHOULD: Names are descriptive for a new reader, with no ambiguous abbreviations and no type information
  repeated in the name. No `$` except where a framework convention requires it. [GTS]
- **TS-37** SHOULD: JSDoc (`/** */`) on exported symbols and on members whose purpose is not obvious; no types in
  JSDoc of TypeScript code; implementation comments with `//`. JSDoc goes before decorators. [GTS]
- **TS-38** SHOULD: File names follow the framework's convention when there is one (Angular: words separated by
  hyphens); otherwise follow the project's existing convention. [ANGULAR] [nrx3]
