-- expect: ST02
-- kit: CQ-15 CASE that is a COALESCE
SELECT CASE WHEN c.Email IS NULL THEN N'' ELSE c.Email END AS Email FROM dbo.Customer AS c;
