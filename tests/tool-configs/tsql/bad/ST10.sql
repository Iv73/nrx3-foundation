-- expect: LT14, ST10
-- kit: AG-16 condition always true
SELECT c.CustomerId FROM dbo.Customer AS c WHERE c.Email = c.Email;
