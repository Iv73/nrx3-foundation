-- expect: AM06, LT09, LT14
-- kit: CQ-15 positional GROUP/ORDER BY
SELECT c.Country, COUNT(*) AS CustomerCount FROM dbo.Customer AS c GROUP BY c.Country ORDER BY 2;
