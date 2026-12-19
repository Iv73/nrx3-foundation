# Review checklist: C# (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/csharp-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading (no tool catches these)

- Static members called through a derived class (CS-18, MUST).
- Generic exceptions thrown where a specific type exists; messages that do not help the caller (CS-03).
- `var` where the type is not obvious from the right side, `var` in place of `dynamic` (CS-08, CS-09).
- Naming the analyzers do not cover: enum names (CS-27), primary constructor parameters (CS-26), generic type
  parameters (CS-30), namespaces and assemblies (CS-31), descriptive names without abbreviations (CS-29).
- Public members without XML doc comments; comment style (CS-32, CS-33).
- Outdated constructs, unsigned types without reason, string building, `required` properties, collection
  expressions, delegate types, lambdas for handlers, LINQ style, clarifying parentheses (CS-01, CS-05, CS-07,
  CS-12 to CS-15, CS-17, CS-19, CS-22).

## Partly caught by tools (read for what they miss)

- Identifiers with two consecutive underscores (CS-28).

## Caught by the tools the hooks run

`dotnet build` with the compiler, the .NET analyzers and Sonar as errors (`Directory.Build.props`,
`.globalconfig`), and `dotnet format --verify-no-changes`, at stop; `dotnet format whitespace` after each edit.
They check every rule marked `[tool]` in `csharp-dev.md`: exceptions, async, boolean operators, using
placement, naming case, injection (CS-02, CS-04, CS-06, CS-10, CS-11, CS-16, CS-20, CS-21, CS-23 to CS-25,
CS-34).
