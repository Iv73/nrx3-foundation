-- expect: TQ02
-- kit: layout procedure body in BEGIN/END
CREATE PROCEDURE dbo.TouchCustomer
AS
SET NOCOUNT ON;
UPDATE dbo.Customer SET Email = N'x';
GO
