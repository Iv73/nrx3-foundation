CREATE OR ALTER FUNCTION sales.OrdersSince(
    @CustomerId INT,
    @SinceUtc DATETIME2(0)
)
RETURNS TABLE
AS
RETURN
(
    SELECT
        co.CustomerOrderId,
        co.OrderedAtUtc
    FROM sales.CustomerOrder AS co
    WHERE
        co.CustomerId = @CustomerId
        AND co.OrderedAtUtc >= @SinceUtc
        AND NOT EXISTS (
            SELECT 1
            FROM sales.OrderLine AS ol
            WHERE
                ol.CustomerOrderId = co.CustomerOrderId
                AND ol.Quantity <> 1
        )
);
GO
