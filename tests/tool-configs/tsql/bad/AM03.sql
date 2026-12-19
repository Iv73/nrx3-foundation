-- expect: AM03, LT09, LT14
-- kit: CQ-15 ambiguous ORDER BY directions
SELECT c.CustomerId, c.Email FROM dbo.Customer AS c ORDER BY c.CustomerId DESC, c.Email;
