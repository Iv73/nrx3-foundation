CREATE OR ALTER PROCEDURE sales.PlaceOrder
    @CustomerId INT,
    @ProductId INT,
    @Quantity INT,
    @CustomerOrderId INT OUTPUT
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    -- Error numbers 50000 and up are reserved for application errors.
    DECLARE @ErrorInvalidQuantity INT = 50001;
    DECLARE @ErrorUnknownProduct INT = 50002;
    DECLARE @UnitPrice DECIMAL(19, 4);

    IF @Quantity IS NULL OR @Quantity <= 0
        BEGIN
            THROW @ErrorInvalidQuantity, N'Quantity must be a positive number.', 1;
        END;

    SELECT @UnitPrice = p.UnitPrice
    FROM sales.Product AS p
    WHERE
        p.ProductId = @ProductId
        AND p.IsActive = 1;

    IF @UnitPrice IS NULL
        BEGIN
            THROW @ErrorUnknownProduct, N'The product does not exist or is not active.', 1;
        END;

    BEGIN TRY
        BEGIN TRANSACTION;

        INSERT INTO sales.CustomerOrder (CustomerId, OrderedAtUtc)
        VALUES (@CustomerId, SYSUTCDATETIME());

        SET @CustomerOrderId = SCOPE_IDENTITY();

        INSERT INTO sales.OrderLine (CustomerOrderId, ProductId, Quantity, UnitPrice)
        VALUES (@CustomerOrderId, @ProductId, @Quantity, @UnitPrice);

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT > 0
            BEGIN
                ROLLBACK TRANSACTION;
            END;

        THROW;
    END CATCH;
END;
GO
