CREATE OR ALTER PROCEDURE sales.SearchCustomers
    @SortColumn SYSNAME,
    @EmailPattern NVARCHAR(320)
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @ErrorUnsupportedSortColumn INT = 50003;

    IF @SortColumn NOT IN (N'Email', N'DisplayName', N'CreatedAtUtc')
        BEGIN
            THROW @ErrorUnsupportedSortColumn, N'Unsupported sort column.', 1;
        END;

    -- Dynamic SQL (TSQL-17): the identifier goes through QUOTENAME, the value is a parameter.
    DECLARE @Sql NVARCHAR(MAX) = N'SELECT c.CustomerId, c.Email, c.DisplayName
FROM sales.Customer AS c
WHERE c.Email LIKE @Pattern
ORDER BY c.' + QUOTENAME(@SortColumn) + N';';

    EXEC sys.sp_executesql
        @Sql,
        N'@Pattern NVARCHAR(320)',
        @Pattern = @EmailPattern;
END;
GO
