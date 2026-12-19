-- expect: AM08, LT09
-- kit: CQ-15 JOIN without ON
SELECT o.id, ol.id AS line_id FROM app.orders AS o INNER JOIN app.order_line AS ol;
