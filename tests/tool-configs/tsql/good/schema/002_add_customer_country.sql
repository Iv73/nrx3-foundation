IF
    NOT EXISTS (
        SELECT 1
        FROM sys.columns AS sc
        WHERE
            sc.object_id = OBJECT_ID(N'sales.Customer')
            AND sc.name = N'CountryCode'
    )
    BEGIN
        ALTER TABLE sales.Customer ADD CountryCode CHAR(2) NULL;
    END;
GO

CREATE TABLE sales.ImportBatch (
    ImportBatchId INT IDENTITY (1, 1) NOT NULL,
    Payload NVARCHAR(MAX) NOT NULL
    CONSTRAINT DF_ImportBatch_Payload DEFAULT (N'{"lines": []}'),
    ReceivedAtUtc DATETIME2(0) NOT NULL,
    CONSTRAINT PK_ImportBatch PRIMARY KEY (ImportBatchId)
);
GO
