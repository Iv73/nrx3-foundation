-- expect: AM01, LT14
-- kit: CQ-15 DISTINCT with GROUP BY
SELECT DISTINCT c.Country FROM dbo.Customer AS c GROUP BY c.Country;
