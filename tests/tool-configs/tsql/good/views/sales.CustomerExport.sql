CREATE OR ALTER VIEW sales.CustomerExport
AS
SELECT * FROM sales.Customer; -- the export contract is every column of the table -- noqa: AM04
