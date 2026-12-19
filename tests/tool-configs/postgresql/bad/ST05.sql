-- expect: LT05, LT09, ST05
-- kit: CQ-15 subquery in JOIN
SELECT o.id, t.email FROM app.orders AS o INNER JOIN (SELECT c.id, c.email FROM app.customer AS c) AS t ON o.customer_id = t.id;
