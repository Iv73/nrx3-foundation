-- expect: CV12, LT09
-- kit: CQ-15 join condition in WHERE
SELECT o.OrderId, c.Email
FROM dbo.CustomerOrder AS o
INNER JOIN dbo.Customer AS c
WHERE o.CustomerId = c.CustomerId;
