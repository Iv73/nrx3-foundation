-- expect: AL08, LT09
-- kit: CQ-15 duplicate column alias
SELECT c.CustomerId AS Id, c.Email AS Id FROM dbo.Customer AS c;
