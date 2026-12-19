-- expect: CP03
-- kit: layout function case
SELECT COUNT(ol.id) AS line_count FROM app.order_line AS ol;
