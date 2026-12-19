CREATE TYPE billing.plan_tier AS ENUM ('free', 'standard', 'premium');

CREATE TABLE billing.subscription (
    subscription_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL REFERENCES billing.customer (customer_id),
    tier billing.plan_tier NOT NULL,
    reference_code varchar(12) NOT NULL UNIQUE,
    is_active boolean NOT NULL DEFAULT TRUE,
    starts_at timestamptz NOT NULL,
    ends_at timestamptz,
    settings jsonb NOT NULL DEFAULT '{}'::jsonb,
    duration interval GENERATED ALWAYS AS (ends_at - starts_at) STORED,
    CONSTRAINT subscription_period_valid CHECK (ends_at IS NULL OR ends_at > starts_at)
);

CREATE INDEX subscription_customer_id_idx ON billing.subscription (customer_id);

ALTER TABLE billing.customer ADD COLUMN last_seen_at timestamptz;

CREATE OR REPLACE FUNCTION billing.touch_last_seen()
RETURNS trigger
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.last_seen_at := now();
    RETURN NEW;
END;
$$;

CREATE TRIGGER customer_touch_last_seen
BEFORE UPDATE ON billing.customer
FOR EACH ROW
EXECUTE FUNCTION billing.touch_last_seen();
