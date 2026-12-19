-- expect: CV11, LT05, LT09
-- kit: CQ-05 mixed casting styles
SELECT CAST(c.CustomerId AS NVARCHAR(20)) AS IdText, CONVERT(NVARCHAR(20), c.CreatedAt) AS CreatedText FROM dbo.Customer AS c;
