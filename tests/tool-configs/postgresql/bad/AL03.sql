-- expect: AL03, LT09
-- kit: CQ-01 expression without a name
SELECT c.id, upper(c.email) FROM app.customer AS c;
