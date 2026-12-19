-- expect: CV01, LT14
-- kit: CQ-05 != instead of <>
SELECT c.CustomerId FROM dbo.Customer AS c WHERE c.Status != 1;
