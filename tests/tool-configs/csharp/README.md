# C# tool configuration: proof fixtures

These fixtures prove the files of `tool-configs/csharp/`:

| File                      | Role                                                                                                                                                                   |
| ------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Directory.Build.props`   | Nullable on, TreatWarningsAsErrors, every Microsoft analyzer (`AnalysisLevel` latest, `AnalysisMode` All), code style in the build, XML doc file, SonarAnalyzer.CSharp |
| `Directory.Build.targets` | adds `nrx3-tests.globalconfig` to test projects (`IsTestProject`)                                                                                                      |
| `.globalconfig`           | analyzer severities (CA, Sonar S, xUnit) mapped to kit rules, and the rules turned off with their reason                                                               |
| `nrx3-tests.globalconfig` | the four severities that differ in test projects                                                                                                                       |
| `.editorconfig`           | the dotnet/docs base (MIT) plus the nrx3 overrides: naming, layout, style and dead-code rules as errors                                                                |

All five go to the root of the repository, above every `.csproj`.

- `good/`: a small, idiomatic solution: a class library (records, `required` properties, an async repository
  interface, a service with a primary constructor, LINQ query syntax, a CSV reader with a `using` declaration and
  culture-invariant parsing, a disposable type, exception filters, a `[Flags]` enum), an ASP.NET Core application
  (minimal API endpoints with `TypedResults`, a `[LoggerMessage]` log method, an MVC controller, dependency injection)
  and an xUnit test project (`[Fact]`, `[Theory]`, a test helper, an in-memory fake, `IDisposable` cleanup). It must
  build with **zero warnings and zero errors**, `dotnet format --verify-no-changes` must change nothing, and the tests
  must pass.
- `bad/`: one file per rule. Line 1 lists the rule IDs the file must produce:
  `// Expect: ID[, ID] (kit rule)` from `dotnet build`, or `// Expect (dotnet format): ID (kit rule)` from
  `dotnet format --verify-no-changes`. `bad/src/Bad.Docs` holds only the stale doc comment fixture: the compiler checks
  doc comments only when the code compiles. `bad/tests/Bad.Tests` is a test project (skipped test, test without
  assertion).

## Tools (versions verified)

| Tool                 | Version                                                                                          | Install                                                         |
| -------------------- | ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------- |
| .NET SDK             | 10.0.402 (Microsoft.CodeAnalysis.NetAnalyzers 10.0.402, CodeStyle 5.9.0, dotnet format 10.0.402) | <https://dotnet.microsoft.com/download>                         |
| SonarAnalyzer.CSharp | 10.38.0.16364                                                                                    | NuGet, restored by `Directory.Build.props` (nothing to install) |
| xUnit                | xunit 2.9.3 (xunit.analyzers 1.18.0), from `dotnet new xunit`                                    | NuGet, restored with the test project                           |
| Python               | 3.14 (any Python 3.9+)                                                                           | runs `check.py`                                                 |

## Run the check

From the kit root:

```sh
python tests/tool-configs/csharp/check.py           # add --keep to keep the scratch copy
```

The script copies `good/` and `bad/` to a temporary folder, puts the five configuration files of
`tool-configs/csharp/` at the root of each, then builds, formats and tests. It prints one line per bad file and ends
with `PASS: good set clean, 42 bad files each failed with their rule` (exit 0), or `FAIL` with the missing rule IDs
(exit 1). About 40 s on Windows 11, restore included.

The same checks by hand, from a copy of a fixture folder that has the five files at its root:

```sh
dotnet build Good.slnx                            # expect "0 Warning(s)", "0 Error(s)", exit 0
dotnet format Good.slnx --verify-no-changes       # expect exit 0, no output
dotnet test Good.slnx --no-build                  # expect all tests passed
dotnet build Bad.slnx                             # expect exit 1, each file's IDs among the errors
dotnet format Bad.slnx --verify-no-changes        # expect exit 2, IDE0049 in CS06_RuntimeTypeName.cs
```

## Timings (good set, Windows 11, .NET SDK 10.0.402, warm build servers)

| Command                                                                              | Time          |
| ------------------------------------------------------------------------------------ | ------------- |
| `dotnet format whitespace <folder> --folder --include <file>` (edit hook, one file)  | 1.4 to 1.8 s  |
| `dotnet build <project> --no-restore` after one file changed                         | 1.1 to 2.9 s  |
| `dotnet build <solution> --no-restore --no-incremental`                              | 1.6 to 2.1 s  |
| `dotnet format <project> --verify-no-changes --include <file>` (stop hook, one file) | 6.7 to 8.3 s  |
| `dotnet format <solution> --verify-no-changes`                                       | 8.9 to 12.5 s |
| first `dotnet build`, restore included                                               | 8.5 to 9 s    |

SonarAnalyzer made no measurable difference to build time on this set.

## What each tool sees

`dotnet build` and `dotnet format --verify-no-changes` do not report the same findings, so a check needs both:

- only `dotnet build` (on the bad set): CS8602 (nullable, CQ-17), CS0162 (unreachable code), CS0414, CA1001,
  CA1707, CA1710, CA1715, CA1816 and xUnit1004 (skipped test, AG-26);
- only `dotnet format`: IDE0049 (language keywords, CS-06), which the build does not run, and the file encoding
  (`charset`), which IDE0055 does not check.

So the stop hook needs `dotnet build` (it misses compiler errors and the rules above when it runs only
`dotnet format`), and keeps `dotnet format --verify-no-changes` for IDE0049 and the encoding.
