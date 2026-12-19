CREATE OR ALTER VIEW sales.CustomerOrderTotal
AS
WITH line_totals AS (
    SELECT
        ol.CustomerOrderId,
        SUM(ol.Quantity * ol.UnitPrice) AS OrderTotal
    FROM sales.OrderLine AS ol
    GROUP BY ol.CustomerOrderId
)

SELECT
    co.CustomerOrderId,
    c.CustomerId,
    c.DisplayName,
    co.OrderedAtUtc,
    COALESCE(lt.OrderTotal, 0) AS OrderTotal
FROM sales.CustomerOrder AS co
INNER JOIN sales.Customer AS c
    ON co.CustomerId = c.CustomerId
LEFT JOIN line_totals AS lt
    ON co.CustomerOrderId = lt.CustomerOrderId
WHERE co.CancelledAtUtc IS NULL;
GO
