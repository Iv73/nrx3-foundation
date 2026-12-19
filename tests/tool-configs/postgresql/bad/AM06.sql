-- expect: AM06, LT09, LT14
-- kit: CQ-15 positional GROUP/ORDER BY
SELECT c.country, count(*) AS customer_count FROM app.customer AS c GROUP BY c.country ORDER BY 2;
