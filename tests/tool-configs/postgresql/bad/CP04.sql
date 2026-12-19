-- expect: CP04, LT14
-- kit: layout literal case
SELECT c.id FROM app.customer AS c WHERE c.is_active = true;
