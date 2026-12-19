-- expect: CV08, LT09
-- kit: CQ-05 RIGHT JOIN
SELECT o.OrderId, c.Email FROM dbo.Customer AS c RIGHT JOIN dbo.CustomerOrder AS o ON c.CustomerId = o.CustomerId;
