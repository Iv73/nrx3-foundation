# Review checklist: SQL Server / T-SQL (level 2)

Rules and IDs: `.claude/rules/nrx3-standards/tsql-dev.md`. Also apply `code-quality-rev.md`.

## Check by reading (no tool catches these)

- **Injection first.** Every `EXEC`, `EXECUTE` and `sp_executesql` in the change: input concatenated into SQL is
  blocking; identifiers go through `QUOTENAME()` with buffers large enough (TSQL-12, TSQL-17). The same applies to
  SQL built in application code.
- Inputs validated before use (TSQL-13).
- Objects not schema-qualified (TSQL-01).
- Missing explicit transaction for changes that must be atomic, or long transactions (TSQL-14).
- Error handling without `TRY...CATCH` and `THROW` (TSQL-15).
- Statements without a semicolon; Unicode literals without `N` (TSQL-03, TSQL-04).
- More rows or columns than needed (TSQL-06); functions wrapped around columns in `WHERE` / `JOIN` (TSQL-07);
  `UNION` where `UNION ALL` would do (TSQL-08); scalar UDFs over many rows (TSQL-09).
- `SET NOCOUNT ON` missing in a procedure (TSQL-11); nullability not stated in tables created in a procedure
  (TSQL-16).
- Schema changes outside the migration tool (TSQL-18).

## Partly caught by tools (read for what they miss)

- `NULL` handling that changes results silently (TSQL-10).

## Caught by the tools the hooks run

`sqlfluff fix` after each edit and `sqlfluff lint` at stop, with the kit's `.sqlfluff`. They check layout,
keyword case and every rule marked `[tool]` in `tsql-dev.md` (TSQL-02, TSQL-05).
