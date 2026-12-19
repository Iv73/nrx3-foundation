-- expect: ST11
-- kit: AG-16 unused join
SELECT o.OrderId
FROM dbo.CustomerOrder AS o
LEFT JOIN dbo.Customer AS c ON o.CustomerId = c.CustomerId;
