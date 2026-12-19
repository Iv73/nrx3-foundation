CREATE OR ALTER PROCEDURE sales.ArchiveCancelledOrders
    @CancelledBeforeUtc DATETIME2(0),
    @BatchSize INT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    CREATE TABLE #ArchivedOrder (
        CustomerOrderId INT NOT NULL PRIMARY KEY
    );

    DECLARE @Summary TABLE (
        CustomerId INT NOT NULL,
        ArchivedCount INT NOT NULL
    );

    BEGIN TRY
        BEGIN TRANSACTION;

        DELETE TOP (@BatchSize) co
        OUTPUT DELETED.CustomerOrderId INTO #ArchivedOrder (CustomerOrderId)
        FROM sales.CustomerOrder AS co
        WHERE co.CancelledAtUtc < @CancelledBeforeUtc;

        INSERT INTO @Summary (CustomerId, ArchivedCount)
        SELECT
            co.CustomerId,
            COUNT(*) AS ArchivedCount
        FROM sales.CustomerOrderHistory AS co
        INNER JOIN #ArchivedOrder AS ao
            ON co.CustomerOrderId = ao.CustomerOrderId
        GROUP BY co.CustomerId;

        UPDATE c
        SET c.ArchivedOrderCount = c.ArchivedOrderCount + s.ArchivedCount
        FROM sales.CustomerStatistic AS c
        INNER JOIN @Summary AS s
            ON c.CustomerId = s.CustomerId;

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            BEGIN
                ROLLBACK TRANSACTION;
            END;

        THROW;
    END CATCH;

    SELECT
        s.CustomerId,
        s.ArchivedCount
    FROM @Summary AS s
    ORDER BY s.CustomerId ASC;
END;
GO
