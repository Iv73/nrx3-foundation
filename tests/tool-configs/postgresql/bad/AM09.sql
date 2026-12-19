-- expect: AM09
-- kit: CQ-15 LIMIT without ORDER BY
SELECT ol.id FROM app.order_line AS ol LIMIT 10;
