# PostgreSQL tool configuration: proof fixtures

Proves that `tool-configs/postgresql/.sqlfluff` does what it claims:

- `good/`: a small, idiomatic PostgreSQL project (migrations with identity columns, `timestamptz`, `numeric`,
  `text` with `CHECK`, an enum, a generated column, foreign keys with their indexes, a trigger; PL/pgSQL and SQL
  functions, one `SECURITY DEFINER` with its `search_path`, dynamic SQL through `format('%I')`; queries with CTEs,
  `NOT EXISTS`, window functions, `ON CONFLICT`, bind parameters; a pgTAP test) that must lint with zero findings.
- `bad/*.sql`: one violation per file. Line 1 lists the rule codes the file must produce (`-- expect: CODE[, ...]`);
  line 2 names the kit rule. The check requires exactly those codes and no other.

The check logic is shared with T-SQL (`../tsql/check.py`); see `../tsql/README.md` for how it works.

## Run

Requirements: Python 3 and SQLFluff (checked with sqlfluff 4.6.1 on Python 3.14, Windows 11).

```sh
python -m venv .venv-sqlfluff
.venv-sqlfluff/Scripts/python -m pip install "sqlfluff==4.6.1"    # bin/ instead of Scripts/ on Linux and macOS
PATH="$PWD/.venv-sqlfluff/Scripts:$PATH" python tests/tool-configs/postgresql/check.py   # from the kit root
```

Expected end of output: `52 passed, 0 failed`. Exit code 0 on success, 1 on any failure. The good set lints in about
2 s; one file takes about 2 s, almost all of it SQLFluff start-up.

## Rules checked through blocked words (CV09)

| Fixture                                                                      | Kit rule                                                               |
| ---------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `CV09_timestamp`, `CV09_timetz`, `CV09_current_time`                         | PG-04 (write `timestamptz`; `timestamp with time zone` is flagged too) |
| `CV09_char` (`char`, `bpchar`, `nchar`)                                      | PG-06                                                                  |
| `CV09_money`                                                                 | PG-07                                                                  |
| `CV09_serial`, `CV09_bigserial` (and `serial2/4/8`, `smallserial`)           | PG-08                                                                  |
| `CV09_inherits`                                                              | PG-14                                                                  |
| `CV09_quoted`, `CV09_quoted_column` (any `"identifier"`), with CP02 and RF06 | PG-01                                                                  |
| `CV09_sql_ascii`, `CV09_sql_ascii_unquoted`                                  | PG-21                                                                  |

Blocked words match whole words outside comments and string literals, whatever their role: a column literally named
`timestamp`, `money` or `serial` is flagged too (rename it: CQ-01). `rule` is not blocked (PG-13), because a column
named `rule` is an ordinary name.

## What the configuration does not check

- PL/pgSQL bodies (`$$ ... $$` with `LANGUAGE plpgsql`) are opaque strings to SQLFluff: nothing inside them is
  linted, not even blocked words.
- MUST rules left to the reviewer: PG-02 (search_path and qualified names), PG-03 (privileges), PG-04 for
  `time with time zone` (several words), PG-06 for `character(n)`, PG-09 (`NOT IN (subquery)`), PG-13 (`CREATE RULE`),
  PG-16 and PG-19 (dynamic SQL and injection), PG-17 (`SECURITY DEFINER` sets `search_path`), PG-22 (`pg_hba.conf`,
  not SQL), and from `code-quality.md` CQ-02 (magic numbers) and CQ-23 (duplication).
- SHOULD rules not checked: PG-05, PG-10, PG-11, PG-12, PG-15, PG-18, PG-20, PG-23.

## Choices and known limits (checked with sqlfluff 4.6.1)

- AM04 (no `SELECT *`) is on, as for T-SQL, although `postgresql-dev.md` has no such rule. pgTAP tests therefore
  write `SELECT finish();`, not `SELECT * FROM finish();`.
- PG01 and PG02 (lock-safety rules for migrations) stay off: they flag `CREATE INDEX` without `CONCURRENTLY` and
  foreign keys without `NOT VALID` even on new tables, and `CONCURRENTLY` cannot run inside the transaction most
  migration tools open.
- AM02 (bare `UNION`) does not run on the postgres dialect in SQLFluff 4.6.1.
- RF04 checks table aliases only (`name`, `value`, `data`...): `name`, `type`, `value` are ordinary column names.
- `templater`, `nocolor`, large files and inline suppressions: same as T-SQL, see `../tsql/README.md`.

The fixtures in `bad/` contain deliberate violations. Do not copy them into a project that runs the kit's hooks.
