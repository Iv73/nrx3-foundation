-- expect: LT05, LT09
-- kit: layout line length
SELECT c.CustomerId, c.Email, c.DisplayName, c.CreatedAtUtc, c.CancelledAtUtc, c.Country, c.Status, c.ReferrerId, c.LastLoginAtUtc FROM dbo.Customer AS c;
