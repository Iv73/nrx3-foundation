-- expect: AL04, ST10
-- kit: CQ-15 duplicate table alias
SELECT c.CustomerId FROM dbo.Customer AS c INNER JOIN dbo.CustomerOrder AS c ON c.CustomerId = c.CustomerId;
