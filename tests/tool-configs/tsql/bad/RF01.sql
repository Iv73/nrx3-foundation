-- expect: AL05, RF01
-- kit: CQ-15 reference to a table not in FROM
SELECT x.CustomerId FROM dbo.Customer AS c;
