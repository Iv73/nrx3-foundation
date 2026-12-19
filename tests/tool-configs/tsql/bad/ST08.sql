-- expect: LT01, ST08
-- kit: CQ-15 DISTINCT(...)
SELECT DISTINCT(c.Email) AS Email FROM dbo.Customer AS c;
