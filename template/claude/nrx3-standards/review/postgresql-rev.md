# Review checklist: PostgreSQL (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/postgresql-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading (no tool catches these)

- **Injection first.** Every dynamic `EXECUTE` in the change, and SQL built in application code: input concatenated
  into SQL is blocking; values go through `USING` or bind parameters, identifiers through `format('%I')` or
  `quote_ident()` (PG-16, PG-19).
- `SECURITY DEFINER` functions without `SET search_path = <trusted schemas>, pg_temp` (PG-17).
- Code that depends on a `search_path` including writable schemas; `CREATE` granted on `public` (PG-02, PG-03).
- `timestamp(0)` used to truncate (PG-05); `BETWEEN` on timestamps (PG-10); `'+HH:mm'` time zone names (PG-11).
- New foreign keys without an index on the referencing columns where the referenced rows change (PG-12).
- `CREATE RULE`, temporary tables in frequently run code (PG-13, PG-15).
- `EXCEPTION` blocks without need, or that swallow errors (PG-18).
- Schema changes outside the migration tool (PG-20); `trust` over TCP/IP, `psql -W` in scripts (PG-22, PG-23).

## Partly caught by tools (read for what they miss)

- `char(n)`, `varchar(n)` without a domain reason (PG-06); `NOT IN (subquery)` (PG-09).
- A `timestamp` whose `noqa` reason is not a wall-clock time with its own zone (PG-04).

## Caught by the tools the hooks run

`sqlfluff fix` after each edit and `sqlfluff lint` at stop, with the kit's `.sqlfluff` (dialect `postgres`).
They check layout, keyword case and every rule marked `[tool]` in `postgresql-dev.md` (PG-01, PG-04, PG-07,
PG-08, PG-14, PG-21). Once the project is `released`, Squawk checks the migration files for long locks (PG-24).
Migrations listed in `generated` are not linted (PG-20): review the schema they come from instead.
