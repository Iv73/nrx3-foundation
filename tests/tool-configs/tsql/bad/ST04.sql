-- expect: LT05, ST04
-- kit: CQ-15 nested CASE
SELECT CASE WHEN c.Status = 1 THEN N'a' ELSE CASE WHEN c.Status = 2 THEN N'b' END END AS StatusName FROM dbo.Customer AS c;
