-- expect: LT09, ST05
-- kit: CQ-15 subquery in JOIN
SELECT o.OrderId, t.Email
FROM dbo.CustomerOrder AS o
INNER JOIN (SELECT c.CustomerId, c.Email FROM dbo.Customer AS c) AS t ON o.CustomerId = t.CustomerId;
