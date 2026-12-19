-- expect: CV12, LT09, LT14
-- kit: CQ-15 join condition in WHERE
SELECT o.id, c.email FROM app.orders AS o INNER JOIN app.customer AS c WHERE o.customer_id = c.id;
