-- expect: LT09, RF02
-- kit: CQ-15 unqualified column with several tables
SELECT OrderId, c.Email
FROM dbo.CustomerOrder AS o
INNER JOIN dbo.Customer AS c ON o.CustomerId = c.CustomerId;
