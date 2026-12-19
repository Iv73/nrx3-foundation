-- expect: CV09
-- kit: PG-04 timestamp without time zone
CREATE TABLE app.event (id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, happened_at timestamp NOT NULL);
