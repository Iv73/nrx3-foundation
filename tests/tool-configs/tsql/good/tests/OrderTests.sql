EXEC tSQLt.NewTestClass @ClassName = N'OrderTests';
GO

CREATE OR ALTER PROCEDURE OrderTests.test_PlaceOrder_rejects_zero_quantity
AS
BEGIN
    EXEC tSQLt.FakeTable @TableName = N'sales.Product';
    INSERT INTO sales.Product (ProductId, Sku, ProductName, UnitPrice, IsActive)
    VALUES (1, 'SKU-1', N'Pen', 2.50, 1);

    EXEC tSQLt.ExpectException @ExpectedErrorNumber = 50001;

    DECLARE @CustomerOrderId INT;
    EXEC sales.PlaceOrder
        @CustomerId = 1,
        @ProductId = 1,
        @Quantity = 0,
        @CustomerOrderId = @CustomerOrderId OUTPUT;
END;
GO
