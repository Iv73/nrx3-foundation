-- expect: AL03, LT09
-- kit: CQ-01 expression without a name
SELECT c.CustomerId, UPPER(c.Email) FROM dbo.Customer AS c;
