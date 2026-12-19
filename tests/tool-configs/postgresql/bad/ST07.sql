-- expect: AL05, ST07
-- kit: CQ-15 JOIN USING
SELECT o.id FROM app.orders AS o INNER JOIN app.order_line AS ol USING (order_id);
