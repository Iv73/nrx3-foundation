-- expect: CV01, LT14
-- kit: CQ-05 != instead of <>
SELECT c.id FROM app.customer AS c WHERE c.status != 'void';
