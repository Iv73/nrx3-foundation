-- expect: CV09
-- kit: PG-04 timetz
CREATE TABLE app.shift (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, starts_at timetz NOT NULL);
