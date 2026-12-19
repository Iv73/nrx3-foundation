-- expect: AL02
-- kit: CQ-15 implicit column alias
SELECT c.CustomerId Id FROM dbo.Customer AS c;
