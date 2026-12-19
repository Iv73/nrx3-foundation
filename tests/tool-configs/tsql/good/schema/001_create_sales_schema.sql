CREATE SCHEMA sales;
GO

CREATE TABLE sales.Customer (
    CustomerId INT IDENTITY (1, 1) NOT NULL,
    Email NVARCHAR(320) NOT NULL,
    DisplayName NVARCHAR(200) NOT NULL,
    CreatedAtUtc DATETIME2(0) NOT NULL
    CONSTRAINT DF_Customer_CreatedAtUtc DEFAULT (SYSUTCDATETIME()),
    CONSTRAINT PK_Customer PRIMARY KEY (CustomerId),
    CONSTRAINT UQ_Customer_Email UNIQUE (Email)
);
GO

CREATE TABLE sales.Product (
    ProductId INT IDENTITY (1, 1) NOT NULL,
    Sku VARCHAR(32) NOT NULL,
    ProductName NVARCHAR(200) NOT NULL,
    UnitPrice DECIMAL(19, 4) NOT NULL,
    IsActive BIT NOT NULL CONSTRAINT DF_Product_IsActive DEFAULT (1),
    CONSTRAINT PK_Product PRIMARY KEY (ProductId),
    CONSTRAINT UQ_Product_Sku UNIQUE (Sku),
    CONSTRAINT CK_Product_UnitPrice CHECK (UnitPrice >= 0)
);
GO

CREATE TABLE sales.CustomerOrder (
    CustomerOrderId INT IDENTITY (1, 1) NOT NULL,
    CustomerId INT NOT NULL,
    OrderedAtUtc DATETIME2(0) NOT NULL,
    CancelledAtUtc DATETIME2(0) NULL,
    CONSTRAINT PK_CustomerOrder PRIMARY KEY (CustomerOrderId),
    CONSTRAINT FK_CustomerOrder_Customer FOREIGN KEY (CustomerId)
    REFERENCES sales.Customer (CustomerId)
);
GO

CREATE INDEX IX_CustomerOrder_CustomerId ON sales.CustomerOrder (CustomerId);
GO

CREATE TABLE sales.OrderLine (
    OrderLineId INT IDENTITY (1, 1) NOT NULL,
    CustomerOrderId INT NOT NULL,
    ProductId INT NOT NULL,
    Quantity INT NOT NULL,
    UnitPrice DECIMAL(19, 4) NOT NULL,
    CONSTRAINT PK_OrderLine PRIMARY KEY (OrderLineId),
    CONSTRAINT FK_OrderLine_CustomerOrder FOREIGN KEY (CustomerOrderId)
    REFERENCES sales.CustomerOrder (CustomerOrderId),
    CONSTRAINT FK_OrderLine_Product FOREIGN KEY (ProductId)
    REFERENCES sales.Product (ProductId),
    CONSTRAINT CK_OrderLine_Quantity CHECK (Quantity > 0)
);
GO
