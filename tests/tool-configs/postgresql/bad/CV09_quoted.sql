-- expect: CV09, RF06
-- kit: PG-01 quoted table name
CREATE TABLE app."OrderLine" (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY);
