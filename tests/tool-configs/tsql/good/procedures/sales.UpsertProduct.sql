CREATE OR ALTER PROCEDURE sales.UpsertProduct
    @Sku VARCHAR(32),
    @ProductName NVARCHAR(200),
    @UnitPrice DECIMAL(19, 4)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @ErrorNegativePrice INT = 50004;

    IF @UnitPrice < 0
        BEGIN
            THROW @ErrorNegativePrice, N'Unit price cannot be negative.', 1;
        END;

    MERGE sales.Product AS target
    USING (
        SELECT
            @Sku AS Sku,
            @ProductName AS ProductName,
            @UnitPrice AS UnitPrice
    ) AS source
        ON target.Sku = source.Sku
    WHEN MATCHED
        THEN
        UPDATE
            SET
                target.ProductName = source.ProductName,
                target.UnitPrice = source.UnitPrice
    WHEN NOT MATCHED
        THEN
        INSERT (Sku, ProductName, UnitPrice)
        VALUES (source.Sku, source.ProductName, source.UnitPrice);
END;
GO
