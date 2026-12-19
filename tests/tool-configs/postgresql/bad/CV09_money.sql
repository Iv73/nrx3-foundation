-- expect: CV09
-- kit: PG-07 money
CREATE TABLE app.payment (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, amount money NOT NULL);
