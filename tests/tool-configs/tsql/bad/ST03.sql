-- expect: LT08, ST03
-- kit: AG-16 unused CTE
WITH unused AS (SELECT c.CustomerId FROM dbo.Customer AS c)
SELECT o.OrderId FROM dbo.CustomerOrder AS o;
