-- expect: LT09, ST09
-- kit: layout join condition order
SELECT o.OrderId, c.Email FROM dbo.CustomerOrder AS o INNER JOIN dbo.Customer AS c ON c.CustomerId = o.CustomerId;
