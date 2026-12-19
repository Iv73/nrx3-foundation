-- expect: AM05, LT09
-- kit: CQ-15 bare JOIN
SELECT o.id, c.email FROM app.orders AS o JOIN app.customer AS c ON o.customer_id = c.id;
