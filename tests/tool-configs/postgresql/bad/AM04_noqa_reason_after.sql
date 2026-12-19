-- expect: AM04
-- kit: AG-27 kit form '-- noqa: RULE -- reason' does not suppress (see README)
SELECT * FROM app.orders; -- noqa: AM04 -- reason: sqlfluff reads only the last "--" part, so this does not suppress
