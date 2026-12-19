-- expect: AM05, LT09
-- kit: CQ-15 bare JOIN
SELECT o.OrderId, c.Email
FROM dbo.CustomerOrder AS o
JOIN dbo.Customer AS c ON o.CustomerId = c.CustomerId;
