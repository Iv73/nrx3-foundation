-- expect: ST01
-- kit: CQ-15 ELSE NULL
SELECT CASE WHEN c.Status = 1 THEN N'active' ELSE NULL END AS StatusName FROM dbo.Customer AS c;
