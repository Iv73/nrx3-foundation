-- expect: CV09
-- kit: PG-14 table inheritance
CREATE TABLE app.archived_item (archived_at timestamptz NOT NULL) INHERITS (app.item);
