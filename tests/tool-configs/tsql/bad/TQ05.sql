-- expect: TQ05
-- kit: CQ-15 IF body without BEGIN/END
IF @@ROWCOUNT = 0
    THROW 50001, N'Nothing updated.', 1;
