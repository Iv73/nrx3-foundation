-- expect: LT08, ST03
-- kit: AG-16 unused CTE
WITH unused AS (SELECT c.id FROM app.customer AS c)
SELECT o.id FROM app.orders AS o;
