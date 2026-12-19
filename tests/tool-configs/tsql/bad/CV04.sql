-- expect: AL05, CV04
-- kit: CQ-05 COUNT(1) instead of COUNT(*)
SELECT COUNT(1) AS CustomerCount FROM dbo.Customer AS c;
