-- expect: RF04
-- kit: CQ-01 keyword as table alias
SELECT name.CustomerId FROM dbo.Customer AS name;
