-- expect: CV05, LT14
-- kit: PG-09 NULL compared with IS NULL
SELECT ol.id FROM app.order_line AS ol WHERE ol.deleted_at = NULL;
