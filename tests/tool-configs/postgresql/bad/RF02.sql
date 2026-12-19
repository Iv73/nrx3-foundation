-- expect: LT09, RF02
-- kit: CQ-15 unqualified column with several tables
SELECT id, c.email FROM app.orders AS o INNER JOIN app.customer AS c ON o.customer_id = c.id;
