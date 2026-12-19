# T-SQL tool configuration: proof fixtures

Proves that `tool-configs/tsql/.sqlfluff` does what it claims:

- `good/`: a small, idiomatic SQL Server project (migrations, procedures with `TRY...CATCH`, a transaction,
  dynamic SQL through `sp_executesql` and `QUOTENAME`, `MERGE`, `OUTPUT`, temporary tables and table variables,
  views with CTEs, `OUTER APPLY` and window functions, an inline table-valued function, a tSQLt test) that must
  lint with zero findings.
- `bad/*.sql`: one violation per file. Line 1 lists the rule codes the file must produce (`-- expect: CODE[, ...]`);
  line 2 names the kit rule. The check requires exactly those codes and no other, so each fixture also proves the
  configuration is precise. Extra codes in a line 1 (LT09, LT14...) are layout findings the same snippet triggers.

`check.py` copies the kit's `.sqlfluff` and the fixtures into a temporary folder and runs `sqlfluff lint` there,
the way the stop hook runs it from a project root. It also serves PostgreSQL (`../postgresql/check.py` calls it).

## Run

Requirements: Python 3 and SQLFluff (checked with sqlfluff 4.6.1 on Python 3.14, Windows 11).

```sh
python -m venv .venv-sqlfluff
.venv-sqlfluff/Scripts/python -m pip install "sqlfluff==4.6.1"    # bin/ instead of Scripts/ on Linux and macOS
PATH="$PWD/.venv-sqlfluff/Scripts:$PATH" python tests/tool-configs/tsql/check.py   # from the kit root
```

Expected end of output: `61 passed, 0 failed`. Exit code 0 on success, 1 on any failure (the failing file and its
codes are printed). The good set lints in about 2 s; one file takes about 2 s, almost all of it SQLFluff start-up.

Manual check of one fixture, from an empty folder (the `.sqlfluff` must sit in the folder sqlfluff runs in):

```sh
cp <kit>/tool-configs/tsql/.sqlfluff .
cp <kit>/tests/tool-configs/tsql/bad/AM04.sql .
sqlfluff lint AM04.sql      # fails with AM04
sqlfluff fix AM04.sql       # what the format hook runs after each edit; AM04 is not auto-fixable
```

## What the configuration does not check

SQLFluff checks syntax and query shape, not meaning. These MUST rules of `tsql-dev.md` stay with the reviewer:
TSQL-01 (schema-qualified names), TSQL-10 beyond `= NULL`, TSQL-12 and TSQL-17 (dynamic SQL and injection),
TSQL-13 (input validation), TSQL-14 (transactions), TSQL-15 (`TRY...CATCH` and `THROW`), and from
`code-quality.md` CQ-02 (magic numbers) and CQ-23 (duplication). SHOULD rules not checked: TSQL-03 (CV06 excluded,
see below), TSQL-04 (`N` prefix), TSQL-06, TSQL-07, TSQL-08 (AM02 does not run on T-SQL), TSQL-09, TSQL-11,
TSQL-16, TSQL-18.

## Choices and known limits (checked with sqlfluff 4.6.1)

- Excluded: CP02 (identifier case is a project decision in T-SQL; `consistent` flags `dbo.PascalCase` on every
  line), CV06 (false positive, not fixable, on a top-level `IF ... BEGIN ... END;` that ends a batch), ST06 (its fix
  reorders the SELECT list).
- RF04 checks table aliases only: `Name`, `Type`, `Description` are keywords to SQLFluff and ordinary column names.
- `templater = raw`: with the default Jinja templater, a literal such as `N'{{ x }}'` fails to parse. SQLFluff reads
  `templater` only from a `.sqlfluff` in the folder it runs in or above, so the file belongs at the project root.
- `nocolor = True`: on Windows, a run whose output goes to a console (or `NUL`) otherwise crashes with
  `UnicodeEncodeError` when printing its closing emoji.
- `large_file_skip_byte_limit = 0`: SQLFluff otherwise skips files over 20 kB without failing.
- Inline suppressions: SQLFluff reads only the text after the last `--` of a comment. The form
  `-- noqa: RULE -- reason` therefore suppresses nothing (proven by `bad/AM04_noqa_reason_after.sql`); a working
  suppression puts the reason first and the directive last. An unused suppression is printed as a WARNING and does
  not fail the run.
- Layout produced by `sqlfluff fix` is sometimes unusual (`IF` alone on its line before `NOT EXISTS (`, `THEN` on its
  own line in `MERGE`); it is stable, and the fixtures in `good/` are in that layout.
- tSQLt test names must not contain spaces (RF05): name them `test_<behaviour>`, which tSQLt accepts.

The fixtures in `bad/` contain deliberate violations. Do not copy them into a project that runs the kit's hooks.
