-- expect: LT14, ST10
-- kit: AG-16 condition always true
SELECT c.id FROM app.customer AS c WHERE c.email = c.email;
