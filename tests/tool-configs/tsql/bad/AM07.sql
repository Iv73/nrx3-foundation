-- expect: AM07, LT09
-- kit: CQ-15 set operands with different column counts
SELECT c.Email, c.Country FROM dbo.Customer AS c
UNION ALL
SELECT s.Email FROM dbo.Supplier AS s;
