-- expect: RF07
-- kit: TSQL-10 window clause referencing a SELECT alias
SELECT
    c.CustomerId AS Id,
    ROW_NUMBER() OVER (PARTITION BY Id ORDER BY c.CreatedAtUtc) AS RowNum
FROM dbo.Customer AS c
LEFT JOIN dbo.Account AS a ON c.CustomerId = a.Id;
