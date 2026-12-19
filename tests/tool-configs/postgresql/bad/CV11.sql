-- expect: CP03, CV11, LT09
-- kit: CQ-05 mixed casting styles
SELECT CAST(ol.id AS text) AS id_text, ol.quantity::text AS quantity_text FROM app.order_line AS ol;
