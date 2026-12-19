-- expect: CV05, LT14
-- kit: TSQL-10 NULL compared with IS NULL
SELECT c.CustomerId FROM dbo.Customer AS c WHERE c.DeletedAt = NULL;
