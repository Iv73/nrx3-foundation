-- expect: ST11
-- kit: AG-16 unused join
SELECT o.id FROM app.orders AS o LEFT JOIN app.customer AS c ON o.customer_id = c.id;
