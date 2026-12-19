-- expect: AM04
-- kit: the reason must come before the directive (AG-27): sqlfluff reads only the text after the last "--"
SELECT * FROM dbo.Customer; -- noqa: AM04 -- reason: sqlfluff reads only the last "--" part, so this does not suppress
