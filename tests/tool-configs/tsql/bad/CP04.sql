-- expect: CP04, LT14
-- kit: layout literal case
SELECT c.CustomerId FROM dbo.Customer AS c WHERE c.DeletedAt IS null;
