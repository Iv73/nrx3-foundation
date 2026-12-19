CREATE OR ALTER VIEW sales.RecentOrderRank
AS
SELECT
    c.CustomerId,
    c.DisplayName AS Name,
    lastOrder.CustomerOrderId,
    lastOrder.OrderedAtUtc,
    ROW_NUMBER() OVER (
        PARTITION BY c.CountryCode
        ORDER BY lastOrder.OrderedAtUtc DESC
    ) AS RankInCountry,
    CASE
        WHEN lastOrder.OrderedAtUtc IS NULL THEN N'never'
        WHEN lastOrder.OrderedAtUtc < sales.DormancyThresholdUtc() THEN N'dormant'
        ELSE N'active'
    END AS ActivityStatus,
    TRY_CONVERT(DATE, lastOrder.OrderedAtUtc) AS LastOrderDate
FROM sales.Customer AS c
OUTER APPLY (
    SELECT TOP (1)
        co.CustomerOrderId,
        co.OrderedAtUtc
    FROM sales.CustomerOrder AS co
    WHERE co.CustomerId = c.CustomerId
    ORDER BY co.OrderedAtUtc DESC
) AS lastOrder;
GO
